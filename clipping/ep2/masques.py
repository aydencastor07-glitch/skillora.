"""Calcule une fois pour toutes les détourages nécessaires : python3 masques.py clip1 clip2 ... (un seul modèle en mémoire)"""
import sys,importlib,time,os
os.environ['APERCU']='1'
from moteur import *
import moteur
t0=time.time(); B={}
for n in sys.argv[1:]:
    m=importlib.import_module(n); c=m.c
    for k in range(int(round(c.dur*FPS))):
        t=k/FPS; p=next((q for q in c.plans if q.t0-1e-6<=t<q.t1-1e-6),c.plans[-1])
        if p.boite and p.temps:
            vite=abs(float(lin(p.temps,min(t+.04,p.t1-1e-3))[0])-float(lin(p.temps,max(t-.04,p.t0))[0]))>1.6
            f=float(lin(p.temps,t)[0]); i=int(math.floor(f+1e-6)); r=f-i
            for j in ([i] if r<=.96 else [])+([i+1] if r>=.04 else []):
                for z in ([j] if not vite or j%2==0 else [j-1,j+1]): B[(z,p.boite)]=1
    for L,b in getattr(m,'CLONES',[]):
        for i in L: B[(i,b)]=1
R=[k for k in B if not os.path.exists(f'{MA}/{k[0]:06d}_{"_".join(map(str,k[1]))}.png')]; print(len(B),'nécessaires,',len(R),'à faire',flush=True)
os.environ.pop('APERCU'); os.environ['CALCUL']='1'; masque_src.cache_clear(); image_ok=lambda i:os.path.exists(f'{FR}/{i:06d}.jpg')
if os.environ.get('COMPTE'): sys.exit()
for n,(i,b) in enumerate(R):
    if not image_ok(i): continue
    masque_src(i,b)
    if n%50==0: print(n,round(time.time()-t0),flush=True)
print('FINI',round(time.time()-t0))
