#!/usr/bin/env python3
"""Vraies images (salle d'audience, ValleyCentral/KRGV via la vidéo d'origine) -> tmp/hook.mp4 et tmp/reel2.mp4 : sous-titres d'origine effacés, MIROIR, badge « CRIMINALS » sur leur logo, zooms, cercle sur le sourire, compteur de dollars, écran partagé. Aucune retouche du visage."""
import os, math, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 1080, 1920; X0, X1, Y0, Y1 = 180, 900, 1195, 1385
def masque(im):
    """boîte du sous-titre d'origine : lettres blanches entourées de noir pur"""
    r = im[Y0:Y1, X0:X1]; m, l = r.max(2), r.min(2); noir = (m < 26).astype(np.uint8); bl = (l > 120).astype(np.uint8); nb, lab, st, _ = cv2.connectedComponentsWithStats(bl); g = np.zeros_like(bl)
    for i in range(1, nb):
        x, y, w, h, a = st[i]
        if w > 60 or h > 45 or a < 6: continue
        c = (lab[max(0, y - 9):y + h + 9, max(0, x - 9):x + w + 9] == i).astype(np.uint8); an = cv2.dilate(c, np.ones((15, 15), np.uint8)) & ~cv2.dilate(c, np.ones((7, 7), np.uint8)); t = (noir | bl)[max(0, y - 9):y + h + 9, max(0, x - 9):x + w + 9]
        if an.sum() and (t & an).sum() / an.sum() > .93: g[y:y + h, x:x + w] = 1
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((5, 45), np.uint8)); g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((9, 30), np.uint8))
    return cv2.dilate(g, np.ones((47, 117), np.uint8))
def efface(im, m):
    r = im[Y0:Y1, X0:X1]; k = 4; h, w = m.shape; s = cv2.resize(r, (w // k, h // k), interpolation=cv2.INTER_AREA); ms = cv2.resize(m, (w // k, h // k), interpolation=cv2.INTER_NEAREST); ms = cv2.dilate(ms, np.ones((3, 3), np.uint8)); z = cv2.inpaint(s, ms, 5, cv2.INPAINT_TELEA).astype(np.float32)
    for _ in range(40): b = cv2.blur(z, (5, 5)); z[ms > 0] = b[ms > 0]
    f = cv2.resize(z, (w, h), interpolation=cv2.INTER_CUBIC); al = np.maximum(cv2.GaussianBlur(cv2.dilate(m, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 6), m)[..., None]; im[Y0:Y1, X0:X1] = np.clip(r * (1 - al) + f * al, 0, 255)
def badge(a, p):
    """notre badge, posé sur leur logo (suit le zoom ; le mot est recentré dans la partie visible)"""
    (x0, y0), (x1, y1) = p(608, 214), p(926, 500); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    d = ImageDraw.Draw(a); d.rectangle((x0, y0, x1, y1), fill=(8, 8, 8)); n = int((x1 - x0) * .265)
    if n < 40 or y1 - y0 < n: return
    f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', n); q = f.getbbox('CRIMINALS'); d.text(((x0 + x1 - q[2] - q[0]) / 2, (y0 + y1 - q[3] - q[1]) / 2), 'CRIMINALS', font=f, fill=(255, 255, 255))
def source():
    """images 17 → 43 s en 1080×1920, nettoyées, en miroir (mémoire : fichier brut)"""
    f = 'tmp/src/propre.npy'
    if os.path.exists(f): return np.load(f, mmap_mode='r')
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', '17', '-t', '25.5', '-i', 'ref/source.mp4', '-vf', 'fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE); n = round(25.5 * 30); S = np.lib.format.open_memmap(f, mode='w+', dtype=np.uint8, shape=(n, H, W, 3)); der = None; vides = []
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: S[i] = S[i - 1]; continue
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); m = masque(im)
        if m.sum() < 3000: vides.append(i); m = der if der is not None else m
        m = m | m[:, ::-1]; der = m; efface(im, m); S[i] = cv2.flip(im, 1)
    print('images', n, 'sans boîte', len(vides)); S.flush(); return S
MB = [(17, 225, 902), (20, 240, 925), (24, 240, 930), (26, 275, 950), (30, 300, 965), (32, 334, 991), (34, 340, 930), (36, 400, 900), (40, 443, 886), (43, 440, 890)]   # bouche dans l'image en miroir
bouche = lambda s: (float(np.interp(s, [m[0] for m in MB], [m[1] for m in MB])), float(np.interp(s, [m[0] for m in MB], [m[2] for m in MB])))
ss = lambda k, a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (k - a) / (b - a))))
def cadre(im, z, cx, cy):
    w, h = W / z, H / z; x = min(W - w, max(0, cx - w / 2)); y = min(H - h, max(0, cy - h * .47)); M = np.float32([[z, 0, -x * z], [0, z, -y * z]]); return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC), lambda px, py: ((px - x) * z, (py - y) * z)
FT = '../moteur/fonts/InterDisplay-Black.otf'
def boite(a, txt, y, taille, fond, e, r=1.2, x=W // 2, coul=(255, 255, 255)):
    if e <= 0: return
    f = ImageFont.truetype(FT, taille); q = f.getbbox(txt); tw, th = q[2] - q[0], q[3] - q[1]; hb = int(taille * 1.26); L = Image.new('RGBA', (tw + 64, hb)); g = ImageDraw.Draw(L); g.rectangle((0, 0, tw + 64, hb), fill=fond + (255,)); g.text((32 - q[0], (hb - th) / 2 - q[1]), txt, font=f, fill=coul + (255,)); s = 1 + 0.5 * (1 - e) ** 2; L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS).rotate(r, expand=True, resample=Image.BICUBIC); L.putalpha(L.getchannel('A').point(lambda v: int(v * e))); a.paste(L, (int(x - L.width / 2), int(y - L.height / 2)), L)
VERT, ROUGE, NOIR = (14, 122, 58), (224, 27, 36), (12, 14, 16)
def argent(a, k, t0, de, vers, d=.45, y=1545, taille=142, fond=VERT):
    e = ss(k, t0, t0 + .12); u = ss(k, t0, t0 + d); v = de + (vers - de) * u; v = vers if u >= 1 else int(v) // 1000 * 1000 + int(abs(math.sin(k * 97)) * 999) ; boite(a, f'${v:,}', y, taille, fond, e * 1.0)
def cercle(a, k, t0, c, rx, ry):
    u = ss(k, t0, t0 + .28)
    if u <= 0: return
    S = 2; L = Image.new('RGBA', (W * S, H * S)); g = ImageDraw.Draw(L); P = [((c[0] + math.cos(-2.2 + 6.6 * u * i / 90) * rx * (1 + .03 * i / 90)) * S, (c[1] + math.sin(-2.2 + 6.6 * u * i / 90) * ry * (1 + .05 * i / 90)) * S) for i in range(91)]; g.line(P, fill=(255, 30, 36, 255), width=13 * S, joint='curve'); L = L.resize((W, H), Image.LANCZOS); a.paste(L, (0, 0), L)
# (début, fin, image source, dessin(k, im, s) -> image PIL)
def plan(z0, z1, dy=0, coup=.14, centre=None):
    def f(k, D, im, s):
        z = z0 + (z1 - z0) * k / D + coup * max(0, 1 - k / .15) ** 2; bx, by = bouche(s); cx, cy = centre or (bx + (50 if z0 > 1.8 else 150), by - 90 + dy); return cadre(im, max(1, z), cx, cy)
    return f
H1 = [(0, 1.15, 17.27, plan(1.0, 1.10, coup=.05), lambda a, k, p, s: cercle(a, k, .42, p(*bouche(s)), 175, 120)),
      (1.15, 4.05, 18.42, plan(1.0, 1.07, coup=0), None),
      (4.05, 5.70, 19.60, plan(1.30, 1.42), lambda a, k, p, s: argent(a, k, .06, 0, 1000000, .75)),
      (5.70, 6.62, 20.05, plan(2.0, 2.25, 60), lambda a, k, p, s: cercle(a, k, .10, p(*bouche(s)), 250, 165)),
      (6.62, 7.88, 21.80, plan(1.22, 1.34), lambda a, k, p, s: argent(a, k, .06, 1000000, 2000000, .5)),
      (7.88, 9.06, 22.55, plan(1.9, 2.15, 60), lambda a, k, p, s: cercle(a, k, .12, p(*bouche(s)), 240, 160)),
      (9.06, 9.97, 24.60, plan(1.12, 1.18), lambda a, k, p, s: boite(a, '$3,000,000 ?', 1545, 142, ROUGE, ss(k, .18, .30))),
      (9.97, 11.5667, 25.55, plan(1.25, 1.75), None)]
def partage(S, k):
    a = Image.new('RGB', (W, H)); z = 1.0
    for y0, s0, dy in ((0, 19.9, 0), (960, 40.3, 0)):
        im = S[min(len(S) - 1, round((s0 + k - 17) * 30))]; bx, by = bouche(s0); q = 1.32 + .05 * k; w, h = W / q, 960 / q; x = min(W - w, max(0, bx + 120 - w / 2)); y = max(501, by - 20 - h * .60); M = np.float32([[q, 0, -x * q], [0, q, -y * q]]); c = cv2.warpAffine(np.asarray(im), M, (W, 960), flags=cv2.INTER_CUBIC); c = cv2.cvtColor(c, cv2.COLOR_BGR2RGB); dx = int(W * max(0, 1 - ss(k, 0, .16)) * (1 if y0 else -1)); a.paste(Image.fromarray(c), (dx, y0))
    d = ImageDraw.Draw(a); d.rectangle((0, 953, W, 967), fill=(255, 255, 255)); boite(a, '$1,000,000', 870, 92, VERT, ss(k, .10, .22), 0, 760); boite(a, '$3,255,000', 1745, 92, ROUGE, ss(k, .30, .42), 0, 760); return a
H2 = [(48.5333, 49.60, 19.60, plan(1.16, 1.24, coup=.10), lambda a, k, p, s: argent(a, k, .10, 0, 1000000, .4)),
      (49.60, 50.4333, 24.00, plan(1.24, 1.32), lambda a, k, p, s: argent(a, k, .02, 1000000, 2000000, .35)),
      (50.4333, 51.40, 26.50, plan(1.32, 1.42), lambda a, k, p, s: argent(a, k, .02, 2000000, 3000000, .4)),
      (51.40, 53.12, 31.70, plan(1.0, 1.10, coup=0), None),
      (53.12, 56.50, 38.40, plan(1.15, 1.48), lambda a, k, p, s: argent(a, k, .05, 3000000, 3255000, 1.5, taille=158, fond=ROUGE)),
      (56.50, 57.8667, None, None, None)]
def rendre(L, f, apercu=None):
    S = source(); T0 = L[0][0]; n = round((L[-1][1] - T0) * 30); ff = None if apercu else subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE); out = []
    for i in (range(n) if apercu is None else [round((t - T0) * 30) for t in apercu]):
        t = T0 + i / 30; a, b, s0, pl, des = next(x for x in L if x[0] - 1e-4 <= t + 1e-3 < x[1] or x is L[-1]); k = t - a
        if s0 is None: im = partage(S, k)
        else:
            s = s0 + k; q, p = pl(k, b - a, np.asarray(S[min(len(S) - 1, round((s - 17) * 30))]), s); im = Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGR2RGB)); badge(im, p); des and des(im, k, p, s)
        fl = max(0, 1 - k / .10) * (.35 if a not in (0, 1.15, 51.40) else 0)
        if fl: im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), fl)
        if ff: ff.stdin.write(im.tobytes())
        else: out.append(im)
    if ff: ff.stdin.close(); ff.wait(); print(f, n, 'images')
    return out
if __name__ == '__main__':
    if 'essai' in sys.argv:
        I = rendre(H1, None, [.1, .9, 2.5, 3.9, 4.4, 5.5, 6.3, 7.5, 8.6, 9.7, 11.4]) + rendre(H2, None, [49.3, 50.2, 51.2, 52.4, 53.6, 56.3, 57.4]); w = 300; h = 533; P = Image.new('RGB', (w * 9, h * 2))
        for i, x in enumerate(I): P.paste(x.resize((w, h), Image.LANCZOS), (i % 9 * w, i // 9 * h))
        P.save('tmp/src/essai.jpg', quality=90); sys.exit()
    rendre(H1, 'tmp/hook.mp4'); rendre(H2, 'tmp/reel2.mp4')
