#!/usr/bin/env python3
"""Vidéo 2 true crime : le commerçant de Smethwick qui enferme les braqueurs.
100 % vraie vidéo de surveillance (styles_ref/ref1.mp4), recadrée 9:16 AU-DESSUS des
sous-titres incrustés (y < 740) -> plus aucun texte de l'autre créateur.
Plans courts, zooms, ralentis, arrêt sur image, secousses, flashs, étiquettes.
Narration britannique (Bradford) x1.08 + 2 petites pauses, effets sonores ElevenLabs,
sous-titres mot par mot. Pas de musique. Coupe nette après le dernier mot."""
import json, os, re, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
REF = os.path.join(ICI, '..', '..', 'styles_ref', 'ref1.mp4')
FONT = os.path.join(ICI, '..', 'moteur', 'fonts', 'InterDisplay-Black.otf')
W, H, FPS = 1080, 1920, 30
SW, SH = 576, 740            # zone utile de la source (sous-titres incrustés en dessous)
BW = SH * 9 / 16             # largeur de fenêtre 9:16 à zoom 1
VIT = 1.1                     # même vitesse que la vidéo 1 (Gavin Collins)
PAUSES = [(17.58, 0.6), (20.12, 0.45)]   # (temps narration d'origine, durée ajoutée)

# Les plans ont été calés sur la 1re prise (ton « excited », mots_excited.json).
# Nouvelle prise au ton « serious » comme la vidéo 1 : on convertit les anciens temps
# vers les nouveaux mot par mot (o2n), puis vers le temps du montage.
_old = json.load(open(P('audio', 'mots_excited.json'))); _new = json.load(open(P('audio', 'mots.json')))
_A = np.array([v for w in _old for v in (w[1], w[2])]); _N = np.array([v for w in _new for v in (w[1], w[2])])
def o2n(s):
    return float(np.interp(s, _A, _N))

def tnN(x):                  # temps de la narration actuelle -> temps du montage
    return x / VIT + sum(d for p, d in PAUSES if x >= o2n(p))

def tn(s):                   # temps d'origine (plans, effets) -> temps du montage
    if isinstance(s, tuple): return s[1]            # ('o', t) = déjà en temps du montage
    return tnN(o2n(s))
B3 = lambda s0, k: ('o', tn(s0) + k)               # instant k secondes après le début d'un plan 3D

# ---------- plans : (s0, s1, ref0, ref1, (cx,cy,z) début, (cx,cy,z) fin, options) ----------
# '3d:nom' = plan d'animation 3D (moteur/magasin.html -> anim3d.mp4), pour ce que les caméras n'ont pas filmé
PLANS = [
    (0.00, 1.62, 0.0, 1.6, (265, 380, 1.05), (255, 390, 1.2),
     dict(tags=[('SHOPKEEPER', [(0.4, 130, 420), (0.9, 150, 430), (1.4, 85, 410), (1.6, 85, 410)], None, 0.35),
                ('ROBBER', [(0.9, 380, 330), (1.4, 313, 280), (1.6, 313, 280)], None, 0.95)])),
    (1.62, 2.60, 47.4, 48.4, (380, 260, 1.35), (380, 250, 1.6), dict(flash=1)),
    (2.60, 4.50, 52.0, 53.9, (330, 380, 1.0), (330, 360, 1.15), dict(glitch=1)),
    (4.50, 6.60, '3d:arrivee', None, None, None, dict(flash=1)),
    (6.60, 7.45, 7.6, 9.3, (300, 370, 1.05), (300, 360, 1.25), dict(glitch=1)),
    (7.45, 10.05, 10.6, 13.4, (290, 400, 1.1), (330, 330, 1.45), dict(flash=1, punch=7.6)),
    (10.05, 11.55, 13.4, 15.0, (300, 380, 1.0), (300, 370, 1.1), dict()),
    (11.55, 12.70, 17.5, 17.5, (230, 280, 1.15), (210, 230, 1.45),
     dict(flash=1, freeze=1, ring=(198, 196), tags=[('SHOPKEEPER', 198, 196, 11.6)])),
    (12.70, 14.45, '3d:course', None, None, None, dict(glitch=1)),
    (14.45, 16.12, 17.7, 18.8, (200, 420, 1.3), (230, 430, 1.5), dict(flash=1)),
    (16.12, 17.58, '3d:bouteilles', None, None, None, dict(flash=1, chocs=[B3(16.12, 0.3)])),
    (17.58, 20.12, '3d:porte', None, None, None, dict(chocs=[B3(17.58, 0.5)])),
    (20.12, 21.46, '3d:sortie', None, None, None, dict(glitch=1)),
    (21.46, 23.52, 39.3, 41.3, (330, 350, 1.0), (330, 340, 1.15), dict(flash=1, tampon=('LOCKED IN', 22.4))),
    (23.52, 24.86, 33.3, 34.7, (330, 260, 1.2), (330, 240, 1.4), dict(flash=1, chocs=[23.75])),
    (24.86, 25.86, 25.0, 26.1, (330, 420, 1.15), (330, 420, 1.3), dict(chocs=[24.95, 25.3])),
    (25.86, 27.42, 42.6, 44.6, (320, 350, 1.15), (330, 330, 1.45), dict(glitch=1)),
    (27.42, 29.72, '3d:foule', None, None, None, dict(flash=1)),
    (29.72, 31.20, 54.2, 56.4, (300, 330, 1.0), (300, 270, 1.25), dict(glitch=1, tags=[('THE BACK', 300, 110, 30.3)])),
    (31.20, 34.92, '3d:fenetre', None, None, None, dict(flash=1)),
    (34.92, 36.00, 2.0, 3.2, (300, 380, 1.0), (300, 380, 1.2), dict(flash=1)),
]
ANIM = P('anim3d.mp4')
OFF3D = {}
_c = 0.0
for _n, _d in json.load(open(os.path.join(ICI, '..', 'moteur', 'magasin_plans.json'))):
    OFF3D[_n] = _c; _c += _d
FIN = tnN(_new[-1][2])

def lire(r0, r1):
    n = max(2, int(math.ceil((r1 - r0) * FPS)) + 3)
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', '%.3f' % r0, '-i', REF, '-frames:v', str(n),
                          '-vf', 'crop=%d:%d:0:0' % (SW, SH), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8)
    return a.reshape(-1, SH, SW, 3)

def lisse(u):
    u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

# ---------- éléments graphiques ----------
f_tag = ImageFont.truetype(FONT, 46)
f_rec = ImageFont.truetype(FONT, 40)
f_tamp = ImageFont.truetype(FONT, 120)
yy, xx = np.mgrid[0:H, 0:W]
VIGN = (1 - 0.42 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)).clip(0.45, 1)[..., None].astype(np.float32)

def tag(d, x, y, txt, k):
    """étiquette rouge reliée par une ligne au point (x,y) ; k = apparition 0..1"""
    if k <= 0: return
    bw = d.textlength(txt, font=f_tag) + 44; bh = 70
    bx = min(max(x - bw / 2, 30), W - 30 - bw)
    by = y - 260 if y - 260 > 160 else y + 190
    s = lisse(k)
    ly = by + bh if by < y else by
    d.line([(x, y), (x + (bx + bw / 2 - x) * s, y + (ly - y) * s)], fill=(255, 255, 255), width=6)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 40, 40), outline=(255, 255, 255), width=4)
    if s > 0.5:
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 14, fill=(225, 30, 30), outline=(255, 255, 255), width=4)
        d.text((bx + 22, by + 9), txt, font=f_tag, fill=(255, 255, 255))

def tampon(img, txt, k):
    if k <= 0: return img
    s = 1.0 + 1.6 * (1 - lisse(min(k * 3, 1)))
    tw = int(f_tamp.getlength(txt)) + 80
    c = Image.new('RGBA', (tw, 190), (0, 0, 0, 0)); dc = ImageDraw.Draw(c)
    dc.rounded_rectangle([6, 6, tw - 6, 184], 18, outline=(235, 30, 30, 255), width=12, fill=(0, 0, 0, 70))
    dc.text((40, 22), txt, font=f_tamp, fill=(235, 30, 30, 255))
    c = c.rotate(-9, expand=True, resample=Image.BICUBIC)
    c = c.resize((int(c.width * s * 0.85), int(c.height * s * 0.85)), Image.BICUBIC)
    img.paste(c, (W // 2 - c.width // 2, 560 - c.height // 2), c)
    return img

def rec(d, t):
    if int(t * 2) % 2 == 0:
        d.ellipse([838, 122, 868, 152], fill=(255, 30, 30))
    d.text((882, 114), 'REC', font=f_rec, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))

# ---------- rendu image par image ----------
def rendu_video(sortie, debut=0.0, fin=None):
    fin = FIN if fin is None else fin
    enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', sortie],
                           stdin=subprocess.PIPE)
    rnd = random.Random(7)
    chocs_g = [tn(c) for p in PLANS for c in p[6].get('chocs', [])]
    nf = int(round(fin * FPS))
    cache = {}; dernier = None
    for i in range(int(debut * FPS), nf):
        t = i / FPS
        k = max((j for j, p in enumerate(PLANS) if tn(p[0]) <= t + 1e-6), default=0)
        s0, s1, r0, r1, A, B, o = PLANS[k]
        T0, T1 = (0.0 if k == 0 else tn(s0)), tn(s1)
        u = (t - T0) / (T1 - T0)
        if isinstance(r0, str):                 # ---- plan 3D : image telle quelle (sa caméra bouge déjà) ----
            if k not in cache:
                for v in cache.values():
                    if hasattr(v, "kill"): v.kill()
                cache.clear(); nom = r0[3:]
                cache[k] = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', '%.3f' % OFF3D[nom], '-i', ANIM, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            buf = cache[k].stdout.read(W * H * 3)
            if len(buf) == W * H * 3: dernier = buf
            im = Image.frombytes('RGB', (W, H), dernier)
            im = ImageEnhance.Contrast(im).enhance(1.06)
            arr = np.asarray(im).astype(np.float32) * (0.35 + 0.65 * VIGN)
            if o.get('glitch') and t - T0 < 0.14:
                dx = int(26 * (1 - (t - T0) / 0.14)) + 4
                arr[..., 0] = np.roll(arr[..., 0], dx, 1); arr[..., 2] = np.roll(arr[..., 2], -dx, 1)
            if o.get('flash') and t - T0 < 0.12:
                al = 0.85 * (1 - (t - T0) / 0.12); arr = arr * (1 - al) + 255 * al
            for c in chocs_g:
                if 0 <= t - c < 0.07: arr = arr * 0.5 + 127
            enc.stdin.write(arr.clip(0, 255).astype(np.uint8).tobytes())
            continue
        if k not in cache:
            for v in cache.values():
                if hasattr(v, 'kill'): v.kill()
            cache.clear(); cache[k] = lire(r0, r1)
        fr = cache[k]
        # temps source (accéléré en fin de plan si ff)
        uu = u if not o.get('ff') else u ** 0.8
        rt = 0 if o.get('freeze') else (r1 - r0) * uu * FPS
        a = min(int(rt), len(fr) - 1); b = min(a + 1, len(fr) - 1); w = rt - int(rt)
        src = fr[a].astype(np.float32) * (1 - w) + fr[b].astype(np.float32) * w
        e = lisse(u)
        cx, cy, z = [A[j] + (B[j] - A[j]) * e for j in range(3)]
        if o.get('punch') and t >= tn(o['punch']):
            z *= 1 + 0.18 * math.exp(-(t - tn(o['punch'])) * 3)
        # secousses
        sh = sum(28 * math.exp(-(t - c) * 7) for c in chocs_g if 0 <= t - c < 0.8)
        if t < 1.62 / VIT: sh += 6
        cx += rnd.uniform(-1, 1) * sh / 2.5; cy += rnd.uniform(-1, 1) * sh / 2.5
        ww, hh = BW / z, SH / z
        cx = min(max(cx, ww / 2), SW - ww / 2); cy = min(max(cy, hh / 2), SH - hh / 2)
        x0, y0 = cx - ww / 2, cy - hh / 2
        im = Image.fromarray(src.clip(0, 255).astype(np.uint8)).transform((W, H), Image.EXTENT, (x0, y0, x0 + ww, y0 + hh), Image.BICUBIC)
        im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 2))
        im = ImageEnhance.Contrast(im).enhance(1.12)
        im = ImageEnhance.Color(im).enhance(0.75 if o.get('freeze') else 1.15)
        sc = W / ww
        conv = lambda px, py: ((px - x0) * sc, (py - y0) * sc)
        arr = np.asarray(im).astype(np.float32) * VIGN
        # glitch RGB au début du plan
        if o.get('glitch') and t - T0 < 0.14:
            dx = int(26 * (1 - (t - T0) / 0.14)) + 4
            arr[..., 0] = np.roll(arr[..., 0], dx, 1); arr[..., 2] = np.roll(arr[..., 2], -dx, 1)
            for _ in range(5):
                yb = rnd.randint(0, H - 120); hb = rnd.randint(20, 110)
                arr[yb:yb + hb] = np.roll(arr[yb:yb + hb], rnd.randint(-80, 80), 1)
        # flash blanc
        if o.get('flash') and t - T0 < 0.12:
            al = 0.85 * (1 - (t - T0) / 0.12); arr = arr * (1 - al) + 255 * al
        for c in chocs_g:
            if 0 <= t - c < 0.07: arr = arr * 0.5 + 127
        im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        if o.get('ring'):
            rx, ry = conv(*o['ring']); r = 120 + 20 * math.sin(t * 9)
            d.ellipse([rx - r, ry - r, rx + r, ry + r], outline=(255, 40, 40), width=9)
        for txt, px, py, ts in o.get('tags', []):
            if isinstance(px, list):          # suivi : [(temps source, x, y), ...]
                cur = r0 + rt / FPS
                px, py = px[0][1], px[0][2]
                for (ta, xa, ya), (tb, xb, yb) in zip(o_tr := [q for q in dict(o)['tags'] if q[0] == txt][0][1], o_tr[1:]):
                    if ta <= cur <= tb:
                        f = (cur - ta) / (tb - ta); px, py = xa + (xb - xa) * f, ya + (yb - ya) * f
                    elif cur > tb:
                        px, py = xb, yb
            tag(d, *conv(px, py), txt, (t - tn(ts)) / 0.18)
        if o.get('ff'):
            d.text((70, 260), '>> x2', font=f_tamp, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        rec(d, t)
        if o.get('tampon'):
            im = tampon(im, o['tampon'][0], (t - tn(o['tampon'][1])) / 0.5)
        enc.stdin.write(im.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait()

# ---------- sous-titres ----------
def sous_titres():
    mots = [(w, tnN(a), tnN(b)) for w, a, b in _new]
    CLES = {'SHOPKEEPER', 'TRAPPED', 'MACHETEWIELDING', 'ROBBERS', 'BALACLAVAS', 'MACHETES', 'CASH', 'BOTTLES', 'SMASHED',
            'SLAMMED', 'LOCKED', 'SLASHED', 'HEADLOCK', 'CROWD', 'BATHROOM', 'WINDOW', 'LEGGED'}
    paquets, cur = [], []
    for m in mots:
        cur.append(m)
        if len(cur) == 3 or sum(len(x[0]) for x in cur) > 16 or re.search(r'[.,!?]$', m[0]) or m[0].endswith('...'):
            paquets.append(cur); cur = []
    if cur: paquets.append(cur)
    ts = lambda t: '%d:%02d:%02d.%02d' % (t // 3600, t % 3600 // 60, int(t % 60), int(round((t % 1) * 100)) % 100)
    ev = []
    for p in paquets:
        for i, (w, a, b) in enumerate(p):
            fin = p[i + 1][1] if i + 1 < len(p) else max(b, a + 0.25)
            txt = []
            for j, (x, _, _) in enumerate(p):
                u = re.sub(r'[.,!?;:"]+$', '', x.replace('...', '')).upper()
                nu = re.sub(r'[^A-Z0-9]', '', u)
                col = '&H0024E8FF&' if j == i else ('&H003C3CFF&' if nu in CLES else '&HFFFFFF&')
                txt.append('{\\c%s}%s' % (col, u))
            ev.append([a, min(fin, FIN), ' '.join(txt)])
    ev.sort(key=lambda e: e[0])
    for i in range(len(ev) - 1): ev[i][1] = min(ev[i][1], ev[i + 1][0])      # jamais deux sous-titres en même temps
    ev = ['Dialogue: 0,%s,%s,S,,0,0,0,,{\\pos(540,1300)}%s' % (ts(a), ts(b), x) for a, b, x in ev]
    open(P('sous_titres.ass'), 'w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,7,3,5,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n')

# ---------- effets sonores (fichier, temps narration, volume) ----------
SFX = [('coups', 0.0, .55), ('lame', 1.62, .9), ('glitch', 2.60, .5),
       ('whoosh', 4.45, .5), ('pas', 4.6, .6), ('glitch', 6.58, .45),
       ('lame', 7.6, .7), ('shutter', 11.55, .8), ('boom', 11.55, .45), ('glitch', 12.68, .45),
       ('pas', 12.8, .7), ('whoosh', 14.4, .4), ('whoosh', 16.10, .45),
       ('bouteilles', B3(16.12, 0.30), 1.0), ('porte_claque', B3(17.58, 0.50), 1.0), ('impact', B3(17.58, 0.52), .7),
       ('coups', B3(17.58, 0.9), .5), ('pas', 20.12, .7), ('glitch', 20.10, .45), ('boom', 22.40, .6),
       ('lame', 23.70, .9), ('coups', 24.90, .8), ('glitch', 25.84, .45), ('impact', 26.84, .8),
       ('foule', 27.42, .75), ('glitch', 29.70, .45), ('pas', 29.9, .5),
       ('fenetre', B3(31.2, 0.0), .9), ('impact', B3(31.2, 1.15), .7), ('pas', B3(31.2, 1.2), .7), ('impact', B3(31.2, 1.95), .6),
       ('whoosh', 34.90, .45)]

def mixage(video, sortie):
    ins = ['-i', video, '-i', P('audio', 'narration.mp3')]
    fc = []
    bornes = [0.0] + [o2n(p) for p, _ in PAUSES] + [99]
    nn = []
    for j in range(len(bornes) - 1):
        a, b = bornes[j], bornes[j + 1]
        fc.append('[1:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,atempo=%.2f,adelay=%d:all=1[n%d]' % (a, b, VIT, int(tnN(a) * 1000), j))
        nn.append('[n%d]' % j)
    k = 2; sx = []
    for nom, s, vol in SFX:
        ins += ['-i', P('sfx', nom + '.mp3')]
        extra = ',atrim=0:1.7,afade=t=out:st=1.4:d=0.3' if nom == 'coups' else ''
        if nom == 'foule': extra = ',afade=t=in:d=0.6,atrim=0:3.2,afade=t=out:st=2.4:d=0.8'
        fc.append('[%d:a]aresample=48000%s,volume=%.2f,adelay=%d:all=1[s%d]' % (k, extra, vol, int(tn(s) * 1000), k))
        sx.append('[s%d]' % k); k += 1
    fc.append('%samix=inputs=%d:normalize=0,volume=0.75[fx]' % (''.join(sx), len(sx)))
    fc.append('%samix=inputs=%d:normalize=0,volume=1.6,asplit[voix][cle]' % (''.join(nn), len(nn)))
    fc.append('[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=250[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.05,loudnorm=I=-14:TP=-1.2:LRA=11[a]' % (FIN, FIN - 0.05))
    fc.append("[0:v]ass='%s'[v]" % P('sous_titres.ass'))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-t', '%.3f' % FIN, '-movflags', '+faststart', sortie], check=True)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'apercu':      # images de contrôle
        for t in [float(x) for x in sys.argv[2].split(',')]:
            rendu_video(P('tmp_apercu.mp4'), t, t + 1 / FPS)
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp_apercu.mp4'), '-frames:v', '1', P('apercu_%05.2f.jpg' % t)])
        sys.exit()
    print('durée', round(FIN, 2))
    sous_titres()
    rendu_video(P('video_brute.mp4'))
    mixage(P('video_brute.mp4'), P('magasin_mix.mp4'))
    print('OK', P('magasin_mix.mp4'))
# Remarque : sortie finale = magasin_mix.mp4 remonté à -14 LUFS :
# ffmpeg -i magasin_mix.mp4 -c:v copy -af "volume=3.4dB,alimiter=limit=0.7:level=disabled" smethwick_shop_final.mp4
