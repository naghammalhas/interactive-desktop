# A quiet natural beach: sand, dark rocks, a piece of driftwood, a wild headland far away. No people, no houses.
# Only the ground and the rocks are painted here. The sea itself is alive in the page.
import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(21); preload('namaqualand_cliff_02','dead_tree_trunk_02','rock_face_02','boulder_01','rock_07','rock_09','lambis_shell')
def shore(x): return 2.1+.35*math.sin(x*.33+.6)+.010*x*x
def base(x,y): # the water shader uses the same formula
    s=y-shore(x); return .075*min(-s,4)+.035*max(-s-4,0) if s<0 else -(.10*s+.010*s*s if s<16 else 1.6+2.56+.42*(s-16))
def H(x,y):
    d=max(0,min(1,(shore(x)-1.3-y)*.8)); return base(x,y)+d*(.040*mn.noise((x*.55,y*.8,2))+.020*mn.noise((x*1.7,y*2.1,5))+.007*mn.noise((x*6,y*7,1)))
sand=pbr('sand','coast_sand_01',.42,tint='#ead2ac',tintf=.35,rough=.95,nor=.75,hsv=(.5,.72,1.45),disp=.010)
nx,ny=300,260; V=[];F=[]
for j in range(ny):
    t=j/(ny-1); y=-3.9+t**2.1*64
    for i in range(nx): w=6+max(0,y+3.9)*1.15; q=(i/(nx-1)-.5)*2; x=q*w; V.append((x,y,H(x,y)))
for j in range(ny-1):
    for i in range(nx-1): k=j*nx+i; F.append((k,k+1,k+nx+1,k+nx))
new('terr',mesh('terr',V,F),sand,smooth=True,id=1)
# ---- rocks at the left, standing in the water, and a few further out ----
dk=(.485,.42,.62)
for n,x,y,h,r in(('boulder_01',-6.3,5.4,1.35,.5),('rock_face_02',-9.4,8.6,2.6,2.4),('rock_09',-4.7,4.5,.52,2.2),('rock_07',-5.4,7.4,.75,2.9),('boulder_01',-3.7,6.9,.42,1.9),('rock_07',-3.1,5.0,.20,.4),('boulder_01',-12.5,13,2.2,4.0),('rock_09',-7.6,12.5,.9,.7),('rock_07',7.9,7.4,.42,1.2),('boulder_01',9.6,10.5,.85,2.8)): gl(n,(x,y,base(x,y)-.10),r,height=h+max(0,-base(x,y))*.95,id=15,tint=(.485,.42,.40) if n=='boulder_01' else dk)
# ---- driftwood, shells, small stones ----
gl('dead_tree_trunk_02',(3.35,.10,H(3.35,.10)-.52),2.78,width=3.0,id=5,tint=(.5,.35,1.55))
gl('lambis_shell',(1.35,-1.05,H(1.35,-1.05)-.008),.7,width=.12,id=10)
pm=[mat('pb%d'%i,c,.6,var=.2) for i,c in enumerate(('#7d7a74','#b9ab95','#a08672','#dccfb8','#5f6a70'))]
for i in range(210):
    x=rng.uniform(-7,7); y=shore(x)-1.35+rng.normal(0,.30) if rng.random()<.6 else rng.uniform(-3,.6); r=rng.uniform(.005,.017)*(1.5 if rng.random()<.10 else 1)
    if abs(x)<1.9 and y<.6 and rng.random()<.75: continue
    ball('p',r,(x,y,H(x,y)+r*.15),pm[rng.integers(5)],(1.25,rng.uniform(.8,1),.6),id=1,seg=10,rot=(0,0,rng.uniform(0,3)))
# ---- the headland, far to the right, and nothing but open sea beside it ----
for x,y,z,h,r in((84,112,-4,17,.25),(122,108,-6,28,.55),(55,118,-3,9.5,.1),(39,122,-1.4,3.6,2.9)): gl('namaqualand_cliff_02',(x,y,z),r,height=h,id=16,tint=(.5,.75,.92))
print('BUILT',len(D.objects),{o.name[:12]:tuple(round(v,1) for v in o.dimensions) for o in D.objects if 'cliff' in o.name or 'trunk' in o.name},flush=True)
world(1.0,'sky','#dfeaff','#ffffff'); light('SUN',(-4.4,6.0,5.0),(0,0,0),5.0,'#ffffff',math.radians(1.0),'sun')
camera((0,-5.2,2.3),(0,5,.69),25)
render('sea',spp,pct)
