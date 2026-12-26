#!/usr/bin/env python3
"""Piste voix : vraies voix de la vidéo (accroche) puis narration (prise_a) avec petites pauses entre les paragraphes.
Sorties : audio/voix.wav, audio/mots.json (sous-titres), audio/reperes.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 48000
def lire(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
# (début, fin) dans la vraie vidéo ; mots : (texte, début, fin) dans la source
CROCHET = [(0.10, 2.82, [('Sarah!', .16, .75), ('For', 1.0, 1.4), ('everything', 1.4, 1.75), ("you've", 1.75, 1.95), ('done', 1.95, 2.2), ('to', 2.2, 2.35), ('me.', 2.35, 2.8)]),
           (3.52, 4.14, [('Sarah!', 3.56, 4.12)]), (5.08, 5.82, [('Fuck', 5.12, 5.42), ('you.', 5.42, 5.8)]),
           (6.78, 7.14, [('Sarah,', 6.8, 7.12)]), (7.68, 9.12, [('I', 7.7, 7.88), ("can't", 7.88, 8.1), ('fucking', 8.1, 8.36), ('breathe,', 8.36, 8.8), ('babe.', 8.8, 9.1)]),
           (10.0, 10.64, [('Seriously.', 10.05, 10.62)]), (11.44, 12.04, [('Sarah!', 11.5, 12.02)])]
x = lire('src/orig.mp4'); out = []; mots = []; seg = []; t = 0.0
for a, b, m in CROCHET:
    s = x[int(a * SR):int(b * SR)].copy(); n = int(.012 * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
    out.append(s); seg.append([round(t, 3), a, round(b - a, 3)]); mots += [[w, round(t + p - a, 3), round(t + q - a, 3)] for w, p, q in m]; t += b - a
c = np.concatenate(out); c.tofile('tmp/c.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/c.f32', '-af', 'highpass=f=90,afftdn=nr=10:nf=-45,dynaudnorm=f=120:g=7:p=0.75:m=18,loudnorm=I=-15:TP=-2', '-ar', str(SR), 'tmp/c.wav'], check=True)
c = lire('tmp/c.wav')[:len(c)]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/prise_a.mp3', '-af', 'loudnorm=I=-15:TP=-2', '-ar', str(SR), 'tmp/n.wav'], check=True)
n = lire('tmp/n.wav')
W = json.load(open('audio/prise_a.json'))
DEB = t + 0.12                                      # respiration : le son d'origine est coupé
PAUSES = {11.62: .14, 23.15: .12, 31.42: .2, 38.75: .16, 49.02: .2}   # silences ajoutés (au milieu d'un silence existant)
A0 = 0.20; parts = []; der = A0; dec = []; acc = DEB - A0
for p in sorted(PAUSES): parts += [n[int(der * SR):int(p * SR)], np.zeros(int(PAUSES[p] * SR), np.float32)]; der = p
FINV = 53.62; parts.append(n[int(der * SR):int(FINV * SR)])
def cale(q): return q + DEB - A0 + sum(v for p, v in PAUSES.items() if q > p)
mots += [[w, round(cale(a), 3), round(min(cale(b), cale(b)), 3)] for w, a, b in W]
v = np.concatenate([c, np.zeros(int(.12 * SR), np.float32)] + parts)
v.tofile('tmp/v.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
mots[-1][2] = min(mots[-1][2], len(v) / SR)
json.dump(mots, open('audio/mots.json', 'w'), indent=0); json.dump({'crochet': seg, 'fin_crochet': round(t, 3), 'narration': round(DEB, 3), 'fin': round(len(v) / SR, 3)}, open('audio/reperes.json', 'w'))
print(open('audio/reperes.json').read()); print([[w, a] for w, a, b in mots[19:]])
