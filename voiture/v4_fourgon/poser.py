#!/usr/bin/env python3
# Voix posée : on ne touche pas à la vitesse ; on raccourcit seulement les silences trop longs (petites pauses gardées).
import json, os, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FIN_PHRASE, DANS = 0.36, 0.22            # pause max après . ? ! : / ailleurs
w = [x for x in json.load(open('audio/stt_brut.json'))['words'] if x['type'] == 'word']
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'audio/voix_brute.mp3']))
coupes = []                              # (début, fin) à enlever, au milieu du silence
for a, b in zip(w, w[1:]):
    g = b['start'] - a['end']; mx = FIN_PHRASE if a['text'].rstrip('"')[-1] in '.?!:' else DANS
    if g > mx:
        m = (a['end'] + b['start']) / 2; e = (g - mx) / 2; coupes.append((m - e, m + e))
seg, t = [], 0.0
for a, b in coupes: seg.append((t, a)); t = b
seg.append((t, min(dur, w[-1]['end'] + 0.25)))
fc = ''.join('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.3f:d=0.01[s%d];' % (a, b, max(0, b - a - 0.01), i) for i, (a, b) in enumerate(seg))
fc += ''.join('[s%d]' % i for i in range(len(seg))) + 'concat=n=%d:v=0:a=1[a]' % len(seg)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'audio/voix_brute.mp3', '-filter_complex', fc, '-map', '[a]', '-b:a', '192k', 'audio/voix.mp3'], check=True)
def dep(x): return x - sum(max(0, min(x, b) - a) for a, b in coupes)
json.dump([[m['text'], round(dep(m['start']), 3), round(dep(m['end']), 3)] for m in w], open('audio/mots.json', 'w'))
print('avant', round(dur, 2), 'après', round(dep(seg[-1][1]), 2), 'silences raccourcis', len(coupes))
