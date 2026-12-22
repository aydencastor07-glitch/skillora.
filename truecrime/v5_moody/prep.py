#!/usr/bin/env python3
"""Vraie vidéo -> tmp/clean.mp4 : sous-titres d'origine effacés (inpainting), image en MIROIR, badge « CRIMINALS » seul."""
import os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('tmp', exist_ok=True)
W, H = 576, 1024
badge = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(badge)
f = ImageFont.truetype('../../temu/fonts/BebasNeue-Regular.ttf', 52)
box = (W - 251, 117, W - 82, 267)                     # l'ancien logo, vu en miroir
d.rectangle(box, fill=(8, 8, 8, 255))
bb = f.getbbox('CRIMINALS'); d.text(((box[0] + box[2] - (bb[2] - bb[0])) / 2 - bb[0], (box[1] + box[3] - (bb[3] - bb[1])) / 2 - bb[1]), 'CRIMINALS', font=f, fill=(255, 255, 255, 255))
B = np.array(badge); Ba = B[..., 3:] / 255.0; Bc = B[..., 2::-1]
dec = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', 'src/orig.mp4', '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H), '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', 'tmp/clean.mp4'], stdin=subprocess.PIPE)
n = k = 0
while True:
    brut = dec.stdout.read(W * H * 3)
    if len(brut) < W * H * 3: break
    im = np.frombuffer(brut, np.uint8).reshape(H, W, 3).copy()
    roi = im[640:780]                                   # zone des sous-titres d'origine
    noir = cv2.dilate((roi.max(axis=2) < 12).astype(np.uint8), np.ones((9, 9), np.uint8))
    texte = ((roi.min(axis=2) > 185) & (noir > 0)).astype(np.uint8)       # lettres blanches collées à du noir pur
    gros = cv2.dilate(texte, np.ones((17, 33), np.uint8))
    nb, lab, st, _ = cv2.connectedComponentsWithStats(gros)
    mask = np.zeros((H, W), np.uint8)
    for i in range(1, nb):
        x, y, w, h, a = st[i]
        if w < 90 or abs((x + w / 2) - W / 2) > 60 or (texte[lab == i]).sum() < 150: continue
        mask[640 + max(0, y - 4):640 + y + h + 4, max(0, x - 4):x + w + 4] = 255
    if mask.any(): im = cv2.inpaint(im, mask, 6, cv2.INPAINT_TELEA); k += 1
    im = cv2.flip(im, 1)
    im = (im * (1 - Ba) + Bc * Ba).astype(np.uint8)
    ff.stdin.write(im.tobytes()); n += 1
ff.stdin.close(); ff.wait(); print('images', n, 'avec sous-titres effacés', k)
