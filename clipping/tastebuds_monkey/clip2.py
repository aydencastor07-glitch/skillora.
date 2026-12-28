from moteur import *
TOP=carte_tweet("That one friend who says “don't worry, I'll be there for support” :1f64f:",'every group chat','1f6a9','always the loudest one',(255,214,214),t=48,larg=960)
c=Clip('2_here_for_support',sy=0,st=54)
c.p(842.95,843.55,(.38,.5,1.),(.38,.55,1.3),son=835.18,sub=False)
c.p(821.78,825.45,(821.78,.62,.5,1.),(824.3,.60,.5,1.02),(825.0,.70,.42,1.3),(825.45,.70,.42,1.32))
c.p(826.38,827.02,(.42,.45,1.)); c.p(827.06,827.68,(.45,.5,1.)); c.p(827.75,828.4,(.4,.5,1.)); c.p(828.98,829.72,(.4,.5,1.)); c.p(829.8,830.7,(.5,.5,1.)); c.p(831.2,832.62,(.5,.5,1.),(.5,.5,1.12))
c.p(832.75,834.15,(.5,.6,1.)); c.p(834.45,835.12,(.35,.5,1.0),(.38,.55,1.2),va=834.74); c.p(835.2,836.85,(.4,.5,1.))
c.p(836.9,841.12,(836.9,.45,.5,1.),(837.5,.35,.5,1.0),(838.0,.42,.55,1.12),(838.6,.45,.62,1.35),(839.3,.52,.5,1.12),(839.8,.5,.5,1.),(841.12,.55,.5,1.05))
c.p(843.7,845.74,(.45,.45,1.),(.45,.45,1.1),vb=845.5); c.p(846.18,847.1,(.62,.45,1.0),(.62,.45,1.15)); c.p(847.2,848.2,(.55,.45,1.))
c.p(848.28,849.5,(.5,.5,1.),(.52,.45,1.12)); c.p(849.6,851.12,(.45,.5,1.),(.45,.55,1.15)); c.p(851.2,852.1,(.4,.45,1.05),(.38,.4,1.35))
c.corr={848.16:None,840.3:None,835.2:None}
c.corr.update({847.9:'gator.'})
R=lambda s,n,a,so='replying': carte_tweet(s,n,a,so,(214,232,255),t=44,larg=960,w=1000)
reps=[(.0,c.T(826.38),R('he sounds SO calm right now :1f440:','foreshadowing','1f633')),(c.T(826.38),c.T(836.9),R('hot dog vs. whole fish. gator decides. :1f32d::1f41f:','the referee','1f40a')),(c.T(837.6),c.T(846.18),R('the support has LEFT the building :1f3c3::1f480:','the gator','1f40a')),(c.T(846.18),c.T(851.2),R('“a little excited” :1f62d::1f62d:','the whole backyard','1f602')),(c.T(851.2),c.dur+1,R('respectfully… that was a LOT of support :1f602:','the whole backyard','1f602'))]
c.haut=Tweet(TOP,reps); c.sy=c.haut.yv+c.haut.hv-85
Y=c.haut.yv; HV=c.haut.hv
# jauge de cri branchée sur le vrai son
def jauge(C,u,r):
    e=rebond(u/.2)*cl(r/.12); ts=836.95+u; v=cl((enveloppe()[int(ts*30)-2:int(ts*30)+2].mean()+30)/17); x,y0,y1=960,Y+120,Y+560; k=int(26*e)
    if k<2: return
    cv2.rectangle(C,(x-k,y0-8),(x+k,y1+8),(255,255,255),-1); cv2.rectangle(C,(x-k+8,y0),(x+k-8,y1),(40,40,46),-1); y=int(y1-(y1-y0)*v); g=(int(60-20*v),int(200*(1-v)+50),int(90+165*v)); cv2.rectangle(C,(x-k+8,y),(x+k-8,y1),g,-1); pose(C,emoji('1f4e2',90),x,y0-56,e*(1+.25*v),.2*math.sin(u*40)*v); pose(C,texte('SCREAM',26,NOIR,fond=BLANC,marge=(12,8),rayon=12),x-18,y1+44,e)
c.ov.append((c.T(837.4),c.T(841.05),jauge))
# étiquette qui suit la personne qui s'enfuit
def etiq(C,u,r):
    ts=837.45+u; q=interp([(837.45,.23,.05),(837.75,.34,.02),(838.0,.53,.06),(838.25,.55,.27),(838.5,.53,.42),(838.75,.60,.32),(839.0,.66,.18),(839.2,.64,.06)],ts); K=interp(c.item(c.haut and int((c.T(ts))*FPS))['K'],ts); k=max(HV/720,1040/1280)*K[2]; vw,vh=1040/k,HV/k; x0=cl(K[0]*1280,vw/2,1280-vw/2)-vw/2; y0=cl(K[1]*720,vh/2,720-vh/2)-vh/2
    x=20+(q[0]*1280-x0)*k; y=Y+(q[1]*720-y0)*k-60; pose(C,texte('“SUPPORT”',46,BLANC,fond=ROUGE,marge=(22,12),rayon=16),cl(x,220,820),max(Y+50,y),rebond(u/.2),-.05)
c.ov.append((c.T(837.45),c.T(839.2),etiq))
c.flash=[(c.T(821.79),.5,.12),(c.T(834.46),.6,.12)]; c.coups=[(0.02,1.),(c.T(834.7),1.2),(c.T(837.5),.7),(c.T(838.3),1.),(c.T(846.2),.6),(c.T(849.65),.8),(c.T(851.25),.5)]
c.son('boom',.02,-9); c.son('whoosh',c.T(821.79)-.1,-12); c.son('riser',c.T(832.2),-13,d=2.3); c.son('boom',c.T(834.6),-7); c.son('whoosh',c.T(837.45),-9); c.son('whoosh',c.T(839.2),-11); c.son('scratch',c.T(846.18),-15); c.son('whoosh',c.T(849.6)-.1,-10); c.son('lourd',c.T(851.2),-9)
