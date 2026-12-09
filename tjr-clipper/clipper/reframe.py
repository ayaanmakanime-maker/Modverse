"""Subject tracking and 9:16 reframing (OpenCV YuNet face detector, runs locally).

Layouts chosen per scene:
  track  - talking head: a 9:16 window follows the face with a deadzone + smoothing
           (a steady "operator" camera, not a jittery auto-crop).
  screen - small facecam over a screen share (default): the WHOLE trading screen, uncropped, on
           top so viewers see the chart context; the webcam overlay (auto-detected rectangle)
           enlarged below it; a blurred copy of the stream fills the background.
  split  - legacy: cropped screen on top, facecam below (edit.screen_layout = "split").
  center - no face found: static centre crop (clip flagged: TJR may not be on screen).
"""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from .util import ASSETS

TOP_H = 1150  # split layout: screen panel height (face panel gets the rest)

# screen layout geometry (1080x1920 canvas)
SCREEN_Y = 300      # top band above the screen holds the optional headline
CAM_H = 700         # webcam panel height, directly under the screen panel
HEADLINE_Y = 225    # centre of the headline band
BLUR_DIM = 0.42     # background brightness


def screen_geometry(W: int, H: int, out_w: int = 1080) -> dict:
    sh = int(round(out_w * H / W / 2) * 2)
    return {"screen_y": SCREEN_Y, "screen_h": sh, "cam_y": SCREEN_Y + sh, "cam_h": CAM_H,
            "subtitle_y": SCREEN_Y + sh - 20}


def _run(line, gap: int = 3) -> int:
    """Length of the run of True values from index 0, tolerating short gaps."""
    n, miss = 0, 0
    for i, v in enumerate(line):
        if v:
            n, miss = i + 1, 0
        else:
            miss += 1
            if miss > gap:
                break
    return n


def facecam_rect(median: np.ndarray, face, thr: int = 18):
    """Find the corner-anchored webcam overlay containing `face` (x, y, w, h) in a screen share,
    from straight edges of a median frame (the mouse cursor and moving candles vanish in the
    median). Returns (x, y, w, h) or None when no clean rectangle is found."""
    H, W = median.shape[:2]
    img = median.astype(np.int16)
    fx, fy, fw, fh = face
    cx, cy = fx + fw / 2, fy + fh / 2
    left, top = cx < W / 2, cy < H / 2
    if not left:  # flip so the overlay's corner is bottom-left
        img = img[:, ::-1]; fx = W - fx - fw
    if top:
        img = img[::-1]; fy = H - fy - fh
    dx = np.abs(img[:, 1:] - img[:, :-1]).max(axis=2) > thr
    best_x, best_run = None, 0
    for x in range(int(fx + fw), int(0.75 * W)):
        r = _run(dx[::-1, x])
        if r > best_run:
            best_x, best_run = x + 1, r
    if best_x is None:
        return None
    rw, rh = best_x, best_run
    y_top = H - rh
    if y_top < 2:
        return None
    top_frac = max(float(np.mean(np.abs(img[y] - img[y - 1]).max(axis=1)[:rw] > 10))
                   for y in range(max(1, y_top - 2), min(H, y_top + 3)))
    if not (top_frac >= 0.45 and rw > 2 * fw and rh > 1.5 * fh and rh >= 0.2 * H and y_top < fy
            and rw * rh < 0.5 * W * H):
        return None
    return (0 if left else W - rw, H - rh if not top else 0, rw, rh)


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
    action: list[tuple[int, float, float]] = []  # (frame, x of the on-screen action, energy) for no-face crops
    stills: list[tuple[int, np.ndarray]] = []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    still_every = max(sample_every, total // 24)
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
        if i % still_every == 0:
            stills.append((i, frame.copy()))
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
            if prev_gray is not None and cuts[-1] < i - sample_every:
                col = np.abs(gray - prev_gray).mean(axis=0)
                tot = float(col.sum())
                if tot > 0:
                    action.append((i, float((col * np.arange(len(col))).sum() / tot) / gs, tot / len(col)))
            prev_gray = gray
        i += 1
    cap.release()
    return {"W": W, "H": H, "frames": i, "cuts": cuts, "samples": samples, "stills": stills, "action": action}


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
        small_face = "screen" if ecfg.get("screen_layout", "full") == "full" else "split"
        face = tuple(np.median(np.array([p[1][:4] for p in with_face]), axis=0)) if with_face else None
        stills = [f for k, f in analysis.get("stills", []) if a <= k < b] or [f for _, f in analysis.get("stills", [])]
        overlay = None
        if face is not None and stills and ratio < 0.3:
            overlay = facecam_rect(np.median(np.stack(stills[:24]), axis=0).astype(np.uint8), face)
        if forced in ("track", "split", "center", "screen"):
            layout = forced
        elif presence < 0.3:
            layout = "screenonly" if small_face == "screen" and ratio < 0.11 else "center"
        elif overlay is not None:
            layout = small_face  # webcam overlay on a screen share, whatever the face size
        elif ratio >= 0.11:
            layout = "track"
        else:
            layout = small_face
        scenes.append({"a": a, "b": b, "layout": layout, "presence": presence, "face_ratio": ratio,
                       "face": face, "overlay": overlay,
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

    # Screen layout: subtle push-ins on the webcam panel (never the chart). Reactions (exclamations,
    # money lines, laughter) ease in to `reaction_zoom`; alternate jump-cut segments sit at a slight
    # punch so cuts read as deliberate. Eased over ~8 frames, no snapping.
    cam_zoom = np.ones(n)
    if ecfg.get("screen_punch"):
        sp = float(ecfg.get("screen_punch_zoom", 1.05))
        for k, (s, e) in enumerate(zip(seg_bounds, seg_bounds[1:] + [n])):
            if k % 2 == 1 and e - s >= 45:
                cam_zoom[s:e] = sp
        rz = float(ecfg.get("reaction_zoom", 1.12))
        for f in ecfg.get("reaction_frames", []):
            a, b = max(0, int(f) - 4), min(n, int(f) + 45)
            cam_zoom[a:b] = np.maximum(cam_zoom[a:b], rz)
        ker = np.ones(9) / 9
        cam_zoom = np.convolve(np.pad(cam_zoom, 4, mode="edge"), ker, mode="valid")[:n]

    geo = screen_geometry(W, H, out_w)
    cam_aspect = out_w / geo["cam_h"]
    cam_rects, sub_tops = [], []
    for sc in scenes:
        if sc["layout"] != "screen":
            sc["cam_box"] = None
            continue
        face, rect = sc["face"], sc["overlay"]
        if rect is None and face is not None:  # no clean overlay edge: a generous box around the face
            rh = min(H, max(face[3] * 3.6, 0.3 * H)); rw = min(W, rh * cam_aspect)
            rect = (float(np.clip(face[0] + face[2] / 2 - rw / 2, 0, W - rw)),
                    float(np.clip(face[1] + face[3] * 0.5 - rh * 0.48, 0, H - rh)), rw, rh)
            sc["cam_detect"] = "face box"
        else:
            sc["cam_detect"] = "overlay edges" if rect else None
        if rect is None:
            sc["cam_box"] = None
            continue
        rx, ry, rw, rh = rect
        # crop of the panel's aspect inside the overlay, centred on the face (static per scene)
        if rw / rh > cam_aspect:
            ch, cw = rh, rh * cam_aspect
        else:
            cw, ch = rw, rw / cam_aspect
        fcx = face[0] + face[2] / 2 if face is not None else rx + rw / 2
        fcy = face[1] + face[3] / 2 if face is not None else ry + rh / 2
        bx = float(np.clip(fcx - cw / 2, rx, rx + rw - cw))
        by = float(np.clip(fcy - ch * 0.45, ry, ry + rh - ch))
        sc["cam_box"] = (bx, by, cw, ch)
        cam_rects.append([round(float(v)) for v in rect])
        if face is not None:  # subtitles go on the wall above his head, never on the face or chart
            head_top = (face[1] - face[3] * 0.35 - by) * geo["cam_h"] / ch
            sub_tops.append(head_top)

    if sub_tops:  # centre of a ~130 px subtitle box, kept 25 px clear of the head
        geo["subtitle_y"] = int(geo["cam_y"] + float(np.clip(min(sub_tops) - 25 - 65, -30, 160)))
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
        elif lay == "screen" and sc.get("cam_box"):
            box = sc["cam_box"]
            z = float(cam_zoom[i])
            if z > 1.001:
                bx, by, bw, bh = box
                nw, nh = bw / z, bh / z
                cx = fx[i] if has_face else bx + bw / 2
                cy = (fy[i] if has_face else by + bh / 2)
                box = (float(np.clip(cx - nw / 2, bx, bx + bw - nw)), float(np.clip(cy - nh * 0.45, by, by + bh - nh)), nw, nh)
            # gameplay: leave the small webcam corner in the game (a flat patch would look broken)
            frames.append(("screen", box, sc.get("overlay") if ecfg.get("hide_cam_overlay", True) else None))
            if has_face:
                face_frames += 1; inside += 1
                upscale.append(out_w / sc["cam_box"][2])
        elif lay in ("screen", "screenonly"):
            frames.append(("screen", None))
        else:
            cw = min(W, H * out_w / out_h)
            frames.append(("center", ((W - cw) / 2, 0.0, cw, cw * out_h / out_w)))
    if ecfg.get("no_face_layout") == "motion_crop" and analysis.get("action"):
        frames = _motion_crop(frames, analysis, W, H, out_w, out_h)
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
        "facecam_rects": cam_rects,
        "screen": geo,
        "reaction_punches": int(len(ecfg.get("reaction_frames", []))) if ecfg.get("screen_punch") else 0,
    }


def _motion_crop(frames: list, analysis: dict, W: int, H: int, out_w: int, out_h: int) -> list:
    """Gameplay without a facecam: follow where the action is (frame-difference centroid) with a
    slow, dead-zoned 9:16 crop instead of letterboxing. Only frames that had no face are changed."""
    act = analysis["action"]
    n = len(frames)
    xs = np.interp(np.arange(n), [a[0] for a in act], [a[1] for a in act]) if len(act) > 1 else np.full(n, W / 2)
    en = np.interp(np.arange(n), [a[0] for a in act], [a[2] for a in act]) if len(act) > 1 else np.zeros(n)
    cw = min(W, H * out_w / out_h)
    cuts = set(analysis.get("cuts") or [])
    out, cx = [], W / 2
    for i, f in enumerate(frames):
        if f[0] not in ("center",) and not (f[0] == "screen" and f[1] is None):
            out.append(f)
            continue
        if i in cuts:
            cx = xs[i]  # new shot: jump straight to its action
        target = xs[i] if en[i] > 1.5 else cx  # still frames: hold position
        if abs(target - cx) > cw * 0.12:  # dead zone: ignore small jitter
            cx += (target - cx) * 0.06
        x0 = float(np.clip(cx - cw / 2, 0, W - cw))
        out.append(("center", (x0, 0.0, cw, cw * out_h / out_w)))
    return out


def compose(frame: np.ndarray, instr, out_w: int = 1080, out_h: int = 1920) -> np.ndarray:
    kind = instr[0]

    def grab(box, size):
        x, y, w, h = box
        crop = frame[int(round(y)):int(round(y + h)), int(round(x)):int(round(x + w))]
        interp = cv2.INTER_AREA if crop.shape[1] > size[0] else cv2.INTER_CUBIC
        return cv2.resize(crop, size, interpolation=interp)

    if kind == "screen":
        return compose_screen(frame, instr[1], out_w, out_h, instr[2] if len(instr) > 2 else None)
    if kind == "split":
        top = grab(instr[1], (out_w, TOP_H))
        bot = grab(instr[2], (out_w, out_h - TOP_H))
        return np.vstack([top, bot])
    return grab(instr[1], (out_w, out_h))


def _blur_bg(frame: np.ndarray, out_w: int, out_h: int) -> np.ndarray:
    h, w = frame.shape[:2]
    sw = max(8, int(round(h * out_w / out_h)))
    x0 = (w - sw) // 2
    small = cv2.resize(frame[:, max(0, x0):x0 + sw], (out_w // 12, out_h // 12), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 3.0)
    return cv2.convertScaleAbs(cv2.resize(small, (out_w, out_h), interpolation=cv2.INTER_LINEAR), alpha=BLUR_DIM)


def hide_overlay(frame: np.ndarray, rect) -> np.ndarray:
    """Copy of the frame with the webcam overlay filled in the screen's own background colour, so his
    face isn't shown twice. Nothing is invented: the overlay already hid that corner on the stream."""
    h, w = frame.shape[:2]
    x, y, rw, rh = (int(round(v)) for v in rect)
    x0, y0, x1, y1 = max(0, x - 2), max(0, y - 2), min(w, x + rw + 2), min(h, y + rh + 2)
    strips = []
    if y0 >= 8:
        strips.append(frame[y0 - 8:y0 - 2, x0:x1].reshape(-1, 3))
    if x1 <= w - 8:
        strips.append(frame[y0:y1, x1 + 2:x1 + 8].reshape(-1, 3))
    if x0 >= 8:
        strips.append(frame[y0:y1, x0 - 8:x0 - 2].reshape(-1, 3))
    fill = np.median(np.concatenate(strips), axis=0) if strips else np.array([255, 255, 255])
    out = frame.copy()
    out[y0:y1, x0:x1] = fill.astype(np.uint8)
    return out


def compose_screen(frame: np.ndarray, cam_box, out_w: int = 1080, out_h: int = 1920, overlay=None) -> np.ndarray:
    """Whole trading screen on top, enlarged webcam below, blurred backdrop. The small webcam
    overlay inside the screen is hidden so his face appears once."""
    h, w = frame.shape[:2]
    g = screen_geometry(w, h, out_w)
    canvas = _blur_bg(frame, out_w, out_h)
    shown = hide_overlay(frame, overlay) if (overlay is not None and cam_box is not None) else frame
    scr = cv2.resize(shown, (out_w, g["screen_h"]), interpolation=cv2.INTER_AREA if w > out_w else cv2.INTER_CUBIC)
    if cam_box is None:  # no webcam in view: centre the screen
        y = (out_h - g["screen_h"]) // 2
        canvas[y:y + g["screen_h"]] = scr
        return canvas
    canvas[g["screen_y"]:g["screen_y"] + g["screen_h"]] = scr
    x, y, cw, ch = cam_box
    crop = frame[int(round(y)):int(round(y + ch)), int(round(x)):int(round(x + cw))]
    cam = cv2.resize(crop, (out_w, g["cam_h"]), interpolation=cv2.INTER_LANCZOS4)
    if out_w / max(1.0, cw) > 1.5:  # gentle unsharp mask to offset the upscale softness
        blur = cv2.GaussianBlur(cam, (0, 0), 2.0)
        cam = cv2.addWeighted(cam, 1.35, blur, -0.35, 0)
    canvas[g["cam_y"]:g["cam_y"] + g["cam_h"]] = cam
    return canvas
