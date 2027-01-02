# Enchaîne des prises CMU en une seule suite continue (corps entier + déplacement réel), raccords calés sur la pose la plus proche.
# un nom terminé par | = course en ligne droite (chaque prise est remise dans l'axe +Z)
# usage : suite.py sortie.json [nom fichier.bvh:debut:fin[:m] fichier.bvh:debut:fin[:m] ... ;] ...
import sys, json, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bvh2prise import prise, FPS, NAMES
from scipy.spatial.transform import Rotation as Rot
CLE = [NAMES.index(n) for n in ('lThigh', 'rThigh', 'lCalf', 'rCalf', 'lUp', 'rUp', 'lFoot', 'rFoot')]
def charge(r):
    x = r.split(':'); c = prise(x[0], max(0.04, float(x[1])), float(x[2]), len(x) > 3 and 'm' in x[3]); return np.array(c['q']).reshape(c['frames'], len(NAMES), 4), np.array(c['p']).reshape(-1, 3)
def cap(q, i): f = Rot.from_quat(q[max(0, i - 2):i + 3, 0]).apply([0, 0, 1]).mean(0); return np.arctan2(f[0], f[2])
def route(p, i):   # direction de déplacement autour de l'image i (None si presque arrêté)
    a, b = max(0, i - 4), min(len(p) - 1, i + 4); d = p[b, [0, 2]] - p[a, [0, 2]]; return np.arctan2(d[0], d[1]) if np.linalg.norm(d) > 0.10 else None
def net(p): return np.arctan2(p[-1, 0] - p[0, 0], p[-1, 2] - p[0, 2])
def droite(S): q, p = S; Y = Rot.from_euler('y', -net(p)); return np.stack([(Y * Rot.from_quat(q[:, k])).as_quat() for k in range(len(NAMES))], 1), Y.apply(p)
def colle(A, B, fen=14, n=9, droit=False):
    qa, pa = A; qb, pb = B; best = None; va = np.gradient(pa, axis=0); vb = np.gradient(pb, axis=0)
    for i in range(max(3, len(qa) - fen), len(qa) - 1):
        ra = route(pa, i); ra = cap(qa, i) if ra is None else ra
        for j in range(1, min(fen + 6, len(qb) - 4)):
            rb = route(pb, j); rb = cap(qb, j) if rb is None else rb; ang = 0 if droit else ra - rb; Y = Rot.from_euler('y', ang)
            e = (Rot.from_quat(qa[i, CLE]).inv() * (Y * Rot.from_quat(qb[j, CLE]))).magnitude().sum(); e += 6 * abs(pa[i, 1] - pb[j, 1]) + 8 * np.linalg.norm(va[i] - Y.apply(vb[j]))
            # vitesse angulaire des cuisses : même phase de la foulée
            da = (Rot.from_quat(qa[i, CLE[:2]]).inv() * Rot.from_quat(qa[i + 1, CLE[:2]])).as_rotvec(); db = (Rot.from_quat(qb[j, CLE[:2]]).inv() * Rot.from_quat(qb[j + 1, CLE[:2]])).as_rotvec(); e += 5 * np.abs(da - db).sum()
            if best is None or e < best[0]: best = (e, i, j, ang)
    e, i, j, y = best; Y = Rot.from_euler('y', y); qb = np.stack([(Y * Rot.from_quat(qb[j:, k])).as_quat() for k in range(len(NAMES))], 1); pb = Y.apply(pb[j:]); dy = pa[i, 1] - pb[0, 1]
    pb = pb - [pb[0, 0], 0, pb[0, 2]] + [pa[i, 0], 0, pa[i, 2]]
    for k in range(len(NAMES)):
        off = (Rot.from_quat(qa[i, k]) * Rot.from_quat(qb[0, k]).inv()).as_rotvec()
        for f in range(min(n, len(qb))): w = 1 - f / n; w = w * w * (3 - 2 * w); qb[f, k] = (Rot.from_rotvec(off * w) * Rot.from_quat(qb[f, k])).as_quat()
    for f in range(min(n, len(pb))): w = 1 - f / n; pb[f, 1] += dy * w * w * (3 - 2 * w)
    return (np.r_[qa[:i], qb], np.r_[pa[:i], pb]), e, i
def suite(L, droit=False):
    ch = (lambda r: droite(charge(r))) if droit else charge; S = ch(L[0]); J = []
    for r in L[1:]: S, e, i = colle(S, ch(r), droit=droit); J.append((round(i / FPS, 2), round(float(e), 1)))
    q, p = S; p = p - [p[0, 0], 0, p[0, 2]]
    for b in range(q.shape[1]):
        for f in range(1, len(q)):
            if np.dot(q[f, b], q[f - 1, b]) < 0: q[f, b] *= -1
    return q, p, J
if __name__ == '__main__':
    out = {}; L = []
    if os.path.exists(sys.argv[1]): out = json.load(open(sys.argv[1]))
    for a in sys.argv[2:] + [';']:
        if a != ';': L.append(a); continue
        if not L: continue
        dr = L[0].endswith('|'); L[0] = L[0].rstrip('|'); q, p, J = suite(L[1:], dr); out[L[0]] = dict(fps=FPS, names=NAMES, frames=len(q), q=[round(float(x), 4) for x in q.reshape(-1)], p=[round(float(x), 4) for x in p.reshape(-1)], loop=False, raccords=J)
        d = p[-1]; print(f'{L[0]:12s} {len(q)/FPS:5.2f} s  fin x {d[0]:5.2f} z {d[2]:5.2f}  raccords (t, écart) {J}'); L = []
    json.dump(out, open(sys.argv[1], 'w')); print(round(os.path.getsize(sys.argv[1]) / 1e3), 'ko', list(out))
