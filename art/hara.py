import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(7)
stone=pbr('stone','plastered_wall_04',.8,attr='col',tintf=.95,rough=.85,nor=1.6,hsv=(.5,.0,1.42),disp=.035); mortar=mat('mortar','#8f7550',.95,bump=.5,var=.15)
plain=pbr('plain','plastered_wall_04',.8,tint='#f0cf96',rough=.8,nor=1.4,hsv=(.5,0,1.35),disp=.03)
PAL=((.94,.72,.43),(.84,.61,.34),(1.0,.83,.56),(.76,.53,.30),(.93,.66,.39),(.90,.72,.48))
turq=pbr('turq','wood_peeling_paint_weathered',1.1,tint='#3fd0c6',hsv=(.5,.1,3.2),rough=.5); blue=pbr('blue','wood_peeling_paint_weathered',1.3,tint='#4a9be0',hsv=(.5,.1,2.8),rough=.55); woodb=mat('woodb','#7b4a2a',.55,var=.25,bump=.2)
iron=mat('iron','#2b2826',.45,.8); glow=mat('glow','#3a4650',.15,emit='#ffb45a',es=2.6)
_t=NT(glow.node_tree); _b=next(x for x in glow.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); _c=_t.n('ShaderNodeTexCoord'); _w=_t.n('ShaderNodeTexWave',bands_direction='X'); _w.inputs['Scale'].default_value=5; _w.inputs['Distortion'].default_value=2.5; _r=_t.n('ShaderNodeMapRange'); _r.inputs['To Min'].default_value=1.1; _r.inputs['To Max'].default_value=3.6; _t.l(_c.outputs['Object'],_w.inputs[0]); _t.l(_w.outputs[1],_r.inputs[0]); _t.l(_r.outputs[0],_b.inputs['Emission Strength']); glow.cycles.emission_sampling='NONE'; glowf=mat('glowf','#3a4650',.2,emit='#ffb45a',es=2.4); glowf.cycles.emission_sampling='NONE'
dark=mat('dark','#31414e',.2)
leaf=leafmat('leaf','#4d8a26'); leafL=leafmat('leafL','#3f7d1d',.35,.3); bou=leafmat('bou','#e0187f',.5,.6); jas=leafmat('jas','#fffaf0',.4,.6); gera=leafmat('gera','#e8231c',.4,.5); bark=mat('bark','#6d5139',.9,bump=.8,var=.3); lemon=mat('lemon','#ffcf1a',.35,sss=.2,bump=.25,bscale=60)
terra=mat('terra','#c4673a',.8,var=.18,bump=.25); soil=mat('soil','#3b2719',1)
tstone=mat('ts','#efd9b4',.85,attr='col'); tdark=mat('td','#3b4a58',.4); dome=mat('dome','#f3e6cc',.7); hillm=mat('hill','#b9b070',.95,attr='col'); farleaf=leafmat('far','#4b6b30',.2)
preload('Lantern_01','wooden_crate_01','painted_wooden_stool','tea_set_01','watering_can_metal_01')
# left house ------------------------------------------------------------------
L=frame((-6.6,-4.2,0),math.radians(67)); # wall runs away from the viewer
ol=[dict(u=4.55,z=0.32,w=1.25,h=2.45,arch=True),dict(u=7.6,z=1.3,w=.95,h=1.5,arch=True),dict(u=4.6,z=3.9,w=1.05,h=1.6,arch=True),dict(u=7.5,z=3.9,w=.95,h=1.5,arch=True),dict(u=1.7,z=1.4,w=1.0,h=1.5,arch=True)]
wall('L',10.2,6.9,L,ol,stone,mortar,rng,pal=PAL); door(L,ol[0],turq,iron,id=2)
for i,o in enumerate(ol[1:]): window(L,o,woodb,dark,glow,id=3+i,shut=blue)
for i in range(2): put(box('step',(2.0-.3*i,.75-.3*i,.16),(0,0,0),plain,bev=.02),L,(4.55,-.3+.1*i,.08+.16*i))
# lantern by the door
def lantern(p,k=1,id=9):
    gl('Lantern_01',p,height=.42*k,id=id); light('POINT',(p[0],p[1],p[2]+.2*k),None,60*k,'#ffffff',.05,'lamp')
q=L@Vector((5.65,-.33,2.35)); put(box('br',(.03,.34,.03),(0,0,0),iron),L,(5.65,-.2,2.82)); lantern(q)
# centre house and the arch passage above the steps ---------------------------
Cn=frame((-2.75,5.1,0),math.radians(4)); oc=[dict(u=1.35,z=1.15,w=1.9,h=2.75,arch=True,frame=.26),dict(u=4.1,z=2.45,w=.9,h=1.4,arch=True)]
wall('C',5.6,4.85,Cn,oc,stone,mortar,rng,pal=PAL,thick=1.3); window(Cn,oc[1],woodb,dark,glow,id=7,shut=turq)
for i in range(7): put(box('stair',(2.9-.05*i,.36,.17),(0,0,0),plain,bev=.018),Cn,(1.35,-2.25+i*.33,.085+.165*i))
put(box('sidew',(.28,2.5,.55),(0,0,0),plain,bev=.03),Cn,(2.95,-1.15,.27)); put(box('sidew2',(.28,1.3,.6),(0,0,0),plain,bev=.03),Cn,(2.95,-.55,.8)); put(box('land',(3,3.2,.12),(0,0,0),plain,bev=.01),Cn,(1.35,1.3,1.1))
for i in range(6): put(box('stair2',(2.4,.4,.17),(0,0,0),plain,bev=.018),Cn,(1.35,3+i*.38,1.2+.17*i))
B2=frame((-3.4,9.2,1.2),math.radians(20)); wall('B2',4.2,5.2,B2,[dict(u=2.9,z=1.5,w=.8,h=1.3,arch=True)],stone,mortar,rng,pal=PAL); window(B2,dict(u=2.9,z=1.5,w=.8,h=1.3,arch=True),woodb,dark,glow,id=8,shut=blue)
light('POINT',Cn@Vector((1.35,.6,3.2)),None,55,'#ffffff',.08,'lamp')
# upper storey set back on the centre house
T=frame((-.4,7.2,4.85),math.radians(4)); ot=[dict(u=1.5,z=.5,w=.85,h=1.35,arch=True)]; wall('T',3.1,2.2,T,ot,stone,mortar,rng,pal=PAL); window(T,ot[0],woodb,dark,glow,id=10,shut=blue)
# right garden wall -------------------------------------------------------------
R=frame((3.0,4.6,0),math.radians(-58)); wall('R',9.5,1.95,R,[],stone,mortar,rng,pal=PAL,course=.3,blen=.62,thick=.42,id=12)
tree('lemon',(5.3,3.9,0),rng,bark,leafL,h=4.3,r=1.75,n=17000,size=.17,fruit=lemon,nf=75,fr=.068,id=14); 
# ground --------------------------------------------------------------------------
gr=pbr('gr','monastery_stone_floor',.36,tint='#ffe6bd',tintf=.75,hsv=(.5,.6,2.5),disp=.03,nor=1.3); new('g',mesh('g',[(-14,-14,0),(14,-14,0),(14,8,0),(-14,8,0)],[(0,1,2,3)]),gr)
new('g2',mesh('g2',[(-60,8,-1),(60,8,-1),(60,400,-1),(-60,400,-1)],[(0,1,2,3)]),hillm)
# chalk hopscotch, drawn a little crooked
chalk=[mat('ch%d'%i,c,.95) for i,c in enumerate(('#fff6ea','#ff9fb4','#8fd6ff','#ffe07a'))]
def line(p,q,m):
    n=9; tube('ck',[(p[0]+(q[0]-p[0])*t+rng.normal(0,.008),p[1]+(q[1]-p[1])*t+rng.normal(0,.008),.008) for t in np.linspace(0,1,n)],.013,m,id=16,res=1)
sq=[(0,0),(0,1),(-.5,2),(.5,2),(0,3),(-.5,4),(.5,4)]; s=.62; ox,oy=-.75,-3.2
for i,(x,y) in enumerate(sq):
    x=ox+x*s*1.03+y*.05; y=oy+y*s*1.03; m=chalk[i%4]
    for p,q in(((-.5,-.5),(.5,-.5)),((.5,-.5),(.5,.5)),((.5,.5),(-.5,.5)),((-.5,.5),(-.5,-.5))): line((x+p[0]*s*.96,y+p[1]*s*.96),(x+q[0]*s*.96,y+q[1]*s*.96),m)
def star(x,y,r,m):
    for i in range(5): a,b=pi/2+i*4*pi/5,pi/2+(i+1)*4*pi/5; line((x+r*math.cos(a),y+r*math.sin(a)),(x+r*math.cos(b),y+r*math.sin(b)),m)
star(1.25,-2.6,.26,chalk[3]); star(1.85,-1.7,.18,chalk[1])
for r,m in((.46,chalk[1]),(.4,chalk[3]),(.34,chalk[2])): tube('rb',[(1.6+r*math.cos(t),-3.7+r*math.sin(t),.008) for t in np.linspace(.1,pi-.1,14)],.014,m,id=16,res=1)
# plants ------------------------------------------------------------------------------
def pot(p,h=.36,r=.2,m=terra,fl=gera,id=20,n=260,lsz=.09,tall=.32,nf=26):
    lathe('pot',[(1e-4,0),(r*.68,0),(r*.72,.02),(r*.95,h*.8),(r*1.06,h*.8),(r*1.08,h),(r*.95,h),(r*.92,h*.85),(1e-4,h*.85)],m,p,40,id=id)
    v=rng.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); v[:,2]=abs(v[:,2]); P=np.array(p)+np.array([0,0,h*.9])+v*np.array([r*1.5,r*1.5,tall])*rng.uniform(.4,1,(n,1)); leaves('pl',P,v+[0,0,.2],lsz,leaf,rng,wid=.9,id=id)
    if fl:
        c=np.array(p)+np.array([0,0,h*.95])+v[:nf]*np.array([r*1.5,r*1.5,tall*1.25]); c=np.repeat(c,14,0)+rng.normal(0,.028,(nf*14,3)); leaves('plf',c,rng.normal(0,1,(nf*14,3))+[0,-.5,.4],.045,fl,rng,wid=.9,id=id)
def tin(p,col,id,s=1):
    m=mat('tin'+col,col,.35,.35,var=.2,varscale=8); r=.13*s; pot(p,.3*s,r,m,gera if col!='#d43c2a' else bou,id,190,.075,.26,20)
    lathe('band',[(r*.86,.09*s),(r*.905,.09*s),(r*.98,.2*s),(r*.94,.2*s)],mat('bd'+col,'#ffe9b0',.4,.2),p,40,id=id)
for u,v,h,r,i in((3.3,-.42,.42,.23,20),(2.75,-.5,.3,.17,21),(5.85,-.45,.46,.25,22)): pot(tuple(L@Vector((u,v,0))),h,r,id=i,fl=[gera,jas,bou][i-20])
for u,c,i in((6.6,'#2f8f5b',23),(7.05,'#e9b32e',24),(7.5,'#d43c2a',25)): tin(tuple(L@Vector((u,-.38,0))),c,i,1.05)
for u in(4.2,4.6,5.0): pot(tuple(L@Vector((u,-.2,3.92))),.2,.11,id=6,n=120,lsz=.07,tall=.2,nf=12)
W=lambda u,v,z:tuple(L@Vector((u,v,z)))
fr=tuple(L.to_3x3()@Vector((0,-1,0)))
vine('boug',[[W(6.0,-.1,6.9),W(5.9,-.35,6.2),W(5.7,-.32,5.3),W(5.95,-.3,4.2),W(6.0,-.28,3.3)],[W(6.4,-.1,7.0),W(6.5,-.35,6.3),W(6.35,-.32,5.0),W(6.5,-.3,3.6)],[W(6.8,-.1,7),W(7.6,-.3,6.6),W(8.6,-.3,6.2),W(9.2,-.3,5.2)],[W(6,-.1,7.05),W(5,-.3,6.75),W(3.9,-.32,6.6),W(3.2,-.3,6.0)],[W(5.7,-.1,7.0),W(5.3,-.3,6.2),W(5.25,-.3,5.6)]],rng,leaf,bark,700,.095,.17,bou,620,.062,id=26,front=fr)
WR=lambda u,v,z:tuple(R@Vector((u,v,z))); frR=tuple(R.to_3x3()@Vector((0,-1,0)))
vine('jas',[[WR(5.6,.2,1.9),WR(5.4,-.2,2.1),WR(5.3,-.25,1.5),WR(5.35,-.22,.8)],[WR(5.8,.1,2.05),WR(6.5,-.2,2.15),WR(6.7,-.25,1.5),WR(6.75,-.22,.9)],[WR(6.2,-.1,2.1),WR(6.1,-.27,1.5),WR(6.0,-.22,.65)],[WR(7,-.1,2.1),WR(7.6,-.27,1.7),WR(7.8,-.22,.9)]],rng,leaf,bark,900,.08,.15,jas,330,.042,id=27,front=frR)
pot(tuple(R@Vector((4.3,-.5,0))),.4,.22,id=28,fl=jas); pot(tuple(R@Vector((3.7,-.45,0))),.3,.16,id=28,fl=gera)
# things children leave outside

ballm=[mat('bm%d'%i,c,.35,coat=.4) for i,c in enumerate(('#e8332a','#fff3dd','#2f7fd0','#ffc929'))]
bo=ball('playball',.17,(1.75,-.75,.17),ballm[0],id=30,seg=48,rot=(.5,.4,.2))
for m in ballm[1:]: bo.data.materials.append(m)
for f in bo.data.polygons: f.material_index=[0,1,2,1,3,1][int((math.atan2(f.center.y,f.center.x)+pi)/(2*pi)*5.999)] if abs(f.center.z)<.155 else 1
gl('wooden_crate_01',tuple(R@Vector((2.5,-.65,0))),.3,height=.36,id=31); gl('painted_wooden_stool',(-3.0,-1.55,0),.4,height=.42,id=32); gl('tea_set_01',(-3.0,-1.55,.42),.5,width=.34,id=33); gl('watering_can_metal_01',tuple(L@Vector((2.2,-.6,0))),2.4,height=.36,id=34)
# laundry pole and hooks (the cloth itself is alive in the page)
P0=W(8.2,-.15,5.55); P1=(3.55,3.4,4.35); cyl('pole',.045,4.4,(3.55,3.4,0),woodb); 
# strings of bulbs
bulb=mat('bulb','#fff1d0',.2,emit='#ffcf8a',es=26); bulb.cycles.emission_sampling='NONE'
def garland(p,q,n,sag):
    pts=[Vector(p).lerp(Vector(q),t)+Vector((0,0,-sag*4*t*(1-t))) for t in np.linspace(0,1,n)]; tube('wire',[tuple(x) for x in pts],.007,iron)
    for x in pts[1:-1]: ball('bl',.042,tuple(x-Vector((0,0,.06))),bulb,(1,1,1.2),seg=12,id=9); cyl('bc',.018,.05,tuple(x-Vector((0,0,.03))),iron,n=8)
garland(W(3.0,-.1,5.35),(3.55,3.4,4.3),15,.75); garland((3.55,3.4,4.3),tuple(R@Vector((7.6,.1,4.4))),9,.4)
for x in(W(5,-1.6,4.2),(1.2,1.5,3.6)): light('POINT',x,None,75,'#ffffff',.3,'lamp')
# the town on the hill -------------------------------------------------------------------
town(rng,tstone,tdark,glowf,(8,24,-1.5),190,86,62,.26,dome,lambda x,y:True,farleaf); hills(hillm,95,24,420,8,2.1); hills(hillm,190,40,800,6,5.7,depth=200)
for o in D.objects:
    if o.type=='MESH' and any(m and m.name.startswith(('glow','bulb')) for m in o.data.materials): grp(o,'lamp')
# a big tree behind the viewer: only its shadow is seen, dappling the wall and the ground
tree('shade',(-4.6,-13.4,0),rng,bark,leafL,h=7.8,r=3.7,n=2300,size=.4,blobs=11,trunk=.16)
import collections; print('BUILT',len(D.objects),collections.Counter(o.name.split('.')[0] for o in D.objects).most_common(12),flush=True)
world(1.0,'sky','#dfeaff','#ffffff'); light('SUN',(-3.5,-8.6,4.7),(0,0,0),5.0,'#ffffff',math.radians(1.6),'sun')
camera((.55,-9.6,1.85),(.42,2.5,2.72),25)
import sys as _s
if "count" in argv(): _s.exit()
render('hara',spp,pct)
