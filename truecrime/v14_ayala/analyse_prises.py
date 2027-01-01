"""Repères des prises : durée, débit, hauteur, silences. usage : analyse_prises.py a b"""
import json, sys, subprocess, numpy as np
for k in sys.argv[1:]:
    W = json.load(open(f'audio/stt_{k}.json'))['mots']; SR = 16000
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/prise_{k}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); F = []
    for i in range(0, len(x) - 800, 320):
        s = x[i:i + 800]
        if np.sqrt(np.mean(s ** 2)) < .03: continue
        s = s - s.mean(); c = np.correlate(s, s, 'full')[799:]; a, b = SR // 300, SR // 70; p = a + int(np.argmax(c[a:b]))
        if c[p] > .5 * c[0]: F.append((i / SR, SR / p))
    f = np.array([q for _, q in F]); print(k, '%.1f s, %d mots, %.0f mots/min, hauteur %.0f Hz (10-90 %% : %.0f-%.0f)' % (len(x) / SR, len(W), len(W) / (W[-1][2] - W[0][1]) * 60, np.median(f), np.percentile(f, 10), np.percentile(f, 90)))
    print(' '.join('%s@%.2f' % (w, a) for w, a, b in W))
    d = 0
    for i, (w, a, b) in enumerate(W):
        if w[-1] in '.?!':
            q = [z for t, z in F if W[d][1] <= t <= b]; print('   %s : %.0f' % (' '.join(m[0] for m in W[d:i + 1]), np.median(q) if q else 0), end=' |'); d = i + 1
    print()
