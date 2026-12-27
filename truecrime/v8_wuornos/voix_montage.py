#!/usr/bin/env python3
"""Piste voix : vraies voix (accroche) + narration (prise_a) aux silences réglés + réplique d'Aileen (sa propre voix).
Sorties : audio/voix.wav, audio/mots.json, audio/reperes.json, moteur/wuornos_levres.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
def lire(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def rampe(s, d=.012): s = s.copy(); n = int(d * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); return s
CROCHET = [(0.0, 1.50, [('You', 0, .2), ('killed', .3, .62), ('seven', .74, 1.0), ('men.', 1.08, 1.46)]),
           (1.82, 4.44, [('Yes,', 1.88, 2.08), ('sure', 2.08, 2.34), ('did!', 2.34, 2.64), ('And', 2.7, 2.82), ("I'm", 2.82, 2.92), ('asking', 2.92, 3.08), ('you,', 3.08, 3.2), ('what', 3.22, 3.34), ('got', 3.34, 3.46), ('you', 3.46, 3.56), ('to', 3.56, 3.64), ('kill', 3.64, 3.8), ('the', 3.8, 3.88), ('seven', 3.88, 4.1), ('men?', 4.1, 4.4)]),
           (4.44, 8.56, [('And', 4.44, 4.66), ("I'm", 4.66, 4.86), ('telling', 4.86, 5.2), ('you', 5.2, 5.54), ('because', 5.58, 5.86), ('the', 5.86, 5.96), ('cops', 5.96, 6.2), ('let', 6.2, 6.36), ('me', 6.36, 6.48), ('keep', 6.48, 6.64), ('killing', 6.64, 6.9), ('them,', 6.9, 7.06), ('Nick!', 7.06, 7.44), ("Don't", 7.56, 7.8), ('you', 7.8, 7.94), ('get', 7.94, 8.14), ('it?', 8.14, 8.5)])]
x = lire('src/orig.mp4'); out = []; mots = []; seg = []; t = 0.0
for a, b, m in CROCHET:
    a, b = round(a * 30) / 30, round(b * 30) / 30; s = rampe(x[int(a * SR):int(b * SR)], .008); out.append(s); seg.append([round(t, 3), round(a, 3), round(b - a, 3)]); mots += [[w, round(t + p - a, 3), round(t + q - a, 3)] for w, p, q in m]; t += b - a
c = np.concatenate(out); nc = len(c); c.tofile('tmp/c.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/c.f32', '-af', 'highpass=f=110,afftdn=nr=14:nf=-38,dynaudnorm=f=150:g=9:p=0.7:m=6,loudnorm=I=-15:TP=-2', '-ar', str(SR), 'tmp/c.wav'], check=True)
c = lire('tmp/c.wav')[:nc]
n = lire('audio/prise_a.mp3', 'loudnorm=I=-15:TP=-2'); W = [(q.rsplit(' ', 2)[0], *map(float, q.rsplit(' ', 2)[1:])) for q in open('audio/prise_a.txt').read().strip().split('|')]
# silences de la prise (mesurés), ramenés à une durée choisie : 0,26 s entre deux phrases, plus long entre les paragraphes
h = SR // 100; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)]); muet = e < 10 ** (-40 / 20); S = []; i = 0
while i < len(muet):
    if muet[i]:
        j = i
        while j < len(muet) and muet[j]: j += 1
        if (j - i) >= 24: S.append((i / 100, j / 100))
        i = j
    else: i += 1
PARA = {8.4: .42, 20.4: .42, 28.1: .40, 37.8: .40, 45.0: .42, 52.3: .46}; NORMAL = .29
g0 = [s for s in S if abs(s[1] - 41.3) < .25][0]; g1 = [s for s in S if abs(s[1] - 43.42) < .25][0]        # autour de la réplique d'Aileen
LIG = lire('audio/aileen_a.mp3', 'highpass=f=80,loudnorm=I=-15:TP=-2'); LE = np.where(np.abs(LIG) > .02)[0]; LIG = rampe(LIG[max(0, LE[0] - int(.03 * SR)):LE[-1] + int(.08 * SR)], .02); L0 = max(0, LE[0] / SR - .03)
MA = [("I'm", .099, .339), ('not', .459, .579), ('gonna', .619, .819), ('let', .899, .979), ('you', 1.059, 1.139), ('go', 1.179, 1.219), ('to', 1.299, 1.459), ('jail.', 1.539, 2.2)]
DEB = nc / SR + .14; parts = [c, np.zeros(int(.14 * SR), np.float32)]; pos = DEB; carte = []; der = S[0][1] - .05 if S[0][0] < .15 else 0.18; lev = None
def ajoute(a, b):
    global pos
    s = rampe(n[int(a * SR):int(b * SR)], .01); parts.append(s); carte.append((a, b, pos)); pos += len(s) / SR
def vide(d):
    global pos
    parts.append(np.zeros(int(d * SR), np.float32)); pos += int(d * SR) / SR
FINV = [s for s in S if s[0] > 57.5]; FINV = FINV[0][0] + .06 if FINV else len(n) / SR
for a, b in S:
    if a <= der or a > FINV - .1: continue
    if (a, b) == g1: continue
    d = min(b - a, next((v for k, v in PARA.items() if abs(k - b) < .5 or abs(k - a) < .3), NORMAL)); ajoute(der, a + .07)
    if (a, b) == g0:
        vide(.12); lev = pos; parts.append(LIG); pos += len(LIG) / SR; vide(.30); der = g1[1] - .05; continue
    vide(max(0, d - .12)); der = b - .05
ajoute(der, FINV)
def cale(q):
    for a, b, p in carte:
        if q < a: return p
        if q <= b: return p + q - a
    return carte[-1][2] + carte[-1][1] - carte[-1][0]
N3 = [[w, round(cale(a), 3), round(max(cale(b), cale(a) + .05), 3)] for w, a, b in W]; A3 = [[w, round(lev + max(0, a - L0), 3), round(lev + b - L0, 3)] for w, a, b in MA]
i = next(k for k, q in enumerate(N3) if q[1] > lev); N3 = N3[:i] + A3 + N3[i:]
v = np.concatenate(parts); fin = np.floor(len(v) / SR * 30) / 30; mots += N3
for k in range(len(mots) - 1): mots[k][2] = min(mots[k][2], mots[k + 1][1])
mots[-1][2] = min(mots[-1][2], fin)
v.astype(np.float32).tofile('tmp/v.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
json.dump(mots, open('audio/mots.json', 'w'), indent=0); json.dump({'crochet': seg, 'fin_crochet': round(nc / SR, 3), 'narration': round(DEB, 3), 'aileen': round(lev, 3), 'fin': round(len(v) / SR, 3)}, open('audio/reperes.json', 'w'))
he = SR // 60; env = [float(np.sqrt(np.mean(LIG[k:k + he] ** 2))) for k in range(0, len(LIG) - he, he)]; m = max(env)
json.dump({'jail': {'mots': [[w, round(a - lev, 3), round(b - lev, 3)] for w, a, b in A3], 'env': [round(min(1.15, q / m * 1.15), 3) for q in env], 't0': round(lev, 3)}}, open('../moteur/wuornos_levres.json', 'w'))
print(open('audio/reperes.json').read()); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots[36:]))
