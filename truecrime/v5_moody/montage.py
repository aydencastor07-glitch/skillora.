#!/usr/bin/env python3
"""True crime v5 (Christine et Jeremy Moody) : extrait réel en accroche (sa vraie voix), puis narration britannique posée,
vraie vidéo en miroir + reconstitution 3D (moteur/moody.html). Sous-titres mot par mot. Pas de musique.
usage : python3 prep.py ; montage.py plans ; (rendu 3D -> anim3d.mp4) ; montage.py"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
MOTEUR = os.path.join(ICI, '..', 'moteur')
sys.path.insert(0, os.path.join(ICI, '..', '..', 'voiture', 'tools'))
import soustitres_pro as ST

W, H, FPS = 1080, 1920, 30
HOOK = 9.6                                             # durée de l'extrait réel, avant la narration
NARR = json.load(open(P('audio', 'mots.json')))
FIN = round(HOOK + NARR[-1][2] + 0.10, 2)

# (début dans la NARRATION, source, début source, zoom, cx, cy)   source = 'r' (vraie vidéo) ou nom d'un plan 3D
CORPS = [
    (0.00, 'r', 63.0, 1.20, .42, .45),                 # That woman is not sorry.
    (2.20, 'r', 11.0, 1.06, .5, .42),                  # So what did she do?
    (3.60, 'r', 4.4, 1.08, .5, .45),                   # And what got her caught was right in front of her.
    (6.80, 'r', 12.0, 1.22, .5, .36),                  # Her name is Christine Moody.
    (9.02, 'r', 16.0, 1.38, .5, .30),                  # She and her husband, Jeremy, (cadré au-dessus des mains)
    (10.90, 'r', 56.0, 1.20, .48, .42),                 # were in a racist skinhead gang. (tribunal, visage dégagé)
    (12.92, 'chasse'), (14.92, 'cible'), (18.10, 'carte'), (21.18, 'arrive'), (23.86, 'capot'), (26.34, 'sort'),
    (28.08, 'arme'), (31.26, 'dedans'), (33.32, 'gretchen'), (35.40, 'regard'), (39.04, 'dehors'), (41.34, 'lendemain'),
    (44.78, 'ruban'), (45.90, 'porche'), (47.85, 'panneau'), (51.28, 'cctv'), (53.18, 'micro'), (56.40, 'arrestation'),
    (58.72, 'liste'),
    (60.66, 'r', 35.0, 1.08, .5, .45),                 # Two life sentences each,
    (62.55, 'r', 1.2, 1.10, .5, .42),                  # and she walked away smiling.
]
PLANS = [(0.0, 'r', 0.0, 1.05, .5, .45), (4.95, 'r', 4.95, 1.05, .5, .45)]     # accroche : même temps que l'original
PLANS += [(round(HOOK + p[0], 3),) + p[1:] for p in CORPS]

def durees():
    return [(PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN) - p[0] for i, p in enumerate(PLANS)]

def ecrire_plans_3d():
    pl = [[p[1], round(d_, 3)] for p, d_ in zip(PLANS, durees()) if p[1] != 'r']
    json.dump(pl, open(os.path.join(MOTEUR, 'moody_plans.json'), 'w'))
    print(pl, 'total', round(sum(x[1] for x in pl), 2))

def segments():
    os.makedirs(P('tmp'), exist_ok=True); liste = []; off = 0.0
    for i, (p, dur) in enumerate(zip(PLANS, durees())):
        t0, s = p[0], p[1]
        f = P('tmp', 'p%02d.mp4' % i)
        n = int(round((t0 + dur) * FPS)) - int(round(t0 * FPS))       # nombre d'images exact (pas de dérive)
        if s == 'r':
            s0, z, cx, cy = p[2:]
            demi = 0.5 / (z * 1.08)                       # le badge (masque de l'ancien logo) reste entier à l'écran
            cx, cy = max(cx, 0.87 - demi), min(cy, 0.105 + demi)
            sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            zz = f"(1+0.08*max(0,1-t/0.25)+0.06*t/{dur:.3f})"
            vf = (f"fps={FPS},setpts=PTS-STARTPTS,scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:'min(max(0,{cx}*iw-ow/2),iw-ow)':'min(max(0,{cy}*ih-oh/2),ih-oh)',"
                  f"scale=w='trunc({W}*{zz}/2)*2':h='trunc({H}*{zz}/2)*2':eval=frame,crop={W}:{H},unsharp=5:5:0.7,eq=contrast=1.06:saturation=1.08,tpad=stop_mode=clone:stop_duration=1")
            ins = ['-ss', '%.3f' % s0, '-t', '%.3f' % (dur + 0.3), '-i', P('tmp', 'clean.mp4')]
        else:
            vf = f"fps={FPS},tpad=stop_mode=clone:stop_duration=1"
            ins = ['-ss', '%.3f' % off, '-i', P('anim3d.mp4')]
            off += round(dur, 3)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-an', '-vf', vf, '-frames:v', str(n),
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', f], check=True)
        liste.append(f)
    open(P('tmp', 'liste.txt'), 'w').write(''.join("file '%s'\n" % f for f in liste))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'), '-c', 'copy', P('tmp', 'video.mp4')], check=True)

def mots_complets():
    """sous-titres : paroles de l'extrait réel (transcription de l'original) puis narration décalée de HOOK"""
    w = [x for x in json.load(open(P('audio', 'stt_orig.json')))['words'] if x['type'] == 'word' and x['start'] < HOOK - 0.2]
    orig = [['P*DOPHILE' if 'pedophile' in x['text'].lower() else x['text'].replace('Knowing', 'Killing'), x['start'], min(x['end'], HOOK)] for x in w]
    return orig + [[t, round(a + HOOK, 3), round(b + HOOK, 3)] for t, a, b in NARR]

CLES = {'SORRY', 'REGRETS', 'DIE', 'CAUGHT', 'CHRISTINE', 'MOODY', 'SKINHEAD', 'HUNTED', 'TARGET', 'BROKEN', "ISN'T",
        'GUN', 'ALONE', 'GRETCHEN', 'SHOT', 'STABBED', 'OPEN', 'MISSED', 'YELLOW', 'SMILE', 'CAMERA', 'ARRESTED', 'NAME', 'LIFE', 'SMILING'}

S1 = os.path.join(ICI, '..', 'v1_collins', 'sfx'); S2 = os.path.join(ICI, '..', 'v2_magasin', 'sfx')
def sfx():
    n = lambda t: HOOK + t                              # temps exprimé dans la narration
    return [(S1, 'boom', n(0.0), .55, 1.3), (S1, 'whoosh', n(2.15), .4, .8), (S1, 'whoosh', n(3.55), .35, .8), (S1, 'impact', n(6.8), .55, .9),
            (S1, 'shutter', n(9.0), .5, .6), (S1, 'shutter', n(10.9), .5, .6), (S1, 'whoosh', n(12.9), .45, .8), (S1, 'shutter', n(16.6), .6, .6),
            (S1, 'boom', n(18.1), .45, 1.2), (S1, 'moteur', n(21.2), .35, 2.4), (S1, 'portiere', n(22.4), .7, 1.0), (S1, 'impact', n(23.3), .45, .8),
            (S1, 'boom', n(25.68), .55, 1.2), (S1, 'porte', n(26.4), .7, 1.2), (S1, 'impact', n(28.9), .8, .9), (S2, 'pas', n(30.0), .5, 1.0),
            (S2, 'porte_claque', n(30.9), .8, 1.0), (S1, 'boom', n(31.5), .35, 1.2), (S1, 'tonnerre', n(37.56), .35, 1.8), (S1, 'impact', n(39.3), .7, .9),
            (S1, 'boom', n(40.3), .7, 1.6), (S1, 'moteur', n(41.4), .2, 1.2), (S2, 'pas', n(42.4), .5, 1.2), (S1, 'sirene', n(44.6), .22, 1.3),
            (S1, 'whoosh', n(45.9), .45, .8), (S1, 'impact', n(47.85), .6, .9), (S1, 'boom', n(49.0), .5, 1.6), (S1, 'shutter', n(51.3), .7, .6),
            (S2, 'glitch', n(51.35), .35, .8), (S2, 'glitch', n(53.2), .3, .8), (S2, 'porte_claque', n(56.4), .6, 1.0), (S1, 'menottes', n(57.6), .9, 1.0),
            (S1, 'whoosh', n(58.7), .4, .8), (S1, 'cellule', n(60.9), .8, 1.4), (S1, 'boom', n(63.8), .5, 1.2)]

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('src', 'orig.mp4'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
          '[2:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:%.2f,loudnorm=I=-15:TP=-2,aresample=48000,afade=t=out:st=%.2f:d=0.12[h]' % (HOOK, HOOK - 0.12),
          '[3:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,adelay=%d:all=1[n]' % int(HOOK * 1000),
          '[h][n]amix=inputs=2:normalize=0,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]
    sx = []
    for k, (dos, nom, t, vol, dm) in enumerate(sfx(), start=4):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.25,volume=%.2f,adelay=%d:all=1[s%d]' % (k, dm, max(0, dm - 0.25), vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)))
    fc.append('[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=2dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '22', '-maxrate', '6M', '-bufsize', '12M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN,
                    '-movflags', '+faststart', P('moody_final.mp4')], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'plans':
        ecrire_plans_3d(); sys.exit()
    os.makedirs(P('tmp'), exist_ok=True); segments()
    ST.rendre(mots_complets(), FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage()
    print('OK', P('moody_final.mp4'), FIN)
