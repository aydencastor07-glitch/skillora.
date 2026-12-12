# V3 « Raum » : découpage en plans. Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
if cur: S.append(cur)
def T(i, k=0): return S[i][k]['start']
def rel(i, k): return T(i, k) - T(i, 0)

Y = -0.05; HX, MX = -0.5, 0.5
def wide(z=6.2, y=1.72, ty=1.42, x=0): return dict(x=x, y=y, z=z, tx=x, ty=ty, tz=-0.4, fov=30)
def cu(x, k=1.0, dy=0.05):
    d_ = 3.6 * k; h = 0.536 * d_; ty = 1.77 + 0.30 * h - h / 2 + dy
    return dict(x=x, y=ty + 0.08, z=-0.5 + d_, tx=x, ty=ty, tz=-0.5, fov=30)
def her(**k): return dict(dict(x=HX, y=Y, z=-0.5), **k)
def him(**k): return dict(dict(x=MX, y=Y, z=-0.5), **k)
NOBL = dict(show=False)
CROSS = dict(armLx=-0.95, armRx=-0.95, armL=-0.5, armR=-0.5)
ANGRY = dict(brow=0.42); SAD = dict(brow=-0.32, mouth='frown'); CONF = dict(brow=-0.25, browY=0.03)
SMUG = dict(brow=0.3, mouth='smirk', eyes='half'); HAPPY = dict(mouth='smile'); SURPR = dict(brow=-0.2, browY=0.035, mouth='o')
SHOCK = dict(brow=-0.3, browY=0.05, mouth='o')
MENTHE = dict(bg='#bfe3d2', sol='#e6f1ea')
# foule : elle debout sur le socle au centre
SUR_SOCLE = dict(sit=False, x=0, y=0.47, z=0, ry=0)
CAM_FOULE_HAUT = dict(x=0, y=11.5, z=9.5, tx=0, ty=0.6, tz=-0.5, fov=32)
CAM_FOULE_MILIEU = dict(x=0, y=4.2, z=6.0, tx=0, ty=1.6, tz=-1.0, fov=34)
CAM_ELLE = dict(x=0.15, y=2.0, z=3.0, tx=0, ty=2.05, tz=-0.5, fov=34)

cuts = []
def P(i, shot, k=0): cuts.append((i, k, shot))
P(0, dict(cam=wide(6.6), cam2=wide(5.6), her=her(face=dict(brow=0.1)), him=him(turn=-0.35, face=dict(mouth='smile', brow=-0.1)), talk=['him', rel(0, 5)], himAnim='gesture'))
P(1, dict(cam=cu(HX), her=her(turn=0.2, face=dict(brow=0.3, eyes='half')), him=him(), talk=['her', rel(1, 2)], herAnim='nod'))
P(2, dict(cam=cu(MX), him=him(turn=-0.25, face=SURPR), her=her()))
P(3, dict(cam=cu(MX, 1.0), cam2=cu(MX, 0.78), him=him(turn=-0.1, face=dict(brow=-0.25, browY=0.05, mouth='line')), her=her(), himAnim='tremble'))
P(4, dict(cam=cu(MX), him=him(turn=-0.3, face=dict(brow=-0.1, mouth='smile')), her=her(), talk=['him', rel(4, 2)], himAnim='gesture'))
P(5, dict(cam=cu(HX), her=her(turn=0.25, face=SMUG), him=him(), herAnim='nod'))
# « Ein Typ, 1,88 mit markantem Kinn » -> beau gosse ; « oder seine Kumpels » -> ses potes
P(6, dict(vide=MENTHE, cam=dict(x=0, y=1.9, z=5.6, tx=0, ty=1.75, tz=0, fov=32), cam2=dict(x=0, y=2.1, z=4.6, tx=0, ty=1.95, tz=0, fov=32),
          beau=dict(show=True, sit=False, x=0, y=0.55, z=0, face=dict(mouth='smirk', brow=0.15)), her=dict(show=False), him=dict(show=False), beauAnim='sway'))
P(6, dict(vide=MENTHE, cam=dict(x=0, y=1.6, z=6.4, tx=0, ty=1.4, tz=0, fov=32),
          p0=dict(show=True, sit=False, x=-1.05, y=0.35, z=0, armRx=-0.9, face=dict(mouth='o')), p1=dict(show=True, sit=False, x=0, y=0.35, z=0.2, armRx=-0.9, face=dict(mouth='smile')),
          p2=dict(show=True, sit=False, x=1.05, y=0.35, z=0, armRx=-0.9, face=dict(mouth='line', eyes='half')), her=dict(show=False), him=dict(show=False), p0Anim='sway', p1Anim='nod', p2Anim='sway'), k=6)
P(7, dict(cam=cu(HX, 1.05), cam2=cu(HX, 0.85), her=her(face=dict(brow=0.35)), him=him(), herAnim='nod'))
P(8, dict(cam=cu(MX), him=him(turn=-0.3, face=dict(brow=0.3)), her=her(), talk=['him', rel(8, 2)], himAnim='gesture'))
P(9, dict(cam=cu(HX), her=her(turn=0.15, **CROSS, face=SMUG), him=him(), herAnim='shake'))
P(10, dict(cam=cu(HX), her=her(turn=0.25, face=dict(brow=0.2)), him=him(), talk=['her', rel(10, 2)], herAnim='gestureL'))
P(11, dict(screen=dict(type='gym'), cam=wide()))
P(11, dict(screen=dict(type='yacht'), cam=wide()), k=2)
P(11, dict(screen=dict(type='cook'), cam=wide()), k=4)
P(12, dict(cam=cu(MX), him=him(turn=-0.3, face=SAD), her=her(), talk=['him', rel(12, 2)], himAnim='shrug'))
P(13, dict(foule=True, socle=True, vide=dict(bg='#d7dde2', sol='#cfd6dc'), cam=CAM_FOULE_HAUT, cam2=dict(CAM_FOULE_HAUT, y=9.0, z=7.5),
           her=dict(SUR_SOCLE, face=SURPR), him=dict(show=False)))
P(14, dict(foule=True, socle=True, vide=dict(bg='#d7dde2', sol='#cfd6dc'), cam=CAM_FOULE_MILIEU, cam2=dict(CAM_FOULE_MILIEU, z=5.0, y=3.6),
           her=dict(SUR_SOCLE, face=SHOCK), him=dict(show=False), bulles=[rel(14, 5), rel(14, 9) if len(S[14]) > 9 else 3.5]))
P(14, dict(foule=True, socle=True, vide=dict(bg='#c9d8cf', sol='#c3cfc8'), cam=CAM_ELLE, cam2=dict(CAM_ELLE, z=2.4),
           her=dict(SUR_SOCLE, face=dict(brow=-0.35, browY=0.06, mouth='o')), him=dict(show=False), bulles=[0, 0.01], herAnim='tremble'), k=8)
P(15, dict(foule=True, socle=True, vide=dict(bg='#d7dde2', sol='#cfd6dc'), cam=dict(x=0, y=10.0, z=2.6, tx=0, ty=0.5, tz=0.2, fov=34), cam2=dict(x=-5.5, y=10.0, z=3.4, tx=-5.5, ty=0.5, tz=1.0, fov=34),
           her=dict(SUR_SOCLE, face=SHOCK), herTo=dict(SUR_SOCLE, x=-5.5, z=1.0, ry=-1.4, face=SHOCK), aT=0.0, bT=2.9, herAnim='hop', him=dict(show=False)))
P(16, dict(cam=cu(MX), him=him(turn=-0.3, face=SAD), her=her(), talk=['him', rel(16, 2)], himAnim='sad'))
P(17, dict(cam=cu(HX), cam2=cu(HX, 0.85), her=her(turn=0.25, face=SMUG), him=him(), talk=['her', rel(17, 3)], herAnim='nod'))
P(18, dict(cam=wide(6.2), cam2=wide(5.4), her=her(**CROSS, face=ANGRY), him=him(turn=-0.35, face=SHOCK), herAnim='angry'))
P(19, dict(cam=cu(HX, 1.1), cam2=cu(HX, 0.78), her=her(face=SMUG), him=him(), herAnim='nod'))

shots = []
for i, k, sh in cuts:
    sh = copy.deepcopy(sh); sh['t'] = 0.0 if (i == 0 and k == 0) else round(T(i, k), 3)
    sh.setdefault('blanket', NOBL); shots.append(sh)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans ; S14 =', ' '.join(x['text'] for x in S[14]))
