"""planche des plans d'un clip (source 16:9, repères 0-1 tous les 10 %) : python3 plans.py clip2 sortie.jpg"""
import sys,re
from moteur import *
R=[tuple(map(eval,m)) for l in open(sys.argv[1]+'.py') for m in re.findall(r'c\.S\(([\d.+]+),([\d.+]+)',l)]; L=[]
for a,b in R:
    q=[a]+[x for x in CUTS if a+.02<x<b-.02]+[b]
    for k,(x,y) in enumerate(zip(q,q[1:])):
        for t in ([x+.1,y-.15] if y-x>1.6 else [(x+y)/2]):
            f=cv2.resize(lire(int(t*FPS)),(480,270))
            for j in range(1,10): cv2.line(f,(j*48,0),(j*48,270 if j==5 else 10),(0,255,255),1)
            for c_,w_ in (((0,0,0),4),((0,255,255),1)): cv2.putText(f,f'{a:.0f}#{k} {t:.1f} ({y-x:.1f}s)',(4,262),0,.55,c_,w_)
            L.append(f)
while len(L)%5: L.append(np.zeros((270,480,3),np.uint8))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[i:i+5]) for i in range(0,len(L),5)]),[1,82])
