#!/usr/bin/env python3
"""Histozy v7 « le gymnase » : voix anglaises, plans 3D (truecrime/moteur/gymnase.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX, FX_AVANT, FX_CLE, MASTER
SORTIE = P('histozy_v7.mp4')
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'HEADMASTER', 'LOCKED', 'SCHOOL', 'GYM', 'HUNDRED', '500', 'KIDS', 'CHAINED', 'VOICE', 'SPEAKERS', 'MAD', 'FIRE', 'IMMEDIATELY', 'STARING', 'SWEATING', 'KNOCKS', 'POLICE', 'NOBODY', 'EVERYBODY', 'PUSH', 'SNAPPED', 'POLICEMAN', 'KNEW', 'NOT', 'ESCAPED', 'PRISON', 'TOM', 'SACKED', 'LOCKING', 'FAIR'}
S = P('sfx'); T = os.path.join(R, 'truecrime'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx')
S1, C2, V6, H3, H6 = os.path.join(T, 'v1_collins', 'sfx'), os.path.join(R, 'clipping', 'ep2', 'sfx'), os.path.join(T, 'v6_pead', 'sfx'), H('v3_remplacant'), H('v6_cantine')
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S, 'foule', 0.0, -27, 9.6, 0.0), (S1, 'whoosh', 0.10, -21, .7, 0), (H6, 'portes', 0.66, -13, 1.2, 0), (S, 'chaine', 1.30, -20, 1.2, 0.1), (S, 'cadenas', 1.98, -15, .6, 0.08), (S1, 'whoosh', 2.72, -21, .6, 0), (S1, 'boom', 2.95, -18, 1.1, 0), (S1, 'whoosh', 3.85, -24, .5, 0), (S, 'chaine', 4.20, -23, .7, 0.3),
       (S, 'hp', 5.35, -19, 1.1, 0.9), (S1, 'boom', 7.95, -20, .9, 0), (S, 'foule', 9.4, -24, 1.6, 2.0), (C2, 'coeur', 11.50, -19, 2.3, 0), (C2, 'riser', 12.4, -25, 1.5, 0.5), (S1, 'whoosh', 13.08, -23, .5, 0),
       (S, 'coups', 13.95, -11, 1.25, 0.0), (S, 'chaine', 14.36, -21, .5, 0.2), (C2, 'coeur', 16.4, -22, 1.8, 0), (S1, 'whoosh', 18.18, -20, .5, 0), (S, 'foule', 19.3, -18, 1.2, 4.0),
       (S, 'charge', 20.15, -14, 2.4, 0.4), (S, 'chaine', 22.21, -9, 1.0, 1.98), (H6, 'portes', 22.44, -11, 1.0, 0), (S, 'charge', 22.5, -20, 1.0, 2.6), (S1, 'whoosh', 23.02, -23, .5, 0),
       (C2, 'riser', 25.7, -24, 1.0, 0.8), (S1, 'boom', 26.70, -15, 1.2, 0), (S, 'hp', 26.75, -23, .8, 1.0), (H3, 'course', 27.95, -19, 1.3, 0.1), (S1, 'boom', 29.36, -18, .9, 0), (S1, 'boom', 31.24, -18, 1.0, 0), (V6, 'police', 31.3, -24, 1.2, 0.2), (S1, 'whoosh', 32.42, -22, .5, 0), (C2, 'coeur', 32.6, -20, 1.6, 0),
       (S, 'charge', 34.22, -21, 1.0, 1.2), (S1, 'boom', 34.75, -16, 1.1, 0), (S1, 'cellule', 36.36, -13, .9, 0.2), (H3, 'pas', 37.35, -22, 1.5, 0.2), (S1, 'whoosh', 39.08, -23, .5, 0)]
def lire(f, a, d):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    x = lire(f, a, d); n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('foule', 'charge'); f = os.path.join(dos, nom + '.mp3'); vol = min(80, 10 ** ((vol - niveau(f, ds, dm)) / 20)); ins += ['-i', f]; fin = min(0.3, dm / 2)
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=%.2f,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.2 if long and t else 0.01, dm - fin, fin, vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', SORTIE], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur un visage ni sur un geste important
ZONES = [(9.05, 10.85, 290), (13.10, 13.92, 330), (25.72, 26.72, 190), (34.22, 36.22, 90), (37.30, 39.12, 400)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', SORTIE, FIN)
