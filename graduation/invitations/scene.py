# Renders the floral background. usage: python scene.py out.png width samples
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
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.022,location=(r*math.cos(an),r*math.sin(an),.26-r*.35)); s=bpy.context.object; s.data.materials.append(GOLD); s.parent=o; g.append(s)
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
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,radius=R(.055,.1),location=e); s=bpy.context.object; s.data.materials.append(GOLD); bpy.ops.object.shade_smooth()
def put(o,x,y,z,s,tx=0,ty=0):
    col.objects.link(o); o.location=(x,y,z); o.scale=(s,)*3; o.rotation_euler=(math.radians(tx),math.radians(ty),0)
    o.rotation_euler=(Euler((math.radians(tx),math.radians(ty),0)).to_matrix()@Matrix.Rotation(R(0,6),3,'Z')).to_euler()
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(WALL)
_mark=set(col.objects)
def group(cx,cy,s):
    global _mark
    e=bpy.data.objects.new('e',None); col.objects.link(e)
    for o in set(col.objects)-_mark:
        if o.parent is None and o is not e: o.parent=e
    e.scale=(s,)*3; e.location=(cx*(1-s),cy*(1-s),0); _mark=set(col.objects)
_mark=set(col.objects)
DISC=mat('disc',lin('#f0dcd1'),.8,bump=.15,bscale=9)
PAGE=mat('page',lin('#fbf6ec'),.7,trans=.12)
COVER=mat('cover',lin('#2f6249'),.45,bump=.3,bscale=20)
bpy.ops.mesh.primitive_cylinder_add(vertices=256,radius=3.35,depth=.14,location=(0,-4.55,.0)); bpy.context.object.data.materials.append(DISC)
b=bpy.context.object.modifiers.new('b','BEVEL'); b.width=.04; b.segments=4
# open book: curved leaves on both sides of a spine, tipped toward the viewer
def book(cx,cy,cz,tilt,W_=2.75,dep=1.5,n=9):
    M=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(math.radians(tilt),4,'X')
    for sg in (-1,1):
        for k in range(-1,n):
            w=W_*(1.05 if k<0 else 1-.012*k); d0,d1=(-.06,dep+.06) if k<0 else (0,dep)
            pr=[]
            for q in range(41):
                t=q/40; h=max(k,0)/(n-1)
                y=.62*t**1.15+(.10+.52*h)*math.sin(math.pi*min(1,t**.62))*(1-.35*t)+.035*max(k,0)*(1 if t>.02 else 0)*min(1,t*8)*.6
                if k<0:y=.62*t**1.15-.06
                pr.append((sg*w*t,y))
            V=[];F=[]
            for q,(x,y) in enumerate(pr):
                for zz in (d0,d1): V.append(tuple(M@Vector((x,y,zz))))
                if q: a=2*q; F.append((a-2,a-1,a+1,a))
            o=meshobj(V,F,None,COVER if k<0 else PAGE,0); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.05 if k<0 else .014; col.objects.link(o)
            if k in(-1,n-1):
                r_=.022 if k<0 else .013
                path=[M@Vector((x,y+.01,d1)) for x,y in pr]+[M@Vector((pr[-1][0],pr[-1][1]+.01,d0))]
                g=curve(path,r_,GOLD)
                for pt in g.data.splines[0].points: pt.radius=1
book(0,-6.15,.55,42)
# --- flowers rising out of the spine, light and airy
for a in [(-.3,-5.6,.5,128,3.1,24,'leaf',.62,[0,1]),(.3,-5.6,.5,52,3.1,-24,'leaf',.62,[0,1]),(-.5,-5.5,.45,152,3.0,-22,'leaf',.58,[1,2]),(.5,-5.5,.45,28,3.0,22,'leaf',.58,[1,2]),
          (-.2,-5.4,.4,108,3.0,18,'euc',.62,[2,3]),(.25,-5.4,.4,70,3.1,-16,'euc',.62,[2,3]),(-.6,-5.4,.4,166,2.9,-34,'euc',.6,[2,3]),(.6,-5.4,.4,14,2.9,34,'euc',.6,[2,3]),
          (-.3,-5.3,.7,140,2.8,-10,'gold',.4,None),(.3,-5.3,.7,42,2.8,10,'gold',.4,None),(0,-5.0,.5,92,2.5,-12,'gold',.36,None)]: spray(*a)
put(rose('blush',48),.02,-4.75,1.15,.92,6,-3); put(rose('cream',44,.95),-1.28,-4.95,1.0,.72,4,-14); put(rose('rosy',44,.95),1.26,-4.98,1.0,.70,2,14)
put(blossom('blush'),-.80,-3.86,.85,.52,-18,-12); put(blossom('cream'),.86,-3.82,.85,.54,-18,12)
put(rose('rosy',28,.5),-2.12,-4.45,.8,.34,-16,-30); put(rose('blush',28,.5),2.12,-4.42,.8,.36,-16,30); put(rose('cream',26,.45),.05,-3.35,.75,.30,-34,4)
berries(-.5,-4.5,.7,122,5); berries(.5,-4.5,.7,58,5)
group(0,0,.8)
next(o for o in col.objects if o.type=='EMPTY').location=(0,-.79,0)
def light(t,loc,rot,e,size=1,c=(1,1,1)):
    l=bpy.data.lights.new('l',t); l.energy=e; l.color=c
    if t=='SUN': l.angle=math.radians(size)
    else: l.size=size
    o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=rot; col.objects.link(o)
def aim(v): return Vector(v).to_track_quat('-Z','Y').to_euler()
light('SUN',(0,0,20),aim((.55,-.62,-1.0)),1.95,9,(1,.94,.87))
light('AREA',(5,6,16),aim((-.3,-.3,-1)),860,16,(.93,.97,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(1,.97,.94,1); bg.inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); col.objects.link(co); co.location=(0,0,30); sc.camera=co
cam.sensor_fit='VERTICAL'; cam.angle_y=2*math.atan(8/29.3); cam.dof.use_dof=True; cam.dof.focus_distance=28.8; cam.dof.aperture_fstop=.1
r=sc.render; r.engine='CYCLES'; r.resolution_x=W; r.resolution_y=W*16//9; r.filepath=out; r.image_settings.file_format='PNG'
c=sc.cycles; c.samples=SMP; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.use_adaptive_sampling=True
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0
bpy.ops.render.render(write_still=True)
