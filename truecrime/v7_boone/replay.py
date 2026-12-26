#!/usr/bin/env python3
"""tmp/replay.mp4 : le passage repassé sans le son, zoom sur la valise, cercle rouge et flèche qui la suivent. (après prep.py)"""
import os, subprocess, numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 576, 1024
def sortie(f, w, h): return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def badge(w, h):                                        # couvre l'ancien logo
    k = w / W; b = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (W - 251, 117, W - 82, 267)]
    d.rectangle(x, fill=(8, 8, 8, 255)); q = f.getbbox('CRIMINALS'); d.text(((x[0] + x[2] - q[2] + q[0]) / 2 - q[0], (x[1] + x[3] - q[3] + q[1]) / 2 - q[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255)); return np.array(b)
def poser(im, b): a = b[..., 3:] / 255.0; return (im * (1 - a) + b[..., 2::-1] * a).astype(np.uint8)
# ---------- replay ----------
# mur caché par l'ancien logo : reconstruit avec les autres images de la même prise (la caméra bouge, le logo non)
def fond(NETS, r):
    logo = np.zeros((H, W), np.uint8); logo[112:272, W - 256:W - 76] = 255; vis = np.full((H, W), 255, np.uint8); vis[104:280, W - 264:W - 68] = 0; vis[620:740, 100:480] = 0
    o = cv2.ORB_create(3000); g = lambda i: cv2.cvtColor(NETS[i], cv2.COLOR_BGR2GRAY); kr, dr = o.detectAndCompute(g(r), vis); m = cv2.BFMatcher(cv2.NORM_HAMMING, True); C = []; V = []
    for i in list(range(0, 540, 12)) + list(range(540, 620, 4)):
        k, d = o.detectAndCompute(g(i), vis); q = sorted(m.match(d, dr), key=lambda z: z.distance)[:400]
        if len(q) < 30: continue
        M, ok = cv2.findHomography(np.float32([k[z.queryIdx].pt for z in q]), np.float32([kr[z.trainIdx].pt for z in q]), cv2.RANSAC, 2.5)
        if M is None or ok.sum() < 40: continue
        C.append(cv2.warpPerspective(NETS[i], M, (W, H), flags=cv2.INTER_CUBIC)[96:290, W - 270:W - 60]); V.append(cv2.warpPerspective(cv2.erode(cv2.bitwise_and(vis, np.pad(np.full((H - 16, W - 16), 255, np.uint8), 8)), np.ones((5, 5))), M, (W, H))[96:290, W - 270:W - 60] > 250)
    C, V = np.array(C, np.float32), np.array(V); C[~V] = np.nan; z = np.nanmedian(C, axis=0); trou = np.isnan(z[..., 0]).astype(np.uint8); print('sources', len(C), 'trou', trou.mean()); z = np.nan_to_num(z).astype(np.uint8)
    if trou.any(): z = cv2.inpaint(z, cv2.dilate(trou, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA)
    im = NETS[r].copy(); a = cv2.GaussianBlur(cv2.dilate(logo, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 2)[96:290, W - 270:W - 60, None]; im[96:290, W - 270:W - 60] = im[96:290, W - 270:W - 60] * (1 - a) + z * a; return im, (kr, dr), o, m, vis, logo
GW, GH, DUR = 1080, 1920, 1.75; BG = badge(GW, GH); ff = sortie('tmp/replay.mp4', GW, GH); S0 = 8.2; ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a))))
N = int(DUR * 30) + 1; NETS = np.load('tmp/nets.npy', mmap_mode='r'); bx = np.load('tmp/boite.npy').astype(np.float32); REC = 0.2
REF, (KR, DR), ORB, BM, VIS, LOGO = fond(NETS, 262)
def net(n):
    im = NETS[n].copy(); k, d = ORB.detectAndCompute(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), VIS); q = sorted(BM.match(DR, d), key=lambda z: z.distance)[:500]; M, _ = cv2.findHomography(np.float32([KR[z.queryIdx].pt for z in q]), np.float32([k[z.trainIdx].pt for z in q]), cv2.RANSAC, 2.5)
    z = cv2.warpPerspective(REF, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); a = cv2.GaussianBlur(cv2.dilate(LOGO, np.ones((9, 9), np.uint8)).astype(np.float32) / 255, (0, 0), 2)[..., None]; return (im * (1 - a) + z * a).astype(np.uint8)
for k in range(N):
    t = k / 30
    if t < REC: n = int(355 - 110 * t / REC)              # retour rapide
    else: n = int((S0 + (t - REC) * 0.85) * 30)
    x, y, w, h = np.median(bx[max(0, n - 3):n + 4], axis=0); z = 1 + 0.55 * ss(REC, 0.75, t) + 0.12 * ss(1.1, DUR, t); cx, cy = x + w / 2, y + h / 2; kx = GW / W
    vx, vy = min(max(cx * kx * z - GW / 2, 0), GW * z - GW), min(max(cy * kx * z - GH * .47, 0), GH * z - GH); M = np.float32([[kx * z, 0, -vx], [0, kx * z, -vy]]); im = cv2.warpAffine(net(n), M, (GW, GH), flags=cv2.INTER_LANCZOS4)
    fl = cv2.GaussianBlur(im, (0, 0), 3); im = cv2.addWeighted(im, 1.5, fl, -0.5, 0)
    if t < REC:
        o = im.copy(); 
        for q in range(7): yy = int((q * 317 + k * 211) % GH); hh = 26 + 13 * (q % 4); im[yy:yy + hh] = np.roll(o[yy:yy + hh], 60 + 40 * (q % 3), axis=1); im[yy:yy + 4] = 225
        im = cv2.addWeighted(im, 0.86, np.full_like(im, 190), 0.10, 0)
    ov = Image.new('RGBA', (GW, GH)); d = ImageDraw.Draw(ov); X, Y = cx * kx * z - vx, cy * kx * z - vy; rx, ry = w * kx * z * 0.66, h * kx * z * 0.80
    if t < REC:
        for q in range(2): d.polygon([(GW / 2 + 10 + q * 90 - 90, 700), (GW / 2 + 90 + q * 90 - 90, 645), (GW / 2 + 90 + q * 90 - 90, 755)], fill=(255, 255, 255, 235))
    u = ss(0.42, 0.78, t); P = []
    for i in range(int(150 * u)):                          # cercle tracé à la main (un peu plus d'un tour)
        a = -2.2 + i / 150 * 6.9; r = 1 + 0.035 * math.sin(a * 2.1 + 0.6) + 0.05 * (i / 150 - .5); P.append((X + math.cos(a) * rx * r, Y + math.sin(a) * ry * r))
    for c, e, dx in (((0, 0, 0, 110), 24, 5), ((235, 22, 28, 255), 17, 0)):
        for i in range(1, len(P)): ee = e * (0.75 + 0.3 * math.sin(i * 0.05 + 1)); d.line([(P[i - 1][0] + dx, P[i - 1][1] + dx), (P[i][0] + dx, P[i][1] + dx)], fill=c, width=int(ee)); d.ellipse([P[i][0] + dx - ee / 2, P[i][1] + dx - ee / 2, P[i][0] + dx + ee / 2, P[i][1] + dx + ee / 2], fill=c)
    v = ss(0.8, 1.0, t)
    if v > 0:                                               # flèche : arrive d'en bas à gauche, pointe la valise, rebondit
        reb = 22 * math.sin((t - 1.0) * 13) * (t > 1.0); ang = -0.86; ux, uy = math.cos(ang), math.sin(ang); bx0 = math.hypot(0, 0); px, py = X - ux * (rx * 0.92 + 10 + reb + 260 * (1 - v)), Y - uy * (ry * 1.18 + 14 + reb + 260 * (1 - v)); nx, ny = -uy, ux; L = 300
        for c, dx in (((0, 0, 0, 110), 7), ((235, 22, 28, 255), 0)): d.polygon([(px + dx, py + dx), (px - ux * 118 + nx * 78 + dx, py - uy * 118 + ny * 78 + dx), (px - ux * 100 + nx * 30 + dx, py - uy * 100 + ny * 30 + dx), (px - ux * L + nx * 20 + dx, py - uy * L + ny * 20 + dx), (px - ux * L - nx * 20 + dx, py - uy * L - ny * 20 + dx), (px - ux * 100 - nx * 30 + dx, py - uy * 100 - ny * 30 + dx), (px - ux * 118 - nx * 78 + dx, py - uy * 118 - ny * 78 + dx)], fill=c)
    im = poser(im, np.array(ov)); im = poser(im, BG); ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('replay', N); cv2.imwrite('tmp/ref.png', REF)

# planche des images rejouées par le téléphone 3D (sans badge)
pl = np.zeros((480 * 5, 270 * 6, 3), np.uint8)
for i in range(30): pl[i // 6 * 480:i // 6 * 480 + 480, i % 6 * 270:i % 6 * 270 + 270] = cv2.resize(net(210 + i * 3), (270, 480), interpolation=cv2.INTER_AREA)
cv2.imwrite('../moteur/boone_img/film.jpg', pl, [cv2.IMWRITE_JPEG_QUALITY, 90])
