# Carved floral frame for the invitation card. usage: python frame.py out.png width samples
import bpy, math, random, sys
from mathutils import Vector, Matrix, Euler
import numpy as np
out,W,SMP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
random.seed(7); R=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def mix(a,b,t): t=max(0,min(1,t)); return tuple(x+(y-x)*t for x,y in zip(a,b))
def mat(name,color=None,rough=.5,metal=0,trans=0,sheen=0,bump=0,bscale=40,attr=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    p=next(x for x in n if x.type=='BSDF_PRINCIPLED'); o=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    src=None
    if attr:
        a=n.new('ShaderNodeVertexColor'); a.layer_name='Col'; src=a.outputs[0]; l.new(src,p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value=(*color,1)
    if bump:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=6
        g=n.new('ShaderNodeTexCoord'); l.new(g.outputs['Object'],t.inputs['Vector'])
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.02
        l.new(t.outputs[0],b.inputs['Height']); l.new(b.outputs[0],p.inputs['Normal'])
    if trans:
        tr=n.new('ShaderNodeBsdfTranslucent'); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans
        if src: l.new(src,tr.inputs[0])
        else: tr.inputs[0].default_value=(*color,1)
        l.new(p.outputs[0],mx.inputs[1]); l.new(tr.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    return m
PET=mat('petal',rough=.6,trans=.28,sheen=.25,bump=.12,bscale=22,attr=True)
LEAF=mat('leaf',rough=.42,trans=.12,bump=.25,bscale=14,attr=True)
GOLD=mat('gold',lin('#d2a14a'),.24,1,bump=.15,bscale=18)
WALL=mat('wall',lin('#e9e3db'),.75,bump=.25,bscale=9)
STEM=mat('stem',lin('#5d7355'),.5)
def meshobj(verts,faces,cols,m,sub=1):
    me=bpy.data.meshes.new('m'); me.from_pydata(verts,[],faces)
    if cols:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array([(*c,1) for c in cols],'f').ravel())
    me.polygons.foreach_set('use_smooth',[True]*len(faces)); me.materials.append(m)
    o=bpy.data.objects.new('o',me)
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=sub; s.render_levels=sub
    return o
def petal(L,Wd,p0,p1,rc,r0,curl,ruf,c0,c1,z0=0,nu=12,nv=16):
    V=[];F=[];C=[]; ph=[R(0,6.28) for _ in range(4)]
    for j in range(nv+1):
        v=j/nv; w=Wd*(.16+.84*math.sin(min(1,v*1.18)*math.pi/2)**.85)*(1-.38*max(0,(v-.72)/.28)**2.2)
        for i in range(nu+1):
            u=2*i/nu-1; vv=v*(1-.13*abs(u)**2.4+.035*math.sin(u*4+ph[0])*v)
            r=r0; z=z0; k=14
            for q in range(k):
                t=(q+.5)/k*vv; a=p0+(p1-p0)*min(1,t*1.4)+curl*max(0,(t-.68)/.32)**1.6*(1+.35*abs(u))
                r+=math.sin(a)*L*vv/k; z+=math.cos(a)*L*vv/k
            an=u*w/rc; an=max(-2.6,min(2.6,an))
            lat=rc*math.sin(an); inn=rc*(1-math.cos(an))
            e=ruf*v**3*(math.sin(u*5+ph[1])+.6*math.sin(u*9+ph[2])); 
            V.append((r-inn+e*.6,lat,z+e)); 
            C.append(mix(c0,c1,v**1.3+.05*math.sin(u*14+ph[3])))
    n=nu+1
    for j in range(nv):
        for i in range(nu): F.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
    return V,F,C
_B={}
def ball(x,y,z,rad,m,parent=None,sc_=(1,1,1)):
    if m.name not in _B:
        V=[];F=[];a,b=14,9
        for j in range(b+1):
            for i in range(a): t=math.pi*j/b;f=6.28318*i/a;V.append((math.sin(t)*math.cos(f),math.sin(t)*math.sin(f),math.cos(t)))
        for j in range(b):
            for i in range(a):F.append((j*a+i,j*a+(i+1)%a,(j+1)*a+(i+1)%a,(j+1)*a+i))
        me=bpy.data.meshes.new('b');me.from_pydata(V,[],F);me.polygons.foreach_set('use_smooth',[True]*len(F));me.materials.append(m);_B[m.name]=me
    o=bpy.data.objects.new('b',_B[m.name]);o.location=(x,y,z);o.scale=tuple(rad*q for q in sc_);o.parent=parent;col.objects.link(o);return o
def join(parts,m,sub=1):
    V=[];F=[];C=[]
    for (v,f,c),M in parts:
        b=len(V); V+=[tuple(M@Vector(x)) for x in v]; F+=[tuple(b+i for i in q) for q in f]; C+=c
    return meshobj(V,F,C,m,sub)
PAL={'blush':('#d98a7c','#f8dcd3','#eeb3a6'),'coral':('#b9594a','#efae9f','#d97d6c'),'rosy':('#c97768','#f3c9bd','#e39d8e'),'cream':('#e9c9a8','#fdf5ea','#f6dfc8')}
def rose(pal,n=46,openf=1.):
    a,b,cc=[lin(x) for x in PAL[pal]]; P=[]
    for i in range(n):
        t=i/(n-1); s=t**.85
        c0=mix(a,cc,s); c1=mix(cc,b,s)
        P.append((petal(.62+.55*s, .30+.52*s, math.radians(-2+42*s*openf), math.radians(-12+92*s*openf), .13+.75*s, .015+.10*s, math.radians(8+62*s), .004+.030*s, c0,c1, z0=.22*(1-s)),
          Matrix.Rotation(i*2.39996+R(-.18,.18),4,'Z')@Matrix.Rotation(R(-.05,.05),4,'X')))
    return join(P,PET)
def blossom(pal):
    a,b,cc=[lin(x) for x in PAL[pal]]; P=[]
    for ring,(k,th,L) in enumerate([(5,78,.8),(5,58,.68)]):
        for i in range(k): P.append((petal(L,.42,math.radians(th*.5),math.radians(th),.75,.05,math.radians(22),.03,a,b),Matrix.Rotation((i+ring*.5)*6.2832/k+R(-.1,.1),4,'Z')))
    o=join(P,PET); g=[]
    for i in range(26):
        an=i*2.4; r=.02+.17*math.sqrt(i/26)
        ball(r*math.cos(an),r*math.sin(an),.26-r*.35,.022,GOLD,o)
    return o
def leafmesh(L,Wd,bend,fold,c0,c1,m,tip=1.):
    V=[];F=[];C=[];nu,nv=8,14
    tw=R(-.35,.35)
    for j in range(nv+1):
        v=j/nv; w=Wd*(math.sin(math.pi*v**(.72*tip))**.9 if 0<v<1 else .01); a=bend*v
        y=L*(math.sin(a)/bend if abs(bend)>.01 else v); z=-L*((1-math.cos(a))/bend if abs(bend)>.01 else 0)
        for i in range(nu+1):
            u=2*i/nu-1; x=u*w; zz=z+abs(u)*w*fold+.012*math.sin(v*18)*abs(u)*(w/Wd)
            ca,sa=math.cos(tw*v),math.sin(tw*v)
            V.append((x*ca,y,zz+x*sa)); C.append(mix(c1,c0,min(1,abs(u)*3+.15)))
    n=nu+1
    for j in range(nv):
        for i in range(nu):F.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
    return meshobj(V,F,C,m,1)
GR=[('#24513f','#7fa286'),('#2f6249','#8fb093'),('#5f8468','#b4c9ae'),('#8aa78b','#cfdcc6')]
def curve(pts,rad,m):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=rad; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    for i,p in enumerate(s.points): p.radius=1-.7*i/len(pts)
    c.materials.append(m); o=bpy.data.objects.new('c',c); col.objects.link(o); return o
def spray(x,y,z,ang,length,bendy,kind='leaf',size=.8,tone=None,rise=.25,cam=True):
    n=int(length/.09); a=math.radians(ang); p=Vector((x,y,z)); pts=[p.copy()]; obs=[]
    step=max(2,int(size*(.46 if kind=='euc' else .36)/.09)); side=1
    for i in range(1,n+1):
        a+=math.radians(bendy)/n; p=p+Vector((math.cos(a)*.09,math.sin(a)*.09,rise*.09*math.cos(i/n*2.6))); pts.append(p.copy())
        if (i%step==0 and i>2) or i==n:
            g=random.choice(GR if tone is None else [GR[t] for t in tone]); k=1-.45*i/n
            for sd in ((1,-1) if kind=='euc' else ((side,) if i<n else (0,))):
                if kind=='euc': o=leafmesh(size*.72*k,size*.21*k,R(-.3,.9),R(.05,.2),mix(lin(g[0]),lin(g[1]),.35),lin(g[1]),LEAF,.95)
                elif kind=='gold': o=leafmesh(size*k,size*.2*k,R(-.3,1),R(.2,.5),(1,1,1),(1,1,1),GOLD)
                else: o=leafmesh(size*1.05*k,size*.27*k,R(-.4,1.1),R(.15,.5),lin(g[0]),lin(g[1]),LEAF)
                o.location=p; o.rotation_euler=Euler((R(-.15,.55),R(-.5,.5),a-math.pi/2+sd*R(.55,.95)),'XYZ'); col.objects.link(o); obs.append(o)
            side=-side
    obs.append(curve(pts,.018 if kind!='gold' else .014,GOLD if kind=='gold' else STEM))
    if not cam:
        for o in obs:o.visible_camera=False
def berries(x,y,z,ang,k=7):
    for i in range(k):
        a=math.radians(ang+R(-38,38)); L=R(.6,1.5); e=Vector((x+math.cos(a)*L,y+math.sin(a)*L,z+R(.1,.7)))
        curve([Vector((x,y,z)),(Vector((x,y,z))+e)/2+Vector((0,0,.15)),e],.01,GOLD)
        ball(*e,R(.035,.06),GOLD)
def put(o,x,y,z,s,tx=0,ty=0):
    col.objects.link(o); o.location=(x,y,z); o.scale=(s,)*3; o.rotation_euler=(math.radians(tx),math.radians(ty),0)
    o.rotation_euler=(Euler((math.radians(tx),math.radians(ty),0)).to_matrix()@Matrix.Rotation(R(0,6),3,'Z')).to_euler()

IV=mat('ivory',lin('#f3e8d6'),.42,bump=.12,bscale=16)
def tube(pts,r,m,f=lambda t:1):
    o=curve(pts,r,m)
    for i,p in enumerate(o.data.splines[0].points): p.radius=max(.12,f(i/len(pts)))
    o.data.splines[0].use_smooth=True; return o
def scroll(x,y,ang,L,turn,r=.05,m=None,z=.12,leaves=True):
    """tapering stem that winds into a volute, with acanthus leaves on its back"""
    m=m or IV; a=math.radians(ang); p=Vector((x,y,z)); P=[p.copy()]; n=60; L=L*1.7; s=1 if turn>0 else -1
    for i in range(n):
        t=i/n; a+=math.radians(turn)*(.25+3.4*t**2.4)/n*1.15; p=p+Vector((math.cos(a),math.sin(a),0))*(L/n)*(1-.78*t); p.z=z+.10*math.sin(t*3.1); P.append(p.copy())
        if leaves and i in(9,17,25,33):
            g=leafmesh(.50*(1-.55*t),.15*(1-.5*t),1.0,.35,lin('#e3c68d'),lin('#fbf3e4'),LEAF if False else ACA); g.location=p; g.rotation_euler=(R(.0,.3),0,a-math.pi/2-s*.75); col.objects.link(g)
    tube(P,r,m,lambda t:.55+1.3*math.sin(min(1,t*1.4)*math.pi)**.8*(1-.5*t))
    ball(*P[-1],r*1.55,GOLD)
ACA=mat('aca',rough=.4,bump=.2,bscale=12,attr=True)
PAL.update(rosy=('#b8655e','#ecb3aa','#d38a82'),pink=('#d68a81','#fadcd5','#efb7ad'),blush=('#e6b0a4','#fef1ec','#f8dad2'),cream=('#e8d3ae','#fffcf5','#f9f0de'),butter=('#dcae58','#fdefcc','#f3d596'))
GR[:]=[('#4f7860','#a4c2a5'),('#5f8a6c','#b4cdb0'),('#7d9f7c','#c9dabf'),('#98b492','#dbe6d0')]
def gerbera(pal):
    a,b,cc=[lin(x) for x in PAL[pal]]; P=[]
    for ring,(k,L,t0,t1,wd,z) in enumerate([(22,1.0,64,88,.085,0),(22,.88,54,80,.078,.04),(20,.62,40,70,.06,.07),(26,.36,25,60,.035,.10)]):
        for i in range(k): P.append((petal(L*R(.94,1.04),wd,math.radians(t0),math.radians(t1),.5,.10,math.radians(10),.004,mix(a,cc,.4),b,z0=z,nu=6,nv=10),Matrix.Rotation(i*6.2832/k+ring*.13+R(-.04,.04),4,'Z')))
    o=join(P,PET)
    for i in range(70):
        an=i*2.4; q=.20*math.sqrt(i/70); ball(q*math.cos(an),q*math.sin(an),.20-q*.2,.024,GOLD if i%3 else BUT,o)
    return o
BUT=mat('but',lin('#f0cf8c'),.6)
def bud(pal): return rose(pal,13,.42)
def both(f):
    global SX
    for SX in(1,-1): f()
def X(x):return SX*x*1.09
def A(a):return a if SX==1 else 180-a
def sprig(x,y,ang,L,pal,k=9):
    """hair-thin stem carrying tiny buds"""
    a=math.radians(ang); P=[Vector((x+math.cos(a)*L*t+.12*SX*math.sin(t*3),y+math.sin(a)*L*t,.25+.2*t)) for t in[i/20 for i in range(21)]]; curve(P,.012,STEM)
    m=mat('sp',lin(PAL[pal][2]),.6)
    for i in range(k):
        q=P[6+int(i*14/k)]; e=q+Vector((R(.08,.24)*(1 if i%2 else -1),R(.06,.18),.05)); curve([q,e],.008,STEM); ball(*e,R(.05,.085),m,None,(1,1.25,1))
def side():
    scroll(X(.10),6.95,A(-4),2.0,SX*250,.040); scroll(X(.15),6.95,A(-28),1.7,SX*-260,.034); scroll(X(1.75),6.75,A(-20),2.2,SX*-215,.038); scroll(X(1.7),6.9,A(30),1.2,SX*250,.028,GOLD,.16,False)
    scroll(X(3.25),5.75,A(-50),2.4,SX*225,.038); scroll(X(3.1),5.95,A(-36),1.7,SX*-240,.032)
    scroll(X(4.15),3.7,A(-88),2.6,SX*-215,.038); scroll(X(4.2),3.7,A(-70),1.4,SX*245,.027,GOLD,.16,False); scroll(X(4.2),1.0,A(-92),2.6,SX*220,.038); scroll(X(4.15),-1.4,A(-94),2.5,SX*-215,.036)
    scroll(X(4.05),-3.7,A(-100),2.4,SX*230,.038); scroll(X(.25),-7.45,A(6),2.2,SX*-235,.038); scroll(X(.2),-7.3,A(40),1.3,SX*250,.030,GOLD,.16,False)
    for a in[(4.2,-3.6,.2,86,3.3,-14,'leaf',.36,[0,1]),(4.3,-4.4,.25,101,3.4,-12,'leaf',.38,[1,2]),(3.7,-5.6,.2,74,2.0,24,'leaf',.40,[0,1]),(2.9,-6.6,.2,160,1.7,-20,'leaf',.38,[0,1]),(4.25,-.4,.2,84,2.6,14,'leaf',.32,[1,2]),(4.2,2.4,.2,96,2.0,18,'leaf',.30,[2,3]),(3.9,4.8,.2,118,1.6,20,'leaf',.28,[1,2])]:
        x,y,z,g,L,b,*q=a; spray(X(x),y,z,A(g),L,SX*b,*q)
    sprig(X(4.3),-3.2,A(98),2.4,'pink'); sprig(X(3.5),-5.3,A(66),1.6,'blush'); sprig(X(4.3),.8,A(80),1.9,'butter',7); sprig(X(1.6),-6.9,A(140),1.0,'pink',6)
both(side)
for q in(1,-1):
    for x,y in((1.95,6.80),(3.45,5.85),(4.5,3.7),(4.55,1.0),(4.5,-1.4)):
        ball(q*x,y,.2,.085,GOLD)
for s_,c in((1,('pink','butter','cream','blush','rosy')),(-1,('blush','cream','butter','pink','rosy'))):
    for f,k,x,y,z,sz,tx,ty in[(gerbera,0,3.25,-6.35,.6,.86,-12,8),(gerbera,1,4.35,-5.0,.5,.66,-10,-12),(rose,3,1.95,-7.05,.5,.44,-8,4),(blossom,2,4.62,-3.85,.42,.40,6,-14),(blossom,4,2.35,-5.55,.45,.30,10,10),(blossom,3,1.05,-7.25,.4,.28,0,4),
        (blossom,0,4.75,-2.55,.4,.27,8,-12),(bud,4,4.25,-1.75,.4,.20,30,8),(blossom,1,4.85,-1.0,.4,.25,0,-10),(gerbera,3,4.5,.35,.4,.33,4,-14),(bud,0,4.95,1.35,.4,.18,34,-8),(blossom,2,4.5,2.3,.4,.27,0,-10),(blossom,4,4.75,3.15,.4,.19,8,-8),(gerbera,1,4.25,4.55,.4,.28,10,-10),(blossom,3,3.45,5.55,.35,.24,10,-8),(bud,0,2.5,6.45,.35,.17,20,-6)]:
        put(f(c[k]),s_*x,y,z,sz,tx,s_*ty)
    berries(s_*3.9,-5.2,.35,62 if s_>0 else 118,4)
put(gerbera('cream'),0,-7.15,.5,.42,-10,0); put(blossom('pink'),0,6.9,.42,.34,10,0)
def light(t,loc,rot,e,size=1,c=(1,1,1)):
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=c
    if t=='SUN': l.angle=math.radians(size)
    else: l.size=size
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=rot; col.objects.link(o)
def aim(v): return Vector(v).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.is_shadow_catcher=True
light('SUN',(0,0,20),aim((.30,-.36,-1.0)),1.75,16,(1,.95,.88)); light('AREA',(5,6,16),aim((-.3,-.3,-1)),820,16,(.95,.98,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.98,.95,1); bg.inputs[1].default_value=.72
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); co.location=(0,-.05,30); sc.camera=co; cam.type='ORTHO'; cam.sensor_fit='HORIZONTAL'; cam.ortho_scale=11.7
r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=int(W*1.50); r.film_transparent=True; r.filepath=out; c=sc.cycles; c.samples=SMP; c.use_denoising=True; c.max_bounces=5; sc.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
