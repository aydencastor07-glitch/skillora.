#!/usr/bin/env python3
"""Assemble la voix : narration (pauses raccourcies, accélérée en bloc) + répliques (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D."""
import json, os, re, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100; TN = 1.137; PAUSE = 0.18
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire('narration_b.mp3', 0, 39.28, TN)
SIL = [(float(a), float(b)) for a, b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', subprocess.run(['ffmpeg', '-i', P('narration_b.mp3'), '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr)]
N = [(0.06, 10.10), None, (10.40, 15.24), (15.44, 19.92), (20.12, 27.86), (28.14, 39.20)]   # morceaux de narration gardés (coupes dans les silences)
R = [('cuisinier', 'menu_a.mp3', .06, 1.56, 1.04, -17, 'highpass=f=80,', .05, .04, [['"Did', .14, .32], ['you', .40, .54], ['read', .64, .88], ['the', .92, 1.02], ['menu?"', 1.10, 1.50]]),
     ('oui', 'oui_a.mp3', 1.06, 1.80, 1.06, -19, 'highpass=f=80,', .02, .10, [['"Yes,', 1.14, 1.44], ['sir."', 1.54, 1.74]]),
     ('bataille', 'bataille_a.mp3', .10, 1.48, 1.0, -14.5, 'highpass=f=80,', .04, .04, [['"FOOD', .16, .50], ['FIGHT!"', .64, 1.42]]),
     ('directeur', 'qui_a.mp3', .08, 2.52, 1.10, -15.5, 'highpass=f=80,', .02, .12, [['"Who', .14, .40], ['ruined', .54, .98], ['this', 1.06, 1.26], ['lovely', 1.46, 1.88], ['meal?"', 2.02, 2.48]]),
     ('goute', 'goute_a.mp3', .10, 2.46, 1.08, -18, 'highpass=f=80,', .06, .16, [['"If', .16, .26], ["it's", .32, .48], ['so', .54, .70], ['lovely...', .80, 1.24], ['try', 1.94, 2.20], ['it."', 2.26, 2.42]])]
def tranches(a, b):          # découpe dans les silences : aucune pause ne dépasse PAUSE
    T, p = [], a
    for s, e in SIL:
        if s <= a or e >= b or e - s <= PAUSE: continue
        T.append((p, s + PAUSE * .45)); p = e - PAUSE * .55
    return T + [(p, b)]
def coupe(a, b): y = nar[int(a / TN * SR):int(b / TN * SR)].copy(); n = 300; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
MN = json.load(open(P('mots_narration_b.json'))); out = np.zeros(48 * SR, np.float32); M, L, T = [], {}, {}; t = 0; vus = set()
def poser(x, t): i = int(t * SR); out[i:i + len(x)] += x
def env(x):
    n = SR // 60; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); e = np.convolve(e, [.25, .5, .25], 'same'); return [round(float(v), 3) for v in np.clip(e / np.percentile(e, 94), 0, 1.15)]
for i, Z in enumerate(N):
    for a, b in tranches(*Z) if Z else []:
        x = coupe(a, b); poser(x, t)
        for j, (m, p, q) in enumerate(MN):
            if j in vus or not a - .12 <= p < b - .02: continue
            vus.add(j); M.append([m, round(t + max(0, p - a) / TN, 3), round(t + (min(q, b) - a) / TN, 3)])
        t += len(x) / SR
    if i < len(R):
        nom, f, a2, b2, tp, lu, ex, g0, g1, mots = R[i]; x = lire(f, a2, b2, tp, lu, ex); t += g0; poser(x, t); mm = [[m, round(t + (p - a2) / tp, 3), round(t + (q - a2) / tp, 3)] for m, p, q in mots]; M += mm; L[nom] = {'t0': round(t, 3), 'mots': mm, 'env': env(x)}; T[nom] = [round(t, 3), round(t + len(x) / SR, 3)]; t += len(x) / SR + g1
out = np.clip(out[:int(t * SR)], -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
M[-1][2] = round(min(M[-1][2], t - .02), 3); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False)
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'cantine_levres.json'), 'w')); print('mots', len(M), T, 'durée %.2f' % t); print(' '.join('%s[%.2f]' % (m, a) for m, a, b in M))
