#!/usr/bin/env python3
"""Niche voiture v3 « la casse » (compte britannique) — 39,5 s.
Voix off faite par l'utilisateur (voix/voix_user.mp4). Hook = la pelle qui frappe 3 fois la voiture bleue,
un coup sur « One. Two. Three. ». Le résultat final (les deux voitures écrasées) n'apparaît QU'À LA FIN.
Aucun texte des vidéos d'origine (pince : on ne prend que 4,0–12,85 s ; 12,85–15,8 s avec le texte du ciel effacé).
Sous-titres : un mot à la fois, taille moyenne, au centre (voiture/tools/soustitres_pro.py, style « mot »)."""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, os.path.join(ICI, '..', 'tools'))
import soustitres_pro as ST

W, H, FPS = 1080, 1920, 30
SRC = {'pince': P('src', 'pince.mp4'), 'presse': P('src', 'presse.mp4')}
d = json.load(open(P('voix', 'stt.json')))
MOTS = [[x['text'], x['start'], x['end']] for x in d['words'] if x['type'] == 'word']
FIN = round(MOTS[-1][2] + 0.08, 2)
DELOGO = 'delogo=x=115:y=35:w=130:h=225'   # texte « THANKS FOR WATCHING » dans le ciel (pince 12,85–15,8 s)

# (début final, source, début source, vitesse, zoom, centre x, centre y, effacer le texte ?)
PLANS = [
    (0.00, 'pince', 4.80, 1.571, 1.06, .5, .5, 0),   # coup 1 sur « One »
    (1.40, 'pince', 7.00, 1.25, 1.10, .5, .55, 0),   # coup 2 sur « two »
    (2.60, 'pince', 8.50, 1.18, 1.14, .5, .58, 0),   # coup 3 sur « three »
    (3.36, 'pince', 10.00, 1.60, 1.04, .5, .5, 0),   # « Welcome to the scrapyard »
    (5.14, 'pince', 8.60, 0.60, 1.60, .45, .62, 0),  # la voiture bleue aplatie (gros plan)
    (7.30, 'pince', 4.00, 0.45, 1.20, .5, .55, 0),   # la pelle au-dessus de la voiture (« MOT says no »)
    (9.18, 'presse', 0.00, 0.75, 1.05, .5, .5, 0),   # une voiture qui arrive : on récupère ce qui vaut de l'argent
    (12.40, 'presse', 2.40, 0.75, 1.40, .5, .66, 0), # « tyres, catalytic converter » (plan serré)
    (14.36, 'pince', 12.85, 0.749, 1.04, .5, .5, 1), # la voiture aplatie soulevée (« stack better on a lorry »)
    (18.30, 'pince', 9.40, 0.70, 1.60, .45, .62, 0), # « £200 in scrap » (gros plan ferraille)
    (20.96, 'presse', 3.90, 0.80, 1.05, .5, .5, 0),  # la Nissan Cube qu'on vient de déposer
    (23.42, 'presse', 5.90, 3.06, 1.05, .5, .5, 0),  # chargeur : poussée dans la presse
    (26.56, 'presse', 17.50, 3.20, 1.08, .5, .55, 0),# « I started crushing »
    (29.66, 'presse', 44.00, 3.30, 1.05, .5, .5, 0), # la Chevy Aveo posée dessus
    (32.70, 'presse', 55.00, 4.08, 1.08, .5, .55, 0),# « Two cars, one squash »
    (36.38, 'presse', 72.00, 3.90, 1.12, .5, .56, 0),# RÉSULTAT (seulement à la fin)
]

def segments():
    os.makedirs(P('tmp'), exist_ok=True); liste = []
    for i, (t0, s, s0, v, z, cx, cy, dl) in enumerate(PLANS):
        t1 = PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN; dur = t1 - t0
        sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
        x = f'min(max(0,{cx}*iw-ow/2),iw-ow)'; y = f'min(max(0,{cy}*ih-oh/2),ih-oh)'
        vf = (f"{DELOGO + ',' if dl else ''}setpts=(PTS-STARTPTS)/{v},scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:'{x}':'{y}',"
              f"unsharp=5:5:0.6,eq=contrast=1.07:saturation=1.15,fps={FPS},trim=duration={dur:.3f}")
        f = P('tmp', 'p%02d.mp4' % i)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.3f' % s0, '-t', '%.3f' % (dur * v + 0.3), '-i', SRC[s], '-an',
                        '-vf', vf, '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], check=True)
        liste.append(f)
    open(P('tmp', 'liste.txt'), 'w').write(''.join("file '%s'\n" % f for f in liste))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'), '-c', 'copy', P('tmp', 'video.mp4')], check=True)

CLES = {'ONE', 'TWO', 'THREE', 'SCRAPYARD', 'MOT', 'MONEY', 'FLATTEN', 'NISSAN', 'CUBE', 'CRUSHER', 'CHEVY', 'AVEO', 'SQUASH', 'EASY'}

# (fichier, temps, volume, durée max)
SFX = [('coup', 0.30, .9, 1.4), ('coup', 1.37, .9, 1.4), ('coup', 2.55, 1.0, 1.6),
       ('chargeur', 23.42, .45, 3.1), ('presse', 26.56, .5, 3.1), ('verre', 27.3, .45, 1.6),
       ('chute', 31.75, .8, 1.6), ('presse', 32.70, .5, 3.6), ('verre', 33.3, .35, 1.4)]

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('voix', 'voix.wav')]
    fc = ['[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '[2:a]aresample=48000,atrim=0:%.2f,asplit[voix][cle]' % FIN]
    sx = []
    for k, (n, t, vol, dm) in enumerate(SFX, start=3):
        ins += ['-i', P('sfx', n + '.mp3')]
        fc.append('[%d:a]aresample=48000,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.25,volume=%.2f,adelay=%d:all=1[s%d]' % (k, dm, dm - 0.25, vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)))
    fc.append('[fx][cle]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=200[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11[a]' % (FIN, FIN - 0.04))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', '%.2f' % FIN,
                    '-movflags', '+faststart', P('casse_final.mp4')], check=True)

if __name__ == '__main__':
    segments()
    ST.rendre(MOTS, FIN, P('tmp', 'st.mov'), 'mot', y=0.5, cles=CLES)
    mixage()
    print('OK', P('casse_final.mp4'), FIN)
