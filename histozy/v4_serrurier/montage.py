#!/usr/bin/env python3
"""Histozy v4 « le serrurier » : voix anglaises, plans 3D (truecrime/moteur/serrurier.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
import soustitres_pro as ST
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'FIVE', 'HUNDRED', 'POUNDS', 'KEYS', 'PHOTOS', "WASN'T", 'SINGLE', 'NOT', 'SOUND', 'CREPT', 'BEDROOM', 'POLICE', 'PINNED', "DON'T", 'TOUCH', 'DADDY', 'SNATCHED', 'TWO', 'YEARS', 'STOPPED', 'EXCEPT', 'ARRESTED', 'PAPERS', 'PALACE', 'MEDAL', 'NOTHING', 'DESERVES', 'FATHER'}
S = P('sfx'); T = os.path.join(R, 'truecrime'); S1 = os.path.join(T, 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); V7 = os.path.join(T, 'v7_boone', 'sfx'); V6 = os.path.join(T, 'v6_pead', 'sfx'); V8 = os.path.join(T, 'v8_wuornos', 'sfx')
# (dossier, son, début, volume, durée, début dans le son)
SFX = [(S, 'pluie', 0.0, 7.0, 5.6, 0.2), (S, 'pluie', 5.3, 3.6, 8.2, 3.0), (S, 'pluie', 25.15, 5.0, 1.2, 1.0), (S, 'pluie', 27.45, 7.0, 2.45, 6.0), (S1, 'boom', 0.0, .10, 1.0, 0), (S, 'billets', 0.0, 5.0, 1.0, 0.45), (S1, 'boom', 0.40, .22, .5, 0),
       (S1, 'tonnerre', 1.15, .30, 1.6, 0), (S, 'crochet', 1.95, 1.0, 1.1, 0.45), (S1, 'whoosh', 3.0, .18, .5, 0), (S, 'porte', 4.42, 7.0, 1.2, 0.35), (S1, 'whoosh', 5.52, .22, .6, 0), (S1, 'shutter', 7.02, .08, .4, 0), (S1, 'shutter', 7.5, .12, .4, 0), (S1, 'boom', 8.0, .12, .8, 0),
       (C2, 'coeur', 8.8, .8, 2.4, 0), (S1, 'tonnerre', 10.25, .35, 1.6, 0), (V7, 'escalier', 13.30, .22, 1.5, 1.4), (S, 'porte', 14.80, 5.0, 1.4, 0.3), (C2, 'coeur', 14.9, .7, 1.4, 0), (S1, 'whoosh', 16.2, .20, .5, 0), (V7, 'escalier', 17.10, .75, 0.95, 2.1), (S1, 'whoosh', 17.80, .35, .5, 0), (S, 'mur', 17.69, 1.6, 1.2, 0), (S1, 'impact', 18.19, .20, .5, 0),
       (S, 'draps', 21.32, 8.0, 0.9, 0.6), (S1, 'boom', 22.58, .28, .8, 0), (S1, 'whoosh', 24.10, .30, .6, 0), (S1, 'whoosh', 26.28, .25, .6, 0), (S, 'journal', 26.44, 3.0, .35, 2.2), (S, 'journal', 26.72, 3.0, .35, 2.2), (S, 'journal', 27.0, 3.0, .45, 2.2), (V6, 'sirene', 28.30, .35, 1.6, 0.9), (V8, 'menottes', 28.72, 1.2, 0.9, 0),
       (S, 'journal', 29.98, 4.5, .55, 2.2), (S, 'journal', 30.62, 4.5, .55, 2.2), (S, 'journal', 31.16, 4.5, .40, 2.2), (S, 'journal', 31.56, 4.5, .60, 2.2), (S1, 'whoosh', 32.12, .22, .5, 0), (S, 'telephone', 32.72, .10, .60, 0.6), (S, 'medaille', 33.42, 6.0, 0.8, 0.1), (S, 'flashs', 33.32, 2.4, 1.1, 0), (S1, 'boom', 35.24, .11, .7, 0),
       (C2, 'coeur', 36.0, .7, 1.5, 0), (S, 'flashs', 37.45, 2.0, 1.15, 1.0), (S1, 'boom', 38.02, .22, .5, 0)]
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom == 'pluie'; ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.3 if long and t else 0.02, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.03:ratio=5:attack=8:release=260,volume=0.62[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v4.mp4')], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur une bouche, une main qui raconte ou la médaille
ZONES = [(0, 0.95, 190), (8.0, 8.75, 200), (20.37, 21.35, 200), (32.74, 33.29, 200), (33.29, 33.84, 130), (33.84, 34.29, 190), (36.04, 40, 230)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v4.mp4'), FIN)
