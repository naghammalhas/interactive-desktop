import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(5)
preload('painted_wooden_nightstand','rubber_duck_toy','football','Ukulele_01','book_encyclopedia_set_01','standing_picture_frame_01','gamepad','wicker_basket_01','vintage_suitcase')
# --- soft materials
wallp=mat('wall','#5f86a8',.92,bump=.12,bscale=180); dado=mat('dado','#f2e3c6',.55,var=.05); wood=pbr('wood','wood_table_001',.75,rough=.42,hsv=(.505,.95,2.7)); fl=pbr('fl','old_wood_floor',.42,hsv=(.5,.95,2.7),nor=1.1,tint='#ffd9a0',rough=.36); cream=mat('cream','#f6ead2',.5); white=mat('white','#fffaf0',.5)
TX='D:/interactive-desktop/art/tex/'
from roofkit import fab,soft
paperm=imgmat('wp',TX+'wallpaper.png',None,.9)
X0,X1,YB,HH=-3.7,3.7,2.6,2.95
# back wall with a real window hole, side walls, floor, ceiling edge
WX,WZ,WW,WH=-1.35,1.02,1.7,1.45 # window centre x, sill z, width, height
def wallpoly(name,quads,m,uv):
    V=[];F=[]
    for q in quads: k=len(V); V+=q; F.append((k,k+1,k+2,k+3))
    o=new(name,mesh(name,V,F),m); uvset(o,uv); return o
qx=[X0,WX-WW/2,WX+WW/2,X1]; qz=[0,WZ,WZ+WH,HH]; Q=[[(qx[i],YB,qz[j]),(qx[i+1],YB,qz[j]),(qx[i+1],YB,qz[j+1]),(qx[i],YB,qz[j+1])] for i in range(3) for j in range(3) if not(i==1 and j==1)]
wallpoly('wb',Q,paperm,lambda c:(c.x/1.35,c.z/1.35)); wallpoly('wl',[[(X0,-3,0),(X0,YB,0),(X0,YB,HH),(X0,-3,HH)]],paperm,lambda c:(c.y/1.35,c.z/1.35)); wallpoly('wr',[[(X1,YB,0),(X1,-3,0),(X1,-3,HH),(X1,YB,HH)]],paperm,lambda c:(c.y/1.35,c.z/1.35)); new('ce',mesh('ce',[(X0,-3,HH),(X1,-3,HH),(X1,YB,HH),(X0,YB,HH)],[(0,3,2,1)]),cream); new('fl',mesh('fl',[(X0,-5,0),(X1,-5,0),(X1,YB,0),(X0,YB,0)],[(0,1,2,3)]),fl,id=1)
for (w,l,r) in((X1-X0,((X0+X1)/2,YB-.015),0),(YB+3,(X0+.015,(YB-3)/2),pi/2),(YB+3,(X1-.015,(YB-3)/2),pi/2)):
    box('dado',(w,.03,.82),(l[0],l[1],.41),dado,(0,0,r),bev=.004); box('rail',(w,.06,.05),(l[0],l[1],.84),white,(0,0,r),bev=.012); box('skirt',(w,.05,.14),(l[0],l[1],.07),white,(0,0,r),bev=.012)
for i in range(33): x=X0+(X1-X0)*(i+.5)/33; box('gr',(.012,.012,.66),(x,YB-.032,.48),cream,bev=.004) if not(abs(x)<0) else None
# window: frame, sill seat, curtains
for u,w in((-WW/2,.08),(0,.05),(WW/2,.08)): box('wf',(w,.12,WH),(WX+u,YB+.02,WZ+WH/2),white,bev=.012)
for z,h in((0,.08),(WH*.5,.045),(WH,.09)): box('wf',(WW,.12,h),(WX,YB+.02,WZ+z),white,bev=.012)
box('sill',(WW+.34,.36,.055),(WX,YB-.14,WZ-.03),white,bev=.016,id=2)
def curtain(x0,x1,z0,z1,m,gather=0,side=1):
    V=[];F=[]; nx,nz=90,40
    for j in range(nz+1):
        t=1-j/nz; q_=min(1,t/.60); pin=1-.56*(q_**2.2)+(.07*min(1,max(0,t-.60)/.12) if t>.6 else 0)
        for i in range(nx+1):
            u=i/nx; xx=(u-(0 if side>0 else 1))*pin+(0 if side>0 else 1); V.append((x0+(x1-x0)*xx,YB-.13+.035*math.sin(u*46+math.sin(t*3)*.6)*(.7+.5*t)+.012*math.sin(u*97+t*4),z1+(z0-z1)*t-(.05*math.sin(q_*pi)*abs(xx-.5))))
    for j in range(nz):
        for i in range(nx): q=j*(nx+1)+i; F.append((q,q+1,q+nx+2,q+nx+1))
    return new('cur',mesh('cur',V,F),m,id=3,smooth=True)
cu=fab('cu','#f3b13f','dots','#fff2cf',9); curtain(WX-WW/2-.34,WX-.18,.72,2.62,cu,1,1); curtain(WX+.18,WX+WW/2+.34,.72,2.62,cu,1,-1); cyl('rod',.018,WW+.95,(WX-WW/2-.47,YB-.13,2.64),wood,rot=(0,pi/2,0)); [ball('rk',.04,(x,YB-.13,2.64),wood) for x in(WX-WW/2-.49,WX+WW/2+.49)]
# bed on the left with a tent of cloth and star bunting
B=(-2.72,.75); box('bedb',(1.5,2.9,.30),(B[0],B[1],.24),white,bev=.03); box('hb',(1.56,.08,1.05),(B[0],B[1]+1.46,.55),white,bev=.03); box('fb',(1.56,.08,.62),(B[0],B[1]-1.47,.33),white,bev=.03); [ball('bk',.055,(B[0]+s*.74,B[1]-1.47,.69),mat('bk','#e2503a',.4,coat=.4)) for s in(-1,1)]
soft('mt',(1.46,2.8,.3),(B[0],B[1],.50),fab('sh','#fff4e0',None),tuft=False,wr=.01,puff=.05); 
qm=mat('quilt','#ffffff',.92,sheen=.3,bump=.25,bscale=120,attr='col'); n=70; V=[];F=[];Cc=[]; Pp=[(.86,.32,.25),(.95,.72,.30),(.33,.60,.62),(.98,.90,.74),(.45,.36,.60),(.93,.55,.32)]; Pp=[tuple(x**1.7 for x in p) for p in Pp]
for j in range(n*2+1):
    for i in range(n+1):
        u,v=i/n*2-1,j/(2*n); x=u*.93; z=.70-.02*abs(u)**2; drop=max(0,abs(u)-.80); x=math.copysign(min(abs(x),.80),u); z-=drop*2.1; cx,cy=i/n*8,v*14; puff=(abs(math.sin(cx*pi))*abs(math.sin(cy*pi)))**.35; z+=.028*puff*(drop<.01); x+=math.copysign(.02*puff,u) if drop>0 else 0; z+=.02*mn.noise((u*3,v*6,0)); V.append((B[0]+x,B[1]-1.38+v*2.0,z)); Cc.append(Pp[(int(max(0,cx-1e-6))*7+int(max(0,cy-1e-6))*11+int(max(0,cx-1e-6))*int(max(0,cy-1e-6))*3)%6])
for j in range(2*n):
    for i in range(n): q=j*(n+1)+i; F.append((q,q+1,q+n+2,q+n+1))
new('quilt',mesh('quilt',V,F,np.array(Cc)),qm,id=4,smooth=True); soft('pil',(.95,.55,.24),(B[0],B[1]+1.02,.78),fab('pl','#fff8ea','stripe','#bcd8e2',9),(.35,0,.05),id=4,wr=.03); soft('pil2',(.5,.5,.2),(B[0]+.28,B[1]+.62,.83),fab('pl2','#e2503a','dots','#ffe9b8',16),(.8,.1,.3),id=4,wr=.03)
# shelves on the right wall side: books, blocks, globe, boat
SX,SY=2.35,2.32
def shelf(z,w=2.1,x=SX): box('shf',(w,.42,.05),(x,SY,z),wood,bev=.01,id=5)
box('case',(2.2,.03,2.2),(SX,YB-.03,1.12),mat('cb','#d8b27a',.6,var=.1),bev=.004); [box('cs',(.05,.44,2.25),(SX+s*1.08,SY,1.125),wood,bev=.012,id=5) for s in(-1,1)]; box('cs2',(.04,.42,1.1),(SX,SY,.6),wood,bev=.01,id=5)
for z in(.08,.62,1.16,1.68,2.24): shelf(z)
def book(x,z,w,h,d,c,lean=0): m=mat('bk'+c+str(x),c,.55,bump=.1); o=box('book',(w,d,h),(x,SY-.02+rng.uniform(-.02,.02),z+h/2),m,(0,lean,0),bev=.006,id=6); box('pg',(w*.7,d*.98,h*.95),(x,SY-.025,z+h/2),cream,(0,lean,0),bev=0)
cols=['#d6493a','#f0b43c','#2f8f8a','#3c64a8','#e98a5b','#7a4d8c','#f3e2c0','#5e9b4f','#c43d66']; x=1.36
while x<2.18: w=rng.uniform(.035,.07); book(x+w/2,1.185,w,rng.uniform(.26,.40),.25,cols[rng.integers(9)]); x+=w+.004
x=2.62
while x<3.32: w=rng.uniform(.035,.075); book(x+w/2,1.705,w,rng.uniform(.27,.42),.25,cols[rng.integers(9)]); x+=w+.004
# globe
gs=mat('glb','#3f8fc0',.25,coat=.5); T=NT(gs.node_tree); b=next(q for q in gs.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); co=T.n('ShaderNodeTexCoord'); no=T.n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.1; no.inputs['Detail'].default_value=8; r=T.n('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=lin('#3f95c8'); r.color_ramp.elements[1].color=lin('#8dbb5a'); r.color_ramp.elements[1].position=.54; T.l(co.outputs['Object'],no.inputs[0]); T.l(no.outputs[0],r.inputs[0]); T.l(r.outputs[0],b.inputs[0])
GP=(1.72,SY,2.265); ball('globe',.17,(GP[0],GP[1],GP[2]+.25),gs,id=7,seg=48); tube('ga',[(GP[0]+.2*math.sin(t),GP[1],GP[2]+.25+.2*math.cos(t)) for t in np.linspace(.35,pi+.35,14)],.011,mat('gb','#e0a43c',.25,1),id=7); cyl('gs',.10,.03,GP,wood,id=7); cyl('gs2',.014,.07,GP,wood,id=7)
gl('book_encyclopedia_set_01',(2.75,SY,.645),0,height=.30,id=6); gl('wicker_basket_01',(1.85,SY,.105),0,height=.36,id=8); gl('standing_picture_frame_01',(1.65,SY-.05,1.705),.25,height=.24,id=9); gl('vintage_suitcase',(2.86,SY,.105),.1,height=.40,id=8)
# wooden alphabet blocks and stacking rings
bm={}
def block(p,s,c,rot=0,tag=None,id=10):
    m=bm.setdefault(c,mat('blk'+c,c,.45,var=.08,coat=.15)); box('blk',(s,s,s),(p[0],p[1],p[2]+s/2),wood,(0,0,rot),bev=s*.08,id=id); box('bf',(s*.8,s*.02,s*.8),(p[0]+math.sin(rot)*s*.505,p[1]-math.cos(rot)*s*.505,p[2]+s/2),m,(0,0,rot),bev=.002,id=id); box('bf',(s*.8,s*.8,s*.02),(p[0],p[1],p[2]+s*1.005),m,(0,0,rot),bev=.002,id=id)
for p,s,c,r in(((2.45,.55,0),.2,'#e2503a',.2),((2.70,.62,0),.2,'#3f86c4',-.15),((2.57,.6,.2),.2,'#f4bf45',.05),((2.93,.42,0),.2,'#2f9f8a',.5),((-1.35,2.2,1.045),.13,'#f4bf45',.1)): block(p,s,c,r)
R0=(1.62,1.2,0); cyl('rb',.17,.035,R0,wood,id=11); 
for i,c in enumerate(('#e2503a','#ef8b3a','#f4c945','#58a85c','#3f86c4','#8a5bb0')):
    r=.155-.017*i; o=lathe('ring',[(r-.045+.045*math.cos(t),.033*math.sin(t)) for t in np.linspace(0,2*pi,17)],mat('rg'+c,c,.35,coat=.4),(R0[0],R0[1],.07+i*.062),40,id=11)
ball('rt',.045,(R0[0],R0[1],.475),mat('rgt','#e2503a',.3,coat=.4),id=11)
# round felt rug, train track, doll house light
ro=new('rug',mesh('rug',[(1.62*math.cos(t),1.62*math.sin(t),0) for t in np.linspace(0,2*pi,97)[:-1]],[tuple(range(96))]),imgmat('rr',TX+'round.png',TX+'round_h.png',.95,.006,.4),(.35,.05,.014),id=1); uvset(ro,lambda c:(c.x/3.24+.5,c.y/3.24+.5)); lathe('re',[(1.55,.0),(1.62,.016),(1.645,.008),(1.65,0)],mat('re','#f3e2c0',.95),(.35,.05,0),96)
# bedside table: moon lamp, clock, glass
gl('painted_wooden_nightstand',(-1.42,1.95,0),0,height=.62,id=12); moon=mat('moon','#fff2cf',.6,emit='#ffcf8a',es=9); moon.cycles.emission_sampling='NONE'
ML=(-1.52,1.92,.62); cyl('mb',.10,.03,ML,wood,id=13); n=40; ps=[(.17*math.cos(t),.17*math.sin(t)) for t in np.linspace(.75,2*pi-.75,26)]; 
import mathutils
outer=[(.18*math.cos(t),.18*math.sin(t)) for t in np.linspace(.62,2*pi-.62,40)]; ce=.105; rr=math.hypot(.18*math.cos(.62)-ce,.18*math.sin(.62)); a0=math.atan2(.18*math.sin(.62),.18*math.cos(.62)-ce); inner=[(ce+rr*math.cos(t),rr*math.sin(t)) for t in np.linspace(2*pi-a0,a0,30)]; pp=outer+inner[1:-1]; nn=len(pp); me=mesh('moonl',[(x,-.03,z) for x,z in pp]+[(x,.03,z) for x,z in pp],[tuple(range(nn)),tuple(range(2*nn-1,nn-1,-1))]+[(i,nn+i,nn+(i+1)%nn,(i+1)%nn) for i in range(nn)]); mo=new('moonl',me,moon,(ML[0],ML[1],ML[2]+.21),(0,-.5,0),id=13); b_=mo.modifiers.new('b','BEVEL'); b_.width=.018; b_.segments=4; b_.limit_method='ANGLE'; grp(mo,'lamp'); light('POINT',(ML[0]+.02,ML[1]-.14,ML[2]+.24),None,26,'#ffffff',.12,'lamp')
# paper stars and bulbs strung along the wall, a cloud mobile
bulb=mat('bulb','#fff1d0',.2,emit='#ffcf8a',es=16); bulb.cycles.emission_sampling='NONE'; iron=mat('iron','#6b5a4a',.6)
def garland(p,q,n,sag,k):
    pts=[Vector(p).lerp(Vector(q),t)+Vector((0,0,-sag*4*t*(1-t))) for t in np.linspace(0,1,n)]; tube('wire',[tuple(x) for x in pts],.004,iron)
    for i,x in enumerate(pts[1:-1]):
        c=x-Vector((0,.01,.055)); V=[]; 
        for y in(-.012,.012): V+= [(c.x+(.06 if j%2==0 else .026)*math.sin(j*pi/5),c.y+y,c.z+(.06 if j%2==0 else .026)*math.cos(j*pi/5)) for j in range(10)]
        o=new('st',mesh('st',V,[tuple(range(9,-1,-1)),tuple(range(10,20))]+[(j,(j+1)%10,10+(j+1)%10,10+j) for j in range(10)]),bulb,id=14); grp(o,'fairy')
garland((X0+.05,YB-.06,2.72),(-.15,YB-.06,2.80),11,.16,0); garland((-.15,YB-.06,2.80),(X1-.05,YB-.06,2.72),14,.2,1); 
for x,z in((-2.6,2.45),(-.5,2.5),(.6,2.45),(2.4,2.5)): light('POINT',(x,YB-.32,z),None,9,'#ffffff',.22,'fairy')
# drawings taped to the wall
for f,x,z,w,h,r in(('draw1.png',.42,1.86,.62,.44,.05),('draw2.png',-.12,1.42,.36,.47,-.07),('draw3.png',.60,1.30,.50,.40,-.03)):
    o=new('dr',mesh('dr',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)]),imgmat(f,TX+f),(x,YB-.012,z),(0,r,0),id=15); uvset(o,lambda c,w=w,h=h:(c.x/w+.5,c.z/h+.5)); box('tp',(.10,.004,.035),(x+h/2*math.sin(r),YB-.016,z+h/2*math.cos(r)),mat('tape','#f7d774',.6,alpha=.9),(0,r+.1,0),bev=0,id=15)
# desk-height toy chest with a round lid and a painted star
CH=(1.02,2.18); box('ch',(1.05,.56,.44),(CH[0]-.12,CH[1],.24),mat('chm','#2f8f8a',.45,var=.08,coat=.2),bev=.02,id=16); box('chl',(1.1,.61,.07),(CH[0]-.12,CH[1],.50),mat('chl','#e2503a',.45,coat=.2),bev=.02,id=16); 
V=[(.11*(1 if j%2==0 else .45)*math.sin(j*pi/5),0,.11*(1 if j%2==0 else .45)*math.cos(j*pi/5)) for j in range(10)]; new('cst',mesh('cst',V,[tuple(range(9,-1,-1))]),mat('cst','#ffd35c',.4),(CH[0]-.12,CH[1]-.285,.25),id=16)
gl('Ukulele_01',(3.45,1.2,0),-.5,height=.85,id=17,tilt=(-.22,.0)); 
ofs=[o.name for o in D.objects]
for x,z in((2.95,1.98),(1.85,1.46),(2.9,.95),(1.85,.94)): light('POINT',(x,SY-.12,z),None,2.2,'#ffffff',.05,'fairy')
for i,(x,z,r,c) in enumerate(((-.42,.40,.10,'#ffd35c'),(0,.36,.13,'#e2503a'),(.42,.40,.10,'#3f86c4'))): new('fs',mesh('fs',[(r*(1 if j%2==0 else .45)*math.sin(j*pi/5),0,r*(1 if j%2==0 else .45)*math.cos(j*pi/5)) for j in range(10)],[tuple(range(9,-1,-1))]),mat('fs%d'%i,c,.5),(B[0]+x,B[1]-1.514,z))
print('BUILT',len(D.objects),flush=True)
# light through the window (day), the room's own sky, lamp and stars
world(.9,'sky','#dfeaff','#ffffff'); light('SUN',(-3.2,6.5,4.0),(-.3,0,0),9,'#ffffff',math.radians(1.2),'sun'); light('AREA',(WX,YB+.35,WZ+WH/2),(WX+.5,-1,.6),60,'#ffffff',WW,'window',WH); light('AREA',(.3,-3.6,2.7),(.2,1.2,.9),46,'#ffffff',3.2,'fill',1.8)
camera((.12,-4.35,1.36),(.05,2,1.06),25)
render('toys',spp,pct)
