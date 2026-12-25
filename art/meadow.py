import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(31); preload('Lantern_01','wicker_basket_01')
def H(x,y): return .10*math.sin(x*.55+.6)*math.cos(y*.4)+.16*mn.noise((x*.22,y*.22,3))+max(0,y-3)*.022+.9*math.exp(-((x+9)**2/60+(y-20)**2/90))+1.5*math.exp(-((x-13)**2/80+(y-30)**2/160))
gr=mat('gr','#5f8a2c',.95,var=.35,varscale=2.2,bump=.6,bscale=20); grass=leafmat('grass','#6f9f2e',.5,.5); grassd=leafmat('grassd','#a8a24a',.45,.6); red=leafmat('red','#ee1c12',.55,.45); blk=mat('blk','#150c12',.6); stemm=mat('stem','#4f7d2c',.6); whitep=leafmat('whitep','#fffdf2',.45,.6); yel=mat('yel','#ffc414',.6); yelp=leafmat('yelp','#ffd21c',.5,.5); pur=leafmat('pur','#9a6be0',.5,.6)
bark=mat('bark','#7a6048',.95,bump=1.0,bscale=14,var=.35); olive=leafmat('olive','#7f9a62',.25,.4); oak=leafmat('oak','#5a8f2a',.45,.4); woodb=mat('woodb','#8a5a34',.6,var=.25,bump=.2); iron=mat('iron','#2b2826',.45,.8)
# terrain
nx,ny=150,150; V=[];F=[]
for j in range(ny):
    for i in range(nx): t=j/(ny-1); y=-6+t*t*96; w=9+max(0,y+6)*1.25; x=(i/(nx-1)-.5)*2*w; V.append((x,y,H(x,y)))
for j in range(ny-1):
    for i in range(nx-1): k=j*nx+i; F.append((k,k+1,k+nx+1,k+nx))
new('terr',mesh('terr',V,F),gr,smooth=True,id=1)

def clump(n,h,r,m,seed,lean=.35):
    q=np.random.default_rng(seed); P=np.stack([q.normal(0,r,n),q.normal(0,r,n),np.zeros(n)],1); N=np.stack([q.normal(0,lean,n),q.normal(0,lean,n),np.ones(n)],1); o=leaves('cl',P,N,h,m,q,wid=.075,jit=.12,bend=.45,shape=(.7,1,.8,.45,0),cols=((.55,1.35),)); me=o.data; D.objects.remove(o); return me
G=[clump(44,.20,.10,grass,s) for s in range(5)]+[clump(22,.27,.08,grassd,9)]
def join(obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    C.view_layer.objects.active=obs[0]
    for o in obs:
        if o.type=='CURVE': C.view_layer.objects.active=o; bpy.ops.object.convert(target='MESH')
    C.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=C.object; me=o.data; D.objects.remove(o); return me
def petal_ring(n,R,h,m,seed,cup=.55,wid=1.25,z=0,jit=.07):
    q=np.random.default_rng(seed); A=np.arange(n)/n*2*pi+q.uniform(0,1); N=np.stack([np.cos(A),np.sin(A),np.full(n,cup)],1); return leaves('pt',np.tile([[0,0,z]],(n,1)).astype(float),N,R,m,q,wid=wid,jit=jit,bend=-.45,shape=(.35,.95,1.08,.92,.45),cols=((.8,1.2),))
def poppy(seed,h=.42,open_=.5):
    q=np.random.default_rng(seed); top=(q.normal(0,.05),q.normal(0,.05),h); st=tube('s',[(0,0,0),(top[0]*.3,top[1]*.3,h*.4),(top[0]*.8,top[1]*.8,h*.8),top],.0055,stemm,res=1); r1=petal_ring(4,.085,0,red,seed,open_); r2=petal_ring(4,.078,0,red,seed+50,open_+.35); c=ball('c',.017,(0,0,.012),blk,(1,1,.8),seg=10); 
    for o in(r1,r2,c): o.location=top; o.rotation_euler=(q.normal(0,.25)-.15,q.normal(0,.25),0)
    C.view_layer.update(); return join([st,r1,r2,c])
def daisy(seed,h=.26,m=whitep,R=.032,n=11):
    q=np.random.default_rng(seed); top=(q.normal(0,.03),q.normal(0,.03),h); st=tube('s',[(0,0,0),(top[0]*.4,top[1]*.4,h*.5),(top[0]*.8,top[1]*.8,h*.8),top],.0032,stemm,res=1); r1=petal_ring(n,R,0,m,seed,.12,.42); c=ball('c',R*.36,(0,0,.004),yel,(1,1,.6),seg=8)
    for o in(r1,c): o.location=top; o.rotation_euler=(q.normal(0,.25)-.25,q.normal(0,.25),0)
    C.view_layer.update(); return join([st,r1,c])
PO=[poppy(i,.36+.05*i,.35+.13*i) for i in range(5)]; DA=[daisy(20+i) for i in range(3)]+[daisy(30,.2,yelp,.03,8),daisy(31,.3,pur,.024,7)]
def scatter(ms,n,y0,y1,pw,smin,smax,idn,cond=None,spread=1.12,grow=0):
    for _ in range(n):
        t=rng.random()**pw; y=y0+(y1-y0)*t; x=rng.uniform(-1,1)*(2.2+(y+4.4)*.80)*spread
        if cond and not cond(x,y): continue
        s=rng.uniform(smin,smax)*(1+grow*t); o=D.objects.new('i',ms[rng.integers(len(ms))]); C.scene.collection.objects.link(o); o.location=(x,y,H(x,y)-.01); o.rotation_euler=(rng.normal(0,.08),rng.normal(0,.08),rng.uniform(0,6.28)); o.scale=(s,s,s*rng.uniform(.85,1.2)); o.pass_index=idn
path=lambda x,y: abs(x-(-.9+1.5*math.sin(y*.16+.3)+y*.03))<.36+.012*y
patch=lambda x,y,f,s,th: mn.noise((x*f,y*f,s))>th
scatter(G,9500,-2.6,11,1.35,.7,1.25,2,lambda x,y:not path(x,y) or rng.random()<.05); scatter(G,7000,9,48,1.6,1.1,1.8,2,lambda x,y:not path(x,y),grow=.9)
scatter(PO,3300,-2.5,14,1.45,.75,1.15,3,lambda x,y:not path(x,y) and patch(x,y,.33,1,-.16)); scatter(PO,2300,12,52,1.4,1.2,1.9,3,lambda x,y:patch(x,y,.12,2,.0),grow=1.0)
scatter(DA,5200,-2.9,13,1.5,1.0,1.7,4,lambda x,y:not path(x,y) and patch(x,y,.4,7,-.14)); scatter(DA,1100,12,40,1.4,1.4,2.2,4,lambda x,y:patch(x,y,.15,8,.05),grow=1)
# the big tree with a strong branch for a swing (the swing itself is alive in the page)
B=(4.15,4.1); bz=H(*B); tube('tr',[(B[0]+.05,B[1],bz-.2,2.1),(B[0]-.02,B[1],bz+.5,1.35),(B[0]+.10,B[1]+.05,bz+1.4,1.12),(B[0]-.05,B[1],bz+2.3,1.05),(B[0]+.1,B[1]+.1,bz+3.4,.8),(B[0]+.2,B[1]+.1,bz+4.6,.5)],.27,bark,id=5,res=6)
br=[[(B[0],B[1],bz+2.35,1.1),(3.2,3.95,bz+2.9,.8),(2.2,3.85,bz+3.05,.65),(1.0,3.8,bz+3.12,.42),(.2,3.8,bz+3.3,.2)],[(B[0],B[1],bz+2.7,1),(5.2,4.4,bz+3.5,.7),(6.4,4.6,bz+4.0,.4)],[(B[0],B[1],bz+3.2,.9),(3.3,4.8,bz+4.2,.6),(2.3,5.3,bz+4.9,.3)],[(B[0]+.1,B[1],bz+3.6,.8),(4.6,3.4,bz+4.7,.5),(5.2,2.9,bz+5.3,.25)]]
for b in br: tube('br',b,.15,bark,id=5,res=4)
P=[];N=[]
for cx,cy,cz,r,k in((2.05,4.0,3.62,.62,2600),(1.35,3.9,3.92,.50,1700),(.55,3.8,3.55,.40,1100),(.15,3.8,3.30,.24,420),(2.75,3.8,3.22,.42,1100),(2.9,4.3,4.25,.80,3700),(2.0,4.6,4.62,.62,2300),(3.6,4.0,4.95,.85,4200),(4.7,4.2,5.2,1.0,5200),(5.5,4.2,4.25,.72,3000),(6.3,4.4,4.75,.85,3400),(6.9,4.5,3.95,.55,1500),(5.0,3.3,4.6,.62,2400),(3.3,3.5,3.75,.45,1300),(6.0,3.9,3.55,.42,1000)):
    v=rng.normal(0,1,(k,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); P.append(np.array([cx,cy,cz+bz-.25])+v*r*(rng.uniform(.35,1.0,(k,1))**.6*1.12)*np.array([1.12,1,.80])); N.append(v+[0,0,-.25])
leaves('oak',np.concatenate(P),np.concatenate(N),.15,oak,rng,wid=.6,droop=.3,id=5)
gl('Lantern_01',(1.22,3.7,bz+1.92),.3,height=.44,id=9); tube('lh',[(1.22,3.7,bz+2.32),(1.22,3.76,bz+3.12)],.008,iron,id=9); light('POINT',(1.22,3.64,bz+2.10),None,60,'#ffffff',.08,'lamp')
# dry stone terraces and olive trees on the slope
st=mat('st','#cbb48c',.9,attr='col',bump=.4,bscale=8); PAL=((.62,.44,.24),(.52,.37,.20),(.72,.54,.31),(.44,.32,.18))
def dry(x0,y0,x1,y1,h=.62,n=3):
    L=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); V=[];F=[];cc=[]
    for r in range(n):
        u=0
        while u<L:
            w=rng.uniform(.22,.55); hh=h/n; x=x0+math.cos(a)*(u+w/2); y=y0+math.sin(a)*(u+w/2); z=H(x,y)+hh*(r+.4); s=(w*.52,.17,hh*.56); k=len(V); q=rng.normal(0,.03,(8,3)); R=a+rng.normal(0,.08)
            for m_,(p1,p2,p3) in enumerate(((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-.88,-.85,1),(.88,-.85,1),(.88,.85,1),(-.88,.85,1))): X,Y,Z=p1*s[0],p2*s[1],p3*s[2]; V.append((x+X*math.cos(R)-Y*math.sin(R)+q[m_][0],y+X*math.sin(R)+Y*math.cos(R)+q[m_][1],z+Z+q[m_][2]))
            F+=[(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7),(k+4,k+5,k+6,k+7)]; cc+=[np.array(PAL[rng.integers(4)])*rng.uniform(.8,1.15)]*8; u+=w+.01
    o=new('dry',mesh('dry',V,F,np.array(cc)),st,id=6); b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=2
dry(-9,9,-2.6,11.5); dry(-16,16,-4,20,.8); dry(5,14,16,12.5,.8); dry(3,22,20,24,.9); dry(-20,27,-3,31,.9)
def ol(x,y,s): tree('olv',(x,y,H(x,y)-.1),rng,bark,olive,h=2.6*s,r=1.35*s,n=3600,size=.17*s,blobs=11,trunk=.17*s,droop=.05,id=7)
for x,y,s in((-5.4,12.6,1.15),(-9.5,14,1.2),(-3.0,18.5,1.3),(8.5,16.5,1.4),(12.5,18,1.4),(-13,21.5,1.5),(-7.5,24,1.5),(4.5,25.5,1.5),(9.5,28,1.6),(16,27,1.6),(-17,33,1.7),(-9,35,1.7),(-1.5,33,1.6),(6,37,1.7),(14,38,1.8)): ol(x,y,s)
# a little stone watch hut and a far village
stone=pbr('stone','plastered_wall_04',.8,attr='col',tintf=.95,rough=.85,nor=1.6,hsv=(.5,0,1.42),disp=.035); mort=mat('mortar','#8f7550',.95); glow=mat('glow','#3a4650',.2,emit='#ffb45a',es=3); glow.cycles.emission_sampling='NONE'
K_=frame((-1.6,29.5,H(-.5,30)-.2),math.radians(8)); oh=[dict(u=1.5,z=.1,w=1.0,h=1.9,arch=True),dict(u=3.2,z=1.1,w=.6,h=.9,arch=True)]; wall('h1',4.4,3.0,K_,oh,stone,mort,rng,pal=((.94,.72,.43),(.84,.61,.34),(1.0,.83,.56)),course=.34,blen=.6,id=8); put(arched('gg',.6,.9,.02,glow,id=8),K_,(3.2,.2,1.1)); put(arched('gd',1.0,1.9,.05,woodb,id=8),K_,(1.5,.2,.1)); wall('h2',3.4,3.0,frame(K_@Vector((4.4,0,0)),math.radians(98)),[],stone,mort,rng,pal=((.94,.72,.43),(.84,.61,.34),(1.0,.83,.56)),course=.34,blen=.6,id=8); ball('dm',1.9,tuple(K_@Vector((2.2,1.7,3.0))),mat('dm','#f3e6cc',.7),(1,.9,.72),id=8)
ts=mat('ts','#efd9b4',.85,attr='col'); td=mat('td','#3b4a58',.4); town(rng,ts,td,glow,(24,88,3.2),70,56,30,.20,mat('dome','#f3e6cc',.7),lambda x,y:True,leafmat('far','#4b6b30',.2))
hm=mat('hill','#a8b468',.95,attr='col'); hills(hm,70,11,360,1,2.1); hills(hm,130,30,620,3,5.7,depth=160); hills(hm,260,52,1200,4,9.2,depth=260)
for o in D.objects:
    if o.type=='MESH' and any(m and m.name=='glow' for m in o.data.materials): grp(o,'lamp')
for o in D.objects: # spring hills, greener and a little darker than the summer ones used elsewhere
    if o.name.startswith('hill') and o.type=='MESH' and 'col' in o.data.attributes:
        a=o.data.attributes['col']; n=len(a.data)*4; v=np.empty(n,np.float32); a.data.foreach_get('color',v); v=v.reshape(-1,4); v[:,:3]*=np.array([.30,.46,.24]); a.data.foreach_set('color',v.ravel())
light('POINT',tuple(K_@Vector((3.2,-1.2,1.6))),None,60,'#ffffff',.2,'lamp'); gl('wicker_basket_01',(-1.05,1.05,H(-1.05,1.05)),.4,height=.30,id=10)
print('BUILT',len(D.objects),'bz',bz,'HPTS',{k:round(H(*k),3) for k in((-2.2,.6),(-1.05,1.05),(2.45,3.85),(-.9,-.5),(1.9,-1.4),(-2.6,-1.6),(.6,-.9))},'HUT',tuple(K_@Vector((2.2,1.7,3.0))),flush=True)
world(1.0,'sky','#dfeaff','#ffffff'); light('SUN',(-5.5,5.2,4.4),(0,0,0),5.2,'#ffffff',math.radians(1.4),'sun')
camera((0,-4.6,1.42),(.05,4,1.72),25)
render('meadow',spp,pct)
