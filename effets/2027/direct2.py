# etape 3 : recalage direct avec vrai flou de mouvement (obturateur estime)
import cv2,numpy as np,sys
from multiprocessing import Pool
from scipy.spatial.transform import Rotation as Ro, Slerp
f=1450.;N=629;rv=np.load('r1450.npy')
cv2.setNumThreads(1)
K=np.array([[f,0,960],[0,f,540],[0,0,1]]);Ki=np.linalg.inv(K)
s=.5;S=np.diag([s,s,1.]);Si=np.linalg.inv(S)
OX,OY,MW,MH=-400,350,2600,520   # zone de la mosaique (repere image 1) horizon seul
T=np.array([[1,0,-OX],[0,1,-OY],[0,0,1.]]);Ti=np.linalg.inv(T)
Rs=[Ro.from_rotvec(v) for v in rv]
lin=lambda i:np.clip((cv2.resize(cv2.imread(f'f/{i+1:04d}.jpg').astype(np.float32),(960,540),interpolation=cv2.INTER_AREA).max(2)/255-.02),0,1)
def H(R,z=0): return K@np.diag([np.exp(z),np.exp(z),1])@R.as_matrix()@Ki
def w_ref(t):
    im=cv2.imread(f'f/{t+1:04d}.jpg').astype(np.float32).max(2)/255-.02
    M=T@np.linalg.inv(H(Rs[t]))
    a=cv2.warpPerspective(np.clip(im,0,1),M,(MW,MH));m=cv2.warpPerspective(np.ones_like(im),M,(MW,MH))
    a[m<.99]=np.nan;return a
sp=np.array([0]+[np.linalg.norm((Rs[i]*Rs[i-1].inv()).as_rotvec())*f for i in range(1,N)])
def traj(t,sh):
    # petites rotations relatives a t, aux instants dans l'obturateur
    a=(Rs[max(t-1,0)]*Rs[t].inv()).as_rotvec();b=(Rs[min(t+1,N-1)]*Rs[t].inv()).as_rotvec()
    v=(b-a)/2; n=int(np.clip(np.linalg.norm(v)*f*sh*s/2,1,15))|1
    return [Ro.from_rotvec(v*sh*x) for x in (np.linspace(-.5,.5,n) if n>1 else [0])]
def pr(x): return np.clip(x,0,1)**.45
def go(t):
    J=lin(t);J=cv2.GaussianBlur(J,(0,0),.8);best=None
    c0=cv2.perspectiveTransform(np.array([[[1000,690.]]]),H(Rs[t]))[0,0]
    if (Rs[t].apply([0,0,1])[2]<.5) or not(-900<c0[0]<2800 and -250<c0[1]<1300): return t,np.zeros(4),-1,0
    def syn(x,tr,sig):
        d=Ro.from_rotvec(x[:3]/f);a=0
        for r in tr:
            a=a+cv2.warpPerspective(MOS,S@H(r*d*Rs[t],x[3]/1000)@Ti,(960,540))
        a=a/len(tr);return pr(cv2.GaussianBlur(a,(0,0),.8)) if sig==0 else cv2.GaussianBlur(pr(cv2.GaussianBlur(a,(0,0),.8)),(0,0),sig)
    mk=cv2.warpPerspective(MSK,S@H(Rs[t])@Ti,(960,540))
    if mk.sum()<300: return t,np.zeros(4),-1,0
    wm=mk[np.nonzero(mk>.02)];tr=traj(t,SH);x=XI[t].copy()
    for sig in ((10,5,2,0) if not XI.any() else (4,1.5,0)):
        Y=pr(J);Y=cv2.GaussianBlur(Y,(0,0),sig) if sig else Y
        for it in range(7 if sig else 5):
            a=syn(x,tr,sig);ys,xs=np.nonzero(mk>.02);r=(Y-a)[ys,xs]
            Jc=[]
            for k,h in enumerate((1.5,1.5,3.,2.)):
                y=x.copy();y[k]+=h;Jc.append(((syn(y,tr,sig)-a)[ys,xs])/h)
            A=np.stack(Jc,1);w=wm/(1+(r/.08)**2)
            lam=np.diag([2e-3,2e-3,2e-4,.02]);prior=np.array([0,0,.004,.06])
            M=(A*w[:,None]).T@A+lam
            g=(A*w[:,None]).T@r-prior*(x-XI[t]*np.array([0,0,1,0]))
            dx=np.linalg.solve(M+np.diag(prior),g);dx=np.clip(dx,-25,25);x=x+dx
            if np.abs(dx[:3]).max()<.05: break
    a=syn(x,tr,0);e=(Y-a)[ys,xs];a0=syn(np.zeros(4),tr,0);e0=(Y-a0)[ys,xs]
    far=wm>.5;ys,xs=ys[far],xs[far]
    cc=np.corrcoef(Y[ys,xs],a[ys,xs])[0,1];c00=np.corrcoef(Y[ys,xs],a0[ys,xs])[0,1]
    return t,x,cc,c00
SH=float(sys.argv[1]) if len(sys.argv)>1 else .5
fr=[i for i in range(1,N) if sp[i]<5 and sp[min(i+1,N-1)]<5];
MOS=(cv2.imread('mosf.png',0).astype(np.float32)/255)**(1/.45)
MSK=np.zeros((MH,MW),np.float32);
def box(x0,y0,x1,y1,v): MSK[y0-OY:y1-OY,x0-OX:x1-OX]=v
box(430,520,1930,790,.04)
for b in ((500,610,690,702),(1000,535,1060,575),(1110,560,1930,745)): box(*b,1)
XI=np.load(sys.argv[2]) if len(sys.argv)>2 else np.zeros((N,4))
if __name__=='__main__':
    with Pool(4) as p: res=p.map(go,range(N),chunksize=4)
    x=np.stack([r[1] for r in res]);c=np.array([[r[2],r[3]] for r in res]);c=np.nan_to_num(c,nan=-1)
    np.save('xb.npy',x);np.save('cc.npy',c)
