#!/usr/bin/env python3
"""Vraie vidéo -> tmp/clean.mp4 (sous-titres d'origine effacés, MIROIR, badge « CRIMINALS » seul ; aucun flou, rien de caché)
et tmp/replay.mp4 : le passage repassé sans le son, zoom sur la valise, cercle rouge et flèche qui la suivent."""
import os, subprocess, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 576, 1024
def sortie(f, w, h): return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def badge(w, h):                                        # couvre l'ancien logo
    k = w / W; b = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (W - 251, 117, W - 82, 267)]
    d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] + q[0]) / 2 - q[0], (x[1] + x[3] - q[3] + q[1]) / 2 - q[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
def poser(im, b): a = b[..., 3:] / 255.0; return (im * (1 - a) + b[..., 2::-1] * a).astype(np.uint8)
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', '20.8', '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); B = badge(W, H); ff = sortie('tmp/clean.mp4', W, H); NETS = []; BOITE = []
rs = np.random.RandomState(1); grain = cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.1); grain = grain / grain.std() * 3.2
for n, im in enumerate(F):
    im = im.copy(); y0, y1 = 625, 735; roi = im[y0:y1]
    noir = (roi.max(axis=2) < 16).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(noir); m = np.zeros((H, W), np.uint8)
    for i in range(1, nb):
        x, y, w, h, a = st[i]
        if w > 40 and h > 14 and abs(x + w / 2 - W / 2) < 90 and a > 500: m[y0 + max(0, y - 4):y0 + y + h + 5, max(0, x - 5):x + w + 6] = 255
    if m.any():
        # moquette : on recopie la bande juste au-dessus (même matière), raccordée en douceur
        ys = np.where(m.any(axis=1))[0]; a, b = ys[0], ys[-1] + 1; dec = b - a + 14; src = im.copy(); src[a:b] = im[a - dec:b - dec]
        bas = cv2.GaussianBlur(cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA), (0, 0), 7).astype(np.float32); det = src.astype(np.float32) - cv2.GaussianBlur(src, (0, 0), 7).astype(np.float32)
        al = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 2)[..., None]; al = np.maximum(al, m[..., None] / 255.0); im = np.clip(im * (1 - al) + (bas + det * 0.9 + grain[..., None] * 0.6) * al, 0, 255).astype(np.uint8)
    im = cv2.flip(im, 1); NETS.append(im)
    hsv = cv2.cvtColor(im[180:620], cv2.COLOR_BGR2HSV); q = ((hsv[..., 0] > 84) & (hsv[..., 0] < 108) & (hsv[..., 1] > 110) & (hsv[..., 2] > 25)).astype(np.uint8); q = cv2.morphologyEx(q, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); nb, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)))
    i = 1 + int(np.argmax(st[1:, 4])) if nb > 1 else 0; x, y, w, h, a = st[i]; BOITE.append((x, y + 180, w, h))
    ff.stdin.write(poser(im, B).tobytes())
np.save('tmp/nets.npy', np.array(NETS)); np.save('tmp/boite.npy', np.array(BOITE)); ff.stdin.close(); ff.wait(); print('images', len(F), 'valise', BOITE[0], BOITE[250], BOITE[400], BOITE[450])
