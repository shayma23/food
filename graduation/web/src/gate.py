"""The gate: an arch in carved plaster and a pair of inlaid doors.  Drawn as height maps, lit in Blender Cycles.
python gate.py frame|door outdir [scale]   ->  <kind>_shade.png (light on white plaster) + <kind>_gold.png, <kind>_alpha.png"""
import sys,math,numpy as np,cv2
W,H=1080,2340; CX=540
def arch(o=0):                                                    # soft pointed arch; o grows it outwards
    w=418+o; sp=905; top=430-o*1.18; P=[]                          # half width, springing line, apex
    P.append((CX-w,2130+o*.0)); P.append((CX-w,sp))
    for t in np.linspace(0,1,60)[1:]: a=np.array([CX-w,sp]);b=np.array([CX-w,sp-(sp-top)*.62]);c=np.array([CX-w*.50,top+(sp-top)*.17]);d=np.array([CX,top]); P.append(tuple(a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3))
    return np.array(P+[(2*CX-x,y) for x,y in P[::-1]])
def fill(poly,s): m=np.zeros((H*s,W*s),np.uint8); cv2.fillPoly(m,[np.round(poly*s*16).astype(np.int32)],255,cv2.LINE_AA,4); return m
def sdf(m,s): i=(m>127).astype(np.uint8); return (cv2.distanceTransform(i,cv2.DIST_L2,5)-cv2.distanceTransform(1-i,cv2.DIST_L2,5))/s      # + inside
def girih(cell,ox,oy,wid,s,th=67.5):
    """authentic eightfold strapwork: Hankin's rays on the octagon-and-square tiling"""
    m=np.zeros((H*s,W*s),np.uint8); e=cell/(1+math.sqrt(2)); T=math.radians(th); seg=[]
    def tile(cx,cy,n,R,a0):
        V=[np.array([cx+R*math.cos(a0+2*math.pi*k/n),cy+R*math.sin(a0+2*math.pi*k/n)]) for k in range(n)]; ray=[]
        for k in range(n):
            a,b=V[k],V[(k+1)%n]; M=(a+b)/2; u=(b-a)/np.linalg.norm(b-a); q=np.array([-u[1],u[0]]); q=q if (np.array([cx,cy])-M)@q>0 else -q
            ray.append((M,u*math.cos(T)+q*math.sin(T),-u*math.cos(T)+q*math.sin(T)))
        for k in range(n):
            M,r,_=ray[k]; N,_,l=ray[(k+1)%n]; A=np.array([r,-l]).T
            if abs(np.linalg.det(A))<1e-6: continue
            t=np.linalg.solve(A,N-M)[0]; X=M+r*t; seg.append((M,X)); seg.append((N,X))
    for i in range(-1,int(W/cell)+3):
        for j in range(-1,int(H/cell)+3):
            x,y=ox%cell+(i-1)*cell,oy%cell+(j-1)*cell; tile(x,y,8,e/2/math.sin(math.pi/8),math.pi/8); tile(x+cell/2,y+cell/2,4,e/math.sqrt(2),0)
    for a,b in seg: cv2.line(m,tuple(int(v*s*16) for v in a),tuple(int(v*s*16) for v in b),255,int(wid*s),cv2.LINE_AA,4)
    return m
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def strap(cell,ox,oy,wid,s,hgt,soft): d=sdf(girih(cell,ox,oy,wid,s),s); return hgt*S(d,-soft,soft)-hgt*.45*S(d,wid*.5-2.6,wid*.5-1.2), d
def rrect(x0,y0,x1,y1,r,s): m=np.zeros((H*s,W*s),np.uint8); k=[int(v*s) for v in(x0,y0,x1,y1,r)]; cv2.rectangle(m,(k[0]+k[4],k[1]),(k[2]-k[4],k[3]),255,-1); cv2.rectangle(m,(k[0],k[1]+k[4]),(k[2],k[3]-k[4]),255,-1); [cv2.circle(m,(x,y),k[4],255,-1,cv2.LINE_AA) for x in(k[0]+k[4],k[2]-k[4]) for y in(k[1]+k[4],k[3]-k[4])]; return m
def steps(d,L):                                                   # stepped mouldings: (distance, height) with rounded shoulders
    h=np.zeros_like(d)
    for a,b,v,sft in L: h+=v*S(d,a-sft,a+sft)*(1-S(d,b-sft,b+sft))
    return h
def frame(s):
    d=-sdf(fill(arch(),s),s); h=np.zeros((H*s,W*s),np.float32); g=np.zeros_like(h); Y,X=np.mgrid[0:H*s,0:W*s].astype(np.float32)/s
    f=sdf(rrect(40,250,1040,2400,10,s),s)                          # the rectangular portal around the arch
    wall=1-S(f,-2,2); a1,_=strap(150,CX,130,7,s,4,1.6); h+=a1*wall*(1-S(f,-16,-10))
    sp=S(f,54,58)*S(d,60,64); a2,ds=strap(114,CX,430,11,s,11,2.); h+=sp*(a2-14); g=np.maximum(g,sp*S(ds,2.2,3.4)*.0+sp*S(ds,3.4,4.4))
    h+=steps(f,[(0,400,16,3),(10,18,8,2),(24,48,10,8),(49,53,5,1.2)]); g=np.maximum(g,steps(f,[(10,18,1,1.)])); g=np.maximum(g,steps(f,[(49,53,1,.8)])*S(d,58,60))
    inside=S(f,53,55); h=np.where(d<62,h*0+16,h); h+=(d<62)*steps(d,[(0,60,14,3),(8,15,9,2),(22,46,12,9),(50,57,8,2)]); g=np.where(d<62,steps(d,[(8,15,1,1.),(50,57,1,1.)]),g)
    bead=(d<62)*(d>17)*0
    # threshold steps
    for i,(y,v) in enumerate(((2130,34),(2196,46),(2262,58))): z=S(Y,y-1.5,y+1.5); h=h*(1-z)+v*z; q=steps(Y,[(y+8,y+13,1,.8)]); g=np.maximum(g*(1-z),q)
    al=1-S(-d,-.7,.7); al=np.maximum(al,S(Y,2129,2131)); return h,g,al
def door(s):
    d=sdf(fill(arch(),s),s); h=np.zeros((H*s,W*s),np.float32); g=np.zeros_like(h); Y,X=np.mgrid[0:H*s,0:W*s].astype(np.float32)/s
    c=np.abs(X-CX); e=np.minimum(d,c)                              # edge of each leaf
    p=sdf(rrect(CX-318,955,CX+318,1745,46,s),s)                    # writing panel
    fld=S(e,40,44)*S(-p,40,44); a,ds=strap(212,CX,740,15,s,14,2.4); h+=fld*(a-12); g=np.maximum(g,fld*S(ds,4.2,5.6))
    h+=steps(e,[(0,37,10,3),(12,18,6,2),(31,36,6,1.6)])*S(-p,34,38); g=np.maximum(g,steps(e,[(31,36,1,.9)])*S(-p,34,38))
    h+=steps(-p,[(-600,34,16,3),(6,12,5,1.6),(24,31,7,2)])*S(e,1,3); h-=12*S(p,8,12)*0; g=np.maximum(g,steps(-p,[(24,31,1,.9),(6,8.5,1,.7)])*S(e,2,4))
    h-=22*(1-S(c,.6,3)); r=np.hypot(c-62,Y-1350)                    # seam
    return h,g,S(d,-.7,.7)*S(2130-Y,-.7,.7)
def card(s):                                                       # carved border for cards; its band repeats every 100 units
    d=sdf(rrect(90,720,990,1620,58,s),s); h=np.zeros((H*s,W*s),np.float32); a,ds=strap(100,CX,1170,9,s,9,1.8); b=S(d,26,29)*(1-S(d,120,123))
    h+=b*(a-10)+steps(d,[(0,24,8,3),(8,14,5,1.6),(124,150,6,3),(132,138,4,1.5)]); g=np.maximum(b*S(ds,2.6,3.6),steps(d,[(8,14,1,.9),(132,138,1,.8)])); return h,g,S(d,-.7,.7)
if __name__=='__main__':
    kind,out=sys.argv[1:3]; q=float(sys.argv[3]) if len(sys.argv)>3 else 1.; s=2
    h,g,al=globals()[kind](s); h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1.1)
    small=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{out}/{kind}_gold.png',(small(g).clip(0,1)*255).astype(np.uint8)); cv2.imwrite(f'{out}/{kind}_alpha.png',(small(al).clip(0,1)*255).astype(np.uint8))
    import bpy
    k=1.5; nx,ny=int(W/ (1/k)/1),int(H*k); hh=cv2.resize(h,(nx,ny),interpolation=cv2.INTER_AREA); hh=np.where(cv2.resize(al.astype(np.float32),(nx,ny))<.5,-90,hh)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    Y,X=np.mgrid[0:ny,0:nx]; co=np.stack([(X/nx-.5)*W/100,(.5-Y/ny)*H/100,hh/100],-1).reshape(-1,3).astype(np.float32); i=(Y[:-1,:-1]*nx+X[:-1,:-1]).ravel(); F=np.stack([i,i+nx,i+nx+1,i+1],1).astype(np.int32)
    me=bpy.data.meshes.new('m'); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); ob=bpy.data.objects.new('m',me); sc.collection.objects.link(ob)
    mt=bpy.data.materials.new('p'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.8,.8,.8,1); b.inputs['Roughness'].default_value=.55; me.materials.append(mt)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.data.type='ORTHO'; cam.data.ortho_scale=H/100; cam.location=(0,0,30); sc.collection.objects.link(cam); sc.camera=cam
    def light(loc,size,en):
        l=bpy.data.lights.new('a','AREA'); l.energy=en; l.size=size; o=bpy.data.objects.new('a',l); o.location=loc; from mathutils import Vector; o.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
    light((-14,20,13),6,5200); light((12,4,24),20,1500); w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42; sc.world=w
    sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x=int(W*q); sc.render.resolution_y=int(H*q); sc.view_settings.view_transform='Standard'; sc.render.image_settings.color_mode='BW'; sc.render.filepath=f'{out}/{kind}_shade.png'; bpy.ops.render.render(write_still=True)
