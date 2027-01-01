#!/usr/bin/env python3
"""Recolle les morceaux rendus (tmp/m) en anim3d.mp4 ; les passages refaits (04b, 05c…) remplacent les anciens image par image."""
import subprocess, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BASE = {'00': 0, '01': 162, '02': 351, '03': 590, '04': 786, '05': 1035, '06': 1282, '07': 1506, '08': 1725, '09': 1921}
REPRIS = {'02b': 381, '03b': 706, '04b': 786, '05c': 1099, '05d': 1199, '05b': 1219, '06b': 1407, '09b': 1957}
n = lambda a: int(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'json', f'tmp/m/a{a}.mp4']))['streams'][0]['nb_read_frames'])
img = {}
for D in (BASE, REPRIS):
    for a, d in D.items():
        for i in range(n(a)): img[d + i] = (a, i)
T = max(img) + 1; assert all(i in img for i in range(T)), 'image manquante'
seg = []
for i in range(T):
    a, j = img[i]
    if seg and seg[-1][0] == a and seg[-1][2] == j: seg[-1][2] += 1
    else: seg.append([a, j, j + 1])
e, f = [], ''
for k, (a, x, y) in enumerate(seg): e += ['-i', f'tmp/m/a{a}.mp4']; f += f'[{k}:v]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[s{k}];'
f += ''.join(f'[s{k}]' for k in range(len(seg))) + f'concat=n={len(seg)}:v=1[v]'
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *e, '-filter_complex', f, '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', 'anim3d.mp4'])
print(T, 'images', T / 30, 's', seg)
