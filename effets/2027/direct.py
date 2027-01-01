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
    tr=traj(t,SH);x=np.zeros(4)
    for sig in (5,2,0):
        Y=pr(J);Y=cv2.GaussianBlur(Y,(0,0),sig) if sig else Y
        for it in range(7 if sig else 5):
            a=syn(x,tr,sig);ys,xs=np.nonzero(mk>.5);r=(Y-a)[ys,xs]
            Jc=[]
            for k,h in enumerate((1.5,1.5,3.,2.)):
                y=x.copy();y[k]+=h;Jc.append(((syn(y,tr,sig)-a)[ys,xs])/h)
            A=np.stack(Jc,1);w=1/(1+(r/.08)**2)
            lam=np.diag([2e-3,2e-3,2e-4,.02]);prior=np.array([0,0,0,.03*3])
            M=(A*w[:,None]).T@A+lam
            g=(A*w[:,None]).T@r-prior*x*np.array([0,0,0,1])
            dx=np.linalg.solve(M+np.diag(prior),g);dx=np.clip(dx,-25,25);x=x+dx
            if np.abs(dx[:3]).max()<.05: break
    a=syn(x,tr,0);e=(Y-a)[ys,xs];a0=syn(np.zeros(4),tr,0);e0=(Y-a0)[ys,xs]
    cc=np.corrcoef(Y[ys,xs],a[ys,xs])[0,1];c00=np.corrcoef(Y[ys,xs],a0[ys,xs])[0,1]
    return t,x,cc,c00
SH=float(sys.argv[1]) if len(sys.argv)>1 else .5
fr=[i for i in range(1,N) if sp[i]<5 and sp[min(i+1,N-1)]<5];
st=np.stack(Pool(4).map(w_ref,fr[::max(1,len(fr)//24)]))
MOS=np.nan_to_num(np.nanmedian(st,0)).astype(np.float32);cv2.imwrite('mos.png',255*MOS**.45)
MSK=np.zeros((MH,MW),np.float32);MSK[520-OY:800-OY,430-OX:1930-OX]=1
if __name__=='__main__':
    test=sys.argv[2:]
    ts=[int(a)-1 for a in test] or range(N)
    with Pool(4) as p: res=p.map(go,ts,chunksize=4)
    if test:
        for r in res: print(SH,r[0]+1,r[1].round(1),'corr',round(r[2],3),'avant',round(r[3],3))
    else:
        np.save('x.npy',np.stack([r[1] for r in res]));np.save('cc.npy',np.array([[r[2],r[3]] for r in res]))
