#!/usr/bin/env python3
"""Plan animé à partir d'une image 3D : zoom/panoramique, tremblement, et bulle
« vraie photo » reliée par une flèche à la tête du personnage (elle suit la tête).

Usage en module :
    rendu_plan(image, sortie, duree, z0, z1, centre0, centre1, bulles=[...], shake=0)
    bulle = dict(photo='img/photo.png', tete=(0.50, 0.30), nom='GAVIN COLLINS', cote=1)
      tete = position de la tête dans l'IMAGE source (fractions largeur/hauteur)
"""
import math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'


def _ease(t):
    return t * t * (3 - 2 * t)


def _photo_ronde(chemin, d):
    p = Image.open(chemin).convert('RGBA').resize((d, d), Image.LANCZOS)
    m = Image.new('L', (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
    o = Image.new('RGBA', (d, d), (0, 0, 0, 0)); o.paste(p, (0, 0), m)
    return o


def _dessine_bulle(img, hx, hy, b, apparition):
    """hx, hy : tête à l'écran. Bulle au-dessus, flèche vers le haut de la tête."""
    if apparition <= 0:
        return
    s = 0.6 + 0.4 * min(1, apparition) + 0.08 * math.sin(min(1, apparition) * math.pi)   # petit rebond
    d = int(250 * s); ring = max(6, int(11 * s))
    cote = b.get('cote', 1)
    MIN_Y = 330                                    # centre de bulle pas trop haut (place pour le nom au-dessus)
    ECART = b.get('dy', 340)                       # distance moyenne bulle -> tête (ni collée, ni trop loin)
    bx = hx + cote * b.get('dx', 90); by = hy - ECART
    if by < MIN_Y:                                 # pas de place au-dessus : la bulle part en diagonale sur le côté
        by = MIN_Y; reste = ECART - (hy - MIN_Y)
        bx = hx + cote * max(b.get('dx', 90), min(330, reste + 150))
        if bx > W - d / 2 - 30 or bx < d / 2 + 30: bx = hx - cote * max(b.get('dx', 90), min(330, reste + 150))
    bx = max(d / 2 + 30, min(W - d / 2 - 30, bx))
    dr = ImageDraw.Draw(img)
    # flèche : du bas de la bulle vers le haut de la tête
    vx, vy = hx - bx, (hy - b.get('marge', 95)) - by
    L = math.hypot(vx, vy) or 1; ux, uy = vx / L, vy / L
    x0, y0 = bx + ux * (d / 2 + ring), by + uy * (d / 2 + ring)
    x1, y1 = hx - ux * 0, hy - b.get('marge', 95)
    for w, col in ((13, (0, 0, 0, 120)), (7, (255, 255, 255, 255))):
        dr.line((x0, y0, x1, y1), fill=col, width=w)
    dr.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=(255, 255, 255, 255), outline=(0, 0, 0, 120))
    # anneau + photo
    dr.ellipse((bx - d / 2 - ring - 4, by - d / 2 - ring - 4, bx + d / 2 + ring + 4, by + d / 2 + ring + 4), fill=(0, 0, 0, 120))
    dr.ellipse((bx - d / 2 - ring, by - d / 2 - ring, bx + d / 2 + ring, by + d / 2 + ring), fill=b.get('couleur', (255, 255, 255, 255)))
    ph = _photo_ronde(b['photo'], d); img.alpha_composite(ph, (int(bx - d / 2), int(by - d / 2)))
    # étiquette du nom sous la bulle
    if b.get('nom'):
        f = ImageFont.truetype(FONT, int(40 * s))
        tw = dr.textlength(b['nom'], font=f); ty = by - d / 2 - ring - 66 * s
        dr.rounded_rectangle((bx - tw / 2 - 18, ty, bx + tw / 2 + 18, ty + 56 * s), radius=14, fill=b.get('fond_nom', (220, 30, 40, 255)))
        dr.text((bx - tw / 2, ty + 6 * s), b['nom'], font=f, fill=(255, 255, 255, 255))


def rendu_plan(image, sortie, duree, z0=1.0, z1=1.12, c0=(0.5, 0.5), c1=(0.5, 0.5), bulles=(), shake=0.0, flash=0.0):
    src = Image.open(image).convert('RGB')
    sw, sh = src.size
    base = max(W / sw, H / sh)          # échelle pour couvrir 1080x1920
    n = max(1, round(duree * FPS))
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H),
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', sortie],
                          stdin=subprocess.PIPE)
    for i in range(n):
        t = i / max(1, n - 1); e = _ease(t)
        z = z0 + (z1 - z0) * e
        cx = c0[0] + (c1[0] - c0[0]) * e; cy = c0[1] + (c1[1] - c0[1]) * e
        k = base * z                        # pixels écran par pixel source
        cw, ch = W / k, H / k
        jx = shake * (math.sin(i * 1.7) * 9 + math.sin(i * 3.1) * 5)
        jy = shake * (math.cos(i * 2.3) * 8 + math.sin(i * 1.3) * 4)
        x0 = min(max(cx * sw - cw / 2 + jx / k, 0), sw - cw); y0 = min(max(cy * sh - ch / 2 + jy / k, 0), sh - ch)
        fr = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert('RGBA')
        for b in bulles:
            hx = (b['tete'][0] * sw - x0) * k; hy = (b['tete'][1] * sh - y0) * k
            _dessine_bulle(fr, hx, hy, b, (i / FPS - b.get('t0', 0.15)) / 0.25)
        if flash and i / FPS < flash:
            a = int(230 * (1 - (i / FPS) / flash)); fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, a)))
        ff.stdin.write(fr.convert('RGB').tobytes())
    ff.stdin.close(); ff.wait()
    return n / FPS
