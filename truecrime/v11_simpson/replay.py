#!/usr/bin/env python3
"""tmp/replay.mp4 : son regard repassé sans le son, zoom sur les yeux, cercle rouge et flèche. (après prep.py)"""
import os, json, numpy as np, cv2, math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from prep import sortie, badge, poser, W, H
from PIL import Image, ImageDraw
from plans import P3D
REP = json.load(open('audio/reperes.json')); DUR = P3D[0][1] - REP['fin_crochet']; NETS = np.load('tmp/nets.npy', mmap_mode='r'); g = lambda i: cv2.cvtColor(np.array(NETS[i]), cv2.COLOR_BGR2GRAY)
N0, N1, R = 144, 207, 174; Y = {R: np.float32([[290, 500], [475, 560]])}          # yeux suivis image par image (flot optique autour de chaque oeil)
def suit(a, b):
    out = []
    for c in Y[a]:
        q = np.float32([[[c[0] + dx, c[1] + dy]] for dx in range(-36, 37, 12) for dy in range(-30, 31, 10)]); p, ok, _ = cv2.calcOpticalFlowPyrLK(g(a), g(b), q, None, winSize=(41, 41), maxLevel=3); out.append(c + np.median((p - q)[ok[:, 0] == 1][:, 0], axis=0))
    Y[b] = np.float32(out)
for n in range(R, N1): suit(n, n + 1)
for n in range(R, N0, -1): suit(n, n - 1)
from numpy.lib.stride_tricks import sliding_window_view as sw
E = np.array([Y[n] for n in range(N0, N1 + 1)]); E = np.array([E[max(0, i - 3):i + 4].mean(0) for i in range(len(E))]); print('yeux', E[0].round(), E[-1].round())
GW, GH = 1080, 1920; kx = GW / W; BG = badge(GW, GH); BM = badge(W, H).astype(np.float32); BM[..., :3] *= BM[..., 3:] / 255; ff = sortie('tmp/replay.mp4', GW, GH); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); REC = 0.2
for k in range(int(round(DUR * 30)) + 1):
    t = k / 30; n = int(206 - 40 * t / REC) if t < REC else int(150 + (t - REC) * 30 * 0.70); n = min(N1, max(N0, n)); e = E[n - N0]; c = e.mean(0); an = math.atan2(*(e[1] - e[0])[::-1])
    z = 1 + 0.80 * ss(REC, 0.70, t) + 0.12 * ss(0.8, DUR, t); vx, vy = min(max(c[0] * kx * z - GW / 2, 0), GW * z - GW), min(max(c[1] * kx * z - GH * .40, 0), GH * z - GH)
    M = np.float32([[kx * z, 0, -vx], [0, kx * z, -vy]]); im = cv2.warpAffine(np.array(NETS[n]), M, (GW, GH), flags=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 3), -0.5, 0)
    b = cv2.warpAffine(BM, M, (GW, GH), flags=cv2.INTER_AREA); im = (im * (1 - b[..., 3:] / 255) + b[..., 2::-1]).clip(0, 255).astype(np.uint8)       # le badge suit l'image pendant le zoom
    if t < REC:
        o = im.copy()
        for q in range(7): yy = int((q * 317 + k * 211) % GH); hh = 26 + 13 * (q % 4); im[yy:yy + hh] = np.roll(o[yy:yy + hh], 60 + 40 * (q % 3), axis=1); im[yy:yy + 4] = 225
    ov = Image.new('RGBA', (GW, GH)); d = ImageDraw.Draw(ov); X, Yy = c[0] * kx * z - vx, c[1] * kx * z - vy; L = np.hypot(*(e[1] - e[0])) * kx * z; rx, ry = L * 0.82, L * 0.40
    if t < REC:
        for q in range(2): d.polygon([(GW / 2 - 80 + q * 90, 960), (GW / 2 + q * 90, 905), (GW / 2 + q * 90, 1015)], fill=(255, 255, 255, 235))
    u = ss(0.45, 0.85, t); P = []
    for i in range(int(170 * u)):
        a = -2.2 + i / 170 * 6.9; r = 1 + 0.03 * math.sin(a * 2.1 + 0.6) + 0.05 * (i / 170 - .5); px, py = math.cos(a) * rx * r, math.sin(a) * ry * r; P.append((X + px * math.cos(an) - py * math.sin(an), Yy + px * math.sin(an) + py * math.cos(an)))
    for co, ep, dx in (((0, 0, 0, 110), 22, 5), ((235, 22, 28, 255), 16, 0)):
        for i in range(1, len(P)): ee = ep * (0.75 + 0.3 * math.sin(i * 0.05 + 1)); d.line([(P[i - 1][0] + dx, P[i - 1][1] + dx), (P[i][0] + dx, P[i][1] + dx)], fill=co, width=int(ee)); d.ellipse([P[i][0] + dx - ee / 2, P[i][1] + dx - ee / 2, P[i][0] + dx + ee / 2, P[i][1] + dx + ee / 2], fill=co)
    v = ss(0.9, 1.1, t)
    if v > 0:
        reb = 20 * math.sin((t - 1.1) * 13) * (t > 1.1); a2 = -2.05; ux, uy = math.cos(a2), math.sin(a2); ds = 1 / math.hypot(ux / rx, uy / ry) + 40 + reb + 260 * (1 - v); px, py = X - ux * ds, Yy - uy * ds; nx, ny = -uy, ux; LG = 290
        for co, dx in (((0, 0, 0, 110), 7), ((235, 22, 28, 255), 0)): d.polygon([(px + dx, py + dx)] + [(px - ux * l + nx * w + dx, py - uy * l + ny * w + dx) for l, w in ((118, 78), (100, 30), (LG, 20), (LG, -20), (100, -30), (118, -78))], fill=co)
    im = poser(im, np.array(ov)); B = BG.copy(); B[..., 3] = (B[..., 3] * ss(0.72, 0.95, t)).astype(np.uint8); im = poser(im, B); ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('replay', k + 1, DUR)
