#!/usr/bin/env python3
"""Corps humain v2 « L'étouffement » : voix anglaise, plans 3D (truecrime/moteur/etouffement.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendre.sh 0 609 & rendre.sh 609 1122 -> tmp/m ; montage.py (REPRISE=1 garde les sous-titres)"""
import glob, json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX_DOUCE as VOIX, FX_AVANT, FX_CLE, MASTER; MASTER = MASTER.replace('volume=1.2dB', 'volume=2.6dB')
SORTIE = P('corps_v2_etouffement.mp4')
MOTS = json.load(open(P('audio', 'mots.json'))); MOTS = MOTS.get('mots', MOTS) if isinstance(MOTS, dict) else MOTS; FIN = round(MOTS[-1][2] + 0.14, 2)
CLES = {'CHOKING', 'ALONE', 'SCREAM', 'SOUND', 'INSIDE', 'BLOCKING', 'AIR', 'VOICE', 'COUGH', 'BRAIN', 'MINUTES', '999', 'SPEAKER', 'WAIT', 'FIST', 'BUTTON', 'THRUST', 'IN', 'UP', 'STUCK', 'CHAIR', 'STOMACH', 'TRAPPED', 'AGAIN', 'OUT', 'BREATHE', 'A&E', 'NOBODY', 'SAVED'}
T = os.path.join(R, 'truecrime'); K = lambda v: os.path.join(T, v, 'sfx'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx'); S = P('sfx'); V1 = os.path.join(ICI, '..', 'v1_couteau', 'sfx'); V9 = K('v9_spray'); H7 = H('v1_coeur')
S1, S2, C2, H1, H3, H4, V7, V11, V6 = K('v1_collins'), K('v2_magasin'), os.path.join(R, 'clipping', 'ep2', 'sfx'), H('v1_coeur'), H('v3_remplacant'), H('v4_serrurier'), K('v7_boone'), K('v11_simpson'), K('v6_pead')
W = lambda t, n=-21: (S1, 'whoosh', round(t - 0.18, 2), n, .55, 0)
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S, 'chaise', 0.0, -12, .55, 0.5), (S, 'etouffe', 0.10, -9, 1.5, 0.62), (S1, 'boom', 0.0, -15, .9, 0), (V1, 'faux', 1.70, -15, .45, 0), (S, 'etouffe', 2.62, -13, .45, 1.72), (S, 'etouffe', 3.10, -9, .95, 2.4), (C2, 'riser', 3.55, -18, .87, 1.3),
       (S1, 'boom', 4.40, -14, .8, 0), (C2, 'xray', 4.45, -16, 1.0, 0.25), (V1, 'juste', 5.46, -19, .4, 0), (V1, 'faux', 6.02, -15, .45, 0), W(6.85, -18), (S1, 'boom', 6.88, -16, .7, 0), (V1, 'faux', 7.06, -17, .4, 0), (V1, 'faux', 7.76, -16, .45, 0), W(8.50, -20),
       (V9, 'tousse', 9.56, -8, .95, 0.58), (V9, 'tousse', 10.72, -11, .5, 2.05), (V1, 'juste', 9.60, -20, .4, 0), (C2, 'xray', 9.92, -20, .9, 0.25), W(11.28, -22), (V1, 'coeur', 11.42, -14, .75, 0.15), (V1, 'faux', 12.14, -17, .4, 0), (V1, 'coeur', 12.20, -13, 1.3, 0.95),
       W(13.62), (V1, 'clavier999', 13.83, -16, .12, 0.1), (V1, 'clavier999', 13.99, -16, .12, 0.1), (V1, 'clavier999', 14.15, -16, .12, 0.1), (V1, 'clavier999', 14.41, -16, .12, 0.1), W(14.80, -21), (V1, 'juste', 15.06, -16, .45, 0), W(16.62),
       (V11, 'drap', 16.95, -19, .4, 0), (V1, 'juste', 17.50, -19, .4, 0), (V11, 'drap', 18.98, -18, .4, 0), (C2, 'xray', 19.58, -19, .5, 0.25), (S, 'choc', 20.00, -11, .5, 0.18), (V1, 'juste', 19.92, -19, .4, 0), (S, 'choc', 20.74, -9, .5, 0.18), (S, 'etouffe', 20.95, -14, .6, 2.55),
       W(21.58), (V1, 'faux', 21.66, -17, .4, 0), (S, 'chaise', 22.48, -7, 1.0, 0.3), (V11, 'drap', 23.45, -19, .4, 0), (C2, 'riser', 24.55, -18, .97, 1.3), (S, 'choc', 25.34, -4, .8, 0.0), (S1, 'boom', 25.52, -11, .9, 0), (C2, 'xray', 26.15, -17, 1.0, 0.25),
       W(27.34, -17), (C2, 'riser', 27.40, -16, 1.2, 1.1), (S, 'choc', 28.48, -5, .7, 0.0), (S1, 'boom', 28.66, -13, .6, 0), (S, 'choc', 29.42, -3, .7, 0.0), (S1, 'boom', 29.60, -10, .9, 0), (S, 'saute', 30.04, -5, .9, 0.0), (V1, 'juste', 30.14, -15, .45, 0),
       (S, 'respire', 30.84, -9, .7, 0.28), (V1, 'juste', 30.96, -19, .4, 0), W(31.74), (H3, 'pas', 31.85, -17, 1.6, 0.22), (V1, 'juste', 32.34, -18, .4, 0), W(33.50, -20), (V11, 'drap', 34.62, -19, .4, 0), (V1, 'juste', 35.20, -16, .45, 0), (S1, 'boom', 35.22, -18, .8, 0)]
def lire(f, a, d):
    return np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16) / 32768
def niveau(f, a, d):                                                                         # niveau réel du morceau utilisé (50 ms les plus forts)
    x = lire(f, a, d); n = len(x) // 800; r = np.sqrt((x[:n * 800].reshape(n, 800) ** 2).mean(1) + 1e-12); return 20 * np.log10(np.percentile(r, 90))
def assembler():
    M = sorted(glob.glob(P('tmp', 'm', '[0-9]*[0-9].mp4'))); open(P('tmp', 'liste.txt'), 'w').write(''.join("file '%s'\n" % m for m in M))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('tmp', 'liste.txt'), '-c', 'copy', P('anim3d.mp4')], check=True)
def mixage():
    ins = ['-i', P('anim3d.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.mp3')]
    fc = ["[0:v][1:v]overlay=x=0:y='%s':format=auto,format=yuv420p[v]" % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,' + VOIX + ',apad,atrim=0:%.2f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, ds) in enumerate(SFX, start=3):
        long = nom in ('civiere', 'sirene'); f = os.path.join(dos, nom + '.mp3'); vol = min(80, 10 ** ((vol - niveau(f, ds, dm)) / 20)); ins += ['-i', f]; fin = min(0.3, dm / 3)
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=%.2f,afade=t=out:st=%.2f:d=%.2f,volume=%.2f,adelay=%d:all=1[s%d]' % (k, ds, ds + dm, 0.15 if long else 0.005, dm - fin, fin, vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0,alimiter=limit=0.8:level=disabled,%s[fx]' % (''.join(sx), len(sx), FX_AVANT), '[fx][cle]%s[fxd]' % FX_CLE, '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.2f,afade=t=out:st=%.2f:d=0.05,%s[a]' % (FIN, FIN - 0.05, MASTER)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-r', '30', '-c:v', 'libx264', '-crf', '19', '-maxrate', '11M', '-bufsize', '22M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-t', '%.2f' % FIN, '-movflags', '+faststart', SORTIE], check=True)
# décalage vertical des sous-titres (pixels) selon le plan : jamais sur un visage ni sur un geste important
ZONES = [(12.0, 13.6, 90), (17.42, 18.62, 185)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre(MOTS, FIN, P('tmp', 'st.mov'), 'mot', y=0.78, cles=CLES)
    if 'st' not in sys.argv: assembler(); mixage(); print('OK', SORTIE, FIN)
