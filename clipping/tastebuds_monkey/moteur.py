"""Moteur de Shorts : vraie vidéo recadrée + zooms, écrans partagés, sous-titres, bulles, format « tweet + réponse », bruitages.
TMP doit contenir src.mp4 (vidéo de la campagne) et src.wav (48 kHz stéréo)."""
import os,sys,json,math,subprocess,wave,re
import numpy as np, cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
ICI=os.path.dirname(os.path.abspath(__file__)); TMP=os.environ.get('MK','/tmp/claude-0/s/124303077270/scratchpad/mk')
W,H=1080,1920; FPS=30000/1001; POL=ICI+'/../../temu/fonts/'; SFX=[ICI+'/../ep2/sfx/',ICI+'/sfx/',ICI+'/../../truecrime/v1_collins/sfx/']
INTER='/usr/share/fonts/opentype/inter/'
JAUNE,BLANC,NOIR,ROUGE,VERT,BLEU=(255,214,10),(255,255,255),(15,15,18),(255,59,48),(48,209,88),(10,132,255)
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
ease=lambda x:(lambda q:q*q*(3-2*q))(cl(x))
def rebond(x,s=1.9): x=cl(x)-1; return 1+(s+1)*x**3+s*x*x
def interp(K,t):
    if t<=K[0][0]: return K[0][1:]
    for p,q in zip(K,K[1:]):
        if t<=q[0]: u=ease((t-p[0])/max(1e-6,q[0]-p[0])); return tuple(a+(b-a)*u for a,b in zip(p[1:],q[1:]))
    return K[-1][1:]
_cap={}
def lire(i):  # image source n° i
    c=_cap.get('c')
    if c is None: c=_cap['c']=cv2.VideoCapture(TMP+'/src.mp4'); _cap['p']=0
    if _cap.get('i')==i: return _cap['f']
    if not 0<=i-_cap['p']<90: c.set(cv2.CAP_PROP_POS_FRAMES,i); _cap['p']=i
    while _cap['p']<i: c.grab(); _cap['p']+=1
    ok,f=c.read(); _cap['p']+=1
    if not ok: raise RuntimeError(f'image {i}')
    _cap['i']=i; _cap['f']=f; return f
def cadre(f,cx,cy,z,w,h,rot=0.):  # recadre autour de (cx,cy) en fraction de l'image, z=1 : toute la hauteur (ou largeur) possible
    k=max(h/720,w/1280)*max(1,z); vw,vh=w/k,h/k; x=cl(cx*1280,vw/2,1280-vw/2); y=cl(cy*720,vh/2,720-vh/2)
    M=cv2.getRotationMatrix2D((x,y),rot,k) if rot else np.array([[k,0,0],[0,k,0]],float)
    if rot: M[:,2]+=[w/2-x,h/2-y]
    else: M[:,2]=[w/2-k*x,h/2-k*y]
    o=cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),1.1+k*.5),-.45,0)
# ---------- textes et sprites (RGBA prémultiplié, float32, ordre BGR) ----------
@lru_cache(64)
def police(n,t): return ImageFont.truetype(n if n[0]=='/' else POL+n,t)
def _spr(im): a=np.asarray(im.convert('RGBA'),np.float32)/255; o=a[...,[2,1,0,3]].copy(); o[...,:3]*=o[...,3:]; return o
@lru_cache(64)
def emoji(c,t=256): return _spr(Image.open(f'{ICI}/emo/{c}.png').resize((t,t),Image.LANCZOS))
def jetons(s): return [x for x in re.findall(r':[0-9a-f-]+:|\n|[^\s:]+(?::(?![0-9a-f-]+:))?|:',s)]
@lru_cache(400)
def texte(s,t=60,coul=BLANC,pol='Poppins-ExtraBold.ttf',larg=900,fond=None,rayon=28,marge=(34,20),al='c',contour=0,ccol=(0,0,0),inter=1.22,ombre=0):
    """texte riche avec emojis « :1f602: », retour à la ligne automatique"""
    f=police(pol,t); esp=f.getlength(' '); L=[[]]; x=0
    for j in jetons(s):
        if j=='\n': L.append([]); x=0; continue
        w=t*1.12 if re.fullmatch(r':[0-9a-f-]+:',j) else f.getlength(j)
        if L[-1] and x+w>larg: L.append([]); x=0
        L[-1].append((j,w)); x+=w+esp
    LL=[sum(w for _,w in l)+esp*(len(l)-1) for l in L]; wt=int(max(LL))+1; lh=int(t*inter); m=contour+ombre*3+6; px,py=(marge if fond else (0,0))
    Wd,Hd=wt+2*(m+px),lh*len(L)+2*(m+py); im=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(im)
    if fond: d.rounded_rectangle((m,m,Wd-m-1,Hd-m-1),rayon,fill=fond+(255,) if len(fond)==3 else fond)
    asc=f.getmetrics()[0]; capt=f.getbbox('H')[3]-f.getbbox('H')[1]
    for n,(l,wl) in enumerate(zip(L,LL)):
        x=m+px+((wt-wl)/2 if al=='c' else 0); base=m+py+n*lh+lh/2+capt/2
        for j,w in l:
            if j[0]==':' and len(j)>2: e=Image.open(f'{ICI}/emo/{j[1:-1]}.png').resize((int(t*1.12),)*2,Image.LANCZOS); im.alpha_composite(e,(int(x),int(base-capt/2-t*.56)))
            else: d.text((x,base),j,font=f,fill=coul,anchor='ls',stroke_width=contour,stroke_fill=ccol)
            x+=w+esp
    o=_spr(im)
    if ombre: a=np.roll(cv2.GaussianBlur(o[...,3],(0,0),ombre),int(ombre*.5),0)*.6; k=1-o[...,3]; o[...,3]+=a*k
    return o
def pose(C,S,cx,cy,k=1.,rot=0.,op=1.):
    if op<=.003 or k<=.01: return C
    h,w=S.shape[:2]; c,s=math.cos(rot)*k,math.sin(rot)*k; R=int(math.hypot(w,h)*k/2+3); x0,x1,y0,y1=max(0,int(cx-R)),min(C.shape[1],int(cx+R)+1),max(0,int(cy-R)),min(C.shape[0],int(cy+R)+1)
    if x1<=x0 or y1<=y0: return C
    M=np.array([[c,-s,cx-x0-(c*w/2-s*h/2)],[s,c,cy-y0-(s*w/2+c*h/2)]],np.float32); q=cv2.warpAffine(S,M,(x1-x0,y1-y0),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR)*op
    z=C[y0:y1,x0:x1].astype(np.float32); z=z*(1-q[...,3:])+q[...,:3]*255; C[y0:y1,x0:x1]=np.clip(z,0,255).astype(np.uint8); return C
def arrondi(w,h,r):
    m=np.zeros((h*2,w*2),np.uint8); r*=2; cv2.rectangle(m,(r,0),(2*w-r,2*h),255,-1); cv2.rectangle(m,(0,r),(2*w,2*h-r),255,-1)
    for x in (r,2*w-r-1):
        for y in (r,2*h-r-1): cv2.circle(m,(x,y),r,255,-1)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
# ---------- son ----------
SR=48000
@lru_cache(1)
def srcwav():
    w=wave.open(TMP+'/src.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2)
@lru_cache(60)
def charge_sfx(n):
    p=next(d+n+'.mp3' for d in SFX if os.path.exists(d+n+'.mp3')); r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    a=np.frombuffer(r,np.float32).reshape(-1,2).copy(); e=np.abs(a).max(1); i=np.argmax(e>.02*e.max()); return a[i:]/max(1e-6,e.max())
@lru_cache(1)
def enveloppe():
    a=srcwav().astype(np.float32).mean(1); n=SR//30; m=len(a)//n; return 20*np.log10(np.sqrt((a[:m*n].reshape(m,n)**2).mean(1))/32768+1e-6)
# ---------- clip ----------
class Clip:
    def __init__(s,nom,haut=None,sy=1330,st=58,fond=None):
        s.nom=nom; s.it=[]; s.ov=[]; s.sons=[]; s.haut=haut; s.sy=sy; s.st=st; s.fond=fond; s.flash=[]; s.coups=[]; s.corr={}; s.sauf=[]; s.fixe=[]; s.N=0
    def p(s,a,b,*K,split=None,vit=1.,g=1.,son=None,sy=None,rot=0.,nb=0.,sub=True,devant=None,va=None,vb=None,**kw):
        """K : (cx,cy,z) fixe avec léger rapprochement, ou plusieurs (t_source,cx,cy,z)"""
        va0=va; va=a if va is None else va
        if s.it and son is None and va0 is None and 0<a-s.it[-1]['b']<.26: a=s.it[-1]['b']  # le son reste continu d'un plan à l'autre
        n=int(round((b-a)/vit*FPS)); K=list(K) or [(.5,.5,1.)]
        if len(K[0])==3: cx,cy,z=K[0]; K=[(a,cx,cy,z),(b,cx,cy,z*1.06)] if len(K)==1 else [(a,)+K[0],(b,)+K[1]]
        s.it.append(dict(va=va,vb=vb or b,et=va0 is not None and va0-a>.25,a=a,b=b,n0=s.N,n=n,K=K,split=split,vit=vit,g=g,son=son,sy=sy,rot=rot,nb=nb,sub=sub,devant=devant,**kw)); s.N+=n; return s
    @property
    def dur(s): return s.N/FPS
    def T(s,t,k=0):  # temps source -> temps clip
        L=[i for i in s.it if i['a']-1e-6<=t<=i['b']+1e-6]; i=L[min(k,len(L)-1)]; return i['n0']/FPS+(t-i['a'])/i['vit']
    def son(s,n,t,g=-8,d=None,fo=.05): s.sons.append((n,t,g,d,fo))
    def item(s,n): return next(i for i in s.it if n<i['n0']+i['n'])
    # sous-titres
    def mots(s):
        if hasattr(s,'_m'): return s._m
        D=json.load(open(ICI+'/mots.json')); R=[]
        for i in s.it:
            if not i['sub']: continue
            for m,a,b in D:
                c=(a+min(b,a+.3))/2
                if i['a']<=c<i['b'] and not any(x<=c<y for x,y in s.sauf):
                    m=s.corr.get(round(a,2),m)
                    if m: f=lambda t:i['n0']/FPS+(cl(t,i['a'],i['b'])-i['a'])/i['vit']; R.append([m,f(a),max(f(b),f(a)+.1),i])
        G=[]
        for m in R:
            g=G[-1] if G else None; lim=22
            if g and m[1]-g[-1][2]<.45 and len(' '.join(x[0] for x in g))+len(m[0])<lim and g[-1][0][-1] not in '.?!' and (g[-1][3] is m[3] or 0<=m[3]['a']-g[-1][3]['b']<.05): g.append(m)
            else: G.append([m])
        s._m=G; return G
    def soustitre(s,C,t,y):
        G=s.mots()
        for k,g in enumerate(G):
            a=g[0][1]-.03; b=g[-1][2]+.18
            if k+1<len(G): b=min(b,G[k+1][0][1]-.03)
            if a<=t<b:
                S=[g_[0].upper() for g_ in g]; f=police('Poppins-ExtraBold.ttf',s.st); esp=f.getlength(' ')*1.55; L=[f.getlength(q) for q in S]; tot=sum(L)+esp*(len(S)-1); ks=min(1,900/tot); x=W/2-tot*ks/2; pop=.86+.14*rebond((t-a)/.12)
                for j,(q,l) in enumerate(zip(S,L)):
                    act=g[j][1]-.03<=t<(g[j+1][1]-.03 if j+1<len(g) else b); sp=texte(q,s.st,JAUNE if act else BLANC,contour=6,larg=2000,ombre=5); cx=W/2+(x+l*ks/2-W/2)*pop; pose(C,sp,cx,y,ks*pop*(1.06 if act else 1)); x+=(l+esp)*ks
                return
    # image
    def vue(s,n,w,h):
        i=s.item(n); u=(n-i['n0']); ts=min(i['vb'],max(i['va'],i['a']+u/FPS*i['vit'])); ts=i['va']+(i['b']-i['va'])*u/i['n'] if i['et'] else ts; f=lire(int(round(ts*FPS))); t=n/FPS
        amp=sum(a*math.exp(-(t-q)*9) for q,a in s.coups if 0<=t-q<.7); dx=amp*22*math.sin(t*91); dy=amp*18*math.sin(t*77+1)
        if i['nb']: g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); f=cv2.addWeighted(f,1-i['nb'],cv2.cvtColor(g,cv2.COLOR_GRAY2BGR),i['nb'],0)
        if i.get('r90'):  # vue du dessus tournée d'un quart de tour : plein écran, sans perte
            cx,cy,z=interp(i['K'],ts); g=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE); k=w/720*max(1,z); vw,vh=w/k,h/k; x=cl(cx*720,vw/2,720-vw/2); y=cl(cy*1280,vh/2,1280-vh/2); o=cv2.warpAffine(g,np.float32([[k,0,w/2-k*x],[0,k,h/2-k*y]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        elif i['split']:
            h2=(h-10)//2; A,B=(cadre(f,q[0]+(q[3]-q[0] if len(q)>3 else 0)*ease(u/i['n'])+dx/900,q[1]+dy/900,q[2]*(1+.05*u/i['n'])+amp*.05,w,h2) for q in i['split']); e=ease(u/5) if i.get('entree',True) else 1; o=np.full((h,w,3),255,np.uint8)
            o[:h2]=A; o[h-h2:]=B
        else:
            cx,cy,z=interp(i['K'],ts); o=cadre(f,cx+dx/900,cy+dy/900,z*(1+amp*.07),w,h,i['rot'] if not callable(i['rot']) else i['rot'](ts))
        o=cv2.convertScaleAbs(o,alpha=1.05,beta=-4); return o,i,ts
    def frame(s,n):
        t=n/FPS
        if s.haut: C=s.haut(s,n,t)
        else: C,i,ts=s.vue(n,W,H); C=C.copy()
        for q,f_,d in s.flash:
            if 0<=t-q<d and not s.haut: C=cv2.addWeighted(C,1,np.full_like(C,255),f_*(1-(t-q)/d),0)
        i=s.item(n)
        if i['devant']: i['devant'](C,t-i['n0']/FPS,s,n)
        for a,b,f_ in s.ov:
            if a<=t<b: f_(C,t-a,b-t)
        s.soustitre(C,t,i['sy'] or s.sy); return C
    # aides pour les surimpressions
    def bulle(s,a,b,S,x,y,rot=0.,k=1.,entree=.18):
        def f(C,u,r): e=rebond(u/entree); pose(C,S,x,y,k*e*(.6+.4*cl(r/.1)),rot,cl(u/.06)*cl(r/.1))
        s.ov.append((a,b,f))
    def audio(s,out):
        n=int(s.dur*SR); A=np.zeros((n+SR,2),np.float32); X=srcwav()
        for i in s.it:
            a=i['a'] if i['son'] is None else i['son']; l=int(i['n']/FPS*SR)
            if i['vit']!=1 and i['son'] is None:
                raw=X[int(a*SR):int(i['b']*SR)].tobytes(); r=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac','2','-i','-','-af',f"atempo={max(.5,i['vit'])}",'-f','s16le','-'],input=raw,capture_output=True).stdout; q=np.frombuffer(r,np.int16).reshape(-1,2)[:l]
            else: q=X[int(a*SR):int(a*SR)+l]
            q=q.astype(np.float32)/32768*i['g']; m=min(480,len(q)//2); r=np.linspace(0,1,m)[:,None]; q=q.copy(); q[:m]*=r; q[-m:]*=r[::-1]; p=int(i['n0']/FPS*SR); A[p:p+len(q)]+=q
        for nm,t,g,d,fo in s.sons:
            q=charge_sfx(nm).copy(); q=q[:int(d*SR)] if d else q; m=min(len(q),int(fo*SR)); q[-m:]*=np.linspace(1,0,m)[:,None]; p=max(0,int(t*SR)); q=q[:len(A)-p]; A[p:p+len(q)]+=q*10**(g/20)*.9
        A=A[:n]; A[-240:]*=np.linspace(1,0,240)[:,None]; w=out+'.brut.wav'; f=wave.open(w,'wb'); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(A*.6,-1,1)*32767).astype(np.int16).tobytes()); f.close()
        j=subprocess.run(['ffmpeg','-hide_banner','-i',w,'-af','loudnorm=I=-14:TP=-2:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
        subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-af',f"volume={-14-float(j['input_i'])}dB,alimiter=limit=0.76:attack=3:release=60:level=false",'-ar','48000',out],check=True)
# ---------- format tweet ----------
def carte_tweet(txt,nom,av,sous,fondav,t=50,larg=900,w=1000):
    T_=texte(txt,t,NOIR,INTER+'Inter-SemiBold.otf',larg,al='g',inter=1.28); h=T_.shape[0]+128; S=np.zeros((h,w,4),np.float32)
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((6,6,98,98),fill=fondav+(255,)); e=Image.open(f'{ICI}/emo/{av}.png').resize((62,62),Image.LANCZOS); im.alpha_composite(e,(21,21))
    d.text((118,22),nom,font=police(INTER+'Inter-Bold.otf',36),fill=NOIR); d.text((118,64),sous,font=police(INTER+'Inter-Regular.otf',29),fill=(110,118,128)); S=_spr(im)
    pose_s(S,T_,0,118); return S
def pose_s(S,T,x,y): h,w=T.shape[:2]; h=min(h,S.shape[0]-y); w=min(w,S.shape[1]-x); z=S[y:y+h,x:x+w]; z*=1-T[:h,:w,3:]; z+=T[:h,:w]

def coupes(c):  # mots coupés par le montage
    D=json.load(open(ICI+'/mots.json')); I=c.it
    for k,i in enumerate(I):
        for bord,ok in ((i['a'],k and abs(I[k-1]['b']-i['a'])<.05),(i['b'],k+1<len(I) and abs(I[k+1]['a']-i['b'])<.05)):
            if not ok and i['sub']:
                for m,a,b in D:
                    if a+.04<bord<b-.04: print('  coupé',m,a,b,'au bord',bord)
class Tweet:
    """Haut : tweet d'accroche. Milieu : la vidéo. Bas : réponses qui changent."""
    def __init__(s,carte,reps,y0=215,hv=930,fond=(247,248,250)):
        s.carte=carte; s.reps=reps; s.y0=y0; s.hv=hv; s.fond=fond; s.yv=y0+carte.shape[0]+24; s.m=arrondi(1040,hv,34)
    def __call__(s,c,n,t):
        C=np.empty((H,W,3),np.uint8); C[:]=s.fond[::-1]; pose(C,s.carte,W/2,s.y0+s.carte.shape[0]/2)
        V,i,ts=c.vue(n,1040,s.hv); z=C[s.yv:s.yv+s.hv,20:1060].astype(np.float32); C[s.yv:s.yv+s.hv,20:1060]=(z*(1-s.m)+V*s.m).astype(np.uint8)
        for a,b,S in s.reps:
            if a<=t<b: e=rebond((t-a)/.25,1.2); pose(C,S,W/2,s.yv+s.hv+28+S.shape[0]/2+60*(1-e),1,0,cl((t-a)/.1)*cl((b-t)/.08))
        return C
_S={}
def detourage(c,n,C):
    """masque du sujet dans l'image finale (mis en cache)"""
    d=TMP+'/masques/'; os.makedirs(d,exist_ok=True); i=c.item(n); p=f"{d}{c.nom}_{int(i['a']*100)}_{n-i['n0']}.png"; m=cv2.imread(p,0)
    if m is None:
        if 's' not in _S: sys.path.insert(0,TMP+'/../seg'); import seg; _S['m']=seg; _S['s']=seg.charge('medium',1)
        q=cv2.resize(C,(540,960),interpolation=cv2.INTER_AREA); m=(_S['m'].masque(_S['s'],q)*255).astype(np.uint8); cv2.imwrite(p,m)
    return cv2.resize(m,(C.shape[1],C.shape[0])).astype(np.float32)[...,None]/255
def derriere(s,a,b,x,y,t=300,coul=BLANC,pol='Anton-Regular.ttf'):
    """grand mot placé DERRIÈRE le sujet (a, b : secondes depuis le début du plan)"""
    def f(C,u,c,n):
        if not a<=u<b: return
        al=detourage(c,n,C); D=C.copy(); S=texte(s,t,coul,pol,larg=3000,ombre=14); e=rebond((u-a)/.22); pose(D,S,x,y,.7+.3*e,0,cl((u-a)/.08)*cl((b-u)/.12)); C[:]=(C*al+D*(1-al)).astype(np.uint8)
    return f
