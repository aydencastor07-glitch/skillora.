# BVH CMU -> « prise » : tout le corps + le VRAI déplacement (x, z) et le vrai cap, pour que les pieds ne glissent pas.
# usage : bvh2prise.py sortie.json nom=fichier.bvh:debut:fin[:miroir] ...   (un seul fichier pour toutes les prises)
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bvh2clip import parse, world_rots, rest_hip, MAP, NAMES
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
FPS = 30
def prise(path, t0, t1, miroir=False):
    joints, ft, data = parse(path); hh = rest_hip(joints); st = 1 / FPS / ft; n = int((min(t1, (len(data) - 1) * ft) - t0) * FPS)
    d = data[[int(round(t0 / ft + i * st)) for i in range(n)]]; R, P = world_rots(joints, d); p = P['root'] / hh
    fw = R['Hips'].apply([0, 0, 1]); mv = p[min(n - 1, 12), [0, 2]] - p[0, [0, 2]]
    cap = np.arctan2(mv[0], mv[1]) if np.linalg.norm(mv) > 0.35 else np.arctan2(fw[:12, 0].mean(), fw[:12, 2].mean())
    Y = Rot.from_euler('y', -cap); by = {j['name']: j for j in joints if j['name']}; child = {j['parent']: j['name'] for j in joints if j['name'] and j['parent']}; Q = []
    for k in NAMES:
        r = Y * R[MAP[k]]
        if k in ('lThigh', 'rThigh', 'lCalf', 'rCalf'):
            o = by[child[MAP[k]]]['off']; v = np.array([o[0], o[1], 0]); r = r * Rot.align_vectors([v / np.linalg.norm(v)], [[0, -1, 0]])[0]
        Q.append(r.as_quat())
    q = np.stack(Q, 1); pp = Y.apply(np.c_[p[:, 0] - p[0, 0], p[:, 1] * 0, p[:, 2] - p[0, 2]]); pp[:, 1] = p[:, 1] - 1
    if miroir:
        q = q[:, [NAMES.index(('r' if a[0] == 'l' else 'l') + a[1:]) if a[0] in 'lr' and a[1:2].isupper() else i for i, a in enumerate(NAMES)]] * [1, -1, -1, 1]; pp[:, 0] *= -1
    for b in range(q.shape[1]):
        for f in range(1, n):
            if np.dot(q[f, b], q[f - 1, b]) < 0: q[f, b] *= -1
    return dict(fps=FPS, names=NAMES, frames=n, q=[round(float(x), 4) for x in q.reshape(-1)], p=[round(float(x), 4) for x in pp.reshape(-1)], loop=False)
if __name__ == '__main__':
    out = {}
    for a in sys.argv[2:]:
        nom, r = a.split('=', 1); x = r.split(':'); out[nom] = prise(x[0], float(x[1]), float(x[2]), len(x) > 3)
        c = out[nom]; pz = np.array(c['p']).reshape(-1, 3); print(f"{nom:10s} {c['frames']/FPS:5.2f} s  avance {np.linalg.norm(pz[-1,[0,2]]):5.2f}  hauteur {pz[:,1].min():.2f}..{pz[:,1].max():.2f}")
    json.dump(out, open(sys.argv[1], 'w')); print(round(os.path.getsize(sys.argv[1]) / 1e3), 'ko')
