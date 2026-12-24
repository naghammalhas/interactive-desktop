# python -I pack.py <name> <pct> [preview weights json]  -> work preview.jpg ; with --final writes worlds/<name>/*.webp
import sys,json,numpy as np,os
from PIL import Image
W='D:/interactive-desktop/work/plates/'; n=sys.argv[1]; p=sys.argv[2]; z=np.load(f'{W}{n}/plate_{p}.npz'); cam=json.load(open(f'{W}{n}/cam.json'))
G=[k for k in z.files if k.startswith('G_')]
def tm(x): x=np.maximum(x,0)*.92; return np.clip(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0,1)
pres=json.loads(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].startswith('{') else {'all':{g[2:]:[1,1,1] for g in G}}
ims=[]
for nm,w in pres.items():
    c=sum(np.nan_to_num(z['G_'+g])*np.array(v[:3])*(v[3] if len(v)>3 else 1) for g,v in w.items() if g not in('sky_col','fog'))
    a=z['A'][...,None]; c=c*1.0+(1-a)*np.array(w.get('sky_col',[.5,.6,.8])); im=Image.fromarray((tm(c)**(1/2.2)*255).astype(np.uint8)); im.save(f'{W}{n}/prev_{nm}.png'); ims.append(im)
w,h=ims[0].size; s=min(1,1500/w); cols=1 if len(ims)==1 else 2; r=(len(ims)+cols-1)//cols; tw=int(w*s) if cols==1 else 960; th=int(h*tw/w); S=Image.new('RGB',(tw*cols,th*r))
for i,im in enumerate(ims): S.paste(im.resize((tw,th),Image.LANCZOS),((i%cols)*tw,(i//cols)*th))
S.save(f'{W}{n}/prev.jpg',quality=88)
if '--final' in sys.argv:
    o=f'D:/interactive-desktop/worlds/art/{n}/'; os.makedirs(o,exist_ok=True); meta=dict(cam); meta['scale']={}; meta['size']=[w,h]
    for g in G:
        x=np.nan_to_num(np.maximum(z[g],0)); s=float(np.percentile(x.max(-1),99.7))*1.02+1e-6; meta['scale'][g[2:]]=s; e=np.clip(x/s,0,1)**(1/2.2); e=e*255+(np.random.default_rng(1).random(e.shape)-.5)*.9
        Image.fromarray(np.clip(e+.5,0,255).astype(np.uint8)).save(f'{o}{g[2:]}.webp',quality=91,method=5)
    from scipy.ndimage import gaussian_filter as gf
    meta['bloom']=[]; meta['bloomScale']={}
    for g in G: # soft glow around lamps, painted once so the page does not have to blur anything
        if g[2:] in('sun','sky','window'): continue
        x=np.nan_to_num(z[g]); x=np.minimum(np.maximum(x-1.1,0),8)[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4,3).mean((1,3)); b=sum(k*np.dstack([gf(x[...,i],s) for i in range(3)]) for s,k in((2,.5),(6,.8),(18,1.1),(46,1.0))); s=float(b.max())+1e-6
        if s<.01: continue
        meta['bloom'].append(g[2:]); meta['bloomScale'][g[2:]]=s; Image.fromarray((np.clip(b/s,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(o+'bloom_'+g[2:]+'.webp',quality=92)
    Z=z['Z'].copy(); Z[(z['A']<.02)|(Z>1e5)]=1e6; near=float(Z.min()); inv=np.clip(near/Z,0,1); q=(inv*65535).astype(np.uint32); idd=np.round(z['ID']).astype(np.uint32)&255
    meta['near']=near; Image.fromarray(np.dstack([q>>8,q&255,idd]).astype(np.uint8)).save(o+'depth.png',optimize=True); Image.fromarray((np.clip(z['A'],0,1)*255).astype(np.uint8)).save(o+'alpha.webp',quality=95)
    json.dump(meta,open(o+'plate.json','w')); print({f:os.path.getsize(o+f)//1024 for f in os.listdir(o)})
