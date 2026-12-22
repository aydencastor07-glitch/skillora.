# Coupe les pauses de la voix (max 0,09 s entre deux mots) et accélère légèrement ; recalcule les temps des mots.
import json, subprocess, sys
MAXI, VIT, MARGE = 0.09, 1.08, 0.035
d = json.load(open('audio/stt_brut.json'))
M = [[x['text'], x['start'], x['end']] for x in d['words'] if x['type'] == 'word']
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'audio/voix_brute.mp3']))
seg, mots, t = [], [], 0.0
a = max(0, M[0][1] - MARGE); cur = a
for i, (w, s, e) in enumerate(M):
    if i + 1 < len(M):
        gap = M[i + 1][1] - e
        if gap > MAXI + 0.02:            # on coupe le silence
            b = e + MARGE + MAXI / 2; seg.append((cur, b)); cur = M[i + 1][1] - MARGE - MAXI / 2
    else:
        seg.append((cur, min(dur, e + 0.12)))
def conv(x):
    acc = 0.0
    for s0, s1 in seg:
        if x <= s1: return (acc + max(0, x - s0)) / VIT
        acc += s1 - s0
    return acc / VIT
mots = [[w, round(conv(s), 3), round(conv(e), 3)] for w, s, e in M]
json.dump(mots, open('audio/mots.json', 'w'))
fc = ''.join('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st=%.3f:d=0.008[s%d];' % (s0, s1, s1 - s0 - 0.008, i) for i, (s0, s1) in enumerate(seg))
fc += ''.join('[s%d]' % i for i in range(len(seg))) + 'concat=n=%d:v=0:a=1,atempo=%.3f[a]' % (len(seg), VIT)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'audio/voix_brute.mp3', '-filter_complex', fc, '-map', '[a]', '-b:a', '192k', 'audio/voix.mp3'], check=True)
print('avant', round(dur, 1), 'après', subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'audio/voix.mp3']).decode().strip(), 'coupes', len(seg) - 1)
