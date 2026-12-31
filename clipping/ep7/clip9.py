from moteur import *
c=Clip('9_split_or_steal')
z=lambda x:(x,.36,1.3)   # sans le bandeau « Season » de la source
c.S(1310.90,1316.40,[(1310.9,.62),(1312.85,.54)],.46,.52,(.27,.42,1.))
c.p(1326.54,1327.535,z(.55),va=1326.68)
c.S(1327.535,1333.50,(.5,.62,1.2),dict(split=((.49,.7,1.),(.5,.12,1.8))),.6,.3,.27,z(.53),z(.4))
c.S(1336.76,1341.80,.4,.5,.5)
c.S(1448.78,1469.30,dict(K=[(.5,.42,1.)],sy=1410),(.52,.45,1.3),dict(K=[(.45,.42,1.)],sy=1410),z(.46),[(1452.16,.52,.36,1.3),(1453.9,.58,.36,1.3)],.5,.62,[(1455.87,.53),(1456.5,.47),(1457.2,.35),(1458.1,.31)],.5,.5,dict(K=[(.48,.42,1.)],sy=1410),dict(K=[(.55,.42,1.)],sy=1410),.42,.5,.5,.52,dict(K=[(.48,.42,1.)],sy=1410))
c.S(1341.84,1345.26,.5)
noms(c,NOMS); c.corr.update({1450.46:'chose'})
titre(c,'WOULD YOU SPLIT OR STEAL $1,000,000? :1f633:',y=1480,t=58)
T=c.T
def reste(a,d,v0,v1,qui,coul,y=1425):
    """ce qui reste dans la cagnotte, sous le sous-titre, 2,6 s maximum"""
    def f(C,u,r):
        o=cl(u/.1)*cl(r/.12); v=v0+(v1-v0)*ease((u-.25)/.8); v=v1 if u>1.05 else int(v/1000)*1000; k=1+.12*math.exp(-abs(u-1.05)*9)
        pose(C,texte(qui,46,BLANC,larg=1000,ombre=8,contour=4),540,y,1,0,o); pose(C,texte(f'${v:,}',150,coul,'Anton-Regular.ttf',larg=3000,ombre=12),540,y+110,k,0,o)
    c.ov.append((a,a+d,f))
reste(T(1454.14),2.3,1000000,900000,'MONEY LEFT',VERT); reste(T(1458.56),2.4,900000,677000,'MONEY LEFT',JAUNE); reste(T(1462.9),2.35,677000,27000,'MONEY LEFT',ROUGE,1510); reste(T(1466.5),2.7,27000,27000,'FOR 7 PEOPLE',ROUGE,1510)
c.son('boom',.02,-10); c.son('whoosh',T(1326.68)-.1,-12); c.son('billets',T(1328.4),-13,d=1.6); c.son('whoosh',T(1448.8)-.1,-13)
c.son('billets',T(1454.2),-11,d=1.3); c.son('billets',T(1458.6),-10,d=1.6); c.son('billets',T(1462.9),-9,d=1.6); c.son('lourd',T(1463.9),-8); c.son('boom',T(1466.5),-9); c.son('riser',T(1342.4),-15,d=2.8)
c.coups=[(.02,.6),(T(1463.9),.9)]; c.flash=[(T(1326.69),.4,.14),(T(1465.27),.35,.12)]
