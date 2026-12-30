#!/usr/bin/env python3
"""v7 gymnase. Assemble la voix : narration (pauses raccourcies, accélérée en bloc) + répliques (chacun sa voix), recale mots.json et écrit les données de lèvres pour la 3D."""
import json, os, re, subprocess, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio'); P = lambda n: os.path.join(D, n); SR = 44100; TN = 1.30; PAUSE = 0.13
def lire(f, a, b, tempo=1.0, lufs=-19, extra=''):
    fl = 'atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,%sloudnorm=I=%g:TP=-2,aresample=%d,atempo=%.3f,afade=t=in:d=0.012' % (a, b, extra, lufs, SR, tempo)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', P(f), '-af', fl, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768; n = int(0.015 * SR); x[-n:] *= np.linspace(1, 0, n); return x
nar = lire('narration_b.mp3', 0, 38.80, TN)
SIL = [(float(a), float(b)) for a, b in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)', subprocess.run(['ffmpeg', '-i', P('narration_b.mp3'), '-af', 'silencedetect=n=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr)]
N = [[(0.07, 8.38)], [(8.69, 14.18)], [], [(14.40, 15.20)], [(15.26, 21.02)], [(21.36, 26.22)], [(26.40, 38.72)]]   # morceaux de narration gardés (coupes dans les silences)
RADIO = 'highpass=f=420,highpass=f=420,lowpass=f=3300,lowpass=f=3600,equalizer=f=1500:t=o:w=1.2:g=5,acompressor=threshold=-28dB:ratio=8:attack=2:release=60:makeup=3,volume=9dB,asoftclip=type=tanh,volume=-3dB,aecho=0.85:0.5:70|135|210:0.30|0.18|0.10,'   # haut-parleurs du gymnase : bande étroite, saturation, écho de salle
G = lambda n, a=0, b=99: [[m, p, q] for m, p, q in json.load(open(P('mots_%s.json' % n))) if a <= p < b]
R = [('radio', 'radio_b.mp3', .03, 5.20, 1.24, -15.5, RADIO, .04, .06, G('radio_b')),
     ('police', 'police_b.mp3', .04, 1.54, 1.10, -15.5, 'highpass=f=110,lowpass=f=5200,', .14, .06, G('police_b')),   # derrière la porte (les trois coups avant)
     ('chut', 'chut_a.mp3', .16, 1.24, 1.0, -18, 'highpass=f=80,', .05, .06, G('chut_a')),
     ('poussez', 'poussez_a.mp3', .02, 1.90, 1.0, -14.5, 'highpass=f=80,', .03, .04, G('poussez_a')),
     ('bravo', 'bravo_a.mp3', 1.30, 2.46, 1.0, -17.5, 'highpass=f=80,', .05, .08, G('bravo_a', 0, 3)),
     ('faux', 'faux_a.mp3', .06, 1.80, 1.04, -14.5, 'highpass=f=80,', .02, .10, G('faux_a'))]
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
        nom, f, a2, b2, tp, lu, ex, g0, g1, mots = R[i]; x = lire(f, a2, b2, tp, lu, ex); t += g0; poser(x, t); mm = [[m, round(t + (p - a2) / tp, 3), round(t + (q - a2) / tp, 3)] for m, p, q in mots]; M += mm; L[nom] = {'t0': round(t, 3), 'mots': mm, 'env': env(x)}; T[nom] = [round(t, 3), round(t + len(x) / SR, 3)]; t += len(x) / SR + g1
out = np.clip(out[:int(t * SR)], -.99, .99); w = wave.open(P('voix.wav'), 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voix.wav'), '-b:a', '192k', P('voix.mp3')], check=True); os.remove(P('voix.wav'))
M[-1][2] = round(min(M[-1][2], t - .02), 3); json.dump(M, open(P('mots.json'), 'w'), ensure_ascii=False)
json.dump(L, open(os.path.join(D, '..', '..', '..', 'truecrime', 'moteur', 'gymnase_levres.json'), 'w')); print('mots', len(M), T, 'durée %.2f' % t); print(' '.join('%s[%.2f]' % (m, a) for m, a, b in M))
