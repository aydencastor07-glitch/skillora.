#!/usr/bin/env python3
"""Histozy v10 « Le plafond » : voix anglaises (réglage DOUX), plans 3D (truecrime/moteur/plafond.html), sous-titres blancs de 1 à 3 mots sans fond, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 (assembler.py) ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, re, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX_DOUCE, FX_AVANT, FX_CLE, MASTER
MASTER = MASTER.replace('volume=1.2dB', 'volume=2.8dB')   # VOIX_DOUCE a moins d'aigus : un peu plus fort au total pour rester clair sur un téléphone
SORTIE = P('histozy_v10.mp4')
NARR = json.load(open(P('audio', 'mots.json'))); FIN = min(round(NARR[-1][2] + 0.08, 2), 65.76)
T = os.path.join(R, 'truecrime'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx'); K = lambda v: os.path.join(T, v, 'sfx'); S = P('sfx')
S1, S2, S3 = K('v1_collins'), K('v2_magasin'), K('v11_simpson'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); H3, H4, H5, H7, H9 = H('v3_remplacant'), H('v4_serrurier'), H('v5_berceau'), H('v7_gymnase'), H('v9_bus')
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S1, 'cles', 0.0, -20, .5, 1.75), (S3, 'verrou', 0.0, -9, .8, 0.47), (H7, 'coups', 1.75, -19, 1.1, 0.35), (H7, 'coups', 3.05, -18, 1.1, 0.35), (H5, 'coups', 4.22, -14, .5, 0.15), (H7, 'coups', 4.95, -15, .8, 0.6), (H3, 'course', 6.62, -23, 1.2, 1.1), (S1, 'whoosh', 7.0, -24, .5, 0), (S, 'grince', 8.45, -18, 1.6, 0.15), (C2, 'craque', 9.30, -18, .3, 0), (S1, 'boom', 9.85, -13, 1.0, 0),
       (S1, 'whoosh', 10.68, -21, .5, 0), (H3, 'classe', 10.90, -31, 4.8, 1.0), (C2, 'craque', 12.15, -24, .3, 0), (S1, 'whoosh', 15.58, -18, .6, 0), (S, 'grince', 15.95, -15, 2.0, 0.2), (C2, 'craque', 16.55, -16, .3, 0), (C2, 'craque', 17.20, -17, .3, 0), (S, 'grince', 17.95, -11, 1.5, 0.2), (S1, 'boom', 18.20, -18, 1.0, 0),
       (S1, 'cles', 19.62, -12, .8, 1.7), (H3, 'course', 20.15, -20, 1.2, 0.8), (S1, 'whoosh', 21.28, -20, .4, 0), (H7, 'coups', 21.48, -21, .8, 0.35), (S3, 'verrou', 21.43, -9, .75, 0.47), (S1, 'whoosh', 22.16, -21, .4, 0), (S3, 'verrou', 22.31, -8, .75, 0.47), (H7, 'coups', 22.75, -20, .6, 0.35), (S1, 'whoosh', 23.20, -20, .4, 0),
       (H3, 'course', 25.95, -18, 1.95, 1.05), (H3, 'course', 27.85, -19, 1.95, 1.05), (C2, 'coeur', 26.70, -23, 2.4, 0), (H3, 'course', 29.70, -18, .55, 1.0), (C2, 'gant', 30.16, -12, .5, 0), (H4, 'draps', 30.20, -19, .5, 0.75), (S, 'grince', 31.10, -19, 1.1, 0.25), (C2, 'craque', 32.10, -16, .3, 0), (C2, 'riser', 32.20, -20, 1.35, 1.05), (H3, 'course', 33.55, -18, .95, 1.5),
       (S1, 'impact', 34.62, -19, .5, 0), (S2, 'porte_claque', 35.05, -6, 1.0, 0), (S1, 'boom', 35.34, -17, .8, 0), (S, 'cloche', 36.08, -19, .58, 0), (S, 'cloche', 36.64, -11, .65, 0), (S, 'grince', 37.25, -16, 1.5, 0.15), (H5, 'effondre', 38.15, -18, 1.3, 0.2), (S1, 'crash_mur', 39.30, -4, 1.65, 0.2), (S1, 'boom', 39.42, -9, 1.4, 0), (H5, 'effondre', 39.55, -11, 1.35, 0.2),
       (S1, 'whoosh', 40.85, -23, .5, 0), (H9, 'acclame', 41.95, -25, 1.6, 0.75), (H7, 'foule', 43.10, -18, 3.45, 1.5), (H4, 'draps', 45.05, -21, .5, 0.75), (S1, 'whoosh', 46.48, -20, .4, 0), (H3, 'pas', 46.75, -25, 1.0, 0.1), (S1, 'boom', 49.82, -15, 1.0, 0), (C2, 'coeur', 51.15, -22, 1.4, 0), (S1, 'whoosh', 52.60, -23, .4, 0), (H5, 'porte', 52.98, -8, .9, 0), (S1, 'boom', 53.28, -18, .8, 0),
       (S1, 'whoosh', 56.25, -21, .5, 0), (H3, 'pas', 56.60, -28, 1.0, 0.1), (S1, 'whoosh', 58.70, -20, .5, 0), (H4, 'flashs', 58.95, -17, .5, 0), (H4, 'flashs', 59.55, -19, 1.3, 1.95), (S2, 'foule', 58.95, -30, 3.7, 2.0), (C2, 'coeur', 62.85, -20, 2.4, 0), (S1, 'whoosh', 63.75, -25, .4, 0), (S1, 'boom', 64.60, -15, 1.1, 0)]
LONGS = ('foule', 'acclame', 'classe', 'course', 'grince', 'riser')
def lire(f, a, d):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    x = lire(f, a, d); n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX_DOUCE + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in LONGS; f = os.path.join(dos, nom + '.mp3'); vol = min(80, 10 ** ((vol - niveau(f, ds, dm)) / 20)); ins += ['-i', f]; fin = min(0.3, dm / 2)
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=%.2f,volume=%.3f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.12 if long and t else 0.008, dm - fin, fin, vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', SORTIE], check=True)
# sous-titres : groupes de 1 à 3 mots (jamais à cheval sur une ponctuation, une pause ou deux personnages)
def groupes():
    G, c = [], []
    for i, (m, a, b) in enumerate(NARR):
        m = m.replace('"', ''); c.append([m, a, b]); s = NARR[i + 1] if i + 1 < len(NARR) else None; n = ' '.join(x[0] for x in c)
        if s is None or len(c) >= 3 or re.search(r'[.,!?…]$', m) or s[1] - b > 0.16 or len(n) + 1 + len(s[0]) > 16: G.append([n, c[0][1], b]); c = []
    for k, g in enumerate(G): g[2] = min(g[2] + 0.35, G[k + 1][1]) if k + 1 < len(G) else g[2] + .3
    return G
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur un visage ni sur un geste important
ZONES = [(0.0, 1.05, 260), (49.0, 50.74, -860), (50.74, 51.45, 270)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b - 0.001, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))):
        G = groupes(); print(' | '.join(g[0] for g in G)); im = ST.image_mot; ST.image_mot = lambda m, t, y, c: im(m, t, y, c, 78); ST.paquets = lambda m, *a: [[x] for x in m]; ST.rendre(G, FIN, P('tmp', 'st.mov'), 'mot', y=0.68)
    mixage(); print('OK', SORTIE, FIN)
