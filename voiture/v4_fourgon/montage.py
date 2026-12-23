#!/usr/bin/env python3
"""Niche voiture (compte britannique) — v4 « le fourgon plein de feuilles ».
Source : passage fourgon de la vidéo de nettoyage (132 s -> 211 s), bandeau du haut
recadré, image en miroir (volant à droite). Voix britannique eleven_v4 (pauses
resserrées par poser.py, sans accélération), sous-titres un mot à la fois,
question d'accroche au début, résultat propre gardé pour la fin, coupe nette.
Pas de son de la source (musique possible) : bruitages ElevenLabs.
usage : python3 montage.py <video_source.mp4>"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', 'tools'))
import soustitres_pro as ST

W, H, FPS = 1080, 1920, 30
DEBUT_SRC = 132.0
MOTS = json.load(open(P('audio', 'mots.json')))
FIN = round(MOTS[-1][2] + 0.08, 3)
FIN_AVANT_APRES = 44.55     # dernier plan : écran partagé avant / après

# (début dans la vidéo, temps dans la source, vitesse, zoom, point visé x, point visé y)
PLANS = [
    (0.00, 136.60, 1.00, 1.06, .50, .50),   # on soulève le tapis (accroche)
    (1.86, 137.70, 0.55, 1.30, .38, .62),   # gros plan : les feuilles
    (3.70, 132.45, 0.50, 1.00, .50, .50),   # portière du fourgon
    (5.30, 151.00, 1.00, 1.05, .50, .50),   # aspirateur à l'arrière
    (6.90, 133.50, 0.50, 1.08, .50, .50),   # on retire la housse
    (8.36, 134.45, 0.45, 1.08, .50, .50),   # « just a quick wipe »
    (10.44, 150.00, 0.45, 1.10, .50, .55),  # la boue à l'arrière
    (12.50, 146.70, 1.00, 1.08, .50, .50),  # feuilles sous les sièges
    (13.78, 145.00, 1.00, 1.10, .50, .55),  # la terre dans les coins
    (15.20, 141.90, 0.60, 1.35, .70, .45),  # l'objet rose
    (16.14, 142.52, 0.01, 1.70, .85, .38),  # arrêt sur image : « still not sure about »
    (17.66, 143.00, 1.20, 1.10, .60, .50),  # aspirateur
    (19.26, 159.20, 1.00, 1.05, .50, .50),  # mousse sur la portière
    (20.22, 171.00, 1.00, 1.06, .50, .50),  # mousse au sol
    (21.52, 172.60, 1.00, 1.08, .50, .50),  # la brosse : mousse marron
    (23.88, 174.60, 1.00, 1.15, .50, .48),  # le noir réapparaît
    (26.70, 182.55, 1.00, 1.08, .50, .50),  # mousse sur le levier
    (27.68, 183.55, 0.80, 1.20, .50, .50),  # on laisse poser
    (29.72, 192.20, 1.00, 1.10, .50, .55),  # la saleté remonte
    (31.78, 162.00, 1.00, 1.15, .55, .45),  # portière
    (32.64, 184.95, 1.00, 1.05, .50, .50),  # levier
    (33.36, 195.00, 1.00, 1.15, .55, .40),  # derrière les pédales
    (34.84, 151.60, 0.80, 1.00, .50, .50),  # tout l'arrière à faire
    (36.40, 153.00, 1.00, 1.08, .50, .50),  # le marchepied
    (38.42, 201.50, 1.00, 1.00, .50, .50),  # nettoyeur haute pression
    (40.96, 204.95, 1.10, 1.15, .50, .45),  # le tapis redevient noir
    (42.62, 200.20, 0.60, 1.06, .50, .50),  # pédales propres
    (43.30, 209.50, 0.75, 1.00, .50, .50),  # l'intérieur fini
]
AVANT, APRES = 182.05, 189.60               # même angle : le levier de vitesses


def run(*a):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + list(a), check=True)


X264 = ['-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p']


def preparer(source):
    """Passage fourgon : bandeau recadré, miroir, 1080x1920, un peu de netteté."""
    run('-ss', str(DEBUT_SRC), '-t', '79', '-i', source, '-an', '-vf',
        'crop=422:750:29:104,hflip,scale=1080:1920:flags=lanczos,unsharp=5:5:0.9:5:5:0.0,eq=contrast=1.07:saturation=1.1,fps=30',
        *X264, P('tmp', 'fourgon.mp4'))


def segments():
    liste, base = [], P('tmp', 'fourgon.mp4')
    for i, (t0, s, v, z, fx, fy) in enumerate(PLANS):
        t1 = PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN_AVANT_APRES
        n = round(t1 * FPS) - round(t0 * FPS)
        sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        x = min(sw - W, max(0, fx * sw - W / 2)); y = min(sh - H, max(0, fy * sh - H / 2))
        # petite avancée de caméra sur chaque plan pour que l'image bouge toujours
        vf = (f"setpts=(PTS-STARTPTS)/{v},fps={FPS},tpad=stop_mode=clone:stop_duration=1,scale={sw}:{sh},crop={W}:{H}:{x:.0f}:{y:.0f},"
              f"scale=w='trunc({W}*(1+0.05*n/{n})/2)*2':h=-2:eval=frame,crop={W}:{H}")
        f = P('tmp', 'p%02d.mp4' % i)
        run('-ss', '%.3f' % (s - DEBUT_SRC), '-i', base, '-vf', vf, '-frames:v', str(n), *X264, f)
        liste.append(f)
    # écran partagé avant / après
    n = round(FIN * FPS) - round(FIN_AVANT_APRES * FPS)
    f = P('tmp', 'avant_apres.mp4')
    moitie = f"fps={FPS},tpad=stop_mode=clone:stop_duration=1,crop=1080:956:0:400"
    run('-ss', '%.3f' % (AVANT - DEBUT_SRC), '-i', base, '-ss', '%.3f' % (APRES - DEBUT_SRC), '-i', base,
        '-loop', '1', '-i', P('tmp', 'etiquettes.png'), '-filter_complex',
        f"[0:v]setpts=(PTS-STARTPTS)/0.25,{moitie},pad=1080:964:0:0:white[a];"
        f"[1:v]setpts=(PTS-STARTPTS)/0.4,{moitie}[b];[a][b]vstack[s];[s][2:v]overlay=shortest=0", '-frames:v', str(n), *X264, f)
    liste.append(f)
    with open(P('tmp', 'liste.txt'), 'w') as fl:
        fl.write(''.join("file '%s'\n" % f for f in liste))
    run('-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'), '-c', 'copy', P('tmp', 'video.mp4'))


def bloc(d, cx, cy, lignes, taille, fond, coul):
    f = ImageFont.truetype(ST.FONTS['pop'], taille)
    larg = max(d.textlength(t, font=f) for t in lignes); lh = int(taille * 1.22)
    w, h = larg + 56, lh * len(lignes) + 30
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 26, fill=fond)
    for i, t in enumerate(lignes):
        d.text((cx, cy - h / 2 + 15 + lh * i + lh / 2), t, font=f, fill=coul, anchor='mm')


def habillage():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    bloc(d, 540, 330, ['Why is it', 'THIS filthy?'], 76, (255, 255, 255, 245), (15, 15, 15, 255))
    im.save(P('tmp', 'question.png'))
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    bloc(d, 250, 250, ['BEFORE'], 62, (215, 40, 40, 245), (255, 255, 255, 255))
    bloc(d, 250, 1070, ['AFTER'], 62, (30, 160, 70, 245), (255, 255, 255, 255))
    im.save(P('tmp', 'etiquettes.png'))


def sous_titres():
    mots = []
    i = 0
    while i < len(MOTS):
        w, a, b = MOTS[i]
        if w.startswith('500'):                       # « five hundred quid » -> un seul bloc £500
            mots.append(['£500', a, MOTS[i + 1][2]]); i += 2; continue
        mots.append([w, a, b]); i += 1
    cles = {'forest', '£500', 'quick', 'leaves', 'mud', 'pink', 'foam', 'problem', 'brown', 'black',
            'trick', 'dirt', 'money', 'pressure', 'same'}
    bas = [m for m in mots if m[1] < FIN_AVANT_APRES - 0.05]
    fin = [m for m in mots if m[1] >= FIN_AVANT_APRES - 0.05]   # sur l'écran partagé : texte sur la ligne du milieu
    ST.rendre(bas, FIN, P('tmp', 'st1.mov'), style='mot', y=0.68, cles=cles)
    ST.rendre(fin, FIN, P('tmp', 'st2.mov'), style='mot', y=0.50, cles=cles)


# (fichier, temps dans la vidéo, volume, durée max, début dans le fichier)
SFX = [('impact', 0.0, .5, 1.0, 0), ('whoosh', 1.78, .5, 1.0, 0), ('aspirateur', 8.36, .22, 2.0, 0),
       ('aspirateur', 10.44, .35, 2.0, 2), ('aspirateur', 12.5, .28, 2.7, 4), ('whoosh', 15.12, .4, 1.0, 0), ('pop', 16.14, .9, 0.6, 0),
       ('aspirateur', 17.66, .5, 1.6, 1), ('mousse', 19.26, .5, 2.2, 0), ('brosse', 21.52, .4, 2.3, 0),
       ('aspirateur', 23.88, .45, 2.8, 3), ('mousse', 26.7, .5, 2.2, 0), ('brosse', 29.72, .45, 2.0, 0),
       ('brosse', 31.78, .4, 2.7, 0), ('whoosh', 34.75, .4, 1.0, 0), ('aspirateur', 34.84, .25, 1.6, 0),
       ('mousse', 36.4, .45, 2.0, 0), ('jet', 38.42, .55, 3.0, 0), ('jet', 40.96, .45, 1.7, 0),
       ('whoosh', 42.55, .4, 1.0, 0), ('impact', FIN_AVANT_APRES, .5, 1.0, 0)]


def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('audio', 'voix.mp3'), '-i', P('tmp', 'st1.mov'), '-i', P('tmp', 'st2.mov'),
           '-loop', '1', '-i', P('tmp', 'question.png')]
    fc = ['[1:a]aresample=48000,apad[voix0]']
    sx = []
    for k, (n, t, vol, dmax, ss) in enumerate(SFX, start=5):
        ins += ['-i', P('sfx', n + '.mp3')]
        fc.append('[%d:a]aresample=48000,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]'
                  % (k, ss, ss + dmax, dmax - 0.3, vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0,apad[fx]' % (''.join(sx), len(sx)))
    fc.append('[voix0]asplit[voix][cle]')
    fc.append('[fx][cle]sidechaincompress=threshold=0.05:ratio=4:attack=10:release=250[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-1.5:LRA=11,volume=4.3dB,alimiter=limit=0.82:level=false,aresample=48000[a]' % (FIN, FIN - 0.04))
    fc.append("[0:v][4:v]overlay=0:0:enable='lt(t,3.65)'[v1];[v1][2:v]overlay=0:0[v2];[v2][3:v]overlay=0:0[v]")
    run(*ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('voiture_fourgon_final.mp4'))


if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    habillage(); preparer(os.path.abspath(sys.argv[1])); segments(); sous_titres(); mixage()
    print('OK', P('voiture_fourgon_final.mp4'), FIN)
