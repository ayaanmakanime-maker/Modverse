"""Second step of the hoodie: simulated movement + sculpted clothes -> out_folder/<part>.pc2 for the renderer and sim.npz (float16) for preview and shadows.   usage: cloth2_post.py out_folder [amount .8] [keep]"""
import sys, os, time, numpy as np, scipy.sparse as sp; from scipy.ndimage import gaussian_filter1d as gf
PARTS = ("pocket", "seams", "stitches", "N insignia"); nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
def write_pc2(path, a):
    with open(path, "wb") as f: f.write(b"POINTCACHE2\0" + np.array([1, a.shape[1]], "<i4").tobytes() + np.array([0, 1], "<f4").tobytes() + np.array([len(a)], "<i4").tobytes()); f.write(a.astype("<f4").tobytes())
def post(out, AMT=.80, keep=False):
    t0 = time.time(); z = np.load(out + "/raw.npz"); A, v, f, tri = z["A"], z["v"], z["f"], z["tri"]; B = {k[2:]: z[k] for k in z.files if k.startswith("B|")}; N, n = len(A), len(v)
    e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]), axis=1), axis=0); e = e[e[:, 0] != e[:, 1]]
    M = sp.coo_matrix((np.ones(2 * len(e), np.float32), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); M = sp.diags(1 / np.maximum(np.asarray(M.sum(1)).ravel(), 1)) @ M; L = (sp.identity(n) * .5 + M * .5).astype(np.float32).tocsr()
    Q = (A - B["hoodie"]).transpose(1, 0, 2).reshape(n, -1)
    for _ in range(3): Q = L @ Q
    Qs = Q.copy()
    for _ in range(40): Qs = L @ Qs
    un_ = lambda q: gf(q.reshape(n, N, 3).transpose(1, 0, 2), .55, axis=0, mode="nearest") if N > 3 else q.reshape(n, N, 3).transpose(1, 0, 2)
    Q, Qs = un_(Q) * AMT, un_(Qs) * AMT; lim = .075; l = np.linalg.norm(Q, axis=2, keepdims=True); Q *= np.minimum(1, lim / np.maximum(l, 1e-6)); H_out = B["hoodie"] + Q; write_pc2(out + "/hoodie.pc2", H_out); store = {"hoodie": H_out.astype(np.float16)}
    for p in PARTS:
        pv, ti, q = z["pv|" + p], z["ti|" + p], z["q|" + p]; T3 = tri[ti]; e0, e1, e2 = v[T3[:, 1]] - v[T3[:, 0]], v[T3[:, 2]] - v[T3[:, 0]], q - v[T3[:, 0]]; d00, d01, d11, d20, d21 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1), (e2 * e0).sum(1), (e2 * e1).sum(1); de = d00 * d11 - d01 * d01 + 1e-18; vv, ww = (d11 * d20 - d01 * d21) / de, (d00 * d21 - d01 * d20) / de; Bc = np.c_[1 - vv - ww, vv, ww]
        U = Qs if p == "pocket" else Q; o_ = B[p] + (U[:, T3] * Bc[None, :, :, None]).sum(2).astype(np.float32)
        if p == "pocket":                                                                         # the hoodie below never comes through the pocket: lift it where the fine folds are higher than the smooth ones
            fine = ((Q - Qs)[:, T3] * Bc[None, :, :, None]).sum(2); nr = nrm(pv - q + 1e-9); rel = (fine * nr[None]).sum(2); o_ += (np.clip(rel, 0, .02)[..., None] * nr[None]).astype(np.float32)
        write_pc2(f"{out}/{p}.pc2", o_)
        if p != "stitches": store[p] = o_.astype(np.float16)
    np.savez(out + "/sim.npz", **store); print("done", os.path.basename(out), f"{time.time()-t0:.0f} s, fabric moves up to {np.linalg.norm(Q, axis=2).max()*100:.1f} cm, mean {np.linalg.norm(Q, axis=2).mean()*1000:.1f} mm", flush=True)
    z.close()
    if not keep: os.remove(out + "/raw.npz")
if __name__ == "__main__": post(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else .80, "keep" in sys.argv)
