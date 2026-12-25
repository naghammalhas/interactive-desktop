# Shared helpers for the Blender scripts that paint each world's plate.
# A plate = one image per light (sun, sky, lamps ...) + depth + object ids. The page mixes the lights live.
import bpy, math, os, sys, random, numpy as np
from mathutils import Vector, Matrix, noise as mn
PH='D:/interactive-desktop/downloads/polyhaven/'; WORK='D:/interactive-desktop/work/plates/'
D=bpy.data; C=bpy.context; pi=math.pi
def argv(): return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=C.scene; s.render.engine='CYCLES'; w=D.worlds.new('w'); s.world=w; w.use_nodes=True; return s
def lin(h):
    if isinstance(h,(tuple,list)): return tuple(h)[:3]+(1,)
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
class NT:
    def __init__(s,t): s.t=t
    def n(s,typ,**k):
        x=s.t.nodes.new(typ)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b)
def img(p,data=False):
    i=D.images.load(p,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def mat(name,col='#888888',rough=.6,metal=0,sheen=0,sss=0,sssr=(.2,.1,.05),coat=0,emit=None,es=1,trans=0,ior=1.45,alpha=1,var=0,varscale=3,bump=0,bscale=40,spec=.5,attr=None):
    m=D.materials.new(name); m.use_nodes=True; T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=lin(col); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec
    I['Sheen Weight'].default_value=sheen; I['Sheen Roughness'].default_value=.4; I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=sssr; I['Subsurface Scale'].default_value=.1
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.12; I['Transmission Weight'].default_value=trans; I['IOR'].default_value=ior; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=lin(emit); I['Emission Strength'].default_value=es
    src=None
    if attr: a=T.n('ShaderNodeAttribute',attribute_name=attr); src=a.outputs['Color']; T.l(src,I['Base Color'])
    if var:
        co=T.n('ShaderNodeTexCoord'); no=T.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=varscale; no.inputs['Detail'].default_value=6; T.l(co.outputs['Object'],no.inputs['Vector'])
        h=T.n('ShaderNodeHueSaturation'); mr=T.n('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var
        T.l(no.outputs[0],mr.inputs['Value']); T.l(mr.outputs[0],h.inputs['Value']); h.inputs['Color'].default_value=lin(col)
        if src: T.l(src,h.inputs['Color'])
        T.l(h.outputs[0],I['Base Color'])
    if bump:
        co=T.n('ShaderNodeTexCoord'); no=T.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=bscale; no.inputs['Detail'].default_value=5; T.l(co.outputs['Object'],no.inputs['Vector'])
        bu=T.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.02; T.l(no.outputs[0],bu.inputs['Height']); T.l(bu.outputs[0],I['Normal'])
    return m
def pbr(name,tex,scale=1,tint=None,tintf=1,rough=None,nor=1,uv=False,attr=None,hsv=(.5,1,1),disp=0):
    m=D.materials.new(name); m.use_nodes=True; T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); I=b.inputs
    co=T.n('ShaderNodeTexCoord'); mp=T.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; T.l(co.outputs['UV' if uv else 'Object'],mp.inputs[0])
    def tx(f,data):
        p=PH+tex+'/'+f+'.jpg'
        if not os.path.exists(p): return None
        t=T.n('ShaderNodeTexImage',image=img(p,data)); 
        if not uv: t.projection='BOX'; t.projection_blend=.25
        T.l(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    c=tx('diff',False); h=T.n('ShaderNodeHueSaturation'); h.inputs[0].default_value,h.inputs[1].default_value,h.inputs[2].default_value=hsv; T.l(c,h.inputs['Color']); c=h.outputs[0]
    if tint or attr:
        x=T.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); x.inputs[0].default_value=tintf; T.l(c,x.inputs[6])
        if attr: a=T.n('ShaderNodeAttribute',attribute_name=attr); T.l(a.outputs['Color'],x.inputs[7])
        else: x.inputs[7].default_value=lin(tint)
        c=x.outputs[2]
    T.l(c,I['Base Color'])
    r=tx('rough',True)
    if rough is not None or r is None: I['Roughness'].default_value=rough if rough is not None else .7
    else: T.l(r,I['Roughness'])
    n=tx('nor',True); nn=None
    if n and nor: nm=T.n('ShaderNodeNormalMap'); nm.inputs[0].default_value=nor; T.l(n,nm.inputs[1]); nn=nm.outputs[0]; T.l(nn,I['Normal'])
    d=tx('disp',True) if disp else None
    if d:
        bu=T.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=disp; T.l(d,bu.inputs['Height'])
        if nn: T.l(nn,bu.inputs['Normal'])
        T.l(bu.outputs[0],I['Normal'])
    return m
def imgmat(name,path,h=None,rough=.9,bump=.004,sheen=0,emit=0,coat=0):
    m=D.materials.new(name); m.use_nodes=True; T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); t=T.n('ShaderNodeTexImage',image=img(path)); T.l(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Coat Weight'].default_value=coat
    if emit: T.l(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if h: q=T.n('ShaderNodeTexImage',image=img(h,True)); bu=T.n('ShaderNodeBump'); bu.inputs['Distance'].default_value=bump; T.l(q.outputs[0],bu.inputs['Height']); T.l(bu.outputs[0],b.inputs['Normal'])
    return m
def uvset(o,fn):
    me=o.data; u=me.uv_layers.new(name='UVMap'); 
    for l in me.loops: u.data[l.index].uv=fn(me.vertices[l.vertex_index].co)
def leafmat(name,col,trans=.45,rough=.45,var=True):
    m=D.materials.new(name); m.use_nodes=True; T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); o=next(x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL')
    b.inputs['Roughness'].default_value=rough; a=T.n('ShaderNodeAttribute',attribute_name='col'); h=T.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); h.inputs[0].default_value=1; h.inputs[6].default_value=lin(col); T.l(a.outputs['Color'],h.inputs[7]); T.l(h.outputs[2],b.inputs['Base Color'])
    t=T.n('ShaderNodeBsdfTranslucent'); g=T.n('ShaderNodeHueSaturation'); g.inputs[2].default_value=1.5; g.inputs[1].default_value=1.1; T.l(h.outputs[2],g.inputs['Color']); T.l(g.outputs[0],t.inputs[0])
    x=T.n('ShaderNodeMixShader'); x.inputs[0].default_value=trans; T.l(b.outputs[0],x.inputs[1]); T.l(t.outputs[0],x.inputs[2]); T.l(x.outputs[0],o.inputs[0]); return m
def new(name,me,m=None,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),id=0,smooth=False):
    o=D.objects.new(name,me); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=scale if isinstance(scale,(tuple,list)) else (scale,)*3; o.pass_index=id
    if m: me.materials.clear() if len(me.materials) else None; me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def mesh(name,v,f,cols=None):
    me=D.meshes.new(name); me.from_pydata([tuple(x) for x in v] if not isinstance(v,np.ndarray) else v.tolist(),[],f if isinstance(f,list) else f.tolist())
    if cols is not None:
        a=me.color_attributes.new('col','FLOAT_COLOR','POINT'); c=np.ones((len(v),4),np.float32); c[:,:3]=cols; a.data.foreach_set('color',c.ravel())
    me.update(); return me
def box(name,size,loc,m,rot=(0,0,0),bev=.01,id=0,seg=2):
    x,y,z=[s/2 for s in size]; v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]; f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=new(name,mesh(name,v,f),m,loc,rot,id=id)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; o.data.shade_smooth(); b.harden_normals=True
    return o
def lathe(name,prof,m,loc=(0,0,0),n=48,rot=(0,0,0),scale=1,id=0):
    v=[];f=[]
    for r,z in prof:
        for i in range(n): a=i/n*2*pi; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; f.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    return new(name,mesh(name,v,f),m,loc,rot,scale,id,True)
def ball(name,r,loc,m,scale=(1,1,1),id=0,seg=32,rot=(0,0,0)):
    n=seg//2; prof=[(max(1e-5,r*math.sin(pi*i/n)),-r*math.cos(pi*i/n)) for i in range(n+1)]; return lathe(name,prof,m,loc,seg,rot,scale,id)
def cyl(name,r,h,loc,m,r2=None,rot=(0,0,0),id=0,n=32,bev=.004):
    r2=r if r2 is None else r2; b=min(bev,r*.4,h*.4); return lathe(name,[(1e-5,0),(r-b,0),(r,b),(r2,h-b),(r2-b if r2>b else 1e-5,h),(1e-5,h)],m,loc,n,rot,id=id)
def tube(name,pts,r,m,id=0,cyclic=False,res=3):
    cu=D.curves.new(name,'CURVE'); cu.dimensions='3D'; sp=cu.splines.new('NURBS' if len(pts)>3 else 'POLY'); sp.points.add(len(pts)-1); cu.resolution_u=6
    for i,p in enumerate(pts): sp.points[i].co=(*p[:3],1); sp.points[i].radius=p[3] if len(p)>3 else 1
    if len(pts)>3: sp.use_endpoint_u=not cyclic; sp.order_u=4
    sp.use_cyclic_u=cyclic; cu.bevel_depth=r; cu.bevel_resolution=res; cu.materials.append(m); o=D.objects.new(name,cu); C.scene.collection.objects.link(o); o.pass_index=id; return o
_cache={}
def corners(me):
    a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); a=a.reshape(-1,3); lo,hi=a.min(0),a.max(0); return [(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])]
def preload(*names):
    # call this before building anything heavy: the importer re-evaluates the whole scene each time
    for name in names:
        if name in _cache: continue
        before=set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}{name}/{name}.gltf'); obs=[o for o in D.objects if o not in before]; C.view_layer.update()
        _cache[name]=[(o.name,o.data,o.matrix_world.copy()) for o in obs if o.type=='MESH']; [m[1].__setattr__('use_fake_user',True) for m in _cache[name]]
        for o in obs: D.objects.remove(o)
def gl(name,loc=(0,0,0),rot=0,height=None,scale=1,id=0,tilt=(0,0),width=None,only=None,skip=None,tint=None,center=True):
    """place a Poly Haven model, sitting on loc, optionally scaled to a height/width in metres"""
    if name not in _cache: preload(name)
    keep=[]
    for nm,me,mw in _cache[name]:
        if (only and not any(k in nm for k in only)) or (skip and any(k in nm for k in skip)): continue
        if tint: me=me.copy(); [me.materials.__setitem__(i,m.copy()) for i,m in enumerate(me.materials)]
        o=D.objects.new(nm,me); C.scene.collection.objects.link(o); o.matrix_world=mw; keep.append(o)
    P=np.array([mw@Vector(c) for nm,me,mw in _cache[name] if any(o.name.split('.')[0]==nm.split('.')[0] for o in keep) for c in corners(me)]); lo,hi=P.min(0),P.max(0)
    s=scale*(height/(hi[2]-lo[2]) if height else 1)*(width/(hi[0]-lo[0]) if width else 1)
    ce=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2])) if center else Vector((0,0,0))
    M=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y')@Matrix.Scale(s,4)@Matrix.Translation(-ce)
    for o in keep:
        w=o.matrix_world.copy(); o.parent=None; o.matrix_world=M@w; o.pass_index=id
        if tint:
            for sl in o.material_slots:
                nt=sl.material.node_tree; b=next((x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'),None)
                if b and b.inputs[0].is_linked:
                    l=b.inputs[0].links[0]; fs=l.from_socket; h=nt.nodes.new('ShaderNodeHueSaturation'); h.inputs[0].default_value,h.inputs[1].default_value,h.inputs[2].default_value=tint; nt.links.new(fs,h.inputs['Color']); nt.links.new(h.outputs[0],b.inputs[0])
    return keep
def dup(obs,loc,rot=0,s=1,pivot=None):
    """linked copies of placed objects: moved from pivot to loc"""
    out=[]; pv=Vector(pivot or (0,0,0)); M=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)@Matrix.Translation(-pv)
    for o in obs: c=o.copy(); C.scene.collection.objects.link(c); c.matrix_world=M@o.matrix_world; out.append(c)
    return out
def light(kind,loc,to,power,col='#ffffff',size=.5,group=None,sizey=None,spot=60,blend=.5):
    l=D.lights.new('l','AREA' if kind=='AREA' else kind); l.energy=power; l.color=lin(col)[:3]
    if kind=='AREA': l.size=size; 
    if kind=='AREA' and sizey: l.shape='RECTANGLE'; l.size_y=sizey
    if kind=='SUN': l.angle=size
    if kind in('POINT','SPOT'): l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=math.radians(spot); l.spot_blend=blend
    o=D.objects.new('l',l); C.scene.collection.objects.link(o); o.location=loc
    if to is not None: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    o.visible_camera=False; o.visible_transmission=False
    if group: grp(o,group)
    return o
def grp(o,g):
    vl=C.view_layer
    if g not in [x.name for x in vl.lightgroups]: vl.lightgroups.add(name=g)
    o.lightgroup=g
def camera(loc,to,lens=35,dof=None,fstop=2.8,shift=(0,0)):
    c=D.cameras.new('c'); c.lens=lens; c.sensor_width=36; c.shift_x,c.shift_y=shift; o=D.objects.new('c',c); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.scene.camera=o; c.clip_end=2000
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=fstop
    return o
def world(strength=1,group='sky',top='#ffffff',hor='#ffffff'):
    w=C.scene.world; T=NT(w.node_tree); bg=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[1].default_value=strength
    co=T.n('ShaderNodeTexCoord'); se=T.n('ShaderNodeSeparateXYZ'); r=T.n('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin(hor); r.color_ramp.elements[1].color=lin(top); r.color_ramp.elements[1].position=.7
    T.l(co.outputs['Generated'],se.inputs[0]); T.l(se.outputs[2],r.inputs[0]); T.l(r.outputs[0],bg.inputs[0]); vl=C.view_layer
    if group not in [x.name for x in vl.lightgroups]: vl.lightgroups.add(name=group)
    w.lightgroup=group
def leaves(name,P,N,size,m,rng,bend=.35,wid=.42,jit=.5,cols=((.7,1.25),),id=0,droop=0,shape=(0,.62,1,.75,0)):
    """many small bent leaves in one mesh. P points, N directions the leaf tip points at"""
    n=len(P); k=len(shape); ts=np.linspace(0,1,k); N=N+rng.normal(0,jit,(n,3)); N[:,2]-=droop; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    S=np.cross(N,rng.normal(0,1,(n,3))); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; U=np.cross(S,N); L=size*rng.uniform(.65,1.25,(n,1))
    V=np.zeros((n,k,3,3))
    for i,t in enumerate(ts):
        c=P+N*L*t-U*L*bend*t*t; w=L*wid*shape[i]*.5
        V[:,i,0]=c-S*w+U*w*.35; V[:,i,1]=c; V[:,i,2]=c+S*w+U*w*.35
    V=V.reshape(-1,3); base=np.arange(n)[:,None]*(k*3); F=[]
    for i in range(k-1):
        a=i*3
        for q in(0,1): F.append(np.stack([base[:,0]+a+q,base[:,0]+a+q+1,base[:,0]+a+q+4,base[:,0]+a+q+3],1))
    F=np.concatenate(F); lo,hi=cols[0]; g=rng.uniform(lo,hi,(n,1)); hue=rng.normal(0,.09,(n,1)); c=np.concatenate([g*(1+hue*1.6),g,g*(1-hue)],1).clip(0,3); c=np.repeat(c,k*3,0)
    return new(name,mesh(name,V,F,c),m,id=id,smooth=True)
def setup(w,h,spp,exr,pct=100):
    s=C.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=pct; s.cycles.samples=spp; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02; s.cycles.use_denoising=False
    s.cycles.max_bounces=7; s.cycles.diffuse_bounces=4; s.cycles.glossy_bounces=3; s.cycles.transmission_bounces=6; s.cycles.transparent_max_bounces=12; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.cycles.sample_clamp_indirect=6
    s.render.film_transparent=True; s.render.use_persistent_data=False; s.view_settings.view_transform='Raw'; s.render.threads_mode='FIXED'; s.render.threads=7
    vl=C.view_layer; vl.use_pass_z=True; vl.use_pass_object_index=True; vl.cycles.denoising_store_passes=True
    g=D.node_groups.new('comp','CompositorNodeTree'); s.compositing_node_group=g; s.render.use_compositing=True; r=g.nodes.new('CompositorNodeRLayers'); f=g.nodes.new('CompositorNodeOutputFile')
    f.format.media_type='MULTI_LAYER_IMAGE'; f.format.file_format='OPEN_EXR_MULTILAYER'; f.format.color_depth='16'; f.format.exr_codec='ZIP'; os.makedirs(os.path.dirname(exr),exist_ok=True); f.directory=os.path.dirname(exr); f.file_name=os.path.basename(exr)
    outs={o.name:o for o in r.outputs if o.enabled}; print('PASSES',list(outs))
    def out(name,sock,t='RGBA'): f.file_output_items.new(t,name); g.links.new(sock,f.inputs[name])
    for l in vl.lightgroups:
        d=g.nodes.new('CompositorNodeDenoise'); g.links.new(outs['Combined_'+l.name],d.inputs['Image'])
        if 'Denoising Albedo' in outs: g.links.new(outs['Denoising Albedo'],d.inputs['Albedo']); g.links.new(outs['Denoising Normal'],d.inputs['Normal'])
        out('G_'+l.name,d.outputs[0])
    out('A',outs['Alpha'],'FLOAT'); out('Z',outs.get('Depth') or outs['Z'],'FLOAT'); out('ID',outs.get('Object Index') or outs['IndexOB'],'FLOAT')
def render(name,spp=48,pct=100,w=2080,h=1170):
    import time; t=time.time(); exr=WORK+name+'/'+name+f'_{pct}_'; setup(w,h,spp,exr,pct); C.scene.render.filepath=WORK+name+'/tmp.png'; C.scene.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=False); print('RENDERED %.0fs'%(time.time()-t))
    import glob; fs=sorted(glob.glob(exr+'*.exr'),key=os.path.getmtime); print('EXR',fs[-1:]); 
    c=C.scene.camera; import json; M=np.array(c.matrix_world).tolist(); json.dump({'lens':c.data.lens,'sensor':36,'aspect':w/h,'matrix':M,'groups':[l.name for l in C.view_layer.lightgroups]},open(WORK+name+'/cam.json','w'))
    split(fs[-1],WORK+name+'/'+f'plate_{pct}.npz')
def split(exr,out):
    import OpenImageIO as oiio
    i=oiio.ImageInput.open(exr); R={}; k=0
    while i.seek_subimage(k,0):
        sp=i.spec(); a=np.array(i.read_image(k,0,0,sp.nchannels,'float')).reshape(sp.height,sp.width,sp.nchannels); ch=list(sp.channelnames)
        for j,cn in enumerate(ch): R.setdefault(cn.rsplit('.',1)[0] if '.' in cn else sp.getattribute('name') or 'x',{})[cn.rsplit('.',1)[-1]]=a[...,j]
        k+=1
    o={}
    for n,v in R.items():
        ks=list(v); o[n.split('.')[-1] if n.split('.')[-1] in('A','Z','ID') or n.split('.')[-1].startswith('G_') else n]=(np.stack([v[c] for c in 'RGB'],-1) if 'R' in v else v[ks[0]]).astype(np.float32)
    print('LAYERS',{k:v.shape for k,v in o.items()}); np.savez(out,**o)
