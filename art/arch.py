# Old-city building blocks: stone walls laid block by block, arches, windows, plants, a hillside town.
from common import *
def halfw(o,z):
    """half width of an opening at height z (0 = not open there)"""
    if z<o['z'] or z>o['z']+o['h']: return 0
    r=o['w']/2; spring=o['z']+o['h']-r*o.get('rise',1)
    if not o.get('arch') or z<=spring: return r
    q=(z-spring)/(r*o.get('rise',1)); return r*math.sqrt(max(0,1-q*q))
def wall(name,W,H,M,ops,stone,mortar,rng,course=.27,blen=.5,gap=.012,depth=.09,pal=((1,.93,.80),(.93,.84,.68),(1,.96,.88),(.88,.78,.62),(.97,.86,.72)),id=0,cap=True,thick=.35):
    V=[];F=[];Cc=[]
    def block(u0,u1,z0,z1,d,c,t0=0,t1=0):
        b=.012+rng.uniform(0,.008); k=len(V); j=lambda:rng.normal(0,.004)
        a=[(u0,0,z0),(u1,0,z0),(u1+t1,0,z1),(u0+t0,0,z1)]; f=[(u0+b,-d,z0+b),(u1-b,-d,z0+b),(u1+t1-b,-d,z1-b),(u0+t0+b,-d,z1-b)]; m=[(u0,-d+b,z0),(u1,-d+b,z0),(u1+t1,-d+b,z1),(u0+t0,-d+b,z1)]
        for x,y,z in a+m+f: V.append((x+j(),y+j(),z+j()))
        for r in(0,4):
            for i in range(4): q=(i+1)%4; F.append((k+r+i,k+r+q,k+r+4+q,k+r+4+i))
        F.append((k+8,k+9,k+10,k+11)); g=rng.uniform(.82,1.12); Cc.extend([np.array(c)*g]*12)
    z=0; row=0
    while z<H-.05:
        ch=min(course*rng.uniform(.86,1.16),H-z); u=-rng.uniform(0,blen) if row%2 else -rng.uniform(0,.15)
        while u<W:
            L=blen*rng.uniform(.55,1.35); a,b=max(0,u),min(W,u+L); u+=L
            if b-a<.05: continue
            segs=[(a,b)]
            for o in ops:
                hw=max(halfw(o,z+.02),halfw(o,z+ch/2),halfw(o,z+ch-.02))
                if hw<=0: continue
                hw+=o.get('frame',.17); l,r=o['u']-hw,o['u']+hw; s2=[]
                for (p,q) in segs:
                    if q<=l or p>=r: s2.append((p,q)); continue
                    if p<l: s2.append((p,l))
                    if q>r: s2.append((r,q))
                segs=s2
            for p,q in segs:
                if q-p>.03: block(p+gap/2,q-gap/2,z+gap/2,z+ch-gap/2,depth*rng.uniform(.75,1.15),pal[rng.integers(len(pal))])
        z+=ch; row+=1
    for o in ops: # dressed stones around every opening
        fr=o.get('frame',.17); r=o['w']/2; ri=o.get('rise',1); sp=o['z']+o['h']-r*ri if o.get('arch') else o['z']+o['h']; z=o['z']
        while z<sp-.03:
            ch=min(.34,sp-z)
            for s in(-1,1): u0=o['u']+s*r; u1=o['u']+s*(r+fr); block(min(u0,u1),max(u0,u1),z+gap/2,z+ch-gap/2,depth*1.35,pal[2])
            z+=ch
        if o.get('arch'):
            n=max(7,int(pi*r/.2)|1)
            for i in range(n):
                k=len(V); a0,a1=pi*i/n+.02,pi*(i+1)/n-.02; d=depth*(1.7 if i==n//2 else 1.35); e=fr*(1.35 if i==n//2 else 1.05); P=[(o['u']+(r+q)*math.cos(t),sp+(r+q)*ri*math.sin(t)) for t,q in((a0,0),(a1,0),(a1,e),(a0,e))]
                for y in(.0,-d): V.extend([(p[0],y,p[1]) for p in P])
                for i2 in range(4): q=(i2+1)%4; F.append((k+i2,k+4+i2,k+4+q,k+q))
                F.append((k+4,k+5,k+6,k+7)); Cc.extend([np.array(pal[(i*2)%3])*rng.uniform(.9,1.1)]*8)
        else: block(o['u']-r-fr,o['u']+r+fr,sp,sp+.26,depth*1.4,pal[0])
        if o['z']>.3: block(o['u']-r-fr*1.2,o['u']+r+fr*1.2,o['z']-.13,o['z'],depth*2.1,pal[2])
    if cap: # coping stones
        u=0
        while u<W: L=min(.7,W-u); block(u,u+L-.01,H,H+.1,depth*1.9,pal[2]); u+=L
    me=mesh(name,V,F,np.array(Cc)); ob=new(name,me,stone,id=id); ob.matrix_world=M
    st=.05; nu,nz=int(W/st),int(H/st); V=[];F=[]; # mortar with real holes
    U,Z=np.meshgrid((np.arange(nu)+.5)*st,(np.arange(nz)+.5)*st); keep=np.ones(U.shape,bool)
    for o in ops: hw=np.vectorize(lambda z:halfw(o,z),otypes=[float])(Z[:,0])[:,None]; keep&=~(np.abs(U-o['u'])<hw+.02)
    for y in((0.,thick) if thick else (0.,)):
        ii=np.argwhere(keep); u=ii[:,1]*st; z=ii[:,0]*st; b=len(V); vv=np.stack([np.stack([u,np.full_like(u,y),z],1),np.stack([u+st,np.full_like(u,y),z],1),np.stack([u+st,np.full_like(u,y),z+st],1),np.stack([u,np.full_like(u,y),z+st],1)],1).reshape(-1,3); V.extend(map(tuple,vv)); F.extend([(b+4*i,b+4*i+1,b+4*i+2,b+4*i+3) for i in range(len(ii))])
    mo=new(name+'m',mesh(name+'m',V,F),mortar,id=id); mo.matrix_world=M
    V=[];F=[]
    def strip(ps):
        for p,q in zip(ps,ps[1:]): k=len(V); V.extend([(p[0],-.02,p[1]),(q[0],-.02,q[1]),(q[0],thick,q[1]),(p[0],thick,p[1])]); F.append((k,k+1,k+2,k+3))
    strip([(0,0),(0,H),(W,H),(W,0)])
    for o in ops:
        r=o['w']/2; ri=o.get('rise',1); sp=o['z']+o['h']-(r*ri if o.get('arch') else 0); ps=[(o['u']-r,o['z']),(o['u']-r,sp)]
        if o.get('arch'): ps+=[(o['u']-r*math.cos(t),sp+r*ri*math.sin(t)) for t in np.linspace(0,pi,20)]
        ps+=[(o['u']+r,sp),(o['u']+r,o['z']),(o['u']-r,o['z'])]; strip(ps)
    e=new(name+'e',mesh(name+'e',V,F),mortar,id=id); e.matrix_world=M; return ob
def frame(p,ang): return Matrix.Translation(p)@Matrix.Rotation(ang,4,'Z')
def put(o,M,loc=(0,0,0),rot=(0,0,0)):
    from mathutils import Euler
    o.matrix_world=M@Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*o.scale,1)); return o
def arched(name,w,h,t,m,rise=1,id=0,hole=0,arch=True):
    """flat arched panel facing -y, origin bottom centre"""
    r=w/2; sp=h-r*rise; ps=[(-r,0)]+([(-r*math.cos(a),sp+r*rise*math.sin(a)) for a in np.linspace(0,pi,24)] if arch else [(-r,h),(r,h)])+[(r,0)]; n=len(ps)
    V=[(x,-t/2,z) for x,z in ps]+[(x,t/2,z) for x,z in ps]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return new(name,mesh(name,V,F),m,id=id)
def door(M,o,wood,iron,id=0,glass=None,lampgroup=None):
    w,h=o['w'],o['h']; M=M@Matrix.Translation((o['u'],.2,o['z'])); put(arched('door',w-.02,h-.02,.05,wood,o.get('rise',1),id,arch=o.get('arch',False)),M)
    n=7
    for i in range(n+1): # planks: raised strips
        u=-w/2+w*i/n; zz=min(h-.05,h-(w/2*(1-math.sqrt(max(0,1-(u/(w/2))**2))) if o.get('arch') else 0)); put(box('pl',(.022,.02,max(.1,zz-.02)),(0,0,0),wood,bev=.006,id=id),M,(u,-.032,zz/2))
    for z in(.28,h*.45,h*.66): put(box('st',(w-.08,.03,.1),(0,0,0),wood,bev=.01,id=id),M,(0,-.05,z))
    for z in(.28,h*.45,h*.66):
        for i in range(9): put(ball('nail',.016,(0,0,0),iron,id=id,seg=10),M,(-w/2+.1+i*(w-.2)/8,-.07,z))
    put(lathe('ring',[(.06+.01*math.cos(a),.01*math.sin(a)) for a in np.linspace(0,2*pi,9)],iron,id=id,n=24),M,(w*.2,-.085,h*.52),(pi/2,0,0))
def window(M,o,wood,glassm,glow,id=0,shut=None,openang=2.72,bars=None):
    w,h=o['w'],o['h']; A=o.get('arch',False); M=M@Matrix.Translation((o['u'],.16,o['z'])); put(arched('glow',w,h,.01,glow,o.get('rise',1),id,arch=A),M,(0,.1,0))
    for u in(-w/2+.03,0,w/2-.03): zz=h-(w/2*(1-math.sqrt(max(0,1-(u/(w/2))**2))) if A else 0); put(box('fr',(.05,.05,zz),(0,0,0),wood,bev=.008,id=id),M,(u,0,zz/2))
    for z in(.03,h*.36,h*.66): put(box('fr',(w,.045,.045),(0,0,0),wood,bev=.008,id=id),M,(0,0,z))
    if shut:
        sh=h-(w/2 if A else 0)
        for s in(-1,1):
            N=M@Matrix.Translation((s*(w/2+.02),-.33,0))@Matrix.Rotation(s*openang,4,'Z'); ww=w/2
            put(box('sh',(ww,.03,sh),(0,0,0),shut,bev=.008,id=id),N,(-s*ww/2,0,sh/2))
            for i in range(int(sh/.07)-2): put(box('sl',(ww-.1,.018,.05),(0,0,0),shut,bev=.004,id=id),N,(-s*ww/2,-.02,.1+i*.07),(.5,0,0))
def vine(name,paths,rng,lm,sm,dens=900,size=.075,spread=.13,fl=None,fdens=0,fsize=.04,id=0,droop=.5,front=(0,-1,0)):
    P=[];N=[];FP=[]
    for pts in paths:
        p=np.array(pts,float); tube(name+'s',[tuple(x) for x in p],.012,sm,id=id); d=np.linalg.norm(np.diff(p,axis=0),axis=1); t=np.concatenate([[0],np.cumsum(d)]); n=int(t[-1]*dens); u=rng.uniform(0,t[-1],n); q=np.stack([np.interp(u,t,p[:,i]) for i in range(3)],1); clump=.55+.45*np.sin(u*5+rng.uniform(0,6)); q+=rng.normal(0,1,(n,3))*spread*clump[:,None]*np.array([1,.6,1]); P.append(q); N.append(rng.normal(0,.6,(n,3))+np.array(front))
        if fl: k=int(t[-1]*fdens); u=rng.uniform(0,t[-1],k); q=np.stack([np.interp(u,t,p[:,i]) for i in range(3)],1)+rng.normal(0,1,(k,3))*spread*.95*np.array([1,.5,1])+np.array(front)*spread*.7; FP.append(q)
    leaves(name,np.concatenate(P),np.concatenate(N),size,lm,rng,droop=droop,id=id,wid=.55)
    if fl:
        q=np.concatenate(FP); m=5; c=np.repeat(q,m,0); a=np.tile(np.arange(m)/m*2*pi,len(q))+np.repeat(rng.uniform(0,6,len(q)),m); f=np.array(front,float); s=np.cross(f,[0,0,1.]); s/=np.linalg.norm(s); d=np.cos(a)[:,None]*s+np.sin(a)[:,None]*np.array([0,0,1.])+f*.35
        leaves(name+'f',c,d,fsize,fl,rng,jit=.16,wid=.75,bend=.25,cols=((.8,1.2),),id=id)
def tree(name,base,rng,bark,lm,h=3,r=1.4,n=9000,size=.12,fruit=None,nf=30,fr=.05,id=0,blobs=14,droop=.25,trunk=.09):
    b=Vector(base); top=b+Vector((.1,.05,h*.5)); tube(name+'t',[(*b,1.5),(*(b+Vector((.06,-.03,h*.2))),1.1),(*(b+Vector((-.03,.03,h*.36))),.95),(*top,.8)],trunk,bark,id=id); ce=[]
    for i in range(blobs):
        a=i*2.4; q=math.sqrt((i+.5)/blobs); c=b+Vector((math.cos(a)*r*q*.8,math.sin(a)*r*q*.8,h*.62+rng.uniform(-.2,.5)*r*(1.1-q*.6))); ce.append(c); tube(name+'b',[(*top,1),(*(top.lerp(c,.5)+Vector((0,0,-.08))),.7),(*c,.3)],trunk*.45,bark,id=id)
    idx=rng.integers(0,blobs,n); v=rng.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); rad=r*.42*rng.uniform(.55,1.05,(n,1)); P=np.array([tuple(c) for c in ce])[idx]+v*rad*np.array([1,1,.8]); leaves(name,P,v+np.array([0,0,.1]),size,lm,rng,droop=droop,id=id,wid=.45)
    if fruit:
        for i in range(nf): c=ce[rng.integers(blobs)]; v=Vector(rng.normal(0,1,3)).normalized(); v.y=-abs(v.y); ball(name+'fr',fr*rng.uniform(.85,1.1),c+v*r*.42*.95+Vector((0,0,-.06)),fruit,(1,1,1.22),id=id,seg=16)
def town(rng,stone,dark,glow,origin=(0,28,0),n=170,wx=80,dy=70,rise=.24,dome=None,keep=lambda x,y:True,leaf=None,scale=1):
    """stacked flat-roof houses climbing a hill"""
    V=[];F=[];Cc=[];W=[];G=[]
    def cub(x,y,z,a,b,h,c,tgt,rot=0):
        k=len(tgt[0]); cs,sn=math.cos(rot),math.sin(rot)
        for dx,dy_,dz in((-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,-b,h),(a,-b,h),(a,b,h),(-a,b,h)): tgt[0].append((x+dx*cs-dy_*sn,y+dx*sn+dy_*cs,z+dz))
        tgt[1].extend([(k,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k,k+4,k+7),(k+4,k+5,k+6,k+7)]); tgt[2].extend([c]*8)
    A=(V,F,Cc); B=([],[],[]); L=([],[],[])
    hz=lambda x,y:origin[2]+max(0,(y-origin[1]))*rise+2.2*math.sin(x*.05+1)+.8*math.sin(x*.17+y*.1)
    for i in range(n):
        x=origin[0]+rng.uniform(-wx/2,wx/2); y=origin[1]+rng.uniform(0,1)**.9*dy
        if not keep(x,y): continue
        z=hz(x,y)-1; a,b=rng.uniform(1.6,3.4)*scale,rng.uniform(1.8,3)*scale; h=rng.uniform(3.4,7.5)*scale+1; rot=rng.normal(0,.12); g=rng.uniform(.34,.6); c=np.array([(1,.86,.62),(.97,.78,.52),(1,.9,.7),(.93,.74,.5),(1,.74,.55)][rng.integers(5)])*g
        cub(x,y,z,a,b,h,c,A,rot); cub(x,y,z+h,a+.08,b+.08,.18,c*.95,A,rot)
        if rng.random()<.45: cub(x+a*.3,y,z+h,a*.5,b*.5,rng.uniform(1.4,2.4),c*1.02,A,rot)
        if dome and rng.random()<.16: ball('dome',a*.62,(x,y,z+h+.1),dome,(1,1,.85),seg=24)
        if rng.random()<.3: cyl('tank',.42,.9,(x-a*.5,y-b*.4,z+h+.15),stone,n=12)
        cs,sn=math.cos(rot),math.sin(rot)
        for fl in range(int(h//2.1)):
            for wu in np.arange(-a+.6,a-.35,1.1):
                if rng.random()<.25: continue
                zz=z+1.7+fl*2.1; 
                if zz>z+h-.8: continue
                p=(x+wu*cs+(b+.01)*sn,y+wu*sn-(b+.01)*cs); cub(p[0],p[1],zz,.27*scale,.05,.72*scale,(1,1,1),L if rng.random()<.45 else B,rot)
    new('town',mesh('town',V,F,np.array(Cc)),stone); new('tw',mesh('tw',B[0],B[1]),dark); new('tl',mesh('tl',L[0],L[1]),glow)
    if leaf: # trees between houses
        P=[];N=[]
        for i in range(n//2):
            x=origin[0]+rng.uniform(-wx/2,wx/2); y=origin[1]+rng.uniform(0,1)*dy
            if not keep(x,y): continue
            v=rng.normal(0,1,(260,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); cyp=rng.random()<.35; R=rng.uniform(.9,1.7); P.append(np.array([x,y,hz(x,y)+(3 if cyp else 1.6)*1.1])+v*R*(np.array([.45,.45,2.3]) if cyp else np.array([1,1,.85]))); N.append(v)
        leaves('tt',np.concatenate(P),np.concatenate(N),.7,leaf,rng,wid=.8)
    return hz
def hills(m,y0,amp,wid,z0,seed,ny=40,nx=120,depth=120,attr=None):
    V=[];F=[];Cc=[]
    for j in range(ny):
        for i in range(nx):
            x=(i/(nx-1)-.5)*wid; q=j/(ny-1); y=y0+q*depth; e=math.sin(min(1,q*1.15)*pi/2)**1.3; z=z0+amp*e*(.62+.5*mn.noise((x*.012+seed,y*.008,seed)) +.16*mn.noise((x*.05,y*.03,seed))); V.append((x,y,z)); t=.5+.5*mn.noise((x*.03,z*.25,seed+3)); s=.78+.35*(abs(math.sin(z*1.15+mn.noise((x*.02,0,seed))*3))**.5); Cc.append(np.array([.62+.3*t,.6+.12*t,.36])*s)
    for j in range(ny-1):
        for i in range(nx-1): k=j*nx+i; F.append((k,k+1,k+nx+1,k+nx))
    return new('hill',mesh('hill',V,F,np.array(Cc)),m,smooth=True)
