#!/usr/bin/env python3
"""Accroche : la vraie vidéo TELLE QUELLE (aucun flou, pas de miroir, sous-titres d'origine gardés), une seule fois.
Le temps est légèrement étiré (flux optique, plan par plan) pour que les sous-titres d'origine tombent sur NOTRE voix.
Logo « Criminals Explained / Part 183 » recouvert par le badge « CRIMINALS ». Rond rouge bref autour de son visage. → tmp/hook.mp4"""
import json, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H, FPS = 576, 1024, 30
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-t', '10.2', '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
# coupes = grands sauts d'image ; changements de sous-titre = sauts dans la boîte du texte
g = np.array([cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (72, 128)).astype(np.float32) for f in F]); df = np.abs(np.diff(g, axis=0)).mean((1, 2)); CUT = [65, 202, 300]; assert all(df[c - 1] > 22 for c in CUT)   # coupes de la vidéo d'origine
def boite(f):
    r = f[655:745, 150:430]; return (r.max(2) < 14).astype(np.uint8)
B = [boite(f) for f in F]; sig = [(b.sum(), np.where(b.any(0))[0].min() if b.any() else 0) for b in B]
ch = [48, 113, 165, 199]   # images où le sous-titre d'origine change
mots = json.load(open('audio/mots.json')); T = {}
for w, a, b in mots[:27]: T.setdefault(w.lower().strip('.,'), a)
FIN = 11.50; fin_src = (CUT[2] - 1) / 30
o = [0, ch[0] / 30, ch[1] / 30, ch[2] / 30, ch[3] / 30, fin_src]; n = [0, T['cameras'] - .04, T['walking'] - .04, T['moments'] - .04, T['an'] - .04, FIN]; print([round(x, 2) for x in o], [round(x, 2) for x in n], 'vitesses', [round((o[i + 1] - o[i]) / (n[i + 1] - n[i]), 2) for i in range(5)])
def badge(w, h):
    k = w / W; b = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (80, 112, 250, 268)]
    d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] + q[0]) / 2 - q[0], (x[1] + x[3] - q[3] + q[1]) / 2 - q[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
BD = badge(1080, 1920); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); cache = {}
def flux(i):
    if i not in cache: cache.clear(); a, b = [cv2.cvtColor(F[j], cv2.COLOR_BGR2GRAY) for j in (i, i + 1)]; cache[i] = (dis.calc(a, b, None), dis.calc(b, a, None))
    return cache[i]
def image(x):
    """image d'origine au temps x (en images) ; entre deux images : flux optique, sauf sur le texte incrusté et aux coupes"""
    i = int(x); f = x - i; i = min(i, len(F) - 2)
    if f < .08: return F[i].copy()
    if f > .92: return F[i + 1].copy()
    if i + 1 in CUT: return F[i].copy()
    u, v = flux(i); a = cv2.remap(F[i], xx - u[..., 0] * f, yy - u[..., 1] * f, cv2.INTER_LINEAR); b = cv2.remap(F[i + 1], xx - v[..., 0] * (1 - f), yy - v[..., 1] * (1 - f), cv2.INTER_LINEAR); r = cv2.addWeighted(a, 1 - f, b, f, 0)
    m = np.zeros((H, W), np.uint8); m[655:745, 150:430] = cv2.morphologyEx(B[i], cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); q = cv2.dilate(m, np.ones((5, 5), np.uint8)) > 0; r[q] = F[i][q]; return r
# visage (plan 2) : (temps d'origine, x, y, rayon) pour le rond rouge
K = 576 / 278; S = [(2.155, 181, 108, 11), (2.6, 182, 126, 12), (3.0, 176, 130, 13), (3.4, 170, 145, 14), (3.8, 174, 160, 15), (4.2, 172, 180, 16)]
def rond(im, ts, t):
    t0, t1 = T['blood-covered'], T['killer'] + .75; u = np.clip((t - t0) / .3, 0, 1); 
    if t < t0 or t > t1: return im
    x, y, r = [float(np.interp(ts, [s[0] for s in S], [s[i] for s in S])) * K * 1080 / 576 for i in (1, 2, 3)]; q = im.copy(); y += 8; P = []
    for j in range(int(120 * u) + 1): a = -2.2 + j / 120 * 6.9; e = 1 + .03 * np.sin(a * 2.1 + .6) + .05 * (j / 120 - .5); P.append((x + np.cos(a) * r * 2.3 * e, y + np.sin(a) * r * 2.6 * e))
    P = (np.array(P) * 16).astype(np.int32); cv2.polylines(q, [P], False, (0, 0, 0), 17, cv2.LINE_AA, 4); cv2.polylines(q, [P], False, (30, 22, 232), 11, cv2.LINE_AA, 4); return q
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-pix_fmt', 'yuv420p', 'tmp/hook.mp4'], stdin=subprocess.PIPE); A = BD[..., 3:] / 255.0; C = BD[..., 2::-1]
for k in range(round(FIN * FPS)):
    t = k / FPS; ts = float(np.interp(t, n, o)); im = cv2.resize(image(ts * 30), (1080, 1920), interpolation=cv2.INTER_LANCZOS4); s = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.35, s, -.35, 0); im = rond(im, ts, t); ff.stdin.write((im * (1 - A) + C * A).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); json.dump({'fin_crochet': FIN}, open('audio/reperes.json', 'w'))
