# suivi du cote gauche : 2 lumieres fixes A et B (repere = image 537)
import cv2,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
f=float(__import__("sys").argv[1]);c=np.array([960,540.]);N=629
def comps(i):
    a=cv2.imread(f'f/{i:04d}.jpg').max(2);m=cv2.dilate((a>40).astype(np.uint8),np.ones((3,3)));n,_,s,_=cv2.connectedComponentsWithStats(m)
    o=[]
    for j in range(1,n):
        x,y,w,h,ar=s[j]
        if ar>25 and h<22 and x>1 and x+w<1919: # bande entiere seulement
            g=a[y:y+h,x:x+w].astype(float)*(a[y:y+h,x:x+w]>40);o.append((x+w/2,(g.sum(1)*np.arange(h)).sum()/g.sum()+y,w))
    return np.array(o).reshape(-1,3)
def suit(p0,rng):
    P={537:np.array(p0)};prev=P[537];v=np.zeros(2)
    for i in rng:
        o=comps(i);pr=prev+v
        if len(o):
            d=np.hypot((o[:,0]-pr[0]),3*(o[:,1]-pr[1]));k=d.argmin()
            if d[k]<45: P[i]=o[k,:2];v=P[i]-prev if i-1 in P or i+1 in P else v;prev=P[i];continue
        prev=pr
        if not(-60<pr[0]<1980): break
    return P

def suit2(p0,t0,rng,tol=60):
    P={t0:np.array(p0,float)};prev=P[t0];v=None
    for i in rng:
        o=comps(i);pr=prev+(v if v is not None else 0)
        if not len(o): break
        d=np.hypot(o[:,0]-pr[0],4*(o[:,1]-pr[1]));k=d.argmin()
        if d[k]>(tol if v is not None else 130): break
        P[i]=o[k,:2];v=P[i]-prev;prev=P[i]
    return P
A={**suit((964.5,567.),range(538,570)),**suit((964.5,567.),range(536,500,-1))}
B={**suit((1218.5,572.3),range(538,570)),**suit((1218.5,572.3),range(536,500,-1))}
B.pop(548,None)
C={**suit2((1496.5,609),510,range(511,513)),**suit2((1496.5,609),510,range(509,498,-1)),**suit2((1581.5,644.),561,range(560,558,-1)),**suit2((1581.5,644.),561,range(562,576))}
C.pop(510,None);C.update({562:(1492,642),563:(1416,640),564:(1344,640),565:(1279,641),566:(1216.5,642),567:(1157,642),568:(1099,642),569:(1046,642),570:(994,642)});C={k:np.array(v,float) for k,v in C.items()}
print('A',min(A),max(A),'B',min(B),max(B),'C',sorted(C))
ray=lambda p:np.r_[(np.asarray(p)-c)/f,1]
pj=lambda X:X[:2]/X[2]*f+c
a0,b0=ray(np.mean([A[i] for i in (535,536,538,539)],0)),ray(np.mean([B[i] for i in (535,536,538,539)],0))
def solve(c0=None,seqs=(range(537,576),range(536,498,-1))):
    R={};F={}
    for seq in seqs:
        x=np.zeros(3)
        for i in seq:
            ob=[(a0,A[i])] if i in A else []
            if i in B: ob.append((b0,B[i]))
            if c0 is not None and i in C: ob.append((c0,C[i]))
            if not ob: continue
            def e(z):
                r=Ro.from_rotvec(z);return np.r_[np.concatenate([pj(r.apply(q))-p for q,p in ob]),(z[2]-x[2])*f*(.03 if len(ob)>1 else .5)]
            o=least_squares(e,x+0,loss='soft_l1',f_scale=3);x=o.x;R[i]=x.copy();F[i]=np.round(o.fun[:-1],1)
    return R,F
R,_=solve()
cs=[(i,Ro.from_rotvec(R[i]).inv().apply(ray(C[i]))) for i in sorted(C) if i in B and i in R]
cs=[(i,v/np.linalg.norm(v)) for i,v in cs];print([(i,np.round(v,3).tolist()) for i,v in cs])
c0=np.mean([v for i,v in cs if i in (511,512,559,560,562)],0)
R,F=solve(c0)
ks=np.array(sorted(R));Z=np.array([R[i] for i in ks])
t=np.arange(ks[0],ks[-1]+1);Z=np.stack([np.interp(t,ks,Z[:,k]) for k in range(3)],1)
from scipy.signal import savgol_filter
Zs=savgol_filter(Z,5,2,axis=0)
for i,z in zip(t,Zs):
    r=Ro.from_rotvec(z);g=[pj(r.apply(ray(q)))[0].round() for q in ((430,560),(1490,560))];print(i,F.get(i),'mot de',g[0],'a',g[1],'roulis',round(z[2]*57.3,2))
np.save('RG.npy',np.c_[t,Zs])
