#!/usr/bin/env python3
"""True crime v14 (Enrique Ayala) : vraies images en miroir (prep.py → tmp/hook.mp4, tmp/reel2.mp4) + 30 plans 3D (rendre.sh → tmp/p/*.mp4) + voix off + vrai son du juge, sous-titres mot par mot, bruitages ElevenLabs. Pas de musique.
usage : voix_montage.py ; prep.py ; rendre.sh … ; montage.py [son] [st] [fx]"""
import json, os, subprocess, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools')); sys.path.insert(0, P('..', '..', 'histozy'))
import soustitres_pro as ST, voix_claire as VC
FPS = 30; REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); N = round(REP['fin'] * FPS) + 1; FIN = N / FPS; PLANS = json.load(open(P('..', 'moteur', 'ayala_plans.json'))); D = {n: a for n, a, d in PLANS}
F0 = round(PLANS[0][1] * 30); FS = round(D['sourire'] * 30) + round(dict((n, d) for n, a, d in PLANS)['sourire'] * 30); FV = round(D['perpete'] * 30)
JUGE = [(1.15, 18.42, 2.90), (51.40, 31.70, 1.72)]   # (place dans le montage, place dans la source, durée) : vrai son du tribunal
MOTS_JUGE = [['First', 1.17, 1.45], ['degree', 1.45, 1.72], ['felony.', 1.72, 2.05], ['$1', 2.17, 2.50], ['million', 2.50, 2.82], ['cash', 2.82, 3.12], ['only', 3.12, 3.36], ['bond.', 3.36, 3.72], ['$1', 51.42, 51.64], ['million', 51.64, 51.90], ['cash', 51.90, 52.30], ['only', 52.30, 52.62], ['bond.', 52.62, 52.95]]
def video():
    L = [P('tmp', 'hook.mp4')] + [P('tmp', 'p', n + '.mp4') for n, a, d in PLANS if a < 50] + [P('tmp', 'reel2.mp4')] + [P('tmp', 'p', n + '.mp4') for n, a, d in PLANS if a > 50]; nb = [F0] + [round(d * 30) for n, a, d in PLANS if a < 50] + [FV - FS] + [round(d * 30) for n, a, d in PLANS if a > 50]; nb[-1] += N - sum(nb); noms = ['hook'] + [n for n, a, d in PLANS if a < 50] + ['reel2'] + [n for n, a, d in PLANS if a > 50]; EQ = {'survivent': ',eq=gamma=1.28:contrast=1.04', 'quart': ',eq=gamma=1.15', 'arrive': ',eq=gamma=1.12', 'voiture': ',eq=gamma=1.10'}; print('images', sum(nb), N, 'dernier', nb[-1])
    fc = ['[%d:v]fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p%s,setsar=1[v%d]' % (i, n, EQ.get(noms[i], ''), i) for i, n in enumerate(nb)] + [''.join('[v%d]' % i for i in range(len(nb))) + 'concat=n=%d:v=1[v]' % len(nb)]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + sum([['-i', f] for f in L], []) + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)
def voix():
    fc = []; 
    for i, (t, s, d) in enumerate(JUGE): fc.append('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,highpass=f=90,acompressor=threshold=-24dB:ratio=3:attack=8:release=160,equalizer=f=2600:t=o:w=1.4:g=2,loudnorm=I=-15:TP=-3:LRA=7,aresample=48000,atrim=0:%.3f,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.06,adelay=%d:all=1[j%d]' % (s, s + d, d, d - .06, round(t * 1000), i))
    fc.append('[1:a]aresample=48000,aformat=channel_layouts=mono,' + VC.VOIX + '[n];[j0][j1][n]amix=inputs=3:normalize=0:duration=longest[a]'); subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('ref', 'source.mp4'), '-i', P('audio', 'voix.wav'), '-filter_complex', ';'.join(fc), '-map', '[a]', P('tmp', 'voix.wav')], check=True)
CLES = {'SMILE', 'LAUGHS', 'LAUGHING', 'MILLION', 'THIRD', 'FACE', 'ENRIQUE', 'EIGHTEEN', 'DRUGS', 'DESTROYS', 'SHOVES', 'POLICE', 'GRAB', 'SLIPS', 'KNIFE', 'STABBED', 'SECOND', 'TASER', 'STOP', 'ESCAPES', 'WINDOW', 'CAR', 'CHILD', 'STAB', 'MILE', 'SURVIVE', 'JUDGE', 'HANDCUFFS', 'SMILING', '$3,255,000', 'NOT', 'LIFE', 'PRISON', 'MOTHER', 'HELP', 'SON'}
CLES |= {c + p for c in CLES for p in '.,?!'}
V = lambda n: P('..', n, 'sfx'); HZ = lambda n: P('..', '..', 'histozy', n, 'sfx'); S1, S2, S6, S7, S8, S9, SB = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), V('v9_spray'), V('v11_simpson'); H2, H3, C2, C1, S0 = HZ('v2_parachute'), HZ('v3_remplacant'), P('..', '..', 'clipping', 'ep2', 'sfx'), P('..', '..', 'corps_humain', 'v1_couteau', 'sfx'), P('sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    d = D; w = lambda t, v=.25: (S1, 'whoosh', t - .1, v, .55, 0); b = lambda t, v=.3, q=1.2: (S1, 'boom', t - .05, v, q, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0); cp = lambda t, v, q: (C2, 'compteur', t, v, q, 0)
    return [(S7, 'feutre', .40, .45, .45, 0), (S7, 'rembobine', 4.02, .35, .45, 0), cp(4.10, .40, .80), i(4.86, .45), (S7, 'feutre', 5.80, .45, .45, 0), cp(6.66, .40, .55), i(7.20, .45), (S7, 'feutre', 8.00, .45, .45, 0), i(9.24, .50), (C2, 'riser', 9.95, .35, 1.6, 0),
        b(d['enrique'], .40, 1.4), i(d['enrique'] + .52, .45), i(d['dixhuit'] + .22, .40), (SB, 'tiroir', d['drogue'] + .02, .60, .9, 0), i(d['drogue'] + .46, .45), (S9, 'eau', d['detruit'] - .03, .60, 1.55, .2), i(d['detruit'] + .45, .35), i(d['pousse'] + .18, .60), (S2, 'bouteilles', d['pousse'] + .36, .25, .5, 0),
        (S7, 'bip', d['appel'] + .10, .45, .14, 0), (S7, 'bip', d['appel'] + .26, .45, .14, 0), (S7, 'bip', d['appel'] + .40, .45, .14, 0), (S8, 'telephone', d['appel'] + .84, .30, .7, 0), (S1, 'sirene', d['arrive'] - .05, .55, 1.3, .2), (S1, 'pneus', d['arrive'] + .45, .30, .6, 0),
        (S9, 'bagarre', d['saisit'] - .02, .50, 2.3, .2), i(d['saisit'] + .10, .45), w(d['glisse'] + .42, .45), (H3, 'course', d['glisse'] + .55, .45, 1.0, .2), (S2, 'lame', d['couteau'] + .48, .70, .8, 0), i(d['couteau'] + .58, .45),
        b(d['un'] + .60, .55, .9), i(d['un'] + .62, .55), b(d['deux'] + .02, .55, .8), i(d['deux'] + .04, .60), b(d['trois'] + .38, .55, .8), i(d['trois'] + .40, .60), (S1, 'crash_mur', d['trois'] + .72, .30, .45, 0),
        (S0, 'taser', d['taser'] + .30, .70, 1.25, .26), i(d['arrache'] + .46, .55), w(d['arrache'] + .44, .35), (H3, 'course', d['fenetre'] - .02, .45, .62, .2), (S2, 'fenetre', d['fenetre'] + .60, .45, .6, 0), (H2, 'sol', d['fenetre'] + 1.33, .50, .5, 0),
        (S8, 'voiture_arret', d['voiture'] + .02, .60, 1.1, 0), (H3, 'course', d['voiture'] + .05, .30, .9, .2), i(d['volant'] + .32, .35), i(d['enfant'] + .28, .35), (C2, 'coeur', d['enfant'] + .2, .40, 1.3, 0), (S1, 'portiere', d['poignee'] + .30, .50, .5, 0), (S2, 'coups', d['poignee'] + .70, .45, .7, 0),
        i(d['vitre'] + .12, .35), w(d['vitre'] + .80, .40), (S2, 'lame', d['vitre'] + .86, .40, .5, .1), w(d['vitre'] + 1.25, .40), w(d['vitre'] + 1.68, .40), (S7, 'feutre', d['quart'] + .10, .45, .7, 0), (S6, 'police', d['quart'] + 1.0, .45, .9, 0), i(d['quart'] + 1.08, .45),
        (C1, 'juste', d['survivent'] + .28, .30, .3, 0), (C1, 'juste', d['survivent'] + .50, .30, .3, 0), (C1, 'juste', d['survivent'] + .72, .35, .5, 0), b(d['juge'], .35), (S1, 'marteau', d['juge'] + 1.20, .65, .8, 0), (S1, 'menottes', d['menottes'] + .02, .65, 1.0, 0), i(d['sourire'] + .32, .40),
        (S1, 'shutter', 48.50, .45, .4, 0), cp(48.64, .35, .45), i(49.04, .45), cp(49.63, .35, .35), i(49.98, .45), cp(50.46, .35, .45), i(50.86, .50), cp(53.16, .50, 1.5), b(54.66, .55, 1.4), i(54.68, .55), w(56.52, .40),
        (S1, 'cellule', d['perpete'] + .02, .75, 1.6, 0), (C2, 'coeur', d['mere'] + .1, .40, 1.6, 0), i(d['mere'] + .64, .30), i(d['pouce'] + .72, .35), (C2, 'coeur', d['pouce'], .45, 1.5, 0), b(d['fils'], .45, 1.1)]
ATT = dict(portiere=.58, sol=1.43, police=1.0, bip=.53, telephone=.62, pneus=.75, bagarre=.80, course=1.15, lame=.28, tiroir=.25, bouteilles=.28, fenetre=.33, voiture_arret=.20, coups=.28, sirene=2.5, crash_mur=.22, cellule=.20, shutter=.12, coeur=.27, whoosh=.08, riser=.9)   # attaque réelle dans chaque fichier : le son tombe pile sur l'image
DEC = '45'   # décalage des sous-titres (px)
ZONES = json.load(open(P('zones.json'))) if os.path.exists(P('zones.json')) else []
for a, b_, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b_ - .01, y, DEC)
def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('tmp', 'voix.wav')]; fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        off = ATT.get(nom, off)
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); nv = niveau(f, off, dm); (nv < -60 and print('SON VIDE', nom, t)); vol = min(60, vol / .4 * 10 ** ((-19 - nv) / 20))
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=%.2f,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - min(.2, dm / 2)), min(.2, dm / 2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx]' + VC.FX_AVANT + '[fxe];[fxe][cle]sidechaincompress=threshold=0.03:ratio=5:attack=6:release=230[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '2.8'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('ayala_final.mp4')], check=True)
if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre(sorted(MOTS_JUGE + [list(x) for x in NARR], key=lambda m: m[1]), FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    voix(); mixage(); print('OK', FIN)
