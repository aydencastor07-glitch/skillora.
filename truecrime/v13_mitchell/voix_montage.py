#!/usr/bin/env python3
"""Voix v13 : prise B (réglage v8), silences réglés (0,29 s entre phrases, 0,42 s entre parties), jamais accélérée. Sorties : audio/voix.wav (accroche muette au début), audio/mots.json, audio/reperes.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
T0, S0, S1 = 23.80, 14.98, 38.70    # début de la voix, extrait réel de la source
n = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/prise_b.mp3', '-af', 'loudnorm=I=-15:TP=-2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
W = [(w['text'], w['start'], w['end']) for w in json.load(open('audio/stt_b.json'))['words'] if w['type'] == 'word']
PARTIES = {('The', 'police'), ('And', 'then'), ('They', 'search'), ('In', 'court,'), ('But', 'the')}
h = SR // 200; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)])
def bords(a, b):
    i, j = max(0, int((a - .12) * 200)), int((b + .10) * 200); m = e[i:j] < 10 ** (-42 / 20); best = (0, 0); k = 0
    while k < len(m):
        if m[k]:
            q = k
            while q < len(m) and m[q]: q += 1
            if q - k > best[1] - best[0]: best = (k, q)
            k = q
        else: k += 1
    return ((i + best[0]) / 200, (i + best[1]) / 200) if best[1] - best[0] > 20 else None
def rampe(s, d=.008): s = s.copy(); k = int(d * SR); s[:k] *= np.linspace(0, 1, k); s[-k:] *= np.linspace(1, 0, k); return s
parts = []; pos = 0; mots = []; der = max(0, np.where(np.abs(n) > .02)[0][0] / SR - .01); bloc = [W[0]]; log = []
def pousse(fin):
    global pos
    s = rampe(n[int(der * SR):int(fin * SR)]); parts.append(s)
    for w, a, b in bloc: mots.append([w, round(max(0, pos + a - der), 3), round(pos + min(b, fin) - der, 3)])
    pos += len(s) / SR
for k in range(1, len(W)):
    p, c = W[k - 1], W[k]; b = bords(p[2], c[1])
    if not b: bloc.append(c); continue
    d0 = b[1] - b[0]; deux = (c[0], W[k + 1][0] if k + 1 < len(W) else '')
    cible = .42 if deux in PARTIES and p[0][-1] in '.?' else .29 if p[0][-1] in '.?!' or d0 > .28 else .20
    d = min(d0, cible); g = min(.05, d / 2); pousse(b[0] + g); vide = int(max(0, d - 2 * g) * SR); parts.append(np.zeros(vide, np.float32)); pos += vide / SR; der = b[1] - g; bloc = [c]; log.append((p[0], c[0], round(d0, 2), round(d, 2)))
pousse(np.where(np.abs(n) > .012)[0][-1] / SR + .04)
v = np.concatenate([np.zeros(int(T0 * SR), np.float32)] + parts); v.astype(np.float32).tofile('tmp/v.f32'); mots = [[w, round(a + T0, 3), round(b + T0, 3)] for w, a, b in mots]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
R = {'Kyron.': 'Kyaron.', 'passerby': 'passer-by', 'mattress,': 'mattress.', 'Heroin,': 'Heroin.', 'cannabis,': 'Cannabis.'}
mots = [[R.get(w, w), a, b] for w, a, b in mots]; mots[5 + next(i for i, m in enumerate(mots[5:]) if m[0] == 'a' and mots[4 + i][0] == 'mattress.')][0] = 'A'
json.dump(mots, open('audio/mots.json', 'w'), indent=0); fin = len(v) / SR + .06
json.dump({'t0': T0, 'src': [S0, S1], 'fin': round(fin, 3)}, open('audio/reperes.json', 'w'))
print('fin %.2f s, voix %.2f s, %d mots, %.0f mots/min' % (fin, pos, len(mots), len(mots) / pos * 60)); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots)); print(log)
