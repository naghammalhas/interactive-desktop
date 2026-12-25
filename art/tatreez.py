# original cross-stitch style rug: symmetric motifs grown from small seeds, coloured by hand-picked wool
from PIL import Image, ImageFilter; import numpy as np
W,H=250,176; g=np.zeros((H,W),int)
S=["....1....","...121...","..12321..",".1233321.","123343321",".1233321.","..12321..","...121...","....1...."]
cy=["....1....","...111...","..12121..","...121...","..12121..",".1121211.","...121...","..12121..",".1121211.","11.121.11","....1....","...111..."]
star=["1...1...1",".1.121.1.","..12221..",".1223221.","112333211",".1223221.","..12221..",".1.121.1.","1...1...1"]
def put(m,x,y,c,flip=False,s=1):
    for j,r in enumerate(m[::-1] if flip else m):
        for i,q in enumerate(r):
            if q!='.':
                for a in range(s):
                    for b in range(s):
                        Y,X=y+j*s+a,x+i*s+b
                        if 0<=Y<H and 0<=X<W: g[Y,X]=c[int(q)-1]
pal=[(150,28,34),(246,226,190),(228,150,46),(24,96,104),(38,24,34),(206,64,48),(236,196,120),(60,120,70)]
g[:]=0
for t,c in((0,4),(3,1),(5,2),(8,4),(10,3),(31,4),(33,1),(35,4)): g[t:H-t,t:W-t]=c
g[36:H-36,36:W-36]=0
for x in range(14,W-20,18): put(star,x,16,(1,2,1,5)); put(star,x,H-25,(1,2,1,5))
for y in range(30,H-34,18): put(star,16,y,(1,2,1,5)); put(star,W-25,y,(1,2,1,5))
for k,x in enumerate(range(44,W-52,24)): put(cy,x,40,(7,6,1)); put(cy,x,H-52,(7,6,1),True)
for k in range(5): put(S,49+k*33-1,H//2-13,((1,2,5,3),(6,3,1,5),(1,5,2,3))[k%3],s=3)
for k in range(6): put(star,34+k*33,H//2-26-0,(2,1,6,1)) ; put(star,34+k*33,H//2+17,(2,1,6,1))
im=np.array(pal,np.uint8)[g]; s=8; big=im.repeat(s,0).repeat(s,1).astype(float); yy,xx=np.mgrid[0:H*s,0:W*s]; u,v=(xx%s)/s-.5,(yy%s)/s-.5
x_=np.minimum(abs(u-v),abs(u+v)); st=1.08-.55*np.clip((x_-.10)*4,0,1); r=np.random.default_rng(3); n=r.normal(1,.07,(H,W)).repeat(s,0).repeat(s,1)*r.normal(1,.05,(H*s,W*s)); big=np.clip(big*st[...,None]*n[...,None],0,255); Image.fromarray(big.astype(np.uint8)).save('tex/rug.png')
Image.fromarray((np.clip(1-x_*2.2,0,1)*255).astype(np.uint8)).save('tex/rug_h.png'); Image.fromarray(im).resize((1000,704),0).save('../work/rug_prev.png')
