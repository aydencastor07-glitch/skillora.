#!/usr/bin/env python3
"""Recolle les morceaux rendus (nom = numéro de la 1re image) en anim3d.mp4 ; un morceau « NNNN_x.mp4 » refait remplace les images d'origine. usage : assembler.py dossier"""
import subprocess, os, sys, json
D = sys.argv[1]; ICI = os.path.dirname(os.path.abspath(__file__)); N = 1973
n = lambda f: int(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'json', f]))['streams'][0]['nb_read_packets'])
img = {}
for f in sorted((x for x in os.listdir(D) if x.endswith('.mp4')), key=lambda x: (len(x), x)):
    d = int(f[:4]); [img.__setitem__(d + i, (f, i)) for i in range(n(os.path.join(D, f)))]
manque = [i for i in range(N) if i not in img]; assert not manque, ('images manquantes', manque[0], len(manque))
seg = []
for i in range(N):
    a, j = img[i]
    if seg and seg[-1][0] == a and seg[-1][2] == j: seg[-1][2] += 1
    else: seg.append([a, j, j + 1])
e, f = [], ''
for k, (a, x, y) in enumerate(seg): e += ['-i', os.path.join(D, a)]; f += f'[{k}:v]trim=start_frame={x}:end_frame={y},setpts=PTS-STARTPTS[s{k}];'
f += ''.join(f'[s{k}]' for k in range(len(seg))) + f'concat=n={len(seg)}:v=1[v]'
subprocess.check_call(['ffmpeg', '-v', 'error', '-y', *e, '-filter_complex', f, '-map', '[v]', '-r', '30', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', os.path.join(ICI, 'anim3d.mp4')]); print(N, 'images', seg)
