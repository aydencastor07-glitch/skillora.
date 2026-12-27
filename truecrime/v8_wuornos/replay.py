#!/usr/bin/env python3
"""tmp/replay.mp4 : son regard repassé sans le son, zoom sur les yeux, cercle rouge et flèche. (après prep.py)"""
import os, sys, json, numpy as np, cv2, math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from prep import sortie, badge, poser, W, H
from PIL import Image, ImageDraw
from plans import P3D
REP = json.load(open('audio/reperes.json')); DUR = P3D[0][1] - REP['fin_crochet']; NETS = np.load('tmp/nets.npy', mmap_mode='r'); g = lambda im: cv2.cvtColor(np.array(im), cv2.COLOR_BGR2GRAY)
LOGO = np.zeros((H, W), np.uint8); LOGO[110:272, W - 254:W - 78] = 255; VIS = 255 - cv2.dilate(LOGO, np.ones((9, 9), np.uint8)); BAS = VIS.copy(); BAS[560:] = 0
S = cv2.SIFT_create(4000, contrastThreshold=0.008); BM = cv2.BFMatcher(cv2.NORM_L2)
def aff(a, b, masque, plein=False):               # transformation a -> b (points de la peau et des cheveux près du front)
    ka, da = S.detectAndCompute(g(a), masque); kb, db = S.detectAndCompute(g(b), masque); q = [m for m, n in BM.knnMatch(da, db, k=2) if m.distance < 0.8 * n.distance]
    if len(q) < 8: return None, 0
    M, ok = (cv2.estimateAffine2D if plein else cv2.estimateAffinePartial2D)(np.float32([ka[m.queryIdx].pt for m in q]), np.float32([kb[m.trainIdx].pt for m in q]), ransacReprojThreshold=5.0); return M, int(ok.sum()) if M is not None else 0
R = 222; REF = np.array(NETS[R]); C = []
def recale(i, dx, dy):                            # recalage par corrélation sur la joue, la tempe et l'oreille
    M = np.float32([[1, 0, dx], [0, 1, dy]]); m = np.zeros((H, W), np.uint8); m[290:560, 300:540] = 255; f = lambda q: cv2.GaussianBlur(g(q), (0, 0), 2)
    try: r, M2 = cv2.findTransformECC(f(REF), f(NETS[i]), cv2.invertAffineTransform(M).astype(np.float32), cv2.MOTION_AFFINE, (3, 200, 1e-5), m, 5); return cv2.invertAffineTransform(M2), r
    except cv2.error: return M, 0
for i in range(158, 200, 6):
    M, r = recale(i, 166, 78); C.append((r, i, M)); print(i, round(r, 3), M.round(2).tolist())
C.sort(key=lambda z: -z[0]); print('sources', [(c[0], c[1]) for c in C[:8]])
acc, poids = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
for n, i, M in C[:8]:
    v = cv2.warpAffine(cv2.erode(VIS, np.ones((9, 9), np.uint8)), M, (W, H)); p = (v > 250) * float(n) ** 2 * (poids == 0); im = cv2.warpAffine(np.array(NETS[i]), M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32); acc += im * p[..., None]; poids += p
z = np.where(poids[..., None] > 0, acc / np.maximum(poids, 1)[..., None], REF).astype(np.uint8); trou = ((poids == 0) & (LOGO > 0)).astype(np.uint8); print('trou', trou.sum() / (LOGO > 0).sum())
if trou.any(): z = cv2.inpaint(z, cv2.dilate(trou, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)
ys, xs = np.where(LOGO > 0); PROPRE = cv2.seamlessClone(z, REF, cv2.dilate(LOGO, np.ones((5, 5), np.uint8)), (int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2)), cv2.NORMAL_CLONE); cv2.imwrite('tmp/ref.png', PROPRE)
AL = cv2.GaussianBlur(cv2.dilate(LOGO, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 2.5)[..., None]; N0, N1 = 212, 257; T = {}
def net(n):
    M, k = aff(REF, NETS[n], BAS) if n != R else (np.float32([[1, 0, 0], [0, 1, 0]]), 99); T[n] = M; o = cv2.warpAffine(PROPRE, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); im = np.array(NETS[n]); return (im * (1 - AL) + o * AL).astype(np.uint8)
if "ref" in sys.argv: sys.exit()
IM = {n: net(n) for n in range(N0, N1 + 1)}
yeux = np.float32([[108, 383], [287, 408]])       # yeux sur l'image 222 (gauche, droite)
E = np.array([yeux @ T[n][:, :2].T + T[n][:, 2] for n in range(N0, N1 + 1)]); from numpy.lib.stride_tricks import sliding_window_view as sw
E = np.array([np.median(E[max(0, i - 3):i + 4], axis=0) for i in range(len(E))]); print('yeux', E[0].round(), E[-1].round())
GW, GH = 1080, 1920; kx = GW / W; BG = badge(GW, GH); ff = sortie('tmp/replay.mp4', GW, GH); ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); REC = 0.2
for k in range(int(round(DUR * 30)) + 1):
    t = k / 30; n = int(256 - 40 * t / REC) if t < REC else int(216 + (t - REC) * 30 * 0.75); n = min(N1, max(N0, n)); e = E[n - N0]; c = e.mean(0); an = math.atan2(*(e[1] - e[0])[::-1])
    z = 1 + 0.62 * ss(REC, 0.8, t) + 0.10 * ss(0.9, DUR, t); vx, vy = min(max(c[0] * kx * z - GW / 2, 0), GW * z - GW), min(max(c[1] * kx * z - GH * .43, 0), GH * z - GH)
    im = cv2.warpAffine(IM[n], np.float32([[kx * z, 0, -vx], [0, kx * z, -vy]]), (GW, GH), flags=cv2.INTER_LANCZOS4); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 3), -0.5, 0)
    if t < REC:
        o = im.copy()
        for q in range(7): yy = int((q * 317 + k * 211) % GH); hh = 26 + 13 * (q % 4); im[yy:yy + hh] = np.roll(o[yy:yy + hh], 60 + 40 * (q % 3), axis=1); im[yy:yy + 4] = 225
    ov = Image.new('RGBA', (GW, GH)); d = ImageDraw.Draw(ov); X, Y = c[0] * kx * z - vx, c[1] * kx * z - vy; L = np.hypot(*(e[1] - e[0])) * kx * z; rx, ry = L * 0.80, L * 0.36
    if t < REC:
        for q in range(2): d.polygon([(GW / 2 - 80 + q * 90, 960), (GW / 2 + q * 90, 905), (GW / 2 + q * 90, 1015)], fill=(255, 255, 255, 235))
    u = ss(0.45, 0.85, t); P = []
    for i in range(int(170 * u)):
        a = -2.2 + i / 170 * 6.9; r = 1 + 0.03 * math.sin(a * 2.1 + 0.6) + 0.05 * (i / 170 - .5); px, py = math.cos(a) * rx * r, math.sin(a) * ry * r; P.append((X + px * math.cos(an) - py * math.sin(an), Y + px * math.sin(an) + py * math.cos(an)))
    for co, ep, dx in (((0, 0, 0, 110), 22, 5), ((235, 22, 28, 255), 16, 0)):
        for i in range(1, len(P)): ee = ep * (0.75 + 0.3 * math.sin(i * 0.05 + 1)); d.line([(P[i - 1][0] + dx, P[i - 1][1] + dx), (P[i][0] + dx, P[i][1] + dx)], fill=co, width=int(ee)); d.ellipse([P[i][0] + dx - ee / 2, P[i][1] + dx - ee / 2, P[i][0] + dx + ee / 2, P[i][1] + dx + ee / 2], fill=co)
    v = ss(0.9, 1.1, t)
    if v > 0:                                     # flèche : arrive d'en bas à droite, pointe les yeux
        reb = 20 * math.sin((t - 1.1) * 13) * (t > 1.1); a2 = -2.25; ux, uy = math.cos(a2), math.sin(a2); ds = 1 / math.hypot(ux / rx, uy / ry) + 26 + reb + 260 * (1 - v); px, py = X - ux * ds, Y - uy * ds; nx, ny = -uy, ux; LG = 290
        for co, dx in (((0, 0, 0, 110), 7), ((235, 22, 28, 255), 0)): d.polygon([(px + dx, py + dx)] + [(px - ux * l + nx * w + dx, py - uy * l + ny * w + dx) for l, w in ((118, 78), (100, 30), (LG, 20), (LG, -20), (100, -30), (118, -78))], fill=co)
    im = poser(im, np.array(ov)); im = poser(im, BG); ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('replay', k + 1, DUR)
