#!/usr/bin/env python3
"""v10 le plafond. Assemble la voix : narration (pauses raccourcies, accélérée en bloc) + répliques (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D. Durée visée : 1:04 à 1:08."""
import json, os, re, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100; TN = 1.18; PAUSE = 0.155; NAR = 'narration.mp3'
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire(NAR, 0, 72.48, TN)
SIL = [(float(a), float(b)) for a, b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', subprocess.run(['ffmpeg', '-i', P(NAR), '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr)]
N = [[(0.0, 5.30)], [(5.36, 15.62)], [(15.80, 26.90)], [(26.92, 39.68)], [(40.00, 40.76)], [(40.86, 43.40)], [(43.82, 58.62)], [(60.24, 61.02)], [(61.46, 67.56)], [(68.02, 72.20)]]   # morceaux de narration gardés (coupes dans les silences)
G = lambda n, a=0, b=99: [[m, p, q] for m, p, q in json.load(open(P('mots_%s.json' % n))) if a <= p < b]
# nom, fichier, début, fin, tempo, niveau, filtre, silence avant, silence après, mots ; fichier None = place pour un bruitage
R = [('ouvre', 'prof.mp3', 0.0, 1.16, 1.0, -16, 'highpass=f=90,', .05, .10, G('prof', 0, 1.2)),
     ('rien', 'directeur.mp3', .08, 1.98, 1.08, -17, 'highpass=f=80,', .06, .10, G('directeur', 0, 2)),
     ('stop', 'prof.mp3', 1.44, 2.74, 1.0, -16, 'highpass=f=90,', .03, .06, G('prof', 1.2)),
     ('cloche', None, 0, .30, 1, 0, '', 0, 0, []),
     ('sonne', None, 0, .55, 1, 0, '', 0, 0, []),
     ('ecroule', None, 0, 1.45, 1, 0, '', 0, 0, []),
     ('savait', NAR, 59.12, 59.80, 1.12, -18, '', .14, .22, G('narration', 59, 60)),
     ('mere', 'directeur.mp3', 2.42, 4.99, 1.04, -17, 'highpass=f=80,', .16, .22, G('directeur', 2)),
     ('micro', 'journaliste.mp3', .17, 1.94, 1.0, -17, 'highpass=f=110,', .05, .12, G('journaliste'))]
def tranches(a, b):          # découpe dans les silences : aucune pause ne dépasse PAUSE
    T, p = [], a
    for s, e in SIL:
        if s <= a or e >= b or e - s <= PAUSE: continue
        T.append((p, s + PAUSE * .45)); p = e - PAUSE * .55
    return T + [(p, b)]
def coupe(a, b): y = nar[int(a / TN * SR):int(b / TN * SR)].copy(); n = 300; y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); return y
MN = json.load(open(P('mots_narration.json'))); out = np.zeros(90 * SR, np.float32); M, L, T = [], {}, {}; t = 0; vus = set()
def poser(x, t): i = int(t * SR); out[i:i + len(x)] += x
def env(x):
    n = SR // 60; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)]); e = np.convolve(e, [.25, .5, .25], 'same'); return [round(float(v), 3) for v in np.clip(e / np.percentile(e, 94), 0, 1.15)]
for i, Z in enumerate(N):
    for a, b in [q for z in Z for q in tranches(*z)]:
        x = coupe(a, b); poser(x, t)
        for j, (m, p, q) in enumerate(MN):
            if j in vus or not a - .16 <= p < b - .02: continue
            vus.add(j); M.append([m, round(t + max(0, p - a) / TN, 3), round(t + (min(q, b) - a) / TN, 3)])
        t += len(x) / SR
    if i < len(R):
        nom, f, a2, b2, tp, lu, ex, g0, g1, mots = R[i]
        if f is None: T[nom] = [round(t, 3), round(t + b2, 3)]; t += b2; continue
        x = lire(f, a2, b2, tp, lu, ex); t += g0; poser(x, t); mm = [[m, round(t + (p - a2) / tp, 3), round(t + (q - a2) / tp, 3)] for m, p, q in mots]; M += mm; L[nom] = {'t0': round(t, 3), 'mots': mm, 'env': env(x)}; T[nom] = [round(t, 3), round(t + len(x) / SR, 3)]; t += len(x) / SR + g1
rate = [MN[j] for j in range(len(MN)) if j not in vus and not 59 < MN[j][1] < 60]; assert not rate, rate
out = np.clip(out[:int(t * SR)], -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
M[-1][2] = round(min(M[-1][2], t - .02), 3); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False)
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'plafond_levres.json'), 'w')); print('mots', len(M), T, 'durée %.2f' % t); print(' '.join('%s[%.2f]' % (m, a) for m, a, b in M))
