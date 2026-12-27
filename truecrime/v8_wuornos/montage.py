#!/usr/bin/env python3
"""True crime v8 (Aileen Wuornos) : vraie vidéo en miroir avec les vraies voix -> son coupé, la vidéo repasse avec cercle / flèche / zoom -> 3D (moteur/wuornos.html).
Sous-titres mot par mot, bruitages ElevenLabs, pas de musique (ajoutée par l'utilisateur).
usage : voix_montage.py ; prep.py ; replay.py ; plans.py ; (rendu 3D -> anim3d.mp4) ; montage.py"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
from plans import P3D
W, H, FPS = 1080, 1920, 30
REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); FIN = REP['fin']; N = int(FIN * FPS); FIN = N / FPS
ACC = float(os.environ.get('ACC', '1.29')); T3 = P3D[0][1]; TR = REP['fin_crochet']

def video():
    """un seul montage image par image : crochet (segments), rediffusion, 3D"""
    fc, n0 = [], 0; seg = REP['crochet']
    for i, (t, s, d) in enumerate(seg):
        fin = round((seg[i + 1][0] if i + 1 < len(seg) else TR) * FPS); n = fin - n0; z = [1.0, 1.08, 1.0][i]
        fc.append(f"[0:v]trim=start={s:.3f},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale={int(W*z)//2*2}:{int(H*z)//2*2}:flags=lanczos,crop={W}:{H}:(iw-ow)/2:(ih-oh)*.35,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.04,format=yuv420p,setsar=1[h{i}]"); n0 = fin
    nr = round(T3 * FPS) - n0; fc.append(f"[1:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={nr},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[r]")
    n3 = N - n0 - nr; fc.append(f"[2:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n3},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[a]")
    fc.append(''.join(f'[h{i}]' for i in range(len(seg))) + f'[r][a]concat=n={len(seg)+2}:v=1[v]'); print('images', n0, nr, n3)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'clean.mp4'), '-i', P('tmp', 'replay.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)

CLES = {'KILLED', 'KILL', 'SEVEN', 'MEN', 'COPS', 'KILLING', 'WOMAN', 'POLICE', 'NEVER', 'PROVEN', 'CONFESS', 'TRUE', 'AILEEN', 'WUORNOS', 'FLORIDA', 'RICHARD', 'MALLORY', 'WOODS', 'SHOT', 'ANOTHER', 'CRASH', 'WOMEN', 'MISSING', 'HANDLE', 'PALM', 'PRINT', 'ARREST', 'CONFESSION', 'TYRIA', 'GIRLFRIEND', 'PHONE', 'RECORD', 'COMING', 'JAIL', 'CONFESSES', 'SELF-DEFENCE', 'GUILTY', 'LOCKED', 'ATTACKING', '2002', 'EXECUTED', 'CONFESSED', 'PROTECT', 'HELPING'}
CLES |= {c + p for c in CLES for p in '.,?!'}
S1, S2, S6, S7, C2, H3, S8 = P('..', 'v1_collins', 'sfx'), P('..', 'v2_magasin', 'sfx'), P('..', 'v6_pead', 'sfx'), P('..', 'v7_boone', 'sfx'), P('..', '..', 'clipping', 'ep2', 'sfx'), P('..', '..', 'histozy', 'v3_remplacant', 'sfx'), P('sfx')
D = dict(P3D)
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    L = [(S7, 'rembobine', 8.20, .7, .45, 0), (S7, 'feutre', 8.66, 1.0, .8, 0), (S1, 'impact', 9.28, .4, .8, 0),
         (S8, 'sirene', D['laisse'], .55, 1.3, .9), (S1, 'boom', D['laisse'], .45, 1.2, 0), (S1, 'whoosh', D['faux'] - .1, .3, .5, 0), (S1, 'impact', D['faux'] + .74, .5, .9, 0), (S1, 'shutter', D['faux'] + .74, .3, .4, 0),
         (S8, 'magneto', 13.58, 6, 1.6, 0), (S1, 'boom', D['vrai'] - .15, .22, .9, 0), (S1, 'whoosh', D['aileen'] - .12, .35, .6, 0), (S1, 'impact', 16.78, .5, .8, 0),
         (S1, 'passage', D['floride'] - .3, .5, 1.8, .6), (S1, 'impact', D['floride'] + .06, .5, .8, 0), (S1, 'impact', D['floride'] + .78, .35, .7, 0), (S8, 'voiture_arret', 19.75, 5, 1.3, 1.4), (S1, 'portiere', 20.85, .35, 1.0, .45),
         (S1, 'boom', D['bois'], .6, 1.3, 0), (S6, 'pas', D['bois'] + .1, .25, 1.0, .2), (S8, 'coup_feu', D['douille'] - .02, 9, 1.2, 0), (S1, 'whoosh', D['autre1'] - .1, .4, .6, 0), (S1, 'moteur', D['autre1'], .3, 1.7, 1.5), (S1, 'whoosh', D['autre2'] - .1, .4, .6, 0)]
    L += [(S1, 'shutter', D['sept'] + .10 + i * .115, .28, .3, 0) for i in range(7)] + [(S1, 'impact', D['sept'] + .85, .5, .8, 0)]
    L += [(S8, 'accident', D['crash'] + .52 - ACC, .8, ACC + 1.3, 0), (S6, 'pas', D['marchent'] + .05, .25, 1.2, .2), (S1, 'whoosh', D['proprio'] - .1, .3, .6, 0), (S1, 'cles', 30.25, 1.0, .8, 1.55),
          (S8, 'pinceau', D['poignee'], 14, 1.15, 0), (S1, 'boom', D['paume'], .4, 1.0, 0), (S7, 'bip', D['paume'] + .1, 1.6, .6, .54), (S1, 'impact', 33.15, .32, .9, 0),
          (S8, 'bar', D['bar'] - .55, .7, 1.5, .2), (S8, 'menottes', 34.95, .5, .75, .2), (S1, 'boom', D['veulent'] - .02, .16, 1.0, 0), (H3, 'coups', D['autrefemme'] - .45, 1.0, 1.2, .5), (S1, 'porte', D['autrefemme'] + .45, .35, 1.1, .3), (S1, 'impact', 38.33, .5, .8, 0), (S1, 'whoosh', D['ensemble'] - .1, .3, .6, 0),
          (S8, 'telephone', 40.05, 2.2, 1.6, 0), (S8, 'magneto', D['enregistre'], 6, 1.7, 0), (S1, 'boom', D['tyriadit'], .35, 1.2, 0), (C2, 'coeur', 43.6, .6, 2.0, 0), (S1, 'whoosh', D['aileendit'] - .1, .3, .6, 0), (C2, 'riser', 48.0, .25, 1.0, 0),
          (H3, 'stylo', D['avoue'] + .1, 1.6, 1.4, .25), (S1, 'boom', D['proces'], .4, 1.2, 0), (S6, 'marteau', D['coupable'] + .82, 1.0, .9, 0), (S1, 'impact', D['coupable'] + .86, .8, .9, 0),
          (S7, 'papier', D['mallory'] + .1, 2.0, .7, .8), (S6, 'cellule', D['cellule'] + .15, .8, 1.3, 0), (S1, 'impact', D['cellule'] + .06, .3, .7, 0), (S6, 'pas', D['couloir'], .4, 1.1, .2), (S1, 'impact', D['couloir'] + .08, .4, .8, 0), (S6, 'cellule', D['executee'] - .1, .2, .5, 0), (S1, 'boom', 59.74, .22, .6, 0),
          (C2, 'coeur', D['protege'], .8, 1.5, 0), (S1, 'boom', D['fin'], .5, 1.3, 0), (S8, 'magneto', D['fin'], 6, 1.6, 0)]
    return L
# décalage vertical des sous-titres (px) quand un visage / l'empreinte occupe leur place
ZONES = [(D['vrai'], D['aileen'], 230), (D['poignee'], D['bar'], 260)]
DEC = '0'
for a, b, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b - .01, y, DEC)

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav')]
    fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.2f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]',
           '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '1.5'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('wuornos_final.mp4')], check=True)

if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    mixage(); print('OK', FIN)
