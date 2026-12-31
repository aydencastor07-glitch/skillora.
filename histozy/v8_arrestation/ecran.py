# Images de la vidéo de surveillance projetée au tableau : rendu (t >= 100) puis recadrage en bande et textes → truecrime/moteur/img/ar/c_000..023.jpg
import subprocess, os, glob, shutil
from PIL import Image, ImageDraw, ImageFont
M = '/home/user/skillora./truecrime/moteur'; T = '/home/user/skillora./histozy/v8_arrestation/tmp/ec'; os.makedirs(T, exist_ok=True); os.makedirs(M + '/img/ar', exist_ok=True)
TS = [round(120.48 + i / 30, 3) for i in range(23)] + [125.5]
P = [subprocess.Popen(['node', 'render.js', 'arrestation.html', f'{T}/e{j}.mp4'], cwd=M, env={**os.environ, 'PREVIEW': ','.join(map(str, TS[j::3]))}, stdout=subprocess.DEVNULL) for j in range(3)]
[p.wait() for p in P]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 26)
for i, t in enumerate(TS):
    im = Image.open(glob.glob(f'{T}/e*_{t}.jpg')[0]).convert('RGB'); cy = 900 if i < 23 else 870; im = im.crop((0, cy - 283, 1080, cy + 282)); g = ImageDraw.Draw(im); s = 11 if i < 23 else 16
    g.text((28, 22), f'CAM 04  REAR YARD   08:41:{s}', font=F, fill=(238, 246, 242), stroke_width=2, stroke_fill=(0, 0, 0)); g.text((980, 22), 'REC', font=F, fill=(238, 246, 242), stroke_width=2, stroke_fill=(0, 0, 0)); g.ellipse((950, 28, 968, 46), fill=(255, 59, 46)); im.save(f'{M}/img/ar/c_{i:03d}.jpg', quality=93)
