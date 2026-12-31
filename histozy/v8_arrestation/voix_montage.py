#!/usr/bin/env python3
"""v8 arrestation. Assemble la voix : narration (pauses raccourcies, accélérée en bloc) + répliques (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D."""
import json, os, re, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100; TN = 1.25; PAUSE = 0.13
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire('narration_b.mp3', 0, 40.80, TN)
SIL = [(float(a), float(b)) for a, b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', subprocess.run(['ffmpeg', '-i', P('narration_b.mp3'), '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr)]
N = [[(0.08, 2.46)], [(2.74, 17.03)], [(17.13, 18.10)], [(18.32, 25.56)], [(25.88, 27.18)], [(27.62, 31.84)], [(32.16, 40.62)]]   # morceaux de narration gardés (coupes dans les silences)
G = lambda n, a=0, b=99: [[m, p, q] for m, p, q in json.load(open(P('mots_%s.json' % n))) if a <= p < b]
R = [('debout', 'debout_a.mp3', 1.22, 3.20, 1.05, -16.5, 'highpass=f=80,', .08, .10, G('debout_a', 1.2)),      # policier : voix naturelle, ferme
     ('cameras', 'cameras_a.mp3', .03, 1.52, 1.0, -15.5, 'highpass=f=80,', .02, .10, G('cameras_a')),
     ('panne', 'panne_a.mp3', .26, 1.30, 1.0, -17.5, 'highpass=f=70,', .06, .16, G('panne_a')),                       # le directeur ment (léger bégaiement gardé)
     ('coups', None, 0, .62, 1, 0, '', 0, 0, []),                                                                       # place pour la chute et le gémissement du harceleur
     ('capuche', None, 0, .20, 1, 0, '', 0, 0, []),
     ('fille', 'fille_c.mp3', .24, 4.62, 1.07, -17, 'highpass=f=70,', .10, .14, G('fille_c'))]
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
    for a, b in [q for z in Z for q in tranches(*z)]:
        x = coupe(a, b); poser(x, t)
        for j, (m, p, q) in enumerate(MN):
            if j in vus or not a - .12 <= p < b - .02: continue
            vus.add(j); M.append([m, round(t + max(0, p - a) / TN, 3), round(t + (min(q, b) - a) / TN, 3)])
        t += len(x) / SR
    if i < len(R):
        nom, f, a2, b2, tp, lu, ex, g0, g1, mots = R[i]
        if f is None: T[nom] = [round(t, 3), round(t + b2, 3)]; t += b2; continue
        x = lire(f, a2, b2, tp, lu, ex); t += g0; poser(x, t); mm = [[m, round(t + (p - a2) / tp, 3), round(t + (q - a2) / tp, 3)] for m, p, q in mots]; M += mm; L[nom] = {'t0': round(t, 3), 'mots': mm, 'env': env(x)}; T[nom] = [round(t, 3), round(t + len(x) / SR, 3)]; t += len(x) / SR + g1
out = np.clip(out[:int(t * SR)], -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
M[-1][2] = round(min(M[-1][2], t - .02), 3); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False)
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'arrestation_levres.json'), 'w')); print('mots', len(M), T, 'durée %.2f' % t); print(' '.join('%s[%.2f]' % (m, a) for m, a, b in M))
