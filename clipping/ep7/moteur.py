"""Moteur de Shorts : vraie vidéo recadrée + zooms, écrans partagés, sous-titres, bulles, format « tweet + réponse », bruitages.
Beast Games épisode 7 : ref/episode7.mov (1920x1080, 23,976 i/s), tmp/src.wav (48 kHz stéréo), cuts.txt (coupes), mots2.json (mots)."""
import os,sys,json,math,subprocess,wave,re
import numpy as np, cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
ICI=os.path.dirname(os.path.abspath(__file__)); TMP=ICI+'/tmp'
W,H=1080,1920; FPS=24000/1001; SW,SH=1920,1080; SEG='/tmp/claude-0/s/124303077270/scratchpad/seg'; POL=ICI+'/../../temu/fonts/'; import glob; SFX=[ICI+'/../ep2/sfx/']+sorted(q+'/' for q in glob.glob(ICI+'/../../truecrime/*/sfx')+glob.glob(ICI+'/../../histozy/*/sfx'))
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
    if c is None: c=_cap['c']=cv2.VideoCapture(ICI+'/ref/episode7.mov'); _cap['p']=0
    if _cap.get('i')==i: return _cap['f']
    if not 0<=i-_cap['p']<90: c.set(cv2.CAP_PROP_POS_FRAMES,i); _cap['p']=i
    while _cap['p']<i: c.grab(); _cap['p']+=1
    ok,f=c.read(); _cap['p']+=1
    if not ok: raise RuntimeError(f'image {i}')
    _cap['i']=i; _cap['f']=f; return f
def cadre(f,cx,cy,z,w,h,rot=0.):  # recadre autour de (cx,cy) en fraction de l'image, z=1 : toute la hauteur (ou largeur) possible
    k=max(h/SH,w/SW)*max(1,z); vw,vh=w/k,h/k; x=cl(cx*SW,vw/2,SW-vw/2); y=cl(cy*SH,vh/2,SH-vh/2)
    M=cv2.getRotationMatrix2D((x,y),rot,k) if rot else np.array([[k,0,0],[0,k,0]],float)
    if rot: M[:,2]+=[w/2-x,h/2-y]
    else: M[:,2]=[w/2-k*x,h/2-k*y]
    o=cv2.warpAffine(f,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),1.6),-.3,0)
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
    return np.memmap(TMP+'/src.wav',np.int16,'r',offset=78)[:2982*SR*2].reshape(-1,2)
@lru_cache(60)
def charge_sfx(n):
    p=next(d+n+'.mp3' for d in SFX if os.path.exists(d+n+'.mp3')); r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    a=np.frombuffer(r,np.float32).reshape(-1,2).copy(); e=np.abs(a).max(1); i=np.argmax(e>.02*e.max()); return a[i:]/max(1e-6,e.max())
@lru_cache(1)
def enveloppe():
    a=srcwav().astype(np.float32).mean(1); n=SR//30; m=len(a)//n; return 20*np.log10(np.sqrt((a[:m*n].reshape(m,n)**2).mean(1))/32768+1e-6)
CUTS=sorted(float(x) for x in open(ICI+'/cuts.txt'))
# ---------- clip ----------
class Clip:
    def __init__(s,nom,haut=None,sy=1300,st=60,fond=None):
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
        L=[i for i in s.it if i['a']-1e-6<=t<=i['b']+1e-6]; L=L or [min(s.it,key=lambda i:min(abs(i['a']-t),abs(i['b']-t)))]; i=L[min(k,len(L)-1)]; t=cl(t,i['a'],i['b']); return i['n0']/FPS+(t-i['a'])/i['vit']
    def son(s,n,t,g=-8,d=None,fo=.05): s.sons.append((n,t,g,d,fo))
    def item(s,n): return next(i for i in s.it if n<i['n0']+i['n'])
    # sous-titres
    def mots(s):
        if hasattr(s,'_m'): return s._m
        D=json.load(open(ICI+'/mots2.json')); R=[]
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
        i=s.item(n); u=(n-i['n0']); ts=min(i['vb'],max(i['va'],i['a']+u/FPS*i['vit'])); ts=i['va']+(i['vb']-i['va'])*u/i['n'] if i['et'] else ts; f=lire(int(round(ts*FPS))); t=n/FPS
        amp=sum(a*math.exp(-(t-q)*9) for q,a in s.coups if 0<=t-q<.7); dx=amp*22*math.sin(t*91); dy=amp*18*math.sin(t*77+1)
        if i['nb']: g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY); f=cv2.addWeighted(f,1-i['nb'],cv2.cvtColor(g,cv2.COLOR_GRAY2BGR),i['nb'],0)
        if i.get('r90'):  # vue du dessus tournée d'un quart de tour : plein écran, sans perte
            cx,cy,z=interp(i['K'],ts); g=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE); k=w/720*max(1,z); vw,vh=w/k,h/k; x=cl(cx*720,vw/2,720-vw/2); y=cl(cy*1280,vh/2,1280-vh/2); o=cv2.warpAffine(g,np.float32([[k,0,w/2-k*x],[0,k,h/2-k*y]]),(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        elif i['split']:
            h2=(h-10)//2; A,B=(np.array(q(w,h2,u/FPS)) if callable(q) else cadre(lire(int(round((ts+q[4])*FPS))) if len(q)>4 else f,q[0]+(q[3]-q[0] if len(q)>3 else 0)*ease(u/i['n'])+dx/900,q[1]+dy/900,q[2]*(1+.05*u/i['n'])+amp*.05,w,h2) for q in i['split']); e=ease(u/5) if i.get('entree',True) else 1; o=np.full((h,w,3),255,np.uint8)
            o[:h2]=A; o[h-h2:]=B
        else:
            cx,cy,z=interp(i['K'],ts); o=cadre(f,cx+dx/900,cy+dy/900,z*(1+amp*.07),w,h,i['rot'] if not callable(i['rot']) else i['rot'](ts))
        o=cv2.convertScaleAbs(o,alpha=1.06,beta=-2); return o,i,ts
    def S(s,a,b,*C,queue=.10,**kw):
        """extrait source a->b, coupé tout seul aux coupes de caméra ; C : un cadrage par plan (cx | (cx,cy,z) | [(t,cx,cy,z),...] | dict)"""
        q=[a]+[x for x in CUTS if a+.02<x<b-.02]+[b]; q=[round(x*FPS)/FPS for x in q]
        assert len(q)-1==len(C),(a,b,[round(x,2) for x in q],len(C))
        for k,(x,y,c) in enumerate(zip(q,q[1:],C)):
            if y-x<.2: print('  plan court',round(x,2),round(y-x,2))
            d=dict(kw); fin=k==len(C)-1; d['queue']=queue if fin else 0; d['suite']=k>0
            if isinstance(c,dict): d.update(c); K=d.pop('K',[(.5,.5,1.)]); K=[(t[0],t[1],t[2] if len(t)>2 else .42,t[3] if len(t)>3 else 1.) if t[0]>10 else t for t in K]
            elif isinstance(c,list): K=[(t[0],t[1],t[2] if len(t)>2 else .5,t[3] if len(t)>3 else 1.) for t in c]
            elif isinstance(c,tuple): K=[c]
            else: K=[(c,.42,1.)]
            if kw.get('sy') and not isinstance(c,dict): d['sy']=kw['sy']
            s.it.append({**dict(va=x,vb=y-1/FPS,et=False,a=x,b=y,n0=s.N,n=int(round((y-x)*FPS)),K=[(x,)+K[0],(y,)+K[0][:2]+(K[0][2]*1.06,)] if len(K[0])==3 else K,split=d.pop('split',None),vit=1.,g=d.pop('g',1.),son=None,sy=d.pop('sy',None),rot=0.,nb=0.,sub=d.pop('sub',True),devant=d.pop('devant',None)),**d}); s.N+=s.it[-1]['n']
        return s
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
            else: l+=int(i.get('queue',.03)*SR); q=X[int(a*SR):int(a*SR)+l]
            q=q.astype(np.float32)/32768*i['g']; m=min(480,len(q)//2); r=np.linspace(0,1,m)[:,None]; q=q.copy(); q[:m]*=1 if i.get('suite') else r; p=int(i['n0']/FPS*SR); m2=int(max(i.get('queue',.03),.01)*SR); q[-m2:]*=np.cos(np.linspace(0,np.pi/2,m2))[:,None]; q=q[:len(A)-p]; A[p:p+len(q)]+=q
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
    D=json.load(open(ICI+'/mots2.json')); I=c.it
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
    d=TMP+'/masques/'; os.makedirs(d,exist_ok=True); i=c.item(n); p=f"{d}{c.nom}_{int(i['a']*100)}_{n-i['n0']}.png"; m=cv2.imread(p,0) if os.path.exists(p) else None
    if m is None:
        if 's' not in _S: sys.path.insert(0,SEG); import seg; _S['m']=seg; _S['s']=seg.charge('medium',1)
        q=cv2.resize(C,(540,960),interpolation=cv2.INTER_AREA); m=(_S['m'].masque(_S['s'],q)*255).astype(np.uint8); cv2.imwrite(p,m)
    return cv2.resize(m,(C.shape[1],C.shape[0])).astype(np.float32)[...,None]/255
def derriere(s,a,b,x,y,t=300,coul=BLANC,pol='Anton-Regular.ttf'):
    """grand mot placé DERRIÈRE le sujet (a, b : secondes depuis le début du plan)"""
    def f(C,u,c,n):
        if not a<=u<b: return
        al=detourage(c,n,C); D=C.copy(); S=texte(s,t,coul,pol,larg=3000,ombre=14); e=rebond((u-a)/.22); pose(D,S,x,y,.7+.3*e,0,cl((u-a)/.08)*cl((b-u)/.12)); C[:]=(C*al+D*(1-al)).astype(np.uint8)
    return f

# ================= animations fusionnées (peintes DERRIÈRE le personnage grâce au détourage) =================
import random
def arriere(*F):
    """F : (a, b, peintre(D,u,d)) en secondes depuis le début du plan ; peintre modifie D (fond), le personnage est remis devant"""
    def f(C,u,c,n):
        L=[q for q in F if q[0]<=u<q[1]]
        if not L: return
        al=detourage(c,n,C); D=C.copy()
        for a,b,p in L: p(D,u-a,b-a)
        C[:]=(C*al+D*(1-al)).astype(np.uint8)
    return f
def devant(*F):
    def f(C,u,c,n):
        for a,b,p in F:
            if a<=u<b: p(C,u-a,b-a)
    return f
def ensemble(*P):
    def f(C,u,c,n):
        for p in P: p(C,u,c,n)
    return f
def mot(s,x,y,t=300,coul=BLANC,pol='Anton-Regular.ttf',sombre=.35):
    def p(D,u,d):
        o=cl(u/.12)*cl((d-u)/.12); D[:]=(D*(1-sombre*o)).astype(np.uint8); S=texte(s,t,coul,pol,larg=3000,ombre=14); e=rebond(u/.25); pose(D,S,x,y,(.6+.4*e)*min(1,1040/S.shape[1])*(1+.03*u),0,o)
    return p
def compteur(v0,v1,x,y,t=230,coul=VERT,duree=1.0,sombre=.35):
    def p(D,u,d):
        v=v0+(v1-v0)*(1-(1-cl(u/duree))**3); v=v1 if u>=duree else int(v/500)*500; o=cl(u/.1)*cl((d-u)/.12); D[:]=(D*(1-sombre*o)).astype(np.uint8); S=texte(f'${v:,}',t,coul,'Anton-Regular.ttf',larg=3000,ombre=14); q=texte(f'${max(v0,v1):,}',t,coul,'Anton-Regular.ttf',larg=3000,ombre=14); pose(D,S,x,y,min(1,1040/q.shape[1])*(1+.12*math.exp(-abs(u-duree)*9)),0,o)
    return p
@lru_cache(2)
def tex_billet():
    w,h=360,156; im=Image.new('RGB',(w,h),(196,214,186)); d=ImageDraw.Draw(im); d.rectangle((7,7,w-8,h-8),outline=(74,112,74),width=5); d.rectangle((17,17,w-18,h-18),outline=(120,150,112),width=2)
    for k in range(20,w-20,9): d.line((k,20,k+40,h-20),fill=(182,204,172),width=1)
    d.ellipse((w/2-50,h/2-56,w/2+50,h/2+56),fill=(168,192,158),outline=(74,112,74),width=4); f=police('Anton-Regular.ttf',78); d.text((w/2,h/2+2),'$',font=f,fill=(52,88,54),anchor='mm')
    f=police('Anton-Regular.ttf',34)
    for x,y in ((48,38),(w-48,38),(48,h-38),(w-48,h-38)): d.text((x,y),'$$',font=f,fill=(60,98,62),anchor='mm')
    return np.asarray(im)[...,::-1].copy()
def quad(D,T,P,lum=1.,op=1.):
    P=np.float32(P); x0,y0=np.floor(P.min(0)).astype(int)-2; x1,y1=np.ceil(P.max(0)).astype(int)+3; x0,y0=max(0,x0),max(0,y0); x1,y1=min(D.shape[1],x1),min(D.shape[0],y1)
    if x1-x0<3 or y1-y0<3: return
    h,w=T.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),P-np.float32([x0,y0])); s_=(x1-x0,y1-y0)
    a=cv2.warpPerspective(np.full((h,w),255,np.uint8),M,s_,flags=cv2.INTER_LINEAR)[...,None]/255*op; q=cv2.warpPerspective(T,M,s_,flags=cv2.INTER_AREA)*lum; z=D[y0:y1,x0:x1]; z[:]=np.clip(z*(1-a)+q*a,0,255).astype(np.uint8)
def pluie(n=34,seed=1,taille=(.55,1.15),v=(520,900),depart=0.):
    """pluie de billets en 3D (rotation sur 3 axes, perspective)"""
    R=random.Random(seed); B=[(R.uniform(-40,1120),R.uniform(-1500,300),R.uniform(*taille),R.uniform(*v),R.uniform(0,6.28),R.uniform(1.6,4.2)*R.choice((-1,1)),R.uniform(0,6.28),R.uniform(.8,2.4),R.uniform(0,6.28)) for _ in range(n)]; B.sort(key=lambda q:q[2])
    def p(D,u,d):
        T=tex_billet()
        for x,y,k,vy,a,wa,b,wb,g in B:
            Y=(y+vy*k*(u+depart)+1500)%3600-1500 if depart else y+vy*k*u+300
            if not -200<Y<2120: continue
            X=x+60*math.sin(b+u*wb); rx,ry,rz=a+u*wa,.7*math.sin(b+u*wb),g+.5*math.sin(a+u); W2,H2=140*k,61*k; cx_,sx=math.cos(rx),math.sin(rx); cy_,sy_=math.cos(ry),math.sin(ry); cz,sz=math.cos(rz),math.sin(rz); P=[]
            for px,py in ((-W2,-H2),(W2,-H2),(W2,H2),(-W2,H2)):
                y1,z1=py*cx_,py*sx; x2,z2=px*cy_+z1*sy_,-px*sy_+z1*cy_; x3,y3=x2*cz-y1*sz,x2*sz+y1*cz; f_=900/(900+z2); P.append((X+x3*f_,Y+y3*f_))
            quad(D,T,P,.55+.5*abs(cx_)*(.75+.25*cy_),cl(u/.15)*cl((d-u)/.2))
    return p
def vague_y(x,t,amp): return amp*(np.sin(x*.0075+t*3.1)+.55*np.sin(x*.017-t*4.3+1)+.3*np.sin(x*.031+t*6.1+2))
def eau(niv,amp=16,teinte=(190,120,30),op=.62,ligne=None,ecume=True):
    """masse d'eau : niv(u) = hauteur (px) ; déforme et teinte ce qui est dessous. ligne : hauteur d'une ligne laser verte"""
    def p(D,u,d):
        y0=niv(u,d); X=np.arange(W,dtype=np.float32); top=y0+vague_y(X,u,amp); Y,XX=np.mgrid[0:H,0:W].astype(np.float32); m=np.clip((Y-top[None])/2.,0,1)[...,None]
        rf=cv2.remap(D,XX+9*np.sin(Y*.035+u*5),Y+6*np.sin(XX*.03+u*4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32); pr=np.clip((Y-top[None])/900,0,1)[...,None]; col=np.float32(teinte)*(1.15-.65*pr)
        ca=(np.sin(XX*.02+u*2+3*np.sin(Y*.012+u))*np.sin(Y*.028-u*3+2*np.sin(XX*.011)))[...,None]; eau_=rf*(1-op)+col*op+np.clip(ca-.55,0,1)*120*(1-pr)
        o=D*(1-m)+np.clip(eau_,0,255)*m
        if ecume: b=np.exp(-((Y-top[None]-3)/5.)**2)[...,None]; o=o*(1-b*.8)+np.float32((255,250,235))*b*.8
        D[:]=np.clip(o,0,255).astype(np.uint8)
        if ligne: laser(D,ligne,u,ROUGE if y0-amp<ligne else (60,255,110))
    return p
def laser(D,y,u,coul=(60,255,110),x1=W):
    c=np.float32(coul[::-1]); a,b=max(0,int(y)-60),min(H,int(y)+60); Y=np.arange(a,b,dtype=np.float32)-y; k=.85+.15*math.sin(u*50); g=(np.exp(-(Y/26)**2)*.55*k)[:,None,None]; co=np.exp(-(Y/3.4)**2)[:,None,None]; z=D[a:b,:int(x1)].astype(np.float32); D[a:b,:int(x1)]=np.clip(z+c*g+(c*.5+130)*co,0,255).astype(np.uint8)
def trait(y,coul=(60,255,110)):
    return lambda D,u,d: laser(D,y,u,coul,W*ease(u/.18))
def cible(x,y,r=430,coul=ROUGE):
    """grande cible 3D qui tourne et se referme derrière le personnage"""
    def p(D,u,d):
        e=1+1.6*(1-ease(u/.45)); o=cl(u/.12)*cl((d-u)/.12); D[:]=(D*(1-.42*o)).astype(np.uint8); L=np.zeros((H//2,W//2,3),np.uint8); c=tuple(int(v) for v in coul[::-1]); R_=r*e/2; ax=(int(R_),int(R_*.97)); q=(int(x/2),int(y/2))
        for k,w_ in ((1.,7),(.72,4),(.44,9)):
            for j in range(4): a=math.degrees(u*(1.1 if k!=.72 else -1.7))+j*90; cv2.ellipse(L,q,(int(ax[0]*k),int(ax[1]*k)),a,8,82,c,w_,cv2.LINE_AA)
        for j in range(4):
            a=j*math.pi/2; cv2.line(L,(int(q[0]+R_*1.22*math.cos(a)),int(q[1]+R_*1.22*math.sin(a))),(int(q[0]+R_*.86*math.cos(a)),int(q[1]+R_*.86*math.sin(a))),(235,235,255),6,cv2.LINE_AA)
        G=cv2.GaussianBlur(L,(0,0),14); L=cv2.resize(cv2.addWeighted(L,1,G,1.3,0),(W,H)); D[:]=np.clip(D.astype(np.float32)+L*o*(.85+.15*math.sin(u*14)),0,255).astype(np.uint8)
    return p
def eclats(x,y,n=70,seed=3,v=1.):
    """éclats de cœur rouge en 3D qui volent vers la caméra"""
    R=random.Random(seed); E=[]
    for _ in range(n):
        a=R.uniform(0,6.28); s_=R.uniform(250,1500)*v; k=R.randint(3,5); g=sorted(R.uniform(0,6.28) for _ in range(k)); E.append((math.cos(a)*s_,math.sin(a)*s_-450*v,R.uniform(.2,2.6),[(math.cos(q)*R.uniform(.5,1),math.sin(q)*R.uniform(.5,1)) for q in g],R.uniform(9,34),R.uniform(0,6),R.uniform(-9,9),R.uniform(0,6),R.uniform(-7,7)))
    E.sort(key=lambda q:q[2])
    def p(C,u,d):
        for vx,vy,vz,F,t,a,wa,b,wb in E:
            z=1+vz*u*1.7; X=x+vx*u*(1+vz*.3); Y=y+vy*u+900*u*u; ca,sa=math.cos(a+wa*u),math.sin(a+wa*u); cb=math.cos(b+wb*u); P=np.array([(X+(q*ca-r_*cb*sa)*t*z,Y+(q*sa+r_*cb*ca)*t*z) for q,r_ in F]); l=.35+.75*abs(cb)
            if P[:,0].max()<0 or P[:,0].min()>W or P[:,1].min()>H: continue
            cv2.fillPoly(C,[np.int32(P*16)],(int(38*l),int(24*l),int(235*l)),cv2.LINE_AA,4); cv2.polylines(C,[np.int32(P*16)],True,(int(150*l),int(140*l),int(255*l)),1,cv2.LINE_AA,4)
    return p
def carte_bancaire(w,h,u):
    """gros plan animé : 0,7 mm d'eau comparé à l'épaisseur d'une carte bancaire (0,76 mm, norme ISO)"""
    k=2; im=Image.new('RGB',(w*k,h*k),(10,14,24)); d=ImageDraw.Draw(im); E=ease(u/.5); mm=330*k
    for y in range(h*k): 
        if y%2==0: q=y/(h*k); d.rectangle((0,y,w*k,y+2),fill=(int(14+20*(1-q)),int(20+26*(1-q)),int(34+44*(1-q))))
    yl=int(250*k); ye=yl+int(.70*mm)
    pts=[(x,ye+5*k*math.sin(x*.006+u*4)) for x in range(0,int(w*k*.52),8)]; d.polygon(pts+[(w*k*.52,h*k),(0,h*k)],fill=(38,128,205)); d.line(pts,fill=(190,232,255),width=5*k)
    x0=int(w*k*(.58+.6*(1-E))); d.rounded_rectangle((x0,yl,x0+int(w*k*.9),yl+int(.76*mm)),18*k,fill=(228,176,48)); d.rectangle((x0+30*k,yl+int(.10*mm),x0+w*k,yl+int(.20*mm)),fill=(120,84,14)); d.rounded_rectangle((x0,yl,x0+int(w*k*.9),yl+14*k),7*k,fill=(255,226,140))
    a=np.asarray(im.resize((w,h),Image.LANCZOS))[...,::-1].copy(); laser(a,250,u) if h>=300 else None
    x=int(w*.40); cv2.arrowedLine(a,(x,262),(x,int(250+.70*330-8)),(255,255,255),6,cv2.LINE_AA,tipLength=.12); cv2.arrowedLine(a,(x,int(250+.70*330-8)),(x,262),(255,255,255),6,cv2.LINE_AA,tipLength=.12)
    o=cl(u/.15); pose(a,texte('0.7 MM',88,BLANC,'Anton-Regular.ttf',ombre=8),int(w*.20),365,1,0,o); pose(a,texte('CREDIT CARD\n0.76 MM',58,(40,26,4),'Anton-Regular.ttf'),int(w*.80),408,1,0,cl((u-.35)/.2)); pose(a,texte('CLOSER THAN A CREDIT CARD IS THICK :1f633:',44,BLANC,larg=1000,ombre=6),w//2,130,1,0,cl((u-.5)/.2))
    return a

def titre(c,s,a=.05,d=2.8,y=1120,t=62,fond=BLANC,coul=NOIR):
    """accroche écrite, 3 s maximum, jamais sur un visage (y choisi clip par clip)"""
    c.bulle(a,a+d,texte(s,t,coul,larg=880,fond=fond,marge=(34,20),rayon=22,ombre=8,inter=1.12),W/2,y)
def noms(c,D):
    """corrige l'orthographe (la reconnaissance se trompe) : {mot reconnu sans ponctuation: bon mot}"""
    M=json.load(open(ICI+'/mots2.json'))
    for m,a,b in M:
        q=m.strip('.,?!'); 
        if q in D: c.corr[round(a,2)]=m.replace(q,D[q]) if D[q] else None
NOMS={'Hannah':'Henna','Hanna':'Henna','Tau':'Taú','Tao':'Taú','Tal':'Taú','Boran':'Barab','Adelaide':'Edelate','Natalia':'Natayoh','Natayo':'Natayoh'}
