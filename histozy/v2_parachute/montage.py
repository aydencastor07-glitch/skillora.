#!/usr/bin/env python3
"""Histozy v2 « le parachute » : voix anglaises, plans 3D (truecrime/moteur/parachute.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
import soustitres_pro as ST
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'THIRTEEN', 'THOUSAND', 'PARACHUTE', 'CUT', 'INSTRUCTOR', 'SMILED', 'MONEY\'S', 'OURS', 'FORTY', 'SECONDS', 'RESERVE', 'EMPTY', 'DIVED', 'TWO', 'HUNDRED', 'IMPACT', 'GRABBED', 'HARNESS', 'LET', 'GO', "COULDN'T", 'DIED', 'TEN', "WOULDN'T", 'PULLED', 'CORD', 'GROUND', 'WOMAN', 'BLACK', 'DONE', 'DEAD', 'BEHIND', 'VANISHED', 'WIFE'}
S = P('sfx'); S1 = os.path.join(R, 'truecrime', 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); V1 = os.path.join(R, 'histozy', 'v1_coeur', 'sfx')
# (dossier, son, début, volume, durée, début dans le son)
SFX = [(S, 'vent', 0.0, 7.0, 9.2, 0.6), (S, 'vent', 8.9, 7.0, 9.3, 0.6), (S, 'vent', 17.9, 8.0, 9.3, 0.6), (S, 'vent', 26.8, 7.0, 3.5, 2.0), (S1, 'boom', 0.0, .22, 1.6, 0),
       (S, 'cordes', 0.0, 2.6, 3.0, 0), (S, 'cordes', 2.75, 3.4, 2.4, 0), (S1, 'whoosh', 2.31, .35, .7, 0), (S1, 'boom', 4.62, .30, .5, 0), (S1, 'whoosh', 5.08, .35, .7, 0), (S1, 'boom', 6.95, .4, 1.0, 0),
       (S, 'alarme', 10.75, 1.5, 1.7, 0.8), (C2, 'coeur', 11.0, .8, 1.5, 0), (V1, 'sangle', 12.03, .9, 1.1, 0), (S, 'cordes', 12.35, 3.0, 1.4, 0), (S1, 'boom', 14.0, .22, .5, 0),
       (S, 'plonge', 14.55, 3.6, 3.9, 0), (S, 'plonge', 16.35, 3.0, 2.85, 0), (S, 'choc', 18.16, 1.15, 1.9, 0), (S1, 'boom', 19.05, .50, 1.0, 0), (S1, 'impact', 19.05, .5, .8, 0), (S1, 'whoosh', 19.35, .5, .8, 0),
       (S, 'choc', 19.35, .5, 1.6, 0), (S1, 'impact', 23.03, .4, .6, 0), (S1, 'impact', 23.76, .35, .6, 0), (S1, 'whoosh', 24.60, .4, .8, 0), (C2, 'coeur', 24.0, .8, 1.6, 0),
       (S, 'alarme', 25.78, 2.2, 0.85, 1.9), (S, 'alarme', 26.62, 1.0, 1.5, 0.3), (C2, 'coeur', 26.4, .8, 1.7, 0), (V1, 'sangle', 28.0, 1.1, 1.1, 0), (S, 'voile', 28.88, 1.0, 1.6, 0),
       (S, 'sol', 29.04, 1.0, 2.0, 0), (S1, 'boom', 30.54, .35, 1.0, 0), (S, 'course', 30.60, 1.5, 2.5, 0.6), (S, 'vent', 30.4, 1.6, 8.9, 0.8), (S, 'voile', 34.72, .35, 1.4, 0.35), (S1, 'boom', 35.98, .30, .6, 0), (C2, 'coeur', 36.1, .9, 2.4, 0),
       (S1, 'whoosh', 37.5, .25, .7, 0), (C2, 'coeur', 38.3, 1.0, 1.4, 0), (S1, 'boom', 38.42, .30, .45, 0)]
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom == 'vent'; ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.3 if long and t else 0.02, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.03:ratio=5:attack=8:release=260,volume=0.62[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v2.mp4')], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur une bouche, un cadran ou l'alliance
ZONES = [(10.72, 12.44, -1080), (13.35, 14.21, 170), (17.25, 18.37, 110), (20.78, 22.87, 230), (25.76, 26.61, -1080), (39.16, 40, 120)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v2.mp4'), FIN)
