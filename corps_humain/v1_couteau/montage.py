#!/usr/bin/env python3
"""Corps humain v1 « Le couteau » : voix anglaise, plans 3D (truecrime/moteur/couteau.html), sous-titres mot par mot, bruitages ElevenLabs, pas de musique.
usage : rendre.sh 0 522 & rendre.sh 522 1044 -> tmp/m ; montage.py (REPRISE=1 garde les sous-titres)"""
import glob, json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a); R = os.path.join(ICI, '..', '..')
sys.path[:0] = [os.path.join(R, 'histozy'), os.path.join(R, 'voiture', 'tools')]
import soustitres_pro as ST; ST.LIVRES = False
from voix_claire import VOIX, FX_AVANT, FX_CLE, MASTER; MASTER = MASTER.replace('volume=1.2dB', 'volume=2.6dB')
SORTIE = P('corps_v1_couteau.mp4')
MOTS = json.load(open(P('audio', 'mots.json'))); MOTS = MOTS.get('mots', MOTS) if isinstance(MOTS, dict) else MOTS; FIN = round(MOTS[-1][2] + 0.14, 2)
CLES = {'STABBED', "DON'T", 'PULL', 'RIP', 'KILL', 'INSIDE', 'BLOOD', 'VESSEL', 'PLUG', 'GONE', 'FILLS', 'MOVES', 'CUT', '999', 'PRESS', 'NEVER', 'EITHER', 'SIDE', 'LOCK', 'PARAMEDICS', 'SURGEON', 'KILLED', 'ALIVE'}
T = os.path.join(R, 'truecrime'); K = lambda v: os.path.join(T, v, 'sfx'); H = lambda v: os.path.join(R, 'histozy', v, 'sfx'); S = P('sfx')
S1, S2, C2, H1, H3, H4, V7, V11, V6 = K('v1_collins'), K('v2_magasin'), os.path.join(R, 'clipping', 'ep2', 'sfx'), H('v1_coeur'), H('v3_remplacant'), H('v4_serrurier'), K('v7_boone'), K('v11_simpson'), K('v6_pead')
W = lambda t, n=-21: (S1, 'whoosh', round(t - 0.18, 2), n, .55, 0)
# (dossier, son, début, niveau visé en dB, durée, début dans le son) — tous les bruitages viennent d'ElevenLabs
SFX = [(S2, 'lame', 0.0, -9, .7, 0.28), (S1, 'boom', 0.0, -13, 1.0, 0), (S, 'souffle', 0.22, -11, .5, 0.14), W(1.12), (S, 'faux', 1.62, -14, .45, 0),
       W(2.58, -23), (V11, 'drap', 3.05, -20, .5, 0), (C2, 'riser', 3.55, -17, 1.10, 1.3), (S, 'souffle', 4.66, -14, .5, 0.14), (S1, 'boom', 5.16, -12, .9, 0),
       (C2, 'xray', 5.95, -14, 1.15, 0.25), W(7.04, -19), (S2, 'lame', 7.58, -11, .7, 0.28), (S, 'coeur', 7.95, -14, .75, 0.15), (S, 'coeur', 8.72, -17, 1.0, 2.1), (S, 'juste', 9.62, -15, .45, 0),
       (V11, 'drap', 10.30, -19, .4, 0), W(10.45, -19), (S, 'bouchon', 11.02, -6, 1.0, 0.55), (S, 'remplit', 11.90, -11, 1.45, 0.38), (C2, 'danger', 12.82, -15, .6, 0),
       (V7, 'rembobine', 13.42, -14, .45, 0), (S, 'juste', 14.00, -17, .45, 0), (H3, 'pas', 14.44, -14, 1.9, 0.22), (S, 'coeur', 15.10, -16, 1.15, 0.95), (S2, 'lame', 16.42, -9, .8, 0.28), (S, 'faux', 16.66, -16, .45, 0),
       W(17.64), (V11, 'drap', 18.05, -18, .5, 0), (S, 'clavier999', 19.06, -17, .12, 0.1), (S, 'clavier999', 19.38, -17, .12, 0.1), (S, 'clavier999', 19.70, -17, .12, 0.1), (V6, 'moniteur', 19.95, -22, .19, 1.0),
       W(20.14), (S, 'coeur', 20.50, -17, .5, 0.15), (S1, 'boom', 21.02, -15, .6, 0), (S, 'juste', 21.10, -15, .45, 0), W(21.70), (S, 'faux', 22.30, -13, .45, 0), W(22.86, -23), (S, 'juste', 23.40, -15, .45, 0),
       (H4, 'draps', 23.90, -17, 1.0, 0.85), (V11, 'drap', 24.35, -18, .4, 0), (V11, 'drap', 24.88, -18, .4, 0), (V11, 'verrou', 25.28, -10, .5, 0.82),
       (S, 'civiere', 26.40, -13, 1.36, 0.0), (H1, 'sirene', 26.40, -24, 1.36, 2.6), (V6, 'moniteur', 27.84, -24, .13, 1.0), (V6, 'moniteur', 28.50, -24, .13, 1.0), (S2, 'lame', 28.74, -15, .7, 0.28), (V6, 'moniteur', 29.16, -24, .13, 1.0), (S, 'juste', 29.48, -16, .45, 0), (V6, 'moniteur', 29.82, -24, .13, 1.0),
       W(30.56, -22), (S, 'plateau', 31.22, -7, 1.0, 0.61), (S, 'coeur', 32.10, -12, 1.4, 0.15), (S, 'juste', 32.78, -16, .45, 0), W(33.56, -22), (S1, 'boom', 33.58, -18, .9, 0)]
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
ZONES = [(0, 0.42, -330), (0.42, 1.12, -640), (18.40, 20.14, 105), (26.40, 27.76, -290), (32.10, 33.56, 70), (33.56, 40, -340)]
DEC = '0'
for a, b, y in ZONES[::-1]: DEC = 'if(between(t\\,%.2f\\,%.2f)\\,%d\\,%s)' % (a, b, y, DEC)
if __name__ == '__main__':
    os.makedirs(P('tmp'), exist_ok=True)
    if not (os.environ.get('REPRISE') and os.path.exists(P('tmp', 'st.mov'))): ST.rendre(MOTS, FIN, P('tmp', 'st.mov'), 'mot', y=0.78, cles=CLES)
    if 'st' not in sys.argv: assembler(); mixage(); print('OK', SORTIE, FIN)
