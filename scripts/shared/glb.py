"""Reads a .glb that Blender exported without textures and writes it again with images and full glTF materials."""
import json, struct, io, numpy as np
from PIL import Image
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
lin=lambda s:np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4); srgb=lambda l:np.where(l<.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055)
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); raw=b[28+n:]
        s.bv=[(v,raw[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]) for v in s.j['bufferViews']]; s.img={}; s.tex={}
        for a in s.j['accessors']:      # sparse accessors (morph targets) become ordinary ones
            if 'sparse' not in a and 'bufferView' in a: continue
            c=NC[a['type']]; x=np.zeros((a['count'],c),CT[a['componentType']]); p=a.pop('sparse',None)
            if 'bufferView' in a: x[:]=s.get(s.j['accessors'].index(a))
            if p: I,W=p['indices'],p['values']; f=lambda o,t,n:np.frombuffer(s.bv[o['bufferView']][1],t,n,o.get('byteOffset',0)); x[f(I,CT[I['componentType']],p['count']).astype('i8')]=f(W,CT[a['componentType']],p['count']*c).reshape(-1,c)
            a['bufferView']=s.view(x.tobytes()); a.pop('byteOffset',None)
    def view(s,data,**k): s.bv.append((dict(buffer=0,**k),data)); return len(s.bv)-1
    def get(s,i):
        a=s.j['accessors'][i]; v,d=s.bv[a['bufferView']]; c=NC[a['type']]; assert 'byteStride' not in v
        return np.frombuffer(d,CT[a['componentType']],a['count']*c,a.get('byteOffset',0)).reshape(-1,c)
    def put(s,x,typ,ct,norm=False,target=34962):
        x=np.ascontiguousarray(x.astype(CT[ct])); a=dict(bufferView=s.view(x.tobytes(),target=target),componentType=ct,count=len(x),type=typ)
        if norm:a['normalized']=True
        if typ=='VEC3' and ct==5126:a['min']=x.min(0).tolist(); a['max']=x.max(0).tolist()
        s.j['accessors'].append(a); return len(s.j['accessors'])-1
    def image(s,key,arr,fmt='JPEG',q=92):
        if key not in s.img:
            b=io.BytesIO()
            if isinstance(arr,bytes): data=arr; fmt='PNG' if arr[:4]==b'\x89PNG' else 'JPEG'
            else: Image.fromarray(arr).save(b,fmt,**({'quality':q,'subsampling':0} if fmt=='JPEG' else {'optimize':True})); data=b.getvalue()
            s.j.setdefault('images',[]).append(dict(name=key,mimeType='image/png' if fmt=='PNG' else 'image/jpeg',bufferView=s.view(data)))
            s.j.setdefault('samplers',[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]); s.j.setdefault('textures',[]).append(dict(sampler=0,source=len(s.j['images'])-1)); s.img[key]=len(s.j['textures'])-1
        return s.img[key]
    def save(s,p):
        # drop unused accessors and buffer views
        used=set()
        for m in s.j['meshes']:
            for q in m['primitives']: used|=set(q['attributes'].values())|{q['indices']}|{x for t in q.get('targets',[]) for x in t.values()}
        for k in s.j.get('skins',[]): used.add(k['inverseBindMatrices'])
        for a in s.j.get('animations',[]):
            for c in a['samplers']: used|={c['input'],c['output']}
        mp={o:i for i,o in enumerate(sorted(used))}; A=s.j['accessors']; s.j['accessors']=[A[o] for o in sorted(used)]
        for m in s.j['meshes']:
            for q in m['primitives']: q['attributes']={k:mp[v] for k,v in q['attributes'].items()}; q['indices']=mp[q['indices']]; q.update({'targets':[{k:mp[v] for k,v in t.items()} for t in q['targets']]} if 'targets' in q else {})
        for k in s.j.get('skins',[]): k['inverseBindMatrices']=mp[k['inverseBindMatrices']]
        for a in s.j.get('animations',[]):
            for c in a['samplers']: c['input']=mp[c['input']]; c['output']=mp[c['output']]
        uv=sorted({a['bufferView'] for a in s.j['accessors']}|{i['bufferView'] for i in s.j.get('images',[])}); vm={o:i for i,o in enumerate(uv)}; V=[];B=b''
        parts=[];off=0
        for o in uv:
            v,d=s.bv[o]; v={k:x for k,x in v.items() if k not in('byteOffset','byteLength')}; v.update(byteOffset=off,byteLength=len(d)); V.append(v); d=bytes(d)+b'\0'*(-len(d)%4); parts.append(d); off+=len(d)
        for x in s.j['accessors']+s.j.get('images',[]): x['bufferView']=vm[x['bufferView']]
        s.j['bufferViews']=V; B=b''.join(parts); s.j['buffers']=[dict(byteLength=len(B))]; s.j['asset'].pop('extras',None)
        for n in s.j['nodes']+s.j['meshes']+s.j['materials']: n.pop('extras',None)
        J=json.dumps(s.j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4)
        open(p,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(B))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x4E4942)+B)
def rd(p): return np.asarray(Image.open(p))
def nr(g,key,path,fmt='JPEG'):
    """packed normal xy + roughness -> glTF normal and metallic-roughness maps"""
    a=rd(path)[...,:3].astype('f4')/255; x=a[...,0]*2-1; y=a[...,1]*2-1; z=np.sqrt(np.clip(1-x*x-y*y,.0,1)); z=np.maximum(z,.05); l=np.sqrt(x*x+y*y+z*z); n=np.stack([x/l,y/l,z/l],-1)
    o=np.zeros_like(a); o[...,0]=1; o[...,1]=a[...,2]; u=lambda v:(np.clip(v,0,1)*255+.5).astype('u1')
    return g.image(key+'_normal',u(n*.5+.5),fmt,95),g.image(key+'_roughness',u(o),'JPEG',90)
def tx(i,**k): return dict(index=i,**k)
def pbr(g,bc=None,mr=None,n=None,f=(1,1,1),metal=0.,rough=1.,ns=1.,**k):
    p=dict(baseColorFactor=[*map(float,f),1.],metallicFactor=metal,roughnessFactor=rough); m=dict(pbrMetallicRoughness=p,**k)
    if bc is not None:p['baseColorTexture']=tx(bc)
    if mr is not None:p['metallicRoughnessTexture']=tx(mr)
    if n is not None:m['normalTexture']=tx(n,**({'scale':ns} if ns!=1 else {}))
    return m
