#!/usr/bin/env python3
"""True crime v10 (Akhtar) : vraies images (reel.py) + 3D (moteur/akhtar.html, rendue en morceaux tmp/m/aXXXXX.mp4, XXXXX = première image) + voix, sous-titres mot par mot, bruitages ElevenLabs. Pas de musique (ajoutée par l'utilisateur).
usage : voix_montage.py ; plans.py ; reel.py ; rendu 3D ; montage.py [son] [st]"""
import glob, json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
from plans import PLANS, D, FIN as F0
FPS = 30; N = int(F0 * FPS); FIN = N / FPS; NARR = json.load(open(P('audio', 'mots.json')))
def nb(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=nb_frames', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
def video():
    M = [(round(a * FPS), P('tmp', 'm', n + '.mp4')) for n, a, d in PLANS if n.startswith('r_')] + [(int(os.path.basename(f)[1:6]), f) for f in glob.glob(P('tmp', 'm', 'a*.mp4'))]; M.sort(); i = 0
    for a, f in M: n = nb(f); assert a == i, (a, i, f); i += n
    assert i == N, (i, N); open(P('tmp', 'liste.txt'), 'w').write(''.join("file '%s'\n" % f for _, f in M)); print('morceaux', len(M), 'images', i)
    ins = sum([['-i', f] for _, f in M], []); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ''.join('[%d:v]setpts=PTS-STARTPTS,format=yuv420p,setsar=1[c%d];' % (k, k) for k in range(len(M))) + ''.join('[c%d]' % k for k in range(len(M))) + 'concat=n=%d:v=1[v]' % len(M), '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)
CLES = {'ROYAL', 'FAMILY', 'KNIVES', 'BEDROOM', 'FLAG', 'PALACE', 'KILL', 'SEVENTY', 'POLICE', 'ILYAS', 'AGAIN', 'START', 'SOLDIERS', 'SCHOOLS', 'SUPERMARKETS', 'PLANE', 'PARLIAMENT', 'FOUR', 'BACK', 'CONFIDENCE', 'FIRE', 'CHURCH', 'FAKE', 'BOMB', 'ICE', 'RINK', 'FILMS', 'EXPLODES', 'WATCHING', 'CCTV', 'GRAB', 'OIL', 'MATCHES', 'TWENTY', 'YEARS', 'PRISON', 'NEVER', 'KILLED', 'TOO', 'MUCH', 'NOT', 'ENOUGH'}
CLES |= {c + p for c in CLES for p in '.,?!'} | {'MUCH...'}
V = lambda n: P('..', n, 'sfx'); S1, S2, S6, S7, S8, S9, S, C2 = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), V('v9_spray'), P('sfx'), P('..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda n, v=.3: (S1, 'whoosh', D[n] - .1, v, .55, 0); b = lambda n, v=.3, d=1.2: (S1, 'boom', D[n] - .05, v, d, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0)
    return [(S, 'aiguise', 0, .4, 5.8, 0), i(0.02, .35), i(2.84, .4), (S1, 'whoosh', 3.55, .3, .5, 0), i(4.1, .3), (S1, 'boom', 1.55, .3, 1.2, 0),
            w('plan', .3), w('palais', .35), i(7.62, .3), (S9, 'rue', D['rue'], .2, 1.3, 0), (S6, 'pas', D['rue'], .7, 1.3, 0), i(D['r_selfie'] + .62, .55), w('r_selfie', .3), (S7, 'bip', D['cam'] + .25, .5, .5, 0), b('cam', .3), w('qui', .3), i(D['qui'] + .55, .35),
            b('r_mug1', .45), i(D['r_mug1'] + .62, .4), (S7, 'bip', 17.12, .35, .3, 0), (S7, 'bip', 17.80, .35, .3, 0), (S7, 'bip', 18.22, .35, .3, 0)] + \
           [(S6, 'pas', D['colis'] + t, .9, .16, 0) for t in (.02, .22, .42, .56, .68, .8, .9)] + [b('visage', .3), i(D['visage'] + 1.3, .35), (S1, 'shutter', D['gardes'], .35, .4, 0), (S1, 'shutter', D['ecole'], .35, .4, 0), (S1, 'shutter', D['superm'], .35, .4, 0),
            (S, 'avion', D['avion'] - .1, .4, 4.0, 5.0), i(D['parl'] + 1.02, .5), w('caserne', .3), (S6, 'pas', D['caserne'], .8, 2.1, 0)] + [(S2, 'lame', D['lames'] + t, .5, .5, 0) for t in (.1, .3, .5, .7)] + \
           [w('demi', .4), (S6, 'pas', D['demi'] + .4, .7, .6, 0), b('r_garde', .3), (C2, 'coeur', D['avoue'], .5, 2.1, 0), (S, 'briquet', D['briquet'] + .1, .8, 2.0, 0), (S, 'evacuation', D['foule'], .35, 1.4, 1.0), i(D['sac'] + .44, .45), (S1, 'boom', D['eglise'] - .05, .35, 1.3, 0),
            (P('..', '..', 'histozy', 'v1_coeur', 'sfx'), 'feu', D['eglise'], .7, 1.35, .5), (P('..', '..', 'histozy', 'v1_coeur', 'sfx'), 'feu', D['glace'], .7, 3.0, 1.0), b('glace', .3), (S7, 'bip', D['filme'] + .05, .3, .3, 0),
            b('mai', .45), (S6, 'pas', D['mai'], .7, 2.0, 0), (P('..', '..', 'histozy', 'v1_coeur', 'sfx'), 'feu', D['centre'] + .5, .8, 1.6, .5), (C2, 'riser', D['centre'] + .9, .22, 1.35, 0), (S, 'explosion', D['explose'] + .28, .9, 2.6, 0), (S1, 'boom', D['explose'] + .28, .5, 1.4, 0),
            (S7, 'bip', D['led'] + .35, .5, .5, 0), (S2, 'glitch', D['pov'], .3, .4, 0), (S7, 'bip', D['pov'] + .3, .3, .3, 0), w('mur', .3), b('oper', .3), (S1, 'sirene', D['police'] - .1, .5, 1.7, .5), (S8, 'menottes', D['police'] + .3, .5, .7, 0), i(D['police'] + .55, .35)] + \
           [(S2, 'lame', D['preuves'] + t, .3, .35, 0) for t in (.2, .34)] + [i(D['preuves'] + .9, .4), i(D['preuves'] + 1.86, .25), (S6, 'cellule', D['cellule'] + .15, .9, 1.4, 0), i(D['cellule'] + .45, .4), i(D['barreaux'] + .52, .45), b('r_fin', .35), i(D['r_fin'] + 1.46, .4), i(D['r_fin'] + 2.38, .4)]
def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
DEC = "'if(between(t,%.3f,%.3f),190,0)'" % (D['visage'], D['gardes'] - .01)   # sous-titre plus bas quand son visage occupe sa place
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav')]; fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); vol = min(60, vol / .4 * 10 ** ((-19 - niveau(f, off, dm)) / 20))   # tous les bruitages au même niveau de départ, puis « volume » les dose
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '2.8'))]
    if 'fx' in sys.argv: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc[1:-1]).replace('asplit[voix][cle]', 'asplit[vv][cle];[vv]anullsink'), '-map', '[fxd]', '-t', str(FIN), P('tmp', 'fx.wav')], check=True); return
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('akhtar_final.mp4')], check=True)
if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    mixage(); print('OK', FIN)
