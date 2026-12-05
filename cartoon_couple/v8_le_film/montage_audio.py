#!/usr/bin/env python3
"""V8 : voix de l'homme (pauses raccourcies, « fucking » accentués) + répliques de la copine (voix féminine avec émotion)
+ bruitages (ronflement cochon, ronflement bête). Sortie : voix_complete.wav + mots_horodates.json (repères de mots recalculés)."""
import json, subprocess, sys, wave, numpy as np
d = sys.argv[1] if len(sys.argv) > 1 else '.'
SR = 44100
def load(f):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, '<i2').astype(np.float32) / 32768
H = load(d + '/voix_brute.flac')
W = {k: load(f'{d}/w/w{k}.mp3') for k in (1, 2, 3)}
_c = lambda a, b: W[1][int(a * SR):int(b * SR)]
W[1] = np.concatenate([_c(0, .6), _c(1.05, 2.5), _c(3.15, 5.1)])
SFX = {k: load(f'{d}/w/s{k}.mp3') for k in (21, 22)}
man = [m for m in json.load(open(d + '/stt_brute.json'))['words'] if m['type'] == 'word']
# répliques de la copine (texte + repères whisper dans chaque clip)
WW = {1: [("Wait,", 0.0, .5), ("who's", .65, 1.61), ("that", 1.61, 1.79), ("guy?", 1.79, 1.99), ("Why", 2.12, 2.88), ("is", 2.88, 3.1), ("everyone", 3.1, 3.32), ("crying?", 3.32, 3.9)],
      2: [("Let's", .68, .98), ("watch", .98, 1.16), ("it", 1.16, 1.36), ("again", 1.36, 1.54), ("tomorrow.", 1.54, 1.94)],
      3: [("You", 0.0, .26), ("watched", .26, .54), ("it", .54, .84), ("without", .84, 1.18), ("me?", 1.18, 1.88)]}
# mots de l'homme remplacés par la copine : « Wait … tomorrow. » et « You watched it without me? »
idx = {i: m['text'] for i, m in enumerate(man)}
def find(seq, start=0):
    for i in range(start, len(man)):
        if [x['text'].strip('"?.,!').lower() for x in man[i:i + len(seq)]] == seq: return i
    raise SystemExit('introuvable ' + str(seq))
a1 = find(['wait']); a2 = find(['tomorrow'], a1)
b1 = find(['you', 'watched'], a2); b2 = find(['me'], b1)
TEMPO = 1.15; GAP = 0.22; MAXG = 0.34
out = []; words = []; t = 0.0
def put(x, ws=(), gain=1.0, rate=1.0):
    global t
    if rate != 1.0:
        n = int(len(x) / rate); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)  # (n'utilisé que pour silences)
    for w, s, e in ws: words.append({'text': w, 'start': round(t + s, 3), 'end': round(t + e, 3), 'type': 'word'})
    out.append(x * gain); t += len(x) / SR
def sil(sec): put(np.zeros(int(sec * SR)))
def tempo(x):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', '-f', 'f32le', '-'], input=x.astype('<f4').tobytes(), capture_output=True)
    return np.frombuffer(p.stdout, '<f4')
def man_run(i0, i1):
    """mots i0..i1 de l'homme, pauses limitées à MAXG, accéléré ×TEMPO, « fucking » +5 dB"""
    for i in range(i0, i1 + 1):
        m = man[i]; s = m['start']; e = m['end']
        if i > i0:
            g = s - man[i - 1]['end']
            if g > 0: sil(min(g, MAXG))
        seg = H[int(s * SR):int(e * SR)].copy()
        if 'fuck' in m['text'].lower(): seg *= 1.8
        dur = len(seg) / SR
        words.append({'text': m['text'], 'start': round(t, 3), 'end': round(t + dur, 3), 'type': 'word'})
        out.append(seg); globals()['t'] = t + dur
pig = find(['pig']); animal = find(['animal'])
sil(0.08)
man_run(0, pig); snore_at = t; sil(0.7)                    # ronflement cochon par-dessus
man_run(pig + 1, a1 - 1); sil(GAP)
put(W[1], WW[1]); sil(0.15)
put(W[2][int(0.0 * SR):], WW[2]); sil(GAP)
man_run(a2 + 1, animal); beast_at = t; sil(0.9)            # ronflement bête
man_run(animal + 1, b1 - 1); sil(GAP)
put(W[3], WW[3], gain=1.1); sil(0.25)
man_run(b2 + 1, len(man) - 1); sil(0.12)
y = np.concatenate(out)
def mix(s, at, g):
    a = int(at * SR); L = min(len(s), len(y) - a); y[a:a + L] += s[:L] * g
mix(SFX[21], snore_at - 0.15, 0.55); mix(SFX[22], beast_at - 0.1, 0.6)
y = np.clip(y, -1, 1)
y = tempo(y)
for w in words: w['start'] = round(w['start'] / TEMPO, 3); w['end'] = round(w['end'] / TEMPO, 3)
w = wave.open(d + '/voix_complete.wav', 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
json.dump({'words': words}, open(d + '/mots_horodates.json', 'w'))
print('durée', round(len(y) / SR, 2), 'mots', len(words))
