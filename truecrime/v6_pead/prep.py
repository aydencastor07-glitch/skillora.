#!/usr/bin/env python3
"""Vraie vidéo -> tmp/clean.mp4 : sous-titres et incrustations d'origine effacés, visage ensanglanté flouté et rouge éteint (avertissement TikTok),
image en MIROIR, badge « CRIMINALS » seul."""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H, DUREE = 576, 1024, 31.0                          # seules les 31 premières secondes servent
badge = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(badge)
f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', 52)
box = (W - 251, 117, W - 82, 267)
d.rectangle(box, fill=(8, 8, 8, 255))
bb = f.getbbox('CRIMINALS'); d.text(((box[0] + box[2] - (bb[2] - bb[0])) / 2 - bb[0], (box[1] + box[3] - (bb[3] - bb[1])) / 2 - bb[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255))
B = np.array(badge); Ba = B[..., 3:] / 255.0; Bc = B[..., 2::-1]
# visage suivi à la main : (temps, x, y, rayon) dans l'image d'origine réduite à 278 px de large
K = 576 / 278
SUIVI = [[(0, 172, 238, 21), (.38, 143, 242, 21), (.6, 136, 243, 21), (1.0, 103, 256, 21), (1.4, 70, 290, 21), (1.8, 17, 352, 22), (2.15, -20, 400, 22)],
         [(2.155, 181, 108, 11), (2.6, 182, 126, 12), (3.0, 176, 130, 13), (3.4, 170, 145, 14), (3.8, 174, 160, 15), (4.2, 172, 180, 16), (4.6, 149, 200, 17), (5.0, 118, 217, 19), (5.4, 108, 252, 21), (5.8, 116, 310, 26), (6.2, 184, 395, 33), (6.5, 230, 480, 36), (6.71, 250, 540, 36)],
         [(6.72, 183, 126, 16), (6.84, 176, 130, 17), (7.0, 162, 146, 17), (7.4, 125, 150, 15), (7.8, 97, 160, 16), (8.2, 93, 165, 17), (8.6, 115, 200, 20), (9.0, 162, 245, 25), (9.4, 179, 330, 34), (9.7, 215, 430, 38), (9.99, 240, 520, 40)]]
def visage(t):
    for s in SUIVI:
        if s[0][0] - .002 <= t <= s[-1][0] + .008:
            T = [q[0] for q in s]; return [float(np.interp(t, T, [q[i] for q in s])) * K for i in (1, 2, 3)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-t', str(DUREE), '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', 'tmp/clean.mp4'], stdin=subprocess.PIPE)
n = k = 0
while True:
    brut = dec.stdout.read(W * H * 3)
    if len(brut) < W * H * 3: break
    im = np.frombuffer(brut, np.uint8).reshape(H, W, 3).copy(); t = n / 30
    mask = np.zeros((H, W), np.uint8)
    roi = im[640:780]                                   # zone des sous-titres d'origine
    noir = cv2.dilate((roi.max(axis=2) < 12).astype(np.uint8), np.ones((9, 9), np.uint8))
    texte = ((roi.min(axis=2) > 185) & (noir > 0)).astype(np.uint8)
    nb, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(texte, np.ones((17, 33), np.uint8)))
    for i in range(1, nb):
        x, y, w, h, a = st[i]
        if w < 90 or abs((x + w / 2) - W / 2) > 60 or (texte[lab == i]).sum() < 150: continue
        mask[640 + max(0, y - 4):640 + y + h + 4, max(0, x - 4):x + w + 4] = 255
    if mask.any(): k += 1
    if t < 10:                                          # incrustations de la caméra (elles seraient à l'envers en miroir)
        y0, y1, x0, x1 = (905, 1015, 0, 330) if t < 2.17 or t > 6.73 else (60, 145, 270, W)
        z = im[y0:y1, x0:x1].astype(np.int16); blanc = ((z.min(axis=2) > 168) & (z.max(axis=2) - z.min(axis=2) < 42)).astype(np.uint8)
        mask[y0:y1, x0:x1] |= cv2.dilate(blanc, np.ones((9, 9), np.uint8)) * 255
    if mask.any(): im = cv2.inpaint(im, mask, 5, cv2.INPAINT_TELEA)
    v = visage(t) if t < 10 else None
    if v:
        x, y, r = v
        zone = np.clip(1.6 - np.maximum(np.abs(xx - x) / (r * 4.2), np.abs(yy - y - r * 4.5) / (r * 6.5)) * 1.2, 0, 1)
        q = im.astype(np.float32); R, G, Bl = q[..., 2], q[..., 1], q[..., 0]; m2 = np.maximum(G, Bl)
        rouge = np.clip((R / (m2 + 8) - 1.28) / 0.3, 0, 1) * np.clip((R - 60) / 40, 0, 1) * zone
        gris = (0.45 * m2 + 0.25 * R)[..., None] * np.array([0.80, 0.90, 1.08], np.float32)
        q = q * (1 - rouge[..., None] * 0.9) + gris * rouge[..., None] * 0.9
        fl = cv2.GaussianBlur(q, (0, 0), max(3.0, r * 0.36))
        e = np.clip((1.28 - np.sqrt(((xx - x) / (r * 1.0)) ** 2 + ((yy - y) / (r * 1.2)) ** 2)) / 0.28, 0, 1)[..., None]
        im = np.clip(q * (1 - e) + fl * e, 0, 255).astype(np.uint8)
    im = cv2.flip(im, 1)
    im = (im * (1 - Ba) + Bc * Ba).astype(np.uint8)
    ff.stdin.write(im.tobytes()); n += 1
ff.stdin.close(); ff.wait(); print('images', n, 'avec sous-titres effacés', k)
