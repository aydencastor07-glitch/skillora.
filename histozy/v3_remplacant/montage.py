#!/usr/bin/env python3
"""Histozy v3 « le remplaçant » : voix anglaises, plans 3D (truecrime/moteur/remplacant.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
import soustitres_pro as ST
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'EXAM', 'NOTE', 'CUPBOARD', 'HELP', 'NOT', 'TEACHER', 'STARING', 'LOCKED', 'HANDCUFFS', 'THREE', 'KNOCKS', 'NOISE', 'KNEE', "DIDN'T", 'BELIEVE', 'TWO', 'WORDS', 'STAND', 'UP', 'THIRTY', 'FEET', 'RAN', 'OPENED', 'HARRIS', 'REAL', 'DONE', 'HANDS', "WEREN'T", 'TIED', 'BEHIND', 'POLICE', 'AWAY', 'NOBODY', 'HIDING'}
S = P('sfx'); S1 = os.path.join(R, 'truecrime', 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); V1 = os.path.join(R, 'histozy', 'v1_coeur', 'sfx')
# (dossier, son, début, volume, durée, début dans le son)
SFX = [(S, 'classe', 0.0, 9.0, 9.6, 0.2), (S, 'classe', 9.3, 4.5, 9.6, 0.2), (S, 'classe', 18.6, 7.0, 5.4, 0.2), (S1, 'boom', 0.0, .10, 1.2, 0), (S, 'stylo', 0.25, .7, 1.1, 0.1),
       (S1, 'whoosh', 1.36, .28, .6, 0), (S, 'papier', 0.35, 6.0, 2.9, 0), (S, 'papier', 3.62, 5.0, 1.0, 1.4), (S1, 'boom', 4.95, .22, .5, 0), (S1, 'whoosh', 6.18, .28, .6, 0),
       (C2, 'coeur', 7.0, .8, 2.0, 0), (S1, 'boom', 7.84, .30, 1.0, 0), (S, 'cle', 9.66, 1.0, 0.7, 0), (S, 'pas', 10.90, .35, 0.9, 0), (S, 'menottes', 11.92, 9.0, 0.95, 0), (S1, 'boom', 12.75, .22, .5, 0),
       (S, 'coups', 13.86, 1.5, 2.0, 0), (S, 'pas', 15.05, 1.0, 1.35, 0), (C2, 'coeur', 17.95, .8, 2.4, 0), (S1, 'whoosh', 19.9, .22, .6, 0),
       (S, 'stylo', 20.68, 1.6, 1.98, 0), (S, 'papier', 22.35, 5.0, 0.7, 1.4), (S, 'chaises', 23.25, 1.1, 2.9, 0), (S1, 'boom', 24.05, .30, 1.0, 0),
       (S, 'course', 26.5, 1.2, 1.3, 1.7), (S1, 'whoosh', 27.32, .35, .7, 0), (S1, 'impact', 27.86, .25, .6, 0), (S1, 'whoosh', 31.12, .22, .6, 0), (C2, 'coeur', 31.3, .9, 1.6, 0), (S1, 'boom', 32.45, .25, .4, 0),
       (S, 'course', 32.78, 1.4, 1.35, 0.5), (S1, 'whoosh', 34.0, .45, .7, 0), (S1, 'impact', 34.62, .30, .5, 0), (C2, 'coeur', 36.8, .9, 2.4, 0), (S, 'cle', 38.02, 1.3, 0.8, 0), (S1, 'boom', 38.78, .30, .45, 0)]
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom == 'classe'; ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.3 if long and t else 0.02, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.03:ratio=5:attack=8:release=260,volume=0.62[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v3.mp4')], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur une bouche, un cadran ou l'alliance
ZONES = [(1.42, 3.60, -900), (7.84, 9.20, 150), (9.20, 10.14, -920), (11.86, 13.25, 190), (20.64, 22.05, -950), (22.05, 22.98, 190), (22.98, 23.99, 150), (37.56, 38.80, -900), (38.80, 40, 130)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v3.mp4'), FIN)
