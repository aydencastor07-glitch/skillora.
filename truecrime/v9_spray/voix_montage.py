#!/usr/bin/env python3
"""Piste voix : vraies voix (accroche, image figée d'origine retirée) + narration aux silences réglés + Hollie qui crie (son de caméra) + Molly.
Sorties : audio/voix.wav, audio/mots.json, audio/reperes.json, moteur/spray_levres.json"""
import json, os, subprocess, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
def lire(f, af=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
def rampe(s, d=.012): s = s.copy(); n = int(d * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); return s
CROCHET = [(0.0, 29 / 30, []), (57 / 30, 5.8, [('Whoa!', 2.38, 2.8), ('Okay,', 3.13, 3.36), ('breathe.', 3.37, 3.7), ('I', 3.9, 3.98), ("can't", 3.98, 4.2), ('see!', 4.2, 4.58), ('Okay,', 4.66, 4.98), ('I', 5.06, 5.14), ('know,', 5.14, 5.38), ('I', 5.4, 5.47), ('know.', 5.47, 5.74)])]
x = lire('src/orig.mp4'); out = []; mots = []; seg = []; t = 0.0
for a, b, m in CROCHET:
    a, b = round(a * 30) / 30, round(b * 30) / 30; s = rampe(x[int(a * SR):int(b * SR)], .006); out.append(s); seg.append([round(t, 3), round(a, 3), round(b - a, 3)]); mots += [[w, round(t + p - a, 3), round(t + q - a, 3)] for w, p, q in m]; t += b - a
c = np.concatenate(out); nc = len(c); c.tofile('tmp/c.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/c.f32', '-af', 'highpass=f=90,dynaudnorm=f=150:g=9:p=0.7:m=5,loudnorm=I=-15:TP=-2', '-ar', str(SR), 'tmp/c.wav'], check=True)
c = lire('tmp/c.wav')[:nc]; c = np.pad(c, (0, nc - len(c)))
TEMPO = float(os.environ.get('TEMPO', '1.05')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'audio/prise_a.mp3', '-af', ('' if TEMPO == 1 else 'rubberband=tempo=%s,' % TEMPO) + 'loudnorm=I=-15:TP=-2', '-ac', '1', '-ar', str(SR), 'tmp/n1.wav'], check=True)
n = lire('tmp/n1.wav'); W = [[w['text'], w['start'] / TEMPO, w['end'] / TEMPO] for w in json.load(open('audio/mots_a.json'))['words'] if w['text'].strip() and not w['text'].strip().startswith('[')]
for w in W: w[0] = 'Ionut.' if '/' in w[0] else w[0]
h = SR // 100; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)]); muet = e < 10 ** (-40 / 20); S = []; i = 0
while i < len(muet):
    if muet[i]:
        j = i
        while j < len(muet) and muet[j]: j += 1
        if (j - i) >= 17: S.append((i / 100, j / 100))
        i = j
    else: i += 1
for k, q in ((5.0, 5.28), (21.12, 21.19), (29.28, 29.36), (38.72, 38.8), (45.52, 45.6), (55.28, 55.35)):   # raccords entre deux parties enregistrées : coupe forcée
    k, q = k / TEMPO, q / TEMPO
    if not any(a < q + .05 and b > k - .05 for a, b in S): S.append((k - .02, q - .01))
S.sort()
def camera(f, bouts):   # voix prise par la caméra-piéton : bande étroite, micro saturé, vent et souffle
    v = lire(f, 'loudnorm=I=-15:TP=-2'); r = np.concatenate([rampe(v[int(a * SR):int(b * SR)], .02) for a, b in bouts]); r.astype(np.float32).tofile('tmp/k.f32')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/k.f32', '-f', 'lavfi', '-i', 'anoisesrc=color=brown:amplitude=0.5:r=48000:d=12', '-f', 'lavfi', '-i', 'anoisesrc=color=pink:amplitude=0.05:r=48000:d=12', '-filter_complex',
      '[0]highpass=f=260,lowpass=f=4300,equalizer=f=1500:t=q:w=1.0:g=4,volume=2.0,asoftclip=type=tanh:threshold=0.72,aecho=0.9:0.55:17|31:0.22|0.13,acompressor=threshold=0.1:ratio=4[v];[1]highpass=f=90,lowpass=f=420,volume=0.16,tremolo=f=3.1:d=0.6[w];[2]highpass=f=700,lowpass=f=5200,volume=0.35[s];[v][w][s]amix=inputs=3:normalize=0:duration=first,acrusher=bits=11:mix=0.25,loudnorm=I=-14:TP=-2', '-ac', '1', '-ar', str(SR), 'tmp/k.wav'], check=True)
    q = lire('tmp/k.wav')[:len(r)]; return rampe(np.pad(q, (0, len(r) - len(q))), .02)
def cale2(M, bouts):
    o = []; 
    for w, a, b in M:
        p = 0
        for u, v in bouts:
            if u <= a <= v: o.append([w, p + a - u, p + min(b, v) - u]); break
            p += v - u
    return o
BC = [(.10, 2.16), (3.40, 4.44), (5.17, 7.42)]; MC = [('AAAH!', .16, .84), ('My', .96, 1.3), ('eyes!', 1.36, 2.12), ('My', 3.44, 3.66), ('eyes!', 3.68, 4.4), ('He', 5.2, 5.42), ('nearly', 5.44, 5.86), ('took', 5.88, 6.1), ('my', 6.12, 6.38), ('eyes', 6.4, 6.78), ('out!', 6.8, 7.3)]
BM = [(.05, .77), (.95, 1.74), (2.06, 3.62)]; MM = [('Breathe!', .08, .72), ('Breathe!', .96, 1.72), ('I', 2.08, 2.22), ('know,', 2.24, 2.6), ('I', 2.72, 2.86), ('know!', 2.88, 3.6)]
PLUS = {5.0: ('cri', camera('audio/cri_a.mp3', BC), cale2(MC, BC), .10, .22), 38.72: ('molly', camera('audio/molly_a.mp3', BM), cale2(MM, BM), .10, .24)}
PARA = {21.12: .22, 29.28: .26, 45.52: .45, 55.28: .26}; NORMAL = float(os.environ.get('SIL', '.15'))
DEB = nc / SR + .10; parts = [c, np.zeros(int(.10 * SR), np.float32)]; pos = DEB; carte = []; lev = {}; der = max(0, W[0][1] - .06)
def ajoute(a, b):
    global pos
    s = rampe(n[int(a * SR):int(b * SR)], .01); parts.append(s); carte.append((a, b, pos)); pos += len(s) / SR
def vide(d):
    global pos
    k = int(max(0, d) * SR); parts.append(np.zeros(k, np.float32)); pos += k / SR
FINV = [s for s in S if s[0] > W[-1][1]]; FINV = FINV[0][0] + .06 if FINV else len(n) / SR
for a, b in S:
    if a <= der or a > FINV - .1: continue
    k0 = next((k for k in PLUS if a - .1 < k / TEMPO < b + .1), None); d = min(b - a, next((v for k, v in PARA.items() if a - .1 < k / TEMPO < b + .1), NORMAL)); ajoute(der, a + .06)
    if k0 is not None:
        nom, sig, M, av, ap = PLUS.pop(k0); vide(av); lev[nom] = (pos, sig, M); parts.append(sig); pos += len(sig) / SR; vide(ap)
    else: vide(d - .10)
    der = b - .04
ajoute(der, FINV); assert not PLUS, PLUS.keys()
def cale(q):
    for a, b, p in carte:
        if q < a: return p
        if q <= b: return p + q - a
    return carte[-1][2] + carte[-1][1] - carte[-1][0]
N3 = [[w, round(cale(a), 3), round(max(cale(b), cale(a) + .05), 3)] for w, a, b in W]
for nom, (p, sig, M) in lev.items():
    k = next(k for k, q in enumerate(N3) if q[1] > p - .02); N3 = N3[:k] + [[w, round(p + a, 3), round(p + b, 3)] for w, a, b in M] + N3[k:]
v = np.concatenate(parts); mots += N3
for k in range(len(mots) - 1): mots[k][2] = min(mots[k][2], mots[k + 1][1])
v.astype(np.float32).tofile('tmp/v.f32'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
R = {'crochet': seg, 'fin_crochet': round(nc / SR, 3), 'narration': round(DEB, 3), 'fin': round(len(v) / SR, 3)}; L = {}
for nom, (p, sig, M) in lev.items():
    R[nom] = [round(p, 3), round(p + len(sig) / SR, 3)]; he = SR // 60; env = [float(np.sqrt(np.mean(sig[k:k + he] ** 2))) for k in range(0, len(sig) - he, he)]; m = max(env); L[nom] = {'mots': [[w, round(p + a, 3), round(p + b, 3)] for w, a, b in M], 'env': [round(min(1.15, q / m * 1.15), 3) for q in env], 't0': round(p, 3)}
json.dump(mots, open('audio/mots.json', 'w'), indent=0); json.dump(R, open('audio/reperes.json', 'w')); json.dump(L, open('../moteur/spray_levres.json', 'w'))
print(json.dumps(R)); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots))
