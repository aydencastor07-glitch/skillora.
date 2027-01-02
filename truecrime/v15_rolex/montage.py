#!/usr/bin/env python3
"""True crime v15 (Megan et la Rolex) : vraies images en miroir (prep.py → tmp/r1…r4.mp4) + plans 3D (rendre.sh → tmp/p/*.mp4) + voix off + vraies voix de la caméra de la police, sous-titres mot par mot, bruitages ElevenLabs. Pas de musique.
usage : voix_montage.py ; prep.py ; rendre.sh … ; montage.py [son] [st]"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools')); sys.path.insert(0, P('..', '..', 'histozy'))
import soustitres_pro as ST, voix_claire as VC
FPS = 30; REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); N = round(REP['fin'] * FPS) + 1; FIN = N / FPS
PL = {n: (a, d) for n, a, d, l in json.load(open(P('..', 'moteur', 'rolex_plans.json')))}
ORDRE = [('r1', 0, 10.0333)] + [(n, *PL[n]) for n in ('vente', 'argent', 'plainte', 'rue', 'porte', 'tiroir')] + [('r2', 30.9667, 2.5333)] + [(n, *PL[n]) for n in ('excuse', 'appel', 'perdue', 'paye', 'retour')] + [('r3', 45.0667, 1.7)] + [(n, *PL[n]) for n in ('serie', 'vrai')] + [('r4', 54.4333, 2.3333)] + [('mere', *PL['mere']), ('fin', 62.0, FIN - 62.0)]
VRAI = [(0, 0, .72, 1), (.72, 1.28, 1.02, 4.5), (1.74, 2.30, 1.0933, 0), (2.8333, 4.3866, 1.4333, 0), (45.0667, 0, .70, 1), (45.7667, 1.29, .92, 4.5)]   # (place dans le montage, place dans la source, durée, gain en plus) : vraies voix (caméra de la police)
def fin():
    """écran partagé : elle en cellule (haut), sa mère chez elle (bas)"""
    import importlib.util; from PIL import Image
    sp = importlib.util.spec_from_file_location('prep', P('prep.py')); pr = importlib.util.module_from_spec(sp); sp.loader.exec_module(pr)
    for n, t, y, c in (('h', 'PRISON', 860, pr.ROUGE), ('b', 'NO PRISON', 1062, pr.VERT)): im = Image.new('RGBA', (1080, 1920)); pr.boite(im, t, y, 92, c, 1, 0, 290 if n == 'h' else 345); im.save(P('tmp', 'src', f'lab_{n}.png'))
    fc = "[0:v]crop=1080:960:0:%d,setpts=PTS-STARTPTS[a];[1:v]crop=1080:960:0:%d,setpts=PTS-STARTPTS[b];[a][b]vstack,drawbox=0:953:1080:14:white:fill[v];[v][2:v]overlay=enable='gte(t,0.10)'[w];[w][3:v]overlay=enable='gte(t,0.35)'[x]" % (HAUT, BAS)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'p', 'cellule.mp4'), '-i', P('tmp', 'p', 'mere2.mp4'), '-i', P('tmp', 'src', 'lab_h.png'), '-i', P('tmp', 'src', 'lab_b.png'), '-filter_complex', fc, '-map', '[x]', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', P('tmp', 'p', 'fin.mp4')], check=True)
HAUT, BAS = 330, 130
def video():
    fin(); b = [round(a * 30) for n, a, d in ORDRE] + [N]; nb = [y - x for x, y in zip(b, b[1:])]; L = [P('tmp', n + '.mp4') if n[0] == 'r' and n[1:].isdigit() else P('tmp', 'p', n + '.mp4') for n, a, d in ORDRE]; print('images', sum(nb), N, [(o[0], n) for o, n in zip(ORDRE, nb)])
    fc = ['[%d:v]fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p,setsar=1[v%d]' % (i, n, i) for i, n in enumerate(nb)] + [''.join('[v%d]' % i for i in range(len(nb))) + 'concat=n=%d:v=1[v]' % len(nb)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + sum([['-i', f] for f in L], []) + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)
def voix():
    fc = []
    for i, (t, s, d, g) in enumerate(VRAI): fc.append('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,highpass=f=110,acompressor=threshold=-26dB:ratio=3:attack=6:release=140,equalizer=f=2600:t=o:w=1.4:g=3,volume=%sdB,alimiter=limit=0.7:level=disabled,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.05,adelay=%d:all=1[j%d]' % (s, s + d, float(os.environ.get('VRAIES', '20')) + g, d - .05, round(t * 1000), i))
    fc.append('[1:a]aresample=48000,aformat=channel_layouts=mono,' + VC.VOIX_DOUCE + '[n];' + ''.join('[j%d]' % i for i in range(len(VRAI))) + '[n]amix=inputs=%d:normalize=0:duration=longest[a]' % (len(VRAI) + 1)); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('ref', 'source.mp4'), '-i', P('audio', 'voix.wav'), '-filter_complex', ';'.join(fc), '-map', '[a]', P('tmp', 'voix.wav')], check=True)
CLES = {'FAKE', 'ROLEX', 'MEGAN', 'CHANEL', 'BURBERRY', 'VERSACE', 'FOUR', 'MILLION', 'BENEFITS', 'POLICE', 'BEDROOM', "BABY'S", 'CASH', 'SAVINGS', 'LOST', 'THOUSAND', 'WRIST', 'SERIAL', 'NUMBER', 'REAL', 'PRISON', 'MUM', 'ILLEGAL', 'FAIR', 'REMEMBER', 'EIGHT'}
CLES |= {c + p for c in CLES for p in '.,?!'}
V = lambda n: P('..', n, 'sfx'); HZ = lambda n: P('..', '..', 'histozy', n, 'sfx'); S1, S2, S6, S7, S8, S9, SB = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), V('v9_spray'), V('v11_simpson'); H3, H4, C2, C1, CH, VF = HZ('v3_remplacant'), HZ('v4_serrurier'), P('..', '..', 'clipping', 'ep2', 'sfx'), P('..', '..', 'corps_humain', 'v1_couteau', 'sfx'), P('..', '..', 'clipping', 'trickplay_1000', 'hype', 'sfx'), P('..', '..', 'voiture', 'v4_fourgon', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda t, v=.30: (S1, 'whoosh', t - .1, v, .55, 0); b = lambda t, v=.3, q=1.2: (S1, 'boom', t - .05, v, q, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0); cp = lambda t, v, q: (C2, 'compteur', t, v, q, 0); po = lambda t, v=.5: (VF, 'pop', t, v, .3, 0)
    return [(S7, 'rembobine', 4.24, .45, .45, 0), (S7, 'feutre', 4.68, .45, .45, 0), w(6.38, .35), i(6.52, .50), (S1, 'shutter', 7.32, .30, .3, 0), (S1, 'shutter', 8.72, .50, .4, 0), b(8.74, .45, 1.2),
        w(10.03, .35), po(10.30, .25), po(10.60, .25), po(10.85, .25), po(11.15, .25), w(12.1), i(12.36, .35), i(13.06, .35), i(13.69, .35), b(14.55, .50, 1.0), i(14.72, .55), i(14.85, .55), i(14.98, .55),
        w(15.5, .35), cp(15.75, .45, 1.8), (H4, 'billets', 15.6, .50, 1.5, 0), (H4, 'billets', 17.0, .45, 1.5, 0), (H4, 'billets', 18.3, .35, 1.2, 0), (CH, 'cash', 17.45, .55, 1.0, 0), (S7, 'papier', 19.62, .50, .6, 0), i(19.94, .35), i(20.40, .55), w(21.8, .35),
        (S7, 'papier', 21.80, .45, .5, 0), b(22.72, .55, .9), i(22.74, .45), i(23.06, .40), (S1, 'sirene', 23.55, .50, 1.5, 0), (H3, 'pas', 23.80, .35, 1.2, 0), w(24.9, .35), i(25.12, .45), (C2, 'coeur', 25.4, .45, 2.6, 0), b(26.98, .45, 1.1), w(28.17, .35),
        (SB, 'tiroir', 28.34, .70, .9, 0), (H4, 'draps', 29.55, .60, .8, 0), b(30.24, .65, 1.2), (CH, 'cash', 30.28, .50, .7, 0), (S1, 'shutter', 30.96, .45, .4, 0), cp(31.02, .45, 1.4), i(32.42, .55), (CH, 'cash', 32.44, .45, .9, 0),
        w(33.5, .30), po(34.30, .35), (C1, 'faux', 35.15, .30, .6, 0), w(36.0, .35), (S8, 'telephone', 36.05, .35, .9, 0), w(38.4, .35), (S2, 'verre' if os.path.exists(os.path.join(S2, 'verre.mp3')) else 'bouteilles', 38.72, .30, .35, 0), i(38.72, .30), i(38.98, .50), w(40.5, .30), (CH, 'cash', 40.78, .60, 1.0, 0), i(41.82, .40),
        w(42.6, .35), (S1, 'porte', 42.62, .55, .8, 0), (H3, 'pas', 42.75, .35, 1.0, 0), (C2, 'riser', 43.4, .35, 1.1, 0), (S7, 'feutre', 44.48, .45, .45, 0), (S7, 'rembobine', 45.02, .35, .4, 0), (S7, 'feutre', 46.05, .35, .4, 0),
        w(46.77, .30), (S7, 'bip', 47.36, .35, .14, 0), (S7, 'bip', 47.60, .35, .14, 0), (S7, 'bip', 47.84, .35, .14, 0), w(48.3, .35), (C1, 'juste', 48.40, .45, .5, 0), b(48.60, .55, 1.1), i(48.64, .50), w(49.87, .35)] + [i(t, .35) for t in (50.05, 50.20, 50.35, 50.50, 50.65, 50.80)] + [w(51.95, .30), (C2, 'riser', 52.4, .40, 1.2, 0), b(53.60, .75, 1.4), i(53.62, .60),
        (S1, 'cellule', 54.42, .75, 1.6, 0), b(54.5, .50, 1.2), w(56.77, .30)] + [(S7, 'bip', t, .18, .10, 0) for t in (57.95, 58.25, 58.55, 58.85)] + [po(59.16, .60), b(59.9, .35, 1.0), i(60.97, .40), (S1, 'cellule', 61.95, .45, 1.0, 0), (C2, 'coeur', 62.2, .45, 1.15, 0)]
ATT = dict(cash=.24, porte=.28, pas=.20, billets=.50, draps=.60, papier=.28, feutre=.08, portiere=.58, sol=1.43, police=1.0, bip=.53, telephone=.62, pneus=.75, bagarre=.80, course=1.15, lame=.28, tiroir=.25, bouteilles=.28, fenetre=.33, voiture_arret=.20, coups=.28, sirene=2.5, crash_mur=.22, cellule=.20, shutter=.12, coeur=.27, whoosh=.08, riser=.9)   # attaque réelle dans chaque fichier : le son tombe pile sur l'image
DEC = '45'   # décalage des sous-titres (px)
CACHE = 'not(between(t,30.98,33.48)+between(t,45.05,46.75))'   # le montant est déjà écrit en grand ; vraies voix
ZONES = json.load(open(P('zones.json'))) if os.path.exists(P('zones.json')) else []
for a, b_, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b_ - .01, y, DEC)
def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('tmp', 'voix.wav')]; fc = ["[0:v][1:v]overlay=0:%s:format=auto:enable='%s',format=yuv420p[v]" % (DEC, CACHE), '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        off = ATT.get(nom, off)
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); nv = niveau(f, off, dm); (nv < -60 and print('SON VIDE', nom, t)); vol = min(60, vol / .4 * 10 ** ((-19 - nv) / 20))
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=%.2f,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - min(.2, dm / 2)), min(.2, dm / 2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx]' + VC.FX_AVANT + '[fxe];[fxe][cle]sidechaincompress=threshold=0.03:ratio=5:attack=6:release=230[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '2.8'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('rolex_final.mp4')], check=True)
if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    voix(); mixage(); print('OK', FIN)
