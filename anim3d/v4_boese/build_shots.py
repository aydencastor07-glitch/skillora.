# V4 « Böse » : découpage en plans (≈40 s, plans courts pour garder les gens). Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
if cur: S.append(cur)
def T(i, k=0): return S[i][k]['start']
def rel(i, k): return T(i, k) - T(i, 0)

SY, UY = -0.05, 0.35          # y assis / debout
HX, MX = -0.5, 0.5            # places sur le canapé
DX = 2.85                     # porte
def cuP(x, y, z, k=1.0, side=0.0, dy=0.05, up=0.08):
    d_ = 3.6 * k; h = 0.536 * d_; ty = y + 1.82 + 0.30 * h - h / 2 + dy
    return dict(x=x + side, y=ty + up, z=z + d_, tx=x, ty=ty, tz=z, fov=30)
def her(**k): return dict(dict(x=HX, y=SY, z=-0.5), **k)
def him(**k): return dict(dict(x=MX, y=SY, z=-0.5), **k)
def debout(x, z, ry=0.0, **k): return dict(dict(x=x, y=UY, z=z, ry=ry, sit=False), **k)
ANGRY = dict(brow=0.42); SAD = dict(brow=-0.32, mouth='frown'); SOFT = dict(brow=-0.12, mouth='smile', eyes='half')
SMUG = dict(brow=0.3, mouth='smirk', eyes='half'); EVIL = dict(brow=0.45, mouth='smirk', eyes='half')
SHOCK = dict(brow=-0.3, browY=0.05, mouth='o'); FLAT = dict(brow=0.12)
COUV_LUI = dict(x=MX, y=0.86, z=0.12, sx=1.05, sz=0.85, show=True)
BOL_LUI = dict(x=MX, y=1.1, z=0.2); BOL_ELLE = dict(x=HX, y=0.95, z=0.28)
CLES_MUR = dict(x=DX - 0.85, y=1.62, z=-1.46)
HIM0 = him(turn=0.45, face=FLAT, armLx=-0.55, armRx=-0.55, armL=0.05, armR=0.05)

cuts = []
def P(i, shot, k=0): shot.setdefault('v4', True); cuts.append((i, k, shot))

# S0 « Du hast heute Nacht einen fremden Typen geküsst. » : elle entre par la porte, il l'attend sur le canapé
P(0, dict(cam=dict(x=DX - 0.15, y=1.75, z=3.3, tx=DX, ty=1.3, tz=-1.2, fov=36), cam2=dict(x=DX - 0.1, y=1.75, z=2.6, tx=DX, ty=1.4, tz=-1.2, fov=36),
          porte=1, her=debout(DX, -1.2, face=dict(brow=-0.1)), herTo=debout(DX - 0.1, -0.75, ry=-0.2, face=dict(brow=-0.1, eyes='half')), aT=0.0, bT=1.0, herAnim='walk',
          him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
P(0, dict(cam=cuP(MX, SY, -0.5, 0.9, side=-0.25), cam2=cuP(MX, SY, -0.5, 0.72, side=-0.2), porte=1, him=him(turn=0.5, face=dict(brow=0.2, eyes='half'), armLx=-0.55, armRx=-0.55, armL=0.05, armR=0.05),
          her=debout(DX - 0.2, -0.65, ry=-0.3), blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR), k=5)
# S1 « Dein Freund hat bis drei Uhr auf dich gewartet. » : l'horloge 3:00 puis lui, bras croisés
P(1, dict(cam=dict(x=-2.55, y=2.95, z=0.6, tx=-2.55, ty=2.95, tz=-1.5, fov=30), cam2=dict(x=-2.5, y=2.92, z=0.1, tx=-2.55, ty=2.95, tz=-1.5, fov=30), her=dict(show=False), him=HIM0))
P(1, dict(cam=cuP(MX, SY, -0.5, 1.05, side=0.3), cam2=cuP(MX, SY, -0.5, 0.85, side=0.15), him=him(turn=0.35, face=dict(brow=0.28), armLx=-0.95, armRx=-0.95, armL=-0.5, armR=-0.5),
          her=debout(DX - 0.2, -0.65, ry=-0.3), blanket=COUV_LUI, bol=dict(BOL_LUI, show=False), cles=CLES_MUR), k=6)
# S2 « Das Licht an der Tür brennt noch. » : la fenêtre du porche allumée
P(2, dict(cam=dict(x=DX + 0.4, y=1.55, z=1.6, tx=DX + 1.0, ty=1.5, tz=-1.5, fov=34), cam2=dict(x=DX + 0.8, y=1.5, z=0.6, tx=DX + 1.05, ty=1.5, tz=-1.5, fov=34),
          porte=0, her=debout(DX - 0.9, -0.3, ry=-0.4), him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
# S3 « Wo warst du? » (voix d'homme imitée)
P(3, dict(cam=cuP(MX, SY, -0.5, 0.85, side=-0.2), cam2=cuP(MX, SY, -0.5, 0.7), him=him(turn=0.5, face=dict(brow=0.15)), talk=['him', 0], himAnim='gesture',
          her=dict(show=False), blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
# S4 « Du lügst nicht. » S5 « Lügen ist was für Leute mit schlechtem Gewissen. »
SHE = debout(2.0, -0.25, ry=-0.45)
P(4, dict(cam=cuP(2.0, UY, -0.25, 0.95, side=-0.5), cam2=cuP(2.0, UY, -0.25, 0.75, side=-0.35), her=dict(SHE, turn=-0.15, face=SMUG), herAnim='nod', him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
P(5, dict(cam=cuP(2.0, UY, -0.25, 1.6, side=-1.2, dy=-0.25), cam2=cuP(2.0, UY, -0.25, 1.25, side=-0.8, dy=-0.15), her=dict(SHE, face=dict(brow=0.2, mouth='smirk')), herAnim='gestureL',
          him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
# S6 « Ich hab jemanden geküsst. » S7 « Ich bin jetzt böse. » (zoom lent sur son visage)
P(6, dict(cam=cuP(2.0, UY, -0.25, 0.9, side=-0.45), her=dict(SHE, turn=-0.2, face=dict(brow=0.1)), talk=['her', 0], herAnim='nod', him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
P(7, dict(cam=cuP(2.0, UY, -0.25, 0.75, side=-0.15), cam2=cuP(2.0, UY, -0.25, 0.5, side=-0.05), her=dict(SHE, ry=-0.1, turn=0, face=EVIL), talk=['her', 0], herAnim='evil', him=HIM0, blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
# S8 « Böse Menschen entschuldigen sich nicht. » : lui choqué, puis elle s'assoit à côté
P(8, dict(cam=cuP(MX, SY, -0.5, 0.8, side=-0.15), cam2=cuP(MX, SY, -0.5, 0.65), him=him(turn=0.45, face=SHOCK), himAnim='tremble', her=dict(show=False), blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR))
P(8, dict(cam=dict(x=-1.6, y=1.85, z=3.6, tx=0.5, ty=1.25, tz=-0.4, fov=36), cam2=dict(x=-1.3, y=1.8, z=3.2, tx=0.0, ty=1.25, tz=-0.4, fov=36),
          her=debout(1.6, 0.15, ry=-1.3, face=SMUG), herTo=debout(HX, 0.05, ry=-1.3, face=SMUG), aT=0, bT=1.0, herAnim='walk',
          him=him(turn=0.1, face=SHOCK), blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR), k=2)
# S9 « Sie klauen seine Decke und seine Cornflakes. »
two = dict(x=0.0, y=1.62, z=3.6, tx=0.0, ty=1.25, tz=-0.5, fov=32)
P(9, dict(cam=two, cam2=dict(two, z=3.1), her=her(turn=0.3, face=SMUG), him=him(turn=-0.3, face=dict(brow=-0.15)), blanket=COUV_LUI, bol=BOL_LUI, cles=CLES_MUR,
          herAnim='reach', herFaceAt=[[0.8, EVIL]]))
P(9, dict(cam=dict(two, x=-0.3), cam2=dict(two, x=-0.4, z=3.2), her=her(turn=0.25, face=EVIL, chale=True), him=him(turn=-0.35, face=SAD, armLx=-0.55, armRx=-0.55, armL=0.05, armR=0.05),
          blanket=dict(show=False), bol=BOL_LUI, bolTo=BOL_ELLE, bolT=[0.35, 0.8], cles=CLES_MUR), k=3)
P(9, dict(cam=cuP(HX, SY, -0.5, 0.85, side=0.2), cam2=cuP(HX, SY, -0.5, 0.7), her=her(turn=0.15, face=EVIL, chale=True), herAnim='eat',
          him=him(turn=-0.35, face=SAD), blanket=dict(show=False), bol=BOL_ELLE, cles=CLES_MUR), k=6)
# S10 « Er steht auf, nimmt seine Schlüssel, geht zur Tür. »
P(10, dict(cam=dict(x=0.8, y=1.9, z=4.2, tx=0.7, ty=1.5, tz=-0.5, fov=34), him=him(face=SAD), himTo=debout(0.8, 0.15, ry=0.3, face=dict(brow=0.2)), aT=0.0, bT=0.6,
           her=her(turn=0.4, face=SMUG, chale=True), blanket=dict(show=False), bol=BOL_ELLE, cles=CLES_MUR))
P(10, dict(cam=cuP(2.0, UY, -0.8, 1.6, side=0.4, dy=-0.25), cam2=cuP(2.0, UY, -0.8, 1.35, side=0.3, dy=-0.2), him=debout(2.0, -0.8, ry=0.15, turn=-0.25, face=dict(brow=0.3), armRx=-1.25, armR=0.1),
           her=dict(show=False), cles=dict(x=2.47, y=1.27, z=-0.16), bol=BOL_ELLE), k=3)
P(10, dict(cam=dict(x=1.2, y=1.8, z=3.8, tx=2.4, ty=1.35, tz=-1.0, fov=34), him=debout(2.43, -0.8, ry=2.6), himTo=debout(DX, -1.0, ry=3.1416), aT=0, bT=0.6, himAnim='walk',
           her=her(chale=True, turn=0.3), cles=dict(show=False), bol=BOL_ELLE), k=6)
# S11 « Böse Menschen rennen niemandem hinterher. » : elle mange ses céréales sans le regarder
P(11, dict(cam=cuP(HX, SY, -0.5, 0.9, side=-0.25), cam2=cuP(HX, SY, -0.5, 0.75, side=-0.1), her=her(turn=-0.1, face=dict(brow=0.3, eyes='half')), herAnim='eat',
           him=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
# (on remet le châle via une boucle plus bas)
# S12 « Er macht das Licht aus. »
P(12, dict(cam=dict(x=4.5, y=1.8, z=2.6, tx=3.65, ty=1.4, tz=-1.4, fov=40), cam2=dict(x=4.4, y=1.75, z=2.1, tx=3.7, ty=1.4, tz=-1.4, fov=40),
           him=debout(DX + 0.28, -0.8, ry=3.1416), himAnim='reachL', lichtAt=[rel(12, 4) + 0.05, 0], her=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
# S13 « Du bist zu Hause. » S14 « Darauf hat er gewartet. »
HIMD = debout(DX + 0.28, -0.8, ry=-0.7)
P(13, dict(licht=0, cam=dict(x=1.6, y=1.85, z=3.4, tx=2.75, ty=1.3, tz=-0.8, fov=36), him=debout(DX + 0.28, -0.8, ry=3.1416), himTo=dict(HIMD, face=SOFT), aT=0.0, bT=0.7,
           her=her(chale=True, turn=0.35, face=dict(brow=0.2)), cles=dict(show=False), bol=BOL_ELLE))
P(14, dict(licht=0, cam=cuP(DX + 0.28, UY, -0.8, 0.95, side=-0.6), cam2=cuP(DX + 0.28, UY, -0.8, 0.75, side=-0.45), him=dict(HIMD, face=SOFT), himAnim='relief', her=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
# S15 « Du bist nicht böse. » (voix d'homme) S16 « Du bist eins fünfundfünfzig. » : vue d'en haut sur elle, toute petite
P(15, dict(licht=0, cam=cuP(DX + 0.28, UY, -0.8, 0.8, side=-0.5), cam2=cuP(DX + 0.28, UY, -0.8, 0.65, side=-0.35), him=dict(HIMD, face=dict(SOFT, eyes='open')), talk=['him', 0], himAnim='nod',
           her=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
P(16, dict(licht=0, cam=dict(x=1.9, y=3.3, z=1.0, tx=-0.5, ty=1.0, tz=-0.45, fov=34), cam2=dict(x=1.6, y=3.6, z=0.8, tx=-0.5, ty=0.95, tz=-0.45, fov=30),
           her=her(turn=0.55, nod=-0.25, face=dict(brow=-0.1, mouth='o'), chale=True), him=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
# S17 « Du hasst ihn. »
P(17, dict(licht=0, cam=cuP(HX, SY, -0.5, 0.72, side=0.15), cam2=cuP(HX, SY, -0.5, 0.58), her=her(turn=0.25, face=ANGRY, chale=True), herAnim='tremble,angry', him=dict(show=False), cles=dict(show=False), bol=BOL_ELLE))
# S18 « Also machst du das Licht wieder an. »
P(18, dict(licht=0, cam=dict(x=1.0, y=2.2, z=5.2, tx=2.3, ty=1.2, tz=-0.8, fov=40), cam2=dict(x=1.4, y=2.1, z=4.6, tx=2.7, ty=1.25, tz=-0.8, fov=40),
           her=debout(1.3, 0.1, ry=2.2, chale=True, face=ANGRY), herTo=debout(DX + 0.28, -0.8, ry=3.1416, chale=True, face=ANGRY), aT=0, bT=0.8, herAnim='walk',
           him=debout(2.05, -0.55, ry=0.9, face=SOFT), lichtAt=[rel(18, 6) + 0.05, 1], cles=dict(show=False), bol=dict(BOL_ELLE, show=False)))
P(18, dict(licht=0, cam=dict(x=4.5, y=1.8, z=2.6, tx=3.65, ty=1.4, tz=-1.4, fov=40), cam2=dict(x=4.4, y=1.75, z=2.1, tx=3.7, ty=1.4, tz=-1.4, fov=40), her=debout(DX + 0.28, -0.8, ry=3.1416, chale=True), herAnim='reachL',
           him=debout(2.05, -0.55, ry=0.9, face=SOFT), lichtAt=[rel(18, 6) - rel(18, 4) + 0.05, 1], cles=dict(show=False), bol=dict(BOL_ELLE, show=False)), k=4)
# S19 « Böse Menschen halten sich alle Optionen offen. » : elle se retourne, sourire diabolique, lumière orange
P(19, dict(cam=cuP(DX + 0.28, UY, -0.8, 0.85, side=0.35), cam2=cuP(DX + 0.28, UY, -0.8, 0.62, side=0.15), her=debout(DX + 0.28, -0.8, ry=0.25, chale=True, face=EVIL), herAnim='evil',
           him=debout(2.05, -0.55, ry=0.9, face=SOFT), cles=dict(show=False), bol=dict(BOL_ELLE, show=False)))

# le châle reste sur elle après le vol de la couverture
for i, k, sh in cuts:
    if (i, k) != (9, 0) and i >= 9 and isinstance(sh.get('her'), dict) and sh['her'].get('show', True) is not False:
        sh['her']['chale'] = True
        if 'herTo' in sh: sh['herTo']['chale'] = True

shots = []
for i, k, sh in cuts:
    sh = copy.deepcopy(sh); sh['t'] = 0.0 if (i == 0 and k == 0) else round(T(i, k), 3)
    sh.setdefault('blanket', dict(show=False)); shots.append(sh)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans ;', len(S), 'phrases ; S18 =', ' '.join(x['text'] for x in S[18]))
