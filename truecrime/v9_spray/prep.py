#!/usr/bin/env python3
"""Vraie vidéo -> tmp/clean.mp4 (images figées retirées, sous-titres et étiquette d'origine effacés, MIROIR, badge « CRIMINALS » ; aucun flou ajouté, rien de caché) et tmp/nets.npy (images propres pour replay.py)."""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 576, 1024
def sortie(f, w, h): return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def badge(w, h):
    k = w / W; b = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (W - 251, 115, W - 82, 267)]
    d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] + q[0]) / 2 - q[0], (x[1] + x[3] - q[3] + q[1]) / 2 - q[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
def poser(im, b): a = b[..., 3:] / 255.0; return (im * (1 - a) + b[..., 2::-1] * a).astype(np.uint8)
GARDE = list(range(0, 29)) + list(range(57, 176))  # images d'origine gardées : 0,000-0,967 s puis 1,900-5,8 s (la pause est coupée)
BOITES = [(70, 92, 234, 341), (92, 111, 196, 379), (111, 145, 215, 360), (145, 177, 165, 409)]
rs = np.random.RandomState(1); GR = [cv2.GaussianBlur(rs.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) for _ in range(6)]; GR = [g / g.std() for g in GR]
def boucher(im, m, n, bruit=1.6):  # interpolation douce puis grain de la vidéo
    k = 4; s = cv2.resize(im, (W // k, H // k), interpolation=cv2.INTER_AREA).astype(np.float32); ms = cv2.resize(cv2.dilate(m, np.ones((5, 5), np.uint8)), (W // k, H // k), interpolation=cv2.INTER_NEAREST) > 0
    z = cv2.inpaint(s.astype(np.uint8), ms.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32); s[ms] = z[ms]
    for _ in range(200): b = cv2.blur(s, (3, 3)); s[ms] = b[ms]
    f = cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC) + GR[n % 6][..., None] * bruit; al = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 1.6)[..., None]; al = np.maximum(al, (m[..., None] > 0) * 1.0); return np.clip(im * (1 - al) + f * al, 0, 255).astype(np.uint8)
if __name__ == '__main__':
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', '5.9', '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); B = badge(W, H); ff = sortie('tmp/clean.mp4', W, H); NETS = {}
    for n in sorted(set(GARDE) | set(range(0, 63))):
        im = F[n].copy(); m = np.zeros((H, W), np.uint8)
        for a, b, x0, x1 in BOITES:
            if a <= n < b: m[677:718, x0:x1] = 255
        if 10 <= n < 24:
            w = im[26:84].min(2) > 215; c = np.where(w[4:50].mean(0) > 0.5)[0]; c = c[c > 440]
            if len(c): m[20:90, max(0, c.min() - 9):] = 255
        if m.any(): im = boucher(im, m, n)
        im = cv2.flip(im, 1); NETS[n] = im
        if n in GARDE: ff.stdin.write(poser(im, B).tobytes())
    np.save('tmp/nets.npy', np.array([NETS[n] for n in range(63)])); ff.stdin.close(); ff.wait(); print('images gardées', len(GARDE), len(GARDE) / 30)
