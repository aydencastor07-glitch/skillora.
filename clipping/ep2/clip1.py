from moteur import *
c=Clip('1_yankee_stadium',26.9); c.corr={1722.26:'.170'}
c.v(1721.58,1723.22,.12); c.v(1700.40,1703.60,1.92); c.v(1705.16,1708.12,5.22); c.v(1709.16,1712.32,8.42); CT=11.75
c.v(1712.50,1715.34,12.85); c.v(1715.52,1718.68,15.95); c.v(1718.74,1721.56,21.55); c.v(1723.24,1724.86,24.95) ; c.dur=26.62
BO=(520,60,1240,720)
# --- A : armé + .170 géant derrière lui
def dA(C,t,X):
    C=sombre(C,1-.45*ease((t-.7)/.3),1-.6*ease((t-.7)/.3)); x,y=X.e(908,212); return geant(C,t,.80,1.98,x,y,'.170',470,ROUGE,(20,16,150),k=X.k/3.0)
def vA(C,t,X): return etiquette(C,t,.95,1.98,W/2,1560,'BATTING AVERAGE',accent=ROUGE,ta=50)
c.plans.append(Plan(0,1.92,[(0,40738),(1.92,40772)],[(0,905,372,700),(1.92,915,385,620)],BO,dA,vA,gr=dict(gamma=1.22,sat=1.12)))
# --- B : début d'année compliqué, courbe qui s'effondre derrière lui
CB=[.30,.27,.285,.24,.255,.215,.225,.19,.20,.17]
def courbe(C,X,u,col,x0=395,x1=880,y0=95,y1=300,V=CB,ep=20):
    n=len(V); P=[]
    for j in range(int(u*60)+1):
        q=j/60*(n-1); i=min(n-2,int(q)); f=q-i; v=V[i]*(1-f)+V[i+1]*f; P.append(X.e(x0+(x1-x0)*j/60,y1-(v-.16)/.15*(y1-y0)))
    trainee(C,P,ep*3,col,.9)
    if P: lueur(C,*P[-1],120,col,1.0); cv2.circle(C,tuple(int(a) for a in P[-1]),13,(1,1,1),-1,cv2.LINE_AA)
    return C
def grille(C,X,o):
    for y in range(60,330,54): a,b=X.e(300,y),X.e(980,y); cv2.line(C,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),(.55*o+.1,)*3,1,cv2.LINE_AA)
    return C
def dB(C,t,X):
    C=sombre(C,1-.38*ease((t-2.0)/.3),.7); o=fen(t,2.05,4.95,.2,.2); Z=C.copy(); grille(Z,X,.5); courbe(Z,X,sortie((t-2.1)/1.7),ROUGE,X.fi*0+450,775,70,250); return C*(1-o)+Z*o
c.plans.append(Plan(1.92,3.62,[(1.92,idx(1719.1)),(3.62,idx(1720.7))],[(1.92,612,330,560),(3.62,606,310,480)],(250,40,970,720),dB))
c.plans.append(Plan(3.62,5.20,[(3.62,idx(1721.9)),(5.2,idx(1723.4))],[(3.62,612,225,330),(5.2,628,215,300)],(250,40,970,720),lambda C,t,X:sombre(C,.8,.8)))
# --- C : bullet time, projecteur sur lui, coeur qui bat
def dC(C,t,X):
    o=ease((t-5.2)/.5)*(1-ease((t-9.3)/.5)); D=sombre(C,1-.72*o,1-.85*o,flou=9*o+.1); x,y=X.e(905,420); lueur(D,x,y,900,(120,190,255),.34*o*(1+.25*math.sin(max(0,t-5.2)*7.2))); k=contour(X.al)*o; return D*(1-k)+np.float32([.75,.95,1])*k
c.plans.append(Plan(5.20,9.42,[(5.2,40739),(9.42,40762)],[(5.2,940,395,520),(9.42,915,400,640)],BO,dC,gr=dict(gamma=1.22,sat=1.12),roulis=lambda t:.05*math.sin((t-5.2)*.75)))
# --- D : le swing au ralenti jusqu'au contact
BALLE=[(40780.0,480,508),(40781,593,525),(40781.7,712,540),(40782,698,537),(40783,693,488),(40784,656,425),(40785,598,305),(40786,564,258)]
def dD(C,t,X): o=ease((t-10.4)/.9); return sombre(C,1-.35*o,1-.35*o)
def vD(C,t,X):
    if X.fi>40780.05:
        P=[X.e(*lin(BALLE,f)) for f in np.linspace(40780,X.fi,14)]; trainee(C,P,20,(150,230,255),.7); x,y=P[-1]; balle(C,x,y,7*X.k,t*16)
    return flouradial(C,*X.e(720,540),.045*ease((t-11.3)/.45))
c.plans.append(Plan(9.42,CT,[(9.42,40762),(10.5,40773),(11.2,40778.5),(CT,40781.7)],[(9.42,915,400,640),(10.6,900,405,610),(CT,832,440,620)],BO,dD,vD,gr=dict(gamma=1.2,sat=1.12)))
# --- E : BOOM, la balle 3D sort de l'image vers nous
TE=12.95
def dE(C,t,X):
    a=t-CT; C=sombre(C,.45+.2*ease(a/.6),.5); x,y=X.e(712,540); lueur(C,x,y,1000*sortie(a/.18),(90,200,255),1.5*(1-ease(a/.6))); return C
def vE(C,t,X):
    a=t-CT; x0,y0=X.e(712,540); C=onde(C,x0,y0,a); etincelles(C,x0,y0,a,90,3,1900)
    u=cl(a/(TE-CT)); f=u**2.6; x=x0+(540-x0)*f-190*math.sin(math.pi*u)*(1-f*.6); y=y0+(900-y0)*f-560*math.sin(math.pi*min(1,u*1.05))*(1-f*.7); r=7*X.k*(1+.5*u)+1500*u**6.5
    Q=[]
    for q in np.linspace(max(0,u-.34),u,16): g=q**2.6; Q.append((x0+(540-x0)*g-190*math.sin(math.pi*q)*(1-g*.6),y0+(900-y0)*g-560*math.sin(math.pi*min(1,q*1.05))*(1-g*.7)))
    trainee(C,Q,max(20,min(120,r*1.2)),JAUNE,1-f); balle(C,x,y,r,t*30); vitesse(C,t,CT+.20,1.0,640,1090,104.7); return aberr(C,16*(1-cl(a/.35)))
c.plans.append(Plan(CT,TE,[(CT,40781.7),(TE,40786)],[(CT,832,440,620),(CT+.10,832,440,585),(TE,815,425,660)],BO,dE,vE,gr=dict(gamma=1.2,sat=1.12)))
# --- F : vol 3D au-dessus du stade
TF=16.05
def vF(C,t,X):
    C=aberr(C,3); etiquette(C,t,13.5,15.6,W/2,1560,'YANKEE STADIUM',ta=60); return C
c.plans.append(Plan(TE,TF,seq3d=('vol',2,75),devant=vF,gr=dict(sat=1.12,contraste=1.05)))
# --- G : vraie frise du Yankee Stadium, balle 3D qui passe au-dessus
TG=19.12
def pG(u): return (-60+1240*u, 1080-1010*math.sin(math.pi*.60*u+.12)+60*u)
def dG(C,t,X):
    u=(t-TF-.15)/2.2
    if 0<u<1.15:
        P=[pG(q) for q in np.linspace(max(0,u-.45),u,26)]; trainee(C,P,46*(1-.45*u),JAUNE,1); x,y=P[-1]; balle(C,x,y,96*(1-.66*cl(u)),t*24,dx=26,dy=0)
    return C
c.plans.append(Plan(TF,TG,[(TF,idx(1716.36)),(TG,idx(1718.42))],[(TF,560,360,720),(TG,640,350,690)],(200,200,1280,720),dG))
# --- H : vraie fête
c.plans.append(Plan(TG,20.32,[(TG,idx(1705.50)),(20.32,idx(1706.6))],[(TG,650,330,640),(20.32,720,330,600)],gr=dict(gamma=1.45,sat=1.1)))
c.plans.append(Plan(20.32,21.5,[(20.32,idx(1708.68)),(21.5,idx(1709.62))],[(20.32,560,340,680),(21.5,540,340,680)],gr=dict(gamma=1.65,sat=1.1)))
# --- I : tournant de la saison (courbe qui remonte en or)
def dI(C,t,X):
    C=sombre(C,1-.34*ease((t-22.7)/.3),.75); o=fen(t,22.75,25.0,.2,.2); Z=C.copy(); grille(Z,X,.4); courbe(Z,X,sortie((t-22.85)/1.5),OR,420,810,60,260,V=[.2,.18,.17,.175,.2,.19,.225,.24,.27,.31]); return C*(1-o)+Z*o
c.plans.append(Plan(21.5,24.95,[(21.5,idx(1718.69)),(24.95,idx(1722.14))],[(21.5,612,330,560),(24.95,600,300,470)],(250,40,970,720),dI))
c.plans.append(Plan(24.95,c.dur,[(24.95,idx(1723.24)),(c.dur,idx(1724.9))],suivi(24.95,c.dur,idx(1723.24),idx(1724.9),(250,40,970,720),340,300,230,222,ymax=280,pas=4),(250,40,970,720),lambda C,t,X:sombre(C,.82,.85)))
c.coup(CT,1.7,.6); c.coup(TE,.6,.3); c.coup(TG,.5,.3); c.coup(.82,.4,.25)
c.flash+=[(CT,1.,.16,(1,1,1)),(TE,.75,.22,(1,1,1)),(TG,.8,.3,(.75,.92,1)),(20.32,.35,.15,(1,1,1))]; c.fouet+=[(1.92,170),(5.20,-150),(21.5,170)]
c.son('boom',.80,-7,tot=1); c.son('whoosh',1.80,-7); c.son('slowmo',5.05,-6); c.son('coeur',5.7,-3); c.son('coeur',7.5,-2); c.son('riser',CT-2.42,-7,fo=.03); c.son('bat_crack',CT,3,tot=1); c.son('boom',CT+.02,1,tot=1)
c.son('balle_passe',TE-.75,-2); c.son('compteur',CT+.2,-13); c.son('vol',TE-.05,-5,d=3.3,fi=.1,fo=.5); c.son('balle_passe',TF+.55,-6); c.son('foule',TG-.35,0,fi=.25,d=5.2,fo=2.2); c.son('whoosh',21.4,-8); c.son('whoosh',5.1,-8)
c.st_y=[(CT,TE+.05,1480)]
