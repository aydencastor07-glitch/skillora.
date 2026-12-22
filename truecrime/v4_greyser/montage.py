#!/usr/bin/env python3
"""True crime v4 (version dynamique : voix serrée, scènes 3D en mouvement, plusieurs angles)
Ancienne description : v3 (évasion au tribunal de Moscou) : vraie vidéo + animations 3D (moteur/greyser.html).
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
MOTS = json.load(open(P('audio', 'mots.json')))
FIN = round(MOTS[-1][2] + 0.12, 2)

# (début dans le montage, source, début source, vitesse, zoom, cx, cy)   source = 'r' (vraie vidéo) ou nom d'un plan 3D
PLANS = [
    (0.00, 'r', 0.3, 1.3, 1.10, .5, .42),     # Look at this man.
    (0.82, 'r', 3.2, 1.0, 1.12, .5, .42),     # He is locked in a glass cage in a court in Russia
    (3.42, 'fou', 0, 1, 1, .5, .5),           # about to do something crazy
    (5.30, 'r', 32.5, 1.0, 1.10, .5, .45),    # So why is he in there?
    (6.35, 'maison', 0, 1, 1, .5, .5),        # police, porte, sa sœur, arrestation
    (9.30, 'interro', 0, 1, 1, .5, .5),       # They ask him what happened. He says
    (10.82, 'diable', 0, 1, 1, .5, .5),       # "The devil told me to do it."
    (12.18, 'enferme', 0, 1, 1, .5, .5),      # So they lock him up.
    (13.12, 'tribunal', 0, 1, 1, .5, .5),     # Now he is in court.
    (14.08, 'verre', 0, 1, 1, .5, .5),        # thick glass all around him
    (15.86, 'porte', 0, 1, 1, .5, .5),        # The door is locked.
    (16.76, 'r', 16.2, 1.6, 1.10, .5, .5),    # The police are right next to him.
    (18.18, 'nonway', 0, 1, 1, .5, .5),       # There is no way out. Or is there?
    (19.96, 'ouverture', 0, 1, 1, .5, .5),    # He looks up… a small gap.
    (22.84, 'r', 10.3, 1.5, 1.15, .5, .55),   # Watch closely.
    (23.58, 'grimpe', 0, 1, 1, .5, .5),       # He starts to climb, through the gap
    (26.20, 'r', 20.2, 1.4, 1.08, .5, .42),   # then he climbs up into the ceiling
    (28.00, 'reaction', 0, 1, 1, .5, .5),     # Nobody can believe it.
    (29.04, 'rampe', 0, 1, 1, .5, .5),        # He is almost gone.
    (30.14, 'coince', 0, 1, 1, .5, .5),       # But then he gets stuck.
    (31.38, 'r', 68.0, 1.4, 1.08, .5, .45),   # The police grab him and pull him back down.
    (33.34, 'menotte', 0, 1, 1, .5, .5),      # His great escape is over.
    (34.90, 'r', 80.0, 1.0, 1.10, .5, .45),   # So what happened to him?
    (35.86, 'prison', 0, 1, 1, .5, .5),       # He did not go to a normal prison.
    (37.38, 'hopital', 0, 1, 1, .5, .5),      # A judge sent him to a psychiatric hospital.
]
def durees():
    return [(PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN) - p[0] for i, p in enumerate(PLANS)]

def ecrire_plans_3d():
    pl = [[p[1], round(d_, 3)] for p, d_ in zip(PLANS, durees()) if p[1] != 'r']
    json.dump(pl, open(os.path.join(MOTEUR, 'greyser2_plans.json'), 'w'))
    print(pl, 'total', round(sum(x[1] for x in pl), 2))

DELOGO = 'delogo=x=130:y=660:w=316:h=76,delogo=x=84:y=224:w=100:h=40'   # sous-titres et « PART 137 » d'origine

def segments():
    os.makedirs(P('tmp'), exist_ok=True); liste = []; off = 0.0
    for i, ((t0, s, s0, v, z, cx, cy), dur) in enumerate(zip(PLANS, durees())):
        f = P('tmp', 'p%02d.mp4' % i)
        n = int(round((t0 + dur) * FPS)) - int(round(t0 * FPS))       # nombre d'images exact (pas de dérive)
        if s == 'r':
            sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            zz = f"(1+0.10*max(0,1-t/0.25)+0.05*t/{dur:.3f})"
            vf = (f"{DELOGO},setpts=(PTS-STARTPTS)/{v},fps={FPS},scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:'min(max(0,{cx}*iw-ow/2),iw-ow)':'min(max(0,{cy}*ih-oh/2),ih-oh)',"
                  f"scale=w='trunc({W}*{zz}/2)*2':h='trunc({H}*{zz}/2)*2':eval=frame,crop={W}:{H},unsharp=5:5:0.7,eq=contrast=1.06:saturation=1.1,tpad=stop_mode=clone:stop_duration=1")
            ins = ['-ss', '%.3f' % s0, '-t', '%.3f' % (dur * v + 0.3), '-i', os.path.join(ICI, '..', 'v3_greyser', 'src', 'orig.mp4'), '-i', P('tmp', 'badge.png')]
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
SFX = [(S1, 'boom', 0.0, .55, 1.2), (S1, 'whoosh', 0.78, .45, 0.8), (S2, 'coups', 4.4, .35, 0.9), (S1, 'whoosh', 5.28, .4, 0.8),
       (S2, 'pas', 6.35, .6, 0.65), (S2, 'porte_claque', 7.05, 1.0, 1.2), (S1, 'impact', 7.04, .7, 0.9), (S1, 'boom', 7.6, .5, 2.0),
       (S1, 'sirene', 8.6, .22, 1.2), (S1, 'impact', 9.88, .8, 0.8), (S1, 'tonnerre', 10.8, .5, 2.0), (S1, 'boom', 11.0, .4, 1.5),
       (S1, 'cellule', 12.45, .9, 1.2), (S1, 'marteau', 13.15, 1.0, 1.0), (S2, 'coups', 14.1, .45, 1.7), (S1, 'menottes', 15.9, .6, 0.9),
       (S2, 'pas', 18.2, .5, 1.1), (S1, 'whoosh', 20.5, .45, 0.9), (S2, 'glitch', 21.6, .35, 0.8), (S1, 'shutter', 22.84, .7, 0.6),
       (S2, 'coups', 23.6, .4, 2.5), (S1, 'whoosh', 26.15, .4, 0.8), (S2, 'foule', 28.0, .65, 1.2), (S2, 'pas', 29.05, .4, 1.0),
       (S2, 'coups', 30.15, .55, 1.2), (S1, 'impact', 33.5, .9, 1.0), (S1, 'menottes', 33.9, .9, 1.0), (S1, 'whoosh', 34.88, .4, 0.8),
       (S1, 'impact', 36.45, .85, 0.9), (S1, 'cellule', 37.4, .6, 1.2), (S1, 'boom', 38.62, .6, 1.2)]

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
                    '-movflags', '+faststart', P('evasion_v2.mp4')], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'plans':
        ecrire_plans_3d(); sys.exit()
    os.makedirs(P('tmp'), exist_ok=True); badge(); segments()
    ST.rendre(MOTS, FIN, P('tmp', 'st.mov'), 'mot', y=0.66, cles=CLES)
    mixage()
    print('OK', P('evasion_v2.mp4'), FIN)
