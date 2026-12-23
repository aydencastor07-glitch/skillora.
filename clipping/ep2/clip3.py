from moteur import *
c=Clip('3_hotel_coffee',21.5); P=(0,0,740,720)
c.v(352.92,354.80,.06); c.v(349.06,352.04,2.10); c.v(355.14,357.22,5.18); c.v(358.80,360.54,7.40); c.v(360.56,362.10,9.16,-3,False); c.v(363.74,365.44,10.72); c.v(365.48,368.12,12.55); c.v(368.16,369.06,15.25); c.v(369.36,372.56,17.30); c.v(372.94,373.62,20.72); c.dur=21.42
c.corr={360.88:''}
def par(t0,t1,f0,h0,h1,dx=0,**k): f0=idx(f0); f1=f0+(t1-t0)*FPS; return Plan(t0,t1,[(t0,f0),(t1,f1)],suivi(t0,t1,math.ceil(f0),int(f1),P,h0,h1,360,345 if h1<690 else 360,dx=dx,ymax=300),P,**k)
c.plans.append(par(0,2.06,352.99,712,610))
c.plans.append(par(2.06,3.80,349.02,716,680))
# l'eau magique
def vB(C,t,X):
    magie(C,t,3.7,5.4,620,900,True,70,5); k=sortie((t-4.05)/.35)
    if t>4.05: lueur(C,845,930,460,(120,210,255),.22*k); L=nseq('bouteille'); pose(C,seq('bouteille',L[int((t-4.05)*20)%len(L)]),845,930+30*math.sin(t*3)+500*(1-k),.62,.10*math.sin(t*2.2),1)
    return C
c.plans.append(Plan(3.80,5.16,[(3.8,idx(350.82)),(5.16,idx(352.18))],[(3.8,660,268,500),(5.16,680,258,420)],(380,60,860,540),lambda C,t,X:magie(sombre(C,.72,.8),t,3.7,5.4,620,900,False,70,5),vB))
# la file interminable : que des clones de lui
def dQ(C,t,X):
    C=sombre(C,1-.62*ease((t-5.3)/.3),.35,flou=7*ease((t-5.3)/.3)+.1); S=decoupe(int(idx(2032)),(440,150,780,700)); n=15
    for i in range(n-1,-1,-1):
        q=i/(n-1); d=5.42+i*.095; u=rebond((t-d)/.26)
        if t<d: continue
        z=1/(1+q*5.2); h=1230*z; x=1010-900*(1-z)*1.12; y=560+ (1560-560)*z*1.02; pose(C,S,x,y-h/2+14*abs(math.sin(t*6+i*1.7))*z*-1,h/S.shape[0]*max(.01,u),0,1); 
    return C
c.plans.append(par(5.16,7.38,355.12,716,700,30,derriere=dQ))
# café d'hôtel
CF=8.80
def cafe(C,t,X):
    if t<CF-.12: return C
    u=cl((t-CF+.12)/.12); L=nseq('cafe'); y=1090-900*(1-u*u); k=.62+.5*(1-u); a=t-CF; q=max(0,1-a/.4); pose(C,seq('cafe',L[int(max(0,a)*14)%len(L)]),905,y,k*(1-.06*q*math.cos(a*40)),.05*q*math.sin(a*34),1)
    return onde(C,905,1300,a,1700,26)
c.plans.append(par(7.38,7.86,358.80,716,710))
c.plans.append(par(7.86,9.14,359.30,716,690,115,devant=cafe))
c.plans.append(par(9.14,9.28,360.58,690,690,115,devant=cafe))
c.plans.append(par(9.28,10.68,360.72,716,700,115,devant=cafe))
c.plans.append(par(10.68,12.52,363.72,716,600))
# la magie
c.plans.append(par(12.52,13.72,365.46,716,716,derriere=lambda C,t,X:magie(sombre(C,1-.4*ease((t-12.9)/.4),.6),t,12.9,15.6,540,900,False),devant=lambda C,t,X:magie(C,t,12.9,15.6,540,900,True)))
c.plans.append(par(13.72,15.25,366.72,716,640,derriere=lambda C,t,X:magie(sombre(C,.6,.6),t,12.9,15.6,540,900,False),devant=lambda C,t,X:magie(C,t,12.9,15.6,540,900,True)))
# le home run : BOUM
CT,TE=15.98,17.28; PT=(655,448); BU=(200,150,760,720)
def vH(C,t,X):
    if X.fi>41776.2: x,y=X.e(*lin([(41776.2,900,415),(41777,805,430),(41778.3,*PT)],X.fi)); trainee(C,[(x+150,y-14),(x,y)],20,(150,230,255),.7); balle(C,x,y,7.5*X.k,t*20)
    return C
G3=dict(sat=1.12)
c.plans.append(Plan(15.25,CT,[(15.25,41771),(CT,41778.3)],[(15.25,440,366,700),(CT,488,362,712)],BU,lambda C,t,X:sombre(C,1-.3*ease((t-15.3)/.5),.7),vH,gr=G3))
c.plans.append(Plan(CT,TE,[(CT,41778.3),(TE,41784)],[(CT,488,362,712),(CT+.1,500,362,680),(TE,480,362,712)],BU,imp_derriere(CT,PT),imp_devant(CT,TE,PT,60,-640,5,lambda C,t:vitesse(C,t,CT+.18,1.05,70,1240,101.3)),gr=G3))
# sept semaines
D7=[18.42+.29*k for k in range(7)]
def d7(C,t,X):
    n=0; panneau(C,46,1452,988,300,ease((t-18.24)/.2),a=.66)
    for k,d in enumerate(D7):
        if t<d-.16: continue
        x,y=126+138*k,1530; u=cl((t-d+.16)/.16); z=1+4*(1-u)**2; f=t-d; n+=f>=0
        if f>0: lueur(C,x,y,190,(90,200,255),.9*math.exp(-f*5)+.12)
        balle(C,x,y-260*(1-u),57*z,(t*9+k*5) if u<1 else (d*9+k*5+f*4),op=u); etincelles(C,x,y,f,26,20+k,900,dur=.45)
    if n: k=D7[n-1]; S=txt(f'WEEK {n}' if n<7 else '7 WEEKS','BebasNeue-Regular.ttf',118 if n<7 else 150,BLANC if n<7 else JAUNE,ombre=8,esp=3); pose(C,S,W/2,1672,1+.35*(1-sortie((t-k)/.16)),0,1)
    return C
c.plans.append(par(TE,18.2,369.34,716,700))
c.plans.append(par(18.2,20.70,370.26,716,716,derriere=lambda C,t,X:sombre(C,1-.5*ease((t-18.2)/.3),.45),devant=d7))
c.plans.append(par(20.70,c.dur,372.92,640,540))
c.coup(CF,1.1,.4); c.coup(CT,1.6,.55); c.coup(TE,.5,.3); c.coup(D7[-1],.8,.3); [c.coup(d,.3,.16) for d in D7]
c.flash+=[(CT,1,.16,(1,1,1)),(TE,.7,.22,(1,1,1)),(CF,.35,.1,(1,1,1)),(20.70,.4,.16,(1,1,1))]; c.fouet+=[(2.06,160),(5.16,-160),(7.38,150),(10.68,-160),(15.25,180)]
c.son('coeur',.1,-9); c.son('whoosh',1.97,-7); c.son('magie',3.6,2,d=1.7,fo=.4); c.son('whoosh',5.07,-7); [c.son('compteur',5.42+i*.19,-12,d=.12,fo=.05) for i in range(8)]; c.son('riser',4.9,-15,d=2.4)
c.son('whoosh',7.3,-8); c.son('scratch',8.36,-4); c.son('lourd',CF,0,tot=1); c.son('cafe',CF,1,tot=1); c.son('whoosh',10.6,-9); c.son('magie',12.85,4,d=2.4,fo=.5); c.son('riser',CT-2.42,-9,fo=.03); c.son('bat_crack',CT,3,tot=1); c.son('boom',CT+.02,1,tot=1); c.son('balle_passe',TE-.75,-3); c.son('foule',CT+.1,-3,d=3.,fi=.2,fo=1.6); c.son('compteur',CT+.18,-14)
[c.son('bat_crack',d,-7+.6*k,tot=1,d=.7) for k,d in enumerate(D7)]; c.son('boom',D7[-1],-2,tot=1); c.son('foule',20.0,-3,fi=.2,ss=.6,d=1.5,fo=.04)
c.st_y=[(TE-1.3,TE,1540)]
CLONES=[([int(idx(2032))],(440,150,780,700))]

for p in c.plans:  # images limites : jamais d'image du plan voisin
    p.bornes={0:(8464,8511),7.86:(8615,1e9),9.28:(8649,1e9)}.get(p.t0,(0,1e9))
