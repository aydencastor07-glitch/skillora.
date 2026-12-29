#!/usr/bin/env python3
"""Narration (prise_a, réglage v8) aux silences réglés : 0,27 s entre les phrases, 0,38 s entre les parties, 0,15 s aux virgules. Aucune accélération.
Sorties : audio/voix.wav, audio/mots.json, audio/reperes.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000
n = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/prise_a.mp3', '-af', 'loudnorm=I=-15:TP=-2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy(); W = json.load(open('audio/mots_a.json'))
def rampe(s, d=.01): s = s.copy(); k = int(d * SR); s[:k] *= np.linspace(0, 1, k); s[-k:] *= np.linspace(1, 0, k); return s
h = SR // 100; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)]); muet = e < 10 ** (-40 / 20); S = []; i = 0
while i < len(muet):
    if muet[i]:
        j = i
        while j < len(muet) and muet[j]: j += 1
        if j - i >= 20: S.append((i / 100, j / 100))
        i = j
    else: i += 1
PARA, NORMAL, VIRG = .38, .27, .15; FINS = {'police.', 'Parliament.', 'it.', 'fires.', 'matches.'}; parts = []; carte = []; pos = 0.0
def ajoute(a, b):
    global pos
    s = rampe(n[int(a * SR):int(b * SR)]); parts.append(s); carte.append((a, b, pos)); pos += len(s) / SR
der = max(0, np.argmax(~muet) / 100 - .04); FIN = (len(muet) - np.argmax(~muet[::-1])) / 100 + .06
for a, b in S:
    if a <= der or b >= FIN - .05: continue
    m = min(W, key=lambda w: abs(w[2] - (a + b) / 2) if w[1] < a else 9)[0]; m = min((w for w in W if w[1] < a), key=lambda w: a - w[1])[0]
    d = PARA if m in FINS else NORMAL if m[-1] in '.?!:' else VIRG; d = min(d, b - a); ajoute(der, a + .07); v = int(max(0, d - .12) * SR); parts.append(np.zeros(v, np.float32)); pos += v / SR; der = b - .05
ajoute(der, FIN)
def cale(q):
    for a, b, p in carte:
        if q < a: return p
        if q <= b: return p + q - a
    return carte[-1][2] + carte[-1][1] - carte[-1][0]
v = np.concatenate(parts); D = len(v) / SR; mots = [[w, round(cale(a), 3), round(max(cale(b), cale(a) + .05), 3)] for w, a, b in W]
for k in range(len(mots) - 1): mots[k][2] = min(mots[k][2], mots[k + 1][1])
v.astype(np.float32).tofile('tmp/v.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
json.dump(mots, open('audio/mots.json', 'w'), indent=0); json.dump({'narration': 0.0, 'fin': round(D, 3)}, open('audio/reperes.json', 'w')); print(D, len(mots)); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots))
