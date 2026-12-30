#!/usr/bin/env python3
"""Reconstitue les deux photos (Kevin, Lisa-Marie) sans le logo ni les sous-titres de la vidéo d'origine : les images zooment / glissent, donc ce qui est caché dans l'une est visible dans une autre. → ../moteur/pead_img/kevin.jpg, lisa.jpg"""
import os, subprocess, numpy as np, cv2
os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H = 576, 1024
def lire(a, b, v=3): r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-to', str(b), '-i', 'src/orig.mp4', '-vf', f'fps={v}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout; return list(np.frombuffer(r, np.uint8).reshape(-1, H, W, 3))
def masque(f):
    m = np.ones((H, W), np.uint8) * 255; m[112:272, 78:252] = 0; r = (f[650:745].max(2) < 14).astype(np.uint8); r[:, :150] = r[:, 430:] = 0; r = cv2.dilate(cv2.morphologyEx(r, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)), np.ones((11, 11), np.uint8)); m[650:745][r > 0] = 0; m[:4] = m[-4:] = 0; m[:, :4] = m[:, -4:] = 0; return m
def recon(F, ref, nom, marge, ech=1.6):
    s = cv2.SIFT_create(4000); G = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in F]; Mk = [masque(f) for f in F]; K = [s.detectAndCompute(g, m) for g, m in zip(G, Mk)]; bf = cv2.BFMatcher()
    CW, CH = int((W + 2 * marge) * ech), int((H + 2 * marge) * ech); A = np.array([[ech, 0, marge * ech], [0, ech, marge * ech], [0, 0, 1]], np.float64); S = []; P = []
    for i in range(len(F)):
        q = [a for a, b in bf.knnMatch(K[i][1], K[ref][1], k=2) if a.distance < .7 * b.distance]
        if len(q) < 40: continue
        M, inl = cv2.estimateAffinePartial2D(np.float32([K[i][0][a.queryIdx].pt for a in q]), np.float32([K[ref][0][a.trainIdx].pt for a in q]), ransacReprojThreshold=2.0)
        if M is None or inl.sum() < 40: continue
        T = (A @ np.vstack([M, [0, 0, 1]]))[:2]; w = cv2.warpAffine(F[i], T, (CW, CH), flags=cv2.INTER_LANCZOS4); m = cv2.warpAffine(cv2.erode(Mk[i], np.ones((13, 13), np.uint8)), T, (CW, CH), flags=cv2.INTER_NEAREST); S.append(w); P.append(m > 0); print(i, len(q), int(inl.sum()), round(float(np.hypot(M[0, 0], M[1, 0])), 3), M[:, 2].round(1))
    S, P = np.array(S), np.array(P); out = np.zeros((CH, CW, 3), np.float32); c = P.sum(0)
    for y in range(0, CH, 64): a = np.ma.array(S[:, y:y + 64].astype(np.float32), mask=np.repeat(~P[:, y:y + 64, :, None], 3, 3)); out[y:y + 64] = np.ma.median(a, 0).filled(0)
    cv2.imwrite(f'tmp/{nom}_trous.jpg', (c == 0).astype(np.uint8) * 255); cv2.imwrite(f'tmp/{nom}.png', out.clip(0, 255).astype(np.uint8)); print(nom, CW, CH, 'trous', (c == 0).mean().round(3))
recon(lire(10.1, 22.2) + lire(68.4, 73.7) + lire(10.02, 10.5, 12) + lire(22.0, 22.3, 15), 15, 'kevin', 60)
recon(lire(22.5, 30.9) + lire(62.0, 68.1), 5, 'lisa', 60)

for n, x0, x1, y0, y1 in [('kevin', 100, 1004, 104, 1500), ('lisa', 6, 1000, 125, 1700)]:
    a = cv2.imread(f'tmp/{n}.png')[y0:y1, x0:x1]; m = (cv2.imread(f'tmp/{n}_trous.jpg', 0)[y0:y1, x0:x1] > 127).astype(np.uint8); m = cv2.dilate(m, np.ones((5, 5), np.uint8)); a = cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA)
    if n == 'lisa':   # le bord des cheveux caché par le logo : prolongé avec la mèche juste en dessous
        y0_, x0_, dy = 165, 255, 235; M = np.zeros(a.shape[:2], np.float32); M[y0_:y0_ + 245, x0_:x0_ + 150] = 1; M = cv2.GaussianBlur(M, (0, 0), 7)[..., None]; a = (a * (1 - M) + np.roll(a, -dy, 0) * M).astype(np.uint8)
    cv2.imwrite(f'../moteur/pead_img/{n}.jpg', a, [cv2.IMWRITE_JPEG_QUALITY, 95])
