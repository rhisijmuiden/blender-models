"""A small mesh builder for vehicles (Blender 5.x, run with `blender -b --factory-startup -P <script>`).

Everything is written in the vehicle frame, in metres: +X = the vehicle's left, +Y up, +Z forward; `Kit.build` turns it
into Blender's frame (the glTF exporter turns it back). Each primitive gives its own exact vertex normals, so rounded
edges catch the light without extra triangles.

A face has a kind and an index:
  parts  index = a row of PALETTE. Each row becomes a plain material.
  paint  the cab paint or tarpaulin.
  glass  index 0 = tinted window, 1 = clear lamp cover.
  lamp   index = lamp kind: headlight, daytime light, tail, brake, indicator left/right, reversing, side marker.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

V = Vector

# name, sRGB colour, roughness, metallic
PALETTE = [
    ('black', '#15171a', .48, .1), ('gloss_black', '#0a0b0d', .12, .1), ('grille', '#08090a', .8, .2),
    ('alu', '#c3c8cd', .3, .85), ('rubber', '#191a1c', .92, 0), ('plate_yellow', '#f2b900', .4, 0),
    ('plate_blue', '#103a9c', .5, 0), ('white', '#f1f2f1', .34, .03), ('grey', '#3b3f45', .6, .2),
    ('tape_yellow', '#f2b705', .3, 0), ('tape_red', '#c41212', .3, 0), ('coil_red', '#c8161d', .4, 0),
    ('coil_yellow', '#e8b400', .4, 0), ('coil_blue', '#1c4fb0', .4, 0), ('chequer', '#9aa1a8', .38, .8),
    ('deck', '#5d5348', .8, 0), ('steel', '#2c3137', .55, .45), ('chrome', '#d9dbde', .08, 1),
    ('seat', '#23262b', .85, 0), ('trim', '#4a4d52', .75, 0), ('curtain', '#56323a', .95, 0),
    ('hivis', '#d9ef2a', .8, 0), ('skin', '#c98f6d', .7, 0), ('trousers', '#1f2a3d', .9, 0),
    ('rim', '#b4b9be', .34, .75), ('galva', '#8b9299', .45, .7), ('brake', '#5a4a40', .7, .5),
    ('beacon', '#ff9a1f', .25, 0), ('panel', '#e4e6e6', .4, .03), ('hole', '#050506', 1, 0),
    ('led', '#f4f6ff', .4, 0),
]
PAL = {p[0]: i for i, p in enumerate(PALETTE)}
ROWS = 32
LAMPS = ['headlight', 'drl', 'tail', 'brake', 'left', 'right', 'reverse', 'marker']


def lerp(a, b, t): return a + (b - a) * t


def rounded(pts, r, seg=4):
    """A polygon with rounded corners; r is one radius or one per corner."""
    out, n = [], len(pts)
    for i in range(n):
        p, a, b = V(pts[i]), V(pts[i - 1]), V(pts[(i + 1) % n])
        rr = r[i] if isinstance(r, (list, tuple)) else r
        u, w = (a - p), (b - p)
        half = u.angle(w) / 2
        d = min(rr / math.tan(half), u.length * .48, w.length * .48)
        if d < 1e-5: out.append(tuple(p)); continue
        p0, p1 = p + u.normalized() * d, p + w.normalized() * d
        for k in range(seg + 1):
            t = k / seg
            out.append(tuple(p0 * (1 - t) ** 2 + p * 2 * t * (1 - t) + p1 * t * t))
    return out


def inset(poly, d):
    """The outline moved inwards by d (outwards when negative), point for point."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    s = 1 if area > 0 else -1
    out = []
    for i in range(n):
        p, a, b = V(poly[i]), V(poly[i - 1]), V(poly[(i + 1) % n])
        e0, e1 = (p - a).normalized(), (b - p).normalized()
        n0, n1 = V((-e0.y, e0.x)) * s, V((-e1.y, e1.x)) * s
        m = (n0 + n1).normalized()
        out.append(tuple(p + m * d / max(.35, m.dot(n0))))
    return out


def resample(poly, step):
    out = []
    for i in range(len(poly)):
        a, b = V(poly[i]), V(poly[(i + 1) % len(poly)])
        k = max(1, math.ceil((b - a).length / step))
        out += [tuple(a.lerp(b, j / k)) for j in range(k)]
    return out


class Kit:
    def __init__(self):
        self.v, self.n, self.ao, self.f, self.k = [], [], [], [], []

    # ---- raw faces ----
    def _vert(self, p, n, ao=True):
        self.v.append(V(p)); self.n.append(V(n).normalized()); self.ao.append(ao)
        return len(self.v) - 1

    def face(self, m, idx):
        """Faces turn so that they look the way their normals point."""
        a, b, c = (self.v[i] for i in idx[:3])
        g = (b - a).cross(c - a)
        if g.length < 1e-12 and len(idx) == 4: g = (c - a).cross(self.v[idx[3]] - a)
        if g.dot(sum((self.n[i] for i in idx), V((0, 0, 0)))) < 0: idx = list(reversed(idx))
        kind, i = m if isinstance(m, tuple) else ('parts', PAL[m])
        self.f.append(list(idx)); self.k.append((kind, i))

    def quad(self, m, a, b, c, d, n=None, ao=True):
        n = n or (V(b) - V(a)).cross(V(d) - V(a))
        self.face(m, [self._vert(p, n, ao) for p in (a, b, c, d)])

    def grid(self, m, rows, normals, closed=False, ao=True):
        ids = [[self._vert(p, n, ao) for p, n in zip(r, q)] for r, q in zip(rows, normals)]
        w = len(ids[0])
        for i in range(len(ids) - 1):
            for j in range(w if closed else w - 1):
                a, b, c, d = ids[i][j], ids[i][(j + 1) % w], ids[i + 1][(j + 1) % w], ids[i + 1][j]
                if (self.v[a] - self.v[b]).length < 1e-6: self.face(m, [a, c, d])
                elif (self.v[c] - self.v[d]).length < 1e-6: self.face(m, [a, b, c])
                else: self.face(m, [a, b, c, d])

    # ---- solids ----
    def box(self, m, c, s, r=.006, seg=1, rot=None, ao=True):
        """A box with its edges rounded by r (seg steps). rot = Matrix or (x, y, z) radians."""
        c, h = V(c), V(s) / 2
        R = rot if isinstance(rot, Matrix) else (Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[2], 3, 'Z')) if rot else Matrix.Identity(3)
        r = min(r, min(h) * .98)
        if r <= 0:
            for ax in range(3):
                for sg in (-1, 1):
                    n = V((0, 0, 0)); n[ax] = sg
                    u, w = (ax + 1) % 3, (ax + 2) % 3
                    pts = []
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        p = V((0, 0, 0)); p[ax] = sg * h[ax]; p[u] = a * h[u]; p[w] = b * h[w]
                        pts.append(c + R @ p)
                    self.quad(m, *pts, n=R @ n, ao=ao)
            return
        if seg == 1:
            # six flat faces, twelve chamfers and eight corners that blend between them
            idx = {}
            for ax in range(3):
                for sg in (-1, 1):
                    n = V((0, 0, 0)); n[ax] = sg
                    for a in (-1, 1):
                        for b in (-1, 1):
                            p = V((0, 0, 0)); p[ax] = sg * h[ax]
                            p[(ax + 1) % 3] = a * (h[(ax + 1) % 3] - r); p[(ax + 2) % 3] = b * (h[(ax + 2) % 3] - r)
                            sgn = [0, 0, 0]; sgn[ax] = sg; sgn[(ax + 1) % 3] = a; sgn[(ax + 2) % 3] = b
                            idx[(ax, tuple(sgn))] = self._vert(c + R @ p, R @ n, ao)
            for ax in range(3):
                u, w = (ax + 1) % 3, (ax + 2) % 3
                def S(x, a, b):
                    t = [0, 0, 0]; t[ax] = x; t[u] = a; t[w] = b
                    return tuple(t)
                for sg in (-1, 1):
                    self.face(m, [idx[(ax, S(sg, a, b))] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                for a in (-1, 1):
                    for b in (-1, 1):
                        self.face(m, [idx[(u, S(-1, a, b))], idx[(u, S(1, a, b))], idx[(w, S(1, a, b))], idx[(w, S(-1, a, b))]])
            for a in (-1, 1):
                for b in (-1, 1):
                    for d in (-1, 1): self.face(m, [idx[(ax, (a, b, d))] for ax in range(3)])
            return
        for ax in range(3):
            u, w = (ax + 1) % 3, (ax + 2) % 3
            def line(k):
                e = [math.tan(math.pi / 4 * j / seg) for j in range(seg, -1, -1)]
                return [-(h[k] - r) - r * x for x in e] + [(h[k] - r) + r * x for x in reversed(e)]
            for sg in (-1, 1):
                rows, nn = [], []
                for a in line(u):
                    row, rn = [], []
                    for b in line(w):
                        p = V((0, 0, 0)); p[ax] = sg * h[ax]; p[u] = a; p[w] = b
                        q = V([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)])
                        n = (p - q).normalized()
                        row.append(c + R @ (q + n * r)); rn.append(R @ n)
                    rows.append(row); nn.append(rn)
                self.grid(m, rows, nn, ao=ao)

    def cyl(self, m, a, b, r, seg=14, r2=None, caps=True, bev=.004):
        """A cylinder or cone from a to b with lightly broken edges."""
        a, b = V(a), V(b); L = (b - a).length
        r2 = r if r2 is None else r2
        bev = min(bev, L * .3, r * .3) if caps else 0
        prof = ([(0, 0), (0, r - bev)] if caps else []) + [(bev, r), (L - bev, r2)] + ([(L, max(0, r2 - bev)), (L, 0)] if caps else [])
        self.lathe(m, a, b - a, prof, seg, 50)

    def lathe(self, m, at, axis, prof, seg=32, sharp=35):
        """Turns a profile of (distance along the axis, radius) round it; corners over `sharp` degrees stay crisp."""
        at, ax = V(at), V(axis).normalized()
        u = ax.orthogonal().normalized(); w = ax.cross(u)
        # leave out doubled points
        prof = [p for i, p in enumerate(prof) if i == 0 or (V(p) - V(prof[i - 1])).length > 1e-6]
        nr = []
        for i in range(len(prof) - 1):
            d = V(prof[i + 1]) - V(prof[i]); nr.append(V((-d.y, d.x)).normalized())
        for i, n in enumerate(nr):
            n0 = (n + nr[i - 1]).normalized() if i and n.angle(nr[i - 1]) < math.radians(sharp) else n
            n1 = (n + nr[i + 1]).normalized() if i + 1 < len(nr) and n.angle(nr[i + 1]) < math.radians(sharp) else n
            rows, nn = [], []
            for (x, r), q in ((prof[i], n0), (prof[i + 1], n1)):
                dirs = [u * math.cos(math.tau * k / seg) + w * math.sin(math.tau * k / seg) for k in range(seg)]
                rows.append([at + ax * x + d * r for d in dirs]); nn.append([ax * q.x + d * q.y for d in dirs])
            self.grid(m, rows, nn, closed=True)

    def tube(self, m, pts, r, seg=8, caps=True):
        pts = [V(p) for p in pts]
        t = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
        u = t[0].orthogonal().normalized(); rows, nn = [], []
        for i, p in enumerate(pts):
            u = (u - t[i] * u.dot(t[i])).normalized(); w = t[i].cross(u)
            d = [u * math.cos(math.tau * k / seg) + w * math.sin(math.tau * k / seg) for k in range(seg)]
            rows.append([p + x * r for x in d]); nn.append(d)
        self.grid(m, rows, nn, closed=True)
        if caps:
            for e, s in ((0, -1), (-1, 1)):
                self.face(m, [self._vert(p, t[e] * s) for p in rows[e]])

    def prism(self, m, poly, fn, d0, d1, bev=0, ao=True):
        """Extrudes an outline: fn(a, b, depth) gives the point; flat ends, optionally with broken edges."""
        O = fn(0, 0, 0); ax = (fn(0, 0, 1) - O)
        lo, hi = min(d0, d1), max(d0, d1)
        area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly)))
        for d, s in ((lo, -1), (hi, 1)):
            q = inset(poly, bev) if bev else poly
            ids = [self._vert(fn(a, b, d), ax * s, ao) for a, b in q]
            for t in tessellate_polygon([[V((a, b, 0)) for a, b in q]]): self.face(m, [ids[i] for i in t])
            if bev:
                for i in range(len(poly)):
                    a, b, c, e = poly[i - 1], poly[i], q[i], q[i - 1]
                    self._edge(m, [fn(*a, d - s * bev), fn(*b, d - s * bev), fn(*c, d), fn(*e, d)], a, b, fn, O, area, ax * s, ao)
        for i in range(len(poly)):
            a, b = poly[i - 1], poly[i]
            self._edge(m, [fn(*a, lo + bev), fn(*b, lo + bev), fn(*b, hi - bev), fn(*a, hi - bev)], a, b, fn, O, area, None, ao)

    def _edge(self, m, pts, a, b, fn, O, area, blend, ao):
        s = 1 if area > 0 else -1
        n = (fn((b[1] - a[1]) * s, -(b[0] - a[0]) * s, 0) - O).normalized()
        ids = [self._vert(p, blend if blend is not None and i > 1 else n, ao) for i, p in enumerate(pts)]
        self.face(m, ids)

    def sweep(self, m, prof, pts, side, caps=True):
        """Runs a closed profile (out, up) along a line; side(i) = the outward and up direction at point i."""
        n = len(prof); rows = []; nn = []
        for k in range(n):
            a, b = V(prof[k]), V(prof[(k + 1) % n]); d = b - a
            r, q = [], []
            for i, p in enumerate(pts):
                o, u = side(i); nrm = o * d.y - u * d.x
                r.append((V(p) + o * a.x + u * a.y, V(p) + o * b.x + u * b.y)); q.append(nrm)
            ctr = sum((V(x) for x in prof), V((0, 0))) / n
            o, u = side(0); mid = (a + b) / 2 - ctr
            sg = 1 if q[0].dot(o * mid.x + u * mid.y) > 0 else -1
            self.grid(m, [[x[0] for x in r], [x[1] for x in r]], [[z * sg for z in q]] * 2)
        if caps:
            for e in (0, len(pts) - 1):
                o, u = side(e); t = (V(pts[1]) - V(pts[0])) * (-1 if e == 0 else 1)
                ids = [self._vert(V(pts[e]) + o * a + u * b, t) for a, b in prof]
                for tr in tessellate_polygon([[V((a, b, 0)) for a, b in prof]]): self.face(m, [ids[i] for i in tr])

    def lamp(self, kind, c, s, r=.006): self.box(('lamp', LAMPS.index(kind)), c, s, r)

    def mirrored(self, fn):
        """Runs fn on a fresh kit and adds it twice: as it is (left) and mirrored in x (right, indicators swapped)."""
        k = Kit(); fn(k)
        self.add(k); self.add(k, mirror=True)

    def add(self, k, offset=(0, 0, 0), mirror=False, scale=1):
        b = len(self.v); s = -1 if mirror else 1
        self.v += [V((p.x * s, p.y, p.z)) * scale + V(offset) for p in k.v]
        self.n += [V((p.x * s, p.y, p.z)) for p in k.n]; self.ao += k.ao
        for f, (kind, i) in zip(k.f, k.k):
            self.f.append([x + b for x in (reversed(f) if mirror else f)])
            if mirror and kind == 'lamp' and i in (4, 5): i = 9 - i
            self.k.append((kind, i))

    def add_mesh(self, me, classify):
        """Takes over a Blender mesh that is in the vehicle frame; classify(face centre, normal) -> (material, normal function)."""
        for p in me.polygons:
            m, nf = classify(p.center, p.normal)
            self.face(m, [self._vert(me.vertices[i].co, nf(me.vertices[i].co) or p.normal) for i in p.vertices])

    def tris(self): return sum(len(f) - 2 for f in self.f)

    # ---- to Blender ----
    def build(self, name, share=False):
        """One mesh object. share: a plain material per colour, for the shared models; else the four kinds."""
        me = bpy.data.meshes.new(name)
        # vertices that agree in place, normal and material are one
        key, order, remap = {}, [], []
        vk = [None] * len(self.v)
        for f, k in zip(self.f, self.k):
            for i in f: vk[i] = k
        for i, (p, n) in enumerate(zip(self.v, self.n)):
            q = (round(p.x, 5), round(p.y, 5), round(p.z, 5), round(n.x, 2), round(n.y, 2), round(n.z, 2), vk[i])
            if q not in key: key[q] = len(order); order.append(i)
            remap.append(key[q])
        conv = lambda p: (p.x, -p.z, p.y)
        faces, kinds = [], []
        for f, k in zip(self.f, self.k):
            g = [remap[i] for i in f]
            if len(set(g)) == len(g): faces.append(g); kinds.append(k)
        me.from_pydata([conv(self.v[i]) for i in order], [], faces)
        slots = {}
        uv = me.uv_layers.new(name='UVMap')
        for p, k in zip(me.polygons, kinds):
            mk = k if share or os.environ.get('LORRY_PREVIEW') else k[0]
            if mk not in slots: slots[mk] = len(slots); me.materials.append(material(mk))
            p.material_index = slots[mk]; p.use_smooth = True
            size = {'parts': ROWS, 'lamp': 8, 'glass': 2, 'paint': 1}[k[0]]
            for li in p.loop_indices: uv.data[li].uv = ((k[1] + .5) / size, .5)
        me.normals_split_custom_set_from_vertices([conv(self.n[i]) for i in order])
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob['noao'] = [i for i, o in enumerate(order) if not self.ao[o]]
        return ob


def hexcol(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)


def material(k):
    """Plain materials."""
    kind, i = (k, None) if isinstance(k, str) else k
    name = kind if i is None or kind == 'paint' else PALETTE[i][0] if kind == 'parts' else LAMPS[i] + '_lamp' if kind == 'lamp' else ['glass', 'lens'][i]
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    col, ro, me = {'paint': ((.75, .76, .76, 1), .28, .05), 'glass': ((.02, .03, .035, 1), .03, .2), 'lamp': ((.7, .72, .75, 1), .1, .1), 'parts': ((.1, .1, .1, 1), .5, 0)}[kind]
    if kind == 'parts' and i is not None: col, ro, me = hexcol(PALETTE[i][1]), PALETTE[i][2], PALETTE[i][3]
    if kind == 'lamp' and i is not None: col = [(.8, .82, .85, 1), (.9, .92, .95, 1), (.35, .01, .01, 1), (.5, .01, .01, 1), (.8, .25, .01, 1), (.8, .25, .01, 1), (.8, .8, .8, 1), (.8, .25, .01, 1)][i]
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = ro; b.inputs['Metallic'].default_value = me
    if kind == 'paint': b.inputs['Coat Weight'].default_value = .8
    if kind == 'glass': b.inputs['Alpha'].default_value = .55 if i in (0, None) else .18
    return m


def thin(ob, ratio):
    """Fewer triangles for a distance version: welds the mesh, collapses edges, smooths again; glass becomes opaque."""
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    w = ob.modifiers.new('w', 'WELD'); w.merge_threshold = .004
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = ratio
    for m in ('w', 'd'): bpy.ops.object.modifier_apply(modifier=m)
    bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38))
    for s in ob.material_slots:
        if s.material.name.startswith('glass'): s.material = bpy.data.materials.get('glass_far') or bpy.data.materials.new('glass_far')
    ob['noao'] = []


def bake_ao(ob, distance=.9, floor=True, samples=48, extra=()):
    """Bakes soft contact shade into the vertex colours."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.device = 'CPU'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = distance
    me = ob.data
    col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = col
    fl = None
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.object
    hidden = [o for o in bpy.data.objects if o not in (ob, fl, *extra) and not o.hide_render]
    for o in hidden: o.hide_render = True
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    for o in hidden: o.hide_render = False
    if fl: bpy.data.objects.remove(fl)
    off = set(ob['noao'])
    for i, d in enumerate(col.data):
        a = 1 if i in off else min(1, max(.25, d.color[0] * 1.12))
        d.color = (a, a, a, 1)


def export(ob, path):
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    if 'noao' in ob: del ob['noao']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_normals=True,
                              export_texcoords=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_extras=False)
