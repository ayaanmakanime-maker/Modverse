"""Subject tracking and 9:16 reframing (OpenCV YuNet face detector, runs locally).

Layouts chosen per scene:
  track  - talking head: a 9:16 window follows the face with a deadzone + smoothing
           (a steady "operator" camera, not a jittery auto-crop).
  split  - small facecam over a screen share: screen on top, facecam below.
  center - no face found: static centre crop (clip flagged: TJR may not be on screen).
"""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .util import ASSETS

TOP_H = 1150  # split layout: screen panel height (face panel gets the rest)


class FaceDetector:
    def __init__(self):
        model = ASSETS / "face_detection_yunet_2023mar.onnx"
        self.yunet = None
        if model.exists() and hasattr(cv2, "FaceDetectorYN"):
            self.yunet = cv2.FaceDetectorYN.create(str(model), "", (320, 320), 0.7, 0.3, 50)
        else:
            self.haar = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    def detect(self, frame: np.ndarray) -> list[tuple[float, float, float, float, float]]:
        h, w = frame.shape[:2]
        scale = 1280 / w if w > 1280 else 1.0
        small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale != 1.0 else frame
        out = []
        if self.yunet is not None:
            self.yunet.setInputSize((small.shape[1], small.shape[0]))
            _, faces = self.yunet.detect(small)
            for f in (faces if faces is not None else []):
                x, y, fw, fh, conf = f[0], f[1], f[2], f[3], f[-1]
                out.append((x / scale, y / scale, fw / scale, fh / scale, float(conf)))
        else:
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
            for (x, y, fw, fh) in self.haar.detectMultiScale(gray, 1.1, 6, minSize=(24, 24)):
                out.append((x / scale, y / scale, fw / scale, fh / scale, 0.8))
        return out


def analyze(clip: Path, sample_every: int = 6) -> dict:
    """One pass over the edited clip: per-frame scene cuts + sampled faces."""
    cap = cv2.VideoCapture(str(clip))
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    det = FaceDetector()
    cuts, samples, prev_hist, prev_gray, i = [0], [], None, None, 0
    gs = 480 / W
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        tiny = cv2.cvtColor(cv2.resize(frame, (96, 54)), cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([tiny], [0, 1], None, [16, 8], [0, 180, 0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None and cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL) < 0.55:
            if i - cuts[-1] > 8:
                cuts.append(i)
        prev_hist = hist
        if i % sample_every == 0:
            gray = cv2.cvtColor(cv2.resize(frame, (480, int(H * gs))), cv2.COLOR_BGR2GRAY).astype(np.int16)
            faces = []
            for f in det.detect(frame):
                motion = 0.0
                if prev_gray is not None and cuts[-1] < i - sample_every:
                    x0, y0 = int(f[0] * gs), int(f[1] * gs)
                    x1, y1 = int((f[0] + f[2]) * gs) + 1, int((f[1] + f[3]) * gs) + 1
                    motion = float(np.mean(np.abs(gray[y0:y1, x0:x1] - prev_gray[y0:y1, x0:x1]))) if x1 > x0 and y1 > y0 else 0.0
                faces.append((*f, motion))
            samples.append((i, faces))
            prev_gray = gray
        i += 1
    cap.release()
    return {"W": W, "H": H, "frames": i, "cuts": cuts, "samples": samples}


def _pick_subject(samples, cuts, W, H):
    """Choose one face per sample: at each scene start the most persistent *live*
    face (talking people move; faces in posters/charts don't), then continuity."""
    anchors: dict[int, tuple[float, float]] = {}
    votes: dict[int, dict] = {}
    for fi, faces in samples:
        sc = int(np.searchsorted(cuts, fi, side="right"))
        for f in faces:
            cx, cy = f[0] + f[2] / 2, f[1] + f[3] / 2
            key = (round(cx / (0.08 * W)), round(cy / (0.08 * H)))
            live = 0.25 + f[5] / (f[5] + 3.0)
            v = votes.setdefault(sc, {}).setdefault(key, [0.0, 0.0, 0.0, 0])
            v[0] += f[3] * live; v[1] += cx; v[2] += cy; v[3] += 1
    for sc, d in votes.items():
        best = max(d.values(), key=lambda v: v[0])
        anchors[sc] = (best[1] / best[3], best[2] / best[3])
    picks, prev, last_scene = [], None, 0
    for fi, faces in samples:
        scene = int(np.searchsorted(cuts, fi, side="right"))
        if scene != last_scene or prev is None:
            prev, last_scene = anchors.get(scene), scene
        if not faces:
            picks.append((fi, None, 0))
            continue
        big = [f for f in faces if f[3] >= 0.45 * max(g[3] for g in faces)]
        f = min(faces, key=lambda g: abs((g[0] + g[2] / 2) - prev[0]) + abs((g[1] + g[3] / 2) - prev[1]))
        if abs((f[0] + f[2] / 2) - prev[0]) > 0.2 * W or abs((f[1] + f[3] / 2) - prev[1]) > 0.25 * H:
            picks.append((fi, None, len(big)))  # subject not found here; don't jump to someone else
            continue
        prev = (f[0] + f[2] / 2, f[1] + f[3] / 2)
        picks.append((fi, f, len(big)))
    return picks


def plan(analysis: dict, seg_bounds: list[int], ecfg: dict, out_w: int = 1080, out_h: int = 1920) -> dict:
    """Return per-frame crop instructions plus framing stats."""
    W, H, n = analysis["W"], analysis["H"], analysis["frames"]
    cuts = analysis["cuts"] + [n]
    picks = _pick_subject(analysis["samples"], analysis["cuts"], W, H)
    forced = ecfg.get("layout", "auto")
    zoom_amt = float(ecfg.get("punch_in_zoom", 1.0))

    scenes = []
    for a, b in zip(cuts, cuts[1:]):
        ps = [p for p in picks if a <= p[0] < b]
        with_face = [p for p in ps if p[1] is not None]
        presence = len(with_face) / max(1, len(ps))
        ratio = float(np.median([p[1][3] / H for p in with_face])) if with_face else 0.0
        if forced in ("track", "split", "center"):
            layout = forced
        elif presence < 0.3:
            layout = "center"
        elif ratio >= 0.11:
            layout = "track"
        else:
            layout = "split"
        scenes.append({"a": a, "b": b, "layout": layout, "presence": presence, "face_ratio": ratio,
                       "multi": sum(1 for p in ps if p[2] > 1) / max(1, len(ps))})

    # Per-frame face centre (interpolated within each scene, held at the edges).
    fx = np.full(n, np.nan); fy = np.full(n, np.nan); fh = np.full(n, np.nan)
    for sc in scenes:
        pts = [(p[0], p[1]) for p in picks if sc["a"] <= p[0] < sc["b"] and p[1] is not None]
        if not pts:
            continue
        idx = np.array([p[0] for p in pts])
        frames = np.arange(sc["a"], sc["b"])
        for arr, fn in ((fx, lambda f: f[0] + f[2] / 2), (fy, lambda f: f[1] + f[3] / 2), (fh, lambda f: f[3])):
            arr[sc["a"]:sc["b"]] = np.interp(frames, idx, np.array([fn(p[1]) for p in pts]))

    # Deadzone follow + smoothing -> natural camera operator feel.
    cam = np.full(n, W / 2)
    for sc in scenes:
        a, b = sc["a"], sc["b"]
        tgt = np.where(np.isnan(fx[a:b]), np.nanmean(fx[a:b]) if not np.all(np.isnan(fx[a:b])) else W / 2, fx[a:b])
        dz = 0.06 * H * 9 / 16
        c = tgt[0]
        path = np.empty(b - a)
        for k, t in enumerate(tgt):
            d = t - c
            if abs(d) > dz:
                c += (d - np.sign(d) * dz) * 0.12
            path[k] = c
        if len(path) > 5:
            sig = 6.0
            ker = np.exp(-0.5 * (np.arange(-18, 19) / sig) ** 2); ker /= ker.sum()
            padded = np.pad(path, 18, mode="edge")
            path = np.convolve(padded, ker, mode="same")[18:-18]
        cam[a:b] = path

    # Punch-in on alternate jump-cut segments (talking-head scenes only).
    zoom = np.ones(n)
    punch_frames = []
    for k, (s, e) in enumerate(zip(seg_bounds, seg_bounds[1:] + [n])):
        if k % 2 == 1 and e - s >= 45:
            zoom[s:e] = zoom_amt
            punch_frames.append(s)

    frames = []
    scene_of = np.zeros(n, dtype=int)
    for si, sc in enumerate(scenes):
        scene_of[sc["a"]:sc["b"]] = si
    inside = face_frames = 0
    face_bottoms, face_tops, upscale = [], [], []
    for i in range(n):
        sc = scenes[scene_of[i]]
        lay = sc["layout"]
        has_face = not np.isnan(fx[i]) and sc["presence"] > 0
        if lay == "track":
            z = zoom[i]
            ch = H / z
            cw = min(W, ch * out_w / out_h)
            x0 = float(np.clip(cam[i] - cw / 2, 0, W - cw))
            cy = fy[i] if has_face else H / 2
            y0 = float(np.clip(cy - ch * 0.36, 0, H - ch)) if z > 1 else 0.0
            frames.append(("track", (x0, y0, cw, ch)))
            if has_face:
                face_frames += 1
                half = (fh[i] if not np.isnan(fh[i]) else 0) / 2
                if x0 <= fx[i] - half * 0.8 and fx[i] + half * 0.8 <= x0 + cw:
                    inside += 1
                face_bottoms.append((fy[i] + half - y0) * out_h / ch)
                face_tops.append((fy[i] - half - y0) * out_h / ch)
        elif lay == "split":
            fcx = fx[i] if has_face else W * 0.8
            fcy = fy[i] if has_face else H * 0.8
            fsz = fh[i] if has_face and not np.isnan(fh[i]) else H * 0.08
            bh = out_h - TOP_H
            rh = min(H, max(fsz * 4.0, 0.28 * H))
            rw = min(W, rh * out_w / bh)
            rh = rw * bh / out_w
            bx = float(np.clip(fcx - rw / 2, 0, W - rw)); by = float(np.clip(fcy - rh * 0.45, 0, H - rh))
            tw = min(W, H * out_w / TOP_H)
            tcx = W / 2
            if bx < tcx + tw / 2 and bx + rw > tcx - tw / 2:  # keep the facecam out of the screen panel if possible
                tcx = (bx - tw / 2) if fcx > W / 2 else (bx + rw + tw / 2)
            tx = float(np.clip(tcx - tw / 2, 0, W - tw))
            frames.append(("split", (tx, 0.0, tw, tw * TOP_H / out_w), (bx, by, rw, rh)))
            if has_face:
                face_frames += 1; inside += 1
                upscale.append(out_w / rw)
        else:
            cw = min(W, H * out_w / out_h)
            frames.append(("center", ((W - cw) / 2, 0.0, cw, cw * out_h / out_w)))
    layouts = sorted({s["layout"] for s in scenes})
    punch_frames = [f for f in punch_frames if f < n and frames[f][0] == "track" and zoom_amt > 1.0]
    return {
        "frames": frames,
        "punch_frames": punch_frames,
        "scenes": scenes,
        "layouts": layouts,
        "face_presence": round(face_frames / max(1, n), 3),
        "face_in_frame": round(inside / max(1, face_frames), 3) if face_frames else 0.0,
        "multi_person": round(max((s["multi"] for s in scenes), default=0.0), 3),
        "face_bottom_p90": float(np.percentile(face_bottoms, 90)) if face_bottoms else None,
        "face_top_p10": float(np.percentile(face_tops, 10)) if face_tops else None,
        "scene_cuts": len(scenes) - 1,
        "facecam_upscale": round(float(np.median(upscale)), 2) if upscale else None,
    }


def compose(frame: np.ndarray, instr, out_w: int = 1080, out_h: int = 1920) -> np.ndarray:
    kind = instr[0]

    def grab(box, size):
        x, y, w, h = box
        crop = frame[int(round(y)):int(round(y + h)), int(round(x)):int(round(x + w))]
        interp = cv2.INTER_AREA if crop.shape[1] > size[0] else cv2.INTER_CUBIC
        return cv2.resize(crop, size, interpolation=interp)

    if kind == "split":
        top = grab(instr[1], (out_w, TOP_H))
        bot = grab(instr[2], (out_w, out_h - TOP_H))
        return np.vstack([top, bot])
    return grab(instr[1], (out_w, out_h))
