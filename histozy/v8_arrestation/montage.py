#!/usr/bin/env python3
"""Histozy v7 « L'arrestation » : voix anglaises, plans 3D (truecrime/moteur/arrestation.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX, FX_AVANT, FX_CLE, MASTER
SORTIE = P('histozy_v8.mp4')
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'POLICE', 'ARREST', 'STAND', 'BACK', 'KNOCKED', 'COLD', 'NAME', 'DICKHEAD', 'BULLIED', 'WHOLE', 'ME', "WASN'T", 'BAG', 'HEAD', 'CAMERAS', 'BROKEN', 'LYING', 'WORKING', 'HITS', 'DROPS', 'HOOD', 'HEADMASTER', 'DAUGHTER', 'ROOM', 'HANDCUFFS', 'PRISON', 'MONDAY', 'ARRESTED'}
S7 = os.path.join(R, 'histozy', 'v7_gymnase', 'sfx'); S = P('sfx'); T = os.path.join(R, 'truecrime'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx')
S1, C2, V6, H3, H6 = os.path.join(T, 'v1_collins', 'sfx'), os.path.join(R, 'clipping', 'ep2', 'sfx'), os.path.join(T, 'v6_pead', 'sfx'), H('v3_remplacant'), H('v6_cantine')
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
V9, V2 = os.path.join(T, 'v9_spray', 'sfx'), os.path.join(T, 'v2_magasin', 'sfx')
SFX = [(H6, 'portes', 0.02, -12, 1.1, 0.12), (H3, 'pas', 0.45, -19, 1.6, 0.1), (S1, 'whoosh', 0.80, -24, .5, 0), (S1, 'boom', 1.96, -19, .9, 0), (H3, 'menottes', 3.02, -13, .7, 0.28), (S1, 'whoosh', 3.90, -22, .5, 0),
       (V6, 'police', 4.05, -25, 1.3, 0.2), (S1, 'boom', 5.46, -18, 1.0, 0), (H3, 'papier', 6.7, -27, .8, 0.2), (S1, 'boom', 7.68, -19, .9, 0), (S, 'ricane', 8.40, -21, .5, 0.4), (V9, 'bagarre', 9.18, -17, .5, 0.72), (V9, 'bagarre', 10.02, -14, .6, 0.72), (S1, 'whoosh', 10.70, -23, .5, 0),
       # le sac : bruit de toile, cris étouffés, il se débat
       (S1, 'whoosh', 11.68, -18, .5, 0), (S, 'sac_b', 11.88, -18, .80, 2.35), (S1, 'whoosh', 12.82, -20, .5, 0), (S, 'sac_b', 13.12, -16, 1.02, 3.32), (S1, 'boom', 14.14, -19, .8, 0), (S7, 'foule', 15.5, -26, 1.2, 2.0), (C2, 'coeur', 16.4, -22, 1.0, 0),
       (S1, 'boom', 18.34, -17, 1.0, 0), (S1, 'whoosh', 19.10, -22, .5, 0), (S, 'ecran', 19.60, -27, .8, 0.3), (S, 'ecran', 20.46, -24, 1.2, 0.3), (S, 'ecran', 21.66, -26, 3.2, 0.3), (V2, 'glitch', 21.16, -23, .4, 0),
       # la vidéo : le sac, les coups, la chute, le gémissement
       (H3, 'course', 21.02, -23, .6, 0.1), (S, 'sac_a', 21.70, -15, 1.05, 2.32), (S, 'frappe_a', 22.71, -9, .33, 0.46), (S, 'frappe_b', 23.05, -9, .32, 0.78), (S, 'frappe_a', 23.38, -8, .42, 2.66), (S, 'chute_a', 23.62, -11, 1.15, 0.98),
       (C2, 'riser', 24.45, -21, 1.1, 0.7), (S1, 'boom', 25.54, -12, 1.4, 0), (S7, 'foule', 26.2, -21, 1.9, 4.0), (S1, 'whoosh', 26.50, -23, .5, 0), (C2, 'coeur', 28.0, -24, 1.4, 0), (S1, 'whoosh', 31.50, -25, .5, 0),
       (H3, 'menottes', 33.14, -14, .7, 0.28), (H3, 'menottes', 34.06, -11, .7, 0.28), (S1, 'cellule', 35.04, -12, .9, 0.05), (H6, 'portes', 36.00, -16, .7, 0.12), (H3, 'pas', 36.2, -24, .6, 0.2), (H3, 'chaises', 36.55, -21, .6, 0.85), (S, 'ricane', 37.05, -15, .75, 0.4), (S1, 'whoosh', 37.48, -24, .5, 0)]
def lire(f, a, d):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    x = lire(f, a, d); n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('foule', 'ecran'); f = os.path.join(dos, nom + '.mp3'); vol = min(80, 10 ** ((vol - niveau(f, ds, dm)) / 20)); ins += ['-i', f]; fin = min(0.3, dm / 2)
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=%.2f,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.2 if long and t else 0.01, dm - fin, fin, vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', SORTIE], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur un visage ni sur un geste important
ZONES = [(2.86, 3.48, -560), (3.98, 5.46, 300), (5.46, 6.48, 350), (30.60, 31.56, 190), (32.84, 34.02, -520)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', SORTIE, FIN)
