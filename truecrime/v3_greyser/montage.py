#!/usr/bin/env python3
"""True crime v3 (évasion au tribunal de Moscou) : vraie vidéo + animations 3D (moteur/greyser.html).
Textes d'origine retirés (sous-titres delogo ; logo : on garde seulement « CRIMINALS »).
Voix Bradford (eleven_v4, ton sérieux). Sous-titres mot par mot. Pas de musique.
usage : montage.py plans  (écrit greyser_plans.json) ; montage.py  (monte la vidéo)"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
MOTEUR = os.path.join(ICI, '..', 'moteur')
sys.path.insert(0, os.path.join(ICI, '..', '..', 'voiture', 'tools'))
import soustitres_pro as ST

W, H, FPS = 1080, 1920, 30
d = json.load(open(P('audio', 'stt.json')))
MOTS = [[x['text'], x['start'], x['end']] for x in d['words'] if x['type'] == 'word']
FIN = round(MOTS[-1][2] + 0.1, 2)

# (début dans le montage, source, début source, vitesse, zoom, cx, cy)   source = 'r' (vraie vidéo) ou nom d'un plan 3D
PLANS = [
    (0.00, 'r', 0.2, 1.0, 1.04, .5, .45),     # Look at this man
    (1.45, 'r', 3.2, 0.9, 1.10, .5, .42),     # He is locked in a glass cage
    (4.20, 'cage', 0, 1, 1, .5, .5),          # in a court in Russia…
    (8.05, 'r', 32.4, 0.8, 1.06, .5, .45),    # So why is he in there?
    (10.25, 'appart', 0, 1, 1, .5, .5),       # One night, the police go to his flat. His sister is dead.
    (14.70, 'interro', 0, 1, 1, .5, .5),      # They ask him what happened.
    (16.45, 'diable', 0, 1, 1, .5, .5),       # "The devil told me to do it."
    (19.45, 'enferme', 0, 1, 1, .5, .5),      # So they lock him up.
    (21.40, 'r', 6.0, 0.8, 1.08, .5, .42),    # Now he is in court.
    (23.10, 'verre', 0, 1, 1, .5, .5),        # thick glass all around him
    (25.60, 'r', 56.4, 1.0, 1.06, .5, .55),   # The door is locked.
    (27.15, 'r', 16.2, 1.0, 1.06, .5, .5),    # The police are right next to him.
    (29.25, 'sortie_non', 0, 1, 1, .5, .5),   # There is no way out. Or is there?
    (33.35, 'ouverture', 0, 1, 1, .5, .5),    # He looks up… a small gap.
    (37.75, 'r', 10.2, 1.0, 1.12, .5, .55),   # Watch closely.
    (39.05, 'grimpe', 0, 1, 1, .5, .5),       # He starts to climb… through the gap.
    (43.00, 'r', 20.2, 1.0, 1.05, .5, .42),   # Then he climbs up into the ceiling.
    (45.95, 'r', 26.0, 1.0, 1.08, .5, .45),   # Nobody can believe it.
    (47.45, 'plafond', 0, 1, 1, .5, .5),      # He is almost gone,
    (49.55, 'coince', 0, 1, 1, .5, .5),       # but then he gets stuck.
    (51.60, 'r', 68.2, 0.9, 1.05, .5, .45),   # The police grab him and pull him back down.
    (54.35, 'r', 28.0, 0.9, 1.08, .5, .42),   # His great escape is over.
    (56.85, 'r', 80.0, 0.9, 1.04, .5, .45),   # So what happened to him?
    (58.55, 'prison', 0, 1, 1, .5, .5),       # He did not go to a normal prison.
    (60.80, 'hopital', 0, 1, 1, .5, .5),      # A judge sent him to a psychiatric hospital.
]
def durees():
    return [(PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN) - p[0] for i, p in enumerate(PLANS)]

def ecrire_plans_3d():
    pl = [[p[1], round(d_, 3)] for p, d_ in zip(PLANS, durees()) if p[1] != 'r']
    json.dump(pl, open(os.path.join(MOTEUR, 'greyser_plans.json'), 'w'))
    print(pl, 'total', round(sum(x[1] for x in pl), 2))

DELOGO = 'delogo=x=130:y=660:w=316:h=76,delogo=x=84:y=224:w=100:h=40'   # sous-titres et « PART 137 » d'origine

def segments():
    os.makedirs(P('tmp'), exist_ok=True); liste = []; off = 0.0
    for i, ((t0, s, s0, v, z, cx, cy), dur) in enumerate(zip(PLANS, durees())):
        f = P('tmp', 'p%02d.mp4' % i)
        n = int(round((t0 + dur) * FPS)) - int(round(t0 * FPS))       # nombre d'images exact (pas de dérive)
        if s == 'r':
            sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            vf = (f"{DELOGO},setpts=(PTS-STARTPTS)/{v},scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:'min(max(0,{cx}*iw-ow/2),iw-ow)':'min(max(0,{cy}*ih-oh/2),ih-oh)',"
                  f"unsharp=5:5:0.7,eq=contrast=1.06:saturation=1.1,fps={FPS},tpad=stop_mode=clone:stop_duration=1")
            ins = ['-ss', '%.3f' % s0, '-t', '%.3f' % (dur * v + 0.3), '-i', P('src', 'orig.mp4'), '-i', P('tmp', 'badge.png')]
            vf = '[0:v][1:v]overlay=0:0,' + vf
        else:
            vf = f"fps={FPS},tpad=stop_mode=clone:stop_duration=1"
            ins = ['-ss', '%.3f' % off, '-i', P('anim3d.mp4')]
            off += round(dur, 3)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-an', '-filter_complex' if s == 'r' else '-vf', vf, '-frames:v', str(n),
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], check=True)
        liste.append(f)
    open(P('tmp', 'liste.txt'), 'w').write(''.join("file '%s'\n" % f for f in liste))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'), '-c', 'copy', P('tmp', 'video.mp4')], check=True)

def badge():                       # « CRIMINALS » seul, peint sur l'ancien logo dans la vidéo d'origine
    im = Image.new('RGBA', (576, 1024)); dr = ImageDraw.Draw(im)
    f = ImageFont.truetype(os.path.join(ICI, '..', '..', 'temu', 'fonts', 'BebasNeue-Regular.ttf'), 52)
    x0, y0, x1, y1 = 83, 118, 250, 224
    dr.rectangle([x0, y0, x1, y1], fill=(8, 8, 8, 255))
    bb = f.getbbox('CRIMINALS'); dr.text(((x0 + x1 - (bb[2] - bb[0])) / 2 - bb[0], (y0 + y1 - (bb[3] - bb[1])) / 2 - bb[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255))
    im.save(P('tmp', 'badge.png'))

CLES = {'LOCKED', 'CRAZY', 'DEVIL', 'DEAD', 'WAY', 'GAP', 'WATCH', 'CLIMB', 'CEILING', 'STUCK', 'ESCAPE', 'HOSPITAL'}

# (fichier, dossier, temps, volume, durée max)
S1 = os.path.join(ICI, '..', 'v1_collins', 'sfx'); S2 = os.path.join(ICI, '..', 'v2_magasin', 'sfx')
SFX = [(S1, 'boom', 0.0, .5, 1.6), (S1, 'whoosh', 4.15, .4, 1.0), (S1, 'sirene', 10.3, .28, 4.3),
       (S1, 'porte', 12.9, .5, 1.6), (S1, 'boom', 17.3, .45, 2.0), (S1, 'tonnerre', 16.6, .35, 2.8),
       (S1, 'cellule', 19.75, .9, 1.8), (S1, 'whoosh', 23.1, .35, 1.0), (S1, 'impact', 25.6, .45, 1.0),
       (S1, 'whoosh', 33.35, .4, 1.0), (S1, 'shutter', 37.75, .7, 0.8), (S2, 'coups', 39.2, .35, 2.6),
       (S2, 'foule', 45.95, .45, 1.6), (S2, 'coups', 49.6, .55, 2.0), (S1, 'impact', 49.6, .8, 1.0),
       (S1, 'menottes', 52.9, .8, 1.3), (S1, 'boom', 54.35, .35, 2.0), (S1, 'cellule', 58.55, .8, 1.8),
       (S1, 'marteau', 60.85, .9, 1.4)]

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '[2:a]aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]
    sx = []
    for k, (dos, n, t, vol, dm) in enumerate(SFX, start=3):
        ins += ['-i', os.path.join(dos, n + '.mp3')]
        fc.append('[%d:a]aresample=48000,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.25,volume=%.2f,adelay=%d:all=1[s%d]' % (k, dm, max(0, dm - 0.25), vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)))
    fc.append('[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=2dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', '%.2f' % FIN,
                    '-movflags', '+faststart', P('evasion_final.mp4')], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'plans':
        ecrire_plans_3d(); sys.exit()
    os.makedirs(P('tmp'), exist_ok=True); badge(); segments()
    ST.rendre(MOTS, FIN, P('tmp', 'st.mov'), 'mot', y=0.66, cles=CLES)
    mixage()
    print('OK', P('evasion_final.mp4'), FIN)
