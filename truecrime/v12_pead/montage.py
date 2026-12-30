#!/usr/bin/env python3
"""True crime v12 (Kevin Pead) : accroche réelle une seule fois (tmp/hook.mp4, sous-titres d'origine gardés) + 3D (moteur/pead2.html → anim3d.mp4) + voix, sous-titres mot par mot après l'accroche, bruitages ElevenLabs. Pas de musique (ajoutée par l'utilisateur).
usage : prep.py ; photos.py ; plans.py ; rendu 3D ; montage.py [son] [st]"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
ST.LIVRES = False
FPS = 30; T3 = 11.50; N = 1948; FIN = N / FPS; NARR = json.load(open(P('audio', 'mots.json')))
D = {n: T3 + a for n, a, d in json.load(open(P('..', 'moteur', 'pead2_plans.json')))}
def video():
    n0 = round(T3 * FPS); n3 = N - n0
    fc = [f"[0:v]fps={FPS},scale=1090:1938:flags=lanczos,crop=1080:1920,tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n0},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[h]", f"[1:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n3},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[a]", '[h][a]concat=n=2:v=1[v]']
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'hook.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)
CLES = {c + p for c in ['AMBULANCE', 'HER', 'HIM', 'KEVIN', 'LISA-MARIE', 'CRACK', 'SHOP', 'DOOR', 'HITTING', '35', '15', '23', 'BLOOD', 'HELP', 'BACK', 'AGAIN', 'COVERED', 'WOMAN', '999', 'HIT', 'NEVER', 'WHERE', 'ALONE', 'ALIVE', 'LATE', 'SIX', 'DIES', 'COURT', 'UNDER', 'TABLE', 'THOUSAND', 'DROPS', 'GUILTY', 'LIFE', 'PRISON', 'YEARS', 'CHILDREN', 'MUM', 'ENOUGH'] for p in ['', '.', ',', '?', '!', ':']}
def mots():
    M = [list(x) for x in NARR if x[1] >= T3 - 0.05]; R = []
    for m in M:
        if R and R[-1][0].strip('.,').lower() == 'lisa' and m[0].lower().startswith('marie'): R[-1] = ['Lisa-' + m[0], R[-1][1], m[2]]
        else: R.append(m)
    return R
V = lambda n: P('..', n, 'sfx'); HZ = lambda n: P('..', '..', 'histozy', n, 'sfx'); S1, S2, S6, S7, S8, S11, C2 = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), V('v11_simpson'), P('..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda n, v=.28: (S1, 'whoosh', D[n] - .1, v, .55, 0); b = lambda n, v=.3, d=1.2: (S1, 'boom', D[n] - .05, v, d, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0)
    return [(S1, 'boom', 0.0, .35, 1.2, 0), (S7, 'feutre', 2.98, .5, .8, 0), (C2, 'coeur', 7.6, .30, 3.6, 0), w('ambul'), (S6, 'sirene', D['ambul'], .40, 1.4, 0), i(D['paselle'] + .46, .4), i(D['pourlui'] + .08, .45),
        (S7, 'papier', D['kevin'], .45, .5, 0), i(D['kevin'] + .62, .45), (S7, 'papier', D['lisa'], .45, .5, 0), i(D['lisa'] + .66, .4), (C2, 'coeur', D['crack'], .45, 1.25, 0), i(D['crack'] + .62, .35), (S6, 'magasin', D['magasin'], .35, 1.2, 0), (S6, 'pas', D['chez'], .40, 1.25, .2),
        (S2, 'porte_claque', D['porte'] + .40, .60, .8, 0), b('ombre', .45, 1.5), (S6, 'horloge', D['horl35'], .50, 1.35, 0), (S1, 'porte', D['sort'], .35, .6, .2), (S6, 'pas', D['sort'] + .2, .35, .9, .2), b('mains', .35), i(D['mains'] + .20, .45),
        (S7, 'bip', D['aide'] + .28, .30, .12, 0), (S7, 'bip', D['aide'] + .43, .30, .12, 0), (S7, 'bip', D['aide'] + .58, .30, .12, 0), (S6, 'pas', D['rentre'], .35, .85, .2), (S2, 'porte_claque', D['rentre'] + .90, .50, .8, 0), (S6, 'horloge', D['horl50'], .50, 1.15, .5), (S1, 'porte', D['ressort'], .40, .6, .2), i(D['ressort'] + .42, .35), b('couvert', .50, 1.3),
        w('voisine'), (S7, 'bip', D['appel'] + .10, .32, .12, 0), (S7, 'bip', D['appel'] + .24, .32, .12, 0), (S7, 'bip', D['appel'] + .38, .32, .12, 0), i(D['appel'] + .74, .4), (S6, 'sirene', D['arrive'], .38, 1.3, 1.5), i(D['lui'] + .06, .4),
        w('aveu'), i(D['aveu'] + .62, .35), i(D['encore'] + .05, .45), i(D['encore'] + .74, .5), (C2, 'coeur', D['ou'], .45, 1.9, 0), i(D['ou'] + .92, .3), b('maison', .30, 2.0), i(D['maison'] + 1.60, .3), (C2, 'coeur', D['main'], .55, .95, 0),
        (S2, 'porte_claque', D['police'] + .16, .55, .7, 0), (S6, 'police', D['police'], .30, 1.6, 0), i(D['police'] + 1.0, .4), (S6, 'moniteur', D['hopital'], .45, 1.1, 0), b('plat', .35), i(D['plat'] + .18, .4),
        w('tribunal'), w('jure', .22), i(D['jure'] + .56, .3), (C2, 'riser', D['sous'], .30, 1.1, 0), b('traces', .45, 1.6), i(D['traces'] + 1.2, .35), i(D['coupable'] + .03, .60), (S6, 'cellule', D['cellule'] + .30, .55, 1.1, 1.2), i(D['cellule'] + .60, .4)] + [(S7, 'feutre', D['batons'] + .02, .50, 1.0, 0), i(D['batons'] + .58, .4),
        (S7, 'papier', D['dessin'], .35, .6, 0), b('dessin', .25), i(D['dessin'] + 1.42, .3), (S7, 'papier', D['photos'], .45, .5, 0), i(D['photos'] + .10, .4), i(D['photos'] + 1.20, .4), (C2, 'coeur', D['fin'], .45, .7, 0), i(D['fin'] + .20, .35)]
DEC = '0'; ZONES = []
for a, b_, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b_ - .01, y, DEC)
def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav')]; fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); vol = min(60, vol / .4 * 10 ** ((-19 - niveau(f, off, dm)) / 20))
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=%.2f,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - min(.2, dm / 2)), min(.2, dm / 2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.02, os.environ.get('GAIN', '2.8'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('pead_v12_final.mp4')], check=True)
if __name__ == '__main__':
    if 'mots' in sys.argv: print(' '.join(m[0] for m in mots())); sys.exit()
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre(mots(), FIN, P('tmp', 'st.mov'), 'mot', y=0.70, cles=CLES)
    mixage(); print('OK', FIN)
