#!/usr/bin/env python3
"""Sous-titres « pro » dessinés image par image (PIL) -> calque vidéo transparent (.mov qtrle) à superposer.
Styles :
  pilule : 2-3 mots par ligne, MAJUSCULES Poppins ExtraBold, blanc + contour noir + ombre ;
           le mot prononcé est sur une pilule jaune arrondie (texte noir) avec un petit « pop ».
  geant  : UN mot à la fois, très gros (Anton), contour épais, mots-clés en couleur, rebond + légère rotation.
  mot    : UN mot à la fois, taille moyenne, au centre de l'écran (Poppins ExtraBold), blanc + contour noir fin + ombre douce,
           mots-clés en jaune, petit « pop » à l'apparition (demande de l'utilisateur, v3 casse).
  neon   : phrase courte en Inter Black, mots déjà dits blancs, mot prononcé orange avec halo lumineux,
           mots pas encore dits légèrement transparents.
usage (module) : rendre(mots, duree, sortie.mov, style='pilule', y=0.68, cles=set())
  mots = [[texte, debut, fin], ...] (secondes)
"""
import math, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONTS = {'pop': '/home/user/skillora./temu/fonts/Poppins-ExtraBold.ttf',
         'anton': '/home/user/skillora./temu/fonts/Anton-Regular.ttf',
         'inter': '/home/user/skillora./truecrime/moteur/fonts/InterDisplay-Black.otf'}
_fc = {}
def F(n, s):
    k = (n, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[n], int(s))
    return _fc[k]

def nettoie(w):
    return re.sub(r'[.,!?;:"…]+$', '', w.replace('...', '')).strip()

def paquets(mots, maxmots=3, maxcar=18):
    out, cur = [], []
    for m in mots:
        cur.append(m)
        if len(cur) >= maxmots or sum(len(nettoie(x[0])) for x in cur) > maxcar or re.search(r'[.,!?…]$|\.\.\.$', m[0]):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

def ease_back(x):
    x = min(1, max(0, x)); c1 = 1.9; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2

def _ombre(layer, r=10, a=150, off=(0, 6)):
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    alpha = layer.getchannel('A').point(lambda v: v * a // 255)
    sh.putalpha(alpha); sh = sh.filter(ImageFilter.GaussianBlur(r))
    out = Image.new('RGBA', layer.size, (0, 0, 0, 0)); out.alpha_composite(sh, off); out.alpha_composite(layer)
    return out

def image_pilule(p, t, y, cles):
    f = F('pop', 84); esp = 26
    txt = [nettoie(w).upper() for w, a, b in p]
    larg = [f.getbbox(x)[2] - f.getbbox(x)[0] for x in txt]
    total = sum(larg) + esp * (len(txt) - 1)
    if total > W - 120:
        f = F('pop', int(84 * (W - 120) / total)); larg = [f.getbbox(x)[2] - f.getbbox(x)[0] for x in txt]; total = sum(larg) + esp * (len(txt) - 1)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = (W - total) // 2; cy = int(y * H); asc = f.getbbox('A')[1]; hh = f.getbbox('AGJ')[3] - asc
    a0 = p[0][1]; apparition = ease_back((t - a0) / 0.18)
    for i, (w, a, b) in enumerate(p):
        actif = a <= t < (p[i + 1][1] if i + 1 < len(p) else 1e9)
        bx = f.getbbox(txt[i])
        if actif:
            k = ease_back((t - a) / 0.14); s = 0.82 + 0.18 * k
            pw, ph = (larg[i] + 36) * s, (hh + 30) * s
            cx = x + larg[i] / 2
            coul = (255, 60, 60, 255) if nettoie(w).upper() in cles else (255, 212, 0, 255)
            d.rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], int(22 * s), fill=coul)
            d.text((x - bx[0], cy - hh / 2 - asc), txt[i], font=f, fill=(15, 15, 15, 255))
        else:
            d.text((x - bx[0], cy - hh / 2 - asc), txt[i], font=f, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
        x += larg[i] + esp
    L = _ombre(L, 12, 140)
    if apparition < 1:  # petite montée à l'apparition du groupe
        s = 0.9 + 0.1 * apparition; L2 = L.resize((int(W * s), int(H * s)), Image.BILINEAR)
        L = Image.new('RGBA', (W, H)); L.alpha_composite(L2, ((W - L2.width) // 2, int(cy - cy * s)))
    return L

def image_geant(m, t, y, cles, idx):
    w, a, b = m; txt = nettoie(w).upper()
    f = F('anton', 170)
    while f.getbbox(txt)[2] > W - 100 and f.size > 70: f = F('anton', f.size - 8)
    k = ease_back((t - a) / 0.16); s = 0.6 + 0.4 * k; rot = (-4 if idx % 2 else 4) * (1 - min(1, (t - a) / 0.16))
    coul = (255, 212, 0, 255) if txt in cles else (255, 255, 255, 255)
    bb = f.getbbox(txt); tw, th = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    T = Image.new('RGBA', (tw, th)); ImageDraw.Draw(T).text((20 - bb[0], 20 - bb[1]), txt, font=f, fill=coul, stroke_width=12, stroke_fill=(0, 0, 0, 255))
    T = T.resize((max(1, int(tw * s)), max(1, int(th * s))), Image.BICUBIC).rotate(rot, expand=True, resample=Image.BICUBIC)
    L = Image.new('RGBA', (W, H)); L.alpha_composite(T, ((W - T.width) // 2, int(y * H - T.height / 2)))
    return _ombre(L, 14, 160)

LIVRES = True      # False quand les nombres ne sont pas des prix (200 enfants, 200 assiettes)
def image_mot(m, t, y, cles, taille=86):
    w, a, b = m; txt = nettoie(w).upper()
    if LIVRES and txt.replace(',', '').isdigit() and len(txt) >= 3 and txt.endswith('00'): txt = '£' + txt  # 200 / 400 -> £200 / £400
    f = F('pop', taille)
    while f.getbbox(txt)[2] > W - 140 and f.size > 40: f = F('pop', f.size - 4)
    k = ease_back((t - a) / 0.13); s = 0.86 + 0.14 * k
    coul = (255, 214, 0, 255) if nettoie(w).upper() in cles or txt.startswith('£') else (255, 255, 255, 255)
    bb = f.getbbox(txt); tw, th = bb[2] - bb[0] + 30, bb[3] - bb[1] + 30
    T = Image.new('RGBA', (tw, th)); ImageDraw.Draw(T).text((15 - bb[0], 15 - bb[1]), txt, font=f, fill=coul, stroke_width=7, stroke_fill=(0, 0, 0, 255))
    T = T.resize((max(1, int(tw * s)), max(1, int(th * s))), Image.BICUBIC)
    L = Image.new('RGBA', (W, H)); L.alpha_composite(T, ((W - T.width) // 2, int(y * H - T.height / 2)))
    return _ombre(L, 10, 150, (0, 5))

def image_neon(p, t, y, cles):
    f = F('inter', 78); esp = 22
    txt = [nettoie(w) for w, a, b in p]
    larg = [f.getbbox(x)[2] - f.getbbox(x)[0] for x in txt]; total = sum(larg) + esp * (len(txt) - 1)
    if total > W - 120:
        f = F('inter', int(78 * (W - 120) / total)); larg = [f.getbbox(x)[2] - f.getbbox(x)[0] for x in txt]; total = sum(larg) + esp * (len(txt) - 1)
    base = Image.new('RGBA', (W, H)); glow = Image.new('RGBA', (W, H))
    d, g = ImageDraw.Draw(base), ImageDraw.Draw(glow)
    x = (W - total) // 2; cy = int(y * H); asc = f.getbbox('A')[1]; hh = f.getbbox('AGJ')[3] - asc
    for i, (w, a, b) in enumerate(p):
        fin = p[i + 1][1] if i + 1 < len(p) else 1e9; bx = f.getbbox(txt[i]); pos = (x - bx[0], cy - hh / 2 - asc)
        if a <= t < fin:
            k = min(1, (t - a) / 0.12); oy = -10 * (1 - k)
            c = (255, 70, 70, 255) if txt[i].upper() in cles else (255, 150, 30, 255)
            g.text((pos[0], pos[1] + oy), txt[i], font=f, fill=c[:3] + (255,))
            d.text((pos[0], pos[1] + oy), txt[i], font=f, fill=c, stroke_width=5, stroke_fill=(20, 10, 0, 255))
        elif t >= a:
            d.text(pos, txt[i], font=f, fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
        else:
            d.text(pos, txt[i], font=f, fill=(255, 255, 255, 110), stroke_width=5, stroke_fill=(0, 0, 0, 90))
        x += larg[i] + esp
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    out = Image.new('RGBA', (W, H)); out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(_ombre(base, 10, 130))
    return out

def rendre(mots, duree, sortie, style='pilule', y=0.68, cles=frozenset()):
    cles = {c.upper() for c in cles}
    pq = paquets(mots, 1 if style in ('geant', 'mot') else 3)
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-c:v', 'qtrle', sortie], stdin=subprocess.PIPE)
    vide = Image.new('RGBA', (W, H)).tobytes()
    for n in range(int(round(duree * FPS))):
        t = n / FPS; img = None
        for j, p in enumerate(pq):
            fin = pq[j + 1][0][1] if j + 1 < len(pq) else p[-1][2] + 0.3
            if p[0][1] <= t < fin:
                if style == 'pilule': img = image_pilule(p, t, y, cles)
                elif style == 'neon': img = image_neon(p, t, y, cles)
                elif style == 'mot': img = image_mot(p[0], t, y, cles)
                else: img = image_geant(p[0], t, y, cles, j)
                break
        proc.stdin.write(img.tobytes() if img else vide)
    proc.stdin.close(); proc.wait()
