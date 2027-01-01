#!/usr/bin/env python3
"""Voix v14 (Ayala) : prise A (réglage Aileen), silences réglés (0,29 s entre phrases, 0,42 s entre parties), jamais accélérée, + 2 trous où l'on entend le vrai juge. Sorties : audio/voix.wav, audio/mots.json, audio/reperes.json"""
import json, os, subprocess, re, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True); SR = 48000
TEXTE = """Watch his smile. | A million dollar bond. He laughs. A second million. Still laughing. But the third? Watch his face at the end. |
This is Enrique. He's eighteen. He has drugs at home. His mother destroys them. He shoves her. So she calls the police. |
The police arrive. They grab him. He slips out of their hands. And he gets a kitchen knife. One officer is stabbed. Then a second. Then a third. They use a taser. It doesn't stop him. He escapes through the bedroom window. |
Outside, a car. A man at the wheel. And a child inside. He wants that car. Police say he tries to stab the man too. They find him a quarter of a mile away. All three officers survive. |
The next day, he's in front of a judge. In handcuffs. And he's smiling. The first million. The second. And the third. |
$3,255,000. He's not laughing now. He could get life in prison. | His mother just wanted help. So, would you call the police on your own son?"""
TROU = {0: 2.90, 5: 1.72}     # après la partie 0 et la partie 5 : vrai son du juge
n = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/prise_a.mp3', '-af', 'loudnorm=I=-15:TP=-2', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy()
W = json.load(open('audio/stt_a.json'))['mots']
# texte du script -> mots transcrits (chiffres regroupés)
M = []; i = 0
for p, bloc in enumerate(TEXTE.split('|')):
    for w in bloc.split():
        if w.startswith('$'): a, b = W[i][1], W[i + 3][2]; i += 4
        else:
            assert re.sub(r'\W', '', w.lower()).replace('eighteen', '18') == re.sub(r'\W', '', W[i][0].lower()), (w, W[i]); a, b = W[i][1], W[i][2]; i += 1
        M.append([w, a, b, p])
assert i == len(W)
h = SR // 200; e = np.array([np.sqrt(np.mean(n[i:i + h] ** 2)) for i in range(0, len(n) - h, h)])
def bords(a, b):
    i, j = max(0, int((a - .12) * 200)), int((b + .10) * 200); m = e[i:j] < 10 ** (-42 / 20); best = (0, 0); k = 0
    while k < len(m):
        if m[k]:
            q = k
            while q < len(m) and m[q]: q += 1
            if q - k > best[1] - best[0]: best = (k, q)
            k = q
        else: k += 1
    return ((i + best[0]) / 200, (i + best[1]) / 200) if best[1] - best[0] > 12 else None
def rampe(s, d=.008): s = s.copy(); k = int(d * SR); s[:k] *= np.linspace(0, 1, k); s[-k:] *= np.linspace(1, 0, k); return s
parts = [np.zeros(int(.10 * SR), np.float32)]; pos = .10; mots = []; der = max(0, np.where(np.abs(n) > .02)[0][0] / SR - .01); bloc = [M[0]]; log = []; trous = []
def pousse(fin):
    global pos
    s = rampe(n[int(der * SR):int(fin * SR)]); parts.append(s)
    for w, a, b, _ in bloc: mots.append([w, round(max(0, pos + a - der), 3), round(pos + min(b, fin) - der, 3)])
    pos += len(s) / SR
for k in range(1, len(M)):
    p, c = M[k - 1], M[k]; part = c[3] != p[3]; b = bords(p[2], c[1]) if p[0][-1] not in '.?' or p[2] - p[1] < .12 else bords(p[1] + .22, c[2] - .05)
    if b: p[2] = min(p[2], b[0]); c[1] = max(c[1], b[1] - .01) if c[1] < b[1] else c[1]; bloc[-1][2] = p[2]
    if not b:
        if p[0][-1] in '.?': print('pas de silence', p[0], c[0])
        bloc.append(c); continue
    d0 = b[1] - b[0]; cible = .42 if part else .29 if p[0][-1] in '.?!' else .20
    d = min(d0, cible) if not part else cible; g = min(.05, min(d0, d) / 2); pousse(b[0] + g); vide = max(0, d - 2 * g)
    if part and p[3] in TROU: trous.append([round(pos, 3), round(pos + TROU[p[3]], 3)]); vide = TROU[p[3]]
    vide = int(vide * SR); parts.append(np.zeros(vide, np.float32)); pos += vide / SR; der = b[1] - g; bloc = [c]; log.append((p[0], c[0], round(d0, 2), round(d, 2)))
pousse(np.where(np.abs(n) > .012)[0][-1] / SR + .04)
v = np.concatenate(parts); v.astype(np.float32).tofile('tmp/v.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'tmp/v.f32', 'audio/voix.wav'], check=True)
json.dump(mots, open('audio/mots.json', 'w'), indent=0); fin = len(v) / SR + .06
json.dump({'trous': trous, 'fin': round(fin, 3)}, open('audio/reperes.json', 'w'))
par = pos - sum(TROU.values()) - .1
print('fin %.2f s, voix %.2f s, %d mots, %.0f mots/min, trous %s' % (fin, par, len(mots), 176 / par * 60, trous)); print(' '.join('%s@%.2f' % (w, a) for w, a, b in mots)); print([l for l in log if l[2] > .33 or l[2] < .2])
