"""The stages after the mesh: skeleton and animation (rig), textures (paint), .glb files (export), pictures."""
import json, os, struct, sys, time
import numpy as np, bpy
from longhorn import load_mesh, LEVELS, Skin, V
import longhorn_shape as shape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAME = 'longhorn-cow'


def save_picture(path, A, jpeg=None):
    """A: height x width x 1 or 3, 0..1, row 0 = bottom. Written by Blender without colour management."""
    h, w = A.shape[:2]; A = A if A.ndim == 3 else A[..., None]; A = np.repeat(A, 3, 2) if A.shape[2] == 1 else A
    im = bpy.data.images.new('x', w, h, alpha=False, float_buffer=False); im.colorspace_settings.name = 'sRGB'; B = np.ones((h, w, 4), 'f4'); B[..., :3] = A; im.pixels.foreach_set(B.ravel()); im.update()
    S = bpy.context.scene; S.render.image_settings.file_format = 'JPEG' if jpeg else 'PNG'; im.filepath_raw = path; im.file_format = 'JPEG' if jpeg else 'PNG'
    im.save(quality=jpeg or 0); bpy.data.images.remove(im)


def mesh_object(name, d, colour=None):
    """Blender mesh of one level: uv, smooth normals, fur length as vertex colour, materials Hide and Eye"""
    from longhorn_paint import EYE
    me = bpy.data.meshes.new(name); me.from_pydata(d['X'].tolist(), [], d['T'].tolist()); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', d['UV'].astype('f4').ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(d['T']), bool)); me.normals_split_custom_set_from_vertices(d['N'].tolist())
    for m in ('Hide', 'Eye'): me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('material_index', (d['L'] == EYE).astype('i4'))
    if colour is not None:
        a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(d['X']), 4), 'f4'); c[:, :3] = colour[:, None]; a.data.foreach_set('color', c.ravel())
    me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def vertex_fur(d):
    from longhorn_paint import zone, fur_length
    L = np.zeros(len(d['X']), 'i4'); L[d['T'].ravel()] = np.repeat(d['L'], 3); return fur_length(zone(d['X'] * V(1, -1, 1), L)).astype('f4')


def paint(work):
    import longhorn_paint as P
    t0 = time.time(); ms = load_mesh(work); skin = Skin(work); no = P.Noise(); size = LEVELS[''][1]; size = int(os.environ.get('LONGHORN_TEXTURE', size)); M = ms['']
    B = P.bake(work, skin, M, size, no); print('baked', round(time.time() - t0), flush=True); only = os.environ.get('LONGHORN_COATS'); coats = P.COATS if only is None else [c for c in P.COATS if (c or 'red') in only.split(',')]
    tang = {}
    for k, d in ms.items():
        o = mesh_object('t', d); o.data.calc_tangents(); n = len(o.data.loops); g = np.empty(n * 3, 'f4'); o.data.loops.foreach_get('tangent', g); s = np.empty(n, 'f4'); o.data.loops.foreach_get('bitangent_sign', s); tang[k] = np.concatenate([g.reshape(-1, 3, 3), s.reshape(-1, 3, 1)], -1); bpy.data.objects.remove(o)
    obj = P.spread(B, B['NN'], 0); ao = P.spread(B, np.clip(B['ao'] * (.90 + .10 * np.clip(B['clump'] + .5, -1, 1) * np.clip(B['fur'] * 2, 0, 1)), 0, 1), 1.); have = B['have']
    for k, (tri, s) in LEVELS.items():
        f = LEVELS[''][1] // s; f = f if size == LEVELS[''][1] else max(1, size // s); n, _ = P.shrink(obj, have, f) if f > 1 else (obj, 0); n = P.unit(n + 1e-9); save_picture(f'{work}/normal{k}.jpg', P.tangent_map(ms[k], tang[k], n, n.shape[0]), 92 if k == '' else 93)
    print('normals', round(time.time() - t0), flush=True)
    for c in coats:
        col, rough = P.colours(B, c, no); col = P.spread(B, col, .3); r = P.spread(B, rough, .7); save_picture(f'{work}/colour{c}.jpg', col, 91)
        if c == '':
            orm = np.stack([ao, r, np.zeros_like(r)], -1)
            for k, (tri, s) in LEVELS.items():
                f = max(1, size // s)
                if k: save_picture(f'{work}/colour{k}.jpg', P.shrink(col, have, f)[0], 92)
                save_picture(f'{work}/orm{k}.jpg', orm if f == 1 else P.shrink(orm, have, f)[0], 84 if k == '' else 90)
        print('coat', c or 'red', round(time.time() - t0), flush=True)


def rig(work):
    import longhorn_rig as R
    ms = load_mesh(work); arm = R.armature(); W = R.weights(ms[''], arm); info = R.animate(arm); np.savez_compressed(f'{work}/weights.npz', W=W.astype('f4'), X=ms['']['X'])
    info['stride_metres'] = R.STRIDE; json.dump(info, open(f'{work}/motion.json', 'w'), indent=1); bpy.ops.wm.save_as_mainfile(filepath=f'{work}/rig.blend')


def skinned(name, d, work, arm):
    """mesh of one level on the skeleton; its points are points of the full mesh, so the weights are the same"""
    import longhorn_rig as R
    q = np.load(f'{work}/weights.npz'); key = {tuple(np.round(p, 6)): i for i, p in enumerate(q['X'])}; W = np.stack([q['W'][key[tuple(np.round(p, 6))]] for p in d['X']]); o = mesh_object(name, d, vertex_fur(d))
    for i, n in enumerate(R.ORDER):
        g = o.vertex_groups.new(name=n); w = W[:, i]
        for v in np.nonzero(w > 0)[0]: g.add([int(v)], float(w[v]), 'REPLACE')
    o.parent = arm; m = o.modifiers.new('Skeleton', 'ARMATURE'); m.object = arm; return o


def open_rig(work):
    bpy.ops.wm.open_mainfile(filepath=f'{work}/rig.blend'); return bpy.data.objects['Skeleton']


def textured(path, out, pics):
    """puts the pictures into a .glb that Blender wrote without them"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:28 + n + struct.unpack('<I', b[20 + n:24 + n])[0]]; raw += b'\0' * (-len(raw) % 4)
    j['images'], j['textures'], j['samplers'] = [], [], [dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]
    for k, f in pics:
        data = open(f, 'rb').read(); j['bufferViews'].append(dict(buffer=0, byteOffset=len(raw), byteLength=len(data))); raw += data + b'\0' * (-len(data) % 4); j['images'].append(dict(name=k, mimeType='image/jpeg', bufferView=len(j['bufferViews']) - 1)); j['textures'].append(dict(sampler=0, source=len(j['images']) - 1))
    for m in j['materials']:
        m.pop('extras', None); m.pop('doubleSided', None); m['pbrMetallicRoughness'] = dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1), metallicFactor=0., roughnessFactor=1.); m['occlusionTexture'] = dict(index=1, strength=1.); m['normalTexture'] = dict(index=2); m.pop('extensions', None)
    for x in j['nodes'] + j['meshes'] + j.get('animations', []) + j.get('scenes', []): x.pop('extras', None)
    j['asset'] = dict(version='2.0', generator='blender-models'); j['buffers'] = [dict(byteLength=len(raw))]; J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4)
    open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(raw)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(raw), 0x4E4942) + raw)


ABOUT = {'': ('Longhorn cow', 'Texas longhorn cow, red-brown, with skeleton and the animations walk, graze and idle. Full detail for close by.'),
         '-medium': ('Longhorn cow, medium detail', 'The red-brown longhorn cow for the middle distance, same skeleton, animations and UVs.'),
         '-low': ('Longhorn cow, low detail', 'The red-brown longhorn cow for further away, same skeleton, animations and UVs.'),
         '-far': ('Longhorn cow, far away', 'The red-brown longhorn cow for herds in the distance, same skeleton, animations and UVs.'),
         '-speckled': ('Longhorn cow, speckled', 'Cream longhorn cow with red flecks and a red head, full detail, same mesh and animations as the red-brown one.'),
         '-brindle': ('Longhorn cow, brindle', 'Longhorn cow with dark tiger stripes on tan, full detail, same mesh and animations as the red-brown one.'),
         '-black-pied': ('Longhorn cow, black pied', 'Black and white patched longhorn cow, full detail, same mesh and animations as the red-brown one.'),
         '-dun': ('Longhorn cow, dun', 'Dun longhorn cow with dark points, full detail, same mesh and animations as the red-brown one.')}


def export(work):
    ms = load_mesh(work); import longhorn_rig as R
    motion = json.load(open(f'{work}/motion.json'))
    for k, (title, text) in ABOUT.items():
        lvl = k if k in LEVELS else ''; arm = open_rig(work); d = ms[lvl]; o = skinned('Cow', d, work, arm); folder = f'{ROOT}/models/frontier-ranch/{NAME}{k}'; os.makedirs(folder, exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; raw = f'{work}/raw.glb'; bpy.context.scene.render.fps = R.FPS
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_yup=True, export_normals=True, export_tangents=lvl in ('', '-medium'), export_vertex_color='ACTIVE' if lvl in ('', '-medium') else 'NONE', export_all_vertex_colors=False, export_materials='EXPORT', export_skins=True, export_influence_nb=4, export_def_bones=False, export_morph=False, export_animations=True, export_animation_mode='ACTIONS', export_force_sampling=True, export_optimize_animation_size=True, export_anim_single_armature=True, export_cameras=False, export_lights=False, export_extras=False)
        out = f'{folder}/{NAME}{k}.glb'; textured(raw, out, (('colour', f'{work}/colour{k}.jpg'), ('ao_roughness_metal', f'{work}/orm{lvl}.jpg'), ('normal', f'{work}/normal{lvl}.jpg')))
        b = open(raw, 'rb').read(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); bones = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
        info = dict(name=title, description=text, tags=['cow', 'longhorn', 'cattle', 'animal', 'ranch', 'western', 'animated'], project='Longhorn Legacy', script='scripts/frontier-ranch/longhorn.py', triangles=int(len(d['T'])), texture=LEVELS[lvl][1], materials=['Hide', 'Eye'] if lvl != '-far' else ['Hide'], animations={n: dict(seconds=v['seconds'], frames=v['frames']) for n, v in motion.items() if n != 'stride_metres'}, walk_stride_metres=motion['stride_metres'], bones=bones)
        if lvl in ('', '-medium'): info['vertex_colour'] = 'red, green and blue hold the fur length from 0 (bare) to 1; do not multiply it into the colour'
        open(f'{folder}/model.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(info, indent=2) + '\n'); print(NAME + k, len(d['T']), round(os.path.getsize(out) / 1e6, 2), 'MB', flush=True)


def pictures(work):
    """catalogue pictures. The vertex colour (fur length) is left out of a copy first: viewers would multiply it into the colour"""
    sys.path.insert(0, f'{ROOT}/scripts/shared'); import preview
    for k in ABOUT:
        f = f'{ROOT}/models/frontier-ranch/{NAME}{k}/{NAME}{k}'; b = open(f + '.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
        j.pop('animations', None)                                                  # standing, not in the first frame of a clip
        for m in j['meshes']:
            for p in m['primitives']: p['attributes'].pop('COLOR_0', None)
        J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); open(f'{work}/show.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(J) + len(b) - 20 - n) + struct.pack('<II', len(J), 0x4E4F534A) + J + b[20 + n:])
        preview.render(f'{work}/show.glb', f + '.png', 512, 48, 12, 64)
