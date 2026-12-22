#!/usr/bin/env python3
"""Niche voiture (compte britannique) — v2 « la voiture du marécage » EN MIROIR, avec un nouveau hook (visuel + voix).
Meilleurs moments de la vidéo source (5 min 45) recoupés sur la voix off
(Stephan, accent britannique, eleven_v4, sans accélération), sous-titres
un mot à la fois (style de la vidéo de référence), titre en haut au début,
bruitages ElevenLabs. Pas de musique de la source (musique protégée).
Coupe nette juste après le dernier mot."""
import json, os, re, subprocess

ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
SRC = os.path.join(ICI, '..', 'src', 'boue.mp4')
SFXD = os.path.join(ICI, '..', 'v1_boue', 'sfx')
W, H, FPS = 1080, 1920, 30
MOTS = json.load(open(P('audio', 'mots.json')))
FIN = round(MOTS[-1][2] + 0.06, 3)

# (début dans la vidéo finale, début dans la source, vitesse, zoom, décalage vertical du cadrage)
# chaque plan dure jusqu'au début du suivant
D = -4.57                         # décalage de l'ancienne narration (à partir de « There was so much mud »)
PLANS = [
    # ---- nouveau hook ----
    (0.00, 44.0, 1.0, 1.18, 0.0),    # coups de marteau dans le volant couvert de boue (action dès la 1re image)
    (1.50, 11.2, 0.7, 1.06, 0.0),    # la voiture entière couverte de boue (« bottom of a swamp »)
    (3.50, 0.0, 1.0, 1.14, 0.0),     # l'habitacle rempli de terre
    (5.70, 338.0, 1.0, 1.08, 0.0),   # « like THIS » -> la voiture propre
    (6.44, 48.0, 1.0, 1.08, 0.0),    # « got hammered and drove straight in »
    (7.90, 54.0, 1.0, 1.08, 0.0),    # moteur noyé
    (9.08, 30.0, 1.0, 1.08, 0.0),    # « five grand »
    (10.90, 34.0, 1.0, 1.12, 0.0),   # « before his wife finds out »
    # ---- suite identique à la v1 (décalée) ----
    (17.30 + D, 16.0, 1.0, 1.08, 0.0),   # le pote à la pelle
    (19.60 + D, 20.0, 1.0, 1.08, 0.0),   # brouette 
    (21.20 + D, 22.0, 1.3, 1.08, 0.0),   # pelle -> brouette
    (22.80 + D, 10.0, 1.3, 1.08, 0.0),   # encore de la terre
    (24.40 + D, 4.0, 0.9, 1.10, 0.0),    # banquette pleine de terre 
    (28.60 + D, 40.0, 1.0, 1.10, 0.0),   # boue sèche comme du béton
    (30.60 + D, 92.0, 1.0, 1.08, 0.0),   # il prend le nettoyeur
    (32.40 + D, 96.0, 1.0, 1.08, 0.0),   # jet haute pression dans l'habitacle
    (35.30 + D, 106.0, 1.0, 1.08, 0.0),  # « By the way… »
    (37.90 + D, 118.0, 1.5, 1.08, 0.0),  # démontage du tableau de bord
    (39.10 + D, 132.0, 1.2, 1.08, 0.0),  # jusqu'au métal
    (40.30 + D, 198.0, 1.0, 1.08, 0.0),  # le pote frotte les sièges
    (43.10 + D, 260.0, 1.0, 1.08, 0.0),  # mousse rose
    (44.50 + D, 264.0, 1.0, 1.15, 0.0),  # « Don't ask »
    (45.40 + D, 306.0, 1.0, 1.08, 0.0),  # remontage 
    (47.70 + D, 316.0, 1.0, 1.08, 0.0),  # console propre
    (49.40 + D, 334.0, 1.0, 1.08, 0.0),  # au volant
    (51.00 + D, 340.0, 1.0, 1.08, 0.0),  # elle repart
]


def segments():
    os.makedirs(P('tmp'), exist_ok=True)
    liste = []
    for i, (t0, s0, v, z, dy) in enumerate(PLANS):
        t1 = PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN
        d = t1 - t0
        sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        vf = (f"setpts=(PTS-STARTPTS)/{v},hflip,scale={sw}:{sh},"
              f"crop={W}:{H}:(iw-ow)/2:(ih-oh)/2+{dy}-((ih-oh)/2)*0.6*t/{d:.3f},fps={FPS},"
              f"eq=contrast=1.06:saturation=1.12,trim=duration={d:.3f}")
        f = P('tmp', 'p%02d.mp4' % i)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.3f' % s0, '-t', '%.3f' % (d * v + 0.2), '-i', SRC, '-an',
                        '-vf', vf, '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], check=True)
        liste.append(f)
    with open(P('tmp', 'liste.txt'), 'w') as fl:
        fl.write(''.join("file '%s'\n" % f for f in liste))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'),
                    '-c', 'copy', P('tmp', 'video.mp4')], check=True)


def ts(t):
    return '%d:%02d:%02d.%02d' % (t // 3600, t % 3600 // 60, int(t % 60), int(round((t % 1) * 100)) % 100)


def sous_titres():
    ev = []
    for i, (w, a, b) in enumerate(MOTS):
        fin = MOTS[i + 1][1] if i + 1 < len(MOTS) else FIN
        u = re.sub(r'[.,!?;:"]+$', '', w).replace('...', '').upper()
        if u == 'GRAND': u = 'GRAND (£5,000)'
        jaune = u in ('GRAND (£5,000)', 'WEEK', 'THIS', 'WIFE', 'HAMMERED', 'SWAMP', 'UNDERWATER', 'MUD', 'FARM', 'CONCRETE', 'UNTHINKABLE', 'PINK', 'SCREWS', 'TWO')
        coul = '{\\c&H00F2FF&}' if jaune else ''
        ev.append('Dialogue: 0,%s,%s,M,,0,0,0,,{\\pos(540,1440)\\fscx90\\fscy90\\t(0,70,\\fscx100\\fscy100)}%s%s' % (ts(a), ts(min(fin, FIN)), coul, u))
    # titre en haut pendant l'accroche (dans l'image, jamais dans une bande noire)
    ev.append("Dialogue: 1,%s,%s,T,,0,0,0,,{\\pos(540,300)}1 WEEK UNDERWATER" % (ts(0), ts(5.70)))
    ev.append("Dialogue: 1,%s,%s,T,,0,0,0,,{\\pos(540,300)}AFTER" % (ts(5.70), ts(6.44)))
    open(P('sous_titres.ass'), 'w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: M,Inter Black,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,9,4,5,40,40,0,1
Style: T,Inter Black,84,&H00111111,&H00111111,&H0000F2FF,&H0000F2FF,1,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n')


# (fichier, temps dans la vidéo finale, volume, durée max)
SFX = [('impact', 0.05, .8, 1.0), ('impact', 0.75, .6, 1.0), ('whoosh', 1.45, .35, 1.0), ('pelle', 3.5, .45, 2.2),
       ('whoosh', 5.62, .5, 1.0), ('impact', 6.42, .5, 1.0),
       ('pelle', 17.3 + D, .55, 2.2), ('pelle', 21.2 + D, .5, 3.0), ('jet', 32.35 + D, .55, 3.0),
       ('jet', 35.3 + D, .3, 2.4), ('whoosh', 30.55 + D, .3, 1.0), ('brosse', 40.3 + D, .5, 2.7), ('mousse', 43.1 + D, .55, 2.2),
       ('vis', 46.2 + D, .9, 1.6), ('whoosh', 50.95 + D, .35, 1.0)]


def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('audio', 'narration.mp3')]
    fc = ['[1:a]aresample=48000,volume=1.0[voix0]']
    sx = []
    for k, (n, t, vol, dmax) in enumerate(SFX, start=2):
        ins += ['-i', os.path.join(SFXD, n + '.mp3')]
        fc.append('[%d:a]aresample=48000,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, dmax, dmax - 0.3, vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)))
    fc.append('[voix0]asplit[voix][cle]')
    fc.append('[fx][cle]sidechaincompress=threshold=0.05:ratio=4:attack=10:release=200[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2.5:LRA=11[a]' % (FIN, FIN - 0.04))
    fc.append("[0:v]ass='%s'[v]" % P('sous_titres.ass'))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-t', '%.3f' % FIN, '-movflags', '+faststart', P('voiture_marecage_miroir.mp4')], check=True)


if __name__ == '__main__':
    segments(); sous_titres(); mixage()
    print('OK', P('voiture_marecage_miroir.mp4'), FIN)
