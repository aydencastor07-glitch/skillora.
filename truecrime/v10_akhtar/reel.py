#!/usr/bin/env python3
"""Vraies images -> tmp/m/r_*.mp4 : MIROIR, sous-titres d'origine remplis par la matière du dessus et du dessous, logo d'origine remplacé par notre badge (même place : rien de caché en plus, aucun flou), zooms, cercle et flèche.
usage : plans.py ; reel.py [nom...]"""
import os, sys, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp/m', exist_ok=True);
from plans import D, DUR
W, H, GW, GH, K = 576, 1024, 1080, 1920, 1080 / 576
ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a)))); mix = lambda a, b, u: a + (b - a) * u
F = lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', s)
def sortie(f, w, h): return subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (w, h), '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def lire(t0, n): return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '%.4f' % t0, '-i', 'src/orig.mp4', '-frames:v', str(n), '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3)
def _badge():
    k = K; b = Image.new('RGBA', (GW, GH)); d = ImageDraw.Draw(b); f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(45 * k)); x = [int(v * k) for v in (W - 254, 114, W - 80, 226)]; r = [x[0], x[3], x[2], int(269 * k)]
    d.rectangle(x, fill=(8, 8, 8, 255)); d.rectangle(r, fill=(200, 18, 28, 255)); f2 = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', int(33 * k))
    for c, t, g in ((x, 'CRIMINALS', f), (r, 'TRUE CASE', f2)): q = g.getbbox(t); d.text(((c[0] + c[2] - q[2] - q[0]) / 2, (c[1] + c[3] - q[3] - q[1]) / 2), t, font=g, fill=(255, 255, 255, 255))
    return np.array(b)
BG = _badge()
def poser(im, b): a = b[..., 3:] / 255.0; return (im * (1 - a) + b[..., 2::-1] * a).astype(np.uint8)
GR = [np.random.RandomState(k).normal(0, 1, (H, W)).astype(np.float32) for k in range(5)]; GR = [(lambda g: g / g.std())(cv2.GaussianBlur(g, (0, 0), 0.9)) for g in GR]; NI = [0]
def net(im, B=(160, 639, 408, 698)):   # efface le sous-titre d'origine : chaque colonne passe en douceur de la ligne du dessus à celle du dessous + grain
    x0, y0, x1, y1 = B; h = y1 - y0; f = im.astype(np.float32); g = f.copy(); l = lambda q: cv2.GaussianBlur(q.mean(0)[None], (0, 0), 1.2, sigmaY=0.01)[0]; hau = l(f[y0 - 5:y0, x0:x1]); bas = l(f[y1:y1 + 5, x0:x1]); u = np.linspace(0, 1, h)[:, None, None]; u = u * u * (3 - 2 * u); NI[0] += 1
    g[y0:y1, x0:x1] = hau[None] * (1 - u) + bas[None] * u + GR[NI[0] % 5][y0:y1, x0:x1, None] * 1.5; a = np.zeros((H, W), np.float32); a[y0:y1, x0:x1] = 1; a[y0:y1] = cv2.blur(a[y0:y1], (9, 1)); a = a[..., None]; return np.clip(f * (1 - a) + g * a, 0, 255).astype(np.uint8)
BL = (140, 639, 436, 698)
def cadre(im0, cx, cy, z, badge=True):   # (cx, cy) : point de l'image en miroir (0..576, 0..1024) placé au centre
    im = cv2.resize(cv2.flip(im0, 1), (GW, GH), interpolation=cv2.INTER_LANCZOS4)
    if badge: im = poser(im, BG)
    vx = min(max(cx * K * z - GW / 2, 0), GW * z - GW); vy = min(max(cy * K * z - GH * 0.47, 0), GH * z - GH)
    im = cv2.warpAffine(im, np.float32([[z, 0, -vx], [0, z, -vy]]), (GW, GH), flags=cv2.INTER_CUBIC); im = cv2.addWeighted(im, 1.5, cv2.GaussianBlur(im, (0, 0), 3), -0.5, 0); f = lambda a, b: (a * K * z - vx, b * K * z - vy); return im, f
def cercle(d, X, Y, rx, ry, u):
    Q = []
    for i in range(int(170 * u)): a = -2.2 + i / 170 * 6.9; r = 1 + 0.03 * math.sin(a * 2.1 + 0.6) + 0.05 * (i / 170 - .5); Q.append((X + math.cos(a) * rx * r, Y + math.sin(a) * ry * r))
    for co, ep, dx in (((0, 0, 0, 110), 22, 5), ((235, 22, 28, 255), 16, 0)):
        for i in range(1, len(Q)): ee = ep * (0.75 + 0.3 * math.sin(i * 0.05 + 1)); d.line([(Q[i - 1][0] + dx, Q[i - 1][1] + dx), (Q[i][0] + dx, Q[i][1] + dx)], fill=co, width=int(ee)); d.ellipse([Q[i][0] + dx - ee / 2, Q[i][1] + dx - ee / 2, Q[i][0] + dx + ee / 2, Q[i][1] + dx + ee / 2], fill=co)
def fleche(d, X, Y, rx, ry, a2, v, t):
    ux, uy = math.cos(a2), math.sin(a2); ds = 1 / math.hypot(ux / rx, uy / ry) + 30 + 20 * math.sin(t * 13) + 260 * (1 - v); px, py = X - ux * ds, Y - uy * ds; nx, ny = -uy, ux; LG = 280
    for co, dx in (((0, 0, 0, 110), 7), ((235, 22, 28, 255), 0)): d.polygon([(px + dx, py + dx)] + [(px - ux * l + nx * w + dx, py - uy * l + ny * w + dx) for l, w in ((118, 78), (100, 30), (LG, 20), (LG, -20), (100, -30), (118, -78))], fill=co)
def mot(im, t, t0, txt, x, y, taille, ang=2, fond=(226, 27, 36, 255)):   # même étiquette que dans la 3D
    if t < t0: return
    u = min(1, (t - t0) / 0.14); s = 1 + 0.55 * (1 - u) ** 2; f = F(int(taille * s)); d = ImageDraw.Draw(im); w = d.textlength(txt, font=f); h = int(taille * s * 1.45); c = Image.new('RGBA', (int(w) + int(56 * s), h), fond); ImageDraw.Draw(c).text((c.width / 2, h / 2), txt, font=f, fill='white', anchor='mm'); c = c.rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(c, (int(max(0, x - c.width / 2)), int(y - c.height / 2)))
def ecrire(nom, plan, duree=None):
    n = round((duree or DUR[nom]) * 30); ff = sortie('tmp/m/%s.mp4' % nom, GW, GH)
    for i in range(n): ff.stdin.write(plan(i, i / 30).tobytes())
    ff.stdin.close(); ff.wait(); print(nom, n, flush=True)
def habiller(im, dessin): ov = Image.new('RGBA', (GW, GH)); dessin(ov, ImageDraw.Draw(ov)); return poser(im, np.array(ov))

def r_hook():
    T1, T2 = 2.80, 3.60; A = lire(0.0, 90); B = lire(2.8, 30); C = lire(3.30, 80)
    V, N = np.array([255, 250]), 0
    def p(i, t):
        if t < T1: u = t / T1; im, f = cadre(net(A[i]), mix(300, 290, u), mix(500, 400, u), 1.0 + 0.16 * u * u); return im
        if t < T2:   # « Here he is » : son visage
            k = t - T1; j = i - round(T1 * 30); z = mix(1.75, 1.95, k / .8); im, f = cadre(net(B[j]), 292, 215, z); X, Y = f(276, 178); return habiller(im, lambda o, d: cercle(d, X, Y, 245, 330, ss(.06, .36, k)))
        k = t - T2; j = i - round(T2 * 30); z = mix(1.9, 2.25, k / (DUR['r_hook'] - T2)); im, f = cadre(net(C[j], BL), 262, 510, z); X, Y = f(225, 512)   # le couteau et l'aiguiseur
        return habiller(im, lambda o, d: (cercle(d, X, Y, 330, 200, ss(.10, .45, k)), fleche(d, X, Y, 330, 200, 1.0, ss(.5, .7, k), t) if k > .5 else 0))
    ecrire('r_hook', p)
def r_selfie():
    A = lire(30.3, 60)
    def p(i, t):
        u = t / DUR['r_selfie']; im, f = cadre(net(A[i]), 405, mix(470, 440, u), mix(1.45, 1.75, u)); n = min(70, int(70 * ss(0.0, 0.62, t))); return habiller(im, lambda o, d: mot(o, 9 if t > .62 else t + .0, 0, ('%d' % n) + ('+' if n >= 70 else ''), 290, 470, 190 if t < .62 else 215))
    ecrire('r_selfie', p)
def r_mug1():
    A = lire(12.0, 48)
    def p(i, t): u = t / DUR['r_mug1']; im, f = cadre(net(A[i], BL), 288, mix(500, 440, u), mix(1.02, 1.22, u)); return habiller(im, lambda o, d: mot(o, t, 0.62, 'ILYAS', 540, 1540, 150))
    ecrire('r_mug1', p)
def r_garde():
    A = lire(60.1, 75)
    def p(i, t): u = t / DUR['r_garde']; return cadre(net(A[i], BL), mix(270, 262, u), mix(400, 350, u), mix(1.10, 1.32, u))[0]
    ecrire('r_garde', p)
def r_feux():
    A = lire(53.3, 32)
    def p(i, t):
        u = t / DUR['r_feux']; im, f = cadre(net(A[i]), 288, 440, mix(1.0, 1.08, u))
        def d2(o, d): mot(o, 1, 0, 'HIS OWN VIDEO', 440, 1000, 92)
        return habiller(im, d2)
    ecrire('r_feux', p)
def r_fin():
    A = lire(63.6, 2)
    def p(i, t): return habiller(cadre(net(A[1]), 288, 470, 1.0 + 0.14 * t / 3)[0], lambda o, d: (mot(o, t, 1.46, 'TOO MUCH?', 330, 1430, 84, 3), mot(o, t, 2.38, 'NOT ENOUGH?', 640, 1575, 84, -3, (20, 22, 28, 255))))
    ecrire('r_fin', p)
if __name__ == '__main__':
    for n in sys.argv[1:] or ['r_hook', 'r_selfie', 'r_mug1', 'r_garde', 'r_feux', 'r_fin']: globals()[n]()
