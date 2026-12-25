# Real sea movement, worked out once: a wind sea made of thousands of waves (Phillips spectrum) that repeats every 12.8 s.
# 32 moments of a square of water, each 256x256: slope x, slope y, height. Plus a tile of sea foam.
import numpy as np, os
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
O='D:/interactive-desktop/worlds/art/sea/'; os.makedirs(O,exist_ok=True); rng=np.random.default_rng(5)
N=256; L=20.; T=12.8; F=32; g=9.81
k=np.fft.fftfreq(N,1/N)*2*np.pi/L; KX,KY=np.meshgrid(k,k); K=np.hypot(KX,KY); K[0,0]=1
V=4.2; Lw=V*V/g; wd=np.array([.35,-.94]); c=(KX*wd[0]+KY*wd[1])/K
P=np.exp(-1/(K*Lw)**2)/K**4*(np.abs(c)**2*np.where(c>0,1,.18)+.10)*np.exp(-(K*.03)**2); P[0,0]=0; P*=np.where(K>2*np.pi/9,1,.25)
h0=(rng.normal(size=(N,N))+1j*rng.normal(size=(N,N)))*np.sqrt(P/2); w=np.round(np.sqrt(g*K)*T/(2*np.pi))*2*np.pi/T
conj=np.conj(np.roll(np.roll(h0[::-1,::-1],1,0),1,1)); fr=[]
for i in range(F):
    e=np.exp(1j*w*i*T/F); H=h0*e+conj*np.conj(e); fr.append(np.stack([np.fft.ifft2(1j*KX*H).real,np.fft.ifft2(1j*KY*H).real,np.fft.ifft2(H).real],-1))
fr=np.array(fr); s=fr[...,:2].std(); fr[...,:2]/=s; fr[...,2]/=fr[...,2].std()
A=np.zeros((N*4,N*8,3)); 
for i in range(F): A[i//8*N:(i//8+1)*N,i%8*N:(i%8+1)*N]=fr[i]
Image.fromarray(np.clip(A/8*255+127.5,0,255).astype(np.uint8)).save(O+'swell.webp',quality=93,method=5)
# foam: bubbles of many sizes pressed together; the walls between them are what stays white
M=1024; yy,xx=np.mgrid[0:M,0:M]/M
def per(sg,seed): z=gf(np.random.default_rng(seed).normal(size=(M,M)),sg,mode='wrap'); return z/z.std()
def cells(n,seed,warp):
    r=np.random.default_rng(seed); p=r.random((n,2)); q=np.concatenate([p+(i,j) for i in(-1,0,1) for j in(-1,0,1)]); t=cKDTree(q); X=(xx+warp*per(38,seed+1)*.5+warp*.35*per(12,seed+3))%1; Y=(yy+warp*per(38,seed+2)*.5+warp*.35*per(12,seed+4))%1
    d,_=t.query(np.stack([X.ravel(),Y.ravel()],1),k=2,workers=4); e=(d[:,1]-d[:,0]).reshape(M,M)*np.sqrt(n); return e
def wall(e,w): return np.exp(-(e/w)**1.25)
a=wall(cells(70,1,.030),.20); b=wall(cells(420,7,.012),.26); c_=wall(cells(3200,13,.004),.32); lump=per(60,30)*.5+per(22,31)*.35+per(9,32)*.2
R=a*.62+b*.42*(.55+.45*a)+c_*.16; R=R+.10*lump; R=(R-np.percentile(R,1))/(np.percentile(R,99.6)-np.percentile(R,1)); fine=b*.45+c_*.65; fine=(fine-fine.min())/(np.percentile(fine,99.5)-fine.min())
B=(lump-lump.min())/(lump.max()-lump.min())
rank=lambda z:(np.argsort(np.argsort(z.ravel())).reshape(z.shape)/z.size) # equal shares of every grey, so a threshold is a real coverage
Image.fromarray((np.clip(np.dstack([rank(R),np.clip(fine,0,1),rank(B)]),0,1)*255).astype(np.uint8)).save(O+'foam.webp',quality=92,method=5)
S=Image.new('RGB',(1536,512)); S.paste(Image.open(O+'swell.webp').crop((0,0,512,512)),(0,0)); f=Image.open(O+'foam.webp'); S.paste(f.split()[0].resize((512,512)),(512,0)); S.paste(f.split()[1].resize((512,512)),(1024,0)); S.save('D:/interactive-desktop/work/out/wt.jpg',quality=88); print({x:os.path.getsize(O+x)//1024 for x in('swell.webp','foam.webp')})
