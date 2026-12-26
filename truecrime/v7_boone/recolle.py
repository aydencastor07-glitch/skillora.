"""recolle.py debut fichier ... : remplace des images de anim3d.mp4 (rendu complet tmp/c0..c3) par des scènes refaites, à l'image près"""
import subprocess, sys
N = 1581; a = sys.argv[1:]; mod = [(int(a[i]), a[i + 1]) for i in range(0, len(a), 2)]; C = [(0, 396), (396, 395), (791, 395), (1186, 395)]
def nb(f): return int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
src = [f'tmp/c{i}.mp4' for i in range(4)] + [f for _, f in mod]; plan = [None] * N
for i, (d, n) in enumerate(C):
    for k in range(n): plan[d + k] = (i, k)
for j, (d, f) in enumerate(mod):
    for k in range(nb(f)): plan[d + k] = (4 + j, k)
seg = []
for s, k in plan:
    if seg and seg[-1][0] == s and seg[-1][2] == k: seg[-1][2] = k + 1
    else: seg.append([s, k, k + 1])
fc = [f'[{s}:v]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[g{i}]' for i, (s, x, y) in enumerate(seg)]
use = {}
for i, (s, x, y) in enumerate(seg): use.setdefault(s, []).append(i)
pre = []
for s, l in use.items():
    pre.append(f'[{s}:v]split={len(l)}' + ''.join(f'[i{i}]' for i in l)); 
    for i in l: fc[i] = fc[i].replace(f'[{s}:v]', f'[i{i}]', 1)
fc = pre + fc + [''.join(f'[g{i}]' for i in range(len(seg))) + f'concat=n={len(seg)}:v=1[v]']
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + [z for f in src for z in ('-i', f)] + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'anim3d.mp4'], check=True); print(nb('anim3d.mp4'), seg)
