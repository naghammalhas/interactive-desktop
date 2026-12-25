# python -I finish.py <plate> ... : last touches on a packed plate, safe to run twice.
#  - soft edge pixels travel with the object in front (no dotted outlines when the view shifts)
#  - notes how far away each group of lamps is, so its glow travels with it
import sys,json,numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter
R='D:/interactive-desktop/worlds/art/'
for n in sys.argv[1:]:
    m=json.load(open(f'{R}{n}/plate.json')); d=np.array(Image.open(f'{R}{n}/depth.png').convert('RGB')).astype(np.uint32); inv=d[...,0]*256+d[...,1]
    if not m.get('edges'): inv=maximum_filter(inv,size=3); Image.fromarray(np.dstack([inv>>8,inv&255,d[...,2]]).astype(np.uint8)).save(f'{R}{n}/depth.png',optimize=True); m['edges']=1
    m['bloomZ']={}
    for g in m['bloom']:
        x=np.array(Image.open(f'{R}{n}/{g}.webp').convert('RGB')).astype(np.float32).max(-1); w=np.where(x>=245,1.,0.)*(inv>0); m['bloomZ'][g]=float((w*inv).sum()/max(w.sum(),1)/65535/m['near'])
    json.dump(m,open(f'{R}{n}/plate.json','w')); print(n,m['bloomZ'],round(m['near'],3))
