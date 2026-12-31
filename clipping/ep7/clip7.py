from moteur import *
c=Clip('7_the_last_two')
B=lambda s,co=BLANC,t=300,a=.1,b=2.,y=1490:devant((a,b,mot(s,540,y,t,co,sombre=0)))
c.p(1359.78,1361.443,(.59,.42,1.),va=1360.30,vb=1361.40)
c.S(1361.443,1370.50,.62,[(1363.2,.57),(1365.07,.55)],(.55,.45,1.15),.49,[(1368.0,.56),(1370.3,.6)])
c.S(1375.62,1380.86,dict(split=(lambda w,h,u:cadre(lire(int((1375.64+u)*FPS)),.66-.36*u/5.2,.36,1.1,w,h),lambda w,h,u:cadre(lire(int((1341.0+u*.8)*FPS)),.5,.45,1.15,w,h))))
c.p(1387.18,1390.848,(1387.4,.54,.42,1.),(1390.8,.46,.42,1.),va=1387.42,devant=B('LAST 2',JAUNE,230,.45,2.9))
c.S(1390.848,1402.36,.5,dict(split=((.3,.42,1.35),(.76,.55,1.25)),devant=devant((1.55,2.5,mot('$0',540,1475,260,ROUGE,sombre=0)))),.43,dict(K=[(.5,.42,1.)],devant=B('DUEL',ROUGE,230,.35,1.4)),dict(K=[(1397.36,.55),(1397.7,.54),(1398.1,.45),(1398.56,.43)],sy=1540),dict(K=[(.6,.42,1.)],devant=B('1 OUT',ROUGE,230,.1,1.4)),.42,.5,.4)
noms(c,{**NOMS,'Splinter':'Split or','Steel':'Steal'})
titre(c,'WHAT HAPPENS TO THE LAST 2? :1f633:',y=1100)
T=c.T
c.son('boom',.02,-10); c.son('whoosh',T(1375.62)-.1,-13); c.son('riser',T(1387.2)-1.2,-14,d=2.6); c.son('impact',T(1387.9),-13,d=.7); c.son('lourd',T(1393.9),-9); c.son('impact',T(1396.33),-11,d=.7); c.son('coeur',T(1396.5),-10,d=2.6); c.son('boom',T(1398.7),-9); c.son('foule',T(1400.0),-19,d=2.3)
c.coups=[(.02,.6),(T(1393.9),.8),(T(1398.7),.8)]; c.flash=[(T(1398.58),.3,.12)]
