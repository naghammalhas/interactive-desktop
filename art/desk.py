import sys; sys.path.insert(0,'D:/interactive-desktop/art')
from arch import *
from roofkit import fab,soft
a=argv(); pct=int(a[0]) if a else 40; spp=int(a[1]) if len(a)>1 else 20
reset(); rng=np.random.default_rng(21); TX='D:/interactive-desktop/art/tex/'
preload('boombox','cassette_player','desk_lamp_arm_01','alarm_clock_01','book_encyclopedia_set_01','binder_notebook','postcard_set_01','stationery_supplies','Camera_01','potted_plant_04','potted_plant_02','round_spectacles','standing_picture_frame_01','rubber_duck_toy','calathea_orbifolia_01','portable_cassette_player')
wall_=pbr('wall','beige_wall_001',.9,tint='#e8c79a',hsv=(.5,.6,1.5),rough=.9); wood=pbr('wood','wood_table_001',.9,rough=.34,hsv=(.505,1.0,2.3)); frm=mat('frm','#f7efdd',.45,var=.04,varscale=9,bump=.08); brass=mat('brass','#e0a43c',.25,1); white=mat('white','#fffaf0',.5); iron=mat('iron','#2b2826',.45,.7)
# desk top at z=0; the window behind it
new('top',mesh('top',[(-2.6,-1.2,0),(2.6,-1.2,0),(2.6,.72,0),(-2.6,.72,0)],[(0,1,2,3)]),wood,id=1); box('edge',(5.2,.05,.07),(0,.735,-.0),wood,bev=.01)
YB=.92; WX,WZ,WW,WH=-.18,.30,2.05,1.42; X0,X1=-2.6,2.6; HH=2.4
qx=[X0,WX-WW/2,WX+WW/2,X1]; qz=[-.6,WZ,WZ+WH,HH]; V=[];F=[]
for i in range(3):
    for j in range(3):
        if i==1 and j==1: continue
        k=len(V); V+=[(qx[i],YB,qz[j]),(qx[i+1],YB,qz[j]),(qx[i+1],YB,qz[j+1]),(qx[i],YB,qz[j+1])]; F.append((k,k+1,k+2,k+3))
new('wb',mesh('wb',V,F),wall_)
for u,w in((-WW/2,.09),(0,.055),(WW/2,.09)): box('wf',(w,.12,WH),(WX+u,YB+.02,WZ+WH/2),frm,bev=.014,seg=3)
for z,h in((0,.09),(WH*.60,.04),(WH,.1)): box('wf',(WW,.12,h),(WX,YB+.02,WZ+z),frm,bev=.014,seg=3)
box('sill',(WW+.3,.30,.05),(WX,YB-.10,WZ-.045),frm,bev=.016,id=2,seg=3); box('lat',(.035,.05,.12),(WX,YB-.05,WZ+WH*.42),brass,bev=.008)
def curtain(x0,x1,z0,z1,m,side):
    V=[];F=[]; nx,nz=80,30
    for j in range(nz+1):
        t=j/nz
        for i in range(nx+1): u=i/nx; V.append((x0+(x1-x0)*u+.02*math.sin(t*4+u*9)*side,YB-.09+.028*math.sin(u*34+math.sin(t*3)*.5)*(.75+.4*t),z1+(z0-z1)*t))
    for j in range(nz):
        for i in range(nx): q=j*(nx+1)+i; F.append((q,q+1,q+nx+2,q+nx+1))
    return new('cur',mesh('cur',V,F),m,id=3,smooth=True)
lin_=mat('lin','#f4e4c8',.9,sheen=.2,bump=.3,bscale=300,trans=0); curtain(WX-WW/2-.42,WX-WW/2+.10,-.05,2.05,lin_,1); curtain(WX+WW/2-.10,WX+WW/2+.42,-.05,2.05,lin_,-1); cyl('rod',.014,WW+1.1,(WX-WW/2-.55,YB-.09,2.07),brass,rot=(0,pi/2,0))
# the lamp, warm centre of the picture
LX=(1.28,.28,0); lampshade=mat('sh','#1f7f78',.35,.1,coat=.5); inner=mat('in','#fff3d8',.5); cyl('lb',.13,.025,LX,lampshade,n=56,bev=.01,id=4); tube('ls',[(LX[0],LX[1],.02),(LX[0]+.02,LX[1],.28),(LX[0]+.04,LX[1]-.0,.46),(LX[0]-.06,LX[1]-.05,.60),(LX[0]-.22,LX[1]-.10,.60)],.012,brass,id=4)
HP=(LX[0]-.27,LX[1]-.115,.60); hr=(-.34,.44,0); lathe('lsh',[(.022,.075),(.03,.07),(.06,.045),(.12,-.03),(.155,-.085),(.158,-.09)],lampshade,HP,64,hr,id=4); lathe('lshi',[(.02,.066),(.057,.040),(.117,-.034),(.151,-.086)],inner,HP,64,hr,id=4)
R=__import__('mathutils').Euler(hr).to_matrix(); bp=Vector(HP)+R@Vector((0,0,-.045)); bulb=mat('bulb','#fff1d0',.2,emit='#ffd49a',es=40); bulb.cycles.emission_sampling='NONE'; bo=ball('bu',.034,tuple(bp),bulb,seg=20,id=4); bo.visible_shadow=False; bo.visible_diffuse=False; grp(bo,'lamp'); light('SPOT',tuple(bp),tuple(bp+R@Vector((0,0,-1))),30,'#ffffff',.035,'lamp',spot=150,blend=.6); light('POINT',tuple(Vector(HP)+Vector((-.05,-.12,-.18))),None,3.5,'#ffffff',.1,'lamp')
# radio: my own little wooden set with a glowing dial
RP=(-1.40,.34,0); rw=pbr('rw','wood_table_001',2.2,rough=.28,hsv=(.49,1.1,1.6)); RM=Matrix.Translation(RP)@Matrix.Rotation(.24,4,'Z'); put(box('rb',(.62,.22,.34),(0,0,0),rw,bev=.045,seg=6,id=5),RM,(0,0,.19)); put(box('rf',(.55,.02,.27),(0,0,0),mat('rf','#f1dfba',.5),bev=.02,seg=4,id=5),RM,(0,-.108,.19))
gr=mat('grl','#b88a4a',.9,bump=.6,bscale=500); put(box('rg',(.30,.012,.21),(0,0,0),gr,bev=.012,id=5),RM,(-.105,-.12,.19)); [put(cyl('rl',.0035,.21,(0,0,0),brass,id=5,n=8),RM,(-.225+.03*i,-.131,.085)) for i in range(9)]
dial=mat('dial','#ffe9b8',.4,emit='#ffb45a',es=3.2); do=put(box('rd',(.18,.012,.10),(0,0,0),dial,bev=.01,id=6),RM,(.155,-.12,.255)); grp(do,'dial'); q=RM@Vector((.155,-.24,.25)); light('POINT',tuple(q),None,.8,'#ffffff',.05,'dial'); [put(box('tk',(.0025,.003,.03 if i%3==0 else .018),(0,0,0),iron,bev=0,id=6),RM,(.085+i*.0127,-.1275,.262)) for i in range(12)]; put(box('nd',(.004,.004,.07),(0,0,0),mat('red','#d6322c',.4),bev=0,id=6),RM,(.172,-.129,.255))
for x in(.105,.205): put(cyl('kn',.032,.03,(0,0,0),brass,id=5,n=36),RM,(x,-.118,.125),(pi/2,0,0))
for x in(-.24,.24): put(cyl('ft',.02,.022,(0,0,0),iron,n=16),RM,(x,0,.0))
tube('ant',[tuple(RM@Vector((.26,.06,.36))),tuple(RM@Vector((.46,.08,.86)))],.0042,mat('chr','#d8d8d8',.15,1),id=5)
# cassettes, one tipped against the radio
def tape(p,rot,k,id=7,tilt=0,ztop=0):
    m=mat('tb%d'%k,'#2a262c',.35,coat=.2); M=Matrix.Translation(p)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tilt,4,'X'); put(box('tp',(.20,.128,.024),(0,0,0),m,bev=.006,id=id),M,(0,0,.012)); o=put(new('tl',mesh('tl',[(-.095,-.06,0),(.095,-.06,0),(.095,.06,0),(-.095,.06,0)],[(0,1,2,3)]),imgmat('tape%d'%k,TX+'tape%d.png'%k,rough=.5),id=id),M,(0,0,.0247)); uvset(o,lambda c:(c.x/.19+.5,c.y/.12+.5))
tape((-.98,-.14,0),.35,0); tape((-1.0,-.13,.025),-.12,1); tape((-1.27,-.24,0),-.6,2)
# an open notebook, pencils, eyeglasses
pg=imgmat('page',TX+'page.png',rough=.85); NB=Matrix.Translation((.02,-.36,0))@Matrix.Rotation(-.09,4,'Z'); put(box('nc',(.86,.58,.012),(0,0,0),mat('nc','#b8402f',.55,bump=.2),bev=.005,id=8),NB,(0,0,.006))
for s in(-1,1):
    n=24; V=[(s*(.004+.41*i/n),y,.014+.030*math.sin(min(1,i/n*1.5)*pi)*.55+.012*(1-i/n)) for y in(-.275,.275) for i in range(n+1)]; F=[(i,i+1,n+2+i,n+1+i) if s>0 else (i,n+1+i,n+2+i,i+1) for i in range(n)]; o=put(new('pg',mesh('pg',V,F),pg,id=8,smooth=True),NB); uvset(o,lambda c,s=s:(abs(c.x)/.415 if s>0 else 1-abs(c.x)/.415,c.y/.55+.5))
[put(lathe('ring',[(.017+.0022*math.cos(t),.0022*math.sin(t)) for t in np.linspace(0,2*pi,7)],brass,id=8,n=20),NB,(0,-.24+i*.034,.02),(pi/2,0,0)) for i in range(15)]
def pencil(p,rot,c,L=.24,tilt=0): M=Matrix.Translation(p)@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(pi/2-tilt,4,'Y'); put(cyl('pn',.0072,L,(0,0,0),mat('pn'+c,c,.35,coat=.3),n=6,bev=.0004,id=9),M); put(cyl('pw',.0072,.028,(0,0,0),mat('pw','#e8c08a',.7),.0022,n=12,bev=.0002,id=9),M,(0,0,L)); put(cyl('pt',.0023,.008,(0,0,0),iron,.0004,n=8,bev=.0001,id=9),M,(0,0,L+.028)); put(cyl('pe',.0075,.02,(0,0,0),mat('pe','#f09a9a',.7),n=12,bev=.002,id=9),M,(0,0,-.02))
pencil((.20,-.47,.052),.55,'#f2b134'); pencil((.62,-.52,.008),1.25,'#3f86c4'); gl('round_spectacles',(-.62,-.20,0),.45,width=.30,id=10)
# mug of tea (steam is alive in the page) and its saucer
MP=(.72,-.08,0); cer=mat('cer','#fff6e6',.18,coat=.6,sss=.1); lathe('sau',[(.001,.006),(.06,.006),(.10,.018),(.125,.026),(.128,.024),(.10,.010),(.06,0),(.001,0)],cer,MP,64,id=11); lathe('mug',[(.001,.012),(.05,.012),(.058,.02),(.066,.06),(.068,.13),(.071,.136),(.067,.136),(.064,.13),(.061,.06),(.052,.03),(.001,.028)],cer,MP,64,id=11); lathe('band',[(.0675,.055),(.0688,.058),(.0697,.10),(.0692,.103)],mat('bnd','#d6493a',.25,coat=.5),MP,64,id=11); lathe('tea',[(.001,.112),(.0625,.112)],mat('tea','#7a2c0c',.05,coat=1),MP,48,id=11)
tube('hdl',[(MP[0]+.066,MP[1]-.012,.112),(MP[0]+.105,MP[1]-.03,.115),(MP[0]+.118,MP[1]-.035,.075),(MP[0]+.095,MP[1]-.027,.045),(MP[0]+.062,MP[1]-.012,.042)],.0085,cer,id=11)
gm=leafmat('mint','#4d9a34'); P=np.array([[MP[0]+.02,MP[1]+.01,.118]]*7); leaves('mint',P,rng.normal(0,1,(7,3))+[0,0,.7],.05,gm,rng,wid=.7,id=11)
# books, photo prints, letter, camera, plant, small duck on the sill
gl('book_encyclopedia_set_01',(1.92,.45,0),-.22,height=.31,id=12); 
hs=[('#d6493a',.30,.045),('#2f8f8a',.27,.035),('#f0b43c',.29,.05),('#3c4f86',.25,.03)]; z=0
for i,(c,w,h) in enumerate(hs): M=Matrix.Translation((-2.06,-.05,z+h/2))@Matrix.Rotation(.18+rng.uniform(-.2,.2),4,'Z'); put(box('bk',(w*1.35,w*1.0,h),(0,0,0),mat('bk'+c,c,.5,bump=.1),bev=.006,id=12),M); put(box('bp',(w*1.32,w*.985,h*.78),(0,0,0),mat('bpg','#f6ead2',.9),bev=.002,id=12),M,(.008,-.012,0)); z+=h
def photo(f,p,rot,s=.21,id=13,wallm=False,r2=0):
    o=new('ph',mesh('ph',[(-s/2,-s*.6,0),(s/2,-s*.6,0),(s/2,s*.6,0),(-s/2,s*.6,0)],[(0,1,2,3)]),imgmat(f,TX+f+'.png',rough=.35,coat=.3),p,(pi/2,r2,0) if wallm else (0,0,rot),id=id); uvset(o,lambda c:(c.x/s+.5,c.y/(s*1.2)+.5)); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.002; return o
photo('ph1',(1.10,-.40,.003),.28); photo('ph2',(1.29,-.28,.006),-.2)
o=new('env',mesh('env',[(-.19,-.127,0),(.19,-.127,0),(.19,.127,0),(-.19,.127,0)],[(0,1,2,3)]),imgmat('env',TX+'env.png'),(-.72,-.52,.004),(0,0,.16),id=14); uvset(o,lambda c:(c.x/.38+.5,c.y/.254+.5)); o.modifiers.new('s','SOLIDIFY').thickness=.004
gl('Camera_01',(1.72,-.12,0),-.5,height=.17,id=15); gl('potted_plant_04',(WX-.72,YB-.12,WZ-.02),0,height=.36,id=16); gl('rubber_duck_toy',(WX+.58,YB-.12,WZ-.02),-.5,height=.12,id=17); gl('potted_plant_02',(2.28,.62,0),.4,height=.85,id=16) if False else None
# photos on a string with little pegs, star map on the left wall
sp=[(-2.5,YB-.02,1.72),(-1.40,YB-.02,1.66)]; tube('str',[(-2.55,YB-.015,1.60),(-2.2,YB-.015,1.535),(-1.75,YB-.015,1.535),(-1.62,YB-.015,1.57)],.003,mat('st','#c9a36a',.9))
for i,(f,x,z,r) in enumerate((('ph3',-2.28,1.40,.05),('ph4',-1.93,1.39,-.04))): photo(f,(x,YB-.02,z),0,.24,13,True,r); box('peg',(.016,.014,.05),(x,YB-.03,z+.145),mat('peg','#d8a868',.6),bev=.003,id=13)
o=new('map',mesh('map',[(-.29,0,-.4),(.29,0,-.4),(.29,0,.4),(-.29,0,.4)],[(0,1,2,3)]),imgmat('map',TX+'map.png',rough=.7),(1.62,YB-.012,1.30),(0,.02,0),id=18); uvset(o,lambda c:(c.x/.58+.5,c.z/.8+.5)); [box('tp',(.09,.004,.03),(1.62+s*.25,YB-.016,1.69),mat('tape','#f7d774',.6),(0,s*.5,0),bev=0) for s in(-1,1)]
o=photo('ph3',(2.12,YB-.02,1.52),0,.22,13,True,.07); o=photo('ph2',(2.10,YB-.02,1.20),0,.22,13,True,-.06)
# string of small lights around the window
gb=mat('gb','#fff1d0',.2,emit='#ffcf8a',es=18); gb.cycles.emission_sampling='NONE'; pts=[(WX-WW/2-.45+(WW+.9)*t,YB-.13,1.93-.10*abs(math.sin(t*pi*3))) for t in np.linspace(0,1,43)]; tube('fw',pts,.0025,iron)
for x,y,z in pts[1:-1:2]: o=ball('fb',.0135,(x,y,z-.018),gb,(1,1,1.35),seg=12,id=19); grp(o,'fairy')
[light('POINT',(x,YB-.25,1.9),None,1.6,'#ffffff',.12,'fairy') for x in(-1.1,-.2,.7)]
print('BUILT',len(D.objects),flush=True)
world(.7,'sky','#dfeaff','#ffffff'); light('AREA',(WX,YB+.22,WZ+WH/2),(WX,-1,0),34,'#ffffff',WW,'window',WH); light('SUN',(-1.3,2.4,1.35),(0,0,0),7,'#ffffff',math.radians(1.5),'sun'); light('AREA',(.4,-2.8,2.0),(0,0,.3),11,'#ffffff',2.2,'fill',1.4)
camera((.05,-2.45,.98),(.0,.6,.575),25.5)
render('desk',spp,pct)
