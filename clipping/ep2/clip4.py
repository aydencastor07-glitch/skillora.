from moteur import *
c=Clip('4_10000_dollars',24); c.corr={980.66:'',981.46:'',1000.68:'',1001.22:''}
c.v(970.02,972.58,.08); c.v(972.58,975.28,2.72); c.v(975.28,977.80,5.44); c.v(978.26,979.04,8.02); c.v(979.60,985.70,8.90); c.v(988.08,989.92,15.12); c.v(995.26,997.38,17.10); c.v(999.84,1002.26,21.62); c.dur=24.06
P1=(380,0,860,720); TY=[(0,867,300),(.45,868,298),(1.18,880,292)]
def dA(C,t,X): return C
def vA(C,t,X):
    x,y=X.e(*lin(TY,t)); o=fen(t,.20,1.17,.12,.05); z=1+.5*(1-sortie((t-.2)/.25)); cadre_suivi(C,x,y,330*z,360*z,o,ROUGE,56,7); return etiquette(C,t,.35,1.17,x-60,y+205,'TY JACKSON',accent=ROUGE,ta=54)
c.plans.append(Plan(0,1.23,[(0,23232+1),(1.23,idx(971.20))],[(0,735,350,700),(1.23,790,350,640)],devant=vA))
c.plans.append(Plan(1.23,2.72,[(1.23,idx(971.24)),(2.72,idx(972.66))],suivi(1.23,2.72,idx(971.24),idx(972.66),P1,690,630,350,335,ymax=330),P1,lambda C,t,X:sombre(C,1-.45*ease((t-1.5)/.4),.6)))
c.plans.append(Plan(2.72,5.44,[(2.72,idx(972.58)),(5.44,idx(975.30))],suivi(2.72,5.44,idx(972.58),idx(975.30),(330,0,860,720),700,650,350,345,ymax=330)))
c.plans.append(Plan(5.44,6.95,[(5.44,idx(975.30)),(6.95,idx(976.81))],suivi(5.44,6.95,idx(975.30),idx(976.81),(330,0,860,720),650,570,345,345,ymax=330)))
# l'Iron Lotus, aperçu
def vL(C,t,X): return etiquette(C,t,7.0,8.75,W/2,1560,'THE IRON LOTUS','COACH RAC DOING IT HIMSELF',ta=62)
FIL=(330,60,1000,700); FIL2=(200,60,1000,700)
c.plans.append(Plan(6.95,8.86,[(6.95,idx(1729.95)),(8.86,idx(1730.62))],[(6.95,610,330,520),(8.0,615,350,430),(8.86,625,340,420)],devant=vL))
# 10 000 $
P2=(330,0,800,720)
def dM(C,t,X):
    C=sombre(C,1-.55*ease((t-9.8)/.2),1-.7*ease((t-9.8)/.2)); return pluie(C,t,9.95,99,26,4)
def vM(C,t,X): return pluie(geant(C,t,9.93,11.62,W/2,1592,'$10,000',250,(130,245,140),(50,175,60),op=1),t,10.05,99,5,9,True)
c.plans.append(Plan(8.86,11.5,[(8.86,idx(979.56)),(11.5,idx(982.20))],suivi(8.86,11.5,idx(979.56),idx(982.20),P2,640,718,340,358,ymax=330),P2,dM,vM))
c.plans.append(Plan(11.5,14.05,seq3d=('casier',lambda t:(t-11.5)*FPS*1.08,65),gr=dict(sat=1.12)))
c.plans.append(Plan(14.05,15.1,[(14.05,idx(984.75)),(15.1,idx(985.80))],suivi(14.05,15.1,idx(984.75),idx(985.80),P1,690,630,350,345,ymax=330),P1,lambda C,t,X:pluie(sombre(C,.7,.7),t,13.2,99,22,4),lambda C,t,X:pluie(C,t,13.3,99,5,12,True)))
# trop dangereux
def vD(C,t,X): return alarme(C,t,15.12,17.05,.5)
c.plans.append(Plan(15.1,16.05,[(15.1,idx(988.06)),(16.05,idx(989.01))],[(15.1,480,340,680),(16.05,500,340,640)],devant=vD))
c.plans.append(Plan(16.05,17.08,[(16.05,idx(989.01)),(17.08,idx(990.0))],[(16.05,520,340,560),(17.08,510,330,480)],devant=vD))
# le vrai salto, décomposé
S0=int(idx(1730.05)); SC=41496; SL=[S0+q for q in (3,8,12)]; SL2=[SC+q for q in (1,4,7,10,13)]; TC=18.32; T1,T2=17.08,19.75
def dS(C,t,X):
    C=sombre(C,1-.35*ease((t-17.1)/.3),1-.55*ease((t-17.1)/.3)); return clones(C,X,SL if X.fi<SC else SL2,FIL,.60)
def vS(C,t,X): return etiquette(C,t,17.35,19.6,W/2,1560,"COACH RAC'S IRON LOTUS",ta=58)
c.plans.append(Plan(T1,TC,[(T1,S0),(TC,SC-1)],suivi(T1,TC,S0,SC-1,FIL,500,430,345,360,pas=4),FIL,dS,vS,net=True))
c.plans.append(Plan(TC,T2,[(TC,SC),(T2,SC+15)],suivi(TC,T2,SC,SC+15,FIL,620,560,370,400,pas=3),FIL,dS,vS,net=True)); c.flash.append((TC,.35,.14,(1,1,1)))
R0=int(idx(1731.50)); GF=R0+13
def vR(C,t,X):
    P=X.e(590,140); a=t-20.42
    return C
c.plans.append(Plan(T2,20.75,[(T2,R0+1),(20.75,R0+22)],suivi(T2,20.75,R0+1,R0+22,FIL2,600,600,350,385,pas=3),FIL2,lambda C,t,X:clones(sombre(C,.62,.4),X,[R0+q for q in (2,6,10,14,18)],FIL2,.6),net=True))
c.plans.append(Plan(20.75,21.60,[(20.75,idx(1734.0)),(21.60,idx(1734.85))],[(20.75,640,400,600),(21.6,640,395,560)],gr=dict(expo=.74)))
# la chute : pas de 10 000 $
def dZ(C,t,X): return pluie(sombre(C,.5,.35),t,22.9,99,24,31,monte=True)
def vZ(C,t,X):
    z=t-22.42
    if z<=0 or t>23.75: return C
    q=max(0,t-23.12); dy=2600*q*q; S=txt('$10,000','Anton-Regular.ttf',250,(130,245,140),(50,175,60),ombre=10); pose(C,S,W/2,1592+dy,1+.5*(1-sortie(z/.25)),.6*q,1); w=sortie((t-22.92)/.16)
    if w>0 and dy<600: cv2.line(C,(120,int(1655+dy)),(int(120+840*w),int(1655+dy-130*w)),(.12,.10,1.),30,cv2.LINE_AA)
    return C
c.plans.append(Plan(21.60,c.dur,[(21.60,idx(999.82)),(c.dur,idx(1002.28))],suivi(21.6,c.dur,idx(999.82),idx(1002.28),P1,700,650,350,340,ymax=330),P1,dZ,vZ))
c.coup(1.23,.6,.3); c.coup(9.93,1.2,.45); c.coup(22.95,1.,.35); c.coup(20.2,.8,.3); c.coup(15.12,.5,.3)
c.flash+=[(1.23,.4,.14,(.5,.5,1)),(9.93,.7,.16,(.8,1,.85)),(T2,.7,.18,(1,1,1)),(20.75,.6,.2,(1,1,1))]; c.fouet+=[(2.72,150),(6.95,-170),(8.86,170),(11.5,-180),(14.05,170),(17.08,170),(21.6,-170)]
c.son('compteur',.2,-10,d=.8); c.son('boom',1.23,-3,tot=1); c.son('whoosh',2.62,-9); c.son('riser',4.5,-12,d=2.4,fo=.05); c.son('whoosh',6.85,-5); c.son('slowmo',6.95,-7,d=1.9,fo=.4); c.son('whoosh',8.76,-7); c.son('boom',9.93,0,tot=1); c.son('compteur',9.95,-8); c.son('casier',11.5,1,d=2.9,fo=.5); c.son('whoosh',13.95,-8)
c.son('danger',15.12,-5); c.son('scratch',14.98,-9); c.son('riser',14.9,-9,fo=.05); c.son('slowmo',T1,-2,d=2.9); c.son('coeur',T1,-4); c.son('balle_passe',T2-.5,-6); c.son('gant',20.2,2,tot=1); c.son('foule',20.1,-1,fi=.1,d=2.2,fo=1.); c.son('scratch',21.45,-4); c.son('lourd',22.95,0,tot=1); c.son('balle_passe',23.2,-9)
c.st_y=[(11.5,14.05,1560),(17.08,19.8,1400)]
CLONES=[(SL+SL2,FIL),([R0+q for q in (2,6,10,14,18)],FIL2)]
