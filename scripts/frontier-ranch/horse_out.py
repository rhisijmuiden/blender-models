"""The stages after the mesh: skeleton and animation (rig), textures (paint), .glb files (export), pictures."""
import json, os, struct, sys, time
import numpy as np, bpy
from horse import LEVELS, SCALE, V, Grid, Skin, load_field, horse_skin
from horse_levels import load

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get('HORSE_OUT', f'{ROOT}/models/frontier-ranch')          # another folder for a trial
NAME = {'rider': 'cowboy-rider', 'draft': 'draft-horse'}


def save_picture(path, A, jpeg=None):
    """A: height x width x 3, 0..1, row 0 = bottom. Written by Blender without colour management."""
    h, w = A.shape[:2]; im = bpy.data.images.new('x', w, h, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB'; B = np.ones((h, w, 4), 'f4'); B[..., :3] = A; im.pixels.foreach_set(B.ravel()); im.update()
    bpy.context.scene.render.image_settings.file_format = 'JPEG' if jpeg else 'PNG'; im.filepath_raw = path; im.file_format = 'JPEG' if jpeg else 'PNG'; im.save(quality=jpeg or 0); bpy.data.images.remove(im)


def mesh_object(name, d, scale=1., colour=None):
    """Blender mesh of one level: uv, smooth normals, fur length as vertex colour, materials Hide and Eye"""
    F = d['F'][:, ::-1]; me = bpy.data.meshes.new(name); me.from_pydata((d['X'] * V(1, -1, 1) * scale).tolist(), [], F.tolist()); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', d['UV'][:, ::-1].astype('f4').ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.normals_split_custom_set_from_vertices((d['N'] * V(1, -1, 1)).tolist())
    for m in ('Hide', 'Eye'): me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', (d['M'] == d['mats'].index('eye')).astype('i4'))
    if colour is not None: a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(d['X']), 4), 'f4'); c[:, :3] = colour[:, None]; a.data.foreach_set('color', c.ravel())
    me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def vertex_fur(d):
    """length of the coat per point: only the skin of the horse has any"""
    from horse_paint import classes, fur_length
    mat, isl = classes(d); I = np.empty(len(d['X']), object); I[:] = ''; h = np.zeros(len(d['X'])); I[d['F'].ravel()] = np.repeat(isl, 3); h[d['F'].ravel()] = np.repeat(mat == 'hide', 3); return fur_length(d['X'], I.astype(str), h).astype('f4')


def occlusion(d, size, work):
    """soft shade of everything on everything, baked by Blender"""
    bpy.ops.wm.read_factory_settings(use_empty=True); o = mesh_object('ao', d); S = bpy.context.scene; S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(q, 'use', q.type == 'OPTIX') for q in p.devices]; S.cycles.device = 'GPU'
    except Exception: S.cycles.device = 'CPU'
    S.cycles.samples = 96; S.world = bpy.data.worlds.new('w'); S.world.light_settings.distance = .28; im = bpy.data.images.new('ao', size, size, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for m in o.data.materials: m.use_nodes = True; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.bake(type='AO', margin=6, margin_type='EXTEND', use_clear=True); A = np.empty(size * size * 4, 'f4'); im.pixels.foreach_get(A); A = A.reshape(size, size, 4)[..., 0]; 
    for ax in (0, 1): A = .5 * A + .25 * np.roll(A, 1, ax) + .25 * np.roll(A, -1, ax)
    bpy.data.objects.remove(o); bpy.data.images.remove(im); return np.clip(A, .05, 1)


def paint(work, kind, only=None):
    """only: names of looks, or a number for a smaller test size"""
    import horse_paint as P
    t0 = time.time(); only = (only or '').split(','); test = [int(x) for x in only if x.isdigit()]; size = test[0] if test else LEVELS[''][1]; looks = P.LOOKS[kind]; want = [k for k in looks if (k or 'first') in only] or list(looks); ms = {k: load(work, k) for k in LEVELS}; M = ms['']; ao = bare = occlusion(M, 1024, work)
    if kind == 'draft':
        # the thin straps are missing in the far levels: they get shade without straps, and the full picture, which a game may use for all levels, only a soft trace
        from horse_levels import LOOSE, parts, without
        G = without(M, LOOSE + ('backpad',))[0]; b = occlusion(G, 1024, work); k = P.raster_mask(G['UV'], 1024); bare = np.where(k, np.maximum(b, ao), ao); ao = ao * .35 + bare * .65
    print('shade', round(time.time() - t0), flush=True)
    skin = horse_skin(work); grids = {n: load_field(work, n) for n in M['fields'] if n and n != 'horse'}; no = P.Noise(); B = P.bake(grids, skin, M, size, no, ao, looks['']); print('baked', round(time.time() - t0), flush=True); big = size >= 4096; tang = {}
    for k, d in ms.items(): o = mesh_object('t', d); o.data.calc_tangents(); n = len(o.data.loops); g = np.empty(n * 3, 'f4'); o.data.loops.foreach_get('tangent', g); s = np.empty(n, 'f4'); o.data.loops.foreach_get('bitangent_sign', s); tang[k] = np.concatenate([g.reshape(-1, 3, 3), s.reshape(-1, 3, 1)], -1)[:, ::-1]; bpy.data.objects.remove(o)
    obj = P.spread(B, B['NN'], 0); aop = P.spread(B, np.clip(B['ao'], 0, 1), 1.); have = B['have']
    for k, (tri, s) in LEVELS.items(): f = max(1, size // s); n = P.shrink(obj, have, f)[0] if f > 1 else obj; save_picture(f'{work}/normal{k}.jpg', P.tangent_map(ms[k], tang[k], P.unit(n + 1e-9), n.shape[0]), 91 if k == '' else 93)
    print('normals', round(time.time() - t0), flush=True)
    for c in want:
        col, rough = P.colours(B, looks[c], no); far = P.spread(B, P.colours(B | {'ao': P.shade(bare, B['rx'], B['ry'], size)}, looks[c], no)[0], .3) if c == '' and bare is not ao else None; col = P.spread(B, col, .3); save_picture(f'{work}/colour{c}.jpg', col, 91); print('look', c or 'first', round(time.time() - t0), flush=True)
        if c == '':
            r = P.spread(B, rough, .7); orm = np.stack([aop, r, np.zeros_like(r)], -1)
            for k, (tri, s) in LEVELS.items():
                f = max(1, size // s)
                if k: save_picture(f'{work}/colour{k}.jpg', P.shrink(own := col if far is None or k == '-medium' else far, have, f)[0] if f > 1 else own, 92)
                if k == '-low' and far is not None: orm[..., 0] = P.spread(B, np.clip(P.shade(bare, B['rx'], B['ry'], size), 0, 1), 1.)
                save_picture(f'{work}/orm{k}.jpg', orm if f == 1 else P.shrink(orm, have, f)[0], 84 if k == '' else 90)


def rig(work, kind, only=None):
    import horse_rig as R
    R.setup(kind); M = load(work); W = R.weights(M, M['names'], M['rules']); out = {'': W}
    for k in ('-medium', '-low', '-far'):
        if os.path.exists(f'{work}/mesh{k}.npz'): d = load(work, k); out[k] = R.four((W[M['F'][d['tri']]] * d['ba'][:, :, None]).sum(1))
    np.savez_compressed(f'{work}/weights.npz', **{'w' + k: w.astype('f4') for k, w in out.items()}); bpy.ops.wm.read_factory_settings(use_empty=True); s = SCALE[kind]; arm = R.armature(s); info = R.animate(arm, s); info['walk_stride_metres'] = round(R.WALK['stride'] * s, 3); info['run_stride_metres'] = round(R.RUN['stride'] * s, 3); json.dump(info, open(f'{work}/motion.json', 'w'), indent=1); print(len(R.ORDER), 'bones'); bpy.ops.wm.save_as_mainfile(filepath=f'{work}/rig.blend')


def skinned(name, d, work, kind, level, arm):
    import horse_rig as R
    R.setup(kind); W = np.load(f'{work}/weights.npz')['w' + level]; o = mesh_object(name, d, SCALE[kind], vertex_fur(d) if level in ('', '-medium') else None)
    for i, n in enumerate(R.ORDER):
        g = o.vertex_groups.new(name=n); w = W[:, i]
        for v in np.nonzero(w > 0)[0]: g.add([int(v)], float(w[v]), 'REPLACE')
    o.parent = arm; m = o.modifiers.new('Skeleton', 'ARMATURE'); m.object = arm; return o


def textured(path, out, pics):
    """puts the pictures into a .glb that Blender wrote without them"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:28 + n + struct.unpack('<I', b[20 + n:24 + n])[0]]; raw += b'\0' * (-len(raw) % 4); j['images'], j['textures'], j['samplers'] = [], [], [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]
    for k, f in pics: data = open(f, 'rb').read(); j['bufferViews'].append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data))); raw += data + b'\0' * (-len(data) % 4); j['images'].append(dict(name=k, mimeType='image/jpeg', bufferView=len(j['bufferViews']) - 1)); j['textures'].append(dict(sampler=0, source=len(j['images']) - 1))
    for m in j['materials']:
        for x in ('extras', 'doubleSided', 'extensions'): m.pop(x, None)
        m['pbrMetallicRoughness'] = dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1), metallicFactor=0., roughnessFactor=1.); m['occlusionTexture'] = dict(index=1, strength=1.); m['normalTexture'] = dict(index=2)
    for x in j['nodes'] + j['meshes'] + j.get('animations', []) + j.get('scenes', []): x.pop('extras', None)
    j['asset'] = dict(version='2.0', generator='blender-models'); j['buffers'] = [dict(byteLength=len(raw))]; J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(raw)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(raw), 0x4E4942) + raw)


CLIPS = 'with skeleton and the animations idle, graze, walk and run'
ABOUT = {'rider': {'': ('Cowboy on horseback', f'Cowboy with hat, bandana, vest and chaps on a saddled bay quarter horse, one mesh {CLIPS}. Full detail for close by.'), '-medium': ('Cowboy on horseback, medium detail', 'The cowboy on the bay horse for the middle distance, same skeleton, animations and UVs.'), '-low': ('Cowboy on horseback, low detail', 'The cowboy on the bay horse for further away, same skeleton, animations and UVs.'), '-far': ('Cowboy on horseback, far away', 'The cowboy on the bay horse in the distance, same skeleton, animations and UVs.'),
                   '-buckskin': ('Cowboy on horseback, buckskin', 'Cowboy in a striped shirt and black vest on a buckskin horse, full detail, same mesh and animations as the bay one.'), '-dark': ('Cowboy on horseback, dark', 'Cowboy in a checked shirt and canvas vest on a dark horse with white socks and blaze, full detail, same mesh and animations as the bay one.')},
         'draft': {'': ('Draft horse in harness', f'Heavy sorrel draft horse with light mane and feathered feet in collar harness, one mesh {CLIPS}. Full detail for close by.'), '-medium': ('Draft horse in harness, medium detail', 'The sorrel draft horse for the middle distance, same skeleton, animations and UVs.'), '-low': ('Draft horse in harness, low detail', 'The sorrel draft horse for further away, same skeleton, animations and UVs.'), '-far': ('Draft horse in harness, far away', 'The sorrel draft horse in the distance, same skeleton, animations and UVs.'), '-grey': ('Draft horse in harness, grey', 'Dapple grey draft horse in collar harness, full detail, same mesh and animations as the sorrel one.')}}
TAGS = {'rider': ['cowboy', 'rider', 'horse', 'animal', 'ranch', 'western', 'animated'], 'draft': ['horse', 'draft horse', 'harness', 'animal', 'ranch', 'western', 'animated']}


def export(work, kind, only=None):
    import horse_rig as R
    motion = json.load(open(f'{work}/motion.json')); name = NAME[kind]; want = only.split(',') if only else None
    for k, (title, text) in ABOUT[kind].items():
        if want and (k or 'first') not in want: continue
        lvl = k if k in LEVELS else ''; bpy.ops.wm.open_mainfile(filepath=f'{work}/rig.blend'); arm = bpy.data.objects['Skeleton']; d = load(work, lvl); o = skinned('Rider' if kind == 'rider' else 'Horse', d, work, kind, lvl, arm); folder = f'{OUT}/{name}{k}'; os.makedirs(folder, exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; raw = f'{work}/raw.glb'; bpy.context.scene.render.fps = R.FPS; near = lvl in ('', '-medium')
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_yup=True, export_normals=True, export_tangents=near, export_vertex_color='ACTIVE' if near else 'NONE', export_all_vertex_colors=False, export_materials='EXPORT', export_skins=True, export_influence_nb=4, export_def_bones=False, export_morph=False, export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True, export_anim_single_armature=True, export_cameras=False, export_lights=False, export_extras=False)
        out = f'{folder}/{name}{k}.glb'; textured(raw, out, (('colour', f'{work}/colour{k}.jpg'), ('ao_roughness_metal', f'{work}/orm{lvl}.jpg'), ('normal', f'{work}/normal{lvl}.jpg'))); b = open(raw, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); bones = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
        info = dict(name=title, description=text, tags=TAGS[kind], project='Longhorn Legacy', script='scripts/frontier-ranch/horse.py', triangles=int(len(d['F'])), texture=LEVELS[lvl][1], materials=[m['name'] for m in j['materials']], animations={n: dict(seconds=v['seconds'], frames=v['frames']) for n, v in motion.items() if isinstance(v, dict)}, walk_stride_metres=motion['walk_stride_metres'], run_stride_metres=motion['run_stride_metres'], bones=bones)
        if near: info['vertex_colour'] = 'red, green and blue hold the fur length from 0 (bare) to 1; do not multiply it into the colour'
        open(f'{folder}/model.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(info, indent=2) + '\n'); print(name + k, len(d['F']), len(bones), 'bones', round(os.path.getsize(out) / 1e6, 2), 'MB', flush=True)


def pictures(work, kind, only=None):
    """catalogue pictures. The vertex colour (fur length) is left out of a copy first: viewers would multiply it into the colour"""
    sys.path.insert(0, f'{ROOT}/scripts/shared'); import preview
    for k in ABOUT[kind]:
        if only and (k or 'first') not in only.split(','): continue
        f = f'{OUT}/{NAME[kind]}{k}/{NAME[kind]}{k}'; b = open(f + '.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j.pop('animations', None)
        for m in j['meshes']:
            for p in m['primitives']: p['attributes'].pop('COLOR_0', None)
        J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); open(f'{work}/show.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(J) + len(b) - 20 - n) + struct.pack('<II', len(J), 0x4E4F534A) + J + b[20 + n:]); preview.render(f'{work}/show.glb', f + '.png', 512, 48, 12, 64)
