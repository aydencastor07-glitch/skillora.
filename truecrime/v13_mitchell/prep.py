#!/usr/bin/env python3
"""Vraie vidéo (15 s → photo) -> tmp/clean.mp4 : sous-titres d'origine effacés / floutés, MIROIR, badge « CRIMINALS » sur leur logo ; et tmp/photo.png : sa photo sans sous-titres (recomposée à partir de plusieurs images, rien d'inventé)."""
import os, json, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 1080, 1920; S0, S1 = json.load(open('audio/reperes.json'))['src']; X0, X1, Y0, Y1 = 180, 900, 1200, 1390
def lire(a, d, fps=30):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', '%.3f' % a, '-t', '%.3f' % d, '-i', 'ref/source.mp4', '-vf', 'fps=%g' % fps, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: return
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
def masque(im):
    """boîte du sous-titre d'origine : lettres blanches entourées de noir pur"""
    r = im[Y0:Y1, X0:X1]; m, l = r.max(2), r.min(2); noir = (m < 26).astype(np.uint8); bl = (l > 120).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(bl); g = np.zeros_like(bl)
    for i in range(1, nb):
        x, y, w, h, a = st[i]
        if w > 60 or h > 45 or a < 6: continue
        c = (lab[max(0, y - 9):y + h + 9, max(0, x - 9):x + w + 9] == i).astype(np.uint8); an = cv2.dilate(c, np.ones((15, 15), np.uint8)) & ~cv2.dilate(c, np.ones((7, 7), np.uint8)); t = (noir | bl)[max(0, y - 9):y + h + 9, max(0, x - 9):x + w + 9]
        if an.sum() and (t & an).sum() / an.sum() > .93: g[y:y + h, x:x + w] = 1
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((5, 45), np.uint8)); g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((9, 30), np.uint8))
    return cv2.dilate(g, np.ones((47, 105), np.uint8))
def efface(im, m):
    r = im[Y0:Y1, X0:X1]; k = 4; h, w = m.shape; s = cv2.resize(r, (w // k, h // k), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (w // k, h // k), interpolation=cv2.INTER_NEAREST); ms = cv2.dilate(ms, np.ones((3, 3), np.uint8)); z = cv2.inpaint(s, ms, 5, cv2.INPAINT_TELEA).astype(np.float32)
    for _ in range(40): b = cv2.blur(z, (5, 5)); z[ms > 0] = b[ms > 0]
    f = cv2.resize(z, (w, h), interpolation=cv2.INTER_CUBIC); al = np.maximum(cv2.GaussianBlur(cv2.dilate(m, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 6), m)[..., None]; im[Y0:Y1, X0:X1] = np.clip(r * (1 - al) + f * al, 0, 255)
def badge():
    b = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', 84); x = (W - 470, 216, W - 154, 498); d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] - q[0]) / 2, (x[1] + x[3] - q[3] - q[1]) / 2), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
def photo():
    F = [f for a, d in ((38.75, 9.6), (86.4, 5)) for f in lire(a, d, 5)]; ref = min(range(len(F)), key=lambda i: 0 if i == 14 else 1); R = F[ref]; o = cv2.SIFT_create(4000); bf = cv2.BFMatcher(); lo = np.ones((H, W), np.uint8) * 255; lo[200:500, 130:500] = 0; lo[1200:1390, 180:900] = 0; kr, dr = o.detectAndCompute(cv2.cvtColor(R, 6), lo); P, V = [], []
    for f in F:
        k, d = o.detectAndCompute(cv2.cvtColor(f, 6), lo); g = [a for a, b in bf.knnMatch(d, dr, k=2) if a.distance < .7 * b.distance]
        if len(g) < 30: continue
        A, inl = cv2.estimateAffinePartial2D(np.float32([k[a.queryIdx].pt for a in g]), np.float32([kr[a.trainIdx].pt for a in g]), ransacReprojThreshold=2); m = np.ones((H, W), np.uint8); q = cv2.dilate(masque(f), np.ones((9, 9), np.uint8)); m[Y0:Y1, X0:X1] = 1 - q; m[205:500, 135:480] = 0
        P.append(cv2.warpAffine(f, A, (W, H), flags=cv2.INTER_LANCZOS4)); V.append(cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_NEAREST)); 
    P, V = np.array(P), np.array(V).astype(bool); out = np.zeros((H, W, 3), np.uint8); n = V.sum(0)
    for y in range(0, H, 60): a = np.ma.array(P[:, y:y + 60], mask=np.repeat(~V[:, y:y + 60, :, None], 3, 3)); out[y:y + 60] = np.ma.median(a, axis=0).filled(0).astype(np.uint8)
    print('photo', len(P), 'images, pixels sans donnée', (n == 0).sum(), 'zone', np.argwhere(n == 0).min(0) if (n == 0).any() else '', np.argwhere(n == 0).max(0) if (n == 0).any() else ''); cv2.imwrite('tmp/manque.png', ((n == 0) * 255).astype(np.uint8)); cv2.imwrite('tmp/photo.png', out)
if __name__ == '__main__':
    if 'photo' in sys.argv: photo(); sys.exit()
    B = badge(); al = B[..., 3:] / 255.0; ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'tmp/clean.mp4'], stdin=subprocess.PIPE); n = 0; vides = []; der = None
    for im in lire(S0, S1 - S0):
        m = masque(im)
        if m.sum() < 3000: vides.append(n); m = der if der is not None else m
        der = m; efface(im, m); im = cv2.flip(im, 1); bb = slice(210, 505), slice(600, 935); im[bb] = im[bb] * (1 - al[bb]) + B[bb][..., 2::-1] * al[bb]; ff.stdin.write(im.tobytes()); n += 1
    ff.stdin.close(); ff.wait(); print('images', n, 'sans boîte', len(vides), vides[:40])
