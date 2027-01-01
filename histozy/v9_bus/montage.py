#!/usr/bin/env python3
"""Histozy v9 « Le bus » : voix anglaises, plans 3D (truecrime/moteur/bus.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX, FX_AVANT, FX_CLE, MASTER
SORTIE = P('histozy_v9.mp4')
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'FOREST', 'RAMMED', 'FLIPPED', 'TWENTY-EIGHT', 'KNOCKED', 'PETROL', 'BURN', 'SMASHED', 'DRIVER', 'ONE', 'LEFT', 'DICKHEAD', 'HELL', 'MINE', 'FIRE', 'EXPLODED', 'POLICE', 'POINTED', 'HATES', 'HANDCUFFS', 'DIE', 'COUGHED', 'ALIVE', 'BLEW', 'CHEERING', 'BLEEDING', 'KEYS', 'HIM', 'WHY', 'ROAD', 'CLIFF', 'STOP', 'SAVED', 'HERO', 'TRUTH', 'FIRST', 'LAST'}
T = os.path.join(R, 'truecrime'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx'); K = lambda v: os.path.join(T, v, 'sfx'); S = P('sfx')
S1, S2, W8, V9, X = K('v1_collins'), K('v2_magasin'), K('v8_wuornos'), K('v9_spray'), K('v10_akhtar'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); H1, H3, H5, H6, H8 = H('v1_coeur'), H('v3_remplacant'), H('v5_berceau'), H('v6_cantine'), H('v8_arrestation')
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S1, 'moteur', 0.0, -23, 2.1, 0.5), (S1, 'moteur', 2.10, -17, 1.75, 1.7), (S1, 'pneus', 3.45, -15, .50, 0.95), (S, 'crash', 3.90, -5, 1.30, 0), (W8, 'accident', 4.25, -11, .8, 1.0), (S, 'crash', 4.95, -9, 1.1, 5.25), (S2, 'fenetre', 5.02, -15, .6, 1.2), (S1, 'boom', 4.98, -13, 1.0, 0),
       (V9, 'acouphene', 6.9, -27, 1.5, 0.5), (S, 'essence', 8.40, -19, 1.7, 1.0), (H5, 'feu', 10.20, -19, 1.5, 1.0), (S1, 'boom', 10.40, -18, .9, 0), (S2, 'fenetre', 12.02, -8, .8, 1.2), (S, 'crash', 12.05, -18, .5, 5.3), (H3, 'pas', 12.9, -22, 1.0, 0.1), (H3, 'pas', 14.0, -22, 1.3, 0.1), (C2, 'coeur', 16.1, -19, 1.2, 0), (H5, 'feu', 17.4, -25, .9, 4.0), (S1, 'boom', 18.33, -17, 1.0, 0),
       (S1, 'whoosh', 19.80, -20, .5, 0), (H8, 'frappe_a', 20.93, -12, .33, 0.46), (S, 'essence', 21.75, -23, 1.1, 4.0), (C2, 'coeur', 22.9, -19, .8, 0), (H5, 'feu', 23.53, -15, .9, 6.0), (C2, 'riser', 24.40, -18, 1.15, 0.7), (X, 'explosion', 25.56, -3, 2.0, 0),
       (H1, 'sirene', 26.19, -19, 1.0, 2.6), (S1, 'whoosh', 27.14, -22, .5, 0), (H3, 'menottes', 31.35, -12, .7, 0.28), (S1, 'whoosh', 32.60, -23, .4, 0), (H5, 'feu', 34.5, -24, 1.1, 3.0), (V9, 'tousse', 36.84, -10, .5, 0.42), (S1, 'boom', 37.40, -14, 1.2, 0), (H3, 'pas', 37.55, -19, 1.3, 0.1), (H3, 'pas', 38.85, -21, 1.0, 0.3),
       (S1, 'whoosh', 40.60, -23, .5, 0), (X, 'explosion', 42.20, -11, .55, 0), (H3, 'menottes', 42.95, -13, .7, 0.28), (S, 'acclame', 43.72, -14, 1.6, 0.75), (S1, 'boom', 45.25, -17, 1.0, 0), (S1, 'cles', 46.88, -13, .9, 1.6), (S1, 'boom', 48.30, -15, .9, 0), (S1, 'moteur', 49.20, -17, .8, 2.2), (S, 'crash', 49.99, -9, .35, 0), (H8, 'sac_b', 50.25, -17, .45, 2.35),
       (S1, 'whoosh', 52.70, -22, .5, 0), (H5, 'feu', 52.8, -25, 1.1, 2.0), (S1, 'whoosh', 54.00, -18, .7, 0), (C2, 'riser', 54.60, -18, 1.12, 0.7), (S1, 'boom', 55.72, -8, 1.6, 0), (H5, 'effondre', 55.85, -17, 1.1, 0.2), (S1, 'moteur', 57.5, -24, 1.4, 0.8), (S1, 'moteur', 58.95, -19, 1.3, 1.8), (S1, 'pneus', 60.20, -17, .5, 0.95),
       (S, 'acclame', 62.05, -16, 1.9, 0.75), (C2, 'coeur', 64.1, -20, 1.1, 0), (S1, 'boom', 65.22, -14, 1.0, 0), (H5, 'feu', 65.3, -27, 1.3, 5.0), (H3, 'pas', 66.62, -18, 1.0, 0.1), (S1, 'boom', 67.80, -16, .8, 0)]
def lire(f, a, d):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    x = lire(f, a, d); n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('feu', 'moteur', 'essence', 'acclame', 'sirene', 'acouphene'); f = os.path.join(dos, nom + '.mp3'); vol = min(80, 10 ** ((vol - niveau(f, ds, dm)) / 20)); ins += ['-i', f]; fin = min(0.3, dm / 2)
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=%.2f,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.2 if long and t else 0.01, dm - fin, fin, vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', SORTIE], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur un visage ni sur un geste important
ZONES = [(6.57, 8.57, 290), (12.73, 15.42, 260), (17.39, 19.68, 300), (35.74, 36.62, 270), (40.63, 42.74, 260), (43.75, 45.25, 270), (45.25, 46.25, 250), (46.25, 46.90, -880), (46.90, 48.30, 230), (57.50, 58.30, 300), (65.22, 67.80, 320), (67.80, 69.00, 170)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', SORTIE, FIN)
