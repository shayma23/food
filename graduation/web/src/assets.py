# python assets.py kind out.png   kinds: pink blush white gold | lamp | back front
import bpy,sys,math,random
from mathutils import Vector,Matrix,Euler
kind,out=sys.argv[1:3]; random.seed(hash(kind)%7 if 0 else len(kind)*3+ord(kind[0])); R=random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
mix=lambda a,b,t:tuple(x+(y-x)*max(0,min(1,t)) for x,y in zip(a,b))
def mat(c=None,rough=.5,metal=0,trans=0,emit=0,attr=False,bump=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree.nodes;l=m.node_tree.links; p=next(x for x in n if x.type=='BSDF_PRINCIPLED'); o=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal; a=None
    if attr: a=n.new('ShaderNodeVertexColor');a.layer_name='Col';l.new(a.outputs[0],p.inputs['Base Color'])
    else:p.inputs['Base Color'].default_value=(*c,1)
    if emit: p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
    if bump:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=30;b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=bump;b.inputs['Distance'].default_value=.01;l.new(t.outputs[0],b.inputs['Height']);l.new(b.outputs[0],p.inputs['Normal'])
    if trans:
        t=n.new('ShaderNodeBsdfTranslucent');x=n.new('ShaderNodeMixShader');x.inputs[0].default_value=trans;l.new(a.outputs[0],t.inputs[0]) if a else None;l.new(p.outputs[0],x.inputs[1]);l.new(t.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0])
    return m
def mesh(V,F,C,m,sub=0,smooth=True):
    me=bpy.data.meshes.new('m');me.from_pydata(V,[],F);me.polygons.foreach_set('use_smooth',[smooth]*len(F));me.materials.append(m)
    if C:
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT')
        for i,c in enumerate(C):a.data[i].color=(*c,1)
    o=bpy.data.objects.new('o',me);col.objects.link(o)
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def curve(P,r,m,taper=None,cyc=False):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;s=c.splines.new('POLY');s.points.add(len(P)-1);s.use_cyclic_u=cyc
    for i,(a,b) in enumerate(zip(s.points,P)):a.co=(*b,1);a.radius=taper(i/len(P)) if taper else 1
    c.materials.append(m);s.use_smooth=True;o=bpy.data.objects.new('c',c);col.objects.link(o);return o
GOLD=mat(lin('#d6a548'),.25,1)
def light(loc,e,s,c=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
def render(w,h,scale,cx=0,cy=0,spp=40):
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.sensor_fit='HORIZONTAL';c.ortho_scale=scale;o=bpy.data.objects.new('c',c);o.location=(cx,cy,30);col.objects.link(o);sc.camera=o
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;b=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND');b.inputs[0].default_value=(1,.98,.95,1);b.inputs[1].default_value=.55
    r=sc.render;r.engine='CYCLES';r.resolution_x=w;r.resolution_y=h;r.film_transparent=True;r.filepath=out;sc.cycles.samples=spp;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';bpy.ops.render.render(write_still=True)
if kind in('pink','blush','white','gold'):
    base,tip,mid=[lin(x) for x in {'pink':('#cf7a72','#f5bfb6','#e69a90'),'blush':('#e2a598','#fdebe5','#f5cfc5'),'white':('#ecdfc6','#fffdf8','#faf4e8'),'gold':('#d3a04a','#fae3b0','#efca82')}[kind]]
    PM=mat(rough=.6,trans=.38,attr=True); V=[];F=[];C=[]
    for ring,(n,L,z,lift,w) in enumerate([(26,1.0,0,.10,.088),(26,.92,.05,.22,.082),(24,.70,.10,.36,.066),(34,.42,.15,.46,.034),(36,.33,.18,.62,.026)]):
        for k in range(n):
            a=k*6.28318/n+ring*.11+R(-.035,.035); l=L*R(.93,1.04); lf=lift+R(-.05,.07); tw=R(-.25,.25); b=len(V); nu,nv=8,18; sh=R(-.12,.1)
            for j in range(nv+1):
                v=j/nv; ww=w*(.42+.58*math.sin(min(1,v*1.25)*math.pi/2))*(max(0,1-((v-.72)/.28)**2.6)**.5 if v>.72 else 1)
                r=.13+v*l*.9; h=z+lf*(v*.9-.95*v*v)
                for i in range(nu+1):
                    u=2*i/nu-1; x=u*ww; g=-.014*math.cos(u*math.pi*2)*(ww/w)+.10*u*u*ww+x*tw*v
                    V.append((r*math.cos(a)-x*math.sin(a),r*math.sin(a)+x*math.cos(a),h+g)); C.append(mix(mix(base,mid,v*2.6),tip,(v-.3)*1.3+sh+.10*math.cos(u*math.pi*2)))
            for j in range(nv):
                for i in range(nu):q=b+j*(nu+1)+i;F.append((q,q+1,q+nu+2,q+nu+1))
    head=[mesh(V,F,C,PM,1)]
    # disc florets
    dk,md,lt=lin('#8a5a36'),lin('#c99a55'),lin('#f6dd9e'); V=[];F=[];C=[]
    for i in range(420):
        t=i/420; a=i*2.39996; r=.27*math.sqrt(t); s=.012+.007*t; h=.20+.05*math.sin(t*3.0)+(.05 if t>.55 else 0)*R(.4,1.3); c=mix(dk,md,t*1.5) if t<.55 else mix(md,lt,(t-.55)*2.6+R(-.3,.3)); b=len(V)
        x,y=r*math.cos(a),r*math.sin(a)
        for q in range(6):V.append((x+s*math.cos(q*1.047),y+s*math.sin(q*1.047),h-.09));C.append(mix(c,dk,.6))
        for q in range(6):V.append((x+s*.9*math.cos(q*1.047),y+s*.9*math.sin(q*1.047),h));C.append(c)
        V.append((x,y,h+s*1.1));C.append(mix(c,lt,.3))
        for q in range(6):F+=[(b+q,b+(q+1)%6,b+6+(q+1)%6,b+6+q),(b+6+q,b+6+(q+1)%6,b+12)]
    head.append(mesh(V,F,C,mat(rough=.6,attr=True)))
    tilt={'pink':(-26,14),'blush':(-34,-16),'white':(-22,-10),'gold':(-30,20)}[kind]; M=Euler((math.radians(tilt[0]),math.radians(tilt[1]),0)).to_matrix().to_4x4()
    for o in head:o.matrix_world=M
    n=M.to_3x3()@Vector((0,0,1)); bx=R(-.10,.10); P0=-n*.05
    P=[P0+(-n*.5*min(1,t*3))+Vector((bx*math.sin(t*2.6),-4.2*t**1.12,0)) for t in[i/40 for i in range(41)]]
    curve(P,.046,mat(lin('#86a274'),.5,bump=.3),lambda t:1.25-.35*min(1,t*4) if t<.25 else .9+.25*t)
    light((-4,5,7),330,6,(1,.96,.91)); light((5,1,6),170,6,(.96,.98,1)); light((0,-3,8),130,7)
    render(520,1120,2.4,0,-1.36,36)
elif kind in('back','front'):
    IV=mat(lin('#efe6d6'),.62,bump=.12); fr=kind=='front'
    prof=(lambda x:-.55+1.15*math.exp(-((x+2.5)/1.9)**2)+.25*math.sin(x*.9+1)+.75/(1+math.exp(-(x-3.6)*1.7))) if fr else (lambda x:.55+1.35*math.exp(-((x-1.9)/1.9)**2)+.30*math.sin(x*.75))
    n=24
    for k in range(n):
        t=k/(n-1); pts=[]
        for i in range(141):
            x=-5.4+10.8*i/140; sp=.055+.10*(.5+.5*math.sin(x*.8+(0 if fr else 2)+t*1.4)); pts.append((x,prof(x-.35*t)-k*sp-.12*math.sin(x*1.3+k*.12)*t,k*.075))
        V=[];F=[]
        for i,(x,y,z) in enumerate(pts):
            V+=[(x,y,z),(x,-9,z)]
            if i:b=2*i;F.append((b-2,b-1,b+1,b))
        mesh(V,F,None,IV); curve(pts,.042,IV)
    light((-6,9,7),1050,6,(1,.95,.89)); light((6,4,9),330,8,(.94,.98,1))
    render(1500,960,10,0,-.55,30)
else:
    N=8; ring=lambda r,y,o=0:[Vector((r*math.sin(i*2*math.pi/N+o),y,r*math.cos(i*2*math.pi/N+o))) for i in range(N)]; off=math.pi/N
    GL=mat(lin('#f0a898'),.35,emit=.55)
    def loft(pr,m,sm=False):
        V=[];F=[]
        for r,y in pr:V+=[tuple(p) for p in ring(max(r,.001),y,off)]
        for j in range(len(pr)-1):
            for i in range(N):F.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
        return mesh(V,F,None,m,0,sm)
    T,B=(.86,.62),(.60,-.72)
    loft([(T[0]*.985,T[1]),(B[0]*.985,B[1])],GL)
    for r,y,w in[(T[0]+.05,T[1],.05),(T[0]-.02,T[1]-.13,.022),(B[0]+.05,B[1],.05),(B[0]+.05,B[1]+.13,.022)]:curve(ring(r,y,off),w,GOLD,cyc=True)
    a,b=ring(T[0],T[1],off),ring(B[0],B[1],off)
    for i in range(N):
        curve([a[i],b[i]],.034,GOLD); j=(i+1)%N
        def pt(u,v):return (a[i].lerp(a[j],u)).lerp(b[i].lerp(b[j],u),v)*1.012
        for cy in(.33,.67):
            for q in(0,math.pi/4):curve([pt(.5+.36*math.cos(q+k*math.pi/2+math.pi/4),cy+.155*math.sin(q+k*math.pi/2+math.pi/4)) for k in range(4)],.014,GOLD,cyc=True)
    loft([(T[0]+.10,T[1]+.03),(T[0]+.02,T[1]+.14),(.66,.96),(.40,1.22),(.20,1.36),(.13,1.44),(.17,1.50),(.10,1.58),(.03,1.66)],GOLD)
    for i in range(N):
        A=[ring(r+.012,y,off)[i] for r,y in[(T[0]+.02,T[1]+.14),(.66,.96),(.40,1.22),(.20,1.36)]];curve(A,.02,GOLD)
    loft([(B[0]+.06,B[1]-.02),(.46,-.90),(.24,-1.05),(.10,-1.12),(.13,-1.18),(.05,-1.26)],GOLD)
    curve([(.10*math.sin(t*6.283/24),1.75+.10*math.cos(t*6.283/24),0) for t in range(24)],.022,GOLD,cyc=True); curve([(0,1.84,0),(0,6,0)],.018,GOLD)
    TS=mat(lin('#d98577'),.7)
    for i in range(90):
        an=i*2.4;r=.085*math.sqrt(i/90);curve([(r*.5*math.cos(an),-1.34,r*.5*math.sin(an)),(r*math.cos(an),-1.48,r*math.sin(an)),(r*1.25*math.cos(an)+R(-.01,.01),-2.12+R(-.03,.03),r*math.sin(an))],.008,TS)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.075,location=(0,-1.31,0));bpy.context.object.data.materials.append(GOLD);bpy.ops.object.shade_smooth()
    light((-4,3,6),300,2.5,(1,.96,.9));light((5,0,4),130,3);light((0,0,9),80,6)
    for o in list(col.objects):
        if o.type in('MESH','CURVE'):o.matrix_world=Matrix.Rotation(math.radians(9),4,'X')@Matrix.Rotation(math.radians(11),4,'Y')@o.matrix_world
    render(600,1500,2.4,0,.80,40)
