#!/usr/bin/env python3
"""Montage final Gavin Collins : animation 3D + vrais extraits + narration britannique
(accélérée x1.1) + effets sonores ElevenLabs + sous-titres. Pas de musique (ajoutée par l'utilisateur).
Coupe nette juste après le dernier mot."""
import json, os, re, subprocess

ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
FIN = 42.42
VIT = 1.1
T_INS, D_INS = 18.54, 1.4          # « Watch this! »
T_B = T_INS + D_INS               # reprise de la narration
COUPE = 15.58                      # coupure de la narration (après « hour... »)

def tn(w):                        # temps narration -> temps montage
    return 4.4 + w / VIT if w < COUPE else T_B + (w - 15.6) / VIT

# ---------- sous-titres (mot par mot, mot prononcé en jaune) ----------
mots = []
for w, a, b in [("I'm", 0.15, 0.6), ('Jesus.', 0.35, 1.1), ("I'm", 1.25, 1.45), ('descendant', 1.45, 2.1), ('of', 2.15, 2.3), ('God,', 2.35, 3.0),
                ('and', 3.15, 3.25), ('you', 3.25, 3.5), ('lock', 3.55, 3.85), ('me', 3.85, 4.1), ('up.', 4.15, 4.4)]:
    mots.append((w, a, b))
for w, a, b in [('Watch', T_INS + 0.15, T_INS + 0.6), ('this!', T_INS + 0.65, T_INS + 1.35)]:
    mots.append((w, a, b))
for w, a, b in json.load(open(P('audio', 'mots_narration.json'))):
    mots.append((w, tn(a), tn(b)))
mots.sort(key=lambda x: x[1])
CLES = {'JESUS', 'GOD', 'GAVIN', 'COLLINS', 'GOD.', '120', 'HOUSE', 'CHANCE', 'CARJACKED', 'TERRY', 'RADFORD', 'POLICE', 'LIFE', '14', 'ENOUGH', 'KILLING', 'NICKED', 'MANSFIELD', 'WOODHOUSE'}
paquets, cur = [], []
for m in mots:
    cur.append(m)
    if len(cur) == 3 or sum(len(x[0]) for x in cur) > 16 or re.search(r'[.,!?]$', m[0]) or m[0].endswith('...'):
        paquets.append(cur); cur = []
if cur: paquets.append(cur)
def ts(t): return '%d:%02d:%02d.%02d' % (t // 3600, t % 3600 // 60, int(t % 60), int(round((t % 1) * 100)) % 100)
ev = []
for p in paquets:
    for i, (w, a, b) in enumerate(p):
        fin = p[i + 1][1] if i + 1 < len(p) else max(b, a + 0.25)
        txt = []
        for j, (x, _, _) in enumerate(p):
            u = re.sub(r'[.,!?;:"]+$', '', x).upper().replace('...', '')
            nu = re.sub(r'[^A-Z0-9]', '', u)
            col = '&H0024E8FF&' if j == i else ('&H003C3CFF&' if nu in CLES else '&HFFFFFF&')
            txt.append('{\\c%s}%s' % (col, u))
        ev.append('Dialogue: 0,%s,%s,S,,0,0,0,,%s' % (ts(a), ts(min(fin, FIN)), ' '.join(txt)))
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,7,3,5,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(e.replace(',,0,0,0,,', ',,0,0,0,,{\\pos(540,1300)}', 1) for e in ev) + '\n'
open(P('sous_titres.ass'), 'w').write(ass)

# ---------- effets sonores (fichier, temps, volume) ----------
SFX = [('shutter', 4.4, .7), ('boom', 4.4, .7), ('whoosh', 6.05, .5), ('tonnerre', 7.4, .45), ('tonnerre', 9.72, .95),
       ('whoosh', 10.55, .5), ('porte', 10.68, 1.0), ('whoosh', 12.3, .45), ('cles', 12.7, .9),
       ('moteur', 13.3, .8), ('pneus', 13.35, .8), ('passage', 14.7, .8), ('passage', 16.9, .7),
       ('pneus', 20.0, .7), ('crash_mur', 21.15, 1.0), ('whoosh', 22.05, .45),
       ('whoosh', 24.65, .45), ('portiere', 25.5, .95), ('pneus', 26.55, .75), ('whoosh', 27.3, .45),
       ('marche_arriere', 29.6, .85), ('impact', 31.85, 1.0), ('sirene', 32.1, .25), ('sirene', 35.1, .6),
       ('crash_voitures', 36.05, 1.0), ('menottes', 37.15, .9), ('whoosh', 37.65, .45), ('marteau', 38.05, 1.0),
       ('marteau', 39.65, .8), ('cellule', 41.25, .9)]

# ---------- vidéo : animation + vrais extraits ----------
anim = P('anim.mp4')
fc = ['[0:v]trim=0:%.3f,setpts=PTS-STARTPTS[a0]' % 0.0 if False else '',
      '[0:v]trim=4.4:%.3f,setpts=PTS-STARTPTS[a1]' % T_INS,
      '[0:v]trim=%.3f:%.3f,setpts=PTS-STARTPTS[a2]' % (T_B, FIN),
      '[1:v]setpts=PTS-STARTPTS[r1]', '[2:v]setpts=PTS-STARTPTS[r2]',
      '[r1][a1][r2][a2]concat=n=4:v=1:a=0,fps=30,ass=\'%s\'[v]' % P('sous_titres.ass')]
fc = [f for f in fc if f]
ins = ['-i', anim, '-i', P('reel', 'hook.mp4'), '-i', P('reel', 'watch.mp4'), '-i', P('audio', 'narration.mp3')]
# audio : vrais extraits + narration en 2 morceaux
fc += ['[1:a]volume=1.25,adelay=0:all=1[h]', '[2:a]volume=1.25,adelay=%d:all=1[wt]' % int(T_INS * 1000),
       '[3:a]atrim=0:%.2f,asetpts=PTS-STARTPTS,atempo=%.2f,afade=t=out:st=%.2f:d=0.05,adelay=%d:all=1[n1]' % (COUPE, VIT, COUPE / VIT - 0.06, 4400),
       '[3:a]atrim=15.6,asetpts=PTS-STARTPTS,atempo=%.2f,adelay=%d:all=1[n2]' % (VIT, int(T_B * 1000))]
k = 4; sx = []
for nom, t0, vol in SFX:
    ins += ['-i', P('sfx', nom + '.mp3')]
    fc.append('[%d:a]aresample=48000,volume=%.2f,adelay=%d:all=1[s%d]' % (k, vol, int(t0 * 1000), k)); sx.append('[s%d]' % k); k += 1
fc.append('%samix=inputs=%d:normalize=0,volume=0.75[fx]' % (''.join(sx), len(sx)))
fc.append('[n1][n2]amix=inputs=2:normalize=0,volume=1.6,asplit[voix][cle]')
fc.append('[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=250[fxd]')
fc.append('[h][wt][voix][fxd]amix=inputs=4:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.05,loudnorm=I=-14:TP=-1.2:LRA=11[a]' % (FIN, FIN - 0.05))
sortie = P('gavin_collins_final.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                '-t', '%.3f' % FIN, '-movflags', '+faststart', sortie], check=True)
print('OK', sortie)
