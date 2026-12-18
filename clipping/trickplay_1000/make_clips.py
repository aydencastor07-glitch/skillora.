#!/usr/bin/env python3
"""Clips verticaux 9:16 depuis la vidéo « Best Trick Play Wins $1000 » (Coach RAC).
Mise en page : fond flou plein écran + vidéo au centre (crop 4:3 -> 1080x810),
titre au-dessus, sous-titres 3 mots (mot prononcé en jaune) sous la vidéo.
Usage : python3 make_clips.py [c1 c2 ...]"""
import json, os, re, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, 'src', 'source.mp4')
OUT = os.path.join(ICI, 'out')
os.makedirs(OUT, exist_ok=True)

CLIPS = {
    # Coach RAC = Robert Anthony Cruz (#15, champ gauche) = speaker_0 de la transcription
    'c1_record':   dict(seg=[(0.0, 8.1), (1562.9, 1599.8)],
                        titre="COACH RAC PUT $1,000\\NON THE LINE..."),
    'c2_tie':      dict(seg=[(1414.6, 1429.5), (1438.5, 1441.2)],
                        titre="COACH RAC'S TRICK PLAY\\NTIES THE RECORD"),
    'c3_teammate': dict(seg=[(925.0, 952.4)],
                        titre="WHEN YOUR TEAMMATE\\NWANTS YOUR $1,000"),
    'c4_jinx':     dict(seg=[(1635.6, 1666.9)],
                        titre="COACH RAC CALLED HIS SHOT...\\NTHEN THIS HAPPENED"),
    'c5_myfault':  dict(seg=[(1136.2, 1152.6), (1221.8, 1226.9)],
                        titre="COACH RAC'S LESSON\\NFOR EVERY OUTFIELDER"),
    'c6_double':   dict(seg=[(632.6, 658.3)],
                        titre="COACH RAC GOES OPPO\\NFOR A DOUBLE"),
}

FG_Y, FG_H = 555, 810          # vidéo au centre : y 555 -> 1365
TITRE_Y = 520                  # bas du titre (au-dessus de la vidéo)
SUB_Y = 1410                   # haut des sous-titres (sous la vidéo)

mots = [w for w in json.load(open(os.path.join(ICI, 'transcription.json')))['words']
        if w['type'] == 'word']


def ts(t):
    t = max(0, t)
    return '%d:%02d:%02d.%02d' % (t // 3600, t % 3600 // 60, int(t % 60), int(round((t % 1) * 100)) % 100)


def ass(clip):
    # mots du clip, temps ramenés sur la timeline du clip
    liste, base = [], 0.0
    for a, b in clip['seg']:
        for w in mots:
            if w['start'] >= a - 0.05 and w['end'] <= b + 0.3:
                liste.append(dict(t=w['text'], s=w['start'] - a + base, e=min(w['end'], b) - a + base))
        base += b - a
    total = base
    # paquets de 3 mots max, coupés sur la ponctuation
    paquets, cur = [], []
    for w in liste:
        cur.append(w)
        if len(cur) == 3 or re.search(r'[.,!?]$', w['t']):
            paquets.append(cur); cur = []
    if cur: paquets.append(cur)
    lignes = []
    for p in paquets:
        for i, w in enumerate(p):
            fin = p[i + 1]['s'] if i + 1 < len(p) else max(w['e'], w['s'] + 0.25)
            txt = ' '.join(('{\\c&H00E5FF&}%s{\\c&HFFFFFF&}' if j == i else '%s') %
                           re.sub(r'[.,!?;:"“”]+$', '', x['t'].strip('"“”')).upper().replace('{', '').replace('}', '')
                           for j, x in enumerate(p))
            lignes.append('Dialogue: 0,%s,%s,Sub,,0,0,0,,%s' % (ts(w['s']), ts(fin), txt))
    lignes.append('Dialogue: 1,%s,%s,Titre,,0,0,0,,%s' % (ts(0), ts(total), clip['titre']))
    entete = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,2,8,40,40,%d,1
Style: Titre,Inter Black,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,40,40,%d,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" % (SUB_Y, 1920 - TITRE_Y)
    return entete + '\n'.join(lignes) + '\n', total


def rendu(nom):
    clip = CLIPS[nom]
    texte, total = ass(clip)
    fass = os.path.join(OUT, nom + '.ass')
    open(fass, 'w').write(texte)
    entrees, fc, n = [], [], len(clip['seg'])
    for i, (a, b) in enumerate(clip['seg']):
        entrees += ['-ss', '%.2f' % a, '-t', '%.2f' % (b - a), '-i', SRC]
        fc.append('[%d:v]fps=30,setpts=PTS-STARTPTS[v%d];[%d:a]aresample=48000,asetpts=PTS-STARTPTS[a%d]' % (i, i, i, i))
    fc.append(''.join('[v%d][a%d]' % (i, i) for i in range(n)) + 'concat=n=%d:v=1:a=1[cv][ca]' % n)
    fc.append('[cv]split[b][f]')
    fc.append('[b]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18[bg]')
    fc.append('[f]crop=ih*4/3:ih,scale=1080:%d,setsar=1[fg]' % FG_H)
    fc.append("[bg][fg]overlay=0:%d,ass='%s'[vo]" % (FG_Y, fass))
    fc.append('[ca]loudnorm=I=-14:TP=-1.5:LRA=11[ao]')
    sortie = os.path.join(OUT, nom + '.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + entrees + ['-filter_complex', ';'.join(fc),
           '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sortie]
    subprocess.run(cmd, check=True)
    print('OK', nom, '%.1f s' % total)


if __name__ == '__main__':
    for nom in (sys.argv[1:] or CLIPS):
        rendu(nom)
