#!/usr/bin/env python3
"""Histozy v1 « le cœur » : voix anglaise (Jamie), 23 plans 3D (truecrime/moteur/coeur.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : montage.py plans ; (rendu 3D par morceaux -> anim3d.mp4) ; montage.py"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
import soustitres_pro as ST
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
PLANS = [(0.00, 'route'), (1.42, 'chute'), (2.95, 'impact'), (4.35, 'arret'), (6.05, 'remise'), (7.72, 'etiquette'), (8.88, 'pilote'), (11.97, 'quinze'), (12.80, 'panneau'), (13.75, 'sangle'), (14.87, 'cent'),
         (16.91, 'sirenes'), (18.13, 'police'), (20.00, 'halte'), (21.38, 'peutpas'), (22.38, 'fille'), (24.22, 'cinq'), (25.10, 'camion'), (26.97, 'passe'), (29.54, 'portes'), (30.92, 'attrape'), (32.92, 'nom'), (34.70, 'mains'), (36.54, 'papa')]
CLES = {'MOTORWAY', 'HELICOPTER', 'CRASH', 'BOX', 'HUMAN', 'HEART', 'GIRL', 'FIFTEEN', 'MINUTES', 'TWENTY', 'HUNDRED', 'SIRENS', 'POLICE', 'PULL', 'OVER', "COULDN'T", 'STOP', 'DIED', 'FIVE', 'LORRY', 'INCHES', 'HOSPITAL', 'OFFICER', 'GRABBED', 'NAME', 'SHAKING', 'DAUGHTER'}
S = P('sfx'); S1 = os.path.join(R, 'truecrime', 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); S6 = os.path.join(R, 'truecrime', 'v6_pead', 'sfx')
# (dossier, son, début, volume, durée, début dans le son)
SFX = [(S, 'moto', 0.0, 4.5, 3.0, 0), (S, 'helico', 0.95, .75, 4.0, 0), (S1, 'boom', 2.98, .9, 1.6, 0), (S, 'feu', 3.6, 4.0, 5.0, 0), (S, 'frein', 4.35, .9, .9, 0), (S1, 'whoosh', 5.30, .35, .6, 0), (S, 'feu', 8.5, 2.4, 5.0, 0),
       (C2, 'coeur', 7.72, 1.0, 1.15, 0), (S1, 'whoosh', 12.30, .35, .8, 0), (S, 'sangle', 13.83, 1.0, 1.0, 0), (S, 'moto_accel', 14.40, .75, 4.4, 0), (S, 'sirene', 17.05, 2.2, 5.3, 0), (S, 'moto', 18.55, 3.6, 3.8, 0),
       (S6, 'moniteur', 22.44, .8, 1.7, 0), (S1, 'boom', 23.30, .45, .9, 0), (S, 'moto_accel', 24.19, .6, 3.0, 1.6), (S, 'camion', 25.19, .8, 3.6, 0), (S1, 'whoosh', 27.79, .5, .8, 0), (S, 'moto_accel', 28.64, .5, .9, 3.2),
       (S, 'portes', 29.52, 3.2, 2.1, 0), (S, 'bras', 31.46, 3.6, .8, 0), (S1, 'impact', 31.49, .5, .7, 0), (C2, 'coeur', 33.04, .7, 2.6, 0), (S1, 'boom', 33.49, .4, 1.1, 0), (C2, 'coeur', 34.74, .9, 1.9, 0), (S1, 'boom', 36.56, .6, .9, 0)]
def durees(): return [round((PLANS[i + 1][0] if i + 1 < len(PLANS) else FIN) - p[0], 3) for i, p in enumerate(PLANS)]
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=if(between(t\\,15.28\\,15.98)+between(t\\,24.21\\,25.09)\\,-540\\,if(between(t\\,7.71\\,8.87)\\,260\\,0)):format=auto,format=yuv420p[v]', '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.05:ratio=3:attack=10:release=220,volume=0.8[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v1.mp4')], check=True)
if __name__ == '__main__':
    if sys.argv[1:] == ['plans']:
        json.dump([[p[1], d] for p, d in zip(PLANS, durees())], open(os.path.join(R, 'truecrime', 'moteur', 'coeur_plans.json'), 'w')); print(len(PLANS), 'plans, fin', FIN); sys.exit()
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v1.mp4'), FIN)
