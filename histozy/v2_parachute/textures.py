#!/usr/bin/env python3
"""Textures du ciel de la vidéo parachute : campagne anglaise vue d'avion (champs, haies, bois, villages) et cumulus calculés en volume. Tout est fabriqué ici, aucun service payant."""
import os, sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'truecrime', 'moteur', 'img', 'hz')
def bruit(n, ech, oct=5, graine=1, per=0.5):
    r = np.random.default_rng(graine); o = np.zeros((n, n), np.float32); a = 1; s = 0
    for k in range(oct):
        m = max(2, int(n / ech * 2 ** k)); g = r.random((m + 3, m + 3)).astype(np.float32); y = np.linspace(1, m + 1, n, endpoint=False)
        yy, xx = np.meshgrid(y, y, indexing='ij'); o += a * nd.map_coordinates(g, [yy, xx], order=2, mode='nearest'); s += a; a *= per
        if m * 2 > n: break
    return o / s
def sol(N=4096, graine=11):
    R = random.Random(graine); G = np.random.default_rng(graine)
    def aire(p): return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2
    def coupe(p, amp=.2):
        L = [(math.dist(p[i], p[(i + 1) % len(p)]), i) for i in range(len(p))]; _, i = max(L); a, b = p[i], p[(i + 1) % len(p)]; u = R.uniform(.36, .64); c = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); an = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2 + R.gauss(0, amp); n = (-math.sin(an), math.cos(an))
        s = [(q[0] - c[0]) * n[0] + (q[1] - c[1]) * n[1] for q in p]; A, B, X = [], [], []
        for k in range(len(p)):
            q, r, x, y = p[k], p[(k + 1) % len(p)], s[k], s[(k + 1) % len(p)]
            (A if x >= 0 else B).append(q)
            if x * y < 0: t = x / (x - y); m = (q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t); A.append(m); B.append(m); X.append(m)
        return A, B, X
    m = 300; blocs = [[(-m, -m), (N + m, -m), (N + m, N + m), (-m, N + m)]]; routes = []
    while True:
        blocs.sort(key=aire); p = blocs[-1]
        if aire(p) < 1.05e6: break
        blocs.pop(); a, b, x = coupe(p, .3); blocs += [q for q in (a, b) if len(q) > 2]
        if len(x) == 2: routes.append(x)
    champs, haies = [], []
    for p in blocs:
        L = [p]
        while L:
            q = L.pop(); lim = R.choice([2.4e4, 3.8e4, 6e4, 9e4])
            if aire(q) < lim: champs.append(q); continue
            a, b, x = coupe(q, .13); L += [z for z in (a, b) if len(z) > 2]
            if len(x) == 2: haies.append(x)
    PAL = [((92, 118, 52), 22), ((108, 132, 62), 18), ((74, 101, 46), 15), ((128, 142, 74), 9), ((186, 168, 104), 14), ((204, 184, 122), 8), ((150, 128, 88), 7), ((118, 96, 70), 5), ((222, 206, 70), 1.2), ((64, 88, 44), 6)]
    im = Image.new('RGB', (N, N), (96, 118, 56)); d = ImageDraw.Draw(im); idm = Image.new('I', (N, N), 0); di = ImageDraw.Draw(idm); par = [(0, 0, 0, 0)]; bois = Image.new('L', (N, N), 0); db = ImageDraw.Draw(bois)
    for k, p in enumerate(champs, 1):
        c = R.choices([x[0] for x in PAL], [x[1] for x in PAL])[0]; v = R.uniform(.86, 1.14); d.polygon(p, fill=tuple(int(min(255, x * v * R.uniform(.96, 1.04))) for x in c)); di.polygon(p, fill=k)
        L = [(math.dist(p[i], p[(i + 1) % len(p)]), i) for i in range(len(p))]; _, i = max(L); a, b = p[i], p[(i + 1) % len(p)]; par.append((math.atan2(b[1] - a[1], b[0] - a[0]), R.uniform(9, 17), R.choice([.02, .05, .09, .12]), R.random()))
        if R.random() < .075: db.polygon(p, fill=255)
    A = np.asarray(im).astype(np.float32); ID = np.asarray(idm); P = np.array(par, np.float32); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    an, pas, k, ph = [P[ID, j] for j in range(4)]; w = xx * -np.sin(an) + yy * np.cos(an)
    f = np.abs(((w / pas) % 1) - .5); tram = (f < .055) * k * 1.6 + np.sin(w * 2.1 + ph * 6) * k * .25
    n1, n2, n3 = bruit(N, 700, 5, 3), bruit(N, 90, 5, 4), bruit(N, 12, 3, 5); A *= (1 - tram)[..., None]
    A *= (1 + (n1 - .5) * .55 + (n2 - .5) * .42 + (n3 - .5) * .30)[..., None]; sec = np.clip((n2 - .53) * 5, 0, 1)[..., None] * .22; A = A * (1 - sec) + np.array([168, 152, 104]) * sec
    im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); arb = []
    def ligne(a, b, pas, prob, jit, rmin, rmax):
        n = int(math.dist(a, b) / pas)
        for i in range(n):
            if R.random() < prob: t = (i + R.random()) / max(1, n); arb.append((a[0] + (b[0] - a[0]) * t + R.gauss(0, jit), a[1] + (b[1] - a[1]) * t + R.gauss(0, jit), R.uniform(rmin, rmax)))
    for a, b in haies: d.line([a, b], fill=(52, 68, 32), width=3); ligne(a, b, 3.2, .8, .7, 1.3, 2.5); ligne(a, b, 28, .5, 1.5, 3.4, 6.2)
    # rivière
    pr = []; y = N * .34
    for i in range(-10, 260): pr.append((i * N / 240, y)); y += math.sin(i * .16) * 9 + math.sin(i * .057 + 1) * 13 + R.gauss(0, 3)
    d.line(pr, fill=(70, 82, 74), width=13, joint='curve'); d.line(pr, fill=(94, 112, 118), width=8, joint='curve')
    for a, b in zip(pr, pr[1:]):
        for s in (-1, 1): ligne((a[0], a[1] + s * 10), (b[0], b[1] + s * 10), 7, .6, 3, 2.5, 5.5)
    for a, b in routes:
        d.line([a, b], fill=(118, 116, 84), width=11); d.line([a, b], fill=(158, 154, 146), width=5)
        n = (-(b[1] - a[1]), b[0] - a[0]); l = math.hypot(*n); n = (n[0] / l * 6.5, n[1] / l * 6.5)
        for s in (-1, 1): ligne((a[0] + n[0] * s, a[1] + n[1] * s), (b[0] + n[0] * s, b[1] + n[1] * s), 4, .8, .8, 1.4, 2.8); ligne((a[0] + n[0] * s, a[1] + n[1] * s), (b[0] + n[0] * s, b[1] + n[1] * s), 34, .5, 1.6, 3.4, 6)
    # villages : maisons le long des routes
    maisons = []
    for v in range(9):
        a, b = R.choice(routes); t = R.uniform(.2, .8); cx, cy = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; an0 = math.atan2(b[1] - a[1], b[0] - a[0]); sz = R.uniform(120, 260)
        for i in range(int(sz * .75)):
            u = R.gauss(0, sz * .55); s = R.choice([-1, 1]) * (13 + abs(R.gauss(0, sz * .16))); x = cx + u * math.cos(an0) - s * math.sin(an0); y2 = cy + u * math.sin(an0) + s * math.cos(an0); maisons.append((x, y2, an0 + R.choice([0, math.pi / 2]) + R.gauss(0, .06), R.uniform(4.2, 7.5), R.uniform(2.8, 4)))
            if R.random() < .7: arb.append((x + R.gauss(0, 10), y2 + R.gauss(0, 10), R.uniform(1.6, 4)))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(150, 146, 138))
    for v in range(26): p = R.choice(champs); q = R.choice(p); [maisons.append((q[0] + R.gauss(0, 9), q[1] + R.gauss(0, 9), R.choice([.3, 1.87]), R.uniform(6, 13), R.uniform(4, 6))) for _ in range(5)]
    for x, y2, t, l, h in maisons:
        c, s = math.cos(t), math.sin(t); q = lambda dx, dy, X=0, Y=0: (x + X + dx * c - dy * s, y2 + Y + dx * s + dy * c); d.polygon([q(-l, -h, 3, 3.4), q(l, -h, 3, 3.4), q(l, h, 3, 3.4), q(-l, h, 3, 3.4)], fill=(44, 50, 34)); r = R.choice([(134, 84, 66), (120, 78, 64), (104, 98, 96), (142, 104, 82), (126, 122, 118)]); d.polygon([q(-l, -h), q(l, -h), q(l, 0), q(-l, 0)], fill=tuple(min(255, int(k * 1.22)) for k in r)); d.polygon([q(-l, 0), q(l, 0), q(l, h), q(-l, h)], fill=tuple(int(k * .78) for k in r))
    B = np.asarray(bois) > 0; n = 0; pts = G.random((190000, 2)) * N
    for x, y2 in pts:
        if B[int(y2), int(x)]: arb.append((x, y2, R.uniform(3, 6.4)))
    A = np.asarray(im).astype(np.float32); A[B] = np.array([44, 58, 28]); print('champs', len(champs), 'arbres', len(arb), 'maisons', len(maisons))
    # arbres : ombre portée puis houppier éclairé
    T = {}
    for r in range(1, 8):
        q = np.mgrid[-r - 1:r + 2, -r - 1:r + 2].astype(np.float32); e = np.hypot(q[0], q[1]); T[r] = (np.clip(r + .5 - e, 0, 1), np.clip(.72 - (q[0] + q[1]) / (2.4 * r), .35, 1.35))
    arb.sort(key=lambda a: a[1]); 
    for passe in (0, 1):
        for x, y2, r in arb:
            i = max(1, min(7, round(r))); m2, l = T[i]; o = 0 if passe else i * .75; X, Y = int(x + o), int(y2 + o); a, b = Y - i - 1, X - i - 1
            if a < 0 or b < 0 or a + 2 * i + 3 > N or b + 2 * i + 3 > N: continue
            Z = A[a:a + 2 * i + 3, b:b + 2 * i + 3]
            if not passe: Z *= (1 - .55 * m2)[..., None]
            else: k2 = R.uniform(.8, 1.2); Z[:] = Z * (1 - m2)[..., None] + (np.array([R.uniform(58, 86), R.uniform(80, 98), R.uniform(34, 44)]) * k2) * (l * m2)[..., None]
    dx, dy = (bruit(N, 900, 3, 8) - .5) * 190, (bruit(N, 900, 3, 9) - .5) * 190   # rien n'est parfaitement droit
    A = np.stack([nd.map_coordinates(A[..., c], [np.clip(yy + dy, 0, N - 1), np.clip(xx + dx, 0, N - 1)], order=1) for c in range(3)], -1)
    l = A.mean(-1, keepdims=True); A = l + (A - l) * .86; Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).save(os.path.join(O, 'campagne.jpg'), quality=88)
def nuage(k, n=(210, 132, 170), S=900):
    """cumulus : boules réparties sur une base plate, érodées par du bruit 3D, éclairage par épaisseur traversée"""
    G = np.random.default_rng(40 + k); X, Y, Z = n; x, y, z = np.meshgrid(np.linspace(-1.55, 1.55, X), np.linspace(-.25, 1.65, Y), np.linspace(-1.25, 1.25, Z), indexing='ij', sparse=True); d = np.full(n, -9., np.float32)
    for i in range(34):
        a, r = G.random() * 6.28, G.random() ** .6; cx, cz = math.cos(a) * r * 1.0, math.sin(a) * r * .75; h = (1 - r ** 1.5) * G.uniform(.25, 1.05) * (1.0 if k % 2 else .62); R0 = G.uniform(.18, .40) * (1.12 - .5 * r); d = np.maximum(d, 1 - np.sqrt((x - cx) ** 2 + ((y - .16 - h * .75) * 1.0) ** 2 + (z - cz) ** 2) / R0)
    def b3(m, s): g = np.random.default_rng(s).random((m + 3,) * 3).astype(np.float32); c = [np.linspace(1, m * n[i] / X + 1, n[i]) for i in range(3)]; return nd.map_coordinates(g, np.meshgrid(*c, indexing='ij'), order=1)
    e = sum(a * (1 - np.abs(b3(m, 7 * k + j) * 2 - 1)) for j, (m, a) in enumerate([(9, .5), (19, .27), (40, .15), (84, .08)])); rho = np.clip((d + (e - .60) * 1.35) * 3.4, 0, 1) * np.clip((y - (-.02) - (b3(8, 99 + k) - .5) * .10) * 9, 0, 1)
    rho = rho.astype(np.float32); pas = 3.1 / X
    # rotation : caméra légèrement au-dessus
    haut_vue = k > 6; inc = 1.22 if haut_vue else .30; ec = 1.22 if haut_vue else 1.; c, s = math.cos(inc) * ec, math.sin(inc) * ec; ce = (np.array(n) - 1) / 2; M = np.array([[ec, 0, 0], [0, c, -s], [0, s, c]]); rho = nd.affine_transform(rho, M, offset=ce - M @ ce, order=1)
    # lumière : vient d'en haut à gauche, un peu vers la caméra -> cumul en décalant les couches de haut en bas
    tau = np.zeros(n, np.float32); acc = np.zeros((X, Z), np.float32)
    for j in range(Y - 1, -1, -1): acc = nd.shift(acc, (.62, -.40), order=1) ; tau[:, j] = acc; acc = acc + rho[:, j] * pas * 1.3
    haut = np.cumsum(rho[:, ::-1], 1)[:, ::-1] * pas; sig = 26.
    T = np.ones((X, Y), np.float32); C = np.zeros((X, Y, 3), np.float32)
    for j in range(Z - 1, -1, -1):
        r = rho[..., j]; a = 1 - np.exp(-r * sig * pas); L = .80 * np.exp(-tau[..., j] * sig * .42) + .30 * np.exp(-tau[..., j] * sig * .09); am = .55 + .45 * np.exp(-haut[..., j] * 2.4); co = L[..., None] * np.array([1., .965, .91]) * .92 + am[..., None] * np.array([.30, .365, .46]) * .66; C += (T * a)[..., None] * co; T *= 1 - a
    A = 1 - T; C = C / np.maximum(A, 1e-3)[..., None]; I = np.dstack([np.clip(C, 0, 1) ** (1 / 1.9), np.clip(A * 1.04, 0, 1)]); I = (I.transpose(1, 0, 2)[::-1] * 255).astype(np.uint8); H = S * Y // X
    im = Image.fromarray(I, 'RGBA').resize((S, H), Image.LANCZOS); im.save(os.path.join(O, 'nuage%d.webp' % k), quality=88); print('nuage', k, im.size)
if __name__ == '__main__':
    q = sys.argv[1]; sol() if q == 'sol' else nuage(int(q))
