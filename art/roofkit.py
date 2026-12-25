from common import *
def fab(n,c,p=None,c2='#fff',sc=6): # woven cloth with a simple printed pattern
    m=mat(n,c,.95,sheen=.35,bump=.35,bscale=260); T=NT(m.node_tree); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); co=T.n('ShaderNodeTexCoord'); mp=T.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,)*3; T.l(co.outputs['Object'],mp.inputs[0])
    if p=='stripe': t=T.n('ShaderNodeTexWave',bands_direction='X',wave_profile='SAW'); t.inputs['Scale'].default_value=1; o=t.outputs[1]
    elif p=='check': t=T.n('ShaderNodeTexChecker'); t.inputs['Scale'].default_value=1; o=t.outputs[1]
    elif p=='dots': t=T.n('ShaderNodeTexVoronoi'); t.inputs['Randomness'].default_value=0; o=t.outputs[0]
    else: return m
    T.l(mp.outputs[0],t.inputs[0]); r=T.n('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=lin(c2); r.color_ramp.elements[1].color=lin(c); r.color_ramp.elements[1].position=.28 if p=='dots' else .5; 
    if p=='stripe':
        for q,cc in((.12,c),(.3,c2),(.36,'#f2b134'),(.44,c2)): e=r.color_ramp.elements.new(q); e.color=lin(cc)
    T.l(o,r.inputs[0]); T.l(r.outputs[0],b.inputs['Base Color']); return m
def soft(name,size,loc,m,rot=(0,0,0),puff=.35,wr=.02,id=0,tuft=False):
    """stuffed cloth: a box that bulges, with wrinkles"""
    n=36; V=[];F=[]; sx,sy,sz=size
    for side in(0,1):
        for j in range(n+1):
            for i in range(n+1):
                u,v=i/n*2-1,j/n*2-1; e=(1-abs(u)**(5 if tuft else 3.2))**.5*(1-abs(v)**(5 if tuft else 3.2))**.5; h=sz/2*(e**(.55 if tuft else .8)); h*=1+puff*.3*(1-u*u)*(1-v*v)*(0 if tuft else 1)
                if tuft: h-=.16*sz*max(0,math.cos(u*pi*4)*math.cos(v*pi*3))**6*e
                w=wr*(mn.noise((u*3.1+loc[0],v*3.1,side*5+loc[1]))+.5*mn.noise((u*8,v*8+loc[0],side*3)))*e; V.append((u*sx/2*(1-.05*(1-e)),v*sy/2*(1-.05*(1-e)),(h+w)*(1 if side else -1)))
    k=(n+1)**2
    for j in range(n):
        for i in range(n): q=j*(n+1)+i; F.append((q+k,q+k+1,q+k+n+2,q+k+n+1)); F.append((q,q+n+1,q+n+2,q+1))
    return new(name,mesh(name,V,F),m,loc,rot,id=id,smooth=True)
