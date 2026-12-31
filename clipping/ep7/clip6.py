from moteur import *
c=Clip('6_one_wins_5_million')
c.p(1151.28,1153.444,(1151.6,.45,.42,1.),(1153.4,.50,.42,1.),va=1151.60,vb=1153.40)
c.S(1153.444,1167.28,.52,.80,.55,.42,.5,.37,dict(K=[(1162.2,.56),(1164.5,.55)],devant=ensemble(arriere((.7,2.4,pluie(24,3))),devant((1.0,2.4,mot('$5,000,000',540,1475,190,VERT,sombre=0))))),.52,.6)
c.S(1238.86,1243.14,.22,.27,.5,.5,.42)
c.S(1250.50,1256.12,.74,[(1251.13,.48),(1251.9,.5),(1253.0,.6)],.5,.42,dict(K=[(.5,.42,1.)],devant=arriere((0,1.2,pluie(40,5,depart=.6)))),dict(K=[(.44,.42,1.)],devant=arriere((0,1.2,pluie(40,7,depart=.9)))))
noms(c,NOMS); c.corr.update({1151.62:'You are'})
titre(c,'1 OF THESE 10 WINS $5,000,000… WHO? :1f633:',y=1100,t=58)
T=c.T
c.son('boom',.02,-10); c.son('billets',T(1163.2),-11,d=1.6); c.son('whoosh',T(1238.9)-.1,-12); c.son('riser',T(1252.4),-14,d=3); c.son('billets',T(1254.7),-10,d=1.7)
c.flash=[(T(1238.87),.5,.14)]; c.coups=[(.02,.6)]
