import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(11)
preload('Lantern_01','tea_set_01','throw_pillows_01','wooden_crate_01','vintage_binocular','boombox','wicker_basket_01','vintage_oil_lamp','painted_wooden_stool')
PAL=((.94,.72,.43),(.84,.61,.34),(1.0,.83,.56),(.76,.53,.30),(.93,.66,.39),(.90,.72,.48))
stone=pbr('stone','plastered_wall_04',.8,attr='col',tintf=.95,rough=.85,nor=1.6,hsv=(.5,0,1.42),disp=.035); mortar=mat('mortar','#8f7550',.95,bump=.5,var=.15)
plain=pbr('plain','plastered_wall_04',.6,tint='#f0cf96',rough=.85,nor=1.3,hsv=(.5,0,1.25),disp=.03); floor=pbr('floor','clay_floor_001',.55,tint='#e0a877',hsv=(.5,.6,1.7),rough=.85,disp=.01)
turq=pbr('turq','wood_peeling_paint_weathered',1.1,tint='#3fd0c6',hsv=(.5,.1,3.2),rough=.5); woodb=mat('woodb','#7b4a2a',.6,var=.3,varscale=6,bump=.3); iron=mat('iron','#2b2826',.45,.8); brass=mat('brass','#e0a43c',.25,1,bump=.06,bscale=90)
leaf=leafmat('leaf','#4d8a26'); grape=leafmat('grape','#5d9a2b',.5); jas=leafmat('jas','#fffaf0',.4,.6); gera=leafmat('gera','#e8231c',.4,.5); bark=mat('bark','#6d5139',.9,bump=.8,var=.3); far=leafmat('far','#4b6b30',.2)
terra=mat('terra','#c4673a',.8,var=.18,bump=.25); glass=mat('glass','#ffffff',.03,trans=1,ior=1.3); tank=mat('tank','#d9d2c4',.5,var=.1); dome=mat('dome','#f3e6cc',.7); hillm=mat('hill','#b9b070',.95,attr='col'); ts=mat('ts','#efd9b4',.85,attr='col'); td=mat('td','#3b4a58',.4); tg=mat('tg','#3a4650',.2,emit='#ffb45a',es=3.4); tg.cycles.emission_sampling='NONE'
bulb=mat('bulb','#fff1d0',.2,emit='#ffcf8a',es=22); bulb.cycles.emission_sampling='NONE'; flame=mat('flame','#fff1d0',.2,emit='#ffb45a',es=30)
def fab(n,c,p=None,c2='#fff',sc=6): # woven cloth with a simple printed pattern
    m=mat(n,c,.95,sheen=.35,bump=.35,bscale=260); T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); co=T.n('ShaderNodeTexCoord'); mp=T.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,)*3; T.l(co.outputs['Object'],mp.inputs[0])
    if p=='stripe': t=T.n('ShaderNodeTexWave',bands_direction='X',wave_profile='SAW'); t.inputs['Scale'].default_value=1; o=t.outputs[1]
    elif p=='check': t=T.n('ShaderNodeTexChecker'); t.inputs['Scale'].default_value=1; o=t.outputs[1]
    elif p=='dots': t=T.n('ShaderNodeTexVoronoi'); t.inputs['Randomness'].default_value=0; o=t.outputs[0]
    else: return m
    T.l(mp.outputs[0],t.inputs[0]); r=T.n('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=lin(c2); r.color_ramp.elements[1].color=lin(c); r.color_ramp.elements[1].position=.28 if p=='dots' else .5; 
    if p=='stripe':
        for q,cc in((.12,c),(.3,c2),(.36,'#f2b134'),(.44,c2)): e=r.color_ramp.elements.new(q); e.color=lin(cc)
    T.l(o,r.inputs[0]); T.l(r.outputs[0],b.inputs['Base Color']); return m
def soft(name,size,loc,m,rot=(0,0,0),puff=.35,wr=.02,id=0,tuft=False):
    """stuffed cloth: a box that bulges, with wrinkles"""
    n=36; V=[];F=[]; sx,sy,sz=size
    for side in(0,1):
        for j in range(n+1):
            for i in range(n+1):
                u,v=i/n*2-1,j/n*2-1; e=(1-abs(u)**(5 if tuft else 3.2))**.5*(1-abs(v)**(5 if tuft else 3.2))**.5; h=sz/2*(e**(.55 if tuft else .8)); h*=1+puff*.3*(1-u*u)*(1-v*v)*(0 if tuft else 1)
                if tuft: h-=.16*sz*max(0,math.cos(u*pi*4)*math.cos(v*pi*3))**6*e
                w=wr*(mn.noise((u*3.1+loc[0],v*3.1,side*5+loc[1]))+.5*mn.noise((u*8,v*8+loc[0],side*3)))*e; V.append((u*sx/2*(1-.05*(1-e)),v*sy/2*(1-.05*(1-e)),(h+w)*(1 if side else -1)))
    k=(n+1)**2
    for j in range(n):
        for i in range(n): q=j*(n+1)+i; F.append((q+k,q+k+1,q+k+n+2,q+k+n+1)); F.append((q,q+n+1,q+n+2,q+1))
    return new(name,mesh(name,V,F),m,loc,rot,id=id,smooth=True)
new('g',mesh('g',[(-9,-9,0),(9,-9,0),(9,4.4,0),(-9,4.4,0)],[(0,1,2,3)]),floor)
F0=frame((-4.4,4.4,0),0); wall('par',11.6,.78,F0,[],stone,mortar,rng,pal=PAL,course=.25,blen=.46,thick=.3,id=1)
F1=frame((5.4,4.6,0),math.radians(-90)); wall('par2',9,.78,F1,[],stone,mortar,rng,pal=PAL,course=.25,blen=.46,thick=.3)
# the little stair room
S=frame((-6.6,3.0,0),math.radians(8)); os_=[dict(u=2.0,z=.02,w=1.0,h=1.95,arch=True)]; wall('st',3.1,2.65,S,os_,stone,mortar,rng,pal=PAL,id=2); door(S,os_[0],turq,iron,id=3); S2=frame(S@Vector((3.1,0,0)),math.radians(98)); wall('st2',2.6,2.65,S2,[],stone,mortar,rng,pal=PAL,id=2)
lathe('tank',[(.001,0),(.62,0),(.65,.05),(.65,.95),(.55,1.08),(.2,1.16),(.18,1.22),(.001,1.23)],tank,tuple(S@Vector((1.0,1.2,2.95))),40,id=4); 
for q in((.5,.8),(1.5,.8),(.5,1.7),(1.5,1.7)): cyl('tl',.03,.35,tuple(S@Vector((*q,2.65))),iron,n=8)
an=S@Vector((2.5,1.0,2.7)); cyl('ant',.018,1.9,tuple(an),iron,n=8)
for i,w in enumerate((.9,.75,.6,.5,.42)): tube('an',[tuple(an+Vector((-w/2,0,1.25+i*.13))),tuple(an+Vector((w/2,0,1.25+i*.13)))],.008,iron)
q=tuple(S@Vector((2.85,-.28,1.95))); gl('Lantern_01',q,height=.36,id=9); light('POINT',(q[0],q[1]-.05,q[2]+.18),None,24,'#ffffff',.05,'lamp')
# rug, mattress, cushions
rug=imgmat('rug','D:/interactive-desktop/art/tex/rug.png','D:/interactive-desktop/art/tex/rug_h.png',.95,.004,.3); RM=frame((-.55,.55,.012),math.radians(-7)); 
V=[];FF=[]; nx,ny=60,44
for j in range(ny+1):
    for i in range(nx+1): u,v=(i/nx-.5)*5.0,(j/ny-.5)*3.5; V.append((u,v,.008+.006*mn.noise((u*2,v*2,1))))
for j in range(ny):
    for i in range(nx): q=j*(nx+1)+i; FF.append((q,q+1,q+nx+2,q+nx+1))
ro=put(new('rug',mesh('rug',V,FF),rug,id=5,smooth=True),RM); uvset(ro,lambda c:(c.x/5+.5,c.y/3.5+.5))
fr=[]; 
for i in range(150):
    for s in(-1,1): y=-1.75+i*3.5/149; fr.append(((s*2.5,y,.012),(s*(2.62+rng.uniform(0,.03)),y+rng.normal(0,.012),.006)))
Vf=[];Ff=[]
for p,q in fr: k=len(Vf); d=.007; Vf.extend([(p[0],p[1]-d,p[2]),(p[0],p[1]+d,p[2]),(q[0],q[1]+d,q[2]),(q[0],q[1]-d,q[2])]); Ff.append((k,k+1,k+2,k+3))
put(new('fr',mesh('fr',Vf,Ff),mat('frm','#f3e2c0',.9)),RM)
M=lambda x,y,z:tuple(RM@Vector((x,y,z))); rz=math.radians(-7)
soft('mat',(2.7,1.45,.26),M(-.95,.65,.14),fab('mf','#c8372f','stripe','#fbeed2',2.4),(0,0,rz),wr=.02,tuft=True,id=6); soft('mat2',(2.62,1.4,.2),M(-.95,.66,.33),fab('mf2','#1f7f86',None),(0,0,rz),wr=.02,tuft=True,id=6)
# a folded summer blanket with an embroidered look
soft('bl',(1.02,1.42,.09),M(-.02,.62,.47),fab('bf','#f4d9a0','check','#e2683c',9),(0,.02,rz+.05),wr=.05,id=6)
for p,s,m,r in(((-1.95,1.05,.62),(.62,.42,.2),fab('c1','#e2503a','dots','#ffe9b8',15),(1.05,.1,rz+.2)),((-1.45,1.15,.60),(.56,.42,.2),fab('c2','#f2b134','stripe','#fff3d8',7),(1.1,-.1,rz-.1)),((-1.78,.62,.52),(.58,.42,.2),fab('c3','#3f77b8','dots','#fff3d8',15),(.35,.1,rz+.9)),((-.85,1.2,.60),(.52,.42,.19),fab('c4','#8f3f8a','check','#f7cfe0',11),(1.12,.05,rz-.25))): soft('cu',s,M(*p),m,r,wr=.03,id=7)
# tray with tea and watermelon
gl('painted_wooden_stool',M(1.25,.55,0),.3,height=.34,width=1,id=8) if False else None
T=M(1.3,.35,0); cyl('tb',.34,.05,(T[0],T[1],.24),woodb,n=48,bev=.012); [tube('leg',[(T[0]+.1*math.cos(k),T[1]+.1*math.sin(k),.25),(T[0]+.28*math.cos(k),T[1]+.28*math.sin(k),0)],.02,woodb) for k in(0.4,2.5,4.6)]
lathe('tray',[(.001,.0),(.44,.0),(.47,.012),(.495,.045),(.505,.045),(.48,.004),(.44,-.008),(.001,-.008)],brass,(T[0],T[1],.305),64,id=10)
gl('tea_set_01',(T[0]-.13,T[1]+.08,.312),.7,height=.15,id=10,only=['teapot','cup']); print('tea',[ (n,[round(v,2) for v in me.vertices[0].co]) for n,me,mw in __import__('common')._cache['tea_set_01']])
red=mat('red','#ff2d2f',.35,sss=.25,sssr=(.5,.08,.05),bump=.25,bscale=70,emit='#ff2d2f',es=.03); wht=mat('wht','#f2ffd9',.5); grn=mat('grn','#1f7a34',.35,var=.45,varscale=14); seed=mat('seed','#170c08',.25)
def slice_(loc,rot,R=.17,t=.045):
    n=20; V=[];F=[];mi=[]
    def ring(r0,r1,m):
        k=len(V)
        for i in range(n+1):
            a=pi*i/n; 
            for r in(r0,r1):
                for y in(-t/2,t/2): V.append((r*math.cos(a),y,-r*math.sin(a)))
        for i in range(n):
            b=k+i*4
            for q in((b,b+4,b+6,b+2),(b+1,b+3,b+7,b+5),(b+2,b+6,b+7,b+3),(b,b+1,b+5,b+4)): F.append(q); mi.append(m)
    ring(.001,R*.84,0); ring(R*.84,R*.92,1); ring(R*.92,R,2); me=mesh('sl',V,F); o=new('melon',me,None,loc,rot,id=11)
    for m in(red,wht,grn): me.materials.append(m)
    me.polygons.foreach_set('material_index',mi)
    for i in range(9): a=pi*(.12+.76*((i*.618)%1)); r=R*(.35+.4*((i*.37)%1)); [put(ball('sd',.0062,(0,0,0),seed,(1,.5,1.6),seg=8),o.matrix_basis.copy() if False else Matrix.LocRotScale(Vector(loc),__import__('mathutils').Euler(rot),None),(r*math.cos(a),s*t/2,-r*math.sin(a))) for s in(-1,1)]
plate=(T[0]+.12,T[1]-.2,.312); lathe('pl',[(.001,.004),(.12,.004),(.17,.022),(.175,.026),(.168,.016),(.12,-.002),(.001,-.002)],mat('chn','#fdf6e8',.15,coat=.5),plate,48,id=11)
for i,(x,y,r) in enumerate(((-.03,-.02,.25),(.0,.04,-.1),(.035,.09,.15))): slice_((plate[0]+x,plate[1]+y,plate[2]+.165),(math.radians(-24),0,r),R=.15)
# lantern on the floor, and the jar of fireflies
Lp=M(.5,-.42,0); gl('Lantern_01',Lp,.5,height=.62,id=9); light('POINT',(Lp[0],Lp[1],.30),None,48,'#ffffff',.07,'lamp'); flame.cycles.emission_sampling='NONE'; fo=ball('fl',.026,(Lp[0],Lp[1],.27),flame,(1,1,1.9),seg=16); fo.visible_diffuse=False; grp(fo,'lamp'); q=S@Vector((2.85,-.28,1.95)); fq=ball('fl',.018,(q[0],q[1],q[2]+.16),flame,(1,1,1.9),seg=16); fq.visible_diffuse=False; grp(fq,'lamp')
Cp=(2.75,-.12,0); gl('wooden_crate_01',Cp,.35,height=.40,id=12); Jp=(2.72,-.12,.40); lathe('jar',[(.001,.004),(.115,.004),(.13,.02),(.134,.06),(.134,.25),(.12,.29),(.098,.315),(.098,.345),(.09,.345),(.09,.31),(.114,.285),(.126,.25),(.126,.06),(.118,.022),(.001,.016)],glass,Jp,56,id=13)
lathe('lid',[(.001,.35),(.1,.35),(.103,.34),(.103,.372),(.095,.38),(.001,.38)],mat('lid','#d8b04a',.35,.9),Jp,40,id=13); tube('twine',[(Jp[0]+.102*math.cos(t),Jp[1]+.102*math.sin(t),Jp[2]+.325) for t in np.linspace(0,6.28,20)],.006,mat('tw','#c9a36a',.9),id=13)
light('POINT',(Jp[0],Jp[1],Jp[2]+.17),None,9,'#ffffff',.06,'jar')
gl('vintage_binocular',M(1.95,1.0,0),2.2,width=.34,id=14); gl('boombox',(-3.55,1.7,.0),.42,width=.62,id=15); gl('wicker_basket_01',M(-2.75,-.75,0),.2,width=.5,id=16)
# pots along the parapet
def pot(p,h,r,fl,id,n=260,tall=.32,lsz=.085):
    lathe('pot',[(1e-4,0),(r*.68,0),(r*.72,.02),(r*.95,h*.8),(r*1.06,h*.8),(r*1.08,h),(r*.95,h),(r*.92,h*.85),(1e-4,h*.85)],terra,p,40,id=id); v=rng.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); v[:,2]=abs(v[:,2]); leaves('pl',np.array(p)+[0,0,h*.9]+v*np.array([r*1.5,r*1.5,tall])*rng.uniform(.4,1,(n,1)),v+[0,0,.2],lsz,leaf,rng,wid=.9,id=id)
    if fl: nf=24; c=np.array(p)+[0,0,h*.95]+v[:nf]*np.array([r*1.5,r*1.5,tall*1.25]); c=np.repeat(c,14,0)+rng.normal(0,.028,(nf*14,3)); leaves('plf',c,rng.normal(0,1,(nf*14,3))+[0,-.5,.4],.045,fl,rng,wid=.9,id=id)
for x,h,r,f in((-3.0,.2,.13,gera),(-2.45,.24,.15,None),(-1.9,.2,.13,jas),(1.2,.22,.14,gera),(1.75,.26,.16,jas),(2.35,.2,.12,None)): pot((x,4.52,.88),h,r,f,17)
pot((4.55,3.5,0),.5,.27,jas,17,420,.5); pot((3.7,3.85,0),.38,.2,gera,17); pot((-3.6,3.6,0),.44,.23,gera,17,320,.4)
# vine pergola on the right with hanging grapes
for p in((3.0,2.2),(5.1,2.2),(3.0,4.1),(5.1,4.1)): box('post',(.11,.11,2.75),(p[0],p[1],1.37),woodb,bev=.012)
for y in(2.2,4.1): box('beam',(2.9,.1,.14),(4.0,y,2.78),woodb,bev=.012)
for i in range(7): box('sl',(.07,2.6,.09),(2.85+i*.4,3.1,2.9),woodb,bev=.01)
P=[];N=[]
for i in range(5200): x,y=rng.uniform(2.5,5.6),rng.uniform(1.7,4.6); e=.5+.5*math.sin(x*3.1)*math.cos(y*2.7); P.append((x,y,2.98+rng.normal(0,.09)+.12*e-(rng.exponential(.16) if y<1.95 or x<2.8 else 0))); N.append((rng.normal(0,.8),-.6,rng.normal(-.2,.5)))
leaves('vine',np.array(P),np.array(N),.17,grape,rng,wid=.95,droop=.5,id=18,shape=(0,.8,1,.7,0)); vine('v2',[[(3.0,2.15,0),(3.06,2.1,1.0),(2.95,2.1,1.9),(3.05,2.1,2.9)]],rng,grape,bark,260,.13,.12,id=18)
gm=mat('gr','#5b2a72',.3,sss=.3,sssr=(.4,.1,.5),coat=.2); gm2=mat('gr2','#a8c84a',.3,sss=.3,sssr=(.4,.5,.1),coat=.2)
gb=ball('gb',1,(0,0,-50),gm,seg=14).data; gb2=ball('gb2',1,(0,0,-50),gm2,seg=14).data
for k,(x,y) in enumerate(((3.25,2.05),(3.85,2.0),(4.55,2.1),(3.5,2.9),(4.2,3.1),(4.95,2.05))):
    for i in range(34): t=(i/34); r=.075*(1-t*.8); an_=i*2.4; new('g',gb if k%2 else gb2,None,(x+r*math.cos(an_),y+r*math.sin(an_),2.66-t*.24),scale=.021,id=18)
# bulbs over the terrace
def garland(p,q,n,sag):
    pts=[Vector(p).lerp(Vector(q),t)+Vector((0,0,-sag*4*t*(1-t))) for t in np.linspace(0,1,n)]; tube('wire',[tuple(x) for x in pts],.006,iron)
    for x in pts[1:-1]: ball('bl',.034,tuple(x-Vector((0,0,.055))),bulb,(1,1,1.2),seg=12,id=9)
garland(tuple(S@Vector((3.1,.1,2.7))),(3.0,2.15,2.75),14,.42); garland((3.0,2.1,2.72),(5.2,2.1,2.72),8,.16); light('POINT',(-.6,2.2,2.3),None,42,'#ffffff',.6,'lamp'); light('POINT',(4.0,2.6,2.3),None,26,'#ffffff',.4,'lamp')
for o in D.objects:
    if o.type=='MESH' and any(m and m.name=='bulb' for m in o.data.materials): grp(o,'lamp')
# the town around, below and up the hill
n0=len(D.objects); town(rng,ts,td,tg,(0,16,-9.5),330,120,85,.17,dome,lambda x,y:y>17,far); hills(hillm,120,20,520,-1,2.1); hills(hillm,230,34,900,-3,5.7,depth=200)
# a slim minaret with a lit balcony
cyl('mn',1.0,13,(-15,44,-6),ts,.9,n=24); cyl('mb',1.5,.5,(-15,44,4.6),ts,n=24); cyl('mn2',.8,3.0,(-15,44,5),ts,.7,n=24); lathe('mc',[(.9,0),(.8,.5),(.45,1.3),(.1,2.0),(.05,2.8),(.001,2.9)],mat('mt','#3f8f86',.4),(-15,44,8),24); cyl('ml',1.3,.12,(-15,44,5.15),tg,n=24)
for o in list(D.objects)[n0:]:
    if o.name.startswith(('tl','ml')): grp(o,'town')
D.meshes['mn'].color_attributes.new('col','FLOAT_COLOR','POINT'); 
for nm in('mn','mb','mn2'):
    me=D.meshes[nm]; at=me.color_attributes.get('col') or me.color_attributes.new('col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.tile([.62,.5,.34,1],len(me.vertices)).astype(np.float32))
print('BUILT',len(D.objects),flush=True)
world(1.0,'sky','#dfeaff','#ffffff'); light('SUN',(-4.5,3.6,5.2),(0,0,0),4.6,'#ffffff',math.radians(1.6),'sun')
camera((.35,-4.6,1.68),(.25,4,1.98),23)
render('roof',spp,pct)
