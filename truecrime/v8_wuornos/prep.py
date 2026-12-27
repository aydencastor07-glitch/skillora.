#!/usr/bin/env python3
"""Vraie vidéo -> tmp/clean.mp4 (sous-titres d'origine effacés, MIROIR, badge « CRIMINALS » ; aucun flou, rien de caché) et tmp/nets.npy (images propres pour replay.py)."""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 576, 1024
def sortie(f, w, h): return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def badge(w, h):
    k = w / W; b = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (W - 251, 115, W - 82, 267)]
    d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] + q[0]) / 2 - q[0], (x[1] + x[3] - q[3] + q[1]) / 2 - q[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
def poser(im, b): a = b[..., 3:] / 255.0; return (im * (1 - a) + b[..., 2::-1] * a).astype(np.uint8)
if __name__ == '__main__':
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', '8.6', '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); B = badge(W, H); ff = sortie('tmp/clean.mp4', W, H); NETS = []
    rs = np.random.RandomState(1); G = [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) for _ in range(6)]; G = [g / g.std() for g in G]; sans = 0
    for n, im in enumerate(F):
        im = im.copy(); y0, y1 = 600, 760; roi = im[y0:y1]; noir = (roi.max(axis=2) < 18).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(noir); m = np.zeros((H, W), np.uint8)
        for i in range(1, nb):
            x, y, w, h, a = st[i]
            if w > 40 and h > 18 and abs(x + w / 2 - W / 2) < 110 and a > 500: 
                e = np.zeros((H, W), np.uint8); c = (lab == i).astype(np.uint8); cs, _ = cv2.findContours(c, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = np.zeros_like(c); cv2.drawContours(q, cs, -1, 255, -1); e[y0:y1] = q; m |= e
        if m.any():
            m = cv2.dilate(m, np.ones((11, 11), np.uint8))
            # peau : interpolation douce (équation de Laplace) puis grain de la vidéo
            k = 4; s = cv2.resize(im, (W // k, H // k), interpolation=cv2.INTER_AREA).astype(np.float32); ms = cv2.resize(cv2.dilate(m, np.ones((5, 5), np.uint8)), (W // k, H // k), interpolation=cv2.INTER_NEAREST) > 0
            z = cv2.inpaint(s.astype(np.uint8), ms.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32); s[ms] = z[ms]
            for _ in range(260): b = cv2.blur(s, (3, 3)); s[ms] = b[ms]
            f = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC); f += G[n % 6][..., None] * 1.6
            al = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2.5)[..., None]; al = np.maximum(al, (cv2.erode(m, np.ones((5, 5), np.uint8))[..., None] > 0) * 1.0); im = np.clip(im * (1 - al) + f * al, 0, 255).astype(np.uint8)
        else: sans += 1
        im = cv2.flip(im, 1); NETS.append(im); ff.stdin.write(poser(im, B).tobytes())
    np.save('tmp/nets.npy', np.array(NETS)); ff.stdin.close(); ff.wait(); print('images', len(F), 'sans boite', sans)
