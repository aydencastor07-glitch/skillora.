"""Scènes 3D (Blender/Cycles) pour les clips Coach RAC. usage: python3 scenes3d.py <scene> <f0> <f1> [pas]"""
import time; T0=time.time()
import bpy, math, sys, os, random
from mathutils import Vector, Matrix
ICI=os.path.dirname(os.path.abspath(__file__)); OUT=ICI+'/rendu3d'
S=None
def neuf(w,h,samples=24,transp=True,mb=False):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles
    c.samples=samples; c.use_denoising=True; c.max_bounces=6; c.caustics_reflective=False; c.caustics_refractive=False
    c.film_transparent_glass=True; S.render.film_transparent=transp; S.render.resolution_x=w; S.render.resolution_y=h
    S.render.image_settings.file_format='PNG' if transp else 'JPEG'
    if transp: S.render.image_settings.color_mode='RGBA'
    else: S.render.image_settings.quality=95
    S.render.use_motion_blur=mb; S.render.motion_blur_shutter=.5; S.render.use_persistent_data=True
    S.view_settings.view_transform='Standard' if transp else 'AgX'
    if not transp: S.view_settings.look='AgX - High Contrast'; S.view_settings.exposure=-.55
    w_=bpy.data.worlds.new('w'); S.world=w_; w_.use_nodes=True
    S.render.fps=24
def monde(col,f):
    b=S.world.node_tree.nodes.get('Background') or S.world.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=f
    o=S.world.node_tree.nodes.get('World Output') or S.world.node_tree.nodes.new('ShaderNodeOutputWorld')
    S.world.node_tree.links.new(b.outputs[0],o.inputs[0])
def mat(nom,col,rough=.5,metal=0,emi=0,ecol=None,**k):
    m=bpy.data.materials.new(nom); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*col,1); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if emi: p.inputs['Emission Color'].default_value=(*(ecol or col),1); p.inputs['Emission Strength'].default_value=emi
    for a,v in k.items(): p.inputs[a.replace('_',' ')].default_value=v
    return m
def obj(nom,me,m=None,parent=None):
    o=bpy.data.objects.new(nom,me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    if parent: o.parent=parent
    return o
def maille(nom,v,f,m=None,lisse=False,parent=None):
    me=bpy.data.meshes.new(nom); me.from_pydata(v,[],f); me.update()
    if lisse:
        for p in me.polygons: p.use_smooth=True
    return obj(nom,me,m,parent)
def boite(nom,c,d,m,parent=None,biseau=0):
    x,y,z=[a/2 for a in d]
    v=[(sx*x,sy*y,sz*z) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    o=maille(nom,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,parent=parent); o.location=c
    if biseau: b=o.modifiers.new('b','BEVEL'); b.width=biseau; b.segments=3
    return o
def tour(nom,prof,m,n=64,parent=None):  # révolution autour de Z, prof=[(r,z)]
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    return maille(nom,v,f,m,True,parent)
def sphere(nom,c,r,m,parent=None,sc=(1,1,1),n=48):
    prof=[(math.sin(math.pi*i/(n//2))*r,-math.cos(math.pi*i/(n//2))*r) for i in range(n//2+1)]
    o=tour(nom,prof,m,n,parent); o.location=c; o.scale=sc; return o
def lumiere(t,loc,e,taille=1,col=(1,1,1),vers=(0,0,0)):
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=col
    if t=='AREA': l.size=taille
    o=obj('l',l); o.location=loc; o.rotation_euler=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,vers,foc=50):
    c=bpy.data.cameras.new('c'); c.lens=foc; o=obj('cam',c); o.location=loc; vise(o,loc,vers); S.camera=o; c.sensor_fit='VERTICAL'; c.clip_end=2000; return o
def vise(o,loc,vers,roulis=0):
    q=(Vector(vers)-Vector(loc)).to_track_quat('-Z','Y'); m=q.to_matrix()@Matrix.Rotation(roulis,3,'Z')
    o.location=loc; o.rotation_mode='QUATERNION'; o.rotation_quaternion=m.to_quaternion()
def balle(r=1,parent=None):
    vide=bpy.data.objects.new('balle',None); S.collection.objects.link(vide)
    cuir=mat('cuir',(.93,.70,.02),.42,Coat_Weight=.25); nt=cuir.node_tree
    no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=55; bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.10
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],no.inputs['Vector']); nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    s=sphere('s',(0,0,0),r,cuir,vide,n=96)
    fil=mat('fil',(.02,.05,.30),.5); b=.27; a=1-b; g=2*math.sqrt(a*b)
    P=lambda t:Vector((a*math.cos(t)+b*math.cos(3*t),a*math.sin(t)-b*math.sin(3*t),g*math.sin(2*t)))
    def tube(nom,pts,ep,m,cyc=False):
        cu=bpy.data.curves.new(nom,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=ep; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for i,p in enumerate(pts): sp.points[i].co=(*p,1)
        sp.use_cyclic_u=cyc; return obj(nom,cu,m,vide)
    tube('couture',[P(2*math.pi*i/300)*r*1.0 for i in range(300)],.007*r,mat('c2',(.55,.38,.01),.6),True)
    N=108
    for i in range(N):
        t=2*math.pi*i/N; p=P(t); d=(P(t+.01)-p).normalized(); n=p.normalized(); w=n.cross(d)
        for sg in(-1,1):
            q=[(p+w*sg*(.012+.085*k)+d*(.05*k)).normalized()*r*(1.004+.006*math.sin(math.pi*k)) for k in(0,.5,1)]
            tube('pt',q,.0115*r,fil)
    vide.parent=parent; return vide
def texemi(m,fabrique):  # accès aux noeuds
    fabrique(m.node_tree,m.node_tree.nodes['Principled BSDF']); return m

# ---------- STADE ----------
def stade(jour=False):
    A=[math.radians(x) for x in range(-180,181,3)]
    herbe=mat('herbe',(.03,.12,.02),.9)
    def fh(nt,p):
        tc=nt.nodes.new('ShaderNodeTexCoord'); w=nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=.035; w.wave_type='BANDS'; w.bands_direction='DIAGONAL'
        n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.; r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
        e[0].position=.46; e[1].position=.54; k=1.6 if jour else 1; e[0].color=(.020*k,.095*k,.016*k,1); e[1].color=(.045*k,.17*k,.03*k,1)
        mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.45
        nt.links.new(tc.outputs['Object'],w.inputs['Vector']); nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(w.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],mx.inputs[1]); nt.links.new(n.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],p.inputs['Base Color'])
    texemi(herbe,fh)
    maille('sol',[(-260,-160,0),(260,-160,0),(260,300,0),(-260,300,0)],[(0,1,2,3)],herbe)
    terre=mat('terre',(.27,.115,.05),.95); blanc=mat('blanc',(.85,.85,.85),.6)
    def disque(c,r,z,m,n=80): maille('d',[(c[0]+r*math.cos(2*math.pi*i/n),c[1]+r*math.sin(2*math.pi*i/n),z) for i in range(n)],[tuple(range(n))],m)
    disque((0,19),29,.02,terre); d=19.4
    maille('losange',[(0,2,.04),(d-1,d+1,.04),(0,2*d-0,.04),(-d+1,d+1,.04)],[(0,1,2,3)],herbe); disque((0,18.4),2.7,.06,terre); disque((0,0),4,.05,terre)
    for sg in(-1,1):
        maille('ligne',[(0,0,.07),(sg*78,78,.07),(sg*78-.35*sg,78+.35,.07),(-.35*sg,.35,.07)],[(0,1,2,3)],blanc)
        boite('base',(sg*d,d,.1),(1,1,.2),blanc)
        tour('poteau',[(.18,0),(.18,26)],mat('pot',(.9,.75,.02),.5,emi=.35),12).location=(sg*79,79,0)
    boite('b2',(0,2*d,.1),(1,1,.2),blanc)
    # rayon de l'enceinte (home en 0,0 ; centre en +y)
    def R(a):  # a=0 -> +y
        c=math.cos(a); return 60+62*max(0,(c+.25)/1.25)**.8 if c>-.25 else 60-14*min(1,(-c-.25)/.4)
    cy=0
    def anneau(nom,r0,z0,r1,z1,m,ang=A):
        v=[];f=[]
        for a in ang:
            for r,z in((r0,z0),(r1,z1)): q=R(a)+r; v.append((q*math.sin(a),cy+q*math.cos(a),z))
        for i in range(len(ang)-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
        return maille(nom,v,f,m)
    mur=mat('mur',(.012,.035,.075) if not jour else (.02,.09,.06),.6); anneau('mur',0,0,0,3.2,mur); anneau('liseré',-.05,3.0,-.05,3.35,mat('lj',(.95,.75,.05),.5,emi=.25))
    foule=mat('foule',(.05,.05,.06),.95)
    def ff(nt,p):
        tc=nt.nodes.new('ShaderNodeTexCoord'); v=nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.55
        hs=nt.nodes.new('ShaderNodeHueSaturation'); r=nt.nodes.new('ShaderNodeValToRGB'); se=nt.nodes.new('ShaderNodeSeparateColor')
        e=r.color_ramp.elements; r.color_ramp.interpolation='CONSTANT'; e[0].position=0; e[0].color=(.015,.015,.02,1); e[1].position=.22; e[1].color=(.55,.38,.02,1)
        for q,c in((.45,(.05,.06,.12)),(.58,(.42,.36,.32)),(.70,(.70,.48,.03)),(.84,(.30,.04,.03)),(.9,(.22,.16,.12))): x=e.new(q); x.color=(*c,1)
        mt=nt.nodes.new('ShaderNodeMath'); mt.operation='SUBTRACT'; mt.inputs[0].default_value=1.05; ms=nt.nodes.new('ShaderNodeMixRGB'); ms.blend_type='MULTIPLY'; ms.inputs[0].default_value=1
        fl=nt.nodes.new('ShaderNodeMath'); fl.operation='GREATER_THAN'; fl.inputs[1].default_value=.988; fm=nt.nodes.new('ShaderNodeMath'); fm.operation='MULTIPLY'; fm.inputs[1].default_value=9 if not jour else 1
        nt.links.new(tc.outputs['Object'],v.inputs['Vector']); nt.links.new(v.outputs['Color'],se.inputs[0]); nt.links.new(se.outputs[0],r.inputs[0]); nt.links.new(v.outputs['Distance'],mt.inputs[1])
        nt.links.new(r.outputs[0],ms.inputs[1]); nt.links.new(mt.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],p.inputs['Base Color'])
        nt.links.new(se.outputs[1],fl.inputs[0]); nt.links.new(fl.outputs[0],fm.inputs[0]); nt.links.new(fm.outputs[0],p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=(.85,.92,1,1)
    texemi(foule,ff); beton=mat('beton',(.07,.075,.09),.8)
    led=mat('led',(.02,.08,.6),.4,emi=5,ecol=(.05,.22,1)); ledj=mat('ledj',(.9,.6,.02),.4,emi=4,ecol=(1,.62,.05))
    anneau('g1',2.2,3.4,26,14,foule); anneau('f1',26,14,26,18.2,beton); anneau('led1',25.8,15.2,25.8,17.0,led)
    anneau('g2',24,18.2,46,33,foule); anneau('f2',46,33,46,37,beton); anneau('led2',45.8,34.2,45.8,35.7,ledj)
    anneau('g3',43,37,70,58,foule); anneau('fond',70,58,70,74,mat('nuit',(.02,.025,.04),.9)); anneau('toit',70,72,54,75,beton)
    # frise blanche ajourée (clin d'oeil Yankee Stadium)
    fri=mat('frise',(.85,.87,.92),.5,emi=.35); vv=[];fs=[]
    for i in range(0,720):
        a=math.radians(i/2-180); q=R(a)+53.6; h=2.2+2.6*abs(math.sin(i*math.pi/16)); w=.20
        p=Vector((q*math.sin(a),q*math.cos(a),0)); t=Vector((math.cos(a),-math.sin(a),0))*w; k=len(vv)
        vv+=[p-t+Vector((0,0,75)),p+t+Vector((0,0,75)),p+t+Vector((0,0,75-h)),p-t+Vector((0,0,75-h))]; fs.append((k,k+1,k+2,k+3))
    maille('frise',vv,fs,fri); anneau('fr2',53.6,75,53.6,76.4,fri)
    # projecteurs
    spot=mat('spot',(1,1,1),.4,emi=26 if not jour else 14,ecol=(1,.96,.88))
    vv=[];fs=[]
    for a in range(-170,171,9):
        for i in range(6):
            for j in range(2):
                b=math.radians(a+i*.55); q=R(b)+53; z=78+j*1.6; t=Vector((math.cos(b),-math.sin(b),0))*.38; p=Vector((q*math.sin(b),q*math.cos(b),z)); k=len(vv)
                vv+=[p-t,p+t,p+t+Vector((0,0,1.1)),p-t+Vector((0,0,1.1))]; fs.append((k,k+1,k+2,k+3))
    maille('spots',vv,fs,spot)
    monde((.006,.010,.028) if not jour else (.35,.42,.5),1.0 if not jour else .55)
    for x,y in((-120,20),(120,20),(-90,150),(90,150),(0,-80)): lumiere('AREA',(x,y,95),130000 if not jour else 90000,28,(1,.97,.9),(0,55,0))
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,t): return Vector(a).lerp(Vector(b),t)

def sc_balle():  # rotation de balle (boucle 24 images, transparent)
    neuf(640,640,32); monde((.5,.55,.65),.32); b=balle(1); camera((0,-7.6,0),(0,0,0),79)
    lumiere('AREA',(3,-4,5),330,2.5,(1,.97,.9)); lumiere('AREA',(-5,1,1),260,2,(.55,.7,1)); lumiere('AREA',(1,4,3),300,2)
    def f(i): b.rotation_mode='XYZ'; b.rotation_euler=(.5-2*math.pi*i/24,.35,.5)
    return f,24
def sc_vol():  # la caméra suit la balle au-dessus du champ de nuit -> tribunes
    neuf(648,1152,16,False,True); stade(); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide); b=balle(.62,vide); N=76
    lum=lumiere('POINT',(0,0,0),105,1,(1,.95,.85)); cam=camera((0,0,0),(0,1,0),20)
    def P(u): return Vector((-14*u,3+150*u,1.4+92*u-62*u*u))
    def f(i):
        u=.015+.985*(i/(N-1))**1.12; p=P(u); vide.location=p; b.rotation_mode='XYZ'; b.rotation_euler=(-i*.42,.35,.5)
        d=(P(u+.01)-P(u-.01)).normalized(); k=ease(i/22); a=math.pi*(1-k)  # part devant la balle, tourne, finit derrière
        c=Vector((-d.y,d.x,0)).normalized(); dist=4.3-0.5*k; off=(-d*math.cos(a)+c*math.sin(a))*dist+Vector((0,0,.75+.5*math.sin(a)))
        vise(cam,p+off,p+d*(1.2*k+.2)+Vector((0,0,.55*k)),.22*math.sin(a)); cam.data.lens=20+5*ease((i-50)/26); lum.location=p+off*.7+Vector((0,0,1.6))
    return f,N
def sc_ciel():  # balle vers le ciel, vue plongeante, stade qui rétrécit puis suspension
    neuf(648,1152,16,False,True); stade(True); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide); b=balle(.62,vide); N=72
    lum=lumiere('POINT',(0,0,0),130,1); cam=camera((0,0,0),(0,1,0),18)
    def f(i):
        t=i/(N-1); z=2+86*(1-(1-t)**2.3); p=Vector((0,4+38*t,z)); vide.location=p; b.rotation_mode='XYZ'; b.rotation_euler=(-i*.42*(1-.55*t),.35,.5+i*.02)
        dist=4.4-.7*t; o=Vector((.9*math.sin(t*1.5),-1.6+1.0*t,1)).normalized()*dist; vise(cam,p+o,p+Vector((0,.5,-.1)),.5*(t-.5)); lum.location=p+o*.8+Vector((.8,0,1))
    return f,N
def sc_batte():
    neuf(420,1500,32); monde((.5,.55,.65),.35); laque=mat('l',(.006,.006,.008),.16,Coat_Weight=1.0,Coat_Roughness=.04); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide)
    z=lambda x:x*8.5-4.25; prof=[(0,z(0)),(.24,z(0)),(.27,z(.008)),(.25,z(.018)),(.14,z(.03)),(.125,z(.12)),(.13,z(.28)),(.165,z(.42)),(.25,z(.54)),(.345,z(.64)),(.375,z(.71)),(.36,z(.78)),(.32,z(.88)),(.285,z(.96)),(.24,z(.99)),(.12,z(1)),(0,z(.998))]
    P=[]  # lissage
    for i in range(len(prof)-1):
        for k in range(5): t=k/5; P.append((prof[i][0]*(1-t)+prof[i+1][0]*t,prof[i][1]*(1-t)+prof[i+1][1]*t))
    P.append(prof[-1]); tour('b',P,laque,96,vide)
    or_=mat('or',(.95,.62,.05),.25,.8,emi=.15)
    for h,r in((.555,.268),(.565,.276),(.90,.316)): tour('a',[(r+.004,z(h)-.02),(r+.010,z(h)),(r+.004,z(h)+.02)],or_,96,vide)
    def txt(s,h,t,r):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=t; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.004; c.font=bpy.data.fonts.load(ICI+'/../../temu/fonts/Anton-Regular.ttf'); o=obj('t',c,or_,vide); o.rotation_euler=(math.pi/2,-math.pi/2,0); o.location=(0,-r-.012,z(h)); return o
    txt('TORPEDO',.735,.40,.375)
    camera((0,-24,0),(0,0,0),62); lumiere('AREA',(4,-5,3),900,3); lumiere('AREA',(-4,-1,0),900,4,(1,.8,.3)); lumiere('AREA',(3,3,-2),700,4,(.5,.7,1))
    def f(i): vide.rotation_euler=(0,0,.55*math.sin(2*math.pi*i/48))
    return f,48
def rx(col,f0,f1,nom='rx',alpha=.9):  # matière radiographie : bords lumineux
    m=bpy.data.materials.new(nom); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.42
    e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=f0; mr.inputs[4].default_value=f1; t=nt.nodes.new('ShaderNodeBsdfTransparent'); a=nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(lw.outputs['Facing'],mr.inputs[0]); nt.links.new(mr.outputs[0],e.inputs[1]); nt.links.new(e.outputs[0],a.inputs[0]); nt.links.new(t.outputs[0],a.inputs[1]); nt.links.new(a.outputs[0],o.inputs[0]); return m
def sc_poignet():
    neuf(720,1280,20,False); monde((.002,.006,.018),1); S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0; S.cycles.transparent_max_bounces=40
    os_=rx((.45,.78,1),.10,.95); rouge=rx((1,.10,.04),1.2,3.2,'rg'); peau=rx((.06,.22,.5),.0,.30,'peau'); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide)
    def osl(a,b,r0,r1,m=os_,milieu=.62):  # os long entre a et b
        a,b=Vector(a),Vector(b); L=(b-a).length; n=18; prof=[(0,0)]
        for i in range(1,n):
            t=i/n; r=r0*(1-t)+r1*t; ev=abs(2*t-1)**2.6; prof.append((r*(milieu+(1-milieu)*ev)*min(1,math.sin(math.pi*t)*3.2)**.5,t*L))
        prof.append((0,L)); o=tour('os',prof,m,28,vide); o.location=a; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(b-a).to_track_quat('Z','Y'); return o
    def fractu(x0,x1,z0,z1,gap):  # radius cassé en deux + trait
        osl((x0,0,z0),(x0*.7+x1*.3+.0,0,z0+(z1-z0)*.72),.27,.24)
    # avant-bras
    osl((-.42,0,-6.2),(-.50,0,-1.05),.30,.27); r1=osl((.42,0,-6.2),(.50,0,-1.75),.27,.30); r2=osl((.62,.04,-1.62),(.46,0,-.52),.33,.46)
    # carpe
    for x,z,r in((-.55,-.62,.25),(-.12,-.30,.27),(.34,-.12,.30),(-.62,-.18,.22),(-.22,.18,.27),(.18,.32,.25),(.60,.30,.27)): sphere('c',(x,.03,z),r,os_,vide,(1,.75,.92),24)
    # main : métacarpes + phalanges
    D=[(-.62,.35,-.16,(1.25,.80,.52,.42)),(-.25,.45,-.06,(1.42,.98,.66,.46)),(.12,.50,.03,(1.5,1.08,.74,.50)),(.50,.45,.12,(1.42,.96,.62,.46))]
    for x,z,inc,L in D:
        p=Vector((x,0,z)); a=inc
        for k,l in enumerate(L):
            q=p+Vector((math.sin(a)*l,-.03*k*l,math.cos(a)*l)); osl(p,q,.17-.022*k,.18-.028*k,milieu=.55); p=q+Vector((math.sin(a)*.07,0,math.cos(a)*.07)); a*=1.04
    p=Vector((.78,0,.25)); a=.78
    for k,l in enumerate((1.0,.74,.54)): q=p+Vector((math.sin(a)*l,-.12*l,math.cos(a)*l)); osl(p,q,.19-.02*k,.18-.03*k,milieu=.6); p=q+Vector((.05,0,.05)); a-=.16
    # fracture : éclat rouge
    zig=[(.22,-1.62),(.36,-1.74),(.44,-1.60),(.56,-1.76),(.66,-1.62),(.80,-1.74),(.90,-1.64)]; cu=bpy.data.curves.new('z','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.05; sp=cu.splines.new('POLY'); sp.points.add(len(zig)-1)
    for i,(x,z) in enumerate(zig): sp.points[i].co=(x,-.36,z,1)
    zz=obj('z',cu,rouge,vide)
    # peau (enveloppe)
    osl((0,0,-6.6),(.05,0,.2),1.05,.95,peau,.9); sphere('pm',(.0,0,1.05),1.05,peau,vide,(1.0,.5,1.15))
    cam=camera((0,-13,-.6),(0,0,-.3),58); N=60
    def f(i):
        t=i/(N-1); vide.rotation_euler=(.05,0,-.75+1.05*ease(t*1.1)); d=13.5-4.2*ease((i-14)/26); vise(cam,(.25*ease((i-14)/26),-d,-.5-.9*ease((i-14)/26)),(.42*ease((i-14)/26),0,-.3-1.25*ease((i-14)/26)))
        ap=ease((i-22)/5); zz.scale=(1,1,1) if ap>0 else (0,0,0); r1.location=(.42-.10*ap,0,-6.2-.06*ap)
        for n_ in rouge.node_tree.nodes:
            if n_.type=='MAP_RANGE': p_=.6+.4*math.cos((i-22)*.55); n_.inputs[3].default_value=1.2*p_*ap; n_.inputs[4].default_value=3.6*p_*ap
    return f,N
def sc_bouteille():
    neuf(560,1100,24); monde((.45,.55,.75),.5); v=mat('verre',(.92,.98,1),.02,Transmission_Weight=1.0,IOR=1.35); eau=mat('eau',(.10,.55,1),.05,emi=2.2,ecol=(.05,.45,1),Transmission_Weight=.4); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide)
    tour('e',[(0,-1.9),(.74,-1.9),(.80,-1.8),(.80,.45),(.60,.86),(0,.86)],eau,64,vide); tour('v',[(0,-2),(.80,-2),(.88,-1.88),(.86,-1.0),(.83,-.9),(.86,-.8),(.88,.5),(.72,1.0),(.36,1.42),(.32,1.8)],v,64,vide)
    tour('b',[(0,2.12),(.36,2.12),(.38,2.08),(.38,1.78),(.32,1.76)],mat('bc',(.95,.97,1),.35),48,vide)
    et=mat('et',(.98,.98,1),.5); tour('et',[(.892,-.75),(.892,.25)],et,96,vide)
    def txt(s,h,t,m):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=t; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.01; c.font=bpy.data.fonts.load(ICI+'/../../temu/fonts/Anton-Regular.ttf'); o=obj('t',c,m,vide); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.93,h)
    bl=mat('bl',(.02,.16,.65),.4); txt('MAGIC',-.10,.42,bl); txt('WATER',-.50,.42,bl)
    camera((0,-13,.05),(0,0,.05),66); lumiere('AREA',(3,-4,4),260,3); lumiere('AREA',(-4,0,1),600,3,(.4,.7,1)); lumiere('AREA',(0,4,2),600,3,(.5,.8,1))
    def f(i): vide.rotation_euler=(.02,.10*math.sin(2*math.pi*i/36),.30*math.sin(2*math.pi*i/36))
    return f,36
def sc_cafe():
    neuf(760,1000,24); monde((.6,.6,.65),.28); vide=bpy.data.objects.new('v',None); S.collection.objects.link(vide); pap=mat('p',(.90,.88,.84),.65); kraft=mat('k',(.34,.17,.07),.85); noir=mat('n',(.02,.018,.016),.35)
    tour('g',[(0,-1.7),(.82,-1.7),(.84,-1.66),(1.16,1.3)],pap,80,vide); tour('k',[(.905,-1.05),(.925,-1.05),(1.085,.45),(1.068,.45)],kraft,80,vide)
    tour('c',[(1.17,1.22),(1.24,1.25),(1.24,1.36),(1.15,1.42),(1.13,1.66),(1.05,1.70),(1.0,1.60),(0,1.58)],noir,80,vide)
    def txt(s,h,t,r,m):
        c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=t; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.008; c.font=bpy.data.fonts.load(ICI+'/../../temu/fonts/Anton-Regular.ttf'); o=obj('t',c,m,vide); o.rotation_euler=(math.pi/2+.107,0,0); o.location=(0,-r,h)
    bt=mat('bt',(.95,.92,.85),.6); txt('HOTEL',.02,.50,1.06,bt); txt('COFFEE',-.52,.46,1.0,bt)
    camera((0,-12,2.2),(0,0,-.02),70); lumiere('AREA',(3,-4,5),330,3,(1,.93,.82)); lumiere('AREA',(-4,-1,2),190,3,(.7,.8,1)); lumiere('AREA',(0,4,3),500,3)
    def f(i): vide.rotation_euler=(0,0,.32*math.sin(2*math.pi*i/36))
    return f,36
def billet_mat():
    p=OUT+'/billet.png'
    m=mat('bi',(1,1,1),.75); im=bpy.data.images.load(p); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def dessin_billet():
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(1200,510),(196,214,186)); d=ImageDraw.Draw(im); v=(38,84,52)
    F=lambda s:ImageFont.truetype(ICI+'/../../temu/fonts/PlayfairDisplay-Italic.ttf',s); G=lambda s:ImageFont.truetype(ICI+'/../../temu/fonts/ArchivoBlack-Regular.ttf',s)
    for i in range(0,1200,9): d.line([(i,0),(i-260,510)],fill=(182,203,172),width=2)
    d.rectangle((16,16,1183,493),outline=v,width=8); d.rectangle((34,34,1165,475),outline=v,width=3); d.ellipse((445,60,755,450),fill=(170,192,160),outline=v,width=6)
    d.text((600,255),'RAC',font=G(120),fill=v,anchor='mm')
    for x,y in((130,100),(1070,100),(130,410),(1070,410)): d.text((x,y),'100',font=G(82),fill=v,anchor='mm')
    d.text((262,255),'Bonus',font=F(80),fill=v,anchor='mm'); d.text((930,255),'Bucks',font=F(80),fill=v,anchor='mm'); im.save(OUT+'/billet.png')
def rect_uv(nom,w,h,m,parent=None,courbe=0,nx=16):
    v=[];f=[]
    for i in range(nx+1):
        x=(i/nx-.5)*w
        for y in(-h/2,h/2): v.append((x,y,courbe*math.sin(i/nx*2*math.pi)))
    for i in range(nx): f.append((2*i,2*i+2,2*i+3,2*i+1))
    o=maille(nom,v,f,m,True,parent); uv=o.data.uv_layers.new()
    for l in o.data.loops: a=o.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(a.x/w+.5,a.y/h+.5)
    return o
def sc_billet():
    dessin_billet(); neuf(420,420,20); monde((.8,.85,.9),.9); o=rect_uv('b',2.35,1,billet_mat(),None,.13); camera((0,-9,0),(0,0,0),95); lumiere('AREA',(2,-4,5),500,3)
    def f(i): a=2*math.pi*i/32; o.rotation_euler=(a,.5*math.sin(a),.6*math.sin(a+1))
    return f,32
def sc_casier():
    if not os.path.exists(OUT+'/billet.png'): dessin_billet()
    neuf(648,1152,20,False,True); monde((.02,.022,.03),.5); m=mat('metal',(.02,.05,.16),.38,.55); mi=mat('int',(.05,.055,.07),.6,.3); L=[]
    for k in(-1,0,1):
        x=k*2.05
        boite('fd',(x,1.0,0),(2,.06,5.4),mi); boite('g',(x-.98,.5,0),(.05,1,5.4),m); boite('d',(x+.98,.5,0),(.05,1,5.4),m); boite('h',(x,.5,2.7),(2,1,.06),m); boite('b',(x,.5,-2.7),(2,1,.06),m); boite('et',(x,.5,1.55),(1.94,1,.05),m)
        ch=bpy.data.objects.new('ch',None); S.collection.objects.link(ch); ch.location=(x-.97,-.02,0); p=boite('po',(.97,0,0),(1.92,.07,5.36),m,ch,.02); L.append(ch)
        for j in range(5): boite('ou',(.97,-.045,2.1-j*.14),(1.0,.02,.05),mat('o',(.004,.006,.012),.8),ch)
        boite('poi',(1.72,-.09,0),(.09,.12,.5),mat('po',(.7,.7,.72),.25,1),ch,.02); boite('pl',(.97,-.05,1.15),(.7,.02,.34),mat('pl',(.95,.68,.03),.4,emi=.1),ch)
    # liasses
    bm=billet_mat(); bande=mat('bd',(.93,.90,.78),.6); tr=mat('tr',(.55,.63,.50),.8); random.seed(4)
    def liasse(x,y,z,r=0):
        v=bpy.data.objects.new('li',None); S.collection.objects.link(v); v.location=(x,y,z); v.rotation_euler=(0,0,r); boite('t',(0,0,0),(.86,.40,.13),tr,v,.01); o=rect_uv('d',.86,.40,bm,v); o.location=(0,0,.068); boite('bd',(0,0,0),(.16,.408,.142),bande,v)
        o2=rect_uv('d2',.86,.13,bm,v); o2.rotation_euler=(math.pi/2,0,0); o2.location=(0,-.2015,0); boite('bd',(0,0,0),(.16,.412,.142),bande,v)
    for et in range(9):
        for c in(-.46,.46):
            for y in(.30,.72):
                if et==8 and (c>0 or y<.5): continue
                liasse(c+random.uniform(-.02,.02),y+random.uniform(-.03,.03),-2.6+et*.148,random.uniform(-.06,.06))
    for a in range(3): liasse(-.05+random.uniform(-.1,.1),.5,1.66+a*.148,random.uniform(-.25,.25))
    bois=mat('sol',(.05,.05,.06),.25); maille('sol',[(-8,-9,-2.75),(8,-9,-2.75),(8,2,-2.75),(-8,2,-2.75)],[(0,1,2,3)],bois); boite('murh',(0,1.2,4),(16,.1,3),mat('mh',(.03,.035,.05),.8))
    lumiere('AREA',(0,-5,6),420,3,(.75,.85,1),(0,0,-.5)); inter=lumiere('AREA',(0,.45,1.45),0,.9,(1,.85,.45),(0,.5,-2)); lumiere('AREA',(-5,-4,2),160,2,(1,.6,.2)); haut=lumiere('AREA',(0,-1.9,-1.0),0,1.2,(1,.86,.5),(0,.6,-1.9))
    # billets qui jaillissent
    Bl=[]
    for k in range(26):
        o=rect_uv('bv',.86,.37,bm,None,.06); Bl.append((o,random.uniform(-1.4,1.4),random.uniform(2.2,5.2),random.uniform(1.2,3.6),[random.uniform(-6,6) for _ in range(3)],random.uniform(0,.35)))
    cam=camera((0,-9,0),(0,0,0),40); N=66
    def f(i):
        t=i/24; k=ease((i-9)/13); L[1].rotation_euler=(0,0,-2.0*k); inter.data.energy=110*k; haut.data.energy=45*k
        d=9.6-4.6*ease(i/50); vise(cam,(.9*(1-ease(i/45)),-d,.35-1.0*ease(i/50)),(0,.3,-.2-1.1*ease(i/50)),.03*math.sin(t*2))
        for o,vx,vz,vy,w,dl in Bl:
            s=t-.68-dl
            if s<0: o.location=(0,.6,-9); continue
            o.location=(vx*s,.4-vy*s,-1.6+vz*s-2.1*s*s); o.rotation_euler=tuple(a*s for a in w)
    return f,N
if __name__=='__main__':
    nom=sys.argv[1]; f,N=globals()['sc_'+nom](); d=OUT+'/'+nom; os.makedirs(d,exist_ok=True); a=int(sys.argv[2]); b=min(int(sys.argv[3]),N); p=int(sys.argv[4]) if len(sys.argv)>4 else 1
    if S.render.use_motion_blur:  # images-clés pour le flou de mouvement
        for i in range(a-1,b+1):
            f(max(0,min(N-1,i)) if False else i if 0<=i<N else max(0,min(N-1,i)))
            for o in S.objects:
                if o.type in('EMPTY','CAMERA','LIGHT') or o.name.startswith('bv'):
                    o.keyframe_insert('location',frame=i+1); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=i+1)
                    if o.type=='CAMERA': o.data.keyframe_insert('lens',frame=i+1)
                    if o.type=='LIGHT': o.data.keyframe_insert('energy',frame=i+1)
    for i in range(a,b,p):
        ext='png' if S.render.image_settings.file_format=='PNG' else 'jpg'; ch=f'{d}/{i:03d}.{ext}'
        if os.path.exists(ch) and '--force' not in sys.argv: continue
        S.frame_set(i+1); f(i) if not S.render.use_motion_blur else None; S.render.filepath=ch; bpy.ops.render.render(write_still=True)
        print('IMG',nom,i,round(time.time()-T0,1),flush=True)
    print('OK',nom,N)
