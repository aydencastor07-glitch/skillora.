#!/usr/bin/env python3
"""Assemble la voix : narration (accélérée en bloc) + répliques du moniteur et de la femme (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D."""
import json, os, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100; TN = 1.04
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire('narration.mp3', 0, 40.45, TN)
N = [(0, 8.00), (10.80, 21.86), (23.17, 33.76), (35.50, 40.44)]   # morceaux de narration gardés (coupes dans les silences)
R = [('moniteur', 'monit1.mp3', .27, 3.42, 1.08, -18, 'highpass=f=130,', .02, .08, [['"Sorry,', .32, .80], ['boss.', .88, 1.44], ['Your', 1.68, 1.92], ["money's", 2.04, 2.40], ['ours', 2.48, 2.88], ['now."', 2.96, 3.36]]),
     ('moniteur2', 'monit2.mp3', .10, 1.50, 1.0, -16, 'highpass=f=130,', .0, .04, [['"Let', .16, .40], ['go', .56, .72], ['of', .80, .96], ['me!"', 1.04, 1.42]]),
     ('femme', 'femme.mp3', .10, 1.92, 1.0, -17, 'highpass=f=130,', .02, .08, [['"Is', .15, .22], ['it', .24, .36], ['done?', .42, .88], ['Is', 1.12, 1.24], ['he', 1.28, 1.40], ['dead?"', 1.46, 1.86]])]
def coupe(a, b): y = nar[int(a / TN * SR):int(b / TN * SR)].copy(); n = 300; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
MN = json.load(open(P('mots_narration.json'))); out = np.zeros(45 * SR, np.float32); M, L, T = [], {}, {}; t = 0
def poser(x, t): i = int(t * SR); out[i:i + len(x)] += x
def env(x):
    n = SR // 60; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); e = np.convolve(e, [.25, .5, .25], 'same'); return [round(float(v), 3) for v in np.clip(e / np.percentile(e, 94), 0, 1.15)]
for i, (a, b) in enumerate(N):
    x = coupe(a, b); poser(x, t); M += [[m, round(t + (p - a) / TN, 3), round(t + (q - a) / TN, 3)] for m, p, q in MN if a - .05 <= p < b - .05]; t += len(x) / SR
    if i < len(R):
        nom, f, a2, b2, tp, lu, ex, g0, g1, mots = R[i]; x = lire(f, a2, b2, tp, lu, ex); t += g0; poser(x, t); mm = [[m, round(t + (p - a2) / tp, 3), round(t + (q - a2) / tp, 3)] for m, p, q in mots]; M += mm; L[nom] = {'t0': round(t, 3), 'mots': mm, 'env': env(x)}; T[nom] = [round(t, 3), round(t + len(x) / SR, 3)]; t += len(x) / SR + g1
out = np.clip(out[:int(t * SR)], -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
M[-1][2] = round(min(M[-1][2], t - .02), 3); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False)
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'parachute_levres.json'), 'w')); print('mots', len(M), T, 'durée %.2f' % t); print(' '.join('%s[%.2f]' % (m, a) for m, a, b in M))
