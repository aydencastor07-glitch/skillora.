#!/usr/bin/env python3
"""tmp/replay.mp4 : le geste repassé au ralenti sans le son (images intermédiaires calculées, jamais figées), zoom, cercle rouge et flèche sur lui puis sur la bombe. (après prep.py)"""
import os, json, numpy as np, cv2, math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from prep import sortie, badge, poser, boucher, W, H
from PIL import Image, ImageDraw
from plans import P3D
REP = json.load(open('audio/reperes.json')); DUR = P3D[0][1] - REP['fin_crochet']; NETS = np.load('tmp/nets.npy')
SEQ = list(range(16, 29)) + [57, 58, 59, 60]
m = np.zeros((H, W), np.uint8); m[115:269, W - 254:W - 78] = 255; IM = [boucher(NETS[n], m, n) for n in SEQ]
# repères (pixels de l'image en miroir) : sa tête, la bombe
P = {16: (238, 232, 170, 378), 20: (238, 230, 163, 378), 21: (231, 225, 160, 378), 22: (228, 222, 160, 370), 23: (231, 220, 168, 360), 24: (227, 218, 167, 360), 25: (230, 215, 172, 335), 26: (240, 215, 173, 290), 27: (242, 215, 170, 262), 28: (245, 215, 172, 225), 57: (250, 212, 163, 213), 58: (248, 205, 163, 205), 59: (236, 185, 130, 170), 60: (210, 165, 90, 160)}
A = np.array([[np.interp(i, [SEQ.index(n) for n in P], [P[n][c] for n in P]) for c in range(4)] for i in range(len(SEQ))]) * 1.959; A[:, 0] = W - A[:, 0]; A[:, 2] = W - A[:, 2]
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY) for i in IM]; FL = [(dis.calc(g[i], g[i + 1], None), dis.calc(g[i + 1], g[i], None)) for i in range(len(IM) - 1)]; YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def image(x):
    x = min(max(x, 0), len(IM) - 1.001); i = int(x); u = x - i
    if SEQ[i] < 22 or 25 <= SEQ[i] < 28 or SEQ[i] >= 58: return IM[i], A[i]   # mouvement rapide : vraies images seulement
    f, b = FL[i]; r = lambda im, fl, k: cv2.remap(im, XX - fl[..., 0] * k, YY - fl[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    return (r(IM[i], f, u) * (1 - u) + r(IM[i + 1], b, 1 - u) * u).astype(np.uint8), A[i] * (1 - u) + A[i + 1] * u
GW, GH = 1080, 1920; kx = GW / W; BG = badge(GW, GH); ff = sortie('tmp/replay.mp4', GW, GH); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); REC = 0.2; iB, iZ = SEQ.index(24), SEQ.index(59)
T1, T2, T3 = 2.30, 3.22, 3.36   # 1) il ouvre ; 2) il asperge ; retour ; 3) encore, plus près
I = SEQ.index
def geste(u):     # 0..1 : il lève le bras (vraies images), puis le jet au ralenti
    return I(25) + 3 * u / .26 if u < .26 else I(28) + 2.3 * (u - .26) / .74
def temps(t):
    if t < REC: return (len(SEQ) - 1) * (1 - t / REC), 1
    if t < .58: return I(22) * (t - REC) / (.58 - REC), 0
    if t < T1: return I(22) + (2.95) * (t - .58) / (T1 - .58), 0
    if t < T2: return geste((t - T1) / (T2 - T1)), 0
    if t < T3: return I(58) - (I(58) - I(25)) * (t - T2) / (T3 - T2), 1
    return geste(.12 + .88 * (t - T3) / (DUR - T3)), 0
def cercle(d, X, Y, rx, ry, u, fin=1):
    Q = []
    for i in range(int(170 * u)): a = -2.2 + i / 170 * 6.9; r = 1 + 0.03 * math.sin(a * 2.1 + 0.6) + 0.05 * (i / 170 - .5); Q.append((X + math.cos(a) * rx * r, Y + math.sin(a) * ry * r))
    for co, ep, dx in (((0, 0, 0, 110), 22, 5), ((235, 22, 28, 255), 16, 0)):
        for i in range(1, len(Q)): ee = ep * (0.75 + 0.3 * math.sin(i * 0.05 + 1)); d.line([(Q[i - 1][0] + dx, Q[i - 1][1] + dx), (Q[i][0] + dx, Q[i][1] + dx)], fill=co, width=int(ee)); d.ellipse([Q[i][0] + dx - ee / 2, Q[i][1] + dx - ee / 2, Q[i][0] + dx + ee / 2, Q[i][1] + dx + ee / 2], fill=co)
def fleche(d, X, Y, rx, ry, a2, v, t):
    ux, uy = math.cos(a2), math.sin(a2); ds = 1 / math.hypot(ux / rx, uy / ry) + 30 + 20 * math.sin(t * 13) + 260 * (1 - v); px, py = X - ux * ds, Y - uy * ds; nx, ny = -uy, ux; LG = 280
    for co, dx in (((0, 0, 0, 110), 7), ((235, 22, 28, 255), 0)): d.polygon([(px + dx, py + dx)] + [(px - ux * l + nx * w + dx, py - uy * l + ny * w + dx) for l, w in ((118, 78), (100, 30), (LG, 20), (LG, -20), (100, -30), (118, -78))], fill=co)
for k in range(int(round(DUR * 30)) + 1):
    t = k / 30; x, arr = temps(t); im0, p = image(x); s = ss(T1 - .1, T1 + .22, t); s3 = ss(T3, T3 + .25, t); z = 1 + 0.55 * ss(REC, 0.65, t) + 0.10 * ss(.7, T1, t) + 0.15 * s + 0.30 * s3 + .05 * ss(T3 + .2, DUR, t)
    c = np.array([p[0] + 20, p[1] + 60]) * (1 - s) + np.array([p[2] + 35, p[3] + 10]) * s; vx, vy = min(max(c[0] * kx * z - GW * .5, 0), GW * z - GW), min(max(c[1] * kx * z - GH * .47, 0), GH * z - GH)
    im = cv2.warpAffine(im0, np.float32([[kx * z, 0, -vx], [0, kx * z, -vy]]), (GW, GH), flags=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 3), -0.45, 0); im = np.clip(im.astype(np.float32) * 1.10 + 3, 0, 255).astype(np.uint8)
    if arr:
        o = im.copy()
        for q in range(7): yy = int((q * 317 + k * 211) % GH); hh = 26 + 13 * (q % 4); im[yy:yy + hh] = np.roll(o[yy:yy + hh], 60 + 40 * (q % 3), axis=1); im[yy:yy + 4] = 225
    ov = Image.new('RGBA', (GW, GH)); d = ImageDraw.Draw(ov); f = lambda a, b: (a * kx * z - vx, b * kx * z - vy); X, Y = f(p[0], p[1]); X2, Y2 = f(p[2], p[3])
    if arr:
        for q in range(2): d.polygon([(GW / 2 - 80 + q * 90, 960), (GW / 2 + q * 90, 905), (GW / 2 + q * 90, 1015)], fill=(255, 255, 255, 235))
    elif t < T1:
        if t > .75: cercle(d, X, Y - 4, 215, 262, ss(.75, 1.15, t)); v = ss(1.2, 1.4, t); (fleche(d, X, Y, 215, 262, -2.3, v, t) if v > 0 else 0)
    else:
        u = ss(T1 + .18, T1 + .45, t) if t < T2 else 1; cercle(d, X2, Y2 + 10, 175, 195, u); v = ss(T1 + .4, T1 + .58, t); (fleche(d, X2, Y2, 175, 195, -1.9, v, t) if v > 0 else 0)
    im = poser(im, np.array(ov)); im = poser(im, BG); ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('replay', k + 1, DUR)
