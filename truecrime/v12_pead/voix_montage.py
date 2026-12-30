#!/usr/bin/env python3
"""Voix v12 : prise A (réglage v8), passage répété retiré, silences réglés (0,27 s entre phrases, 0,42 s entre parties), jamais accélérée.
Sorties : audio/voix.wav, audio/mots.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
n = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/prise_a.mp3', '-af', 'loudnorm=I=-15:TP=-2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
W = [(w['text'], w['start'], w['end']) for w in json.load(open('audio/stt_a.json'))['words'] if w['type'] == 'word']
court = [i for i, w in enumerate(W) if w[0] == 'court,']; assert len(court) == 2
CA, CB = W[court[0] - 1][1], W[court[1] - 1][1]                       # « In court … dies. » dit deux fois : on retire le premier passage
PARA = {'An', 'This1', '35', 'In', 'And3', 'Guilty.'}; PARTIE = float(os.environ.get('PARTIE', .36)); NORMAL = float(os.environ.get('NORMAL', .27)); VIRG = float(os.environ.get('VIRG', .15))
G = [w for w in W if not (CA - .03 <= w[1] < CB - .03)]
# petits morceaux retirés pour tenir en 1:05 sans accélérer (toujours entre deux silences)
RETIRE = ['He buys alcohol.', 'Instead,', 'In the street,', 'Inside,', 'And all this time,', 'So,']; coupures = set()
for r in RETIRE:
    m = r.split(); i = next(i for i in range(len(G)) if [x[0] for x in G[i:i + len(m)]] == m); del G[i:i + len(m)]; coupures.add(i)
h = SR // 200; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)])
def bords(a, b):
    """vrai silence entre la fin d'un mot et le début du suivant (énergie sous -42 dB)"""
    i, j = int((a - .12) * 200), int((b + .10) * 200); m = e[i:j] < 10 ** (-42 / 20); best = (0, 0); k = 0
    while k < len(m):
        if m[k]:
            q = k
            while q < len(m) and m[q]: q += 1
            if q - k > best[1] - best[0]: best = (k, q)
            k = q
        else: k += 1
    return ((i + best[0]) / 200, (i + best[1]) / 200) if best[1] - best[0] > 16 else None
def rampe(s, d=.008): s = s.copy(); k = int(d * SR); s[:k] *= np.linspace(0, 1, k); s[-k:] *= np.linspace(1, 0, k); return s
debuts_partie = ('An ambulance', 'This is Kevin', '35 minutes', 'a woman', 'Lisa Marie', 'In court', 'Guilty. Life', '23 years')
def idx(mot, avant): return next(i for i in range(1, len(G)) if G[i][0] == mot and G[i - 1][0] == avant)
SAUTS = {i for i in range(1, len(G)) if G[i][1] - G[i - 1][2] > .2 and any(G[i - 1][2] - .01 <= w[1] and w[2] <= G[i][1] + .01 for w in W if w not in (G[i - 1], G[i]))}
parts = []; pos = 0; mots = []; der = max(0, np.where(np.abs(n) > .02)[0][0] / SR - .01); bloc = [G[0]]; log = []
def pousse(fin):
    global pos
    s = rampe(n[int(der * SR):int(fin * SR)]); parts.append(s)
    for w, a, b in bloc: mots.append([w, round(max(0, pos + a - der), 3), round(pos + min(b, fin) - der, 3)])
    pos += len(s) / SR
for k in range(1, len(G)):
    p, c = G[k - 1], G[k]; saut = k in SAUTS
    b = (bords(p[2], p[2] + .35)[0], bords(c[1] - .35, c[1])[1]) if saut else bords(p[2], c[1])
    if b:
        d0 = b[1] - b[0]; deux = c[0] + ' ' + (G[k + 1][0] if k + 1 < len(G) else '')
        cible = PARTIE if deux in debuts_partie and p[0][-1] in '.?!' else (NORMAL if p[0][-1] in '.?!' or c[0] in ('for', 'but', 'covered', 'and', 'alone,', 'still') and p[0][-1] == ',' or deux in ('again and', 'for him.', 'with blood') else VIRG)
        d = min(d0, cible); marge = min(.05, d / 2); pousse(b[0] + marge); vide = max(0, d - 2 * marge); parts.append(np.zeros(int(vide * SR), np.float32)); pos += int(vide * SR) / SR; der = b[1] - marge; bloc = [c]; log.append((p[0], c[0], round(d0, 2), round(d, 2)))
    else: bloc.append(c)
pousse(np.where(np.abs(n) > .012)[0][-1] / SR + .04)
v = np.concatenate(parts); v.astype(np.float32).tofile('tmp/v.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True); json.dump(mots, open('audio/mots.json', 'w'), indent=0)
print('durée %.2f s, %d mots, %.0f mots/min' % (len(v) / SR, len(mots), len(mots) / (len(v) / SR) * 60)); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots)); print(log)
