import sys;ARG=sys.argv[1:];sys.argv=['x','.5']
exec(open('direct.py').read().split("fr=[i for i")[0])
ENS=np.minimum(np.load('ens.npy'),1.25);x=np.load('xs.npy')
E1=cv2.resize(ENS,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)  # 1.5x
A=np.array([[1/1.5,0,440],[0,1/1.5,200],[0,0,1.]])
SH=.42
def corr(t): return Ro.from_rotvec(x[t,:3]/f)*Rs[t]
def rend(t):
    im=cv2.imread(f'f/{t+1:04d}.jpg').astype(np.float32);R=corr(t)
    a=(corr(max(t-1,0))*R.inv()).as_rotvec();b=(corr(min(t+1,N-1))*R.inv()).as_rotvec();v=(b-a)/2
    c=cv2.perspectiveTransform(np.array([[[500,660.],[1420,660],[960,330]]]),H(R,x[t,3]/1000))[0]
    if R.apply([0,0,1.])[2]<.4 or c[:,0].max()<-150 or c[:,0].min()>2070 or c[:,1].max()<-60: return im.astype(np.uint8),0
    n=int(np.clip(np.linalg.norm(v)*f*SH/1.6,1,41))|1;L=0
    for q in (np.linspace(-.5,.5,n) if n>1 else [0]):
        L=L+cv2.warpPerspective(ENS if 0 else E1,H(Ro.from_rotvec(v*SH*q)*R,x[t,3]/1000)@A,(1920,1080),flags=cv2.INTER_LINEAR)
    L=L/n
    lin_=(im/255)**2.2;o=1-(1-np.clip(lin_,0,1))*np.clip(1-L,0,1)
    o=255*np.clip(o,0,1)**(1/2.2)
    g=np.random.default_rng(t).normal(0,.9,(540,960,1)).astype(np.float32);g=cv2.resize(g,(1920,1080))[...,None]
    o=np.where(L.max(2,keepdims=True)>2e-5,o+g*np.clip(o/12,0,1),im)
    return np.clip(o+.5*(L.max(2,keepdims=True)>2e-5),0,255).astype(np.uint8),1

# deuxieme enseigne (gauche), posee par-dessus la video 2027
ENS2=np.minimum(np.load('ens2.npy'),1.25);E2=cv2.resize(ENS2,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
F2=960.;SH2=.3;K2=np.array([[F2,0,960],[0,F2,540],[0,0,1]]);K2i=np.linalg.inv(K2);A2=np.array([[1/1.5,0,230],[0,1/1.5,220],[0,0,1.]])
RG={int(r[0]):Ro.from_rotvec(r[1:]) for r in np.load('RG.npy')}
gx,gy=np.meshgrid((np.arange(0,1920,8)+4-960)/F2,(np.arange(0,1080,8)+4-540)/F2);GR=np.stack([gx,gy,np.ones_like(gx)],-1).reshape(-1,3).astype(np.float64)
rend1=rend
def rend(t):
    im,k=rend1(t);i=t+1
    if i not in RG: return im,k
    R=RG[i];v=((RG.get(i+1,R)*R.inv()).as_rotvec()-(RG.get(i-1,R)*R.inv()).as_rotvec())/(1 if i+1 not in RG or i-1 not in RG else 2)
    n=int(np.clip(np.linalg.norm(v)*F2*SH2/1.6,1,41))|1;L=0
    for q in (np.linspace(-.5,.5,n) if n>1 else [0]):
        L=L+cv2.warpPerspective(E2,K2@(Ro.from_rotvec(v*SH2*q)*R).as_matrix()@K2i@A2,(1920,1080),flags=cv2.INTER_LINEAR)
    z=(GR@R.as_matrix())[:,2].reshape(gx.shape)   # devant / derriere la camera de reference
    L=L/n*cv2.resize((z>.12).astype(np.float32),(1920,1080))[...,None]
    if L.max()<2e-4: return im,k
    im=im.astype(np.float32);o=1-(1-(im/255)**2.2)*np.clip(1-L,0,1);o=255*np.clip(o,0,1)**(1/2.2)
    g=np.random.default_rng(t+9000).normal(0,.9,(540,960,1)).astype(np.float32);g=cv2.resize(g,(1920,1080))[...,None]
    o=np.where(L.max(2,keepdims=True)>2e-5,o+g*np.clip(o/12,0,1)+.5,im)
    return np.clip(o,0,255).astype(np.uint8),k
if __name__=='__main__':
    if ARG[0]=='planche':
        fr=[int(a) for a in ARG[2:]]
        with Pool(4) as p: r=p.map(rend,[a-1 for a in fr])
        im=[cv2.resize(a,(960,540),interpolation=cv2.INTER_AREA) for a,_ in r]
        im=[(255*(a/255.)**.7).astype(np.uint8) for a in im]
        for a,i in zip(im,fr): cv2.putText(a,str(i),(8,26),0,.8,(0,255,255),2)
        while len(im)%3: im.append(im[0]*0)
        cv2.imwrite(ARG[1],np.vstack([np.hstack(im[k:k+3]) for k in range(0,len(im),3)]))
    else:
        import subprocess
        pts=np.loadtxt('pts.txt');sl=np.round((pts-pts[0])*359/12).astype(int);rep=np.r_[np.diff(sl),1]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','359/12','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','v2.mp4'],stdin=subprocess.PIPE)
        vis=[]
        with Pool(4) as P:
            for j,(a,k) in enumerate(P.imap(rend,range(N),chunksize=4)):
                for _ in range(rep[j]): p.stdin.write(a.tobytes())
                vis.append(k)
        p.stdin.close();p.wait();np.save('vis2.npy',vis);print('fini',sum(vis))
