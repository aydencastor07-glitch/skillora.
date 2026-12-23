from moteur import *
c=Clip('5_as_high_as_possible',25); P=(300,0,1000,720); Q=(420,0,1180,720)
c.corr={244.22:'33-ounce',1966.52:''}
c.v(243.82,246.70,.05); c.v(249.98,250.90,3.02); c.v(253.82,254.98,4.04); c.v(1877.64,1879.46,5.30); c.v(1961.74,1963.48,11.35); c.v(1963.90,1965.98,13.78); c.v(1966.32,1969.74,15.98); c.v(1984.04,1985.08,19.50); c.v(2003.18,2005.74,20.62); c.v(2005.96,2007.64,23.24); c.dur=24.94
def par(t0,t1,f0,h0,h1,B=P,dx=0,**k): f0=idx(f0); f1=f0+(t1-t0)*FPS; return Plan(t0,t1,[(t0,f0),(t1,f1)],suivi(t0,t1,math.ceil(f0),int(f1),B,h0,h1,360,345 if h1<690 else 360,dx=dx,ymax=300),B,**k)
# la batte de 33 onces s'écrase derrière lui
BT=.62
def dB(C,t,X):
    C=sombre(C,1-.45*ease((t-.2)/.3),.55)
    if t<BT-.14: return C
    u=cl((t-BT+.14)/.14); a=t-BT; L=nseq('batte'); y=690-1500*(1-u*u); q=max(0,1-a/.5); lueur(C,860,700,700,(60,170,255),.30*u); pose(C,seq('batte',L[int(max(0,a)*13)%len(L)]),905,y+10*q*math.sin(a*50),.94,.10+.05*q*math.sin(a*38),1); return etincelles(C,865,1330,a,60,4,1200)
c.plans.append(par(0,2.98,243.77,716,680,dx=45,derriere=dB,devant=lambda C,t,X:onde(gros(C,t,BT,2.75,'33 OZ',ta=240),865,1330,t-BT,1900,34)))
def dK(C,t,X): a=t-3.24; C=sombre(C,.55,.6); lueur(C,540,520,1100,(40,130,255),1.2*math.exp(-max(0,a)*3)*(a>0)); return etincelles(C,540,560,a,110,6,2300)
c.plans.append(par(2.98,4.0,249.94,640,560,derriere=dK))
c.plans.append(par(4.0,5.26,253.78,716,660,derriere=lambda C,t,X:sombre(C,1-.4*ease((t-4.3)/.2),.6),devant=lambda C,t,X:gros(C,t,4.43,5.22,'#10',ta=270)))
c.plans.append(par(5.26,7.16,1877.60,700,590))
# dernier passage à la batte
BW=(560,60,980,640)
def dW(C,t,X): C=sombre(C,.55,.35,flou=6); k=contour(X.al)*.9; return C*(1-k)+np.float32([.70,.93,1])*k
c.plans.append(Plan(7.16,8.42,[(7.16,idx(1950.6)),(8.42,idx(1951.35))],[(7.16,782,318,590),(8.42,768,300,480)],BW,dW,lambda C,t,X:etiquette(C,t,7.3,8.42,W/2,1560,'FINAL AT-BAT',ta=66),gr=dict(gamma=1.1)))
CT,TE=9.62,10.80; PT=(690,462); BS=(600,250,1010,640)
def vS(C,t,X):
    if X.fi>46952.6: x,y=X.e(*lin([(46952.6,430,430),(46954.5,*PT)],X.fi)); trainee(C,[(x-170,y-20),(x,y)],20,(150,230,255),.7); balle(C,x,y,6.5*X.k,t*20)
    return flouradial(C,*X.e(*PT),.04*ease((t-9.3)/.3))
GS=dict(gamma=1.10,sat=1.12)
c.plans.append(Plan(8.42,CT,[(8.42,46950),(9.1,46952.1),(CT,46954.5)],[(8.42,830,430,500),(CT,790,430,440)],BS,lambda C,t,X:sombre(C,1-.35*ease((t-8.6)/.6),1-.4*ease((t-8.6)/.6)),vS,gr=GS))
c.plans.append(Plan(CT,TE,[(CT,46954.5),(TE,46960)],[(CT,790,430,440),(CT+.1,790,430,415),(TE,770,420,470)],BS,imp_derriere(CT,PT),imp_devant(CT,TE,PT,-60,-760,7,lambda C,t:vitesse(C,t,CT+.16,.98,640,1190,98.4)),gr=GS))
# tout droit dans le ciel
TF=13.70
def vC(C,t,X):
    o=fen(t,TE+.15,TE+2.75,.15,.2)
    if o>0:
        v=150*sortie((t-TE-.1)/2.3); x,y=70,1180; panneau(C,x,y,360,190,o,accent=CYAN); S=txt('HEIGHT - EST.','BebasNeue-Regular.ttf',34,(205,205,205),esp=2); pose(C,S,x+30+S.shape[1]/2-12,y+40,1,0,o); S=txt(f'{v:.0f}','BebasNeue-Regular.ttf',132); pose(C,S,x+30+S.shape[1]/2-12,y+118,1,0,o); S2=txt('FT','BebasNeue-Regular.ttf',52,CYAN); pose(C,S2,x+20+S.shape[1]+S2.shape[1]/2-12,y+142,1,0,o)
    return aberr(C,3)
c.plans.append(Plan(TE,TF,seq3d=('ciel',2,71),devant=vC,gr=dict(sat=1.1,contraste=1.05)))
# retour au vrai match : la balle retombe
CB=15.42; f=lambda t:idx(1963.66)+(t-TF)*(idx(1965.24)-idx(1963.66))/(CB-TF)
GP=[(idx(1963.66),668,215),(idx(1964.8),678,235),(idx(1965.24),655,250)]
def vF(C,t,X):
    if t<CB:
        def p(q): u=cl((q-TF)/(CB-TF)); gx,gy=X.e(*lin(GP,f(q))); return gx-330*(1-u)**1.3,-260+(gy+260)*u**1.5,230*(1-u)**2.2+6*X.k
        T=[p(q)[:2] for q in np.linspace(max(TF,t-.4),t,16)]; x,y,r=p(t); trainee(C,T,max(18,min(90,r)),JAUNE,.9); balle(C,x,y,r,t*22)
    else: x,y=X.e(655,250); etincelles(C,x,y,t-CB,40,3,900)
    return C
c.plans.append(Plan(TF,15.90,[(TF,f(TF)),(CB,idx(1965.24)),(15.90,idx(1965.72))],[(TF,668,300,560),(CB,655,285,470),(15.9,650,285,450)],devant=vF))
RU=[(idx(1966.15),667,390),(idx(1966.6),640,400),(idx(1967),650,385),(idx(1967.4),705,380),(idx(1967.92),730,385)]
def vR(C,t,X): x,y=X.e(*lin(RU,X.fi)); cadre_suivi(C,x,y-70,420,800,fen(t,16.2,18.6)*.9,JAUNE,60,7); return etiquette(C,t,16.35,18.5,W/2,1560,'TAGGING UP',ta=62)
c.plans.append(Plan(15.90,19.46,[(15.9,idx(1966.15)),(19.46,idx(1967.90))],[(15.9,672,372,600),(17.0,648,372,590),(18.4,695,372,580),(19.46,725,372,570)],(420,120,860,680),lambda C,t,X:sombre(C,1-.3*ease((t-16)/.4),.6),vR))
# réaction
c.plans.append(par(19.46,20.58,1984.00,716,690,Q))
def dU(C,t,X):  # la balle monte derrière lui et sort par le haut
    C=sombre(C,1-.5*ease((t-20.7)/.3),.5); u=cl((t-21.1)/1.5)
    if 0<u<1: g=lambda q:(930-760*q,1350-1700*sortie(q)**1.0+0*q); T=[g(q) for q in np.linspace(max(0,u-.5),u,22)]; trainee(C,T,50,JAUNE,1); balle(C,*T[-1],78*(1-.5*u),t*22)
    return C
c.plans.append(par(20.58,23.20,2003.14,716,660,Q,derriere=dU))
c.plans.append(par(23.20,c.dur,2005.92,700,560,Q,derriere=lambda C,t,X:sombre(C,1-.45*ease((t-23.9)/.2),.6),devant=lambda C,t,X:gros(C,t,24.18,c.dur+1,'+1 RUN',ta=225)))
c.coup(BT,1.4,.5); c.coup(3.24,1.1,.35); c.coup(4.45,.8,.3); c.coup(CT,1.7,.6); c.coup(TE,.6,.3); c.coup(24.2,.8,.3)
c.flash+=[(BT,.5,.12,(1,1,1)),(3.24,.5,.14,(.5,.8,1)),(CT,1,.16,(1,1,1)),(TE,.75,.22,(1,1,1)),(TF,.8,.28,(1,.97,.9))]; c.fouet+=[(5.26,160),(7.16,-170),(15.90,170),(19.46,-160)]
c.son('balle_passe',BT-.5,-8); c.son('lourd',BT,3,tot=1); c.son('boom',BT,-2,tot=1); c.son('boom',3.24,-2,tot=1); c.son('boom',4.45,-5,tot=1); c.son('whoosh',5.18,-8); c.son('whoosh',7.06,-6); c.son('slowmo',7.1,-4); c.son('coeur',7.2,-2); c.son('riser',CT-2.42,-6,fo=.03)
c.son('bat_crack',CT,3,tot=1); c.son('boom',CT+.02,1,tot=1); c.son('compteur',CT+.16,-13); c.son('balle_passe',TE-.7,-2); c.son('vol',TE,-4,d=3.,fi=.1,fo=.5); c.son('vol',TF,-9,d=1.6,fi=.1,fo=.1,vit=.8); c.son('gant',CB,2,tot=1); c.son('whoosh',15.82,-7); c.son('foule',16.0,-6,fi=.6,d=3.6,fo=.8); c.son('whoosh',19.38,-8); c.son('balle_passe',21.05,-6); c.son('boom',24.2,-3,tot=1); c.son('foule',23.6,-4,fi=.3,ss=.5,d=1.34,fo=.04)
c.st_y=[(CT,TF,1520)]

for p in c.plans:  # images limites : jamais d'image du plan voisin
    p.bornes={5.26:(0,45060),8.42:(46950,1e9),15.90:(47141,1e9)}.get(p.t0,(0,1e9))
