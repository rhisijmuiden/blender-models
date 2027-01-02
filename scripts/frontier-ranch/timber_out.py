"""Writes the kit as .glb (with soft shadow and dust in the vertex colours) and makes the pictures.
blender --background --python timber_out.py -- <work folder> <model names, or all> [-- no-glb | look | look-low | no-low | air | preview]"""
import importlib, json, math, os, struct, sys, time
import numpy as np, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from timber import Kit, lump, V
ROOT = os.path.dirname(os.path.dirname(HERE)); OUT = os.path.join(ROOT, 'models', 'frontier-ranch'); BOOKS = ['wagon', 'buildings', 'fence', 'town', 'camp']
DUST = np.array([1., .83, .62])


def finish(k, deform=None, dust=.55, ground=True, rays=18, deep=.62):
    """one mesh per part: soft shadow, dirt, dust at the foot and sagging lines"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    out = {}; allP, allF, c = [], [], 0
    for part, mats in k.parts.items():
        for mat, L in mats.items():
            n = np.cumsum([0] + [len(x[0]) for x in L]); P, N, UV, C = (np.concatenate([x[i] for x in L]).astype('f8') for i in range(4)); F = np.concatenate([x[4] + o for x, o in zip(L, n)]); g = np.concatenate([np.full(len(x[4]), not x[5]) for x in L])
            a = P[F]; ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 2e-8; F = F[ok]; g = g[ok]
            if deform is not None: P = deform(P)
            out[part, mat] = [P, N, UV, C, F]; allP.append(P); allF.append((F + c)[g]); c += len(P)
    A, T = np.concatenate(allP), np.concatenate(allF); lo = A.min(0)[2]
    if ground: e = np.abs(A).max() + 20; A = np.concatenate([A, [(-e, -e, lo), (e, -e, lo), (e, e, lo), (-e, e, lo)]]); T = np.concatenate([T, [(c, c + 1, c + 2), (c, c + 2, c + 3)]])
    tree = BVHTree.FromPolygons(A.tolist(), T.tolist()); r = np.random.default_rng(3); D = r.normal(size=(rays, 3)); D = (D / np.linalg.norm(D, axis=1, keepdims=True)); far = 1.6
    for (part, mat), (P, N, UV, C, F) in out.items():
        cen = np.zeros_like(P); cnt = np.zeros(len(P)); m = P[F].mean(1)
        for i in range(3): np.add.at(cen, F[:, i], m); np.add.at(cnt, F[:, i], 1)
        cen = cen / np.maximum(cnt, 1)[:, None] - P; NN = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); cen = cen - NN * (cen * NN).sum(1, keepdims=True); l = np.linalg.norm(cen, axis=1, keepdims=True); S = P + cen * np.minimum(1, .05 / np.maximum(l, 1e-6)) * (cnt > 0)[:, None] + NN * .012; ao = np.ones(len(P))
        if mat not in ('Glass', 'Water'):
            for i in np.nonzero(cnt)[0]:
                s = Vector(S[i]); q = 0.; n = N[i]
                for d in D:
                    w = n + d * .98; t = tree.ray_cast(s, Vector(w), far)[3]
                    if t is not None: q += 1 - (t / far) ** .5 * .9
                ao[i] = 1 - q / rays
        C = C * (1 - deep + deep * np.clip(ao * 1.06, 0, 1) ** 1.15)[:, None]
        dirt = np.clip(.5 + .5 * lump(P, 4, 1.3), 0, 1); C = C * (1 - .16 * dirt)[:, None]
        z = P[:, 2] - lo; f = dust * np.exp(-np.maximum(z, 0) / (.28 + .22 * np.clip(lump(P * (1, 1, 0), 9, 1.9) + .5, 0, 2))) * (mat not in ('Glass', 'Water')); C = C * (1 - f[:, None]) + (C.mean(1, keepdims=True) * 1.12 * DUST) * f[:, None]
        used = np.nonzero(cnt)[0]; re = np.zeros(len(P), int); re[used] = np.arange(len(used)); out[part, mat] = [P[used], N[used], UV[used], np.clip(C[used], 0, 1), re[F]]
    return out


def glb(path, parts, origins, work, size, empties=None, sign=None, extra_mats=None):
    """parts from finish(); size: colour, normal, occlusion texture"""
    blob, views, acc, meshes, nodes, mats, images, textures = bytearray(), [], [], [], [], [], [], []
    def view(data, target=None):
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=len(data)); blob.extend(data); views.append({**v, **({'target': target} if target else {})}); return len(views) - 1
    def put(x, typ, ct, norm=False, target=34962, box=False):
        a = dict(bufferView=view(x.tobytes(), target), componentType=ct, count=len(x), type=typ)
        if norm: a['normalized'] = True
        if box: a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist()
        acc.append(a); return len(acc) - 1
    def tex(f): images.append(dict(bufferView=view(open(f, 'rb').read()), mimeType='image/jpeg', name=os.path.splitext(os.path.basename(f))[0])); textures.append(dict(source=len(images) - 1, sampler=0)); return len(textures) - 1
    idx = {}
    def material(name):
        if name in idx: return idx[name]
        if name == 'Glass': m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[.012, .015, .017, 1], metallicFactor=0., roughnessFactor=.07))
        elif name == 'Water': m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[.030, .036, .028, 1], metallicFactor=0., roughnessFactor=.04))
        else:
            f = [f'{work}/sheet-{s}-{t}.jpg' for s, t in zip(size, ('col', 'nor', 'orm'))] if name == 'Frontier' else [f'{work}/{sign}-{size[1] if size[1] < 1024 else "full"}-{t}.jpg' for t in ('col', 'nor', 'orm')]
            a, b, c = map(tex, f); m = dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=a), metallicRoughnessTexture=dict(index=c)), normalTexture=dict(index=b), occlusionTexture=dict(index=c))
        mats.append(m); idx[name] = len(mats) - 1; return idx[name]
    yup = lambda x: np.stack([x[:, 0], x[:, 2], -x[:, 1]], 1)
    names = ['body'] + [n for n in dict.fromkeys(p for p, _ in parts) if n != 'body']; tri = 0
    for n in names:
        pr = []
        for (p, mat), (P, N, UV, C, F) in parts.items():
            if p != n: continue
            N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); c4 = np.ones((len(P), 4)); c4[:, :3] = C; at = dict(POSITION=put(yup(P - origins[n]).astype('<f4'), 'VEC3', 5126, box=True), NORMAL=put(yup(N).astype('<f4'), 'VEC3', 5126), TEXCOORD_0=put(UV.astype('<f4'), 'VEC2', 5126))
            if mat not in ('Glass', 'Water'): at['COLOR_0'] = put((c4 * 65535 + .5).astype('<u2'), 'VEC4', 5123, True)
            big = len(P) > 65535; pr.append(dict(attributes=at, indices=put(F.astype('<u4' if big else '<u2').ravel(), 'SCALAR', 5125 if big else 5123, target=34963), material=material(mat))); tri += len(F)
        if pr: meshes.append(dict(name=n, primitives=pr)); o = origins[n]; nodes.append(dict(name=n, mesh=len(meshes) - 1, **({'translation': [float(o[0]), float(o[2]), float(-o[1])]} if np.any(o) else {})))
    for n, o in (empties or {}).items(): nodes.append(dict(name=n, translation=[float(o[0]), float(o[2]), float(-o[1])]))
    root = os.path.splitext(os.path.basename(path))[0]; nodes.append(dict(name=root, children=list(range(len(nodes))))); j = dict(asset=dict(version='2.0', generator='frontier-ranch timber kit'), scene=0, scenes=[dict(nodes=[len(nodes) - 1])], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], textures=textures, images=images)
    if not textures: j.pop('textures'); j.pop('images')
    while len(blob) % 4: blob.append(0)
    j['buffers'] = [dict(byteLength=len(blob))]; t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(t) + 8 + len(blob)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(blob), b'BIN\0') + blob); return tri, sorted(idx)


# ---- pictures
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); bpy.ops.import_scene.gltf(filepath=path)
    for m in bpy.data.materials:      # the importer leaves the vertex colours out; games multiply them
        if m.name not in ('Frontier', 'Sign'): continue
        t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket; mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; a = t.nodes.new('ShaderNodeVertexColor'); me = next(o.data for o in bpy.data.objects if o.type == 'MESH' and m.name in o.data.materials and o.data.color_attributes); a.layer_name = me.color_attributes[0].name; t.links.new(s, mx.inputs[6]); t.links.new(a.outputs[0], mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color'])


def gpu(samples, fast=False):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; S.cycles.device = 'GPU'
    except Exception as e: print('no graphics card:', e)
    if fast: S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 32; S.eevee.use_raytracing = True; S.eevee.use_shadows = True
    for k in ('date', 'time', 'render_time', 'frame', 'camera', 'scene', 'filename', 'memory', 'hostname'): setattr(S.render, 'use_stamp_' + k, False)
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; return S


def look(path, views, work, tag, size=(1280, 768), samples=48, sun=(-52, 17)):
    """views: name -> (camera, target, field of view); low warm sun over dry grass land"""
    from mathutils import Vector
    load(path); S = gpu(samples, True); sky = bpy.data.worlds.new('w'); S.world = sky; sky.use_nodes = True; t = sky.node_tree; e = t.nodes.new('ShaderNodeTexSky'); e.sky_type = 'MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in e.bl_rna.properties['sky_type'].enum_items else 'NISHITA'; e.sun_disc = False; e.sun_elevation = math.radians(sun[1]); e.sun_rotation = math.radians(180 + sun[0]); t.links.new(e.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .11
    a, h = math.radians(sun[0]), math.radians(sun[1]); l = bpy.data.lights.new('s', 'SUN'); l.energy = 5.2; l.angle = .009; l.color = (1, .74, .48); o = bpy.data.objects.new('s', l); S.collection.objects.link(o); o.rotation_euler = Vector((math.sin(a) * math.cos(h), -math.cos(a) * math.cos(h), math.sin(h))).to_track_quat('Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; m = bpy.data.materials.new('ground'); m.use_nodes = True; g.data.materials.append(m); t = m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 90; n.inputs['Detail'].default_value = 8; n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 900; n2.inputs['Detail'].default_value = 6; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .65; r.color_ramp.elements[0].color = (.20, .135, .075, 1); r.color_ramp.elements[1].color = (.33, .245, .125, 1); b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .03; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = 1; c = t.nodes.new('ShaderNodeTexCoord'); [t.links.new(c.outputs['Generated'], q.inputs['Vector']) for q in (n, n2)]; t.links.new(n.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], p.inputs['Base Color']); t.links.new(n2.outputs[0], b.inputs['Height']); t.links.new(b.outputs[0], p.inputs['Normal'])
    S.view_settings.exposure = .15; S.render.resolution_x, S.render.resolution_y = size; S.render.image_settings.file_format = 'PNG'; files = []
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.clip_end = 2000; cd.clip_start = .05
    for name, (p, q, fov) in views.items(): cam.location = p; cam.rotation_euler = (Vector(p) - Vector(q)).to_track_quat('Z', 'Y').to_euler(); cd.angle = math.radians(fov); S.render.filepath = f'{work}/{tag}-{name}.png'; bpy.ops.render.render(write_still=True); files.append(S.render.filepath)
    return files


def preview(path, png, size=512, yaw=35, pitch=16, samples=64):
    """catalogue picture, set up like scripts/shared/preview.py"""
    from mathutils import Vector
    load(path); S = gpu(samples); bpy.context.view_layer.update(); pts = [o.matrix_world @ v.co for o in S.objects if o.type == 'MESH' and not any(c.name == 'glTF_not_exported' for c in o.users_collection) for v in o.data.vertices]; a = math.radians(yaw); p = math.radians(pitch); d = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))); q = d.to_track_quat('Z', 'Y'); right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); R = np.array([(v.dot(right), v.dot(up), v.dot(d)) for v in pts]); lo, hi = R.min(0), R.max(0); span = max(hi[0] - lo[0], hi[1] - lo[1]); mid = (lo + hi) / 2
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.type = 'ORTHO'; cd.ortho_scale = span * 1.05; cd.clip_end = 20 * (span + hi[2] - lo[2]); cam.location = right * mid[0] + up * mid[1] + d * (hi[2] + span); cam.rotation_euler = q.to_euler()
    for turn, lift, power, angle in ((-40, 42, 4.2, .1), (70, 25, 1.2, .6), (170, 35, 2., .3)): l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.angle = angle; l.color = (1, .93, .84); o = bpy.data.objects.new('s', l); S.collection.objects.link(o); t, e = a + math.radians(turn), math.radians(lift); o.rotation_euler = Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.75, .85, 1, 1); b.inputs[1].default_value = .55; S.render.film_transparent = True; S.view_settings.exposure = .6; S.render.resolution_x = S.render.resolution_y = size; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = png; bpy.ops.render.render(write_still=True)


def main():
    a = sys.argv[sys.argv.index('--') + 1:]; cut = a.index('--') if '--' in a else len(a); work, want, opt = a[0], a[1:cut], a[cut + 1:]; done = {}
    for b in BOOKS:
        if os.path.exists(f'{HERE}/{b}.py'): mod = importlib.import_module(b); done.update({n: (b, m) for n, m in mod.MODELS.items()})
    only = [o.split('=')[1].split(',') for o in opt if o.startswith('views=')]
    for name, (book, m) in done.items():
        if 'all' not in want and name not in want: continue
        for low in (False, True):
            if low and 'no-low' in opt: continue
            full = name + ('-low' if low else ''); f = f'{OUT}/{full}'; t0 = time.time()
            if 'no-glb' not in opt:
                k = Kit(m.get('seed', 1), low); info = m['make'](k) or {}; parts = finish(k, m.get('deform'), m.get('dust', .55), rays=12 if low else 18, deep=.32 if low else .62); size = (512, 512, 512) if low else m.get('size', (4096, 2048, 2048)); tri, mats = glb(f'{f}/{full}.glb', parts, k.origin, work, size, k.empties, m.get('sign')); allp = np.concatenate([p[0] for p in parts.values()]); dim = np.ptp(allp, axis=0)
                about = dict(name=m['title'] + (', low detail' if low else ''), description=m['text'] if not low else 'Light version for the distance: ' + m['text'][0].lower() + m['text'][1:], tags=m['tags'], project='Longhorn Legacy', script=f'scripts/frontier-ranch/{book}.py', triangles=tri, texture=size[0], materials=mats, size_metres=dict(x=round(dim[0], 2), y=round(dim[2], 2), z=round(dim[1], 2)), shared_sheet='The material Frontier carries the same texture sheet in all buildings, wagon, fence and camp models of this collection: a game may replace it by one shared material.', vertex_colour='soft shadow, dust and the tone of every board; multiply it into the base colour', **info); json.dump(about, open(f'{f}/model.json', 'w', newline='\n'), indent=2)
                print(f'MODEL {full}: {tri} tris, {os.path.getsize(f"{f}/{full}.glb") / 1e6:.1f} MB, {dim.round(2).tolist()}, min {allp.min(0).round(2).tolist()}, {mats}, {time.time() - t0:.0f}s', flush=True)
            if 'air' in opt: look(f'{f}/{full}.glb', {'air30': ((-11, -18, 21), (0, 0, 3), 42), 'air60': ((24, 34, 43), (0, 0, 3), 24)}, work, full)
            if 'look' in opt and (not low or 'look-low' in opt): v = m['views']; v = {n: x for n, x in v.items() if not only or n in only[0]}; look(f'{f}/{full}.glb', v, work, full)
            if 'preview' in opt: preview(f'{f}/{full}.glb', f'{f}/{full}.png', yaw=m.get('yaw', 35), pitch=m.get('pitch', 16))


if __name__ == '__main__': main()
