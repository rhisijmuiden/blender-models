"""Shapes and materials for the rifles of rifles.py. Muzzle +X, up +Z, right side -Y, 1 unit = 10 cm (as in rifle.py)."""
import bpy, bmesh, math
from mathutils import Vector as V, Matrix
import rifle as r
from rifle import ext, box, cut, capsule, rot, bevel, add
T = Matrix.Translation; R = lambda deg, ax: Matrix.Rotation(math.radians(deg), 4, ax)
M = {}      # materials by name
_LODN = [1.0]
# ------------------------------------------------ materials
def material(name, col, metal, rough, wear=0, grain=0, grain_scale=220, edge=(.50, .48, .45), vary=.12, dust=.35, scratch=.10, knurl=0, pattern=None, col2=None, dustcol=(.16, .125, .085)):
    """Painted or bare surface: colour drift, worn edges, dust in the corners, hairline scratches and a fine grain."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; M[name] = m
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    def new(t, **k):
        x = n.new('ShaderNode' + t)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def math_(op, a, c=None, clamp=False):
        x = new('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[0]
    def ramp(v, a, c, lo=0., hi=1.):
        x = new('MapRange'); l.new(v, x.inputs['Value'])
        for k, q in (('From Min', a), ('From Max', c), ('To Min', lo), ('To Max', hi)): x.inputs[k].default_value = q
        return x.outputs['Result']
    def mix(f, a, c):
        x = new('Mix', data_type='RGBA'); l.new(f, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: l.new(v, x.inputs[i])
        return x.outputs[2]
    tc = new('TexCoord').outputs['Object']
    def noise(scale, detail=6, stretch=None, dist=0):
        x = new('TexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; x.inputs['Distortion'].default_value = dist
        if stretch: mp = new('Mapping'); mp.inputs['Scale'].default_value = stretch; l.new(tc, mp.inputs[0]); l.new(mp.outputs[0], x.inputs['Vector'])
        else: l.new(tc, x.inputs['Vector'])
        return x.outputs['Fac']
    big = noise(1.7, 8); fine = noise(9, 8)
    if pattern == 'wood':
        g = noise(1.5, 10, (.28, 3.2, 3.2), 1.1); g2 = noise(22, 4, (.10, 3, 3))
        c = mix(ramp(g, .36, .66), col, col2); c = mix(ramp(g2, .50, .72, 0, .55), c, tuple(x * .30 for x in col))
    elif pattern == 'cloth':
        c = mix(ramp(big, .42, .58), col, col2 or tuple(x * 1.35 for x in col))
    else: c = mix(ramp(big, .3, .7), tuple(x * (1 - vary) for x in col), tuple(x * (1 + vary) for x in col))
    sp = .5 if metal > .5 else 1; rg = ramp(fine, .3, .7, max(rough - .08 * sp, .04), min(rough + .10 * sp, 1)); mt = None
    # corners hold dust, flat parts are wiped clean
    if dust:
        ao = new('AmbientOcclusion', samples=8); ao.inputs['Distance'].default_value = .22
        d = math_('MULTIPLY', ramp(ao.outputs['AO'], .80, .30), ramp(fine, .35, .62, .25, 1), True); d = math_('MULTIPLY', d, dust)
        c = mix(d, c, dustcol); rg = math_('ADD', rg, math_('MULTIPLY', d, .35), True)
    if scratch:
        s = noise(5, 3, (1.2, 26, 26), .4); s2 = noise(4, 3, (22, 1.5, 9), .6)
        s = math_('MAXIMUM', ramp(s, .665, .69), ramp(s2, .68, .70)); s = math_('MULTIPLY', s, ramp(big, .45, .62)); rg = math_('SUBTRACT', rg, math_('MULTIPLY', s, scratch), True)
    if wear:
        bv = new('Bevel', samples=8); bv.inputs['Radius'].default_value = .022; g = new('NewGeometry'); d = new('VectorMath', operation='DOT_PRODUCT')
        l.new(bv.outputs['Normal'], d.inputs[0]); l.new(g.outputs['Normal'], d.inputs[1]); e = ramp(d.outputs['Value'], .992, .93)
        # edge that sticks out, not a corner that goes in
        inn = new('AmbientOcclusion', samples=4); inn.inputs['Distance'].default_value = .05
        e = math_('MULTIPLY', e, ramp(inn.outputs['AO'], .55, .80)); w = math_('MULTIPLY', e, ramp(noise(6.5, 10), .40, .58)); w = math_('MULTIPLY', w, wear)
        c = mix(w, c, edge); mt = ramp(w, 0, 1, metal, 1); rg = math_('SUBTRACT', rg, math_('MULTIPLY', w, .14), True)
    l.new(c, b.inputs['Base Color']) if not isinstance(c, tuple) else None
    l.new(rg, b.inputs['Roughness']); b.inputs['Metallic'].default_value = metal
    if mt: l.new(mt, b.inputs['Metallic'])
    h = None
    if grain: h = math_('MULTIPLY', noise(grain_scale, 3), grain)
    if knurl or pattern in ('check', 'cloth'):
        at = new('Attribute', attribute_name='kn'); sp = new('SeparateXYZ'); l.new(at.outputs['Vector'], sp.inputs[0]); p = knurl or .02
        if pattern == 'cloth': sp2 = new('SeparateXYZ'); l.new(tc, sp2.inputs[0]); u, w_ = sp2.outputs[0], math_('ADD', sp2.outputs[1], sp2.outputs[2])
        else: u, w_ = sp.outputs[0], sp.outputs[1]
        a_ = math_('PINGPONG', math_('ADD', u, w_), p); b_ = math_('PINGPONG', math_('SUBTRACT', u, w_), p)
        k = math_('DIVIDE', math_('MINIMUM', a_, b_), p); k = math_('MULTIPLY', k, .9); h = math_('ADD', h, k) if h else k
    if pattern == 'stipple':
        vo = new('TexVoronoi'); vo.inputs['Scale'].default_value = 62; l.new(tc, vo.inputs['Vector']); k = ramp(vo.outputs['Distance'], .15, .55, 1, 0); h = math_('ADD', h, k) if h else k
    if pattern == 'wood': k = math_('MULTIPLY', g2, .35); h = math_('ADD', h, k) if h else k
    if h:
        bp = new('Bump'); bp.inputs['Strength'].default_value = .85 if (knurl or pattern) else .35; bp.inputs['Distance'].default_value = .010 if (knurl or pattern) else .006; l.new(h, bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
def materials():
    M.clear(); m = material
    m('Tan', (.150, .118, .072), .1, .50, .75, .5, 240); m('Olive', (.058, .068, .036), .05, .56, .6, .6, 200); m('Grey', (.050, .054, .052), .1, .55, .7, .6, 200)
    m('Black', (.0125, .013, .014), .7, .40, .75, .35, 300, dust=.30); m('Knurl', (.0125, .013, .014), .7, .40, .25, 0, knurl=.016, dust=.25)
    m('Polymer', (.0155, .016, .0165), 0, .60, 0, .8, 120, dust=.40); m('Stipple', (.014, .0145, .015), 0, .70, 0, .3, 160, pattern='stipple', dust=.45)
    m('Rubber', (.0095, .0095, .0095), 0, .86, 0, .6, 200, dust=.55); m('Steel', (.46, .45, .43), 1, .25, 0, .12, 380, dust=.15, scratch=.12)
    m('DarkSteel', (.040, .041, .045), 1, .32, .55, .18, 320, dust=.22); m('Blued', (.026, .029, .038), 1, .24, .5, .08, 320, dust=.18)
    m('Hole', (.0012, .0012, .0012), 0, .9, dust=0, scratch=0); next(x for x in M['Hole'].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = 0; m('Paint', (.66, .65, .61), 0, .55, dust=.2, scratch=0); m('Red', (.50, .028, .014), 0, .5, dust=.2, scratch=0)
    m('Walnut', (.120, .046, .018), 0, .36, .12, .12, 120, edge=(.20, .10, .05), pattern='wood', col2=(.046, .016, .007), dust=.25); m('Checker', (.060, .022, .009), 0, .52, 0, .1, 120, knurl=.022, dust=.3)
    m('Cloth', (.105, .088, .052), 0, .92, 0, .3, 140, pattern='cloth', knurl=.008, col2=(.070, .064, .038), dust=.3, scratch=0); m('Strap', (.022, .023, .020), 0, .88, 0, .3, 140, pattern='cloth', knurl=.008, dust=.35, scratch=0)
    m('Brass', (.60, .36, .12), 1, .26, 0, .1, 300, dust=.1); m('Copper', (.50, .20, .10), 1, .30, 0, .1, 300, dust=.1); m('Level', (.35, .62, .05), 0, .12, dust=0, scratch=0)
    g = bpy.data.materials.new('Lens'); g.use_nodes = True; b = next(x for x in g.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.012, .02, .035, 1); b.inputs['Roughness'].default_value = .02; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Tint'].default_value = (.5, .42, 1, 1); M['Lens'] = g
    return M
# ------------------------------------------------ shapes
def _finish(me, name, m, bw=0, seg=2, recalc=True):
    if recalc: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = add(me, name, M[m] if isinstance(m, str) else m)
    if bw: bevel(o, bw, seg)
    return o
def segs(rad, n=None): return max(8, int((n or min(64, max(12, 22 + rad * 110))) * _LODN[0]))
def lathe(name, prof, m, at=(0, 0, 0), axis='X', n=None, teeth=None, bw=.006, hollow=False, open_=False, look=None):
    """prof: (pos, radius) from one end to the other. teeth: (from, to, depth, count): cut grips. hollow: no end caps, the profile closes itself. open_: no end caps, you can look in; look: side the surface shows, 'in', 'out' (from the axis) or -1, 1 (along it)"""
    n = segs(max(p[1] for p in prof), n); n = teeth[3] * 4 if teeth else n; vv = []; ff = []; kn = []; d = 0; last = prof[0]
    for p, q in prof:
        d += math.hypot(p - last[0], q - last[1]); last = (p, q); kn.append(d)
        for i in range(n):
            a = 2 * math.pi * i / n; q_ = q - teeth[2] if teeth and teeth[0] <= p <= teeth[1] and i % 4 in (2, 3) else q; c, s = q_ * math.cos(a), q_ * math.sin(a); vv.append(V({'X': (p, c, s), 'Z': (c, s, p), 'Y': (s, p, c)}[axis]) + V(at))
    k = len(prof)
    for j in range(k - 1 if not hollow else k):
        for i in range(n): ff.append((j * n + i, j * n + (i + 1) % n, (j + 1) % k * n + (i + 1) % n, (j + 1) % k * n + i))
    if not hollow and not open_: ff += [tuple(range(n)), tuple(range((k - 1) * n, k * n))]
    me = bpy.data.meshes.new(name); me.from_pydata(vv, [], ff); rm = max(p[1] for p in prof)
    at_ = me.attributes.new('kn', 'FLOAT_VECTOR', 'CORNER'); w = 2 * math.pi * rm / max(1, round(2 * math.pi * rm / .032)) / .032      # a whole number of diamonds around
    for f in me.polygons:
        iv = [me.loops[li].vertex_index for li in f.loop_indices]; wrap = any(x % n == 0 for x in iv) and any(x % n == n - 1 for x in iv) and len(iv) == 4
        for li, x in zip(f.loop_indices, iv): i = x % n; i = n if wrap and i == 0 else i; at_.data[li].vector = (2 * math.pi * rm * i / n / w, kn[x // n], 0)
    o = _finish(me, name, m, bw if rm > .05 else 0, 2 if rm > .15 else 1)
    if look is not None:      # an open surface has no outside of its own
        ix = 'XYZ'.index(axis); t = 0
        for f in me.polygons: d = f.center - V(at); e = V([0 if i == ix else d[i] for i in range(3)]); t += (f.normal[ix] * look if look in (-1, 1) else f.normal.dot(e.normalized()) * (1 if look == 'out' else -1)) * f.area
        if t < 0: me.flip_normals()
    return o
def loft(name, rings, m, n=28, caps=True):
    """rings: (x, z, angle of the cross-section in degrees, half width, half height, squareness 2..6[, sideways])"""
    vv = []; ff = []
    for q in rings:
        x, z, a, hw, hh, p = q[:6]; y = q[6] if len(q) > 6 else 0; u = V((-math.sin(math.radians(a)), 0, math.cos(math.radians(a))))
        for i in range(n):
            t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); f = lambda k: math.copysign(abs(k) ** (2 / p), k); vv.append(V((x, y + hw * f(c), z)) + u * hh * f(s))
    for j in range(len(rings) - 1):
        for i in range(n): ff.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if caps: ff += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    me = bpy.data.meshes.new(name); me.from_pydata(vv, [], ff); at = me.attributes.new('kn', 'FLOAT_VECTOR', 'CORNER')
    for l_ in me.loops: c = me.vertices[l_.vertex_index].co; at.data[l_.index].vector = (c.x, c.z, 0)
    return _finish(me, name, m)
def smooth(keys, k=4):
    """more rings between the given ones (Catmull-Rom)"""
    o = []; q = [keys[0]] + list(keys) + [keys[-1]]
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(k): t = i / k; o.append(tuple(.5 * (2 * B + (C - A) * t + (2 * A - 5 * B + 4 * C - D) * t * t + (3 * B - A - 3 * C + D) * t ** 3) for A, B, C, D in zip(a, b, c, d)))
    return o + [tuple(keys[-1])]
def sweep(name, pts, rad, m, flat=1., n=10, k=5):
    """round or flattened bar along points in space"""
    P = [V(p) for p in smooth([tuple(p) for p in pts], k)]; vv = []; ff = []; side = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); side = (V((0, 1, 0)) if side is None else side); side = (side - t * side.dot(t)).normalized() if abs(side.dot(t)) < .98 else V((1, 0, 0)); up = t.cross(side)
        vv += [p + side * math.cos(2 * math.pi * j / n) * rad * flat + up * math.sin(2 * math.pi * j / n) * rad for j in range(n)]
    for i in range(len(P) - 1):
        for j in range(n): ff.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    ff += [tuple(range(n)), tuple(range((len(P) - 1) * n, len(P) * n))]; me = bpy.data.meshes.new(name); me.from_pydata(vv, [], ff); return _finish(me, name, m)
def prism(name, sec, x0, x1, m, bw=.02, seg=2):
    """cross-section (y, z) pulled along X"""
    k = len(sec); vv = [(x, y, z) for x in (x0, x1) for y, z in sec]; ff = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
    me = bpy.data.meshes.new(name); me.from_pydata(vv, [], ff); return _finish(me, name, m, bw, seg)
def chamfer(hw, z0, z1, c): return [(-hw + c, z0), (hw - c, z0), (hw, z0 + c), (hw, z1 - c), (hw - c, z1), (-hw + c, z1), (-hw, z1 - c), (-hw, z0 + c)]
def text(s, size, m, mw, depth=0):
    """flat letters, a hair above the surface. mw: letters lie in its XY plane, facing +Z, centred"""
    c = bpy.data.curves.new('text', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 2; c.fill_mode = 'FRONT'
    o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    me.materials.clear(); o = add(me, 'text', M[m], False); o.matrix_world = mw; return o
def side_text(s, size, m, x, z, y):
    """on a side wall: y < 0 right side, y > 0 left side, both readable from outside"""
    return text(s, size, m, T((x, y, z)) @ (R(90, 'X') if y < 0 else R(180, 'Z') @ R(90, 'X')))
def round_text(items, size, m, at, axis, rad, pos, flip=False):
    """(angle, text) around a turret. axis 'Z' stands up; 'Y' / '-Y' lies to the left or right; 'X' along the barrel, read from behind"""
    for a, s in items:
        q = R(a, 'Z') @ T((0, -rad - .0016, pos)) @ R(90, 'X') @ (R(180, 'Z') if flip else Matrix()); B_ = {'Z': Matrix(), 'Y': R(-90, 'X'), '-Y': R(90, 'X'), 'X': R(90, 'Y')}[axis]
        o = text(s, size, m, T(at) @ B_ @ q); w = rad + .0016
        for v in o.data.vertices: t = v.co.x / w; v.co.x, v.co.z = w * math.sin(t), v.co.z + w * (math.cos(t) - 1)      # bend the word around the surface
def bolt_head(x, y, z, axis='-Y', rad=.045, m='DarkSteel', star=True):
    """countersunk screw with a six-point socket; axis: where the head looks"""
    s = -1 if axis[0] == '-' else 1; ax = axis[-1]; at = (x, y, z)
    lathe('screw', [(0, rad * 1.12), (s * .010, rad * 1.12), (s * .010, rad), (s * .020, rad * .92), (s * .020, rad * .55), (s * .004, rad * .5)], m, at, ax, 14, bw=0); lathe('hex', [(s * .0045, rad * .52), (s * .005, rad * .52)], 'Hole', at, ax, 6, bw=0)
def rail(x0, x1, z, m='Black', w=.106, name='rail', numbers=False):
    prism(name, [(-.078, z), (.078, z), (.078, z + .055), (w, z + .083), (w, z + .10), (.078, z + .128), (-.078, z + .128), (-w, z + .10), (-w, z + .083), (-.078, z + .055)], x0, x1, m, 0)
    o = r.C.objects[-1]; c = []; x = x0 + .055; i = 0
    while x < x1 - .05: c.append(box('slot', x, x + .0525, -.2, .2, z + .083, z + .2, M[m], 0)); x += .1; i += 1
    cut_join(o, c); bevel(o, .005, 1)
    if numbers:
        for k in range(1, i, 2): text('%d' % (k + 1), .038, 'Paint', T((x0 + .055 + .1 * k + .076, 0, z + .1292)) @ R(-90, 'Z'))
    return o
def cut_join(o, cs):
    """one boolean with many cutters that do not touch each other"""
    bm = bmesh.new()
    for c in cs: me = c.data.copy(); me.transform(c.matrix_world); bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); k = add(me, 'cut', o.data.materials[0], False)
    for c in cs: bpy.data.objects.remove(c)
    cut(o, [k]); return o
def moved(since, mw):
    """moves everything that was made after `since` (a set of objects)"""
    bpy.context.view_layer.update()
    for o in r.C.objects:
        if o not in since: o.matrix_world = mw @ o.matrix_world
def now(): return set(r.C.objects)
def cartridge(at, angle=0, scale=1., n=20, pitch=0):
    s = now(); lathe('round', [(0, .052), (.008, .058), (.022, .058), (.026, .049), (.040, .049), (.05, .059), (.50, .055), (.56, .042), (.65, .042)], 'Brass', n=n, bw=0); lathe('round', [(.648, .0385), (.72, .0385), (.80, .031), (.87, .019), (.915, .006)], 'Copper', n=n, bw=0); lathe('round', [(-.0006, .022), (-.0003, .022)], 'Copper', n=12, bw=0)
    moved(s, T(at) @ R(angle, 'Z') @ R(pitch, 'Y') @ Matrix.Scale(scale, 4))
def weigh():
    """flat faces stay flat: normals follow the big faces, not the small bevels"""
    for o in r.C.objects:
        if o.get('cutter') or not any(m.type in ('BEVEL', 'BOOLEAN') for m in o.modifiers) or any(m.type == 'WEIGHTED_NORMAL' for m in o.modifiers): continue
        for m in o.modifiers:
            if m.type == 'BEVEL': m.harden_normals = False
        if not any(m.type == 'BEVEL' for m in o.modifiers): e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(35)
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.mode = 'FACE_AREA'; w.weight = 60; w.keep_sharp = False
