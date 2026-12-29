#!/usr/bin/env python3
"""Piste voix : vraies voix (accroche, pauses retirées) + narration (prise_b, réglage v8) aux silences réglés.
Sorties : audio/voix.wav, audio/mots.json, audio/reperes.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
def lire(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def rampe(s, d=.012): s = s.copy(); n = int(d * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); return s
CROCHET = [(0.0, 1.60, [('You', .06, .2), ('murdered', .2, .5), ('this', .54, .7), ('man.', .76, 1.1), ('Yes.', 1.3, 1.58)]),
           (1.80, 3.34, [('You', 1.84, 1.98), ('tortured', 1.98, 2.4), ('him.', 2.42, 2.7), ('Of', 2.84, 2.96), ('course.', 2.96, 3.32)]),
           (3.56, 5.62, [('Are', 3.62, 3.8), ('you', 3.8, 3.92), ('remorseful?', 3.92, 4.44), ('Not', 4.5, 4.68), ('at', 4.68, 4.82), ('all.', 4.82, 5.16), ('Why?', 5.24, 5.6)]),
           (6.82, 7.68, [('Why', 6.86, 7.02), ('would', 7.02, 7.2), ('I', 7.2, 7.32), ('be?', 7.32, 7.66)])]
x = lire('src/orig.mp4'); out = []; mots = []; seg = []; t = 0.0
for a, b, m in CROCHET:
    a, b = round(a * 30) / 30, round(b * 30) / 30; s = rampe(x[int(a * SR):int(b * SR)], .008); out.append(s); seg.append([round(t, 3), round(a, 3), round(b - a, 3)]); mots += [[w, round(t + p - a, 3), round(t + q - a, 3)] for w, p, q in m]; t += b - a
c = np.concatenate(out); nc = len(c); c.tofile('tmp/c.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/c.f32', '-af', 'highpass=f=110,afftdn=nr=14:nf=-38,dynaudnorm=f=150:g=9:p=0.7:m=6,loudnorm=I=-15:TP=-2', '-ar', str(SR), 'tmp/c.wav'], check=True)
c = lire('tmp/c.wav')[:nc]
n = lire('audio/prise_b.mp3', 'loudnorm=I=-15:TP=-2'); W = [(w['text'], w['start'], w['end']) for w in json.load(open('audio/stt_b.json'))['words'] if w['type'] == 'word']
h = SR // 100; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)]); muet = e < 10 ** (-40 / 20); S = []; i = 0
while i < len(muet):
    if muet[i]:
        j = i
        while j < len(muet) and muet[j]: j += 1
        if (j - i) >= 20: S.append((i / 100, j / 100))
        i = j
    else: i += 1
# phrases retirées (durée 1:05 maximum) : début, fin dans la prise
COUPE = [(35.00, 36.69), (39.39, 40.91), (15.60 + .41, 17.39), (45.97, 47.34), (54.54, 55.87), (65.28, 66.96)]
PARA = [8.26, 16.01, 65.28, 17.39, 24.69, 35.0, 42.79, 51.08, 59.89]; VIRG = {3.05: .16, 6.60: .16, 9.77: .18, 22.03: .16, 23.38: .20, 32.84: .16, 47.34: .16, 45.97: .12, 51.4: .12, 53.6: .1, 67.95: .14, 62.45: .24, 41.77: .24}; NORMAL = .27
C = [(a, b) for a, b in COUPE if b > a]; DEB = nc / SR + .14; parts = [c, np.zeros(int(.14 * SR), np.float32)]; pos = DEB; carte = []; der = max(0, np.where(np.abs(n) > .02)[0][0] / SR - .04)
FINV = np.where(np.abs(n) > .012)[0][-1] / SR + .05
def ajoute(a, b):
    global pos
    s = rampe(n[int(a * SR):int(b * SR)], .01); parts.append(s); carte.append((a, b, pos)); pos += len(s) / SR
def vide(d):
    global pos
    parts.append(np.zeros(int(d * SR), np.float32)); pos += int(d * SR) / SR
for a, b in S:
    if a <= der or a > FINV - .1 or any(ca - .02 <= a and b <= cb + .02 and a > ca + .02 for ca, cb in C): continue
    q = next((cb for ca, cb in C if abs(b - ca) < .03), None)                    # la phrase suivante est retirée
    d = .42 if any(abs(k - b) < .06 for k in PARA) else min(b - a, next((v for k, v in VIRG.items() if abs(k - b) < .06), NORMAL)); ajoute(der, a + .06); vide(max(0, d - .10)); der = (q or b) - .04
ajoute(der, FINV)
def cale(q):
    for a, b, p in carte:
        if q < a: return p
        if q <= b: return p + q - a
    return carte[-1][2] + carte[-1][1] - carte[-1][0]
G = [w for w in W if not any(a - .05 <= w[1] < b - .06 for a, b in C)]; N3 = [[w, round(cale(a), 3), round(max(cale(b), cale(a) + .05), 3)] for w, a, b in G]
v = np.concatenate(parts); mots += N3
for k in range(len(mots) - 1): mots[k][2] = min(mots[k][2], mots[k + 1][1])
v.astype(np.float32).tofile('tmp/v.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
json.dump(mots, open('audio/mots.json', 'w'), indent=0); json.dump({'crochet': seg, 'fin_crochet': round(nc / SR, 3), 'narration': round(DEB, 3), 'fin': round(len(v) / SR, 3)}, open('audio/reperes.json', 'w'))
print(open('audio/reperes.json').read()); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots)); print('mots/min', len(N3) / (len(v) / SR - DEB) * 60)
