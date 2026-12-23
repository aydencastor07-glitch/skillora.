"""Radiographie animée d'un poignet qui se casse (peinte par calcul) -> rendu3d/poignet/%03d.jpg"""
import numpy as np,cv2,math,os
PW,PH=1500,2500; rng=np.random.default_rng(5)
def bruit(s,g=1): return cv2.resize(cv2.GaussianBlur(rng.normal(0,1,(PH//s+2,PW//s+2)).astype(np.float32),(0,0),1),(PW,PH),interpolation=cv2.INTER_CUBIC)*g
TR=bruit(3,1.3)+bruit(6,1.0); GR=rng.normal(0,1,(PH,PW)).astype(np.float32)
def poly(P): m=np.zeros((PH,PW),np.uint8); cv2.fillPoly(m,[np.int32(np.array(P)*16)],255,cv2.LINE_AA,4); return m
def dens(m,cort,tête=None,force=1.):
    """épaisseur osseuse : corticale dense au bord, canal plus sombre, trame aux extrémités"""
    d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5); a=cv2.GaussianBlur(m,(0,0),1.6).astype(np.float32)/255; c=np.exp(-((d-cort*.55)/(cort*.75))**2); R=max(1.,d.max()); vol=np.sqrt(np.clip(1-(1-d/R)**2,0,1))
    return a*(.34*vol+.62*c+.20+TR*.030*(1+(.9*tête if tête is not None else 0)))*force
def long_(a,b,W,cort,courbe=0):
    a,b=np.array(a,float),np.array(b,float); u=(b-a); L=np.hypot(*u); u/=L; n=np.array([-u[1],u[0]]); T=np.linspace(0,1,120); k=np.linspace(0,1,len(W)); from scipy.interpolate import PchipInterpolator as Q
    w=Q(k,W)(T); rb=np.minimum(1,np.sqrt(np.clip(1-(1-np.clip(np.minimum(T,1-T)*L/ (np.array(W)[[0]]*.62),0,1))**2,0,1))); w=w*rb; c=[a+u*t*L+n*courbe*math.sin(math.pi*t) for t in T]
    g=[p+n*q for p,q in zip(c,w)]+[p-n*q for p,q in list(zip(c,w))[::-1]]; m=poly(g); yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32); t=((xx-a[0])*u[0]+(yy-a[1])*u[1])/L; tete=np.clip(abs(t-.5)*2-.55,0,1)*2
    return dens(m,cort,tete)
def blob(cx,cy,rx,ry,rot,s,cort=11):
    r=np.random.default_rng(s); th=np.linspace(0,2*math.pi,90,endpoint=False); f=1+sum(r.uniform(-.075,.075)*np.cos(k*th+r.uniform(0,6.28)) for k in (2,3,4)); x,y=rx*f*np.cos(th),ry*f*np.sin(th); c,q=math.cos(rot),math.sin(rot); return dens(poly(np.c_[cx+c*x-q*y,cy+q*x+c*y]),cort,np.ones((1,1),np.float32),.86)
def capsule(P,r):
    m=np.zeros((PH,PW),np.float32)
    for i in range(len(P)-1): cv2.line(m,tuple(map(int,P[i])),tuple(map(int,P[i+1])),1.,int(r[i]*2),cv2.LINE_AA)
    return m
# --- main (partie distale)
D=np.zeros((PH,PW),np.float32); peauM=np.zeros_like(D)
doigts=[((520,1165),-.20,(300,205,130,92)),((660,1120),-.075,(335,240,155,100)),((800,1110),.03,(345,262,172,104)),((930,1135),.13,(330,225,138,98))]
for (x,y),a,L in doigts:
    p=np.array([x,y],float); C=[p.copy()]
    for k,l in enumerate(L):
        q=p+np.array([math.sin(a)*l,-math.cos(a)*l]); w=[52,38,28,27,31,46,44][::1]; z=(1,.82,.70,.60)[k]; W=[v*z for v in w] if k<3 else [36,24,18,16,20,17]
        D+=long_(p,q,W,10*z+2); C.append(q.copy()); p=q+np.array([math.sin(a)*11,-math.cos(a)*11])
    C[-1]+=np.array([math.sin(a),-math.cos(a)])*24; peauM=np.maximum(peauM,capsule(C,[92,78,66,58]))
p=np.array([1040,1215],float); a=.80; C=[p.copy()]
for k,l in enumerate((225,165,120)):
    q=p+np.array([math.sin(a)*l,-math.cos(a)*l]); D+=long_(p,q,[v*(1,.86,.75)[k] for v in ([54,40,30,29,34,47,44] if k<2 else [40,27,20,18,21,18])],11); C.append(q.copy()); p=q+np.array([math.sin(a)*11,-math.cos(a)*11]); a-=.13
peauM=np.maximum(peauM,capsule(C,[110,84,68]))
for c in((585,1270,58,50,.2,1),(705,1235,54,72,.1,2),(845,1205,56,46,-.2,3),(965,1232,62,50,.35,4),(560,1360,46,42,.3,5),(655,1375,58,60,-.5,6),(785,1368,66,58,.2,7),(925,1335,50,88,.75,8)): D+=blob(*c)
# --- avant-bras
RAD=long_((850,1432),(812,2700),[118,122,96,72,62,58,58,60,62,64,66,66],19,-18); ULN=long_((588,1455),(640,2700),[50,58,50,46,46,48,50,52,54,56,58,60],16,14)
yy,xx=np.mgrid[0:PH,0:PW].astype(np.float32); Z=np.array([(700,1660),(742,1602),(775,1630),(812,1570),(846,1606),(882,1540),(915,1572),(960,1520),(1000,1505)],float)
ligne=np.interp(xx[0],Z[:,0],Z[:,1])[None]; haut=1/(1+np.exp((yy-ligne)/1.6))
D=D+RAD*haut; B=RAD*(1-haut)+ULN
peauM=np.maximum(peauM,capsule([(735,1250),(760,1120)],[300])); peauM=np.maximum(peauM,capsule([(735,1200),(720,1500),(715,2700)],[250,232])); peau=cv2.GaussianBlur(peauM,(0,0),20); pd=cv2.GaussianBlur(peauM,(0,0),70); peau=peau*(.16+.20*pd)*(1+.05*bruit(40,1))
def plaque(g):
    """g : 0 = intact, 1 = cassé (fragment + main déplacés)"""
    r=math.radians(-6.5)*g; c,s=math.cos(r),math.sin(r); px,py=700,1610; M=np.float32([[c,-s,px-c*px+s*py+26*g],[s,c,py-s*px-c*py-20*g]]); d=cv2.warpAffine(D,M,(PW,PH),flags=cv2.INTER_CUBIC); q=cv2.warpAffine(peau,M,(PW,PH)); t=np.clip((yy-1500)/420,0,1); q=q*(1-t)+peau*t; return d+B+q
def teinte(X):
    v=1-np.exp(-1.12*X); v=np.clip(v*1.12-.015,0,1)[...,None]; return np.float32([.105,.05,.022])*(1-v)+v*(np.float32([1.0,.90,.76])*(1-v)+np.float32([1,.99,.96])*v)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def main():
    os.makedirs('rendu3d/poignet',exist_ok=True); base={g:teinte(plaque(g)) for g in (0,.35,.8,1.08,1.)}; N=60; F=22
    for i in range(N):
        g=0 if i<F else (.35 if i<F+1 else .8 if i<F+2 else 1.08 if i<F+4 else 1.); I=base[g]; e=ease((i-9)/(F-11)); k=.80+.02*i/9*(1-e)+.72*e+(.10*ease((i-F)/38)); cx,cy=750+75*e,990+600*e; rot=.035*(1-e)-.02*e
        if i>=F: q=max(0,1-(i-F)/9); cx+=math.sin(i*2.9)*26*q; cy+=math.cos(i*3.7)*30*q
        c,s=math.cos(rot)*k,math.sin(rot)*k; M=np.float32([[c,-s,540-c*cx+s*cy],[s,c,960-s*cx-c*cy]]); C=cv2.warpAffine(I,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        by=(i*46)%2300-190; Y=np.arange(1920,dtype=np.float32)[:,None,None]; C=C*(1+.34*np.exp(-((Y-by)/60)**2))+np.exp(-((Y-by)/5)**2)*np.float32([.5,.36,.12])*(1 if i<F else .35)
        if i>=F:
            a=ease((i-F+1)/3)*(.72+.28*math.cos((i-F)*.55)); A=np.zeros((1920,1080),np.float32); P=[(M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]) for x,y in Z[1:-1]+np.array([8,-10])]; cv2.polylines(A,[np.int32(np.array(P)*16)],False,1.,9,cv2.LINE_AA,4)
            H=cv2.GaussianBlur(A,(0,0),12)*2.2+cv2.GaussianBlur(A,(0,0),46)*4.2; C=C*(1-np.clip(H*.42,0,.7)[...,None]*a)+H[...,None]*np.float32([.10,.08,1.])*a*.85+cv2.GaussianBlur(A,(0,0),2)[...,None]*np.float32([.55,.6,1])*a
        n=cv2.warpAffine(GR,np.float32([[1,0,-(i*137)%300],[0,1,-(i*89)%400]]),(1080,1920)); C=C*(1+.045*n[...,None])+.006*n[...,None]; cv2.imwrite(f'rendu3d/poignet/{i:03d}.jpg',np.clip(C*255,0,255).astype(np.uint8),[1,94])
main()
