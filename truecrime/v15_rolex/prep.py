#!/usr/bin/env python3
"""Vraies images (caméra de la police, photos de l'enquête, via la vidéo d'origine) -> tmp/r1.mp4 (accroche, passage rejoué, « This is Megan »), r2 (billets), r3 (vrai son rejoué), r4 (photo de police).
MIROIR (sauf billets et montre : texte), notre boîte de sous-titre posée exactement sur celle d'origine, badge « CRIMINALS » sur leur logo, zooms, cercle rouge. Aucune retouche des visages."""
import os, math, subprocess, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp/src', exist_ok=True); W, H = 1080, 1920; FT = '../moteur/fonts/InterDisplay-Black.otf'
VERT, ROUGE, NOIR = (14, 122, 58), (224, 27, 36), (8, 8, 9); ss = lambda k, a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (k - a) / (b - a))))
def lire(t0, d, mir):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(t0), '-t', str(d), '-i', 'ref/source.mp4', '-vf', 'fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.45', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout; a = np.frombuffer(p, np.uint8).reshape(-1, H, W, 3); return a[:, :, ::-1] if mir else a
_c = {}
def src(nom):
    if nom not in _c: t, d, m = dict(cam=(0, 6.2, 1), billets=(47, .1, 0), selfie=(52, .1, 1), montre=(62, .1, 0), photo=(77, .1, 1))[nom]; _c[nom] = lire(t, d, m)
    return _c[nom]
def cadre(im, z, cx, cy):
    w, h = W / z, H / z; x = min(W - w, max(0, cx - w / 2)); y = min(H - h, max(0, cy - h / 2)); M = np.float32([[z, 0, -x * z], [0, z, -y * z]]); return Image.fromarray(cv2.warpAffine(np.ascontiguousarray(im), M, (W, H), flags=cv2.INTER_CUBIC)), lambda px, py: ((px - x) * z, (py - y) * z)
def badge(a, p, mir):
    (x0, y0), (x1, y1) = (p(614, 214), p(926, 502)) if mir else (p(154, 214), p(466, 502)); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return
    d = ImageDraw.Draw(a); d.rectangle((x0, y0, x1, y1), fill=NOIR); n = int((x1 - x0) * .265)
    if n < 36 or y1 - y0 < n: return
    f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', n); q = f.getbbox('CRIMINALS'); d.text(((x0 + x1 - q[2] - q[0]) / 2, (y0 + y1 - q[3] - q[1]) / 2), 'CRIMINALS', font=f, fill=(255, 255, 255))
def boite(a, txt, y, taille, fond, e=1, r=0, x=W // 2, coul=(255, 255, 255), mini=0, rond=0, haut=1.30):
    if e <= 0: return
    f = ImageFont.truetype(FT, int(taille)); q = f.getbbox(txt); tw, th = q[2] - q[0], q[3] - q[1]; hb = int(taille * haut); lb = int(max(tw + taille * .75, mini)); L = Image.new('RGBA', (lb, hb)); g = ImageDraw.Draw(L); g.rounded_rectangle((0, 0, lb - 1, hb - 1), rond, fill=fond + (255,)); g.text(((lb - tw) / 2 - q[0], (hb - th) / 2 - q[1]), txt, font=f, fill=coul + (255,)); s = 1 + .5 * (1 - e) ** 2
    if s > 1.001: L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS)
    if r: L = L.rotate(r, expand=True, resample=Image.BICUBIC)
    L.putalpha(L.getchannel('A').point(lambda v: int(v * e))); a.paste(L, (int(x - L.width / 2), int(y - L.height / 2)), L)
def cercle(a, k, t0, c, rx, ry):
    u = ss(k, t0, t0 + .28)
    if u <= 0: return
    S = 2; L = Image.new('RGBA', (W * S, H * S)); g = ImageDraw.Draw(L); P = [((c[0] + math.cos(-2.2 + 6.6 * u * i / 90) * rx * (1 + .03 * i / 90)) * S, (c[1] + math.sin(-2.2 + 6.6 * u * i / 90) * ry * (1 + .05 * i / 90)) * S) for i in range(91)]; g.line(P, fill=(255, 30, 36, 255), width=13 * S, joint='curve'); L = L.resize((W, H), Image.LANCZOS); a.paste(L, (0, 0), L)
# sous-titres d'origine : (début, fin, notre texte, qui parle, largeur et hauteur de LEUR boîte à recouvrir, en px 1080×1920)
ST = [(0, 1.29, 'Is that a Rolex?', 'p', 330, 74), (1.29, 2.485, "Yeah, it's not real.", 'm', 360, 74), (2.485, 3.89, 'Can I have a look at it?', 'p', 425, 130), (4.385, 4.585, 'Why?', 'm', 190, 74), (4.585, 5.085, "You can't.", 'm', 260, 74), (5.085, 5.99, "You're not taking it off me.", 'm', 500, 74)]
def legende(a, s, p, z):
    for t0, t1, x, q, lo, ha in ST:
        if t0 <= s + 1e-3 < t1: cx, cy = p(540, 1312); ta = min(62 * z ** .5, 62 * 1.25); boite(a, x, cy, ta, NOIR, 1, 0, cx, (124, 205, 255) if q == 'p' else (255, 224, 40), mini=(lo + 24) * z, rond=14, haut=max(1.5, (ha + 22) * z / ta))
MB = [(0, 575, 1590), (.7, 590, 1560), (1.3, 600, 1520), (1.6, 600, 1535), (2.3, 560, 1600), (2.8, 555, 1620), (3.3, 560, 1600)]
def bouche(s): t = [m[0] for m in MB]; return float(np.interp(s, t, [m[1] for m in MB])), float(np.interp(s, t, [m[2] for m in MB]))
def cam(z0, z1, s0, v=1, coup=.10, sur=None, cer=None):
    def f(k, D):
        s = s0 + k * v; S = src('cam'); i = s * 30; j = min(len(S) - 1, int(i + 1e-4)); im = S[j] if v == 1 or j + 1 >= len(S) else cv2.addWeighted(np.ascontiguousarray(S[j]), 1 - (i - j), np.ascontiguousarray(S[j + 1]), i - j, 0); z = z0 + (z1 - z0) * k / D + coup * max(0, 1 - k / .15) ** 2; c = sur or (540, 1010); a, p = cadre(im, max(1, z), *c); badge(a, p, 1); legende(a, s if v == 1 else s0 + .05, p, z)
        if cer is not None: cercle(a, k, cer, p(*bouche(s)), 150 * z, 95 * z)
        return a
    return f
def megan(k, D): a, p = cadre(src('selfie')[0], 1.0 + .07 * k / D + .10 * max(0, 1 - k / .15) ** 2, 540, 900); badge(a, p, 1); boite(a, 'MEGAN', p(540, 1312)[1], 128, ROUGE, 1, 1.5, p(540, 0)[0], mini=480); return a
def montre(k, D): a, p = cadre(src('montre')[0], 1.80 + .10 * k / D, 770, 700); boite(a, 'FAKE?', 1480, 150, ROUGE, ss(k, .10, .24), 3); return a
def billets(k, D):
    if k < 1.25: a, p = cadre(src('billets')[0], 1.0 + .16 * k / 1.25, 560, 1000)
    else: q = k - 1.25; a, p = cadre(src('billets')[0], 2.10 - .30 * ss(q, 0, 1.3), 660, 690)
    badge(a, p, 0); u = ss(k, .05, 1.45); v = 158000 * u; y = p(540, 1312)[1]; boite(a, '£158,000' if u >= 1 else f'£{int(v) // 1000:,},{int(abs(math.sin(k * 97)) * 999):03d}' if v >= 1000 else '£0', y if k < 1.25 else 1500, 142, VERT, 1, 0, p(540, 0)[0] if k < 1.25 else 540, mini=620); return a
def photo(k, D): a, p = cadre(src('photo')[0], 1.0 + .10 * k / D + .10 * max(0, 1 - k / .15) ** 2, 540, 860); badge(a, p, 1); boite(a, '4 YEARS 3 MONTHS' if k > .0 else '', p(540, 1318)[1], 92, ROUGE, 1, 0, p(540, 0)[0], mini=560, haut=1.5); return a
V = {'r1': [(0, .72, cam(1.0, 1.05, 0, coup=0)), (.72, 2.8333, cam(1.12, 1.22, 1.28, coup=.06, sur=(540, 1250))), (2.8333, 4.2667, cam(1.12, 1.18, 4.3866, coup=.06, sur=(470, 1010))), (4.2667, 5.2333, cam(1.45, 1.62, 1.30, coup=.16, sur=(580, 1440), cer=.42)), (5.2333, 6.4, cam(1.95, 2.25, 1.32, .5, coup=.10, sur=(590, 1470))), (6.4, 7.3333, montre), (7.3333, 8.7333, cam(1.30, 1.55, 1.30, .8, coup=.12, sur=(570, 1380))), (8.7333, 10.0333, megan)],
     'r2': [(30.9667, 33.5, billets)], 'r3': [(45.0667, 45.7667, cam(1.25, 1.32, 0, coup=.08, sur=(560, 1400))), (45.7667, 46.7667, cam(1.55, 1.75, 1.29, coup=.08, sur=(590, 1440), cer=.30))], 'r4': [(54.4333, 56.7667, photo)]}
def rendre(n, apercu=None):
    Lp = V[n]; T0 = Lp[0][0]; nb = round((Lp[-1][1] - T0) * 30); ff = None if apercu else subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f'tmp/{n}.mp4'], stdin=subprocess.PIPE); out = []
    for i in (range(nb) if apercu is None else [round((t - T0) * 30) for t in apercu]):
        t = T0 + i / 30; a, b, f = next(x for x in Lp if x[0] - 1e-3 <= t + 2e-3 < x[1] or x is Lp[-1]); im = f(max(0, t - a), b - a)
        fl = max(0, 1 - (t - a) / .10) * .35 if t - a >= 0 and a > 3 else 0
        if fl: im = Image.blend(im, Image.new('RGB', (W, H), (255, 255, 255)), fl)
        ff.stdin.write(im.tobytes()) if ff else out.append(im)
    if ff: ff.stdin.close(); ff.wait(); print(n, nb, 'images')
    return out
if __name__ == '__main__':
    if 'essai' in sys.argv:
        I = rendre('r1', [.2, .9, 2.0, 2.9, 3.3, 3.8, 4.9, 5.8, 6.9, 8.2, 9.4]) + rendre('r2', [31.1, 31.9, 33.2]) + rendre('r3', [45.4, 46.4]) + rendre('r4', [54.5, 56.5]); w = 300; h = 533; P = Image.new('RGB', (w * 9, h * 2))
        for i, x in enumerate(I): P.paste(x.resize((w, h), Image.LANCZOS), (i % 9 * w, i // 9 * h))
        P.save('tmp/src/essai.jpg', quality=90); sys.exit()
    for n in [x for x in sys.argv[1:] if x in V] or V: rendre(n)
