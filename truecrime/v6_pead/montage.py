#!/usr/bin/env python3
"""True crime v6 (Kevin Pead) : narration britannique, vraies images (miroir, visage flouté, rouge assombri) + reconstitution 3D (moteur/pead.html).
Sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : python3 prep.py ; montage.py plans ; (rendu 3D -> anim3d.mp4) ; montage.py"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(ICI, *a)
MOTEUR = os.path.join(ICI, '..', 'moteur')
sys.path.insert(0, os.path.join(ICI, '..', '..', 'voiture', 'tools'))
import soustitres_pro as ST

W, H, FPS = 1080, 1920, 30
NARR = json.load(open(P('audio', 'mots.json')))
FIN = round(NARR[-1][2] + 0.08, 2)

# (début, source, début source, zoom, cx, cy)   source = 'r' (vraie vidéo) ou nom d'un plan 3D
PLANS = [
    (0.00, 'r', 4.05, 1.10, .5, .45),                  # This man beat a woman to death.
    (1.75, 'r', 6.75, 1.10, .5, .45),
    (2.58, 'horloge'),                                 # It took him forty-five minutes.
    (4.72, 'r', 0.05, 1.10, .5, .45),                  # He even walked outside,
    (6.60, 'r', 8.55, 1.10, .5, .5),                   # covered in her blood...
    (7.80, 'retour'), (9.20, 'ambu0'), (12.28, 'nom'), (14.25, 'date'), (18.58, 'drogue'), (21.32, 'magasin'), (24.36, 'lisa'),
    (25.66, 'r', 22.6, 1.78, .28, .335),                  # Her family called her a beautiful soul.
    (28.14, 'bouteille'), (29.42, 'rentrer'), (30.86, 'porte'), (32.42, 'ombre'), (34.48, 'camera'),
    (37.52, 'r', 6.78, 1.25, .5, .42),                 # He comes out.
    (38.50, 'rentre'),
    (39.64, 'r', 2.35, 1.25, .4, .30),                 # He comes out again.
    (40.98, 'laisse'), (43.34, 'police'), (46.32, 'vivante'), (49.12, 'route'), (49.98, 'ambu1'), (52.98, 'ambu2'), (55.28, 'hopital'),
    (58.10, 'r', 11.0, 1.12, .5, .4),                  # Now, it's murder.
    (59.88, 'tribunal'), (62.08, 'dock'), (64.86, 'preuve'), (66.58, 'ecoute'), (68.56, 'mots'), (73.22, 'coupable'), (74.04, 'descente'),
    (75.14, 'cellule'), (77.30, 'mere'),
    (79.68, 'r', 6.75, 1.14, .5, .45),                 # And the man who kept walking out of that door...
    (82.08, 'fin'),
]

def durees():
    return [(PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN) - p[0] for i, p in enumerate(PLANS)]

def ecrire_plans_3d():
    pl = [[p[1], round(d_, 3)] for p, d_ in zip(PLANS, durees()) if p[1] != 'r']
    json.dump(pl, open(os.path.join(MOTEUR, 'pead_plans.json'), 'w'))
    print(len(pl), 'plans 3D, total', round(sum(x[1] for x in pl), 2), 'fin', FIN)

def segments():
    os.makedirs(P('tmp'), exist_ok=True); liste = []; off = 0.0
    for i, (p, dur) in enumerate(zip(PLANS, durees())):
        t0, s = p[0], p[1]
        f = P('tmp', 'p%02d.mp4' % i)
        n = int(round((t0 + dur) * FPS)) - int(round(t0 * FPS))       # nombre d'images exact (pas de dérive)
        if os.environ.get('REPRISE') and os.path.exists(f):           # reprise : garder les plans déjà faits
            off += round(dur, 3) if s != 'r' else 0; liste.append(f); continue
        if s == 'r':
            s0, z, cx, cy = p[2:]
            demi = 0.5 / (z * 1.10)                       # le badge (masque de l'ancien logo) reste entier à l'écran
            if z < 1.5: cx, cy = max(cx, 0.87 - demi), min(cy, 0.105 + demi)   # sauf la victime : recadrée sans badge, visage dégagé
            sw, sh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
            zz = f"(1+0.10*max(0,1-t/0.25)+0.07*t/{dur:.3f})"
            vf = (f"fps={FPS},setpts=PTS-STARTPTS,scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:'min(max(0,{cx}*iw-ow/2),iw-ow)':'min(max(0,{cy}*ih-oh/2),ih-oh)',"
                  f"scale=w='trunc({W}*{zz}/2)*2':h='trunc({H}*{zz}/2)*2':eval=frame,crop={W}:{H},unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.04,tpad=stop_mode=clone:stop_duration=1")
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

CLES = {'DEATH', 'FORTY-FIVE', 'MINUTES', 'BLOOD', 'WORSE', 'KEVIN', 'PEAD', 'DECEMBER', 'SOUTHAMPTON', 'CRACK', 'COCAINE', 'LISA-MARIE', 'HOPKINS', 'SOUL', 'CLOSES',
        'TURNS', 'CAMERA', 'FILMING', 'LEAVES', 'POLICE', 'ALIVE', 'BARELY', 'NAME', 'ELSE', 'DIES', 'MURDER', 'PUNCHED', 'PROBLEM', 'RECORDING', 'SPLAT', 'GUILTY', 'LIFE', 'PRISON', 'TWENTY-THREE', 'ONLY', "WON'T"}

S1 = os.path.join(ICI, '..', 'v1_collins', 'sfx'); S2 = os.path.join(ICI, '..', 'v2_magasin', 'sfx'); S6 = P('sfx'); C2 = os.path.join(ICI, '..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    return [(S1, 'boom', 0.0, .7, 1.4), (S6, 'pas', 0.1, .5, 2.4), (S6, 'horloge', 2.6, 1.6, 2.1), (S1, 'impact', 3.55, .8, .9), (S6, 'pas', 4.75, .55, 3.0), (S1, 'boom', 6.6, .5, 1.1),
            (S6, 'claque', 8.72, 1.0, 1.5), (S6, 'sirene', 9.2, 1.0, 1.3), (S6, 'enregistreur', 11.2, 1.6, 1.0), (S1, 'whoosh', 12.2, .4, .8), (S1, 'impact', 13.23, .9, 1.0),
            (S1, 'boom', 14.35, .6, 1.3), (S1, 'whoosh', 15.7, .35, .7), (S1, 'impact', 16.75, .5, .8), (C2, 'coeur', 18.6, .8, 2.6), (S6, 'magasin', 21.3, 1.2, 2.4), (S1, 'shutter', 25.6, .5, .6),
            (S2, 'bouteilles', 28.5, .5, .8), (S6, 'pas', 29.4, .5, 1.4), (S6, 'claque', 31.72, .9, 1.4), (S1, 'boom', 32.9, .55, 1.6), (S2, 'glitch', 33.85, .5, .6), (C2, 'riser', 34.5, .4, 1.3),
            (S2, 'glitch', 35.83, .4, .7), (S1, 'shutter', 37.5, .5, .5), (S6, 'claque', 39.45, .7, 1.0), (S1, 'shutter', 39.64, .4, .5), (S2, 'glitch', 41.0, .3, .5), (S2, 'glitch', 41.53, .3, .5), (S1, 'boom', 42.1, .6, 1.3),
            (S6, 'sirene', 43.3, 1.4, 2.0), (S6, 'police', 44.3, 1.0, 2.2), (S6, 'pas', 46.3, .4, 1.2), (S6, 'moniteur', 47.6, .7, 1.5), (S6, 'sirene', 49.1, 1.2, 1.1), (S6, 'enregistreur', 54.3, 1.7, 1.0),
            (S6, 'horloge', 55.3, 1.4, 1.8), (S6, 'moniteur', 57.23, .8, 0.95), (S1, 'impact', 58.1, .8, .9), (S1, 'boom', 59.85, .5, 1.3), (S1, 'whoosh', 62.0, .3, .7), (S1, 'impact', 64.95, .5, .8), (S6, 'enregistreur', 65.95, 1.9, 2.2),
            (S2, 'glitch', 68.55, .35, .7), (S1, 'boom', 72.45, .6, .9), (S1, 'impact', 73.3, 1.0, 1.0), (S1, 'menottes', 74.1, .8, 1.0), (S6, 'cellule', 75.5, .9, 1.7), (S1, 'boom', 77.3, .3, 1.2), (S1, 'whoosh', 79.6, .4, .8), (S6, 'cellule', 82.05, .75, 1.6)]

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]',
          '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]
    sx = []
    for k, (dos, nom, t, vol, dm) in enumerate(sfx(), start=3):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.25,volume=%.2f,adelay=%d:all=1[s%d]' % (k, dm, max(0, dm - 0.25), vol, int(t * 1000), k))
        sx.append('[s%d]' % k)
    fc.append('%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)))
    fc.append('[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]')
    fc.append('[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3.2dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '21', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN,
                    '-movflags', '+faststart', P('pead_final.mp4')], check=True)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'plans':
        ecrire_plans_3d(); sys.exit()
    os.makedirs(P('tmp'), exist_ok=True); segments()
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage()
    print('OK', P('pead_final.mp4'), FIN)
