# enseigne 2027 en contours LED, posee derriere la colline (repere de la 1re image)
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
s=3; X0,Y0,W,H=230,220,1480,520   # zone texture dans l'image 1
FT='/home/user/skillora./laws/x/temu/fonts/ArchivoBlack-Regular.ttf'
ft=ImageFont.truetype(FT,1000);Hc=116.;bas=556.;cx=962.
big=Image.new('L',(9000,1300),0);d=ImageDraw.Draw(big);x=100
for ch in 'OKAY CHERI':
    if ch==' ': x+=330;continue
    d.text((x,100),ch,font=ft,fill=255);x+=d.textlength(ch,font=ft)+38
b=big.getbbox();m=np.array(big.crop(b))
k=Hc*s/m.shape[0];m=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
M=np.zeros((H*s,W*s),np.uint8);px=int((cx-X0)*s-m.shape[1]/2);py=int((bas-Y0)*s-m.shape[0]);M[py:py+m.shape[0],px:px+m.shape[1]]=m
M=cv2.GaussianBlur(M,(0,0),2.2);cs,_=cv2.findContours((M>127).astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
core=np.zeros((H*s,W*s),np.float32);tube=core.copy();pas=4.2*s;rl=np.random.default_rng(3)
for c in cs:
    c=c[:,0].astype(float);n=len(c);c=np.stack([cv2.GaussianBlur(np.r_[c[-9:,j],c[:,j],c[:9,j]].reshape(-1,1),(1,9),0)[9:-9,0] for j in (0,1)],1)
    cv2.polylines(tube,[np.round(c*16).astype(np.int32)],True,1.,int(1.9*s),cv2.LINE_AA,4)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[c,c[:1]],axis=0),axis=1))];nb=int(round(L[-1]/pas))
    for l in np.linspace(0,L[-1],nb,endpoint=False):
        i=min(np.searchsorted(L,l),n-1);cv2.circle(core,tuple(int(v*16) for v in c[i]),int(1.15*s*16),float(rl.uniform(.7,1.15)),-1,cv2.LINE_AA,4)
# ligne de crete + arbres (silhouettes noires devant le bas des chiffres)
xs=np.arange(W*s)/s+X0
y=np.interp(xs,[230,380,520,700,860,1000,1150,1300,1450,1600,1710],[538,543,549,553,551,554,555,551,548,541,536])
rg=np.random.default_rng(21)
def br(per,amp):
    p=np.arange(X0-per,X0+W+2*per,per);return np.interp(xs,p,rg.uniform(-1,1,len(p)))*amp
y=y+br(70,2.5)+br(19,2.2)+br(7,1.8)+br(3,.8)
for tx,h,w in ((455,9,12),(480,6,9),(742,7,10),(1012,8,10),(1338,9,12),(1362,6,8)):
    y-=.62*h*np.exp(-np.abs((xs-tx)/(w*1.25))**3)*(1+br(4,.22))
yy=np.arange(H*s)[:,None]/s+Y0
air=np.clip((y[None]-yy)*1.3+.5,0,1).astype(np.float32)
G=lambda a,q:cv2.GaussianBlur(a,(0,0),q*s)
light=np.stack([.30,.66,1.0]).astype(np.float32)   # BGR lineaire : dore chaud
blanc=np.array([.62,.88,1.],np.float32)
E0=tube*.55+core*2.6
a=(G(E0,.8)[...,None]*blanc*1.9+(G(E0,2.4)[...,None]*.55+G(E0,7)[...,None]*.07)*light)*air[...,None]
halo=(G(E0,20)*.03+G(E0,60)*.025)[...,None]*light*(0.25+.75*G(air,2.))[...,None]
fx=np.clip(np.minimum.reduce([xs-X0,X0+W-xs])/190,0,1)[None,:,None];fy=np.clip(np.minimum(yy-Y0,Y0+H-yy)/170,0,1)[...,None]
T=a+np.clip(halo-.0012,0,None)*(fx*fx*(3-2*fx)*fy*fy*(3-2*fy))
np.save('ens2.npy',T.astype(np.float32));np.save('air2.npy',air)
# apercu sur l'image 1
def lin(u): return (u/255.)**2.2
if __name__=='__main__':
    A=lin(cv2.imread('f/0537.jpg').astype(np.float32));P=np.array([[1/s,0,X0],[0,1/s,Y0]],np.float32)
    small=cv2.resize(T,(W,H),interpolation=cv2.INTER_AREA);A[Y0:Y0+H,X0:X0+W]+=small
    o=(255*np.clip(1-np.exp(-A*1.0) if 0 else A,0,1)**(1/2.2)).astype(np.uint8);cv2.imwrite('ap2.png',o)
