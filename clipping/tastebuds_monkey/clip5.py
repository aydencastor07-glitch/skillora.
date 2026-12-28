from moteur import *
c=Clip('5_worst_customers_ranked',sy=1360)
c.p(767.5,768.15,(.62,.5,1.),sub=False); c.p(433.3,433.95,(.68,.45,1.),sub=False); c.p(158.35,159.05,(158.35,.55,.5,1.),(159.05,.62,.5,1.),sub=False); N0=c.dur
r5=c.dur; c.p(76.84,78.95,(.32,.5,1.)); c.p(79.02,79.95,(79.02,.45,.5,1.),(79.95,.6,.55,1.05)); c.p(82.05,82.7,(.5,.35,1.),(.5,.3,1.25),r90=1); c.p(84.05,85.4,(84.05,.45,.55,1.),(85.4,.6,.45,1.)); c.p(89.77,91.06,(.38,.45,1.)); c.p(91.24,91.95,(.5,.5,1.)); c.p(92.15,92.95,(.5,.5,1.))
r4=c.dur; c.p(432.95,434.3,(.70,.45,1.)); c.p(437.9,440.0,(437.9,.62,.45,1.),(440.0,.64,.42,1.5))
r3=c.dur; c.p(383.08,384.45,(.55,.5,1.)); c.p(384.62,386.8,(.62,.55,1.)); c.p(386.92,387.62,(.32,.4,1.)); c.p(387.75,388.5,(.68,.55,1.)); c.p(388.6,389.64,(.55,.45,1.))
r2=c.dur; c.p(764.74,766.2,(.72,.5,1.)); c.p(766.34,767.38,(.55,.42,1.),(.55,.4,1.3)); c.p(767.5,768.84,(.62,.5,1.)); c.p(769.55,772.0,(.42,.6,1.),(.45,.6,1.1)); c.p(777.0,777.88,(.66,.45,1.)); c.p(777.96,779.1,(777.96,.62,.5,1.),(779.1,.62,.5,1.1)); c.p(779.24,779.9,(.4,.6,1.),sub=False)
r1=c.dur; c.p(161.05,163.6,(161.05,.66,.55,1.),(162.6,.66,.55,1.),(163.6,.58,.75,1.35)); c.p(163.72,165.9,(.42,.45,1.)); c.p(166.02,168.98,(166.02,.45,.45,1.),(168.98,.42,.45,1.12)); c.p(169.14,170.45,(.62,.5,1.),(.62,.5,1.12))
c.corr={79.0:None}; c.sauf=[(384.0,385.3),(79.3,79.4)]
RR=[(5,r5,r4,'Eleanor','sniffed it. walked away.','1f9a8'),(4,r4,r3,'Lexi','climbed the staff','1f412'),(3,r3,r2,'Slo','threw the bowl on the floor','1f9a5'),(2,r2,r1,'Cookie','ate TWO tables’ food','1f37d'),(1,r1,c.dur+1,'Bodhi','…you’ll see :1f633:','1f998')]
import os.path
RR[3]=(2,r2,r1,'Cookie','stood on the table & ate BOTH plates','1f37d')
def titre(C,u,r):
    pose(C,texte('RANKING THE',74,BLANC,'Anton-Regular.ttf',contour=8,ombre=8),540,1440,1); pose(C,texte('WORST CUSTOMERS',122,JAUNE,'Anton-Regular.ttf',contour=10,ombre=10),540,1560,1+.03*math.sin(u*9),-.02)
c.ov.append((0,N0,titre))
def rang(k,nom,des,em):
    def f(C,u,r):
        o=cl(r/.12); q=ease((u-.55)/.25)  # le numéro arrive en grand puis se range dans la carte
        S=texte(f'#{k}',430,JAUNE if k>1 else ROUGE,'Anton-Regular.ttf',contour=14,ombre=16)
        if u<2.95:
            e=rebond((u-.6)/.25)
            if u>.6: pose(C,texte(f'{nom} :{em}:\\n{des}' if False else f'{nom} — {des}',44,NOIR,fond=BLANC,larg=600,marge=(34,22)),620,1190,e,0,o)
            z=1.0+(.42-1.0)*q; y=760+(1190-760)*q; x=540+(170-540)*q; pose(C,S,x,y,z*(2.2-1.2*sortie_(u/.16)),-.05,cl(u/.05)*o)
    return f
sortie_=lambda x:1-(1-cl(x))**3
for k,a,b,nom,des,em in RR:
    c.ov.append((a,min(a+3.0,b),rang(k,nom,des,em))); c.flash.append((a,.3,.1)); c.coups.append((a+.02,1.)); c.son('boom',a,-6); c.son('whoosh',max(0,a-.12),-9); c.son('whoosh',a+.5,-14)
c.coups+=[(c.T(385.7),1.),(c.T(766.4),.7),(c.T(169.2),.6)]; c.son('gant',c.T(386.0),-6); c.son('lourd',c.T(766.35),-10); c.son('scratch',c.T(163.72),-14); c.son('lourd',c.T(777.0),-10)
c.bulle(c.T(162.2),c.T(163.6),texte('excuse me?? :1f480:',62,NOIR,fond=BLANC),540,330,.04)
