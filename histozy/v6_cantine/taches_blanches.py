"""Cherche les taches blanches qui n'existent que sur une seule image (pixels brûlés étalés par le flou). usage : taches_blanches.py video.mp4"""
import subprocess, sys, numpy as np
from scipy import ndimage as nd
W, H = 540, 960; p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', sys.argv[1], '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
F = []; n = 0; R = []
def test(a, b, c, i):
    if abs(b.mean() - a.mean()) > 25 or abs(b.mean() - c.mean()) > 25: pass
    vm = nd.maximum_filter(np.maximum(a, c), 7); d = (b > 170) & (b - vm > 45); lab, k = nd.label(d)
    if not k: return
    s = nd.sum(d, lab, range(1, k + 1)); g = [int(x) for x in s if x >= 6]
    if g and d.mean() < 0.02: j = int(np.argmax(s)) + 1; y, x = nd.center_of_mass(d, lab, j); R.append((i, len(g), max(g), int(x * 2), int(y * 2)))
while True:
    q = p.stdout.read(W * H)
    if len(q) < W * H: break
    F.append(np.frombuffer(q, np.uint8).reshape(H, W).astype(np.int16)); n += 1
    if len(F) == 3: test(*F, n - 2); F.pop(0)
for r in R: print('image %d (%.2f s) : %d taches, max %d px en (%d, %d)' % (r[0], r[0] / 30, *r[1:]))
print(len(R), 'images suspectes sur', n)
