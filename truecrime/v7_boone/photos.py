#!/usr/bin/env python3
"""Vraies photos de l'affaire : logo et textes incrustés retirés en combinant les images (la photo zoome, pas l'incrustation). usage : photos.py nom début fin"""
import sys, os, subprocess, numpy as np, cv2
os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H = 576, 1024; nom, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(b - a), '-i', 'src/orig.mp4', '-vf', 'fps=8', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); vis = np.full((H, W), 255, np.uint8); vis[104:280, 72:262] = 0
def cache(im):
    v = vis.copy(); n = (im[615:745].max(axis=2) < 18).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(n)
    for x, y, w, h, s in st[1:]:
        if w > 40 and h > 12 and s > 400 and abs(x + w / 2 - W / 2) < 110: v[615 + max(0, y - 6):615 + y + h + 7, max(0, x - 7):x + w + 8] = 0
    return v
K = 2; o = cv2.SIFT_create(4000); m = cv2.BFMatcher(); r = int(sys.argv[4]) if len(sys.argv) > 4 else 0; g = lambda i: cv2.cvtColor(F[i], cv2.COLOR_BGR2GRAY); kr, dr = o.detectAndCompute(g(r), cache(F[r])); S = np.diag([K, K, 1.0]); C = []; V = []
for i in range(0, len(F)):
    v = cache(F[i])
    if i == r: M = np.eye(3)
    else:
        k, d = o.detectAndCompute(g(i), v); q = [x for x, y in m.knnMatch(d, dr, k=2) if x.distance < .7 * y.distance]
        if len(q) < 12: continue
        A, ok = cv2.estimateAffinePartial2D(np.float32([k[z.queryIdx].pt for z in q]), np.float32([kr[z.trainIdx].pt for z in q]), ransacReprojThreshold=1.5)
        if A is None or ok.sum() < 10: continue
        M = np.vstack([A, [0, 0, 1]])
    v[:4] = v[-4:] = 0; v[:, :4] = v[:, -4:] = 0; C.append(cv2.warpPerspective(F[i], S @ M, (W * K, H * K), flags=cv2.INTER_CUBIC)); V.append(cv2.warpPerspective(cv2.erode(v, np.ones((3, 3))), S @ M, (W * K, H * K)) > 250)
C = np.array(C); V = np.array(V); out = np.zeros((H * K, W * K, 3), np.uint8); trou = np.zeros((H * K, W * K), np.uint8)
for y in range(0, H * K, 64):
    c = C[:, y:y + 64].astype(np.float32); c[~V[:, y:y + 64]] = np.nan
    import warnings; warnings.simplefilter('ignore'); z = np.nanmedian(c, axis=0); trou[y:y + 64] = np.isnan(z[..., 0]); out[y:y + 64] = np.nan_to_num(z).astype(np.uint8)
int_ = trou[200:1600, 60:1000].mean(); out = cv2.inpaint(out, trou, 5, cv2.INPAINT_TELEA) if trou.any() else out; cv2.imwrite('../moteur/boone_img/%s.jpg' % nom, out, [cv2.IMWRITE_JPEG_QUALITY, 92]); print(nom, len(C), '/', len(F), 'trou central %.3f' % int_)
