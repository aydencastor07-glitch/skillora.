"""Moteur de clips verticaux : vraie vidéo + animations 3D fusionnées (détourage, ralenti fluide, balle 3D, HUD, sous-titres, mix)."""
import os,sys,json,math,subprocess,random
import numpy as np, cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
ICI=os.path.dirname(os.path.abspath(__file__)); TMP=os.environ.get('CLIP_TMP','/tmp/claude-0/s/124303077270/scratchpad')
FR=TMP+'/fr'; MA=TMP+'/masques'; os.makedirs(MA,exist_ok=True)
W,H=1080,1920; FPS=24000/1001; POL=ICI+'/../../temu/fonts/'
JAUNE=(34,206,255); BLANC=(255,255,255); ROUGE=(58,52,255); CYAN=(255,214,90); OR=(40,190,255)
idx=lambda t:t*FPS
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ease(x): x=cl(x); return x*x*(3-2*x)
def sortie(x): return 1-(1-cl(x))**3
def rebond(x):
    x=cl(x); return 1+2.2*(x-1)**3+1.2*(x-1)**2
def fen(t,a,b,ein=.12,eout=.12): return cl((t-a)/ein)*cl((b-t)/eout)  # 0..1 entrée/sortie
def interp(k,t):  # clés [(t,v...)] interpolation douce monotone
    if t<=k[0][0]: return np.array(k[0][1:],float)
    if t>=k[-1][0]: return np.array(k[-1][1:],float)
    for i in range(len(k)-1):
        if k[i][0]<=t<=k[i+1][0]: u=(t-k[i][0])/max(1e-6,k[i+1][0]-k[i][0]); break
    p=lambda j:np.array(k[max(0,min(len(k)-1,j))][1:],float); T=lambda j:k[max(0,min(len(k)-1,j))][0]
    a,b=p(i),p(i+1); d=T(i+1)-T(i); ma=(b-p(i-1))/max(1e-6,T(i+1)-T(i-1))*d if i>0 else (b-a); mb=(p(i+2)-a)/max(1e-6,T(i+2)-T(i))*d if i+2<len(k) else (b-a)
    s=b-a; ma=np.where(ma*s<=0,0,np.sign(s)*np.minimum(abs(ma),3*abs(s))); mb=np.where(mb*s<=0,0,np.sign(s)*np.minimum(abs(mb),3*abs(s)))
    u2,u3=u*u,u**3; return (2*u3-3*u2+1)*a+(u3-2*u2+u)*ma+(-2*u3+3*u2)*b+(u3-u2)*mb
def lin(k,t): return np.array([np.interp(t,[q[0] for q in k],[q[j] for q in k]) for j in range(1,len(k[0]))])
# ---------- images source ----------
@lru_cache(12)
def src(i):
    f=cv2.imread(f'{FR}/{i:06d}.jpg')
    if f is None: raise FileNotFoundError(i)
    return f
@lru_cache(8)
def flot(i,j):
    g=lambda a:cv2.cvtColor(cv2.resize(src(a),(640,360),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=d.calc(g(i),g(j),None); f=cv2.GaussianBlur(f,(0,0),1.2); return cv2.resize(f,(1280,720))*2
GX,GY=np.meshgrid(np.arange(1280,dtype=np.float32),np.arange(720,dtype=np.float32))
def melange(A,B,i,t):
    a,b=flot(i,i+1),flot(i+1,i); m0=np.dstack([GX-t*a[...,0],GY-t*a[...,1]]); m1=np.dstack([GX-(1-t)*b[...,0],GY-(1-t)*b[...,1]])
    P=cv2.remap(A,m0,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(B,m1,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(P,1-t,Q,t,0)
def image(fi,flou=True):
    i=int(math.floor(fi+1e-6)); t=fi-i
    if t<.04: return src(i)
    if t>.96: return src(i+1)
    return melange(src(i),src(i+1),i,t) if flou else src(int(round(fi)))
_S=None
@lru_cache(8)
def masque_src(i,boite):
    global _S
    x0,y0,x1,y1=boite; p=f'{MA}/{i:06d}_{x0}_{y0}_{x1}_{y1}.png'; m=cv2.imread(p,0) if os.path.exists(p) else None
    if m is None and i%2 and not os.environ.get('CALCUL'):  # image impaire non calculée : interpolée entre ses voisines
        q=[f'{MA}/{j:06d}_{x0}_{y0}_{x1}_{y1}.png' for j in (i-1,i+1)]
        if all(map(os.path.exists,q)):
            A,B=(cv2.imread(z,0) for z in q); a,b=flot(i,i-1),flot(i,i+1); P=cv2.remap(A,np.dstack([GX+a[...,0],GY+a[...,1]]),None,cv2.INTER_LINEAR); Q=cv2.remap(B,np.dstack([GX+b[...,0],GY+b[...,1]]),None,cv2.INTER_LINEAR); return cv2.addWeighted(P,.5,Q,.5,0)
    if m is None:
        if os.environ.get('APERCU'): j=min((int(z[:6]) for z in os.listdir(MA) if z.endswith(f'_{x0}_{y0}_{x1}_{y1}.png')),key=lambda z:abs(z-i),default=None); return cv2.imread(f'{MA}/{j:06d}_{x0}_{y0}_{x1}_{y1}.png',0) if j is not None and abs(j-i)<12 else np.zeros((720,1280),np.uint8)
        if _S is None:
            sys.path.insert(0,TMP+'/seg'); import seg; _S=(seg,seg.charge('medium',int(os.environ.get('TH','1'))))
        m=np.zeros((720,1280),np.uint8); m[y0:y1,x0:x1]=(_S[0].masque(_S[1],src(i)[y0:y1,x0:x1])*255).astype(np.uint8); q=p+f'.{os.getpid()}.png'; cv2.imwrite(q,m); os.replace(q,p)
    return m
def masque(fi,boite):
    i=int(math.floor(fi+1e-6)); t=fi-i
    if t<.04: return masque_src(i,boite)
    if t>.96: return masque_src(i+1,boite)
    return melange(masque_src(i,boite),masque_src(i+1,boite),i,t)
# ---------- sprites ----------
@lru_cache(400)
def police(nom,t): return ImageFont.truetype(POL+nom,t)
@lru_cache(300)
def txt(s,nom='Anton-Regular.ttf',taille=200,coul=BLANC,coul2=None,contour=0,ccol=(0,0,0),ombre=0,esp=0):
    f=police(nom,taille); L=s.split('\n'); m=contour+ombre*3+12; asc,desc=f.getmetrics(); hl=asc+desc if len(L)==1 else int(taille*1.12); sup=0 if len(L)==1 else int(asc*.0)
    w=max(sum(f.getlength(c)+esp for c in l) if esp else f.getlength(l) for l in L); w=int(w)+2*m; h=int(hl*len(L)+(0 if len(L)==1 else asc+desc-hl))+2*m
    def trace(coul_,ep=0):
        im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im)
        for k,l in enumerate(L):
            if esp:
                x=(w-sum(f.getlength(c)+esp for c in l)+esp)/2
                for c in l: d.text((x,m+k*hl),c,font=f,fill=255,stroke_width=ep); x+=f.getlength(c)+esp
            else: d.text((w/2,m+k*hl),l,font=f,fill=255,anchor='ma',stroke_width=ep)
        return np.asarray(im,np.float32)/255
    a=trace(0); out=np.zeros((h,w,4),np.float32); c1=np.array(coul,np.float32)/255; c2=np.array(coul2 or coul,np.float32)/255; g=np.linspace(0,1,h)[:,None,None]; col=np.ones((h,w,3),np.float32)*(c1*(1-g)+c2*g)
    if ombre: s_=cv2.GaussianBlur(trace(0,contour+2),(0,0),ombre)*.85; s_=np.roll(s_,int(ombre*.4),0); out[...,3]=np.clip(s_,0,1)
    if contour: k=trace(0,contour)[...,None]; out[...,:3]=out[...,:3]*(1-k)+np.array(ccol,np.float32)/255*k; out[...,3:]=out[...,3:]*(1-k)+k
    out[...,:3]=out[...,:3]*(1-a[...,None])+col*a[...,None]; out[...,3:]=out[...,3:]*(1-a[...,None])+a[...,None]; return out  # prémultiplié
def taille_txt(s,nom,t): return police(nom,t).getlength(s)
@lru_cache(260)
def seq(nom,i):
    if os.environ.get('APERCU') and nseq(nom)==[0]: return np.full((1000,760,4),.4,np.float32) if nom in('cafe','bouteille') else np.full((1152,648,3),70,np.uint8)
    d=f'{ICI}/rendu3d/{nom}'; p=f'{d}/{i:03d}.png'
    if os.path.exists(p): a=cv2.imread(p,-1).astype(np.float32)/255; a[...,:3]*=a[...,3:]; return a
    return cv2.imread(f'{d}/{i:03d}.jpg')
@lru_cache(20)
def nseq(nom):
    if os.environ.get('APERCU') and not os.path.exists(f'{ICI}/rendu3d/{nom}/000.png') and not os.path.exists(f'{ICI}/rendu3d/{nom}/000.jpg'): return [0]
    return sorted(int(f[:3]) for f in os.listdir(f'{ICI}/rendu3d/{nom}'))
def pose(C,S,cx,cy,k=1.,rot=0.,op=1.,flou=0,add=False,ky=None):
    """pose un sprite prémultiplié RGBA (centre cx,cy, échelle k) sur C (float32 0..1)"""
    if op<=.003 or k<=.002: return C
    h,w=S.shape[:2]; ky=ky or k; c,s=math.cos(rot),math.sin(rot); R=int(math.hypot(w*k,h*ky)/2+3+flou*3); x0,x1,y0,y1=max(0,int(cx-R)),min(W,int(cx+R)+1),max(0,int(cy-R)),min(H,int(cy+R)+1)
    if x1<=x0 or y1<=y0: return C
    if k<.5 and min(h,w)>40:
        r=max(.12,k*1.6); S=cv2.resize(S,None,fx=r,fy=r,interpolation=cv2.INTER_AREA); k/=r; ky/=r; h,w=S.shape[:2]
    M=np.array([[c*k,-s*ky,cx-x0-(c*k*w/2-s*ky*h/2)],[s*k,c*ky,cy-y0-(s*k*w/2+c*ky*h/2)]],np.float32)
    q=cv2.warpAffine(S,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR)
    if flou: q=cv2.GaussianBlur(q,(0,0),flou)
    z=C[y0:y1,x0:x1]
    if add: z+=q[...,:3]*op
    else: z*=1-q[...,3:]*op; z+=q[...,:3]*op
    return C
def balle(C,x,y,r,rot,op=1.,dx=0,dy=0,flou=0):  # balle 3D ; dx,dy = flou de mouvement en px
    L=nseq('balle'); S=seq('balle',L[int(rot)%len(L)]); k=r/ (S.shape[0]*.4365); n=int(cl(math.hypot(dx,dy)/max(6,r*.35),1,14))
    if n>1:
        for j in range(n): pose(C,S,x-dx*(j/n),y-dy*(j/n),k,0,op*(1/(j+1) if j else 1)*(.55 if j else 1),flou)
    return pose(C,S,x,y,k,0,op,flou)
def lueur(C,x,y,r,col,f=1.):  # halo additif
    x0,x1,y0,y1=max(0,int(x-r)),min(W,int(x+r)),max(0,int(y-r)),min(H,int(y+r))
    if x1<=x0 or y1<=y0 or f<=0: return C
    yy,xx=np.ogrid[y0:y1,x0:x1]; g=np.clip(1-np.sqrt((xx-x)**2+(yy-y)**2)/r,0,1).astype(np.float32)**2.4*f; C[y0:y1,x0:x1]+=g[...,None]*(np.array(col,np.float32)/255); return C
def trainee(C,P,ep=26,col=JAUNE,op=1.,coeur=True):  # traînée lumineuse effilée P=[(x,y)...] tête à la fin
    if len(P)<2 or op<=0: return C
    s=4; A=np.zeros((H//s,W//s),np.float32); B=np.zeros_like(A); n=len(P)
    for j in range(n-1):
        u=(j+1)/n; a=tuple(int(v/s*16) for v in P[j]); b=tuple(int(v/s*16) for v in P[j+1])
        if max(map(abs,a+b))>60000: continue
        L=np.zeros_like(A) if False else None; cv2.line(A,a,b,float(u**1.4),max(1,int(ep*u/s*1.3)),cv2.LINE_AA,4); cv2.line(B,a,b,float(u),max(1,int(ep*.38*u/s)),cv2.LINE_AA,4)
    A=cv2.GaussianBlur(A,(0,0),ep/s*.55)+cv2.GaussianBlur(A,(0,0),ep/s*1.6)*.55; B=cv2.GaussianBlur(B,(0,0),1.1)
    c=np.array(col,np.float32)/255; G=cv2.resize(A[...,None]*c+(B[...,None]*np.float32([.9,1,1]) if coeur else 0),(W,H),interpolation=cv2.INTER_LINEAR); C+=G*op; return C
def etincelles(C,x,y,age,n=60,seed=1,f=1500,col=(90,215,255),dur=.7,dirx=None):
    if age<0 or age>dur: return C
    r=random.Random(seed); s=2; A=np.zeros((H//s,W//s,3),np.float32)
    for _ in range(n):
        a=r.uniform(0,2*math.pi) if dirx is None else dirx+r.gauss(0,.55); v=f*r.uniform(.25,1)**1.3; d=dur*r.uniform(.45,1)
        if age>d: continue
        g=lambda q:(x+math.cos(a)*v*(1-math.exp(-3.2*q))/3.2,y+math.sin(a)*v*(1-math.exp(-3.2*q))/3.2+520*q*q); p,q=g(age),g(max(0,age-.035)); k=(1-age/d)
        cv2.line(A,(int(q[0]/s*16),int(q[1]/s*16)),(int(p[0]/s*16),int(p[1]/s*16)),tuple(float(c/255*k*1.6) for c in col),r.choice([1,1,2]),cv2.LINE_AA,4)
    C+=cv2.resize(A+cv2.GaussianBlur(A,(0,0),5)*1.4,(W,H)); return C
# ---------- effets plein cadre ----------
def onde(C,x,y,age,vit=2300,amp=52,larg=150):  # onde de choc (déformation réelle de l'image)
    if age<0 or age>.62: return C
    R=60+vit*age; s=4; yy,xx=np.mgrid[0:H//s,0:W//s].astype(np.float32)*s; dx,dy=xx-x,yy-y; d=np.sqrt(dx*dx+dy*dy)+1e-3; g=np.exp(-((d-R)/larg)**2)*amp*(1-age/.62)
    mx=cv2.resize(xx-dx/d*g,(W,H)); my=cv2.resize(yy-dy/d*g,(W,H)); C=cv2.remap(C,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    gg=cv2.resize(np.exp(-((d-R)/26)**2)*(1-age/.62)*.35,(W,H)); C+=gg[...,None]*np.float32([1,1,1]); return C
def flouradial(C,x,y,f,n=7):
    if f<=.004: return C
    o=C.copy(); 
    for j in range(1,n): k=1+f*j/n; M=np.float32([[k,0,x*(1-k)],[0,k,y*(1-k)]]); o+=cv2.warpAffine(C,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return o/n
def floudir(C,dx,dy=0):
    n=int(max(abs(dx),abs(dy)))
    if n<4: return C
    if abs(dx)>=abs(dy): return cv2.blur(C,(n|1,1),borderType=cv2.BORDER_REFLECT)
    return cv2.blur(C,(1,n|1),borderType=cv2.BORDER_REFLECT)
def aberr(C,f):
    if f<.6: return C
    o=C.copy(); 
    for c,k in((0,1),(2,-1)): z=1+k*f/540; o[...,c]=cv2.warpAffine(C[...,c],np.float32([[z,0,540*(1-z)],[0,z,960*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    return o
_V=None
def vignette(C,f=.32):
    global _V
    if _V is None: yy,xx=np.mgrid[0:H,0:W].astype(np.float32); _V=np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.25)*2.0-.12,0,1)[...,None]
    C*=1-_V*f; return C
def halo(C,f=.18,seuil=.72):
    p=cv2.resize(C,(W//6,H//6),interpolation=cv2.INTER_AREA); p=np.clip(p-seuil,0,1); C+=cv2.resize(cv2.GaussianBlur(p,(0,0),9)+cv2.GaussianBlur(p,(0,0),26)*.7,(W,H))*f*3; return C
def grade(C,expo=1.,contraste=1.08,sat=1.10,gamma=1.):
    if gamma!=1: C=np.power(np.clip(C,0,None),1/gamma)
    C=C*expo; g=C@np.float32([.114,.587,.299]); C=g[...,None]+(C-g[...,None])*sat; return (C-.42)*contraste+.42
# ---------- HUD ----------
def panneau(C,x,y,w,h,op=1.,col=(20,14,8),a=.62,accent=JAUNE):  # panneau sobre à coins coupés
    if op<=0: return C
    x,y,w,h=map(int,(x,y,w,h)); x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return C
    m=np.zeros((h,w),np.float32); c=22; cv2.fillPoly(m,[np.int32([(c,0),(w,0),(w,h-c),(w-c,h),(0,h),(0,c)])],1.,cv2.LINE_AA); m=m[y0-y:y1-y,x0-x:x1-x,None]*a*op; z=C[y0:y1,x0:x1]; z*=1-m; z+=m*np.float32(col)/255
    xb=min(W,x+7)
    if xb>x0: z=C[max(0,y+c):min(H,y+h),x0:xb]; z*=1-op; z+=op*np.float32(accent)/255
    return C
def vitesse(C,t,t0,dur,x,y,mph,titre='EXIT VELOCITY',compte=.55):  # compteur de vitesse
    o=fen(t,t0,t0+dur,.14,.16)
    if o<=0: return C
    u=sortie((t-t0)/compte); v=mph*u; dx=(1-sortie((t-t0)/.22))*-70; x+=dx; w,h=404,226; panneau(C,x,y,w,h,o)
    def g(s,px,py,ta,col=BLANC,p='BebasNeue-Regular.ttf',ancre='g',esp=0):
        S=txt(s,p,ta,col,esp=esp); pose(C,S,px+(S.shape[1]/2-12 if ancre=='g' else 0),py,1,0,o); return S.shape[1]-24
    g(titre,x+30,y+40,34,(205,205,205),esp=2); lw=g(f'{v:.1f}',x+30,y+122,132,BLANC,'Anton-Regular.ttf'.replace('Anton-Regular','BebasNeue-Regular')); g('MPH',x+44+lw,y+146,52,JAUNE)
    g(f'{v*1.609344:.0f} KM/H  -  EST.',x+30,y+194,30,(190,190,190),esp=1)
    z=int(cl(u)*(w-60)); C[int(y+h-14):int(y+h-9),max(0,int(x+30)):max(0,int(x+30+z))]=np.float32(JAUNE)/255*o+C[int(y+h-14):int(y+h-9),max(0,int(x+30)):max(0,int(x+30+z))]*(1-o); return C
def etiquette(C,t,t0,t1,x,y,s,sous=None,accent=JAUNE,ta=54,ancre='c'):  # petite étiquette type diffusion sportive (<=3 s)
    o=fen(t,t0,t1,.12,.14)
    if o<=0: return C
    w=taille_txt(s,'BebasNeue-Regular.ttf',ta)+len(s)*2+64; h=ta*1.28+(38 if sous else 0); w=max(w,(taille_txt(sous,'BebasNeue-Regular.ttf',30)+len(sous)*1+64) if sous else 0); r=sortie((t-t0)/.24)
    if ancre=='c': x-=w/2
    panneau(C,x,y,max(12,w*r),h,o,accent=accent)
    if r>.75:
        S=txt(s,'BebasNeue-Regular.ttf',ta,BLANC,esp=2); q=o*cl((r-.75)*4); pose(C,S,x+w/2+4,y+ta*.70,1,0,q)
        if sous: pose(C,txt(sous,'BebasNeue-Regular.ttf',30,(200,200,200),esp=1),x+w/2+4,y+ta*1.28+10,1,0,q)
    return C
def geant(C,t,t0,t1,cx,cy,s,ta=430,col=BLANC,col2=None,k=1.,rot=0.,nom='Anton-Regular.ttf',op=.96):  # texte géant à placer DERRIÈRE le joueur
    o=fen(t,t0,t1,.08,.14)
    if o<=0: return C
    u=(t-t0)/.26; z=1+.55*(1-sortie(u)); S=txt(s,nom,ta,col,col2 or tuple(int(c*.72) for c in col),ombre=10); return pose(C,S,cx,cy,k*z*(1+.03*(t-t0)),rot,o*op,flou=max(0,(1-cl(u*1.4))*14))
def cadre_suivi(C,x,y,w,h,op,col=ROUGE,l=46,ep=6):  # viseur 4 coins
    if op<=0: return C
    c=np.float32(col)/255; x0,y0,x1,y1=x-w/2,y-h/2,x+w/2,y+h/2; A=np.zeros((H,W),np.float32)
    for px,py,sx,sy in((x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)): cv2.line(A,(int(px),int(py)),(int(px+sx*l),int(py)),1.,ep,cv2.LINE_AA); cv2.line(A,(int(px),int(py)),(int(px),int(py+sy*l)),1.,ep,cv2.LINE_AA)
    C*=1-A[...,None]*op; C+=A[...,None]*op*c; return C
@lru_cache(4)
def flot2(nom,a,b):
    g=lambda q:cv2.cvtColor(cv2.resize(seq(nom,q),(324,576),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); A=seq(nom,a); return cv2.resize(cv2.GaussianBlur(d.calc(g(a),g(b),None),(0,0),1.),(A.shape[1],A.shape[0]))*(A.shape[1]/324)
def entre(nom,f,L):  # image 3D intermédiaire fluide
    f=cl(f,L[0],L[-1]); a=max(q for q in L if q<=f+1e-6); b=min(q for q in L if q>=f-1e-6); t=(f-a)/(b-a) if b>a else 0
    if b-a<2 or t<.08 or t>.92: return seq(nom,a if t<.5 else b)
    F,G=flot2(nom,a,b),flot2(nom,b,a); h,w=F.shape[:2]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); P=cv2.remap(seq(nom,a),np.dstack([gx-t*F[...,0],gy-t*F[...,1]]),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); Q=cv2.remap(seq(nom,b),np.dstack([gx-(1-t)*G[...,0],gy-(1-t)*G[...,1]]),None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(P,1-t,Q,t,0)
# ---------- plans ----------
class Plan:
    """t0,t1 (sortie) ; temps=[(t,image source)] ; cam=[(t,cx,cy,h)] en px source ; boite = zone de détourage (None = pas de détourage)"""
    def __init__(s,t0,t1,temps=None,cam=None,boite=None,derriere=None,devant=None,gr=None,fond=None,seq3d=None,doux=True,roulis=None,parallaxe=0,entree=None,flou_bas=None,net=False):
        s.__dict__.update(t0=t0,t1=t1,temps=temps,cam=cam,boite=boite,derriere=derriere,devant=devant,gr=gr or {},fond=fond,seq3d=seq3d,doux=doux,roulis=roulis,parallaxe=parallaxe,entree=entree,net=net)
    def rend(s,t,secx=0,secy=0):
        if s.seq3d:
            nom,a,b=s.seq3d; L=nseq(nom); f=a+(b-a)*cl((t-s.t0)/(s.t1-s.t0)) if not callable(a) else a(t); A=entre(nom,f,L); k=1.03; C=cv2.resize(A,(W,H),interpolation=cv2.INTER_CUBIC); bl=cv2.GaussianBlur(C,(0,0),1.6); C=cv2.addWeighted(C,1.5,bl,-.5,0).astype(np.float32)/255
            if secx or secy: C=cv2.warpAffine(C,np.float32([[k,0,secx-W*(k-1)/2],[0,k,secy-H*(k-1)/2]]),(W,H),borderMode=cv2.BORDER_REFLECT)
            X=Ctx(t,s,None,1,None); X.fi=f
        else:
            fi=float(lin(s.temps,t)[0]); fi=math.floor(fi)+ease((fi-math.floor(fi)-.32)/.36) if s.net else fi; fi=cl(fi,*getattr(s,'bornes',(0,1e9))); I=image(fi); cx,cy,h=interp(s.cam,t); k=H/h; r=s.roulis(t) if s.roulis else 0; c_,s_=math.cos(r)*k,math.sin(r)*k
            M=np.float32([[c_,-s_,W/2-c_*cx+s_*cy+secx],[s_,c_,H/2-s_*cx-c_*cy+secy]]); C8=cv2.warpAffine(I,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
            b=cv2.GaussianBlur(C8,(0,0),2.2); C8=cv2.addWeighted(C8,1.55,b,-.55,0); C=C8.astype(np.float32)/255; al=None; P=C
            if s.boite:
                al=cv2.warpAffine(masque(fi,s.boite),M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)/255; al=np.clip((al-.10)/.82,0,1)[...,None]
            X=Ctx(t,s,M,k,al); X.fi=fi
            if s.derriere and al is not None:
                P=C.copy(); C=s.derriere(C,t,X); 
                if getattr(X,'perso',None) is not None: P=X.perso(P)
                C=C*(1-al)+P*al
        C=grade(C,**s.gr)
        if s.devant: C=s.devant(C,t,X)
        return C
class Ctx:
    def __init__(s,t,p,M,k,al): s.t,s.p,s.M,s.k,s.al=t,p,M,k,al
    def e(s,x,y): return (s.M[0,0]*x+s.M[0,1]*y+s.M[0,2],s.M[1,0]*x+s.M[1,1]*y+s.M[1,2])
def contour(al,ep=9):  # liseré du détourage
    a=cv2.resize(al,(W//2,H//2)); d=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ep,ep))); d=cv2.GaussianBlur(d,(0,0),1.); return cv2.resize(d,(W,H))[...,None]
def sombre(C,f,sat=.25,flou=0):  # assombrit/désature le décor
    if flou: C=cv2.resize(cv2.GaussianBlur(cv2.resize(C,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),flou/4),(W,H))
    g=(C@np.float32([.114,.587,.299]))[...,None]; return (g+(C-g)*sat)*f
# ---------- sous-titres ----------
STT=[w for w in json.load(open(ICI+'/stt.json'))['words'] if w['type']=='word']
class Clip:
    def __init__(s,nom,dur): s.nom,s.dur=nom,dur; s.voix=[]; s.sons=[]; s.plans=[]; s.fx=[]; s.sec=[]; s.flash=[]; s.fouet=[]; s.corr={}; s.muet=[]; s.st_y=[]; s.ambi=-27
    def v(s,a,b,t,gain=0,st=True): s.voix.append((a,b,t,gain,st)); return t+b-a
    def son(s,nom,t,g=0,**k): s.sons.append((nom,t,g,k))
    def coup(s,t,f=1.,d=.45): s.sec.append((t,f,d))
    def mots(s):
        R=[]
        for a,b,t,g,st in s.voix:
            if not st: continue
            for w in STT:
                m=(w['start']+w['end'])/2
                if a<=m<=b:
                    x=s.corr.get(round(w['start'],2),w['text'])
                    if x: R.append([t+w['start']-a,t+min(w['end'],b)-a,x])
        R.sort(); return R
    def groupes(s):  # lignes équilibrées de 2 à 4 mots, sans mot isolé quand c'est possible
        S=[];c=[]
        for w in s.mots():
            if c and (w[0]-c[-1][1]>.42 or c[-1][2][-1] in '.?!'): S.append(c); c=[]
            c.append(w)
        if c: S.append(c)
        i=1
        while i<len(S):  # un mot seul rejoint son voisin s'il est tout proche
            if min(len(S[i]),len(S[i-1]))==1 and S[i][0][0]-S[i-1][-1][1]<.62 and len(S[i])+len(S[i-1])<=9 and S[i-1][-1][2][-1] not in '.?!': S[i-1]+=S.pop(i)
            else: i+=1
        G=[]; L=lambda q:sum(len(x[2])+1 for x in q)
        for q in S:
            n=len(q); best=[0]+[1e9]*n; prev=[0]*(n+1)
            for b in range(1,n+1):
                for a in range(max(0,b-5),b):
                    k=q[a:b]; l=L(k); z=(l-15)**2/40+(9 if len(k)==1 else 0)+(400 if l>22 else 0)-(3 if k[-1][2][-1]==',' else 0)+(2.5 if k[-1][2].lower() in ('a','an','the','to','of','my','i','and','in','at','for') else 0)
                    if best[a]+z<best[b]: best[b]=best[a]+z; prev[b]=a
            C=[];b=n
            while b: C.append(q[prev[b]:b]); b=prev[b]
            G+=C[::-1]
        return G
    def sous(s,C,t):
        if not hasattr(s,'_g'): s._g=s.groupes()
        for j,g in enumerate(s._g):
            fin=g[-1][1]+.22
            if j+1<len(s._g): fin=min(fin,s._g[j+1][0][0]-.01)
            if g[0][0]-.03<=t<fin:
                y=1392
                for a,b,yy in s.st_y:
                    if a<=t<b: y=yy
                po='Poppins-ExtraBold.ttf'; ta=60; mots=[w[2].strip('"“”').rstrip(',').rstrip('.') for w in g]; esp=taille_txt(' ',po,ta)*1.55; L=[taille_txt(m,po,ta) for m in mots]; tot=sum(L)+esp*(len(L)-1); z=min(1,900/tot); x=W/2-tot*z/2; p=.90+.10*sortie((t-g[0][0]+.03)/.12)
                for i,(w,m) in enumerate(zip(g,mots)):
                    act=w[0]-.02<=t<(g[i+1][0]-.02 if i+1<len(g) else 1e9); S=txt(m,po,ta,JAUNE if act else BLANC,contour=5,ccol=(12,10,8),ombre=7); cx=x+L[i]*z/2; pose(C,S,W/2+(cx-W/2)*p,y,z*p*(1.05 if act else 1),0,1); x+=(L[i]+esp)*z
                break
        return C
    def frame(s,n):
        t=n/FPS; p=next(q for q in s.plans if q.t0-1e-6<=t<q.t1-1e-6) if t<s.plans[-1].t1-1e-6 else s.plans[-1]
        sx=sy=0
        for a,f,d in s.sec:
            if 0<=t-a<d: q=(1-(t-a)/d)**2*f; sx+=math.sin((t-a)*95)*26*q; sy+=math.cos((t-a)*117)*30*q
        C=p.rend(t,sx,sy)
        for a,f in s.fouet:  # transition fouet
            d=abs(t-a)
            if d<.13: C=floudir(C,(1-d/.13)*f*.9) if f>0 else floudir(C,0,(1-d/.13)*-f*.9)
        for f in s.fx: C=f(C,t)
        C=halo(C); C=vignette(C)
        for a,f,d,col in s.flash:
            if 0<=t-a<d: q=(1-(t-a)/d)**1.6*f; C=C*(1-q)+np.float32(col)/255*q
        C=s.sous(C,t); return (np.clip(C,0,1)*255+.5).astype(np.uint8)
    # ---------- son ----------
    def audio(s,sortie_):
        sr=48000; n=int(s.dur*sr); V=np.zeros((n,2),np.float32); X=np.zeros((n,2),np.float32); A=np.zeros((n,2),np.float32)
        def lit(p,ss=None,d=None,af=None):
            c=['ffmpeg','-v','error']+(['-ss',f'{ss:.4f}'] if ss is not None else [])+(['-t',f'{d:.4f}'] if d else [])+['-i',p]+(['-af',af] if af else [])+['-ac','2','-ar',str(sr),'-f','f32le','-']; return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
        for a,b,t,g,st in s.voix:
            w=lit(ICI+'/src/a.wav',a,b-a,'highpass=f=75'); f=int(.018*sr); f=min(f,len(w)//4); w[:f]*=np.linspace(0,1,f)[:,None]; w[-f:]*=np.linspace(1,0,f)[:,None]
            r=np.sqrt(np.mean(w**2)+1e-9); w*=10**(g/20)*min(6,.115/r); i=int(t*sr); m=min(len(w),n-i); V[i:i+m]+=w[:m]
        env=np.abs(V).max(1); k=int(.05*sr); env=np.convolve(env[::48],np.ones(120)/120,'same'); duck=np.interp(np.arange(n),np.arange(len(env))*48,np.clip(1-env*5,.38,1)).astype(np.float32)
        for nom,t,g,o in s.sons:
            af=[]; 
            if o.get('vit'): af.append(f"asetrate=44100*{o['vit']},aresample={sr}")
            w=lit(f'{ICI}/sfx/{nom}.mp3',o.get('ss'),o.get('d'),','.join(af) or None); pk=np.abs(w).max(); w*=10**(g/20)*.7/max(pk,1e-3)
            if o.get('tot') : t=t-np.argmax(np.abs(w).max(1)>.5*np.abs(w).max())/sr   # cale l'attaque sur t
            fo=int(o.get('fo',.12)*sr); fo=min(fo,len(w)); w[-fo:]*=np.linspace(1,0,fo)[:,None]; fi=int(o.get('fi',0)*sr)
            if fi: w[:fi]*=np.linspace(0,1,fi)[:,None]
            i=int(t*sr); 
            if i<0: w=w[-i:]; i=0
            m=min(len(w),n-i)
            if m>0: X[i:i+m]+=w[:m]
        w=lit(ICI+'/sfx/ambiance.mp3'); r=np.sqrt(np.mean(w**2)); w*=10**(s.ambi/20)/r; q=0
        while q<n: m=min(len(w),n-q); A[q:q+m]+=w[:m]; q+=m
        Y=V+X*duck[:,None]*1.0+A*duck[:,None]; Y=np.tanh(Y*1.05)/1.05; Y[-int(.03*sr):]*=np.linspace(1,0,int(.03*sr))[:,None]
        raw=sortie_+'.f32'; Y.astype(np.float32).tofile(raw); base=['ffmpeg','-hide_banner','-y','-f','f32le','-ar',str(sr),'-ac','2','-i',raw]
        def mes(af):
            e=subprocess.run(base+['-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]; return float(e.split('I:')[1].split('LUFS')[0])
        g=-14-mes('anull')
        for _ in range(3): af=f'volume={g:.2f}dB,alimiter=limit=0.86:attack=2:release=60:level=false'; g+=-14-mes(af)
        af=f'volume={g:.2f}dB,alimiter=limit=0.86:attack=2:release=60:level=false'; subprocess.run(base+['-af',af,'-c:a','pcm_s16le',sortie_],check=True,capture_output=True); os.remove(raw)
def segment(clip,a,b,chemin):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24000/1001','-i','-','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-threads','1',chemin],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(clip.frame(n).tobytes())
    p.stdin.close(); assert p.wait()==0
def planche(clip,T,chemin,col=6,larg=300):
    L=[]
    for t in T: f=cv2.resize(clip.frame(int(round(t*FPS))),(larg,larg*16//9),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{t:.2f}',(6,larg*16//9-8),0,.6,(0,0,255),2); L.append(f)
    while len(L)%col: L.append(L[-1]*0)
    cv2.imwrite(chemin,np.vstack([np.hstack(L[i:i+col]) for i in range(0,len(L),col)]))
# ---------- fusion avancée ----------
@lru_cache(200)
def stab(i,j,boite):  # transforme l'image i vers l'image j (décor aligné, joueur ignoré)
    if i==j: return np.float32([[1,0,0],[0,1,0]])
    if abs(i-j)>3:
        k=i+(3 if j>i else -3); A=np.vstack([stab(i,k,boite),[0,0,1]]); B=np.vstack([stab(k,j,boite),[0,0,1]]); return (B@A)[:2].astype(np.float32)
    g=lambda n:cv2.cvtColor(src(n),cv2.COLOR_BGR2GRAY); m=cv2.dilate(masque_src(i,boite),np.ones((25,25),np.uint8)); m=np.where(m>40,0,255).astype(np.uint8); p=cv2.goodFeaturesToTrack(g(i),500,.01,9,mask=m)
    q,ok,_=cv2.calcOpticalFlowPyrLK(g(i),g(j),p,None,winSize=(31,31),maxLevel=4); k=ok.ravel()==1; M,_=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=2.); return np.float32([[1,0,0],[0,1,0]]) if M is None else M.astype(np.float32)
def clones(C,X,L,boite,op=.5,teinte_=None):  # copies figées du joueur, posées à leur vraie place dans le décor
    j=int(round(X.fi)); M=np.vstack([X.M,[0,0,1]])
    for n,i in enumerate(L):
        if i>=X.fi-.6: continue
        T=(M@np.vstack([stab(i,j,boite),[0,0,1]]))[:2].astype(np.float32); I=cv2.warpAffine(src(i),T,(W,H),flags=cv2.INTER_LINEAR).astype(np.float32)/255; a=cv2.warpAffine(masque_src(i,boite),T,(W,H)).astype(np.float32)/255; a=np.clip((a-.15)/.8,0,1)[...,None]*op*(.55+.45*(n+1)/len(L))
        if teinte_: g=(I@np.float32([.114,.587,.299]))[...,None]; I=I*.45+g*np.float32(teinte_)/255*.85
        C=C*(1-a)+I*a
    return C
@lru_cache(20)
def decoupe(i,boite):
    x0,y0,x1,y1=boite; m=masque_src(i,boite)[y0:y1,x0:x1]; ys,xs=np.where(m>100); s=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]; a=np.clip((m[s].astype(np.float32)/255-.1)/.8,0,1)[...,None]; return np.dstack([src(i)[y0:y1,x0:x1][s].astype(np.float32)/255*a,a])
def orbite(C,t,t0,t1,cx,cy,rx,ry,r,avant,tours=1.6,ph=-2.2,fin=None):  # balle qui tourne autour du joueur : avant=True dessine la partie devant
    if not t0<=t<=t1: return C
    def p(q): a=ph+2*math.pi*tours*(q-t0)/(t1-t0); e=1+1.5*(1-ease((q-t0)/.5)); return cx+rx*e*math.cos(a),cy+ry*math.sin(a)-60*math.sin(a*.5),math.sin(a)
    Q=[p(q) for q in np.linspace(max(t0,t-.42),t,26)]
    for s in range(len(Q)-1):
        pass
    bouts=[]; cur=[]
    for q in Q:
        if (q[2]>0)==avant: cur.append(q[:2])
        elif cur: bouts.append(cur); cur=[]
    if cur: bouts.append(cur)
    for b in bouts: trainee(C,b,34,JAUNE,.85)
    x,y,z=p(t)
    if (z>0)==avant: v=p(t-.02); balle(C,x,y,r*(1+.30*z),t*26,dx=(x-v[0])*.8,dy=(y-v[1])*.8)
    return C
def pluie(C,t,t0,t1,n,seed,avant=False,monte=False):  # billets 3D qui tombent
    if t<t0: return C
    r=random.Random(seed); L=nseq('billet')
    for _ in range(n):
        x=(r.choice([r.uniform(-40,120),r.uniform(W-120,W+40)]) if avant else r.uniform(-60,W+60)); d=t0+r.uniform(0,.9 if avant else .6); v=r.uniform(820,1500)*(1.35 if avant else 1); k=r.uniform(1.0,1.5) if avant else r.uniform(.42,.75); ph=r.uniform(0,32); w=r.uniform(9,22); s=r.uniform(-90,90); y0=-260
        if t<d: continue
        a=t-d; y=y0+v*a+60*math.sin(a*3+ph); y=H-y if monte else y
        if -300<y<H+300: pose(C,seq('billet',L[int(ph+a*w)%len(L)]),x+(.2 if avant else 1)*(s*a+70*math.sin(a*2.4+ph)),y,k,.5*math.sin(a*2+ph),1-ease((t-t1)/.25),flou=5 if avant else 0)
    return C
def alarme(C,t,t0,t1,f=.55):
    if not t0<=t<=t1: return C
    global _V
    if _V is None: vignette(C*0)
    a=f*(.5+.5*math.cos((t-t0)*2*math.pi*2.2))*fen(t,t0,t1,.05,.15); q=np.clip(_V*1.9,0,1)*a; return C*(1-q)+np.float32([.02,.02,.95])*q
def suivi(t0,t1,f0,f1,boite,h0,h1,cy0,cy1,dx=0,ymax=720,pas=6,lisse=1.):  # caméra qui suit le joueur (centre du détourage)
    n=max(2,int(abs(f1-f0)/pas)+1); K=[]
    for u in np.linspace(0,1,n+1):
        m=masque_src(int(round(f0+(f1-f0)*u)),boite)[:ymax].astype(np.float32); s=m.sum(0); s=np.where(s>s.max()*.12,s,0); x=(s*np.arange(1280)).sum()/max(1,s.sum()); K.append([t0+(t1-t0)*u,x])
    X=np.array([k[1] for k in K]); X=cv2.GaussianBlur(np.pad(X,3,'edge').astype(np.float32)[None],(0,0),lisse,borderType=cv2.BORDER_REPLICATE)[0][3:-3] if lisse else X
    return [(k[0],float(x)+dx,cy0+(cy1-cy0)*ease((k[0]-t0)/(t1-t0)),h0+(h1-h0)*ease((k[0]-t0)/(t1-t0))) for k,x in zip(K,X)]
def imp_derriere(CT,pt,fond=.45):
    def f(C,t,X):
        a=t-CT; C=sombre(C,fond+.25*ease(a/.7),.5); x,y=X.e(*pt); return lueur(C,x,y,1000*sortie(a/.18),(90,200,255),1.5*(1-ease(a/.6)))
    return f
def arc(u,x0,y0,ax,ay,x1=540,y1=900): f=u**2.6; return x0+(x1-x0)*f+ax*math.sin(math.pi*u)*(1-f*.6),y0+(y1-y0)*f+ay*math.sin(math.pi*min(1,u*1.05))*(1-f*.7)
def imp_devant(CT,TE,pt,ax,ay,graine=3,hud=None,ref=None):
    """impact : onde de choc, étincelles, puis la balle 3D part de la vraie balle et vient remplir l'écran"""
    P0=[]
    def f(C,t,X):
        a=t-CT; x0,y0=X.e(*pt); C=onde(C,x0,y0,a); etincelles(C,x0,y0,a,90,graine,1900); u=cl(a/(TE-CT)); x,y=arc(u,x0,y0,ax,ay); r=7*X.k*(1+.5*u)+1500*u**6.5; Q=[arc(q,x0,y0,ax,ay) for q in np.linspace(max(0,u-.34),u,16)]
        trainee(C,Q,max(20,min(120,r*1.2)),JAUNE,1-u**2.6)
        if hud: hud(C,t)
        balle(C,x,y,r,t*30); return aberr(C,16*(1-cl(a/.35)))
    return f
def magie(C,t,t0,t1,cx,cy,avant,n=90,seed=2,rx=430,h=1300):  # poussière dorée en spirale autour de lui
    o=fen(t,t0,t1,.5,.4)
    if o<=0: return C
    r=random.Random(seed); s=2; A=np.zeros((H//s,W//s),np.float32)
    for _ in range(n):
        p=r.random(); v=r.uniform(.16,.34); ph=r.uniform(0,6.283); k=r.uniform(.55,1.1); q=(p+(t-t0)*v)%1; a=ph+q*9+(t-t0)*1.6
        if (math.sin(a)>0)!=avant: continue
        x=cx+rx*k*math.cos(a)*(1-.25*q); y=cy+h/2-q*h+90*math.sin(a)
        if avant and 200<x<880 and 150<y<1180: continue  # jamais sur le visage
        z=(.6+.4*math.sin((t+ph)*7))*math.sin(math.pi*q); cv2.circle(A,(int(x/s*16),int(y/s*16)),int(r.uniform(1.2,3.4)*16),float(z),-1,cv2.LINE_AA,4)
    G=A[...,None]*1.2+(cv2.GaussianBlur(A,(0,0),5)*2.2+cv2.GaussianBlur(A,(0,0),14)*2.5)[...,None]; C+=cv2.resize(G*np.float32([.28,.78,1.]),(W,H))*o; return C
def gros(C,t,t0,t1,s,y=1592,ta=230,col=BLANC,col2=(205,205,205)):  # gros mot sur le torse, jamais sur le visage
    o=fen(t,t0,t1,.06,.12)
    if o<=0: return C
    u=(t-t0)/.24; S=txt(s,'Anton-Regular.ttf',ta,col,col2,contour=9,ccol=(26,16,8),ombre=9); return pose(C,S,W/2,y,(1+.6*(1-sortie(u)))*(1+.03*(t-t0)),0,o,flou=max(0,(1-cl(u*1.5))*12))
