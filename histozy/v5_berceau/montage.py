#!/usr/bin/env python3
"""Histozy v5 « le berceau » : voix anglaises, plans 3D (truecrime/moteur/berceau.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendu 3D par morceaux -> anim3d.mp4 ; montage.py (REPRISE=1 garde les sous-titres)"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path.insert(0, os.path.join(R, 'voiture', 'tools'))
import soustitres_pro as ST
NARR = json.load(open(P('audio', 'mots.json'))); FIN = round(NARR[-1][2] + 0.10, 2)
CLES = {'FIRE', 'SCREAM', "BABY'S", 'UPSTAIRS', 'CHARGED', 'COT', 'NO', 'BABY', 'MILLION', 'POUNDS', 'LIED', 'MONEY', 'LIFE', 'BANGED', 'WALL', 'HELP', 'NEIGHBOUR', 'EIGHTY', 'NOBODY', 'CEILING', 'BAG', 'HIM', 'THREW', 'FLAMES', 'BACK', 'COLLAPSED', 'ASHES', 'SAME'}
S = P('sfx'); T = os.path.join(R, 'truecrime'); S1 = os.path.join(T, 'v1_collins', 'sfx'); C2 = os.path.join(R, 'clipping', 'ep2', 'sfx'); V6 = os.path.join(T, 'v6_pead', 'sfx'); H2 = os.path.join(R, 'histozy', 'v2_parachute', 'sfx'); H4 = os.path.join(R, 'histozy', 'v4_serrurier', 'sfx')
# (dossier, son, début, niveau visé en dB (crête RMS), durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S, 'feu', 0.0, -23, 11.9, 0.0), (S, 'feu', 11.7, -27, 1.4, 4.0), (S, 'feu', 13.0, -24, 1.0, 2.0), (S, 'feu', 15.5, -26, 8.0, 0.5), (S, 'feu', 23.3, -23, 11.9, 0.1), (S, 'feu', 35.0, -25, 4.0, 3.0),
       (S, 'lance', 0.0, -22, 2.35, 0.3), (V6, 'sirene', 0.0, -30, 2.3, 0.9), (S1, 'whoosh', 1.62, -22, .5, 0), (S1, 'boom', 5.16, -20, .8, 0), (H2, 'course', 5.18, -24, 0.9, 0.2), (S, 'escalier', 6.02, -20, 1.0, 0.3), (S, 'porte', 6.98, -17, 1.0, 0.1), (S1, 'whoosh', 7.58, -24, .6, 0),
       (H4, 'draps', 8.55, -21, 0.9, 0.6), (S1, 'boom', 9.52, -20, .9, 0), (C2, 'coeur', 10.0, -22, 1.6, 0), (S, 'zip', 11.68, -18, 0.8, 0.1), (H4, 'billets', 12.2, -22, 0.8, 0.45), (S1, 'whoosh', 12.98, -23, .5, 0), (H4, 'draps', 14.15, -23, 0.9, 0.6),
       (S, 'coups', 17.46, -15, 0.45, 0.2), (S, 'coups', 17.77, -14, 0.45, 0.2), (S, 'coups', 18.07, -13, 0.45, 0.2), (S, 'coups', 18.33, -15, 0.3, 0.2), (S, 'coups', 20.02, -20, 0.4, 0.2), (S, 'coups', 20.34, -20, 0.4, 0.2), (S, 'coups', 21.64, -19, 0.4, 0.2), (S, 'coups', 21.99, -19, 0.4, 0.2), (S, 'coups', 22.34, -19, 0.4, 0.2), (S, 'coups', 22.69, -19, 0.4, 0.2),
       (S, 'lance', 23.24, -27, 1.4, 1.5), (S, 'plafond', 24.80, -16, 1.6, 0.2), (S, 'plafond', 26.17, -26, 0.8, 1.2), (C2, 'coeur', 26.3, -20, 1.6, 0), (S1, 'whoosh', 28.02, -20, .5, 0), (S, 'sacfeu', 28.36, -16, 1.5, 0.92), (S, 'porte', 28.95, -18, 0.8, 0.1), (H2, 'course', 29.05, -22, 0.9, 0.2), (H2, 'course', 29.98, -22, 1.2, 0.5),
       (S, 'effondre', 31.38, -13, 3.0, 0.1), (S1, 'boom', 31.60, -17, 1.0, 0), (S1, 'whoosh', 32.7, -25, .5, 0), (H4, 'billets', 36.1, -25, 0.9, 0.45), (S1, 'boom', 38.04, -22, .7, 0)]
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    import numpy as np
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768; n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ['[0:v]tpad=stop_mode=clone:stop_duration=1[b];[b][1:v]overlay=x=0:y=%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,loudnorm=I=-15:TP=-2,aresample=48000,apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('feu', 'lance'); db = vol - niveau(os.path.join(dos, nom + '.mp3'), ds, dm); vol = min(60, 10 ** (db / 20)); ins += ['-i', os.path.join(dos, nom + '.mp3')]; fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=0.3,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.3 if long and t else 0.02, max(0, dm - 0.3), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.03:ratio=5:attack=8:release=260,volume=0.62[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,loudnorm=I=-14:TP=-2:LRA=11,volume=3dB,alimiter=limit=0.75:level=disabled[a]' % (FIN, FIN - 0.05)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.2f' % FIN, '-movflags', '+faststart', P('histozy_v5.mp4')], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur une bouche, une main qui raconte ou la médaille
ZONES = []
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre([[x[0].replace('"', ''), *x[1:]] for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', P('histozy_v5.mp4'), FIN)
