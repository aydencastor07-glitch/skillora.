from moteur import *
TOP=carte_tweet('They made a sloth a gourmet flower ramen. The sloth took it personally :1f9a5:','table for one','1f9a5','worst review of all time',(222,240,214),t=48,larg=960)
c=Clip('3_sloth_ramen_review',sy=0,st=54)
c.p(384.62,385.45,(384.62,.62,.45,1.),(385.45,.66,.42,1.3),sub=False)
c.p(361.8,363.2,(.55,.5,1.),(.75,.55,1.25)); c.p(366.66,367.1,(.5,.5,1.)); c.p(367.24,367.98,(.5,.5,1.)); c.p(368.05,368.62,(.45,.5,1.)); c.p(369.2,371.2,(.42,.5,1.),(.45,.55,1.12))
c.p(371.4,374.02,(371.4,.55,.5,1.),(372.4,.55,.5,1.),(372.7,.72,.45,1.3),(374.02,.72,.45,1.35)); c.p(374.2,376.0,(.55,.5,1.)); c.p(376.1,378.3,(376.1,.6,.5,1.),(378.3,.66,.55,1.25))
c.p(378.5,379.52,(.5,.5,1.)); c.p(382.2,384.45,(.5,.5,1.),(.55,.55,1.1)); c.p(384.62,386.8,(.55,.55,1.),(.55,.6,1.15)); c.p(386.92,387.62,(.4,.45,1.)); c.p(387.75,388.5,(.5,.5,1.)); c.p(388.6,389.45,(.55,.5,1.))
c.p(389.62,391.64,(389.62,.5,.55,1.),(391.64,.42,.6,1.3)); c.p(391.74,392.85,(.5,.5,1.),(.62,.5,1.12)); c.p(402.95,403.98,(.55,.45,1.)); c.p(404.08,404.68,(.5,.6,1.05),(.5,.85,1.5))
c.corr={367.14:'Slo.',373.3:None,384.1:None,384.58:None,384.86:None,385.14:None,367.76:None,368.16:None,368.42:None,393.0:None}
R=lambda s,n,a,so='replying': carte_tweet(s,n,a,so,(255,232,200),t=44,larg=960,w=1000)
reps=[(0,c.T(366.67),R('nobody has ever been rejected this slowly :1f480:','the ramen','1f363')),(c.T(366.67),c.T(373.6),R('she is literally climbing TO it. easy win.','team ramen','1f3c6')),(c.T(373.6),c.T(384.63,1),R('NOT THE SWITCH UP :1f62d:','team ramen','1f633')),(c.T(384.63,1),c.T(389.63),R('she did not have to do it like that :1f62d::1f62d:','the ramen','1f363')),(c.T(389.63),c.T(402.96),R('new sloth world record :1f3c3::1f525:','sports commentary','1f3c6')),(c.T(402.96),c.dur+1,R('0 stars. would throw again. :2b50:','the sloth','1f9a5'))]
c.haut=Tweet(TOP,reps); c.sy=c.haut.yv+c.haut.hv-85
Y=c.haut.yv
c.it[-1]['sy']=Y+90
# compteur de vitesse pour rire (marqué EST.)
def vit(C,u,r):
    e=rebond(u/.25)*cl(r/.12); v=.15*ease(u/1.3); S=texte(f'{v:.2f} mph (EST.)',58,NOIR,fond=JAUNE,marge=(28,16)); pose(C,S,300,Y+90,e,-.04)
c.ov.append((c.T(389.75),c.T(391.64),vit))
c.flash=[(c.T(361.81),.3,.1),(c.T(384.63,1),.4,.1)]; c.coups=[(.05,.8),(c.T(373.5),.8),(c.T(385.7,1),1.2),(c.T(387.8),.7),(c.T(404.1),1.)]
c.son('boom',.02,-10); c.son('whoosh',c.T(361.81)-.1,-12); c.son('scratch',c.T(373.35),-13); c.son('riser',c.T(382.2),-14,d=2.3); c.son('boom',c.T(385.6,1),-6); c.son('gant',c.T(386.0,1),-6); c.son('vol',c.T(389.65),-8,d=2.0,fo=.4); c.son('compteur',c.T(389.8),-14,d=1.3); c.son('lourd',c.T(404.08),-8)
