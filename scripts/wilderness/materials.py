"""glTF materials for the names used in nature.py and fort.py. Set T to the folder that textures.py wrote."""
import json, numpy as np
from glb import rd, nr, tx, pbr, lin, srgb
T = ''
def tint(path,col=(1,1,1),k=1.,grey=0.,add=None):
    a=rd(T+path); c=lin(a[...,:3].astype('f4')/255)*lin(np.array(col,'f4'))*k
    if grey: c=c*(1-grey)+(c@np.array([.45,.42,.13]))[...,None]*np.array([.99,1,.9])*grey
    c=(np.clip(srgb(c),0,1)*255+.5).astype('u1'); return np.concatenate([c,a[...,3:]],-1) if a.shape[2]==4 else c
def rust():
    z=rd(T+'noise.png').astype('f4')/255; z=z if z.ndim==3 else np.stack([z]*4,-1); h,w=z.shape[:2]; yy,xx=np.mgrid[0:h,0:w]
    b=z[(yy*2)%h,(xx*2)%w]; st=z[(yy//4)%h,(xx*5)%w][...,1]; r=z[...,0]*.6+b[...,1]*.35+st*.25+.09; t=np.clip((r-.62)/.24,0,1); t=t*t*(3-2*t)
    paint=(.62+.62*z[...,1])*(.86+.28*st)*.62; ox=np.array([.115,.05,.024])*(1-b[...,:1])+np.array([.24,.115,.052])*b[...,:1]
    c=paint[...,None]*(1-t[...,None])+np.clip(ox/.22,0,1)*t[...,None]; mr=np.stack([np.ones_like(t),.6*(1-t)+.92*t,.35*(1-t)+.05*t],-1)
    return (srgb(np.clip(c,0,1))*255+.5).astype('u1'),(mr*255+.5).astype('u1')
def material(g,n):
    wood=dict(wood=((1,.96,.9),0),plank=((.80,.77,.74),.62),log=((.92,.88,.84),.72),roof=((.60,.57,.58),0))
    if n in wood: c,gr=wood[n]; a,b=nr(g,'wood',T+'wood_nr.png'); return pbr(g,g.image(n+'_albedo',tint('wood_albedo.jpg',c,1,gr)),b,a)
    if n=='bark': a,b=nr(g,'bark',T+'bark_nr.png'); return pbr(g,g.image('bark_albedo',tint('bark_albedo.jpg',k=1.3)),b,a,ns=1.3)
    if n in('branch','leaf'):
        c=(1.18,1.16,1.05) if n=='leaf' else (1,1,1); return pbr(g,g.image(n+'_albedo',tint(n+'.png',c,1.4 if n=='leaf' else 2.1),'PNG'),rough=.85,alphaMode='MASK',alphaCutoff=.46,doubleSided=True)
    if n in('rock','stone'):
        a,_=nr(g,'rock',T+'rock_nr.png'); t=lin(rd(T+'rock_albedo.jpg')[...,:3]/255.); return pbr(g,g.image('rock_albedo',tint('rock_albedo.jpg',k=.55+.45*6*float(t.mean()))),None,a,rough=.88)
    if n=='scrap':
        a,b=rust(); return pbr(g,g.image('rust_albedo',a),g.image('rust_metallic_roughness',b),metal=1.)
    L=lambda *c:lin(np.array(c,'f8')).tolist(); E=lambda c,s:dict(emissiveFactor=c,extensions={'KHR_materials_emissive_strength':{'emissiveStrength':s}}) if s>1 else dict(emissiveFactor=[x*s for x in c])
    if n=='glow': return pbr(g,f=L(1,.8,.5),**E(L(1,.66,.32),2.2))
    if n=='pane': return pbr(g,f=L(.3,.2,.12),rough=.12,**E(L(1,.6,.28),.75))
    if n=='pane_dark': return pbr(g,f=L(.035,.04,.042),rough=.14)
    if n=='steel': return pbr(g,f=L(.42,.40,.38),metal=.85,rough=.5)
    if n=='rubber': return pbr(g,f=L(.03,.029,.028),rough=.9)
    if n=='copper': return pbr(g,f=L(.78,.48,.32),metal=1.,rough=.3)
    if n=='brass': return pbr(g,f=L(.86,.66,.34),metal=1.,rough=.24)
    if n=='canvas':
        m=pbr(g,None,None,g.image('fabric_normal',rd(T+'fabric_n.png')[...,:3],'JPEG',95),f=L(.36,.34,.24),rough=.95); m['normalTexture']['extensions']={'KHR_texture_transform':{'scale':[6,6]}}; return m
    if n=='target': a,_=nr(g,'rock',T+'rock_nr.png'); return pbr(g,None,None,a,f=L(.86,.80,.70),rough=.55,ns=.15)
    raise KeyError(n)
def fix(g):
    names=[m['name'] for m in g.j['materials']]; ext=set()
    for m in g.j['meshes']:
        for q in m['primitives']:
            n=names[q['material']]; at=q['attributes']
            if 'COLOR_0' in at:
                c=g.get(at['COLOR_0']).astype('f4')/65535
                # wind and shade masks become a plain shade; real colours stay
                sh={'bark':(.7,1),'branch':(.6,1),'leaf':(.5,1),'rock':(.6,1),'stone':(.6,1)}.get(n)
                if sh: k=sh[0]+(sh[1]-sh[0])*c[:,1:2]; c=np.concatenate([np.repeat(k,3,1),np.ones_like(k)],1); at['COLOR_0']=g.put(np.round(c*65535),'VEC4',5123,True)
                elif n in('glow','pane','pane_dark','rubber','brass','target'): at['COLOR_0']=g.put(np.full((len(c),4),65535),'VEC4',5123,True)
            if n in('rock','stone'):     # box projection: the game does this in a shader
                I=g.get(q['indices'])[:,0].astype('i8'); P=g.get(at['POSITION'])[I]; N=g.get(at['NORMAL'])[I]; t=P.reshape(-1,3,3); f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ax=np.abs(f).argmax(1).repeat(3); s=np.sign(np.take_along_axis(f.repeat(3,0),ax[:,None],1))[:,0]; s[s==0]=1
                sc=1.4 if n=='stone' else .42; uv=np.where((ax==0)[:,None],np.stack([-s*P[:,2],-P[:,1]],1),np.where((ax==1)[:,None],np.stack([P[:,0],s*P[:,2]],1),np.stack([s*P[:,0],-P[:,1]],1)))*sc
                C=g.get(at['COLOR_0'])[I]; X=np.concatenate([P,N,uv,C.astype('f4')],1).astype('f4'); U,inv=np.unique(X,axis=0,return_inverse=True); q['attributes']=dict(POSITION=g.put(U[:,:3],'VEC3',5126),NORMAL=g.put(U[:,3:6],'VEC3',5126),TEXCOORD_0=g.put(U[:,6:8],'VEC2',5126),COLOR_0=g.put(U[:,8:],'VEC4',5123,True)); q['indices']=g.put(inv.reshape(-1,1),'SCALAR',5125,target=34963)
    for i,n in enumerate(names):
        m=material(g,n); m['name']=n; g.j['materials'][i]=m; s=json.dumps(m); ext|={e for e in('KHR_materials_emissive_strength','KHR_texture_transform') if e in s}
    if ext: g.j['extensionsUsed']=sorted(ext|set(g.j.get('extensionsUsed',[])))
