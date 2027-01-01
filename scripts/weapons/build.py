"""Builds the models of the weapons collection: detailed shapes, one baked texture atlas each, and a picture.
pip install bpy==5.3.1 numpy pillow ; python build.py [model ...]      without names: all of them. Every model bakes for some minutes.
Moving parts are their own objects. Bolt-action and other long rifles: Bolt, Magazine, Suppressor, Scope (bipod and trigger belong to Body). Assault rifle and pistol also have Slide or Trigger. Empties: Grip, Muzzle, and ScopeEye on the chassis rifles."""
import sys,os,math,json,tempfile,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); sys.path[:0]=[HERE,os.path.join(HERE,'..','shared')]
import bpy,numpy as np,rifle
from mathutils import Matrix,Vector
# lighter shapes than for a close-up render
_l=rifle.lathe
def lathe(name,prof,m,origin=(0,0,0),axis='X',n=72,knurl=None,bw=.008):
    r=max(p[1] for p in prof)
    if not knurl:
        n=max(12,min(n,int(24+r*210))) if n>8 else n
        if name in('ls','hex','screw'): n=min(n,12)
    o=_l(name,prof,m,origin,axis,n,knurl,bw if r>.06 else 0)
    if name=='band':      # a ring: without its two end caps, which would cover the lens
        import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if len(f.verts)>4],context='FACES'); b.to_mesh(o.data); b.free()
    return o
rifle.lathe=lathe; _b=rifle.bevel; rifle.bevel=lambda o,w=.02,s=3:_b(o,w,min(s,3 if w>.04 else 2) if w>.011 else 1)
import rifles,sidearms as sa,glb,preview
# name: shape, atlas size, title, description, tags
MODELS={
 'chassis-rifle':(('chassis','long','standard','suppressor'),3072,'Chassis rifle','Modern bolt-action sniper rifle with a folding stock, long scope, suppressor and bipod.',['sniper','bolt-action']),
 'chassis-rifle-compact':(('chassis','compact','short','stubby'),3072,'Chassis rifle, compact','Chassis rifle with a small scope, short magazine and short suppressor.',['sniper','bolt-action']),
 'chassis-rifle-night':(('chassis','night','long','wrapped'),3072,'Chassis rifle, night','Chassis rifle with a digital night sight, long magazine and cloth-wrapped suppressor.',['sniper','bolt-action','night-vision']),
 'classic-rifle':(('classic',),3072,'Classic rifle','Bolt-action hunting rifle with a walnut stock and field scope.',['sniper','bolt-action','hunting']),
 'thumbhole-rifle':(('thumb',),3072,'Thumbhole rifle','Bolt-action sniper rifle with a thumbhole stock, muzzle brake and bipod.',['sniper','bolt-action']),
 'heavy-rifle':(('heavy',),3072,'Heavy rifle','Large long-range rifle with a heavy barrel, carrying handle and muzzle brake.',['sniper','bolt-action','long-range']),
 'marksman-rifle':(('semi',),3072,'Marksman rifle','Suppressed semi-automatic rifle with a compact scope and bipod.',['sniper','semi-automatic']),
 'bullpup-rifle':(('bull',),3072,'Bullpup rifle','Compact rifle with the magazine behind the grip and a short suppressor.',['sniper','bullpup']),
 'assault-rifle':('assault',2048,'Assault rifle','Suppressed assault rifle with a red dot sight and foregrip.',['assault-rifle']),
 'pistol-suppressed':('pistol',2048,'Suppressed pistol','Pistol with a suppressor and a separate slide.',['pistol']),
 'rifle-cartridge':('cartridge',512,'Rifle cartridge','Brass rifle cartridge. Case and Bullet are separate parts.',['ammunition']),
}
def shape(k):
    if isinstance(k,tuple): rifles.build(*k)
    elif k=='cartridge': rifle.cartridge((0,0,0),0,rifle.mat('Brass',(.60,.36,.12),1,.24,0,.02,200),rifle.mat('Copper',(.50,.20,.10),1,.28))
    else: sa.setup(); getattr(sa,k)()
def build(KEY):
    kind,SIZE,title,text,tags=MODELS[KEY]; rifle.reset(); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); S=bpy.context.scene
    rifle.C=bpy.data.collections.new('shape'); S.collection.children.link(rifle.C); shape(kind); C=rifle.C; bpy.context.view_layer.update()
    SC={'scope','zoomring','lensF','lensR','tur','tick','band','ring','mount','clamp','lug','ls','nut','zr','body','eye','obj','kp','pl','cap','led','mt','m','dot','dg','dk'}
    GR={**dict.fromkeys(['bolt','shroud','arm','boltarm','bc'],'Bolt'),**dict.fromkeys(['mag','rib','magfoot','mr','mf'],'Magazine'),**dict.fromkeys(['suppressor','bore','sup','bd','ps'],'Suppressor'),**dict.fromkeys(['bpmount','bppivot','bphead','leg1','leg2','foot'],'Bipod'),'case':'Case','bullet':'Bullet',**dict.fromkeys(SC,'Scope'),**dict.fromkeys(['trigger','trg'],'Trigger')}
    if KEY=='pistol-suppressed': GR.update({k:'Slide' for k in('slide','sr','fs','rs','chamber')}); GR['mb']='Magazine'
    if KEY=='assault-rifle': [GR.pop(k,0) for k in('body',)]
    ORG=Vector({'assault-rifle':(-.85,0,-.75),'pistol-suppressed':(-.75,0,-.65),'bullpup-rifle':(.07,0,-.75)}.get(KEY,(-1.28,0,-.75)))
    M=Matrix.Scale(.1,4)@Matrix.Rotation(-math.pi/2,4,'Z')@Matrix.Translation(-ORG)
    dg=bpy.context.evaluated_depsgraph_get(); by={}
    for o in list(C.objects):
        if o.get('cutter') or o.hide_render: continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world)
        if not me.polygons: continue
        base=o.name.split('.')[0]; n=bpy.data.objects.new('x_'+base,me); S.collection.objects.link(n); by.setdefault(o.get('grp') or GR.get(base,'Body'),[]).append(n)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    G={}
    for g,L in by.items():
        bpy.ops.object.select_all(action='DESELECT'); [n.select_set(True) for n in L]; bpy.context.view_layer.objects.active=L[0]
        if len(L)>1: bpy.ops.object.join()
        L[0].name=g; G[g]=L[0]
    def sel(): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in G.values()]; setattr(bpy.context.view_layer.objects,'active',next(iter(G.values())))
    sel()
    for o in G.values():
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(55),island_margin=0,correct_aspect=False,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0015,rotate=True,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    S.render.engine='CYCLES'; S.cycles.use_denoising=False; S.render.threads_mode='FIXED'; S.render.threads=int(os.environ.get('THREADS',os.cpu_count())); S.world=bpy.data.worlds.new('w')
    mats=[m for m in bpy.data.materials if any(m in list(o.data.materials) for o in G.values())]
    for m in mats:
        n=m.node_tree.nodes
        m['b']=next(x for x in n if x.type=='BSDF_PRINCIPLED').name
        for t,k in(('ShaderNodeEmission','BAKE_E'),('ShaderNodeTexImage','BAKE_T'),('ShaderNodeCombineColor','BAKE_C')): n.new(t).name=k
    def image(k,s,d): i=bpy.data.images.new(k,s,s); i.colorspace_settings.name='Non-Color' if d else 'sRGB'; return i
    def bake(kind,img,spp,src=None):
        S.cycles.samples=spp
        for m in mats:
            n=m.node_tree.nodes;l=m.node_tree.links;b=n[m['b']];e=n['BAKE_E'];o=next(x for x in n if x.type=='OUTPUT_MATERIAL');n['BAKE_T'].image=img;n.active=n['BAKE_T']
            def feed(s,d):
                for k in list(d.links): l.remove(k)
                if s.links: l.new(s.links[0].from_socket,d)
                else: v=s.default_value; d.default_value=v if not hasattr(v,'__len__') else tuple(v)
            if src=='color': feed(b.inputs['Base Color'],e.inputs[0]); l.new(e.outputs[0],o.inputs[0])
            elif src=='orm': c=n['BAKE_C'];feed(b.inputs['Roughness'],c.inputs[1]);feed(b.inputs['Metallic'],c.inputs[2]);c.inputs[0].default_value=1;l.new(c.outputs[0],e.inputs[0]);l.new(e.outputs[0],o.inputs[0])
            else: l.new(b.outputs[0],o.inputs[0])
        sel(); bpy.ops.object.bake(type=kind,margin=5,use_clear=True)
    col=image('albedo',SIZE,0);orm=image('orm',SIZE,1);nor=image('normal',SIZE,1);ao=image('ao',SIZE//2,1)
    bake('EMIT',col,12,'color');bake('EMIT',orm,8,'orm');bake('NORMAL',nor,8);bake('AO',ao,32)
    def px(i,s): a=np.zeros(s*s*4,'f');i.pixels.foreach_get(a);return (np.clip(a.reshape(s,s,4)[::-1,:,:3],0,1)*255+.5).astype('u1')
    c,o_,n_=px(col,SIZE),px(orm,SIZE),px(nor,SIZE);k=px(ao,SIZE//2)[...,0].astype('f4');o_[...,0]=np.clip(k*1.15,0,255).astype('u1').repeat(2,0).repeat(2,1)
    am=bpy.data.materials.new('RifleAtlas');le=bpy.data.materials.new('RifleLens')
    for o in G.values():
        isl=np.array([m.name.startswith(('Lens','Glass')) for m in o.data.materials]);mi=np.zeros(len(o.data.polygons),'i');o.data.polygons.foreach_get('material_index',mi);mi=isl[mi].astype('i');o.data.materials.clear();o.data.materials.append(am)
        if mi.any():o.data.materials.append(le)
        o.data.polygons.foreach_set('material_index',mi)
        for a in [a.name for a in o.data.attributes if a.name not in('UVMap','material_index','sharp_face','custom_normal','position') and not a.name.startswith('.')]:
            try:o.data.attributes.remove(o.data.attributes[a])
            except Exception:pass
    for o in G.values(): o.data.transform(M)      # baked in the studio units of 10 cm, now metres
    P=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in G.values()]); lo,hi=P.min(0),P.max(0); off=Vector((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
    for o in G.values(): o.data.transform(Matrix.Translation(off)); o.data.name=o.name
    E={} if kind=='cartridge' else {'Grip':off,'Muzzle':M@Vector((0,0,0))+off}
    if E: E['Muzzle'].y=lo[1]+off.y
    if kind[0]=='chassis': E['ScopeEye']=M@Vector((-2.35,0,rifles.SZ))+off
    for k_,p in E.items(): e=bpy.data.objects.new(k_,None); S.collection.objects.link(e); e.location=p
    out=os.path.join(ROOT,'models','weapons',KEY); os.makedirs(out,exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        raw=os.path.join(t,'raw.glb'); bpy.ops.export_scene.gltf(filepath=raw,export_format='GLB',export_materials='EXPORT',export_image_format='NONE',use_visible=True); g=glb.Glb(raw)
    for i,m in enumerate(g.j['materials']):
        if m['name'].startswith('RifleAtlas'): q=g.image('orm',o_,'JPEG',93); x=glb.pbr(g,g.image('albedo',c,'JPEG',93),q,g.image('normal',n_,*(('JPEG',96) if SIZE>2048 else ('PNG',))),metal=1.,occlusionTexture=glb.tx(q)); x['name']='Atlas'
        else: x=glb.pbr(g,f=[float(glb.lin(np.array(v))) for v in(.012,.018,.032)],metal=.3,rough=.03,extensions={'KHR_materials_clearcoat':{'clearcoatFactor':1.,'clearcoatRoughnessFactor':.02}}); x['name']='Lens'; g.j['extensionsUsed']=['KHR_materials_clearcoat']
        g.j['materials'][i]=x
    g.save(os.path.join(out,KEY+'.glb')); json.dump(dict(name=title,description=text,tags=['weapon']+tags,project='Quiet Ridge',script='scripts/weapons/build.py'),open(os.path.join(out,'model.json'),'w'),indent=2); open(os.path.join(out,'model.json'),'a').write('\n')
    preview.render(os.path.join(out,KEY+'.glb'),os.path.join(out,KEY+'.png'),yaw=-52,pitch=14,threads=int(os.environ.get('THREADS',0))); print('BUILT',KEY,list(G),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:] or MODELS: build(k)
