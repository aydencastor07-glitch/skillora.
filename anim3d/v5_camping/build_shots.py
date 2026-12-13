# V5 « Camping » : même hook que V1 (Traum), nouveau corps, décor camping de nuit, ≈39,5 s. Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
if cur: S.append(cur)
def T(i, k=0): return S[i][k]['start']
def rel(i, k): return T(i, k) - T(i, 0)

LY, UY, GY = -0.19, 0.35, -0.53      # assis sur le rondin / debout / assis par terre
HX, MX = -0.36, 0.36
def cuP(x, y, z, k=1.0, side=0.0, dy=0.05, up=0.08):
    d_ = 3.6 * k; h = 0.536 * d_; ty = y + 1.82 + 0.30 * h - h / 2 + dy
    return dict(x=x + side, y=ty + up, z=z + d_, tx=x, ty=ty, tz=z, fov=30)
def her(**k): return dict(dict(x=HX, y=LY, z=-0.5), **k)
def him(**k): return dict(dict(x=MX, y=LY, z=-0.5), **k)
def debout(x, z, ry=0.0, **k): return dict(dict(x=x, y=UY, z=z, ry=ry, sit=False), **k)
ANGRY = dict(brow=0.42); SAD = dict(brow=-0.32, mouth='frown'); SOFT = dict(brow=-0.12, mouth='smile', eyes='half')
SMUG = dict(brow=0.3, mouth='smirk', eyes='half'); SHOCK = dict(brow=-0.3, browY=0.05, mouth='o'); HAPPY = dict(mouth='smile')
CROSS = dict(armLx=-0.95, armRx=-0.95, armL=-0.5, armR=-0.5)
DORT = dict(lean=-0.1, tilt=-0.22, turn=0.25, x=HX + 0.06, face=dict(eyes='closed', mouth='line'))
TL = dict(x=3.0, z=-2.7)          # tente à lui (bleue)

cuts = []
def P(i, shot, k=0): shot.setdefault('camp', True); cuts.append((i, k, shot))
WIDE = dict(x=0.0, y=1.7, z=5.0, tx=0.15, ty=1.05, tz=-0.3, fov=36)
# S0 hook : elle s'endort sur lui pendant le film, au feu de camp
P(0, dict(cam=WIDE, cam2=dict(WIDE, z=3.6, y=1.5), her=her(**DORT), him=him(face=HAPPY, tilt=0.05)))
P(0, dict(cam=cuP(0, LY, -0.5, 1.0, dy=-0.05), cam2=cuP(0, LY, -0.5, 0.85, dy=-0.05), her=her(**DORT), him=him(face=HAPPY, turn=0.05)), k=3)
# S1 « Zwanzig Minuten später wachst du auf. » : ses yeux s'ouvrent d'un coup
P(1, dict(cam=cuP(HX + 0.2, LY, -0.5, 0.8, side=0.15), cam2=cuP(HX + 0.2, LY, -0.5, 0.66, side=0.1), her=her(**DORT), herFaceAt=[[rel(1, 5), dict(eyes='open', brow=0.1)]], him=him(face=HAPPY)))
# S2 « Du hasst ihn so verdammt sehr. » : elle se redresse, regard noir ; lui rit devant le film
P(2, dict(cam=dict(x=-0.1, y=1.55, z=3.0, tx=0, ty=1.25, tz=-0.5, fov=32), cam2=dict(x=0, y=1.55, z=2.5, tx=0, ty=1.3, tz=-0.5, fov=32),
          her=her(turn=0.45, face=ANGRY), herAnim='tremble', him=him(face=HAPPY, turn=-0.05), himAnim='nod'))
P(2, dict(cam=cuP(HX, LY, -0.5, 0.62, side=0.2), cam2=cuP(HX, LY, -0.5, 0.45, side=0.1), her=her(turn=0.4, face=dict(brow=0.5)), herAnim='angry', him=him()), k=4)
# S3 « Er fragt: Was ist los? »
P(3, dict(cam=cuP(MX, LY, -0.5, 0.8, side=0.25), cam2=cuP(MX, LY, -0.5, 0.65, side=0.15), him=him(turn=-0.45, face=dict(brow=-0.15)), talk=['him', rel(3, 2)], himAnim='gesture', her=her(turn=0.3, face=ANGRY)))
# S4 « Du sagst: Nichts. » : bras croisés, elle détourne la tête
P(4, dict(cam=cuP(HX, LY, -0.5, 0.75, side=-0.2), her=her(turn=-0.35, face=dict(brow=0.35, mouth='frown'), **CROSS), talk=['her', rel(4, 2)], herAnim='shake', him=him(turn=-0.4)))
# S5 « Es ist nicht nichts. » : elle se lève et s'éloigne du feu
P(5, dict(cam=dict(x=-0.4, y=2.0, z=5.0, tx=-0.7, ty=1.25, tz=-0.2, fov=38), her=her(face=ANGRY), herTo=debout(-1.4, 0.4, ry=-1.2, face=ANGRY), aT=0.0, bT=0.7, herAnim='angry',
          him=him(turn=-0.5, face=SHOCK)))
# S6 « In deinem Traum hat er dich betrogen. » : le rêve (violet) : lui avec une autre
P(6, dict(dream=True, cam=dict(x=0, y=1.95, z=4.2, tx=0, ty=1.75, tz=-0.5, fov=32), cam2=dict(x=0, y=1.95, z=3.5, tx=0, ty=1.8, tz=-0.5, fov=32),
          him=debout(0.35, -0.5, ry=-0.35, face=HAPPY, armL=0.9), other=debout(-0.4, -0.5, ry=0.35, tilt=-0.15, show=True), her=dict(show=False), himAnim='sway'))
# S7 « Mit deiner besten Freundin. » : l'autre se retourne : c'est sa meilleure amie
P(7, dict(dream=True, cam=cuP(-0.4, UY, -0.5, 0.9, side=-0.2), cam2=cuP(-0.4, UY, -0.5, 0.7), friend=debout(-0.4, -0.5, ry=0.15, show=True, face=dict(mouth='smirk', eyes='half')), friendAnim='nod',
          him=debout(0.45, -0.5, ry=-0.4, face=HAPPY), her=dict(show=False)))
# S8 « Er sagt: Schatz, das war nur ein Traum. » : retour au camp, il se lève, elle debout bras croisés
P(8, dict(cam=dict(x=0.2, y=1.85, z=3.8, tx=-0.4, ty=1.4, tz=-0.2, fov=36), him=him(face=SHOCK), himTo=debout(0.4, 0.1, ry=-0.9, face=dict(brow=-0.2)), aT=0, bT=0.6,
          her=debout(-1.4, 0.4, ry=0.9, face=ANGRY, **CROSS)))
P(8, dict(cam=cuP(0.4, UY, 0.1, 0.85, side=-0.7), cam2=cuP(0.4, UY, 0.1, 0.68, side=-0.55), him=debout(0.4, 0.1, ry=-0.9, face=dict(brow=-0.2, mouth='smile')), talk=['him', rel(8, 2)], himAnim='gesture',
          her=debout(-1.4, 0.4, ry=0.9, face=ANGRY, **CROSS)), k=2)
# S9 « Du sagst: Also gibst du es zu. »
P(9, dict(cam=cuP(-1.4, UY, 0.4, 0.75, side=-0.35), cam2=cuP(-1.4, UY, 0.4, 0.55, side=-0.2), her=debout(-1.4, 0.4, ry=0.7, face=dict(brow=0.45, mouth='smirk')), talk=['her', rel(9, 2)], herAnim='gestureL',
          him=debout(0.4, 0.1, ry=-0.9, face=SHOCK)))
# S10 « Du schnappst dir deinen Schlafsack und ziehst ins andere Zelt. »
P(10, dict(cam=dict(x=0.2, y=2.1, z=4.4, tx=0.8, ty=1.1, tz=-1.4, fov=40), cam2=dict(x=0.8, y=2.0, z=3.8, tx=1.6, ty=1.1, tz=-1.6, fov=40),
           her=debout(-1.4, 0.4, ry=1.2, face=ANGRY, armRx=-0.6), herTo=debout(2.7, -1.1, ry=2.6, face=ANGRY, armRx=-0.6), aT=0.4, bT=2.6, herAnim='walk',
           sac=dict(x=-1.0, y=1.25, z=0.55, show=True, ry=1.2), sacTo=dict(x=3.05, y=1.25, z=-0.85, show=True, ry=2.6), sacT=[0.4, 2.6],
           him=debout(0.4, 0.1, ry=0.8, face=SHOCK), himAnim='tremble'))
# S11 « Es ist sein Zelt. » : sa tente à LUI (bleue) ; elle est dedans, lui la regarde
P(11, dict(cam=dict(x=2.0, y=1.6, z=1.6, tx=3.0, ty=1.0, tz=-2.7, fov=36), cam2=dict(x=2.2, y=1.55, z=0.9, tx=3.0, ty=1.0, tz=-2.7, fov=36),
           her=dict(x=3.02, y=GY - 0.05, z=-1.85, ry=-0.35, face=SMUG), herAnim='nod', tenteLumiere=True, him=dict(show=False)))
P(11, dict(cam=cuP(0.4, UY, 0.1, 0.75, side=0.25), him=debout(0.4, 0.1, ry=0.6, face=SHOCK), himAnim='tremble', her=dict(show=False), tenteLumiere=True), k=2)
# S12 « Er steht draußen im Regen. »
P(12, dict(regen=True, cam=dict(x=1.6, y=1.9, z=2.4, tx=2.6, ty=1.2, tz=-1.8, fov=38), cam2=dict(x=1.9, y=1.85, z=1.8, tx=2.7, ty=1.2, tz=-1.8, fov=38),
           him=debout(2.3, -0.75, ry=0.5, face=SAD), himAnim='sad', her=dict(show=False), tenteLumiere=True))
# S13 « Traum-Ich ist ein Idiot und hat dich nicht verdient. »
P(13, dict(regen=True, cam=cuP(2.3, UY, -0.75, 0.8, side=-0.35), cam2=cuP(2.3, UY, -0.75, 0.62, side=-0.2), him=debout(2.3, -0.75, ry=0.6, face=dict(brow=-0.3, mouth='frown')), talk=['him', 0],
           himAnim='gesture', her=dict(show=False), tenteLumiere=True))
# S14 « Richtige Antwort. » : sa tête sort de la tente, petit sourire
P(14, dict(regen=True, cam=dict(x=3.2, y=1.3, z=0.2, tx=3.0, ty=1.15, tz=-1.6, fov=32), her=dict(x=3.02, y=GY - 0.05, z=-1.85, ry=-0.2, face=SMUG), herAnim='nod', tenteLumiere=True, him=dict(show=False)))
# S15 « Du lässt ihn rein. » : il entre dans la tente
P(15, dict(regen=True, cam=dict(x=1.4, y=1.8, z=2.2, tx=2.7, ty=1.0, tz=-2.2, fov=38), him=debout(2.3, -0.75, ry=0.6, face=HAPPY), himTo=debout(3.0, -2.2, ry=2.8, face=HAPPY), aT=0.1, bT=0.8, himAnim='walk',
           her=dict(show=False), tenteLumiere=True))
# S16 « Er hat nichts getan. » : tous les deux assis à l'entrée de la tente
INT = dict(x=2.7, y=1.5, z=2.4, tx=2.95, ty=1.15, tz=-1.3, fov=34)
P(16, dict(regen=True, cam=INT, cam2=dict(INT, z=0.0), her=dict(x=2.62, y=GY, z=-1.15, ry=-0.3, face=dict(brow=0.15)), him=dict(x=3.3, y=GY, z=-1.05, ry=-0.3, face=dict(brow=-0.2)), himAnim='shrug', tenteLumiere=True))
# S17 « Er hat Angst vor deinem nächsten Traum. » : elle dort sur lui ; lui, yeux grands ouverts, terrorisé
P(17, dict(regen=True, cam=cuP(2.98, GY, -1.1, 1.25, side=-0.3, dy=-0.05), cam2=cuP(2.98, GY, -1.1, 1.05, side=-0.25, dy=-0.05),
           her=dict(x=2.68, y=GY, z=-1.15, ry=-0.3, lean=-0.1, tilt=-0.22, turn=0.2, face=dict(eyes='closed')), him=dict(x=3.3, y=GY, z=-1.05, ry=-0.3, face=dict(brow=-0.35, browY=0.05, mouth='frown')),
           himAnim='tremble', tenteLumiere=True))

shots = []
for i, k, sh in cuts:
    sh = copy.deepcopy(sh); sh['t'] = 0.0 if (i == 0 and k == 0) else round(T(i, k), 3)
    sh.setdefault('blanket', dict(show=False)); shots.append(sh)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans ;', len(S), 'phrases ; S17 =', ' '.join(x['text'] for x in S[17]))
