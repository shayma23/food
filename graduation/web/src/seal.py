# wax seal embossed with the centre's book mark. python seal.py logo.png out.png size
import bpy,sys,math,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
logo,out,SZ=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=np.asarray(Image.open(logo).convert('RGBA')).astype(float)
gold=(im[...,0]-im[...,2]>60)*(im[...,3]/255); ys,xs=np.where(gold>.5)
crop=Image.fromarray(np.uint8(gold[ys.min():ys.max()+1,xs.min():xs.max()+1]*255))
N=460; w=int(N*.50); h=int(w*crop.height/crop.width); m=np.zeros((N,N)); y0=(N-h)//2-4;x0=(N-w)//2
m[y0:y0+h,x0:x0+w]=np.asarray(crop.resize((w,h),3))/255
from scipy.ndimage import grey_dilation
m=G(grey_dilation(m,size=(5,5)),1.7)
y,x=np.mgrid[1:-1:N*1j,-1:1:N*1j]*np.array(1.12); r=np.hypot(x,y); a=np.arctan2(y,x)
edge=.96+.035*np.sin(a*3+.6)+.028*np.sin(a*5+2)+.018*np.sin(a*8+1)
s=lambda p,q,v:(lambda t:t*t*(3-2*t))(np.clip((v-p)/(q-p),0,1))
q=r/edge; H=.20*np.sqrt(np.clip(1-np.clip((q-.80)/.20,0,1)**2,0,1))
H-=.085*(1-s(.68,.74,r))                       # pressed centre
H+=.028*np.exp(-((r-.60)/.014)**2)             # inner ring
b=np.cos(a*32)*.5+.5; H+=.022*np.exp(-((r-.655)/.017)**2)*b
H+=.055*m*(r<.6); H+=.006*np.sin(x*7+y*4)+.004*np.sin(y*13-x*5); H=G(H,.8)
V=np.dstack([x,y,H]).reshape(-1,3); ok=(q<1).ravel(); idx=np.arange(N*N).reshape(N,N)
F=np.stack([idx[1:,:-1],idx[1:,1:],idx[:-1,1:],idx[:-1,:-1]],-1).reshape(-1,4); F=F[ok[F].all(1)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
me=bpy.data.meshes.new('s'); me.from_pydata(V.tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o)
M=bpy.data.materials.new('w'); M.use_nodes=True; p=next(n for n in M.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
p.inputs['Base Color'].default_value=(.030,.125,.072,1); p.inputs['Roughness'].default_value=.33; p.inputs['Coat Weight'].default_value=.25; p.inputs['Coat Roughness'].default_value=.2
me.materials.append(M)
at=me.attributes.new('gold','FLOAT','POINT'); at.data.foreach_set('value',np.clip((m*(r<.6)-.30)/.25,0,1).ravel().astype('f'))
n=M.node_tree.nodes; l=M.node_tree.links; o_=next(x for x in n if x.type=='OUTPUT_MATERIAL'); g=n.new('ShaderNodeBsdfPrincipled'); g.inputs['Base Color'].default_value=(.83,.53,.13,1); g.inputs['Metallic'].default_value=1; g.inputs['Roughness'].default_value=.27
k=n.new('ShaderNodeAttribute'); k.attribute_name='gold'; mx=n.new('ShaderNodeMixShader'); l.new(k.outputs['Fac'],mx.inputs[0]); l.new(p.outputs[0],mx.inputs[1]); l.new(g.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o_.inputs[0])
def area(loc,e,s,c=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('a',l); o.location=loc
    from mathutils import Vector; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
area((-3,3.2,2.6),260,1.6,(1,.96,.9)); area((3.4,-1,2.2),55,2.5,(.9,1,.95)); area((0,0,6),70,5)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; next(n for n in w.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value=.5
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.16; co=bpy.data.objects.new('c',c); co.location=(0,0,5); sc.collection.objects.link(co); sc.camera=co
R=sc.render; R.engine='CYCLES'; R.resolution_x=R.resolution_y=SZ; R.film_transparent=True; R.filepath=out; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'
bpy.ops.render.render(write_still=True)
