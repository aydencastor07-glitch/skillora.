# V2 « Story » : découpage en plans. Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
if cur: S.append(cur)
def T(i, k=0): return S[i][k]['start']            # temps absolu du mot k de la phrase i
def rel(i, k, base=None): return T(i, k) - (T(i, 0) if base is None else base)

Y = -0.05; HX, MX = -0.5, 0.5
def wide(z=6.2, y=1.72, ty=1.42, x=0): return dict(x=x, y=y, z=z, tx=x, ty=ty, tz=-0.4, fov=30)
def cu(x, k=1.0, dy=0.05):
    d_ = 3.6 * k; h = 0.536 * d_; ty = 1.77 + 0.30 * h - h / 2 + dy
    return dict(x=x, y=ty + 0.08, z=-0.5 + d_, tx=x, ty=ty, tz=-0.5, fov=30)
def her(**k): return dict(dict(x=HX, y=Y, z=-0.5), **k)
def him(**k): return dict(dict(x=MX, y=Y, z=-0.5), **k)
NOBL = dict(show=False)
PHONE = dict(phone=True, armRx=-1.15, armR=-0.25, nod=0.18)            # elle regarde son téléphone
PHONE_UP = dict(phone=True, armRx=-1.1, armR=-0.25)                     # téléphone en main, tête droite
POINT_HIM = dict(armLx=-1.25, armL=0.55)                                # il montre son téléphone / elle
POINT_HER = dict(armRx=-1.25, armR=0.55)                                # elle le montre du doigt
CROSS = dict(armLx=-0.95, armRx=-0.95, armL=-0.5, armR=-0.5)
ANGRY = dict(brow=0.42); SAD = dict(brow=-0.32, mouth='frown'); CONF = dict(brow=-0.25, browY=0.03)
SMUG = dict(brow=0.3, mouth='smirk', eyes='half'); HAPPY = dict(mouth='smile'); SURPR = dict(brow=-0.2, browY=0.035, mouth='o')
# photo de la story : elle + Jessica en selfie, lui derrière, de dos
PHOTO = dict(cam=dict(x=0, y=2.3, z=6.6, tx=0, ty=1.8, tz=0, fov=30), blanket=NOBL,
             her=dict(sit=False, x=-0.55, y=0.35, z=0.6, tilt=-0.12, face=HAPPY),
             friend=dict(show=True, sit=False, x=0.55, y=0.35, z=0.6, tilt=0.12, face=dict(mouth='smile')),
             him=dict(sit=False, x=0.0, y=0.62, z=-0.9, ry=3.14159))
cuts = []   # (phrase, mot, plan)
def P(i, shot, k=0): cuts.append((i, k, shot))
P(0, dict(cam=wide(6.4), cam2=wide(5.6), her=her(**PHONE, face=dict(mouth='line')), him=him(turn=-0.35, face=HAPPY), himAnim='nod'))
P(1, dict(cam=cu(MX), him=him(turn=-0.3, face=CONF), her=her(**PHONE), talk=['him', rel(1, 2)], himAnim='gesture'))
P(2, dict(cam=cu(MX, 1.1), cam2=cu(MX, 0.85), him=him(turn=-0.25, face=SAD), her=her(**PHONE), himAnim='sad'))
P(3, dict(cam=cu(HX), her=her(**PHONE_UP, face=dict(eyes='half')), him=him(), talk=['her', rel(3, 2)]))
P(4, dict(cam=cu(MX), him=him(turn=-0.3, **POINT_HIM, face=dict(brow=0.25)), her=her(**PHONE), talk=['him', rel(4, 2)]))
P(5, dict(cam=cu(HX), her=her(**PHONE_UP, turn=0.25, face=dict(brow=0.2)), him=him(), talk=['her', 0.0], herAnim='shake'))
P(6, dict(screen=dict(type='story', photo=PHOTO), cam=PHOTO['cam']))
P(7, dict(cam=cu(MX), him=him(turn=-0.3, face=dict(brow=0.2, browY=0.02)), her=her(**PHONE), talk=['him', rel(7, 2)], himAnim='gesture'))
P(8, dict(cam=cu(HX), her=her(**PHONE_UP, turn=0.2, face=ANGRY), him=him(), talk=['her', rel(8, 2)], herAnim='angry'))
P(9, dict(cam=cu(HX, 0.9), her=her(**PHONE_UP, face=dict(brow=-0.2, browY=0.03, eyes='half')), him=him(), herAnim='shrug'))
P(10, dict(cam=wide(6.0), cam2=wide(5.4), her=her(**POINT_HER, face=SMUG), him=him(turn=-0.3, face=CONF)))
P(11, dict(cam=cu(MX, 1.75, dy=-0.25), him=him(turn=-0.15, face=dict(brow=-0.1, mouth='o')), her=her(), himAnim='define'))
P(12, dict(cam=cu(MX, 1.6, dy=-0.22), him=him(turn=-0.15, face=dict(brow=-0.15, browY=0.03, mouth='o')), her=her(), himAnim='define'))
P(13, dict(screen=dict(type='story', photo=PHOTO, zoom=[1.0, 1.7]), cam=PHOTO['cam']))
P(14, dict(screen=dict(type='story', photo=PHOTO, zoom=[1.7, 3.2]), cam=PHOTO['cam']))
P(15, dict(cam=cu(HX), cam2=cu(HX, 0.85), her=her(**PHONE_UP, face=SMUG), him=him(), herAnim='nod'))
P(16, dict(cam=cu(MX), him=him(turn=-0.3, face=dict(brow=0.35)), her=her(**PHONE), talk=['him', rel(16, 2)], himAnim='gesture'))
P(17, dict(cam=cu(HX), her=her(**PHONE_UP, turn=0.25, face=SMUG), him=him(), herAnim='shrug'))
P(18, dict(cam=cu(HX, 0.95), her=her(turn=0.2, face=dict(brow=0.2, eyes='half')), him=him(), herAnim='gestureL'))
P(19, dict(cam=cu(HX, 1.15), cam2=cu(HX, 0.85), her=her(turn=0.3, **POINT_HER, face=SMUG), him=him(), herAnim='nod'))
P(20, dict(cam=cu(MX, 0.95), him=him(turn=-0.2, face=dict(brow=0.38, eyes='half')), her=her(), himAnim='shake'))
P(21, dict(cam=cu(MX, 1.6, dy=-0.2), him=him(turn=-0.2, face=dict(brow=0.3)), himTo=him(turn=-0.2, **CROSS, face=dict(brow=0.3)), her=her(), aT=0.1, bT=0.7))
P(22, dict(cam=cu(MX), him=him(turn=-0.25, **CROSS, face=dict(mouth='smirk', brow=0.15)), her=her(), talk=['him', rel(22, 3)], himAnim='nod'))
P(23, dict(cam=cu(HX), her=her(**PHONE_UP, face=ANGRY), him=him(), herAnim='angry,tremble'))
P(23, dict(screen=dict(type='hide'), cam=PHOTO['cam']), k=6)
P(24, dict(cam=wide(6.2), cam2=wide(5.4), her=her(**PHONE, face=HAPPY), him=him(turn=-0.35, **CROSS, face=SURPR)))
P(25, dict(cam=cu(HX, 1.1), cam2=cu(HX, 0.8), her=her(face=SMUG), him=him(), herAnim='nod'))

shots = []
for i, k, sh in cuts:
    sh = copy.deepcopy(sh); sh['t'] = 0.0 if (i == 0 and k == 0) else round(T(i, k), 3)
    sh.setdefault('blanket', NOBL); shots.append(sh)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans')
