# V6 « Wurm » : chambre de nuit, ≈58 s, style V5 (plans courts, ça bouge, imaginaire en violet). Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
if cur: S.append(cur)
def T(i, k=0): return S[i][k]['start']
def rel(i, k): return T(i, k) - T(i, 0)

BY, UY, BZ = -0.08, 0.35, -0.75     # assis dans le lit / debout / profondeur dans le lit
HX, MX = -0.6, 0.6
def cuP(x, y, z, k=1.0, side=0.0, dy=0.05, up=0.08):
    d_ = 3.6 * k; h = 0.536 * d_; ty = y + 1.82 + 0.30 * h - h / 2 + dy
    return dict(x=x + side, y=ty + up, z=z + d_, tx=x, ty=ty, tz=z, fov=30)
def her(**k): return dict(dict(x=HX, y=BY, z=BZ), **k)
def him(**k): return dict(dict(x=MX, y=BY, z=BZ), **k)
def debout(x, z, ry=0.0, **k): return dict(dict(x=x, y=UY, z=z, ry=ry, sit=False), **k)
ANGRY = dict(brow=0.42); SAD = dict(brow=-0.32, mouth='frown'); SOFT = dict(brow=-0.12, mouth='smile', eyes='half')
SMUG = dict(brow=0.3, mouth='smirk', eyes='half'); SHOCK = dict(brow=-0.3, browY=0.05, mouth='o'); HAPPY = dict(mouth='smile')
CROSS = dict(armLx=-0.95, armRx=-0.95, armL=-0.5, armR=-0.5)
WIDE = dict(x=0, y=2.4, z=5.6, tx=0, ty=1.3, tz=-0.6, fov=34)
VILLA_SOL = dict(x=1.4, y=0, z=1.6, ry=-0.4, k=0.55, show=True)

cuts = []
def P(i, shot, k=0): shot.setdefault('chambre', True); cuts.append((i, k, shot))
# S0 hook : 3 h du matin, elle pose LA question
P(0, dict(cam=WIDE, cam2=dict(WIDE, z=3.8, y=2.1), her=her(face=dict(brow=0.1)), him=him(face=dict(eyes='closed'))))
P(0, dict(cam=cuP(HX, BY, BZ, 0.72, side=0.25), cam2=cuP(HX, BY, BZ, 0.55, side=0.15), her=her(turn=0.35, face=dict(brow=-0.05)), talk=['her', 0], him=him(face=dict(eyes='closed'))), k=8)
# S1 « Er zögert. » S2 « Eine halbe Sekunde. »
P(1, dict(cam=cuP(MX, BY, BZ, 0.75, side=-0.2), him=him(turn=-0.2, face=dict(brow=-0.1, mouth='line')), her=her()))
P(2, dict(cam=cuP(MX, BY, BZ, 0.5, side=-0.05, dy=0.12), cam2=cuP(MX, BY, BZ, 0.4, dy=0.14), him=him(turn=-0.25, face=dict(brow=-0.25, browY=0.03)), himAnim='look', her=her()))
# S3 « Du hast es gesehen. »
P(3, dict(cam=cuP(HX, BY, BZ, 0.62, side=0.15), cam2=cuP(HX, BY, BZ, 0.45, side=0.05), her=her(turn=0.4, face=dict(brow=0.45, eyes='half')), him=him()))
# S4 « Du machst das Licht an. »
P(4, dict(cam=dict(x=-1.2, y=2.0, z=3.4, tx=-1.0, ty=1.2, tz=-0.8, fov=36), her=her(turn=-0.4, face=ANGRY), herAnim='reachL', him=him(face=SHOCK), lampeAt=[rel(4, 4), 1]))
# S5 « Er sagt: Natürlich würde ich dich lieben. » (lumière allumée)
P(5, dict(lampe=1, cam=cuP(MX, BY, BZ, 0.8, side=-0.25), cam2=cuP(MX, BY, BZ, 0.65, side=-0.15), him=him(turn=-0.35, face=dict(mouth='smile', brow=-0.2)), talk=['him', rel(5, 2)], himAnim='tremble,gesture', her=her(face=ANGRY)))
# S6 « Zu spät. »
P(6, dict(lampe=1, cam=cuP(HX, BY, BZ, 0.7, side=0.2), her=her(turn=0.35, face=dict(brow=0.5, eyes='half')), herAnim='shake', him=him()))
# S7 « Du fragst: Und was würdest du mir zu essen geben? » + elle imagine : elle en ver
P(7, dict(lampe=1, cam=cuP(HX, BY, BZ, 0.75, side=0.2), her=her(turn=0.4, face=dict(brow=0.3)), talk=['her', rel(7, 2)], him=him(face=SHOCK)))
P(7, dict(dream=True, cam=dict(x=0.0, y=1.3, z=4.4, tx=0.1, ty=0.6, tz=0, fov=34), cam2=dict(x=-0.05, y=1.2, z=3.8, tx=0.05, ty=0.65, tz=0, fov=34), ver=dict(x=0, y=0, z=0, ry=0.25, show=True), her=dict(show=False), him=dict(show=False)), k=5)
# S8 « Er sagt: Erde? »
P(8, dict(lampe=1, cam=cuP(MX, BY, BZ, 0.75, side=-0.25), cam2=cuP(MX, BY, BZ, 0.6, side=-0.15), him=him(turn=-0.35, face=dict(brow=-0.15, mouth='smile')), talk=['him', rel(8, 2)], himAnim='shrug', her=her()))
# S9 « Er würde dich Erde essen lassen. » : le ver devant un tas de terre, triste
P(9, dict(dream=True, cam=dict(x=-0.1, y=1.1, z=3.0, tx=0, ty=0.55, tz=0.2, fov=34), cam2=dict(x=-0.2, y=1.0, z=2.4, tx=0, ty=0.55, tz=0.2, fov=34), ver=dict(x=0.3, y=0, z=0, ry=-0.5, show=True, terre=True), her=dict(show=False), him=dict(show=False)))
# S10 « Du drehst dich weg. »
P(10, dict(lampe=1, cam=dict(x=0.3, y=2.0, z=3.4, tx=0, ty=1.2, tz=-0.7, fov=34), her=her(turn=0.2, face=ANGRY), herTo=her(ry=-2.4, turn=0, face=ANGRY, **CROSS), aT=0, bT=0.5, him=him(turn=-0.4, face=SHOCK)))
# S11 « Er gerät in Panik. »
P(11, dict(lampe=1, cam=cuP(MX, BY, BZ, 0.6, side=-0.1), cam2=cuP(MX, BY, BZ, 0.45), him=him(turn=-0.3, face=dict(brow=-0.35, browY=0.05, mouth='o')), himAnim='tremble,shake', her=her(ry=-2.4, **CROSS)))
# S12 « Er springt aus dem Bett und baut dir eine Wurm-Villa aus einem Schuhkarton. »
P(12, dict(lampe=1, cam=dict(x=1.5, y=2.2, z=5.2, tx=1.35, ty=1.2, tz=-0.1, fov=38), him=him(face=SHOCK), himTo=debout(1.9, 0.7, ry=-0.6, face=dict(brow=0.2)), aT=0, bT=0.5, himAnim='hop', her=her(ry=-2.4, **CROSS)))
P(12, dict(lampe=1, cam=dict(x=1.2, y=2.3, z=4.4, tx=1.3, ty=0.8, tz=1.2, fov=36), cam2=dict(x=1.3, y=2.1, z=3.8, tx=1.35, ty=0.7, tz=1.4, fov=36), him=debout(2.35, 1.0, ry=-1.1, face=dict(brow=0.25)), himAnim='gesture,gestureL',
           villa=dict(VILLA_SOL, k=0.05), villaTo=VILLA_SOL, villaT=[0.0, 1.6], her=her(ry=-2.4, **CROSS)), k=6)
# S13-S16 : gros plans de la villa : lit, piscine, télé, nom sur la porte
VC = dict(x=1.4, y=0, z=1.6, ry=0, k=0.55, show=True)
P(13, dict(lampe=1, cam=dict(x=1.1, y=1.3, z=2.5, tx=1.05, ty=0.05, tz=1.4, fov=34), villa=VC, her=dict(show=False), him=dict(show=False)))
P(14, dict(lampe=1, cam=dict(x=1.75, y=1.25, z=2.45, tx=1.7, ty=0.05, tz=1.46, fov=34), villa=VC, her=dict(show=False), him=dict(show=False)))
P(15, dict(lampe=1, cam=dict(x=1.6, y=0.75, z=2.5, tx=1.73, ty=0.25, tz=1.18, fov=34), cam2=dict(x=1.65, y=0.6, z=2.1, tx=1.73, ty=0.25, tz=1.18, fov=34), villa=VC, her=dict(show=False), him=dict(show=False)))
P(16, dict(lampe=1, cam=dict(x=1.4, y=0.6, z=3.8, tx=1.4, ty=0.3, tz=2.06, fov=30), cam2=dict(x=1.4, y=0.5, z=3.2, tx=1.4, ty=0.3, tz=2.06, fov=30), villa=VC, her=dict(show=False), him=dict(show=False)))
# S17 « Du fragst: Und wenn ein Vogel kommt? »
P(17, dict(lampe=1, cam=cuP(HX, BY, BZ, 0.75, side=0.2), her=her(turn=0.35, face=dict(brow=0.2, eyes='half'), **CROSS), talk=['her', rel(17, 2)], him=him()))
# S18 « Er sagt: Dann kämpfe ich gegen den Vogel. » : imaginaire : lui contre un oiseau géant
P(18, dict(dream=True, cam=dict(x=-0.1, y=1.9, z=6.4, tx=0.0, ty=1.45, tz=-0.4, fov=36), cam2=dict(x=-0.1, y=1.9, z=5.6, tx=0.0, ty=1.5, tz=-0.4, fov=36),
           him=debout(-0.8, -0.4, ry=0.9, face=dict(brow=0.45)), himAnim='gesture,gestureL', talk=['him', rel(18, 2)],
           oiseau=dict(x=0.9, y=1.5, z=-0.5, ry=-0.9, k=1.5, show=True), her=dict(show=False)))
# S19 « Mit bloßen Händen. »
P(19, dict(dream=True, cam=cuP(-0.8, UY, -0.4, 0.75, side=0.35), cam2=cuP(-0.8, UY, -0.4, 0.6, side=0.25), him=debout(-0.8, -0.4, ry=0.5, face=dict(brow=0.5)), himAnim='gesture,gestureL', talk=['him', 0],
           oiseau=dict(x=0.9, y=1.5, z=-0.5, ry=-0.9, k=1.5, show=True), her=dict(show=False)))
# S20 « Richtige Antwort. »
P(20, dict(lampe=1, cam=cuP(HX, BY, BZ, 0.65, side=0.15), her=her(turn=0.35, face=dict(mouth='smile', eyes='half')), herAnim='nod', him=dict(debout(1.9, 0.7, ry=-0.6))))
# S21 « Du kuschelst dich wieder an ihn. »
P(21, dict(lampe=1, cam=dict(x=0, y=2.0, z=3.8, tx=0, ty=1.2, tz=-0.7, fov=32), cam2=dict(x=0, y=1.9, z=3.2, tx=0, ty=1.2, tz=-0.7, fov=32),
           her=her(x=-0.3, lean=-0.1, tilt=-0.25, turn=0.2, face=dict(eyes='closed', mouth='smile')), him=him(x=0.45, face=HAPPY), herAnim='snuggle', villa=VILLA_SOL))
# S22 « Fünf Minuten später flüstert er: Würdest du mich lieben, wenn ich ein Wurm wäre? » (lumière éteinte)
P(22, dict(lampe=0, cam=dict(x=0, y=2.0, z=3.6, tx=0, ty=1.2, tz=-0.7, fov=32), her=her(x=-0.3, lean=-0.1, tilt=-0.25, turn=0.2, face=dict(eyes='closed')), him=him(x=0.45, face=dict(eyes='open'))))
P(22, dict(lampe=0, cam=cuP(0.45, BY, BZ, 0.62, side=-0.15), cam2=cuP(0.45, BY, BZ, 0.5), him=him(x=0.45, turn=-0.35, face=dict(brow=-0.2, eyes='half')), talk=['him', rel(22, 5)], her=her(x=-0.3, lean=-0.1, tilt=-0.25, turn=0.2, face=dict(eyes='closed'))), k=5)
# S23 « Du sagst: Nein. »
P(23, dict(lampe=0, cam=cuP(-0.3, BY, BZ, 0.55, side=0.1), her=her(x=-0.3, lean=-0.1, tilt=-0.25, turn=0.2, face=dict(eyes='closed', brow=0.2)), talk=['her', rel(23, 2)], him=him(x=0.45)))
# S24 « Und schläfst sofort ein. »
P(24, dict(lampe=0, cam=dict(x=0.2, y=1.9, z=3.0, tx=0.1, ty=1.25, tz=-0.7, fov=32), her=her(x=-0.3, lean=-0.1, tilt=-0.3, turn=0.2, face=dict(eyes='closed')), him=him(x=0.45, turn=-0.3, face=SHOCK), himAnim='tremble'))
# S25 « Er schläft heute Nacht in der Wurm-Villa. » : lui assis dans le carton géant
P(25, dict(lampe=0, cam=dict(x=0.6, y=2.4, z=4.6, tx=1.2, ty=0.9, tz=1.4, fov=40), cam2=dict(x=0.8, y=2.2, z=4.1, tx=1.25, ty=0.95, tz=1.4, fov=40),
           villa=dict(x=1.2, y=0, z=1.4, ry=-0.25, k=1.55, show=True), him=dict(x=1.05, y=-0.6, z=1.05, ry=-0.25, face=SAD), himAnim='sad',
           her=her(x=-0.3, lean=-0.12, tilt=-0.3, face=dict(eyes='closed'))))

# S26 « Und du? » : elle regarde la caméra ; S27 « Würdest du ihn noch lieben, wenn er ein Wurm wäre? » : elle en ver regarde la caméra
P(26, dict(lampe=1, cam=cuP(HX, BY, BZ, 0.95), cam2=cuP(HX, BY, BZ, 0.8), her=her(turn=0, face=dict(brow=0.2, mouth='smirk', eyes='half')), talk=['her', 0], him=him(face=dict(eyes='closed'))))
P(27, dict(dream=True, cam=dict(x=0.0, y=1.3, z=4.4, tx=0.1, ty=0.6, tz=0, fov=34), cam2=dict(x=-0.15, y=1.0, z=2.9, tx=-0.15, ty=0.75, tz=0, fov=34), ver=dict(x=0, y=0, z=0, ry=0.15, show=True), her=dict(show=False), him=dict(show=False)))

shots = []
for i, k, sh in cuts:
    sh = copy.deepcopy(sh); sh['t'] = 0.0 if (i == 0 and k == 0) else round(T(i, k), 3)
    sh.setdefault('blanket', dict(show=False)); shots.append(sh)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans ;', len(S), 'phrases')
