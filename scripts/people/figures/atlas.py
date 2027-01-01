"""Turns the parts of a model into a few joined objects with one baked atlas: colour, occlusion-roughness-metal and normals."""
import bpy, math, os, time, numpy as np
T0 = time.time()
def log(*a): print('[%.0fs]' % (time.time() - T0), *a, flush=True)
def collect(C, weight=None, group=None):
    """applies modifiers; weight(name, group): share of the atlas. Gives the parts"""
    S = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); parts = []; tri = {}
    for o in list(C.objects):
        if o.get('cutter') or o.hide_render: continue
        base = o.name.split('.')[0]; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        n = bpy.data.objects.new('x_' + base, me); S.collection.objects.link(n); grp = group or o['grp']; w = weight(base, grp) if weight else 1.
        a = me.attributes.new('texw', 'FLOAT', 'FACE'); a.data.foreach_set('value', [w] * len(me.polygons)); n['grp'] = grp; parts.append(n)
        me.calc_loop_triangles(); k = (grp, base); tri[k] = tri.get(k, 0) + len(me.loop_triangles)
    print('TRIANGLES', sum(tri.values()), sorted(((v, *q) for q, v in tri.items()), reverse=True)[:12])
    return parts
def unwrap(parts):
    """joins the parts per group and packs them in one atlas"""
    S = bpy.context.scene; G = {}; by = {}
    for n in parts: by.setdefault(n['grp'], []).append(n)
    for g, L in by.items():
        bpy.ops.object.select_all(action='DESELECT')
        for n in L: n.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = g; L[0].data.name = g; G[g] = L[0]
    select(G)
    for o in G.values():
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in G.values():
        me = o.data; w = np.zeros(len(me.polygons), 'f'); me.attributes['texw'].data.foreach_get('value', w)
        lt = np.zeros(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt); uv = np.zeros(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv)
        uv = uv.reshape(-1, 2) * np.repeat(w, lt)[:, None]; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(margin=.0010, rotate=True, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); log('uv packed')
    return G
def select(G):
    bpy.ops.object.select_all(action='DESELECT')
    for o in G.values(): o.select_set(True)
    bpy.context.view_layer.objects.active = next(iter(G.values()))
def bake_all(G, size, name, folder):
    """<folder>/<name>_albedo.jpg, _orm.jpg and _normal.png"""
    S = bpy.context.scene
    # the bake runs in the studio units (10 cm), so the materials look the same as in the pictures
    S.render.engine = 'CYCLES'; S.cycles.use_denoising = False; S.world = bpy.data.worlds.new('w')
    if 'cycles' in bpy.context.preferences.addons:
        p = bpy.context.preferences.addons['cycles'].preferences
        try: p.compute_device_type = 'OPTIX'; p.refresh_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; S.cycles.device = 'GPU'
        except TypeError: pass      # no such graphics card
    def image(name, size, data): i = bpy.data.images.new(name, size, size, float_buffer=False); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
    mats = list({m.name: m for o in G.values() for m in o.data.materials}.values())
    for m in mats:
        b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); m['b'] = b.name
        e = m.node_tree.nodes.new('ShaderNodeEmission'); e.name = 'BAKE_E'; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'BAKE_T'; c = m.node_tree.nodes.new('ShaderNodeCombineColor'); c.name = 'BAKE_C'
    def bake(kind, img, spp, src=None):
        S.cycles.samples = spp
        for m in mats:
            n = m.node_tree.nodes; l = m.node_tree.links; b = n[m['b']]; e = n['BAKE_E']; o = next(x for x in n if x.type == 'OUTPUT_MATERIAL'); n['BAKE_T'].image = img; n.active = n['BAKE_T']
            def feed(sock, dst):
                for k in list(dst.links): l.remove(k)
                if sock.links: l.new(sock.links[0].from_socket, dst)
                else: v = sock.default_value; dst.default_value = v if not hasattr(v, '__len__') else tuple(v)
            if src == 'color': feed(b.inputs['Base Color'], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
            elif src == 'orm':
                c = n['BAKE_C']; feed(b.inputs['Roughness'], c.inputs[1]); feed(b.inputs['Metallic'], c.inputs[2]); c.inputs[0].default_value = 1; l.new(c.outputs[0], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
            else: l.new(b.outputs[0], o.inputs[0])
        select(G); bpy.ops.object.bake(type=kind, margin=6, use_clear=True); log('baked', kind, src)
    col = image(name + '_albedo', size, False); orm = image(name + '_orm', size, True); nor = image(name + '_normal', size, True); ao = image(name + '_ao', size // 2, True)
    bake('EMIT', col, 24, 'color'); bake('EMIT', orm, 16, 'orm'); bake('NORMAL', nor, 16); bake('AO', ao, 64)
    a = np.zeros(size * size * 4, 'f'); orm.pixels.foreach_get(a); a = a.reshape(size, size, 4); h = size // 2
    k = np.zeros(h * h * 4, 'f'); ao.pixels.foreach_get(k); k = k.reshape(h, h, 4)[..., 0]; k = np.clip(k * 1.15, 0, 1).repeat(2, 0).repeat(2, 1); a[..., 0] = k; a[..., 3] = 1; orm.pixels.foreach_set(a.ravel())
    os.makedirs(folder, exist_ok=True)
    for i, ext, fm in ((col, 'jpg', 'JPEG'), (orm, 'jpg', 'JPEG'), (nor, 'png', 'PNG')):
        i.filepath_raw = os.path.join(folder, i.name + '.' + ext); i.file_format = fm; i.save(quality=93) if fm == 'JPEG' else i.save()
