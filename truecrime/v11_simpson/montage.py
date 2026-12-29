#!/usr/bin/env python3
"""True crime v11 (Simpson) : crochet miroir (vraies images) + rediffusion (replay.py) + 3D (moteur/simpson.html, morceaux tmp/m/aNN.mp4 → anim3d.mp4) + voix, sous-titres mot par mot, bruitages ElevenLabs. Pas de musique (ajoutée par l'utilisateur).
usage : voix_montage.py ; prep.py ; replay.py ; plans.py ; rendu 3D ; montage.py [son] [st]"""
import glob, json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
W, H, FPS = 1080, 1920, 30
REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); N = int(REP['fin'] * FPS); FIN = N / FPS; TR = REP['fin_crochet']; T3 = 8.90
D = {n: T3 + a for n, a, d in json.load(open(P('..', 'moteur', 'simpson_plans.json')))}

def video():
    """un seul montage image par image : crochet (segments), rediffusion, 3D"""
    fc, n0 = [], 0; seg = REP['crochet']
    for i, (t, s, d) in enumerate(seg):
        fin = round((seg[i + 1][0] if i + 1 < len(seg) else TR) * FPS); n = fin - n0; z = [1.0, 1.08, 1.0, 1.10][i]
        fc.append(f"[0:v]trim=start={s:.3f},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale={int(W*z)//2*2}:{int(H*z)//2*2}:flags=lanczos,crop={W}:{H}:(iw-ow)/2:(ih-oh)*.35,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.04,format=yuv420p,setsar=1[h{i}]"); n0 = fin
    nr = round(T3 * FPS) - n0; fc.append(f"[1:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={nr},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[r]")
    n3 = N - n0 - nr; fc.append(f"[2:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n3},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[a]")
    fc.append(''.join(f'[h{i}]' for i in range(len(seg))) + f'[r][a]concat=n={len(seg)+2}:v=1[v]'); print('images', n0, nr, n3)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'clean.mp4'), '-i', P('tmp', 'replay.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)

CLES = {'MURDERED', 'TORTURED', 'REMORSEFUL', 'MURDER', 'REGRET', 'WOMAN', 'REASON', 'POLICE', 'ANGELA', 'TERRY', 'WHEELCHAIR', 'DRUGS', 'DOOR', 'THREE', 'DAYS', 'BEATS', 'TEETH', 'STABS', '50', 'WORST', 'MIRROR', 'WATCH', 'DIE', 'CHURCH', 'FIRE', 'INSIDE', 'JAIL', 'EVERYTHING', 'ENJOYED', 'WHY', 'SNITCH', 'NOTHING', 'NEVER', 'INFORMANT', 'KILLED', 'TRUE', 'LIFE', 'PRISON', 'OUT', 'ENOUGH', 'NOT'}
CLES |= {c + p for c in CLES for p in '.,?!'}
V = lambda n: P('..', n, 'sfx'); HZ = lambda n: P('..', '..', 'histozy', n, 'sfx'); S1, S2, S6, S7, S8, S, C2 = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), P('sfx'), P('..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda n, v=.3: (S1, 'whoosh', D[n] - .1, v, .55, 0); b = lambda n, v=.3, d=1.2: (S1, 'boom', D[n] - .05, v, d, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0)
    return [(S7, 'rembobine', 6.05, .35, .45, 0), (S7, 'feutre', 6.95, .5, .8, 0), i(7.74, .3), w('regret'), i(9.32, .4), w('raison'), i(11.27, .4), (S, 'clavier', D['verifie'], .45, 1.6, .2),
        b('angela', .35), i(14.52, .45), w('terry'), i(16.0, .45), (S, 'joystick', D['manette'] + .33, .40, .28, 1.2), (S, 'fauteuil', D['manette'] + .45, .25, .75, .2), (S, 'fauteuil', D['roule'], .35, 1.3, .3), (HZ('v1_coeur'), 'portes', D['quitte'], .30, .8, 0), (S, 'fauteuil', D['quitte'] + .25, .25, 1.8, 1.0),
        w('promet'), i(22.23, .45), (S, 'fauteuil', D['suit'], .25, 1.25, 2.0), (S1, 'porte', D['porte'] + .32, .35, .6, .2), (S, 'verrou', D['porte'] + .47, .55, .7, .55), b('garde', .4), i(D['jours'], .30), i(D['jours'] + .46, .35), i(D['jours'] + .92, .40),
        (S7, 'batte', D['frappe'] + .17, .35, .45, .55), (S7, 'batte', D['frappe'] + .57, .4, .45, .55), (S, 'pinces', D['dents'] + .62, .55, .9, .3)] + [(S2, 'lame', D['poignarde'] + .15 + .30 * k, .24 + .02 * k, .32, .25) for k in range(8)] + [i(32.25, .45),
        (C2, 'riser', D['pire'], .25, 1.05, 0), (S, 'drap', D['miroir'] + .05, .45, 1.0, 0), i(D['miroir'] + .55, .35), (C2, 'coeur', D['regarde'], .55, 2.0, 0), b('regarde', .25),
        (S, 'feu', D['eglise'], .40, 1.6, 0), b('eglise', .30), (S, 'feu', D['poubelle'], .55, 1.15, 2.0), (S, 'vapeur', D['dedans'], .40, 1.8, 0), i(41.92, .5),
        (S6, 'pas', D['prison'], .40, 1.7, .2), w('deja'), i(D['deja'] + .55, .35), (S8, 'magneto', D['raconte'], .35, 1.7, 0), b('aime', .30), i(48.36, .35),
        w('pourquoi'), (S7, 'feutre', D['pourquoi'] + .72, .45, .7, 0), (S1, 'shutter', D['balance'], .35, .4, 0), i(D['balance'] + 1.05, .45), (S, 'tiroir', D['cherche'], .45, 1.35, .1), (S, 'erreur', D['rien'] + .02, .40, .6, 0),
        w('jamais', .25), i(D['jamais'] + .92, .3), b('faux', .30), (S, 'miroir', D['faux'] + 1.30, .55, .9, .1), (S6, 'marteau', D['perpete'] + .30, .60, .9, 0), (S6, 'cellule', D['dehors'] + .26, .50, 1.2, 1.2), (C2, 'coeur', D['fin'], .5, 1.3, 0), b('fin', .30)]
DEC = '0'   # décalage des sous-titres (px) quand un visage occupe leur place
ZONES = [(0, TR, -660), (D['quitte'], D['promet'], 290), (D['regarde'], D['eglise'], 70), (D['pourquoi'], 50.28, 190), (50.28, D['balance'], -75)]
for a, b_, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b_ - .01, y, DEC)

def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav')]; fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); vol = min(60, vol / .4 * 10 ** ((-19 - niveau(f, off, dm)) / 20))   # tous les bruitages au même niveau de départ, puis « volume » les dose
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '2.8'))]
    if 'fx' in sys.argv: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc[1:-1]).replace('asplit[voix][cle]', 'asplit[vv][cle];[vv]anullsink'), '-map', '[fxd]', '-t', str(FIN), P('tmp', 'fx.wav')], check=True); return
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('simpson_final.mp4')], check=True)
if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    mixage(); print('OK', FIN)
