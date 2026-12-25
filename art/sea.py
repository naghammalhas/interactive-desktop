# A small bay: a painted rowing boat, a jetty with a lantern, a sand castle, an old sea town with its lighthouse.
# Only the ground and the things on it are painted here. The water itself is alive in the page.
import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(12); preload('Lantern_01','lambis_shell','rock_07','rock_09','boulder_01','wicker_basket_01')
def shore(x): return 1.95+.42*math.sin(x*.42+.4)+.012*x*x
def base(x,y): # the same formula is used by the water shader
    s=y-shore(x); return .085*min(-s,3.2)+.03*max(-s-3.2,0) if s<0 else -(.085*s+.0045*s*s if s<14 else .085*14+.0045*196+.25*(s-14))
def H(x,y): d=max(0,min(1,(shore(x)-y)*.6)); return base(x,y)+d*(.035*mn.noise((x*.9,y*.9,2))+.018*mn.noise((x*2.6,y*2.6,5)))
sand=pbr('sand','dense_sand',.55,tint='#ffe2ae',tintf=.55,rough=.95,nor=.8,hsv=(.5,.95,1.75),disp=.012)
nx,ny=260,230; V=[];F=[]
for j in range(ny):
    t=j/(ny-1); y=-3.4+t**2.1*62
    for i in range(nx): w=6+max(0,y+3.4)*1.15; q=(i/(nx-1)-.5)*2; x=q*w; V.append((x,y,H(x,y)))
for j in range(ny-1):
    for i in range(nx-1): k=j*nx+i; F.append((k,k+1,k+nx+1,k+nx))
new('terr',mesh('terr',V,F),sand,smooth=True,id=1)
wood=pbr('wood','plank_flooring_02',.6,rough=.75,hsv=(.5,.55,1.25)); gray=mat('gray','#a48f74',.85,var=.3,varscale=5,bump=.5,bscale=26); rope=mat('rope','#d9bd8a',.95,bump=.6,bscale=90); iron=mat('iron','#2b2826',.45,.8)
# ---- rowing boat ----
paint=pbr('paint','wood_peeling_paint_weathered',.7,tintf=1,rough=.55,attr='col',hsv=(.5,.0,1.9),nor=.7); inner=mat('inner','#c08a52',.6,var=.25,varscale=6,bump=.25,bscale=30)
def boat(M,id):
    n=34; ks=7; L=1.62; out=[]
    def sec(u,v):
        b=(.62*(1-abs(u)**3.0*.98) if u>0 else .62*(1-.42*abs(u)**2.2)); sh=.50+.20*max(u,0)**2+.06*min(u,0)**2; ke=.02+.24*max(u,0)**4+.05*min(u,0)**4; an=v*pi/2
        return Vector((b*math.sin(an)**.78,u*L+(.10*v*max(u,0)**6),ke+(sh-ke)*(1-math.cos(an))**.86))
    cols=('#d9573b','#f7f1e2','#f7f1e2','#f7f1e2','#f7f1e2','#2a86c4','#1f6fae')
    V=[];F=[];Cc=[]
    for sd in(1,-1):
        for k in range(ks):
            for i in range(n+1):
                u=-1+2*i/n
                for q,off in((k/ks,.014),((k+1.12)/ks if k<ks-1 else 1,0)):
                    p=sec(u,q); V.append((sd*(p.x+off*(1-max(u,0)**8)),p.y,p.z)); Cc.append(np.array(lin(cols[k])[:3]))
            o=len(V)-2*(n+1)
            for i in range(n): f=(o+2*i,o+2*i+2,o+2*i+3,o+2*i+1); F.append(f if sd>0 else f[::-1])
    ob=new('hull',mesh('hull',V,F,np.array(Cc)),paint,id=id,smooth=False); so=ob.modifiers.new('s','SOLIDIFY'); so.thickness=.022; so.offset=-1; ob.matrix_world=M; out.append(ob)
    # inside skin, ribs, gunwale, seats, stern board
    V=[];F=[]
    for i in range(n+1):
        u=-.97+1.93*i/n
        for j in range(25): v=j/12-1; p=sec(u,abs(v)*.985); V.append((math.copysign(max(0,p.x-.03),v),p.y,p.z+.012))
    for i in range(n):
        for j in range(24): k=i*25+j; F.append((k,k+1,k+26,k+25))
    ob=new('in',mesh('in',V,F),inner,id=id,smooth=True); ob.matrix_world=M; out.append(ob)
    for sd in(1,-1): g=tube('gw',[(sd*sec(-1+2*i/16,1).x,sec(-1+2*i/16,1).y,sec(-1+2*i/16,1).z+.012) for i in range(17)],.026,mat('gw','#1c639c',.45),id=id); g.matrix_world=M
    for u in np.linspace(-.8,.72,8):
        g=tube('rib',[(max(0,abs(v)) and math.copysign(sec(u,abs(v)).x-.045,v),sec(u,abs(v)).y,sec(u,abs(v)).z+.02) for v in np.linspace(-.97,.97,13)],.013,inner,id=id); g.matrix_world=M
    for u,w in((-.72,.30),(-.12,.24),(.46,.22)): p=sec(u,.72); g=box('seat',(p.x*2-.02,w,.035),(0,0,0),inner,bev=.008,id=id); g.matrix_world=M@Matrix.Translation((0,p.y,p.z+.10))
    V=[(0,-L,sec(-1,0).z)]+[(sec(-1,abs(v)).x*(1 if v>0 else -1),-L-.004,sec(-1,abs(v)).z) for v in np.linspace(-1,1,21)]; ob=new('tr',mesh('tr',V,[(0,i,i+1) for i in range(1,21)],np.array([lin('#2a86c4')[:3]]*22)),paint,id=id); so=ob.modifiers.new('s','SOLIDIFY'); so.thickness=.03; ob.matrix_world=M
    for x,r in((-.20,.05),(.16,-.04)): g=tube('oar',[(x,-1.35,.50),(x+r,1.0,.60)],.021,inner,id=id); g.matrix_world=M; g=box('bl',(.13,.46,.016),(0,0,0),mat('bl','#f7f1e2',.5),bev=.006,id=id); g.matrix_world=M@Matrix.Translation((x-.02,-1.42,.495))
Bx,By=-2.75,1.55; Mb=Matrix.Translation((Bx,By,H(Bx,By)-.05))@Matrix.Rotation(math.radians(-24),4,'Z')@Matrix.Rotation(math.radians(7),4,'Y')@Matrix.Rotation(math.radians(-1),4,'X'); boat(Mb,5)
tube('rp',[tuple(Mb@Vector((0,1.62,.62))),(-1.75,3.0,.10),(-1.5,2.6,H(-1.5,2.6)+.02),(-1.15,2.75,H(-1.15,2.75)+.015),(-1.0,2.45,H(-1,2.45)+.015),(-1.25,2.35,H(-1.25,2.35)+.015)],.014,rope,id=5)
# ---- jetty with lantern ----
J0=Vector((5.0,2.1)); J1=Vector((3.6,13.2)); dv=(J1-J0); Lj=dv.length; an=math.atan2(dv.y,dv.x); zj=.66
for i in range(int(Lj/.175)):
    p=J0+dv*(i*.175/Lj); o=box('pl',(.158,1.45+rng.uniform(-.05,.07),.045),(p.x,p.y,zj+rng.normal(0,.004)),gray,(rng.normal(0,.008),rng.normal(0,.008),an+rng.normal(0,.012)),.006,id=6)
for s in(-.52,.52): q=Vector((-dv.y,dv.x)).normalized()*s; c=(J0+J1)/2+q; box('bm',(Lj,.10,.12),(c.x,c.y,zj-.085),gray,(0,0,an),.01,id=6)
for i in range(7):
    p=J0+dv*(i/6*.985+.005)
    for s in(-.72,.72): q=p+Vector((-dv.y,dv.x)).normalized()*s; top=zj+(.55 if i in(0,2,4,6) else .16); cyl('po',.075,top+3.2,(q.x,q.y,-3.2),gray,.068,id=6,n=16)
for s in(-.72,.72):
    P=[J0+dv*(i/6*.985+.005)+Vector((-dv.y,dv.x)).normalized()*s for i in(0,2,4,6)]
    for p,q in zip(P,P[1:]): m=(p+q)/2; tube('jr',[(p.x,p.y,zj+.46),((p.x+m.x)/2,(p.y+m.y)/2,zj+.31),(m.x,m.y,zj+.25),((q.x+m.x)/2,(q.y+m.y)/2,zj+.31),(q.x,q.y,zj+.46)],.017,rope,id=6)
lp=J0+dv*(.985+.005)+Vector((-dv.y,dv.x)).normalized()*.72; tube('arm',[(lp.x,lp.y,zj+.5),(lp.x,lp.y,zj+1.55),(lp.x-.10,lp.y,zj+1.72),(lp.x-.34,lp.y,zj+1.74)],.032,gray,id=7); LA=(lp.x-.32,lp.y,zj+1.16); gl('Lantern_01',LA,.3,height=.62,id=7); light('POINT',(LA[0],LA[1]-.03,LA[2]+.20),None,46,'#ffffff',.07,'lamp')
# ---- umbrella, towel, basket ----
Ux,Uy=2.75,1.15; uz=H(Ux,Uy); tilt=Matrix.Translation((Ux,Uy,uz-.1))@Matrix.Rotation(math.radians(-9),4,'Y')@Matrix.Rotation(math.radians(8),4,'X'); pole=cyl('pole',.022,2.05,(0,0,0),mat('pole','#fbf4e4',.4),id=12,n=14); pole.matrix_world=tilt
cr=mat('cr','#ee3f33',.75,sheen=.3); cw=mat('cw','#fff7e6',.75,sheen=.3)
V=[];F=[];mi=[]; seg=80; R=1.28; P8=[(0,1.0)]
for r in range(9):
    for i in range(seg): A=i/seg*2*pi; f=abs(math.sin(A*4)); rr=R*r/8*(1-.05*f*(r/8)**2); V.append((rr*math.cos(A),rr*math.sin(A),2.02-.44*(r/8)**1.75-.045*f*(r/8)**2))
for r in range(8):
    for i in range(seg): k=(i+1)%seg; F.append((r*seg+i,r*seg+k,(r+1)*seg+k,(r+1)*seg+i)); mi.append((i*8//seg)%2)
b0=len(V)
for i in range(seg): A=i/seg*2*pi; f=abs(math.sin(A*4)); rr=R*(1-.05*f)*1.0; V.append((rr*math.cos(A),rr*math.sin(A),2.02-.44-.045*f-.085-.035*abs(math.sin(A*12))))
for i in range(seg): k=(i+1)%seg; F.append((8*seg+i,8*seg+k,b0+k,b0+i)); mi.append((i*8//seg)%2)
me=mesh('umb',V,F); me.materials.append(cr); me.materials.append(cw); um=D.objects.new('umb',me); C.scene.collection.objects.link(um); um.pass_index=12; me.shade_smooth(); [setattr(p,'material_index',mi[p.index]) for p in me.polygons]; so=um.modifiers.new('s','SOLIDIFY'); so.thickness=.006; um.matrix_world=tilt; kb=ball('kb',.04,(0,0,2.05),cr,id=12); kb.matrix_world=tilt@Matrix.Translation((0,0,2.05))@Matrix.Translation((0,0,0)); kb.data.transform(Matrix.Identity(4))
tw=['#2a9fc0','#fff3da','#f5b83a','#fff3da','#ee6a4a','#fff3da']; tm=[mat('t%d'%i,c,.95,sheen=.6,bump=.4,bscale=160) for i,c in enumerate(tw)]
V=[];F=[];mi=[]; na,nb=48,20; Ta=math.radians(-14)
for i in range(na+1):
    for j in range(nb+1): u=(i/na-.5)*1.75; v=(j/nb-.5)*.86; x=3.05+u*math.cos(Ta)-v*math.sin(Ta); y=.15+u*math.sin(Ta)+v*math.cos(Ta); V.append((x,y,H(x,y)+.014+.012*math.sin(u*7+v*3)+.009*math.sin(v*13)))
for i in range(na):
    for j in range(nb): k=i*(nb+1)+j; F.append((k,k+nb+1,k+nb+2,k+1)); mi.append(i//4%6)
me=mesh('tow',V,F); [me.materials.append(m) for m in tm]; o=D.objects.new('tow',me); C.scene.collection.objects.link(o); o.pass_index=13; me.shade_smooth(); [setattr(p,'material_index',mi[p.index]) for p in me.polygons]
gl('wicker_basket_01',(3.72,.62,H(3.72,.62)),.5,height=.30,id=13)
# ---- sand castle, bucket and spade ----
wet=pbr('wet','dense_sand',1.6,tint='#f0c98a',tintf=.6,rough=.9,nor=1.2,hsv=(.5,1,1.35),disp=.01); cx,cy=1.32,.42; cz=H(cx,cy)
def tower(x,y,r,h,z=0): cyl('tw',r*1.12,h,(cx+x,cy+y,cz+z-.02),wet,r,id=8,n=40,bev=.012); [box('cr',(r*.42,r*.36,r*.42),(cx+x+math.cos(q)*r*.80,cy+y+math.sin(q)*r*.80,cz+z+h+r*.14),wet,(0,0,q),.01,id=8) for q in np.arange(6)/6*2*pi]
o=lathe('mound',[(1e-5,.07),(.30,.065),(.46,.03),(.60,-.03)],wet,(cx,cy,cz),48,id=8); tower(-.21,-.12,.095,.24); tower(.22,-.13,.095,.24); tower(-.19,.18,.095,.26); tower(.21,.17,.095,.26); tower(0,.03,.13,.42); lathe('cone',[(.135,0),(1e-5,.17)],wet,(cx,cy+.03,cz+.40),40,id=8)
for x0,y0,x1,y1 in((-.21,-.12,.22,-.13),(.22,-.13,.21,.17),(-.21,-.12,-.19,.18)): box('cw',(math.hypot(x1-x0,y1-y0),.07,.19),(cx+(x0+x1)/2,cy+(y0+y1)/2,cz+.08),wet,(0,0,math.atan2(y1-y0,x1-x0)),.012,id=8)
put(arched('gate',.10,.14,.02,mat('gate','#6d4a28',.95),id=8),Matrix.Translation((cx,cy-.165,cz+.01))); tube('fp',[(cx,cy+.03,cz+.55),(cx,cy+.03,cz+.86)],.0055,inner,id=8); me=mesh('fl',[(0,0,0),(.17,.01,-.05),(0,0,-.11)],[(0,1,2)]); new('fl',me,mat('fl','#ee3f33',.7),(cx,cy+.03,cz+.85),id=8)
for q in range(9): A=q/9*2*pi+.2; ball('sh',.020,(cx+math.cos(A)*.43,cy+math.sin(A)*.43,cz+.045),mat('shw%d'%q,('#fff1df','#f8c9b4','#e8b9c8')[q%3],.4),(1,1,.5),id=8,seg=12)
bu=mat('bu','#f6bd2b',.35,coat=.4); bx,by=1.98,.16; lathe('bucket',[(1e-5,0),(.095,0),(.135,.23),(.147,.235),(.147,.25),(.126,.25),(.088,.012),(1e-5,.012)],bu,(bx,by,H(bx,by)+.075),40,(math.radians(76),0,math.radians(28)),id=9); tube('hd',[(bx-.06,by-.13,H(bx,by)+.02),(bx+.12,by-.30,H(bx,by)+.02),(bx+.23,by-.10,H(bx,by)+.02)],.007,mat('hd','#ee3f33',.4),id=9)
sp=mat('sp','#2a86c4',.35,coat=.4); q=H(.86,-.02); tube('sh1',[(.86,-.02,q+.02),(.93,.02,q+.40)],.013,sp,id=9); box('sb',(.115,.014,.16),(.852,-.024,q-.01),sp,(0,-.18,.2),.005,id=9); tube('sh2',[(.885,.0,q+.40),(.93,.02,q+.425),(.975,.045,q+.40)],.013,sp,id=9)
# ---- shells, starfish, bottle, pebbles ----
gl('lambis_shell',(.62,-.62,H(.62,-.62)-.01),2.2,width=.23,id=10); gl('lambis_shell',(-1.55,1.9,H(-1.55,1.9)-.01),.7,width=.17,id=10)
st=mat('star','#f0702e',.8,bump=.9,bscale=90,var=.2,varscale=12)
def star(x,y,R,rot,m):
    V=[(0,0,R*.24)];F=[]; n=60
    for r in range(1,9):
        for i in range(n): A=i/n*2*pi; k=(.36+.64*(.5+.5*math.cos(A*5))**1.5); rr=R*k*r/8; V.append((rr*math.cos(A+rot),rr*math.sin(A+rot),R*.24*math.sqrt(max(0,1-(r/8)**2.2))*(.55+.45*k)-.002))
    for i in range(n): F.append((0,1+i,1+(i+1)%n))
    for r in range(7):
        for i in range(n): a=1+r*n+i; b=1+r*n+(i+1)%n; F.append((a,a+n,b+n,b))
    new('star',mesh('star',V,F),m,(x,y,H(x,y)+.004),id=14,smooth=True)
star(-1.95,-.42,.135,.3,st); star(.35,3.75,.15,1.1,st); star(-.9,5.2,.2,.5,mat('star2','#d9466a',.8,bump=.9,bscale=90))
gls=mat('gls','#cfeee0',.03,trans=.96,ior=1.32,spec=.6); bz_=H(.05,1.95); Mbo=Matrix.Translation((.05,1.95,bz_+.035))@Matrix.Rotation(math.radians(62),4,'Z')@Matrix.Rotation(math.radians(80),4,'Y')
o=lathe('bot',[(1e-5,0),(.052,0),(.058,.01),(.058,.17),(.045,.21),(.020,.245),(.019,.30),(.024,.305),(.024,.318),(.015,.318),(.014,.245),(.040,.205),(.052,.168),(.052,.012),(1e-5,.012)],gls,(0,0,0),40,id=11); o.matrix_world=Mbo; o=cyl('ck',.0165,.05,(0,0,0),mat('ck','#b98a55',.9),id=11,n=16); o.matrix_world=Mbo@Matrix.Translation((0,0,.29)); o=cyl('pp',.026,.15,(0,0,0),mat('pp','#fbeecb',.9),id=11,n=20); o.matrix_world=Mbo@Matrix.Translation((.008,0,.018)); o=cyl('rb',.0272,.018,(0,0,0),mat('rbn','#d8302a',.6),id=11,n=20); o.matrix_world=Mbo@Matrix.Translation((.008,0,.08))
pm=[mat('pb%d'%i,c,.6,var=.2) for i,c in enumerate(('#8f8a80','#c9b79a','#b88f74','#e9dcc6','#6f7d84'))]
for i in range(260):
    x=rng.uniform(-6,6); y=shore(x)+rng.normal(-.15,.75); r=rng.uniform(.008,.030)*(1.4 if rng.random()<.12 else 1); 
    if abs(x-.0)<1.6 and y<1.4: continue
    ball('p',r,(x,y,H(x,y)+r*.15),pm[rng.integers(5)],(1.25,rng.uniform(.8,1),.6),id=1,seg=10,rot=(0,0,rng.uniform(0,3)))
# ---- rocks ----
for n,x,y,h,r in(('boulder_01',-6.6,5.0,1.25,.5),('rock_07',-5.2,4.3,.55,1.2),('rock_09',-7.8,7.4,1.0,2.2),('rock_07',-4.6,6.3,.75,2.9),('boulder_01',9.0,8.5,1.5,2.5),('rock_09',7.4,5.6,.8,.4),('rock_07',7.9,3.9,.6,3.8),('rock_09',-9.5,11,1.6,4.2),('rock_07',.9,6.6,.38,.9),('rock_09',-1.9,7.8,.50,2.0),('boulder_01',12.5,14,2.0,1.1)): gl(n,(x,y,base(x,y)-.12),r,height=h+max(0,-base(x,y))*.9,id=15,tint=(.5,.75,1.1))
# ---- headland: old town by the sea and a lighthouse ----
ts=mat('ts','#f2dcb6',.85,attr='col'); td=mat('td','#3b4a58',.4); glow=mat('glow','#3a4650',.2,emit='#ffb45a',es=3); glow.cycles.emission_sampling='NONE'; hr=mat('hr','#b39a72',.95,var=.35,varscale=.12,bump=1,bscale=.5)
def head(cx_,cy_,a_,b_,h_,seed,m):
    V=[];F=[]; n=90; k=26
    for r in range(k+1):
        for i in range(n): A=i/n*2*pi; q=r/k; w=1+.13*mn.noise((math.cos(A)*2.2,math.sin(A)*2.2,seed)); rr=q*w; z=h_*(1-q**3.2)+1.6*mn.noise((cx_+a_*rr*math.cos(A),(cy_+b_*rr*math.sin(A))*.2,seed))*(q*.8)-(1.8 if r==k else 0); V.append((cx_+a_*rr*math.cos(A),cy_+b_*rr*math.sin(A),z))
    for r in range(k):
        for i in range(n): a=r*n+i; b=r*n+(i+1)%n; F.append((a,a+n,b+n,b))
    new('head',mesh('head',V,F),m,id=16,smooth=True)
head(-78,132,58,34,5.2,3,hr); town(rng,ts,td,glow,(-80,112,4.6),190,78,40,.22,mat('dome','#6fb0a4',.6),lambda x,y:True,leafmat('far','#4b6b30',.2),scale=1.25)
lw=mat('lw','#fff6e6',.6); lr=mat('lr','#d8402f',.6); X,Y=-31,117; zz=1.2
for i in range(5): cyl('lh',2.05-.17*i,2.9,(X,Y,zz+2.9*i),(lw,lr)[i%2],2.05-.17*(i+1),id=17,n=36,bev=.02)
cyl('lb',1.75,.35,(X,Y,zz+14.5),lw,id=17,n=36); gg=mat('lg','#ffdf9a',.2,emit='#ffd27a',es=9); cyl('lg',.95,1.7,(X,Y,zz+14.85),gg,id=17,n=24); lathe('lt',[(1.35,0),(1e-5,1.3)],lr,(X,Y,zz+16.5),36,id=17); head(-33,118,8,6,1.9,8,hr)
hm=mat('hill','#a8b468',.95,attr='col'); hills(hm,300,34,1500,0,4.4,depth=200)
for o in D.objects:
    if o.type=='MESH' and any(m and m.name in('glow','lg') for m in o.data.materials): grp(o,'lamp')
    if o.name.startswith('hill') and o.type=='MESH' and 'col' in o.data.attributes: pass
for o in D.objects: # hazy green hills across the bay
    if o.name.startswith('hill') and o.type=='MESH' and 'col' in o.data.attributes:
        a=o.data.attributes['col']; n=len(a.data)*4; v=np.empty(n,np.float32); a.data.foreach_get('color',v); v=v.reshape(-1,4); v[:,:3]*=np.array([.36,.50,.40]); a.data.foreach_set('color',v.ravel())
print('BUILT',len(D.objects),'BOAT',tuple(round(v,3) for v in Mb@Vector((0,.74,.62))),'LANTERN',LA,'HS',{k:round(H(*k),3) for k in((-.6,-.6),(1.32,.42),(.05,1.95),(2.0,-.8),(-1.95,-.42))},'BEAM',(X,Y,zz+15.7),'POSTS',[(round((J0+dv*(i/6*.985+.005)+Vector((-dv.y,dv.x)).normalized()*s).x,3),round((J0+dv*(i/6*.985+.005)+Vector((-dv.y,dv.x)).normalized()*s).y,3)) for i in(0,2,4) for s in(-.72,.72)],flush=True)
world(1.0,'sky','#dfeaff','#ffffff'); light('SUN',(-4.4,6.0,5.0),(0,0,0),5.0,'#ffffff',math.radians(1.2),'sun')
camera((0,-4.6,2.15),(0,5.4,1.02),25)
render('sea',spp,pct)
