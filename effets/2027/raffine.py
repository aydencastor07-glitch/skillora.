# etape 2 : recaler chaque image sur des images cles nettes (pas de derive)
import cv2,numpy as np,sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
f=float(sys.argv[1]);out=sys.argv[2]
G=np.load('G.npy');N=len(G);rv0=np.load('rv0.npy')
c=np.array([960,540.]);K=np.array([[f/2,0,480],[0,f/2,270],[0,0,1]]);Ki=np.linalg.inv(K)
ray=lambda p:np.c_[(p-c)/f,np.ones(len(p))]
proj=lambda X:X[:,:2]/X[:,2:]*f+c
R0=[Ro.from_rotvec(v) for v in rv0]
def pts(k,lim=None):
    p=cv2.goodFeaturesToTrack(G[k],220,.02,7)[:,0]
    return p
cles={0:(R0[0],pts(0))}
def recale(t,pred):
    Ws,Qs,ws=[],[],[]
    # vitesse -> flou
    for k,(Rk,P) in cles.items():
        rel=pred*Rk.inv()
        H=K@rel.as_matrix()@Ki
        v=cv2.warpPerspective(G[k],H,(960,540))
        W=Rk.inv().apply(ray(P*2)); X=pred.apply(W)
        ok=X[:,2]>.2; q0=proj(X)/2
        ok&=(q0[:,0]>8)&(q0[:,0]<952)&(q0[:,1]>8)&(q0[:,1]<532)
        if ok.sum()<3: continue
        q0=q0[ok].astype(np.float32)[:,None]
        # flou de mouvement approx
        d=np.array([0.,0]) 
        if 0<t<N-1:
            a=proj((R0[t-1]*R0[t].inv()).apply([[0,0,1.]]))[0];b=proj((R0[t+1]*R0[t].inv()).apply([[0,0,1.]]))[0]; d=(a-b)/2/2*.5
        L=np.hypot(*d)
        if L>2:
            n=int(L)|1;ker=np.zeros((n+2,n+2),np.float32);m=(n+1)/2;u=d/L*n/2
            cv2.line(ker,tuple(int(round(z)) for z in (m-u)),tuple(int(round(z)) for z in (m+u)),1,1);v=cv2.filter2D(v,-1,ker/ker.sum())
        kw=dict(winSize=(41,41),maxLevel=3,criteria=(3,40,.005))
        q,s,_=cv2.calcOpticalFlowPyrLK(v,G[t],q0,None,**kw)
        r,s2,_=cv2.calcOpticalFlowPyrLK(G[t],v,q,None,**kw)
        g=(s[:,0]>0)&(s2[:,0]>0)&(np.abs(r-q0).max((1,2))<1.2)
        Ws.append(W[ok][g]);Qs.append(q[g][:,0]*2.)
    if not Ws or sum(map(len,Ws))<4: return pred,0,99
    W=np.vstack(Ws);Q=np.vstack(Qs);x0=pred.as_rotvec()
    fu=lambda x:np.r_[(proj(Ro.from_rotvec(x).apply(W))-Q).ravel(),(x-x0)*f*.15]
    o=least_squares(fu,x0,loss='cauchy',f_scale=2.)
    e=np.linalg.norm(proj(Ro.from_rotvec(o.x).apply(W))-Q,axis=1)
    return Ro.from_rotvec(o.x),int((e<4).sum()),float(np.median(e[e<4])) if (e<4).any() else 99
R=[R0[0]];info=[(200,0)]
for t in range(1,N):
    pred=R0[t]*R0[t-1].inv()*R[-1]
    r,n,e=recale(t,pred)
    if n>=8: r,n,e=recale(t,r)
    if n<5: r=pred
    R.append(r);info.append((n,e))
    # nouvelle cle : si vue differente et nette
    if t in (110,150,176,264): cles[t]=(r,pts(t))
rv=np.array([r.as_rotvec() for r in R]);np.save(out,rv);np.save('info.npy',np.array(info))
I=np.array(info);print(f,'n med',np.median(I[:,0]),'err med',np.median(I[:,1]),'moy',I[I[:,1]<50,1].mean(), 'faibles',int((I[:,0]<8).sum()))
for i in range(0,N,40): print(i+1,I[i].round(1),np.round(np.tan(rv[i])*f))
