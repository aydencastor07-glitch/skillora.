from moteur import *
c=Clip('2_broken_wrist',23.4)
c.v(2029.72,2033.34,.10); c.v(2033.42,2035.04,4.02); c.v(2035.06,2038.48,5.76); c.v(2038.90,2040.24,9.28); c.v(2040.58,2043.28,11.05); c.v(2043.66,2045.36,13.90); c.v(2051.80,2054.52,15.72); c.v(2062.02,2064.04,18.62); c.v(2064.18,2065.40,21.02); c.dur=22.32
TX=2.10; CR=TX+22/FPS; B1=(440,150,780,700); BC=(480,180,900,640)
def cam(k): return k
# A : il court (sans montrer la fin)
def dA(C,t,X): return sombre(C,1-.25*ease(t/.4),.75)
c.plans.append(Plan(0,TX,[(0,int(idx(2035.78))+2),(TX,idx(2036.12))],[(0,860,392,440),(TX,838,372,380)],BC,dA,gr=dict(gamma=1.12,sat=1.14)))
# B : radio du poignet, cassure sur « broken »
def vB(C,t,X):
    if t>CR: C=aberr(C,22*(1-cl((t-CR)/.4)))
    return etiquette(C,t,TX+.12,4.0,W/2,300,'RIGHT BEFORE THE PLAY' if False else 'X-RAY',accent=CYAN,ta=50) if False else C
c.plans.append(Plan(TX,4.02,seq3d=('poignet',lambda t:(t-TX)*FPS,59),devant=vB,gr=dict(sat=1.05,contraste=1.06)))
# C : il joue quand même
def dC(C,t,X):
    C=sombre(C,.62,.55); x,y=W/2,250; return geant(C,t,4.75,5.75,x,y,'PLAYED\nANYWAY',205,JAUNE,(10,150,235))
c.plans.append(Plan(4.02,5.76,[(4.02,idx(2033.42)),(5.76,idx(2035.16))],[(4.02,612,330,600),(5.76,610,322,520)],B1,dC))
# D : la balle arrive, il recule vers le mur
CA=9.40; GL=(772,372)
def bD(t): u=cl((t-6.3)/(CA-6.3)); return u
def posD(t,X):
    u=bD(t); gx,gy=X.e(*GL) if t>CA-.5 else X.e(*lin([(5.76,752,372),(8.4,735,372),(CA,*GL)],t)); return gx+(-260)*(1-u)**1.5-0, -160+(gy+160)*u**1.6, 150*(1-u)**1.7+7.5*X.k
def dD(C,t,X): return sombre(C,1-.30*ease((t-6.2)/.5),1-.4*ease((t-6.2)/.5))
def vD(C,t,X):
    if t>6.3:
        P=[posD(q,X)[:2] for q in np.linspace(max(6.3,t-.5),t,18)]; x,y,r=posD(t,X); trainee(C,P,max(18,r*.9),JAUNE,.9); balle(C,x,y,r,t*24); cadre_suivi(C,x,y,r*2+70,r*2+70,fen(t,7.3,9.2)*.9,JAUNE,34,5)
    return etiquette(C,t,6.55,8.6,W/2,1560,'PETCO PARK','2 OUTS  -  CLOSE GAME',ta=60)
c.plans.append(Plan(5.76,CA,[(5.76,idx(2036.72)),(8.5,idx(2037.18)),(CA,48838+13)],[(5.76,752,372,500),(8.4,735,362,500),(CA,752,372,470)],BC,dD,vD,gr=dict(gamma=1.12,sat=1.14)))
# E : l'attrapé, salto figé en clones
F0=48838+13; FL=[F0+q for q in (1,4,7,10,13,16)]; TE=12.45
def dE(C,t,X):
    a=t-CA; C=sombre(C,1-.50*fen(t,CA,TE,.15,.4),1-.7*fen(t,CA,TE,.15,.4)); x,y=X.e(*GL); lueur(C,x,y,700,(90,200,255),1.1*(1-ease(a/.5))); return clones(C,X,FL,BC,.62*(1-ease((t-TE+.5)/.5)))
def vE(C,t,X):
    a=t-CA; x,y=X.e(*GL); C=onde(C,x,y,a,2000,40); etincelles(C,x,y,a,70,8,1500); return aberr(C,12*(1-cl(a/.3)))
c.plans.append(Plan(CA,TE,[(CA,F0),(TE-.25,F0+17),(TE,F0+19)],[(CA,752,372,470),(10.6,715,385,520),(TE,672,378,500)],BC,dE,vE,net=True,gr=dict(gamma=1.12,sat=1.14)))
# F : le stade explose
def eclats(C,t,X):  # flashs d'appareils photo dans le public
    r=random.Random(int((t-TE)*9)*7+3)
    for _ in range(3): x,y=X.e(r.uniform(530,880),r.uniform(60,250)); f=((t-TE)*9)%1; lueur(C,x,y,r.uniform(110,230),(255,255,255),1.5*(1-f)); lueur(C,x,y,34,(255,255,255),3*(1-f))
    return C
TG_=13.86
c.plans.append(Plan(TE,TG_,[(TE,F0+19),(TG_,idx(2039.2))],[(TE,672,378,500),(TG_,690,330,600)],devant=eclats,gr=dict(gamma=1.14,sat=1.14)))
c.plans.append(Plan(TG_,15.72,[(TG_,idx(2039.2)),(15.72,idx(2040.15))],[(TG_,700,420,400),(15.72,703,432,330)],devant=eclats,gr=dict(gamma=1.14,sat=1.14)))
c.flash.append((TG_,.45,.18,(1,1,1))); c.coup(TG_,.5,.25)
# G : la balle tourne autour de lui
def oG(av):
    def f(C,t,X):
        if not av: C=sombre(C,.55,.5)
        x,y=X.e(605,345); return orbite(C,t,16.3,21.0,x,y,420,105,60,av,tours=3.1)
    return f
c.plans.append(Plan(15.72,18.62,[(15.72,idx(2051.80)),(18.62,idx(2054.70))],[(15.72,590,390,600),(18.62,598,360,500)],B1,oG(False),oG(True)))
c.plans.append(Plan(18.62,21.0,[(18.62,idx(2061.66)),(21.0,idx(2064.02))],[(18.62,618,370,560),(21.0,612,330,470)],(440,100,800,700),oG(False),oG(True)))
# H : la question, la balle fonce sur nous
def dH(C,t,X): return sombre(C,.45,.4)
def vH(C,t,X):
    u=cl((t-21.0)/(c.dur-21.02)); f=u**2.2; x=1250-710*sortie(u*1.2); y=560+400*f; r=48+1500*u**5
    P=[(1250-710*sortie(q*1.2),560+400*q**2.2) for q in np.linspace(max(0,u-.25),u,14)]; trainee(C,P,60,JAUNE,1-f); return balle(C,x,y,r,t*24)
c.plans.append(Plan(21.0,c.dur,[(21.0,idx(2061.12)),(c.dur,idx(2061.95))],[(21.0,612,300,430),(c.dur,612,285,360)],(440,100,800,700),dH,vH))
c.coup(CR,1.3,.5); c.coup(CA,1.2,.45); c.coup(4.78,.5,.25); c.coup(TE,.6,.3)
c.flash+=[(CR,.55,.14,(.4,.4,1)),(CA,1,.16,(1,1,1)),(TE,.55,.25,(1,1,1))]; c.fouet+=[(TX,-170),(4.02,150),(5.76,170),(15.72,170),(21.0,-150)]
c.son('whoosh',TX-.1,-6); c.son('xray',TX,4,d=2.0,fo=.4); c.son('coeur',.2,-5); c.son('craque',CR,3,tot=1); c.son('boom',CR,-1,tot=1); c.son('whoosh',3.95,-7); c.son('boom',4.78,-6,tot=1); c.son('whoosh',5.68,-7)
c.son('vol',6.3,-5,d=3.05,fi=.3,fo=.1); c.son('coeur',7.0,-3); c.son('riser',CA-2.42,-9,fo=.03); c.son('gant',CA,3,tot=1); c.son('boom',CA+.02,0,tot=1); c.son('slowmo',CA+.1,-4); c.son('foule',TE-.25,1,fi=.2,d=4.6,fo=1.8); c.son('flashs',TE+.35,-7); c.son('flashs',13.9,-9)
for q in (16.5,17.9,19.4): c.son('balle_passe',q,-8)
c.son('riser',c.dur-2.45,-8,fo=.03); c.son('balle_passe',c.dur-.85,-2,fo=.02)
c.st_y=[(TX,4.02,1500),(5.76,9.3,1420),(9.3,TG_,1520),(TG_,15.72,1580)]
CLONES=[(FL,BC)]
