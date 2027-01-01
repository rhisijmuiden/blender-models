"""Cloth for the figures: lets a garment fall over the body, gives the fine mesh (for the bake) and the light one (for the game)."""
import bpy, bmesh, math, time, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
def apply(o, kind, **k):
    m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
def points(me): a = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype('f8')
def solid(name, co, faces, outer=.004):
    """something the cloth falls on"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in co], [], faces); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = outer; o.collision.thickness_inner = .02; o.collision.cloth_friction = 12; return o
def relax(me, p, rounds, keep=None):
    """evens out a surface; keep: 0..1 per point, how much stays put"""
    e = np.zeros(len(me.edges) * 2, 'i'); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); deg = np.maximum(np.bincount(e.ravel(), minlength=len(p)), 1)[:, None]; f = .5 * (1 - (0 if keep is None else keep[:, None])); p = p.copy()
    for _ in range(rounds): s = np.zeros_like(p); np.add.at(s, e[:, 0], p[e[:, 1]]); np.add.at(s, e[:, 1], p[e[:, 0]]); p += (s / deg - p) * f
    return p
def drape(o, pin, solids, extra=.06, frames=28, levels=2, gravity=.5, stiff=1., gap=.004, body=None, soft=3):
    """o: the light garment; pin: 0..1 per point, held in place; extra: how much more cloth than body (0.06 = 6 %). Moves o, returns the fine copy"""
    t0 = time.time(); S = bpy.context.scene; n = len(o.data.vertices); pg = o.vertex_groups.new(name='_pin')
    for i, w in enumerate(pin): w > .01 and pg.add([i], float(w), 'REPLACE')
    h = o.copy(); h.data = o.data.copy(); h.name = o.name + '_fine'; S.collection.objects.link(h); apply(h, 'SUBSURF', levels=levels, render_levels=levels, boundary_smooth='PRESERVE_CORNERS')
    others = [x for x in S.objects if x.type == 'MESH' and x.collision and x.collision.use and x not in solids]
    for x in others: x.collision.use = False
    m = h.modifiers.new('cloth', 'CLOTH'); c = m.settings; c.quality = 5; c.mass = .25; c.tension_stiffness = c.compression_stiffness = 12 * stiff; c.shear_stiffness = 6 * stiff; c.bending_stiffness = .35 * stiff; c.tension_damping = c.compression_damping = 8; c.air_damping = 2; c.shrink_min = -extra; c.vertex_group_mass = '_pin'; c.pin_stiffness = 1; c.effector_weights.gravity = gravity
    k = m.collision_settings; k.collision_quality = 2; k.distance_min = .003; k.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): S.frame_set(f)
    bpy.context.view_layer.objects.active = h; bpy.ops.object.modifier_apply(modifier='cloth'); S.frame_set(1)
    for x in others: x.collision.use = True
    p = points(h.data)
    if body is not None:        # never through what lies under it
        for _ in range(2):
            for i, q in enumerate(p):
                l, nn, _f, d = body.find_nearest(V(q)); s = (V(q) - l).dot(nn)
                if s < gap and d < .05: p[i] = l + nn * gap
            p = relax(h.data, p, 1)
    h.data.vertices.foreach_set('co', p.astype('f').ravel()); h.data.update(); low = relax(h.data, p, soft, None)[:n]
    o.data.vertices.foreach_set('co', low.astype('f').ravel()); o.data.update()
    for x in (o, h): x.vertex_groups.remove(x.vertex_groups['_pin'])
    print('drape', o.name, n, '->', len(h.data.vertices), 'points', '%.0f s' % (time.time() - t0), flush=True); return h
def tree(*objs):
    """search tree over a few meshes, for `body`"""
    v = []; f = []
    for o in objs: k = len(v); v += [x.co.copy() for x in o.data.vertices]; f += [[k + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
def hull(p, z, centre, lo, hi, n=40):
    """points of a garment below the waist: pushed out to a convex outline per height, so cloth spans the hollows. lo..hi: where it fades in (going down)"""
    a = np.arange(n) * 2 * math.pi / n; d = np.stack([np.cos(a), np.sin(a)], 1); q = p[:, :2] - centre; out = p.copy()
    for i in np.where(z < hi)[0]:
        near = np.abs(z - z[i]) < .03; h = (q[near] @ d.T).max(0); r = np.linalg.norm(q[i]); u = q[i] / max(r, 1e-6); c = d @ u; R = (h[c > .2] / c[c > .2]).min(); w = np.clip((hi - z[i]) / (hi - lo), 0, 1); out[i, :2] = centre + u * (r + (max(R, r) - r) * w)
    return out
def patch(tree, x0, x1, z0, z1, side, nx=5, nz=5, lift=.0035, round_=.0):
    """a pocket: a grid laid on the cloth, seen from the front (side 1) or the back (-1)"""
    vs = []; fs = []; d = V((0, -side, 0))
    for j in range(nz):
        for i in range(nx):
            u, w = i / (nx - 1), j / (nz - 1); x = x0 + (x1 - x0) * u; z = z0 + (z1 - z0) * w - round_ * (1 - w) * (1 - abs(2 * u - 1)); h = tree.ray_cast(V((x, side * .6, z)), d, 1.)
            if h[0] is None: return None
            e = i in (0, nx - 1) or j == 0; vs.append(h[0] + V((0, side, 0)) * (-.001 if e else lift))
    for j in range(nz - 1):
        for i in range(nx - 1): q = [j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i]; fs.append(q if side < 0 else q[::-1])
    return vs, fs
def collar(low, inner, stand=.022, fall=.040, out=.030):
    """a shirt collar along the open neck edge. low: garment; inner(co): is this point of its edge part of the neck. Gives points, faces"""
    me = low.data; cnt = {}
    for p in me.polygons:
        for e in p.edge_keys: cnt[e] = cnt.get(e, 0) + 1
    nb = {}
    for (a, b), k in cnt.items():
        if k == 1 and inner(me.vertices[a].co) and inner(me.vertices[b].co): nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    if not nb: return None
    best = []; left = set(nb)
    while left:
        ends = [v for v in left if sum(x in left for x in nb[v]) == 1]; c = [ends[0] if ends else next(iter(left))]; left.discard(c[0])
        while True:
            x = next((x for x in nb[c[-1]] if x in left), None)
            if x is None: break
            c.append(x); left.discard(x)
        if len(c) > len(best): best = c
    L = np.array([me.vertices[i].co[:] for i in best])
    for _ in range(6): L[1:-1] = L[1:-1] * .4 + (L[:-2] + L[2:]) * .3
    L = L[np.linspace(0, len(L) - 1, min(len(L), 19)).round().astype(int)]; ce = L.mean(0); vs = []; fs = []; n = len(L)
    for k, (o_, u_) in enumerate(((-.002, -.006), (.001, stand), (.010, stand + .004), (out, stand - fall))):
        for i, p in enumerate(L):
            r = np.array([p[0] - ce[0], p[1] - ce[1], 0]); r /= max(np.linalg.norm(r), 1e-6); tip = .012 * (abs(2 * i / (n - 1) - 1) ** 6) if k == 3 else 0; vs.append(V(p + r * (o_ + tip) + np.array([0, 0, u_ - tip])))
    for k in range(3): fs += [[k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i] for i in range(n - 1)]
    return vs, fs
def cards(roots, normals, lengths, tree, comb, rnd, width=.014, seg=3, fall=.5, gap=.004):
    """strips of hair. comb(p, n): direction at the root; fall: how fast gravity takes over. Gives points, faces, uv per face corner, 0..1 along the strip per point"""
    vs = []; fs = []; uv = []; al = []
    for p, n, L in zip(roots, normals, lengths):
        p = V(p); n = V(n); d = (V(comb(p, n)) + V([rnd.gauss(0, .16) for _ in range(3)])).normalized(); w = width * rnd.uniform(.7, 1.3); k0 = len(vs); u0 = rnd.random(); up = n
        for k in range(seg + 1):
            t = k / seg; side = d.cross(up).normalized(); ww = w * (1 - .55 * t ** 2); vs += [p - side * ww / 2, p + side * ww / 2]; al += [t, t]
            if k == seg: break
            p = p + d * L / seg; h = tree.find_nearest(p)
            if h[0] is not None:
                s = (p - h[0]).dot(h[1])
                if s < gap + .002 * (k + 1) and h[3] < .08: p = h[0] + h[1] * (gap + .002 * (k + 1))
                up = (up * .5 + h[1] * .5).normalized()
            d = (d + V((0, 0, -1)) * fall).normalized()
        for k in range(seg): a = k0 + 2 * k; fs.append([a, a + 1, a + 3, a + 2]); uv += [(u0, k / seg), (u0 + .25, k / seg), (u0 + .25, (k + 1) / seg), (u0, (k + 1) / seg)]
    return vs, fs, uv, al
# ------------------------------------------------ bake
def gpu():
    S = bpy.context.scene
    if 'cycles' in bpy.context.preferences.addons:
        p = bpy.context.preferences.addons['cycles'].preferences
        try: p.compute_device_type = 'OPTIX'; p.refresh_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; S.cycles.device = 'GPU'
        except TypeError: pass      # no such graphics card
def garment_lows(O, names):
    """copies of the packed atlas mesh with only the faces of one garment"""
    out = {}
    for nm in names:
        o = O.copy(); o.data = O.data.copy(); bpy.context.scene.collection.objects.link(o); k = [i for i, m in enumerate(o.data.materials) if m.name.split('.')[0] == nm]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in k], context='FACES'); bm.to_mesh(o.data); bm.free(); o.hide_render = True; out[nm] = o
    return out
def bake(O, lows, fine, mts, size, kind, pas, spp, log=print):
    """one pass over the atlas; the garments get the detail of their fine mesh. mts: name -> material wrapper with .m .n .l .r .o .t"""
    S = bpy.context.scene; S.cycles.samples = spp
    def run(tag, clear=True):
        i = bpy.data.images.new('b_' + tag, size, size, alpha=True, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.generated_color = (0, 0, 0, 0); return i
    def read(i): a = np.zeros(size * size * 4, 'f'); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(size, size, 4)[::-1]
    def wire(i, flag=None):
        for n, m in mts.items():
            m.t.image = i; m.n.active = m.t
            if flag is None: m.l.new(m.r['nrm' if pas == 'normal' else pas], m.o.inputs[0])
            else:
                e = m.n.get('FLAG') or m.n.new('ShaderNodeEmission'); e.name = 'FLAG'; v = float(n in lows); e.inputs[0].default_value = (v, v, v, 1); m.l.new(e.outputs[0], m.o.inputs[0])
    def only(*os_):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in os_]; bpy.context.view_layer.objects.active = os_[-1]
    for o in list(lows.values()) + list(fine.values()): o.hide_render = True
    O.hide_render = False; i = run(pas); wire(i); only(O); bpy.ops.object.bake(type=kind, margin=8, use_clear=True); base = read(i)
    if lows:
        i = run('flag'); wire(i, 1); S.cycles.samples = 1; only(O); bpy.ops.object.bake(type='EMIT', margin=8, use_clear=True); flag = read(i)[..., 0] > .5; S.cycles.samples = spp; i = run(pas + '_f'); wire(i); O.hide_render = True
        for nm, lo in lows.items(): hi = fine[nm]; lo.hide_render = hi.hide_render = False; only(hi, lo); bpy.ops.object.bake(type=kind, margin=8, use_clear=False, use_selected_to_active=True, cage_extrusion=.012, max_ray_distance=.04); lo.hide_render = hi.hide_render = True
        f = read(i); flag &= f[..., 3] > .01; base[flag] = f[flag]; O.hide_render = False
    log('bake', pas); return base
