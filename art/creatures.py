# Sculpts the small characters: soft shapes melted together, painted per vertex, exported in parts so the page can act with them.
import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from common import *
reset(); OUT='D:/interactive-desktop/worlds/models/'
def ell(p,s,rot=(0,0,0),seg=28): return ball('p',1,p,None,s,seg=seg,rot=rot) if False else _e(p,s,rot,seg)
def _e(p,s,rot,seg):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=p,rotation=rot); o=C.object; o.scale=s if isinstance(s,(tuple,list)) else (s,)*3; return o
def cap(a,b,r,r2=None,n=9):
    a,b=Vector(a),Vector(b); r2=r2 or r; return [_e(a.lerp(b,i/(n-1)),r+(r2-r)*i/(n-1),(0,0,0),16) for i in range(n)]
def cone(p,r,h,rot=(0,0,0),flat=1,r2=.012):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=r,radius2=r2,depth=h,location=p,rotation=rot); o=C.object; o.scale=(1,flat,1); return o
def rbox(p,s,b=.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p,rotation=rot); o=C.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); m=o.modifiers.new('b','BEVEL'); m.width=b; m.segments=4; bpy.ops.object.modifier_apply(modifier='b'); return o
def melt(name,parts,vox=.012,smooth=10,col=None,pivot=(0,0,0),tris=6000):
    flat=[]; [flat.extend(p) if isinstance(p,list) else flat.append(p) for p in parts]
    bpy.ops.object.select_all(action='DESELECT')
    for o in flat: o.select_set(True)
    C.view_layer.objects.active=flat[0]; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); bpy.ops.object.join() if len(flat)>1 else None; o=C.object; o.name=name
    if vox:
        o.data.remesh_voxel_size=vox; bpy.ops.object.voxel_remesh(); m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=smooth; bpy.ops.object.modifier_apply(modifier='s'); n=len(o.data.polygons)*2
        if n>tris: m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/n; bpy.ops.object.modifier_apply(modifier='d')
    paint(o,col); P=Vector(pivot); o.data.transform(Matrix.Translation(-P)); o.location=P; o.data.shade_smooth(); return o
def paint(o,col):
    me=o.data; n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,np.float32); me.vertex_normals.foreach_get('vector',no); no=no.reshape(-1,3)
    c=np.ones((n,4),np.float32); c[:,:3]=np.array(lin(col))[:3] if isinstance(col,str) else np.array([col(*p,*q) for p,q in zip(co,no)])[:,:3]
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    a=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); a.data.foreach_set('color',c.ravel()); me.materials.clear(); me.materials.append(M0)
M0=mat('v','#ffffff'); M0.node_tree.nodes; T0=NT(M0.node_tree); at=T0.n('ShaderNodeVertexColor',layer_name='Color'); T0.l(at.outputs[0],next(x for x in M0.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs[0])
L=lambda h:np.array(lin(h)); mixc=lambda a,b,t:a*(1-t)+b*t
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def par(p,*kids):
    for k in kids: w=k.matrix_world.copy(); k.parent=p; k.matrix_parent_inverse=Matrix.Translation(-p.location)
def eyes(name,head,c,dx,s,iris=None,look=(0,-1,0)):
    r=[]
    for k in(-1,1):
        e=melt(f'{name}_eye{"L" if k<0 else "R"}',[_e((c[0]+k*dx,c[1],c[2]),s,(0,0,0),24)],0,0,(lambda x,y,z,a,b,d,c=c,dx=dx,s=s,k=k: (lambda q:L('#0d0806') if q<.62 else L(iris) if iris else L('#1a0f0b'))(math.hypot((x-c[0]-k*dx)/s[0],(z-c[2])/s[2]))),(c[0]+k*dx,c[1],c[2]))
        h=melt(f'{name}_hl{k}',[_e((c[0]+k*dx+s[0]*.28,c[1]-s[1]*.93,c[2]+s[2]*.36),(s[0]*.27,s[1]*.2,s[2]*.27),(0,0,0),12)],0,0,'#ffffff',(c[0]+k*dx,c[1],c[2])); par(e,h); par(head,e); r.append(e)
    return r
which=argv()
def export(name,root):
    bpy.ops.object.select_all(action='DESELECT')
    def sel(o): o.select_set(True); [sel(k) for k in o.children]
    for o in root: sel(o)
    bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',use_selection=True,export_yup=False,export_apply=False,export_vertex_color='ACTIVE',export_materials='EXPORT',export_animations=False); print('EXPORTED',name,os.path.getsize(OUT+name+'.glb')//1024,'KB')
# ---- the cat on the wall ---------------------------------------------------------------------------
def cat():
    base,dk,wh,pk=L('#e88a3c'),L('#b4551d'),L('#fff4e4'),L('#f2a19a')
    def bodyc(x,y,z,nx,ny,nz):
        s=sst(.15,.75,math.sin(z*46+abs(x)*9+math.sin(x*18)*.6)); c=mixc(base,dk,s*.75*sst(-.12,.02,y)+s*.35*sst(.05,.12,abs(x))); w=sst(.035,-.03,abs(x)-.085+max(0,y+.12)*1.2)*sst(.06,.16,z)*sst(-.05,-.35,ny); c=mixc(c,wh,w); return mixc(c,wh,sst(.075,.045,z)*sst(-.08,-.14,y))
    b=melt('cat_body',[_e((0,.03,.27),(.175,.20,.27),(.12,0,0),32),_e((0,-.055,.35),(.135,.125,.17),(0,0,0),28),_e((-.135,.07,.13),(.105,.165,.135),(0,0,0),24),_e((.135,.07,.13),(.105,.165,.135),(0,0,0),24),cap((-.065,-.13,.30),(-.066,-.165,.05),.058,.046),cap((.065,-.13,.30),(.066,-.165,.05),.058,.046),_e((-.067,-.195,.034),(.052,.072,.036),(0,0,0),18),_e((.067,-.195,.034),(.052,.072,.036),(0,0,0),18),_e((-.165,-.09,.034),(.05,.085,.036),(0,0,0),18),_e((.165,-.09,.034),(.05,.085,.036),(0,0,0),18)],.011,9,bodyc)
    def headc(x,y,z,nx,ny,nz):
        z-=.56; y+=.07; s=sst(.1,.8,math.sin(abs(x)*62+1.2))*sst(.03,.11,z)*sst(.12,.0,y); s=max(s,sst(.2,.8,math.sin(z*70+abs(x)*20))*sst(.12,.17,abs(x))*.8); c=mixc(base,dk,s*.8); w=sst(.115,.05,math.hypot(x*1.0,(z+.075)*1.15))*sst(-.05,-.1,y); w=max(w,sst(.022,.006,abs(x))*sst(-.05,-.1,y)*sst(.12,.06,z)); c=mixc(c,wh,w); e=sst(.12,.15,z)*sst(-.25,-.6,ny); return mixc(c,pk,e*.9)
    h=melt('cat_head',[_e((0,-.07,.56),(.19,.16,.155),(0,0,0),36),_e((-.075,-.15,.505),(.075,.07,.062),(0,0,0),24),_e((.075,-.15,.505),(.075,.07,.062),(0,0,0),24),_e((0,-.185,.512),(.045,.035,.035),(0,0,0),18),cone((-.115,-.055,.715),.078,.15,(0,-.30,0),.55),cone((.115,-.055,.715),.078,.15,(0,.30,0),.55)],.0095,7,headc,(0,-.03,.45),9000)
    eyes('cat',h,(0,-.198,.585),.077,(.041,.024,.047),'#8ecb52')
    n=melt('cat_nose',[_e((0,-.222,.538),(.019,.012,.013),(0,0,0),16)],0,0,'#d9736c',(0,-.03,.45)); par(h,n)
    for k in(-1,1):
        for j in range(3): w=melt('cat_w',[cap((k*.07,-.212,.515-.010*j),(k*.25,-.17,.535-.03*j),.0022,.0010,7)],0,0,'#fff8ee',(0,-.03,.45)); par(h,w)
    export('cat',[b,h])
# ---- toys ---------------------------------------------------------------------------------------------
def limbs(n,cl,sh,hip,ar,al,lr,ll,col,foot=None):
    r=[]
    for k,s in((-1,'L'),(1,'R')):
        a=melt(f'{n}_arm{s}',[cap((k*sh[0],sh[1],sh[2]),(k*(sh[0]+al*.32),sh[1]-.02,sh[2]-al),ar*.86,ar)],.012,6,col,(k*sh[0],sh[1],sh[2]),2600); l=melt(f'{n}_leg{s}',[cap((k*hip[0],hip[1],hip[2]),(k*hip[0]*1.08,hip[1]-.02,hip[2]-ll),lr,lr*.98),_e((k*hip[0]*1.1,hip[1]-.055,hip[2]-ll-.005),(lr*1.05,lr*1.45,lr*.8),(0,0,0),20)],.012,7,foot or col,(k*hip[0],hip[1],hip[2]),3000); r+=[a,l]
    return r
def seam(n,pts,col,parent,r=.0045):
    o=melt(n,[cap(a,b,r,r,5) for a,b in zip(pts,pts[1:])],0,0,col,tuple(parent.location)); par(parent,o); return o
def bear():
    br,li,dk=L('#a9683a'),L('#e9c08c'),L('#7a4522')
    bc=lambda x,y,z,a,b,c:mixc(br,li,sst(.155,.125,math.hypot(x*.95,(z-.33)*.85))*sst(-.05,-.35,b))
    b=melt('bear_body',[_e((0,0,.33),(.205,.18,.225),(0,0,0),36),_e((0,-.01,.25),(.215,.19,.15),(0,0,0),30)],.013,8,bc,(0,0,.16))
    hc=lambda x,y,z,a,b,c:mixc(mixc(br,li,sst(.118,.09,math.hypot(x,(z-.625)*1.25))*sst(-.14,-.18,y)),li,sst(.085,.06,math.hypot(abs(x)-.18,(z-.86)))*sst(-.1,-.5,b))
    h=melt('bear_head',[_e((0,0,.70),(.235,.205,.205),(0,0,0),40),_e((0,-.17,.63),(.105,.085,.08),(0,0,0),28),_e((-.18,.01,.86),(.085,.05,.085),(0,0,0),26),_e((.18,.01,.86),(.085,.05,.085),(0,0,0),26)],.012,7,hc,(0,0,.53),9000)
    eyes('bear',h,(0,-.185,.73),.088,(.032,.02,.036)); n=melt('bear_nose',[_e((0,-.258,.665),(.036,.02,.025),(0,0,0),20)],0,0,'#3a1d12',(0,0,.53)); par(h,n)
    seam('bear_m',[(0,-.258,.645),(0,-.252,.615),(-.028,-.243,.598),(-.052,-.228,.604)],'#3a1d12',h,.0055); seam('bear_m2',[(0,-.252,.615),(.028,-.243,.598),(.052,-.228,.604)],'#3a1d12',h,.0055)
    pat=melt('bear_patch',[rbox((.10,-.172,.42),(.09,.012,.085),.01,(.15,0,.45))],0,0,'#d6493a',(0,0,.16)); par(b,pat)
    bow=melt('bear_bow',[_e((-.075,-.165,.535),(.07,.03,.045),(0,.25,0),20),_e((.075,-.165,.535),(.07,.03,.045),(0,-.25,0),20),_e((0,-.18,.535),(.028,.028,.03),(0,0,0),16),cap((-.02,-.18,.52),(-.07,-.195,.42),.018,.024,6),cap((.02,-.18,.52),(.075,-.195,.43),.018,.024,6)],.009,3,'#d6322c',(0,0,.53),2500); par(b,bow)
    fc=lambda x,y,z,a,q,c:mixc(br,li,sst(.6,.9,-q)*sst(.12,.05,z)); L4=limbs('bear',0,(.185,0,.45),(.115,-.01,.17),.068,.20,.078,.075,lambda *a:br,fc); export('bear',[b,h]+L4)
def bunny():
    cr,pk,wh=L('#f3dfc6'),L('#f0a5a4'),L('#fffaf0')
    def dr(x,y,z,a,b,c): dot=((round(x/.055)*.055-x)**2+(round((z-.3)/.055)*.055-(z-.3))**2)**.5<.012; return (L('#fff6df') if dot else L('#4f9fb5')) if z<.45 else cr
    b=melt('bunny_body',[_e((0,0,.32),(.165,.15,.20),(0,0,0),32),cone((0,0,.25),.225,.30,(0,0,0),.92,.11)],.011,8,dr,(0,0,.14),8000)
    col=melt('bunny_collar',[_e((-.06,-.115,.475),(.075,.03,.042),(.3,.35,0),18),_e((.06,-.115,.475),(.075,.03,.042),(.3,-.35,0),18)],.008,3,'#fffaf0',(0,0,.14),1500); par(b,col)
    hc=lambda x,y,z,a,q,c:mixc(mixc(cr,wh,sst(.10,.07,math.hypot(x,(z-.60)*1.2))*sst(-.1,-.15,y)),pk,sst(.045,.02,math.hypot(abs(x)-.135,z-.615))*sst(-.08,-.12,y)*.75)
    h=melt('bunny_head',[_e((0,0,.665),(.20,.175,.18),(0,0,0),36),_e((-.045,-.145,.605),(.062,.05,.05),(0,0,0),20),_e((.045,-.145,.605),(.062,.05,.05),(0,0,0),20)],.011,7,hc,(0,0,.50),7000)
    eyes('bunny',h,(0,-.162,.70),.08,(.027,.018,.036)); n=melt('bunny_nose',[_e((0,-.198,.635),(.02,.012,.014),(0,0,0),16)],0,0,'#d96a72',(0,0,.5)); par(h,n)
    for k,s in((-1,'L'),(1,'R')):
        e=melt(f'bunny_ear{s}',[_e((k*.085,.015,.97),(.052,.026,.18),(0,k*.10,0),26)],.009,4,lambda x,y,z,a,q,c,k=k:mixc(cr,pk,sst(.032,.018,abs(x-k*.085-(z-.97)*k*.10))*sst(.14,.10,abs(z-.97))*sst(-.2,-.6,q)),(k*.075,.01,.815),2500); par(h,e)
    t=melt('bunny_tail',[_e((0,.17,.22),.055,(0,0,0),18)],0,0,'#fffaf0',(0,0,.14)); par(b,t); export('bunny',[b,h]+limbs('bunny',0,(.135,0,.42),(.085,-.01,.15),.047,.19,.058,.065,lambda *a:cr))
def robot():
    te,dk,re,go,st=L('#4fb3a4'),L('#26433f'),L('#e2503a'),L('#f4bf45'),L('#c9d3d3')
    b=melt('robot_body',[rbox((0,0,.33),(.36,.26,.34),.045)],0,0,lambda *a:te,(0,0,.15))
    def ad(n,parts,c,p,v=0): o=melt(n,parts,v,0,c,tuple(p.location)); par(p,o); return o
    ad('robot_pan',[rbox((0,-.128,.35),(.25,.02,.20),.02)],'#fff2d2',b)
    for i,c in enumerate(('#e2503a','#f4bf45','#3f86c4')): ad(f'robot_b{i}',[_e((-.075+.075*i,-.142,.285),(.021,.014,.021),(0,0,0),18)],c,b)
    ad('robot_dial',[_e((0,-.140,.385),(.062,.012,.05),(0,0,0),28)],'#ffffff',b); nd=melt('robot_needle',[cap((0,-.156,.365),(0,-.156,.418),.0055,.003,5)],0,0,'#e2503a',(0,-.156,.365)); par(b,nd)
    for x in(-.155,.155):
        for z in(.19,.47): ad('robot_r',[_e((x,-.128,z),(.013,.009,.013),(0,0,0),12)],'#dfe7e6',b)
    bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=.06,location=(0,0,.52)); ad('robot_neck',[C.object],'#aab7b7',b)
    h=melt('robot_head',[rbox((0,0,.68),(.31,.24,.24),.05)],0,0,lambda *a:te,(0,0,.55)); ad('robot_face',[rbox((0,-.118,.685),(.245,.02,.155),.025)],'#1d2f33',h)
    for k,s in((-1,'L'),(1,'R')):
        e=melt(f'robot_eye{s}',[_e((k*.062,-.13,.70),(.035,.012,.035),(0,0,0),24)],0,0,'#ffe9a0',(k*.062,-.13,.70)); par(h,e)
        bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=.04,location=(k*.17,0,.68),rotation=(0,pi/2,0)); ad('robot_ear',[C.object],'#e2503a',h)
    ad('robot_mouth',[cap((-.045,-.131,.635),(.045,-.131,.635),.008,.008,7)],'#ffe9a0',h); ad('robot_ant',[cap((0,0,.79),(0,0,.89),.008,.007,5)],'#c9d3d3',h); bl=melt('robot_bulb',[_e((0,0,.91),.03,(0,0,0),18)],0,0,'#ff6a4a',(0,0,.91)); par(h,bl)
    k2=melt('robot_key',[cap((0,.13,.36),(0,.20,.36),.012,.012,4),_e((-.045,.21,.36),(.045,.012,.035),(0,0,0),18),_e((.045,.21,.36),(.045,.012,.035),(0,0,0),18)],0,0,'#f4bf45',(0,.13,.36)); par(b,k2); r=[]
    for k,s in((-1,'L'),(1,'R')):
        a=melt(f'robot_arm{s}',[cap((k*.195,0,.44),(k*.235,-.02,.24),.03,.03,6),_e((k*.195,0,.44),.045,(0,0,0),18),rbox((k*.238,-.03,.20),(.07,.07,.055),.018)],0,0,lambda x,y,z,a,q,c:re if z<.235 else st,(k*.195,0,.44)); l=melt(f'robot_leg{s}',[cap((k*.09,0,.17),(k*.09,0,.07),.036,.036,5),rbox((k*.09,-.03,.035),(.12,.19,.07),.025)],0,0,lambda x,y,z,a,q,c:re if z<.072 else st,(k*.09,0,.17)); r+=[a,l]
    export('robot',[b,h]+r)
def duck():
    ye,li,orr=L('#ffc726'),L('#ffe27a'),L('#f07a22')
    b=melt('duck_body',[_e((0,.02,.20),(.17,.21,.145),(0,0,0),36),_e((0,-.10,.24),(.12,.10,.11),(0,0,0),26),cone((0,.21,.30),.075,.16,(-1.0,0,0),.8)],.011,9,lambda x,y,z,a,q,c:mixc(ye,li,sst(.2,.05,z)*.6),(0,0,.08))
    h=melt('duck_head',[_e((0,-.10,.44),(.135,.13,.125),(0,0,0),34),cap((0,-.08,.56),(.01,-.05,.60),.018,.010,5)],.010,6,lambda *a:ye,(0,-.09,.33)); eyes('duck',h,(0,-.198,.47),.062,(.021,.015,.028))
    bk=melt('duck_beak',[_e((0,-.245,.425),(.062,.055,.020),(0.1,0,0),22)],0,0,lambda *a:orr,(0,-.09,.33)); par(h,bk); bj=melt('duck_jaw',[_e((0,-.232,.405),(.048,.045,.013),(0,0,0),18)],0,0,'#d9641a',(0,-.20,.408)); par(h,bj); r=[]
    for k,s in((-1,'L'),(1,'R')): w=melt(f'duck_arm{s}',[_e((k*.165,.03,.215),(.03,.115,.07),(.25,0,0),22)],.009,3,lambda *a:mixc(ye,orr,.12),(k*.155,-.04,.25),1600); f=melt(f'duck_leg{s}',[_e((k*.065,-.04,.02),(.05,.08,.018),(0,0,0),18),cap((k*.065,0,.10),(k*.065,-.01,.02),.014,.014,4)],0,0,lambda *a:orr,(k*.065,0,.10)); r+=[w,f]
    export('duck',[b,h]+r)
def elephant():
    bl,li,pk=L('#8fa9d6'),L('#c3d3f0'),L('#f0a9b4')
    b=melt('elephant_body',[_e((0,.02,.34),(.215,.20,.21),(0,0,0),36)],.013,7,lambda x,y,z,a,q,c:mixc(bl,li,sst(.14,.1,math.hypot(x,z-.32))*sst(-.1,-.4,q)),(0,0,.16)); h=melt('elephant_head',[_e((0,-.03,.70),(.205,.19,.19),(0,0,0),38),_e((-.07,-.15,.63),(.075,.06,.06),(0,0,0),20),_e((.07,-.15,.63),(.075,.06,.06),(0,0,0),20)],.012,8,lambda x,y,z,a,q,c:mixc(bl,pk,sst(.045,.015,math.hypot(abs(x)-.125,z-.645))*sst(-.1,-.16,y)*.8),(0,0,.52),7000)
    tr=melt('elephant_trunk',[cap((0,-.19,.68),(0,-.27,.58),.052,.046,6),cap((0,-.27,.58),(0,-.285,.47),.046,.037,6),cap((0,-.285,.47),(0,-.34,.42),.037,.034,5)],.009,6,lambda *a:bl,(0,-.18,.67),3000); par(h,tr); eyes('elephant',h,(0,-.198,.755),.088,(.024,.017,.032))
    for k,s in((-1,'L'),(1,'R')): e=melt(f'elephant_ear{s}',[_e((k*.29,.03,.72),(.135,.028,.155),(0,0,k*.25),28)],.011,4,lambda x,y,z,a,q,c,k=k:mixc(bl,pk,sst(.105,.08,math.hypot(x-k*.29,(z-.72)*.85))*sst(-.2,-.6,q)),(k*.17,.02,.74),3000); par(h,e)
    ht=melt('elephant_hat',[cone((0,.0,.955),.085,.17,(0,0,0),1),_e((0,0,1.045),.026,(0,0,0),14)],0,0,lambda x,y,z,a,q,c:L('#f4bf45') if z>1.02 or math.sin(z*75)>0 else L('#e2503a'),(0,0,.52)); par(h,ht); export('elephant',[b,h]+limbs('elephant',0,(.19,0,.44),(.115,0,.18),.066,.18,.08,.08,lambda *a:bl))
for n in (which or ['cat','bear','bunny','robot','duck','elephant']): 
    for o in list(D.objects): D.objects.remove(o)
    globals()[n]()
    if 'look' in os.environ:
        pass
