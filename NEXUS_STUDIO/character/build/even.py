"""Step 1b: even triangles (no slivers), borders kept. usage: even.py hoodie trousers"""
import sys, os, numpy as np, pymeshlab as ml; D = os.path.dirname(os.path.abspath(__file__)) + "/"
for w in sys.argv[1:]:
    d = np.load(D + w + ".npz"); m = ml.MeshSet(); m.add_mesh(ml.Mesh(d["v"], d["t"])); m.meshing_merge_close_vertices(threshold=ml.PureValue(4e-4)); m.meshing_repair_non_manifold_edges(); m.meshing_repair_non_manifold_vertices()
    m.meshing_isotropic_explicit_remeshing(iterations=6, targetlen=ml.PureValue(.0065), featuredeg=60); c = m.current_mesh(); v, t = c.vertex_matrix(), c.face_matrix(); e = np.linalg.norm(v[t[:, 0]] - v[t[:, 1]], axis=1); np.savez(D + w + "_even.npz", v=v, t=t); print(w, v.shape, t.shape, "edge mm", (e.min() * 1000).round(2), (e.mean() * 1000).round(2), (e.max() * 1000).round(2))
