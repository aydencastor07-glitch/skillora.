#!/usr/bin/env python3
"""True crime v7 (Sarah Boone) : vraie vidéo en miroir avec les vraies voix -> son coupé, la vidéo repasse avec cercle / flèche / zoom -> 3D (moteur/boone.html).
Sous-titres mot par mot, bruitages ElevenLabs, pas de musique (ajoutée par l'utilisateur).
usage : voix_montage.py ; prep.py ; replay.py ; plans.py ; (rendu 3D -> anim3d.mp4) ; montage.py"""
import json, os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
from plans import P3D
W, H, FPS = 1080, 1920, 30
REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); FIN = REP['fin']; N = int(FIN * FPS); FIN = N / FPS
T3 = P3D[0][1]; TR = REP['fin_crochet']

def video():
    """un seul montage image par image : crochet (segments), rediffusion, 3D"""
    fc, n0 = [], 0; seg = REP['crochet']
    for i, (t, s, d) in enumerate(seg):
        fin = round((seg[i + 1][0] if i + 1 < len(seg) else TR) * FPS); n = fin - n0; z = [1.0, 1.10, 1.0, 1.10, 1.04, 1.12, 1.18][i]
        fc.append(f"[0:v]trim=start={s:.3f},setpts=PTS-STARTPTS,fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale={int(W*z)//2*2}:{int(H*z)//2*2}:flags=lanczos,crop={W}:{H}:iw-ow:0,unsharp=5:5:0.6,eq=contrast=1.05:saturation=1.04,format=yuv420p,setsar=1[h{i}]"); n0 = fin
    nr = round(T3 * FPS) - n0; fc.append(f"[1:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={nr},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[r]")
    n3 = N - n0 - nr; fc.append(f"[2:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n3},setpts=PTS-STARTPTS,format=yuv420p,setsar=1[a]")
    fc.append(''.join(f'[h{i}]' for i in range(len(seg))) + f'[r][a]concat=n={len(seg)+2}:v=1[v]'); print('images', n0, nr, n3)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'clean.mp4'), '-i', P('tmp', 'replay.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)

CLES = {'SARAH', 'BREATHE', 'SUITCASE', 'MAN', 'INSIDE', 'GIRLFRIEND', 'ZIPPED', 'POLICE', 'GAME', 'PHONE', 'DIFFERENT', 'JORGE', 'TORRES', 'BOONE', 'FLORIDA', 'HIDE', 'SEEK', 'SHUT', 'FILMS', 'LAUGHS', 'ELEVEN', 'NAME', 'BED', 'DEAD', 'ACCIDENT', 'YES', 'FIFTEEN', 'YEARS', 'NO', 'HAND', 'BASEBALL', 'BAT', 'GUILTY', 'LIFE', 'PRISON', 'EVIDENCE', 'HERSELF'}
S1, S2, S6, S7, C2 = P('..', 'v1_collins', 'sfx'), P('..', 'v2_magasin', 'sfx'), P('..', 'v6_pead', 'sfx'), P('sfx'), P('..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son)"""
    return [(S7, 'rembobine', 7.10, .8, .48, 0), (S7, 'feutre', 7.45, 1.0, 1.0, 0), (S1, 'impact', 7.55, .4, .8, 0), (S1, 'boom', 8.78, .7, 1.4, 0), (C2, 'coeur', 9.0, .7, 3.1, 0), (S1, 'whoosh', 10.15, .3, .6, 0),
            (S7, 'zip', 12.30, 1.0, 1.5, .7), (S6, 'police', 14.25, .7, 2.0, 0), (S1, 'boom', 16.5, .5, .5, 0), (S7, 'bip', 16.94, 4.0, .8, .54), (S1, 'whoosh', 18.3, .3, .7, 0),
            (S1, 'shutter', 19.06, .5, .5, 0), (S7, 'punaise', 19.98, 8, .5, .5), (S1, 'impact', 20.0, .5, .8, 0), (S1, 'whoosh', 21.18, .4, .6, 0), (S1, 'shutter', 21.42, .5, .5, 0), (S7, 'punaise', 22.24, 8, .5, .5), (S1, 'impact', 22.28, .5, .8, 0),
            (S1, 'whoosh', 23.15, .4, .7, 0), (S1, 'boom', 23.3, .4, 1.0, 0), (S6, 'pas', 25.9, .35, 1.3, 0), (S7, 'frotte', 27.35, 2.0, .8, 8.6), (S7, 'valise', 27.42, 1.0, 1.1, .5), (S7, 'zip', 28.62, 1.0, .85, .9),
            (S7, 'bip', 29.52, 3.6, .7, .54), (S1, 'shutter', 29.5, .3, .4, 0), (C2, 'coeur', 30.6, .9, 1.6, 0), (S7, 'frotte', 30.7, 1.8, 1.4, 8.0), (S1, 'boom', 32.2, .4, 1.0, 0),
            (S6, 'horloge', 33.36, 1.5, 1.1, 0), (S1, 'impact', 33.66, .5, .8, 0), (S7, 'bip', 34.42, 3.6, .6, .54), (S7, 'valise', 34.55, .9, .9, 1.1), (S7, 'frotte', 35.0, 2.0, 1.6, 8.0), (S7, 'valise', 35.95, .7, .7, 1.1), (S1, 'boom', 36.3, .4, 1.0, 0),
            (S7, 'escalier', 37.3, 1.2, 1.2, 1.0), (S2, 'glitch', 38.38, .25, .2, 0), (S1, 'boom', 39.05, .5, 1.5, 0), (S1, 'impact', 40.7, .6, .9, 0), (S1, 'whoosh', 41.5, .3, .6, 0), (S1, 'boom', 43.3, .35, 1.0, 0), (S1, 'whoosh', 44.25, .25, .5, 0),
            (S7, 'papier', 45.45, 1.6, .7, .8), (S7, 'papier', 46.7, 2.4, .9, .8), (S1, 'impact', 47.65, .55, .9, 0), (S7, 'papier', 48.85, 2.0, .6, .8), (S1, 'boom', 49.72, .45, 1.2, 0), (S6, 'marteau', 49.75, .7, .9, 0),
            (S7, 'zip', 52.1, .6, .7, 1.0), (C2, 'coeur', 52.1, .8, 1.6, 0), (S1, 'whoosh', 54.38, .6, .35, 0), (S7, 'batte', 54.02, 1.2, 1.3, 0), (S1, 'boom', 54.62, .7, 1.1, 0), (S7, 'frotte', 55.6, 1.8, 1.0, 8.4), (S7, 'zip', 56.35, .5, .6, 1.0),
            (S6, 'marteau', 57.08, 1.0, .9, 0), (S1, 'impact', 57.1, .9, .9, 0), (S6, 'cellule', 57.86, .9, 1.3, 0), (S1, 'boom', 59.04, .35, 1.2, 0), (C2, 'riser', 60.1, .35, 1.3, 0)]

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav')]
    fc = ['[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.2f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]',
           '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '1.5'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('boone_final.mp4')], check=True)

if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.68, cles=CLES)
    mixage(); print('OK', FIN)
