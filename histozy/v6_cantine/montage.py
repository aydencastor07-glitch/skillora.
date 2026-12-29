#!/usr/bin/env python3
"""Histozy v6 « la cantine » : voix anglaises, plans 3D (truecrime/moteur/cantine.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
sys.path.insert(0, os.path.join(R, 'histozy'))
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX, FX_AVANT, FX_CLE, MASTER
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'200', 'SCHOOL', 'CANTEEN', 'NOTE', "DON'T", 'EAT', 'WATCHING', 'COOK', 'STARING', 'MENU', 'HUNDRED', 'FORKS', 'FOOD', 'FIGHT', 'FLYING', 'HEADMASTER', 'RUINED', 'LOVELY', 'SAME', 'HANDWRITING', 'SAVE', 'TRY', 'WHITE', 'SICK', 'SHUT', 'SELL', 'LAND', 'PRISON', 'DETENTION', 'FAIR'}
S = P('sfx'); T = os.path.join(R, 'truecrime'); S1 = os.path.join(T, 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); V6 = os.path.join(T, 'v6_pead', 'sfx'); H2 = os.path.join(R, 'histozy', 'v2_parachute', 'sfx'); H3 = os.path.join(R, 'histozy', 'v3_remplacant', 'sfx'); H4 = os.path.join(R, 'histozy', 'v4_serrurier', 'sfx')
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S, 'cantine', 0.0, -25, 11.9, 0.0), (S, 'cantine', 11.6, -25, 3.2, 1.0), (S1, 'whoosh', 0.02, -23, .8, 0), (S, 'assiette', 0.95, -20, .8, 0), (H3, 'papier', 2.10, -19, 1.0, 0.2), (S1, 'boom', 2.62, -20, 1.0, 0), (S1, 'whoosh', 4.52, -25, .5, 0), (S1, 'boom', 5.28, -18, 1.2, 0), (C2, 'riser', 5.9, -25, 1.3, 0.6),
       (H3, 'pas', 7.15, -18, 0.85, 0.2), (C2, 'coeur', 8.0, -22, 2.3, 0), (S1, 'whoosh', 10.34, -25, .5, 0), (S, 'fourchettes', 11.55, -17, 1.3, 0), (C2, 'coeur', 12.4, -20, 0.8, 0), (S1, 'whoosh', 13.05, -21, .5, 0), (H3, 'chaises', 13.38, -20, .8, 0.2), (S1, 'whoosh', 15.08, -16, .6, 0),
       (S, 'splat', 15.52, -13, .9, 0), (S, 'bataille', 15.55, -17, 3.4, 0.2), (S, 'splat', 16.25, -18, .8, 0), (S, 'splat', 16.95, -16, .8, 0), (S, 'assiette', 17.25, -16, .8, 0), (S, 'splat', 17.70, -17, .8, 0),
       (S, 'portes', 18.20, -12, 1.5, 0), (S, 'silence', 18.98, -28, 2.9, 0.5), (V6, 'pas', 18.45, -20, 0.9, 0.2), (S1, 'whoosh', 21.98, -24, .5, 0), (C2, 'riser', 22.5, -25, 1.2, 0.5), (H3, 'papier', 23.36, -21, .6, 0.3), (S1, 'boom', 23.98, -19, .8, 0), (S1, 'boom', 24.36, -17, 1.0, 0),
       (S1, 'whoosh', 25.08, -20, .5, 0), (S, 'assiette', 25.30, -21, .5, 0), (H3, 'papier', 25.36, -21, .5, 0.4), (S, 'assiette', 27.1, -23, .7, 0), (S, 'silence', 26.0, -31, 4.8, 0.1), (S1, 'whoosh', 30.12, -20, .5, 0), (S1, 'boom', 30.98, -17, 1.0, 0), (C2, 'coeur', 31.0, -20, 1.0, 0),
       (S, 'verse', 32.35, -17, 1.4, 0), (S1, 'cellule', 33.78, -16, .9, 0.2), (S1, 'marteau', 34.72, -15, .6, 0), (H4, 'billets', 34.95, -21, .6, 0.45), (S1, 'cellule', 35.62, -14, .8, 0.2), (S, 'craie', 36.9, -22, 1.85, 0.2), (S1, 'whoosh', 38.72, -24, .5, 0)]
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    import numpy as np
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768; n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('cantine', 'silence'); db = vol - niveau(os.path.join(dos, nom + '.mp3'), ds, dm); vol = min(60, 10 ** (db / 20)); ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.3 if long and t else 0.02, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v6.mp4')], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur une bouche, une main qui raconte 
ZONES = [(1.33, 2.55, 250), (2.55, 4.50, 240), (4.50, 5.24, 200), (6.08, 7.12, 330), (7.96, 9.45, 240), (20.86, 21.96, 260), (21.96, 23.36, 240), (23.36, 25.12, -1110), (25.12, 26.0, -330), (26.0, 26.86, 240), (30.96, 31.84, 260), (36.88, 38.70, 230)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v6.mp4'), FIN)
