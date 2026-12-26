#!/usr/bin/env python3
"""Assemble la voix : narration + réplique du pilote + cri du policier (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D."""
import json, os, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire('narration.mp3', 0, 37.3)
TP, TA = 1.07, 1.0
pil = lire('pilote_b.mp3', 0.56, 3.78, TP, -18, 'highpass=f=110,'); age = lire('agent_b.mp3', 0.04, 1.30, TA, -16, 'highpass=f=140,')
c1, r1, c2, r2 = 8.86, 11.93, 19.86, 20.96          # coupes dans la narration (dans les silences)
p0 = 8.92; n1 = p0 + len(pil) / SR + 0.14; d1 = n1 - r1; a0 = c2 + d1 + 0.03; n2 = a0 + len(age) / SR + 0.10; d2 = n2 - r2; fin = 37.3 + d2
out = np.zeros(int(fin * SR) + 10, np.float32)
def poser(x, t): i = int(t * SR); out[i:i + len(x)] += x[:len(out) - i]
def coupe(a, b): y = nar[int(a * SR):int(b * SR)].copy(); n = 300; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
poser(coupe(0, c1), 0); poser(pil, p0); poser(coupe(r1, c2), n1); poser(age, a0); poser(coupe(r2, 37.29), n2)
out = np.clip(out, -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
B = [['"A', .64, .70], ['little', .72, .92], ['girl', 1.04, 1.30], ['needs', 1.36, 1.64], ['this.', 1.68, 1.98], ["She's", 2.40, 2.62], ['got', 2.68, 2.82], ['fifteen', 2.84, 3.36], ['minutes."', 3.44, 3.76]]
C = [['"Pull', .08, .46], ['over!"', .53, 1.25]]
mp = [[m, round(p0 + (a - .56) / TP, 3), round(p0 + (b - .56) / TP, 3)] for m, a, b in B]; ma = [[m, round(a0 + (a - .04) / TA, 3), round(a0 + (b - .04) / TA, 3)] for m, a, b in C]
M = []
for m, a, b in json.load(open(P('mots_narration.json'))):
    if a < c1: M.append([m, a, b])
    elif a < r1 - .05: continue
    elif a < c2: M.append([m, round(a + d1, 3), round(b + d1, 3)])
    elif a < r2 - .02: continue
    else: M.append([m, round(a + d2, 3), round(b + d2, 3)])
M = sorted(M + mp + ma, key=lambda x: x[1]); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False); json.dump({'d1': d1, 'd2': d2, 'pilote': [p0, p0 + len(pil) / SR], 'agent': [a0, a0 + len(age) / SR]}, open(P('decalage.json'), 'w'))
def env(t0, x):
    n = SR // 60; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); e = np.convolve(e, [.25, .5, .25], 'same'); return [round(float(v), 3) for v in np.clip(e / np.percentile(e, 94), 0, 1.15)]
L = {'pilote': {'t0': p0, 'mots': mp, 'env': env(p0, pil)}, 'agent': {'t0': a0, 'mots': ma, 'env': env(a0, age)}}
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'coeur_levres.json'), 'w')); print('mots', len(M), 'decalages %.2f %.2f' % (d1, d2), 'fin', M[-1])
