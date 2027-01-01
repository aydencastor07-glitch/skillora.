# etape 1 : suivi image a image, modele rotation camera (focale f)
import cv2,numpy as np,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
N=629; f=float(sys.argv[1]) if len(sys.argv)>1 else 1450.
def g(i):
    a=cv2.imread(f'f/{i:04d}.jpg').max(2).astype(np.float32)/255
    a=np.clip(a-.02,0,1)**.45
    return (255*cv2.GaussianBlur(cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA),(0,0),1.6)).astype(np.uint8)
G=[None]+[g(i) for i in range(1,N+1)]
np.save('G.npy',np.stack(G[1:]))
c=np.array([960,540.])
ray=lambda p:np.c_[(p-c)/f,np.ones(len(p))]
def proj(X): return X[:,:2]/X[:,2:]*f+c
rv=[np.zeros(3)]; inl=[0]
for i in range(1,N):
    a,b=G[i],G[i+1]
    p=cv2.goodFeaturesToTrack(a,150,.02,8)
    if p is None: rv.append(rv[-1]);inl.append(0);continue
    # prediction
    R0=Ro.from_rotvec(rv[-1]); 
    R1=Ro.from_rotvec(rv[-2]) if len(rv)>1 else R0
    pred=R0*R1.inv()*R0
    W=R0.inv().apply(ray(p[:,0]*2))
    q0=(proj(pred.apply(W))/2).astype(np.float32)[:,None]
    kw=dict(winSize=(31,31),maxLevel=4,criteria=(3,40,.005))
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,q0.copy(),flags=cv2.OPTFLOW_USE_INITIAL_FLOW,**kw)
    r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,p.copy(),flags=cv2.OPTFLOW_USE_INITIAL_FLOW,**kw)
    ok=(s[:,0]>0)&(s2[:,0]>0)&(np.abs(r-p).max((1,2))<1)
    if ok.sum()<3: rv.append(pred.as_rotvec());inl.append(0);continue
    W=W[ok];Q=q[ok][:,0]*2.
    best=None
    for st in (rv[-1],pred.as_rotvec()):
        o=least_squares(lambda x:(proj(Ro.from_rotvec(x).apply(W))-Q).ravel(),st,loss='cauchy',f_scale=1.5)
        if best is None or o.cost<best.cost: best=o
    e=np.linalg.norm(proj(Ro.from_rotvec(best.x).apply(W))-Q,axis=1)
    rv.append(best.x);inl.append(int((e<3).sum()))
rv=np.array(rv);np.save('rv0.npy',rv)
for i in range(0,N,20): print(i+1,inl[i],np.round(np.tan(rv[i])*f,0))
print('faibles',[i+1 for i in range(N) if inl[i]<5])
