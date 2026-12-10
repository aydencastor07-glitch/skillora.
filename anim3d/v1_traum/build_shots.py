# Découpage en plans : une entrée par phrase (index de phrase -> plan). Écrit shots.json
import json, copy
d = json.load(open('mots_horodates.json')); w = [x for x in d['words'] if x['type'] == 'word']
S = []; cur = []
for x in w:
    cur.append(x)
    if x['text'].rstrip('“"').endswith(('.', '!', '?')): S.append(cur); cur = []
start = [s[0]['start'] for s in S]; start[0] = 0.0
def rel(i, word_idx):  # temps (depuis le début du plan i) du mot n° word_idx de la phrase i
    return S[i][word_idx]['start'] - start[i]

Y = -0.05; HX, MX, APART = -0.5, 0.5, -1.3
def wide(z=6.2, y=1.72, ty=1.42, x=0): return dict(x=x, y=y, z=z, tx=x, ty=ty, tz=-0.4, fov=30)
FAR = dict(x=0, y=2.3, z=13.5, tx=0, ty=1.25, tz=-0.4, fov=30)
def cu(x, k=1.0, dy=0.05):  # gros plan tête + épaules (k<1 = plus serré)
    d = 3.6 * k; h = 0.536 * d; ty = 1.77 + 0.30 * h - h / 2 + dy
    return dict(x=x, y=ty + 0.08, z=-0.5 + d, tx=x, ty=ty, tz=-0.5, fov=30)
def her(x=HX, **k): return dict(dict(x=x, y=Y, z=-0.5), **k)
def him(x=MX, **k): return dict(dict(x=x, y=Y, z=-0.5), **k)
SLEEP = dict(x=-0.38, tilt=-0.38, lean=-0.14, face=dict(eyes='closed'))
ANGRY = dict(brow=0.42); SURPR = dict(brow=-0.2, browY=0.035, mouth='o'); SAD = dict(brow=-0.32, mouth='frown')
CONF = dict(brow=-0.25, browY=0.03, mouth='line'); SMUG = dict(brow=0.35, mouth='smirk', eyes='half')
HAPPY = dict(mouth='smile'); SCARED = dict(brow=-0.35, browY=0.045, mouth='frown')
BL_HIM = dict(show=True, x=0.5, y=0.82, z=-0.12); BL_HER = dict(show=True, x=APART, y=0.82, z=-0.12)
BL_BOTH = dict(show=True, x=0.0, y=0.82, z=-0.12, sx=2.1)
DREAM_CAM = dict(x=0, y=1.4, z=6.8, tx=0, ty=1.3, tz=0, fov=30)
def dream_other(**k): return dict(dict(show=True, sit=False, x=-0.5, y=0.35, z=0, tilt=-0.18, lean=-0.05), **k)
def dream_him(**k): return dict(dict(sit=False, x=0.5, y=0.35, z=0, tilt=0.12, face=HAPPY), **k)

P = {}
P[0] = dict(cam=wide(6.6), cam2=wide(5.6), her=her(**SLEEP), him=him(face=HAPPY), blanket=BL_HIM)
P[1] = dict(cam=cu(-0.22, dy=-0.06), her=her(**SLEEP), herFaceAt=[[rel(1, 4), dict(eyes='half')]], him=him(), blanket=BL_HIM)
P[2] = dict(cam=cu(HX), her=her(face=ANGRY), him=him(), blanket=BL_HIM)
P[3] = dict(cam=cu(MX), him=him(turn=-0.35, face=CONF), her=her(face=ANGRY), blanket=BL_HIM)
P[4] = dict(cam=cu(HX), her=her(turn=0.25, face=ANGRY), herFaceAt=[[rel(4, 2), dict(brow=0.42, mouth='frown')]], him=him(), blanket=BL_HIM)
P[5] = dict(cam=wide(6.0), cam2=wide(5.4), her=her(face=ANGRY, armLx=-0.7, armRx=-0.7, armL=-0.35, armR=-0.35), him=him(turn=-0.3, face=CONF), blanket=BL_HIM)
P[6] = dict(dream=True, cam=DREAM_CAM, cam2=dict(DREAM_CAM, z=5.8), her=dict(show=False), other=dream_other(), him=dream_him())
P[7] = dict(cam=cu(MX), him=him(turn=-0.3, armR=0.9, face=dict(brow=-0.15, browY=0.03, mouth='smile')), her=her(face=ANGRY), blanket=BL_HIM)
P[8] = dict(cam=cu(HX), her=her(turn=0.2, face=SMUG), him=him(), blanket=BL_HIM)
P[9] = dict(cam=cu(MX), him=him(turn=-0.3, face=CONF), her=her(face=ANGRY), blanket=BL_HIM)
P[10] = dict(cam=cu(MX, 0.9), him=him(turn=-0.1, tilt=0.15, face=dict(brow=-0.3, browY=0.04, mouth='frown')), her=her(), blanket=BL_HIM)
P[11] = dict(cam=cu(HX, 0.9), her=her(tilt=-0.12, face=dict(brow=-0.1, eyes='half')), him=him(), blanket=BL_HIM)
P[12] = dict(dream=True, cam=dict(x=-0.5, y=1.9, z=3.8, tx=-0.5, ty=1.8, tz=0, fov=30), cam2=dict(x=-0.5, y=1.9, z=3.2, tx=-0.5, ty=1.8, tz=0, fov=30), her=dict(show=False), other=dream_other(tilt=0), him=dream_him())
P[13] = dict(cam=cu(MX), him=him(turn=-0.3, face=SAD), her=her(face=ANGRY), blanket=BL_HIM)
P[14] = dict(cam=cu(HX), her=her(turn=0.2, face=dict(brow=0.4, eyes='half')), him=him(), blanket=BL_HIM)
P[15] = dict(cam=cu(MX, 0.92), him=him(tilt=-0.12, face=dict(brow=-0.3, browY=0.04, mouth='line')), her=her(), blanket=BL_HIM)
P[16] = dict(cam=FAR, her=her(face=ANGRY), herTo=her(x=APART, face=ANGRY), him=him(turn=-0.3, face=CONF), blanket=BL_HIM, blanketTo=BL_HER, aT=0.3, bT=1.6)
P[17] = dict(cam=cu(MX), him=him(turn=-0.45, face=SAD), her=her(x=APART), blanket=BL_HER)
P[18] = dict(cam=cu(MX), cam2=cu(MX, 0.85), him=him(turn=-0.35, armR=0.5, face=dict(brow=-0.3, browY=0.03, mouth='line')), her=her(x=APART), blanket=BL_HER)
P[19] = dict(cam=cu(APART), her=her(x=APART, turn=0.3, face=ANGRY), herFaceAt=[[rel(19, 2), SMUG]], him=him(), blanket=BL_HER)
P[20] = dict(cam=cu(MX, 1.2), cam2=cu(MX, 0.95), him=him(turn=-0.3, face=dict(brow=0.3, mouth='line')), her=her(x=APART), blanket=BL_HER)
P[21] = dict(cam=cu(APART), her=her(x=APART, turn=0.25, face=dict(brow=0.1, mouth='line')), herFaceAt=[[rel(21, 2), dict(mouth='smile', eyes='half')]], him=him(), blanket=BL_HER)
P[22] = dict(cam=FAR, her=her(x=APART, face=HAPPY), herTo=her(face=HAPPY), him=him(face=SURPR), blanket=BL_HER, blanketTo=BL_BOTH, aT=0.1, bT=0.9)
P[23] = dict(cam=wide(6.4), cam2=wide(5.8), her=her(turn=0.3, face=HAPPY), him=him(turn=-0.3, face=HAPPY), blanket=BL_BOTH)
P[24] = dict(cam=cu(MX, 0.9), him=him(face=dict(mouth='line', eyes='half')), her=her(), blanket=BL_BOTH)
P[25] = dict(cam=cu(MX), him=him(tilt=0.1, face=dict(mouth='smile', eyes='closed', brow=-0.15)), her=her(), blanket=BL_BOTH)
P[26] = dict(cam=wide(6.4), cam2=wide(5.8), her=her(face=HAPPY), herTo=her(**SLEEP), him=him(face=HAPPY), blanket=BL_BOTH, aT=0.2, bT=1.1)
P[27] = dict(cam=dict(x=0.1, y=1.6, z=3.6, tx=0.1, ty=1.45, tz=-0.5, fov=30), her=her(**SLEEP), him=him(face=dict(brow=-0.2, browY=0.04, mouth='line')), blanket=BL_BOTH)
P[28] = dict(cam=cu(MX, 1.2), cam2=cu(MX, 0.72), her=her(**SLEEP), him=him(face=SCARED), blanket=BL_BOTH)

# ---------- animations (bouche qui parle, gestes, mouvements) ----------
A = {
 0: dict(herAnim='snuggle', himAnim='snuggle'),
 1: dict(herAnim='snuggle'),
 2: dict(herAnim='angry,tremble'),
 3: dict(talk=['him', rel(3, 2)], himAnim='gesture'),
 4: dict(talk=['her', rel(4, 2)], herAnim='angry'),
 5: dict(herAnim='shake', himAnim='nod'),
 6: dict(otherAnim='sway', himAnim='sway'),
 7: dict(talk=['him', rel(7, 2)], himAnim='gesture'),
 8: dict(talk=['her', rel(8, 2)], herAnim='nod'),
 9: dict(talk=['him', rel(9, 2)], himAnim='gesture,shake'),
 10: dict(himAnim='shrug'),
 11: dict(herAnim='shrug'),
 12: dict(otherAnim='sway'),
 13: dict(talk=['him', rel(13, 2)], himAnim='sad'),
 14: dict(talk=['her', rel(14, 2)], herAnim='angry,gestureL'),
 15: dict(himAnim='shake,tremble'),
 16: dict(herAnim='hop', himAnim='nod'),
 17: dict(himAnim='sad'),
 18: dict(talk=['him', rel(18, 2)], himAnim='gesture,nod'),
 19: dict(talk=['her', rel(19, 2)], herAnim='angry,gestureL'),
 20: dict(talk=['him', rel(20, 3)], himAnim='gesture,nod'),
 21: dict(herAnim='nod'),
 22: dict(herAnim='hop', himAnim='relief'),
 23: dict(herAnim='snuggle', himAnim='nod'),
 24: dict(),
 25: dict(himAnim='relief'),
 26: dict(herAnim='snuggle', himAnim='relief'),
 27: dict(himAnim='tremble'),
 28: dict(himAnim='tremble'),
}
for i, a in A.items(): P[i].update(a)

shots = []
for i in range(len(S)):
    p = copy.deepcopy(P[i]); p['t'] = round(start[i], 3); shots.append(p)
json.dump(shots, open('shots.json', 'w'), indent=0)
print(len(shots), 'plans')
