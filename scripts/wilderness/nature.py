"""Pines, bushes, rocks, a log, a treehouse and a range target. Blender Z-up metres, built facing +Y.
Materials are only names here; materials.py makes the real ones."""
import math, random
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, noise
S = bpy.context.scene
V = Vector
def M(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
class Mesh:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.c = []; s.n = []; s.m = []; s.mats = []
    def add(s, vs, fs, mat, col=(1, 1, 1, 1), nrm=None):
        """vs: (co, uv) ; faces index into vs"""
        o = len(s.v); mi = s.mats.index(mat) if mat in s.mats else (s.mats.append(mat) or len(s.mats) - 1)
        for i, (p, uv) in enumerate(vs): s.v.append(tuple(p)); s.uv.append(uv); s.c.append(col[i] if isinstance(col, list) else col); s.n.append(tuple(nrm[i]) if nrm else None)
        for f in fs: s.f.append([o + k for k in f]); s.m.append(mi)
    def obj(s, name, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); u = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li)
        u.data.foreach_set('uv', np.array(s.uv, 'f')[li].ravel()); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.array(s.c, 'f').ravel())
        for m in s.mats: me.materials.append(M(m))
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [smooth] * len(s.f)); me.update()
        if any(n for n in s.n):
            N = [m.normal.copy() for m in me.vertices]; me.normals_split_custom_set_from_vertices([V(n) if n else N[i] for i, n in enumerate(s.n)])
        o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o['tris'] = sum(len(f) - 2 for f in s.f); return o
# ---------------------------------------------------------------- pines
def trunk(ms, r0, h, seg, rings, q, bend=.004, flare=1.5, vs=9):
    vsx = []; fs = []
    for j in range(rings + 1):
        t = j / rings; z = h * (t ** 1.25); r = r0 * (1 - z / h) ** .85 + .0012 * h; r *= 1 + (flare - 1) * math.exp(-z / h * 60); cx, cy = bend * h * math.sin(z / h * 5 + r0 * 99), bend * h * math.cos(z / h * 4)
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg; rr = r * (1 + .10 * noise.noise(V((math.cos(a) * 1.5, math.sin(a) * 1.5, z / h * 30))) * (seg > 8) + (.16 * math.sin(a * 5 + r0 * 50) * math.exp(-z / h * 70) if seg > 8 else 0)); vsx.append((V((cx + rr * math.cos(a), cy + rr * math.sin(a), z)), (i / seg * 2, z / h * vs)))
    for j in range(rings):
        for i in range(seg): k = j * (seg + 1) + i; fs.append((k, k + 1, k + seg + 2, k + seg + 1))
    ms.add(vsx, fs, 'bark', (0, 1, 0, 1), [V((p[0].x, p[0].y, 0)).normalized() for p in vsx])
def crown(ms, q, whorls, per, segs, st, rad, h=1.0, drop=(.25, .55), sparse=.08, half=.24, fold=True):
    for L in range(whorls):
        t0 = (L + q.uniform(0, .7)) / whorls; z = h * (st + (.985 - st) * t0 ** .92); ln = h * (rad * (1 - z / h) ** .78 + .012) * (.72 + .28 * min(1, t0 * 7))
        for b in range(per):
            if q.random() < sparse: continue
            a = 2 * math.pi * b / per + L * 2.4 + q.uniform(-.35, .35); l = ln * q.uniform(.68, 1.18); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); dr = q.uniform(*drop) * (1.15 - .75 * z / h); up = .22 + .55 * (z / h) ** 2; roll = q.uniform(-.25, .25); u0 = 0 if q.random() < .72 else .5
            z2 = z + q.uniform(-.5, .5) * h / whorls * .8; vs = []; col = []; nr = []; fs = []; w = l * half * q.uniform(.95, 1.2)
            for k in range(segs + 1):
                t = k / segs; p = d * (l * t * .98) + V((0, 0, z2 + l * (up * t - dr * t * t * 1.5)))
                for e in ((-1, 0, 1) if fold else (-1, 1)):
                    c = p + s * (e * w) + V((0, 0, -abs(e) * w * .34 + e * w * roll)); vs.append((c, (u0 + .25 + e * .245, t * .985 + .004))); ao = .34 + .66 * min(1, t * .9 + .25 * abs(e)); col.append((t, ao * (.78 + .22 * z / h), q.random() if k == 0 else col[0][2], 1)); nr.append((d * (.45 + .4 * t) + V((0, 0, .55)) + s * (e * .28)).normalized())
            n = 3 if fold else 2
            for k in range(segs):
                for e in range(n - 1): i = k * n + e; fs.append((i, i + 1, i + n + 1, i + n))
            ms.add(vs, fs, 'branch', col, nr)
    for a in (0, 1.57):   # leader
        s = V((math.cos(a), math.sin(a), 0)) * .024 * h; z0, z1 = h * .93, h * 1.012; ms.add([(V((0, 0, z0)) - s, (.0, .35)), (V((0, 0, z0)) + s, (.5, .35)), (V((0, 0, z1)) + s, (.5, 1)), (V((0, 0, z1)) - s, (0, 1))], [(0, 1, 2, 3)], 'branch', (.6, .95, .5, 1), [V((s.y, -s.x, .02)).normalized()] * 4)
VAR = [dict(st=.085, rad=.185, r=.0125, w=44, p=7, sp=.06), dict(st=.19, rad=.150, r=.0118, w=36, p=6, sp=.2), dict(st=.045, rad=.215, r=.0135, w=42, p=8, sp=.05)]
def make_pines():
    pines = []
    for i, k in enumerate(VAR):
        for lod in (0, 1):
            q = random.Random(20 + i); m = Mesh()
            if lod == 0: trunk(m, k['r'], 1, 10, 12, q); crown(m, q, k['w'], k['p'], 3, k['st'], k['rad'], sparse=k['sp'])
            else: trunk(m, k['r'], 1, 5, 3, q); crown(m, q, int(k['w'] * .8), k['p'], 1, k['st'], k['rad'], sparse=k['sp'], half=.28, fold=False, drop=(.12, .3))
            if lod == 0 and i == 1:      # dead lower branches
                for b in range(16): a = q.uniform(0, 6.28); z = q.uniform(.05, .22); l = q.uniform(.03, .08); d = V((math.cos(a), math.sin(a), -.25)); s = V((-d.y, d.x, 0)) * .0016; m.add([(V((0, 0, z)) - s, (0, 0)), (V((0, 0, z)) + s, (.1, 0)), (V((0, 0, z + .003)) + d * l, (.05, 1))], [(0, 1, 2)], 'bark', (0, .8, 0, 1))
            pines.append(m.obj('pine_%s_lod%d' % ('abc'[i], lod)))
    return pines
# ---------------------------------------------------------------- rocks, slab, log, bush
def rock(name, seed, sx, sy, sz, sub, cuts=9, amp=.16, flat=0):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); q = random.Random(seed); pl = []
    for i in range(cuts): d = V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, .8))).normalized(); pl.append((d, q.uniform(.62, .9)))
    if flat: pl.append((V((.03, .02, 1)).normalized(), flat))
    for v in bm.verts:
        p = v.co.copy()
        for d, k in pl: x = p.dot(d); p = p - d * max(0, x - k) * .93
        w = V((p.x * sx, p.y * sy, p.z * sz)); s = min(sx, sy, sz); n = noise.fractal(w / s * 1.1 + V((seed, 0, 0)), .85, 2.1, 6) * amp * s; dd = p.normalized(); k = .35 if flat and dd.z > .55 else 1; v.co = w + V((dd.x * n, dd.y * n, dd.z * n * k))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.array([(1, min(1, max(.35, .65 + v.co.z / sz * .5)), 1, 1) for v in me.vertices], 'f').ravel()); me.materials.append(M('rock')); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o['tris'] = len(me.polygons); return o
def props():
    L = [rock('rock_a', 3, 1.0, .8, .62, 4), rock('rock_b', 8, .9, 1.0, .85, 4, 12), rock('rock_c', 15, 1.25, .7, .45, 4, 8), rock('slab', 5, 2.9, 2.0, .55, 5, 8, .13, .42)]
    m = Mesh(); q = random.Random(5); vs = []; fs = []; n = 12; R = 9
    for j in range(R + 1):
        x = -2.6 + 5.2 * j / R; r = .27 - .012 * j
        for i in range(n + 1): a = 2 * math.pi * i / n; rr = r * (1 + .12 * noise.noise(V((x * 2, math.cos(a), math.sin(a))))); vs.append((V((x, rr * math.cos(a), r * .8 + rr * math.sin(a))), (i / n * 1.5, x / 1.4)))
    for j in range(R):
        for i in range(n): k = j * (n + 1) + i; fs.append((k, k + n + 1, k + n + 2, k + 1))
    m.add(vs, fs, 'bark', (0, .9, 0, 1))
    for x, sgn in ((-2.6, -1), (2.6, 1)):
        r = .27 if sgn < 0 else .162; vs = [(V((x, r * math.cos(6.2832 * i / n), .216 + r * math.sin(6.2832 * i / n))), (.19 + .05 * math.cos(6.2832 * i / n), .5 + .2 * math.sin(6.2832 * i / n))) for i in range(n)]; m.add(vs, [tuple(range(n)) if sgn > 0 else tuple(range(n - 1, -1, -1))], 'wood', (1, 1, 1, 1))
    L.append(m.obj('log'))
    m = Mesh(); q = random.Random(9)
    for b in range(22):
        a = b * 2.4; el = q.uniform(.25, 1.2); l = q.uniform(.55, 1.0); d = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); s = d.cross(V((0, 0, 1))).normalized(); w = l * .26; vs = []; col = []; nr = []
        for k in range(3):
            t = k / 2
            for e in (-1, 1): vs.append((d * l * t + s * e * w + V((0, 0, .02 - t * t * .22 * l)), ((.5 if b % 3 == 0 else 0) + .25 + .245 * e, t))); col.append((t, .3 + .7 * t, q.random(), 1)); nr.append((d + V((0, 0, .6))).normalized())
        m.add(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], 'branch', col, nr)
    L.append(m.obj('bush')); return L
def bushes():
    """cover to hide in: three leafy bushes and two patches of tall grass; about 1 m is the height of a crouching man"""
    L = []
    for nme, seed, rx, h, cnt in (('bush_a', 21, 1.45, 1.55, 92), ('bush_b', 22, 1.75, 1.25, 104), ('bush_c', 23, 1.35, 2.15, 112)):
        q = random.Random(seed); m = Mesh()
        for b in range(cnt):
            a = b * 2.39996; f = (b + .5) / cnt; inner = b % 4 == 3; el = math.asin(min(1, .04 + .96 * f)); k = .55 if inner else q.uniform(.78, 1.0); lump = 1 + .16 * math.sin(a * 3 + seed) + .10 * math.sin(a * 5 + el * 6)
            tip = V((math.cos(a) * math.cos(el) * rx * k * lump, math.sin(a) * math.cos(el) * rx * k * lump, .12 + math.sin(el) * h * k * lump * .95)); d = (V((tip.x * .75, tip.y * .75, tip.z - .1 + h * .28))).normalized(); l = q.uniform(.62, .92); s = d.cross(V((q.gauss(0, .3), q.gauss(0, .3), 1))).normalized(); w = l * .30; up = s.cross(d); vs = []; col = []; nr = []; o = tip - d * l * .62
            for r in range(3):
                t = r / 2
                for e in (-1, 1): p = o + d * l * t + s * e * w - V((0, 0, t * t * .16 * l)) - up * abs(e) * .05; p.z = max(p.z, .01); vs.append((p, (.25 + .245 * e, t))); dep = (Vector((p.x / rx, p.y / rx, p.z / h))).length; col.append((.25 + t * .6, min(1, max(.22, dep * .95 + p.z / h * .18 - .12)), q.random() * .2 + .4, 1)); nr.append((V((p.x / rx, p.y / rx, p.z / h + .30)) + V((q.gauss(0, .1), q.gauss(0, .1), 0))).normalized())
            m.add(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], 'leaf', col, nr)
        for b in range(9):
            a = b * 2.4; p0 = V((math.cos(a) * .12, math.sin(a) * .12, -.08)); p1 = V((math.cos(a) * rx * .5, math.sin(a) * rx * .5, h * q.uniform(.6, .85))); s = V((-math.sin(a), math.cos(a), 0)); t2 = V((math.cos(a), math.sin(a), 0)); vs = []
            for p, r in ((p0, .012), (p1, .005)): vs += [(p + s * r, (0, p.z)), (p - s * r * .5 + t2 * r, (.1, p.z)), (p - s * r * .5 - t2 * r, (.2, p.z))]
            m.add(vs, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], 'bark', (0, .4, 0, 1))
        L.append(m.obj(nme))
    for nme, seed, R_, cnt, h in (('tall_a', 31, 1.7, 100, 1.22), ('tall_b', 32, 2.1, 130, 1.08)):
        q = random.Random(seed); m = Mesh()
        for b in range(cnt):
            a = b * 2.39996; r = R_ * math.sqrt((b + .5) / cnt) * q.uniform(.9, 1.06); c = V((math.cos(a) * r, math.sin(a) * r, -.05)); y = q.uniform(0, 6.283); s = V((math.cos(y), math.sin(y), 0)); H_ = h * q.uniform(.75, 1.1) * (1 - .30 * (r / R_) ** 3); w = q.uniform(.30, .42); ln = V((q.gauss(0, .10), q.gauss(0, .10), 0)) + V((c.x, c.y, 0)) * .10; vs = []; col = []; nr = []
            for i in range(3):
                t = i / 2
                for e in (-1, 1): p = c + s * e * w * (1 + .25 * t) + V((0, 0, H_ * t)) + ln * t * t; vs.append((p, (.75 + .245 * e, t))); col.append((t * t * .9, .30 + .70 * t, q.random() * .3 + .35, 1)); nr.append((V((c.x / R_ * .35, c.y / R_ * .35, 1)) + s.cross(V((0, 0, 1))) * .35).normalized())
            m.add(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], 'leaf', col, nr)
        L.append(m.obj(nme))
    return L
# ---------------------------------------------------------------- carpentry
class Wood(Mesh):
    def __init__(s, seed): super().__init__(); s.q = random.Random(seed); s.col = []
    def beam(s, a, b, w, d, mat='wood', col=0, up=None, bev=.007, tone=None, solid=False):
        """board from a to b, w wide (across), d thick; bevelled, grain along the length"""
        a, b = V(a), V(b); L = (b - a).length; z = (b - a).normalized(); up = V(up) if up else (V((0, 0, 1)) if abs(z.z) < .95 else V((0, 1, 0))); x = z.cross(up).normalized(); y = x.cross(z)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = V((v.co.x * w, v.co.y * d, v.co.z * L))
        if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, w * .2, d * .2), segments=1, affect='EDGES')
        k = s.q.randrange(8); o = s.q.random(); t = tone or s.q.uniform(.72, 1.18); c = V((a + b) / 2)
        for f in bm.faces:
            n = f.normal; vs = []
            for v in f.verts:
                p = v.co
                if abs(n.z) > .7: uv = ((k + .5 + p.x / w * .8) / 8, o + p.y * .12)
                else: g = (p.x / w) if abs(n.y) >= abs(n.x) else (p.y / d); uv = ((k + .5 + g * .84) / 8, o + p.z / 1.5)
                vs.append((c + x * p.x + y * p.y + z * p.z, uv))
            nn = x * n.x + y * n.y + z * n.z; vs.reverse(); s.add(vs, [tuple(range(len(vs)))], mat, (t, t, t, 1), [nn] * len(vs))
        bm.free()
        if solid: s.solid(c, x, y, z, w, d, L)
    def solid(s, c, x, y, z, w, d, L): s.col.append((c, x, y, z, w, d, L))
    def aabb(s, x0, x1, y0, y1, z0, z1): s.solid(V(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), x1 - x0, y1 - y0, z1 - z0)
    def box(s, x0, x1, y0, y1, z0, z1, mat, col=(1, 1, 1, 1)):
        P = [V((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; c = sum(P, V()) / 8
        for f in [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]:
            q = [P[i] for i in f]; n = (q[1] - q[0]).cross(q[2] - q[0]).normalized()
            if n.dot(q[0] - c) < 0: q.reverse(); n = -n
            s.add([(p, ((p.x + p.y) * .5, p.z * .5)) for p in q], [(0, 1, 2, 3)], mat, col, [n] * 4)
D = 8.0; E_ = 2.5
def treehouse():
    w = Wood(3); H_ = 27; q = random.Random(4); trunk(w, .52, H_, 18, 26, q, .0012, 1.45, 20); crown(w, q, 26, 8, 3, .50, .165, H_, sparse=.1)
    for i in range(18): x = -E_ + (i + .5) * 2 * E_ / 18; w.beam((x, -E_ - q.uniform(0, .05), D - .025), (x, E_ + q.uniform(0, .07), D - .025), 2 * E_ / 18 - .012, .05)
    w.aabb(-E_, E_, -E_, E_, D - .2, D)
    for y in (-2.2, -.75, .75, 2.2): w.beam((-E_ - .06, y, D - .15), (E_ + .06, y, D - .15), .10, .2)
    for x in (-2.1, 2.1): w.beam((x, -E_ - .05, D - .35), (x, E_ + .05, D - .35), .14, .2)
    for a in (-1, 1):
        for b in (-1, 1): w.beam((a * .42, b * .42, D - 2.9), (a * 2.05, b * 2.05, D - .42), .16, .16); 
    for a in (-1, 1): w.beam((a * .55, -.62, D - .45), (a * .55, .62, D - .45), .1, .2)
    # posts; roof rises to the valley side so the view stays open
    zf, zb = D + 2.75, D + 2.2; rz = lambda y: zb + (zf - zb) * (y + 2.4) / 4.8
    for x in (-2.4, 2.4):
        for y in (-2.4, 0.0, 2.4): w.beam((x, y, D), (x, y, rz(y)), .13, .13, solid=y > 1)
    for x in (-2.4, 0.75, 2.4): w.beam((x, -2.75, rz(-2.75) + .06), (x, 2.95, rz(2.95) + .06), .09, .14)
    for i in range(16): y = -2.9 + (i + .5) * 6.0 / 16; w.beam((-2.85 - q.uniform(0, .06), y, rz(y) + .15 + (i % 2) * .012), (2.85 + q.uniform(0, .06), y, rz(y) + .15 + (i % 2) * .012), .40, .03, 'roof', up=(0, -(zf - zb) / 4.8, 1))
    c = V((0, 0, (rz(0)) + .15)); yv = V((0, -(zf - zb) / 4.8, 1)).normalized(); w.solid(c, V((1, 0, 0)), V((1, 0, 0)).cross(yv) * -1, yv, 5.7, 6.0, .1)
    # cabin behind the trunk: back and sides boarded, with shooting slots
    def wall(p0, p1, hole=None, top=2.2):
        p0, p1 = V(p0), V(p1); L = (p1 - p0).length; d = (p1 - p0) / L; n = 13; h = top / n
        for i in range(n):
            z = D + (i + .5) * h; segs = [(0, L)]
            if hole and hole[2] < (i + .5) * h < hole[3]: segs = [(0, hole[0]), (hole[1], L)]
            for a, b in segs: 
                if b - a > .05: w.beam(p0 + d * (a + q.uniform(0, .012)) + V((0, 0, z)), p0 + d * (b - q.uniform(0, .012)) + V((0, 0, z)), .028, h - .006, bev=.005)
        c = (p0 + p1) / 2; sz = [(0, L, 0, top)] if not hole else [(0, L, 0, hole[2]), (0, L, hole[3], top), (0, hole[0], hole[2], hole[3]), (hole[1], L, hole[2], hole[3])]
        for a, b, z0, z1 in sz:
            if b - a > .06 and z1 - z0 > .06: m = p0 + d * (a + b) / 2 + V((0, 0, D + (z0 + z1) / 2)); w.solid(m, d, d.cross(V((0, 0, 1))), V((0, 0, 1)), b - a, .06, z1 - z0)
        if hole:
            a, b, z0, z1 = hole; o = V((0, 0, D))
            for A, B in (((a, z0), (b, z0)), ((a, z1), (b, z1)), ((a, z0), (a, z1)), ((b, z0), (b, z1))): w.beam(p0 + d * A[0] + o + V((0, 0, A[1])), p0 + d * B[0] + o + V((0, 0, B[1])), .07, .055)
    wall((-2.4, -2.4, 0), (2.4, -2.4, 0), (1.5, 3.3, 1.05, 1.65)); wall((-2.4, -2.4, 0), (-2.4, 0, 0), (.6, 1.8, 1.05, 1.6)); wall((2.4, -2.4, 0), (2.4, 0, 0), (.6, 1.8, 1.05, 1.6))
    wall((.62, 0, 0), (2.4, 0, 0), (.45, 1.35, .95, 1.75), 2.35); w.beam((-2.4, 0, D + 2.3), (2.4, 0, D + 2.3), .1, .12); w.beam((-.62, 0, D), (-.62, 0, D + 2.3), .1, .1); w.beam((1.52, 0, D + .95), (1.52, 0, D + 1.75), .035, .035)
    # railing with a gap for the ladder on the left (spawn side)
    lad = 1.35
    def rail(a, b):
        for z in (.35, .68, 1.0): w.beam((*a, D + z), (*b, D + z), .05 if z < 1 else .11, .09 if z < 1 else .045)
        m = (V((*a, D + .5)) + V((*b, D + .5))) / 2; d = V((b[0] - a[0], b[1] - a[1], 0)); L = d.length; d /= L; w.solid(m, d, d.cross(V((0, 0, 1))), V((0, 0, 1)), L, .08, 1.02)
    rail((-2.4, 2.4), (2.4, 2.4)); rail((2.4, 0), (2.4, 2.4)); rail((-2.4, 0), (-2.4, lad - .42)); rail((-2.4, lad + .42), (-2.4, 2.4))
    for y in (lad - .42, lad + .42): w.beam((-2.4, y, D), (-2.4, y, D + 1.03), .07, .07)
    for s in (-1, 1): w.beam((-2.62, lad + s * .27, -1.2), (-2.62, lad + s * .27, D + 1.05), .055, .09, up=(0, 1, 0))
    z = .05
    while z < D + .1: w.beam((-2.62, lad - .32, z), (-2.62, lad + .32, z), .035, .05); z += .31
    # inside: bunk, blanket, crate table, lantern, coil of rope, tin box
    for x in (1.25, 1.55, 1.85, 2.15): w.beam((x, -2.3, D + .42), (x, -.25, D + .42), .26, .03)
    for y in (-2.25, -.3): w.beam((1.1, y, D + .33), (2.33, y, D + .33), .07, .12); w.beam((1.15, y, D), (1.15, y, D + .4), .08, .08)
    w.aabb(1.1, 2.35, -2.3, -.25, D, D + .45); w.box(1.13, 2.3, -2.25, -.75, D + .435, D + .54, 'canvas', (.8, .85, .7, 1)); w.box(1.2, 2.25, -.72, -.32, D + .44, D + .6, 'canvas', (1.4, 1.3, 1.1, 1))
    for i in range(4): w.beam((-2.2, -2.2 + i * .15, D + .5 - .02), (-1.5, -2.2 + i * .15, D + .5 - .02), .145, .025)
    for x in (-2.15, -1.55):
        for y in (-2.22, -1.8): w.beam((x, y, D), (x, y, D + .47), .05, .05)
    w.box(-2.1, -1.8, -2.18, -1.95, D + .492, D + .62, 'steel', (.45, .5, .38, 1)); w.aabb(-2.25, -1.45, -2.3, -1.75, D, D + .5)
    lx, ly, lz = -1.55, 1.5, rz(1.5) - .55; w.beam((lx, ly, lz + .3), (lx, ly, rz(1.5)), .012, .012, 'steel', bev=0)
    for a in range(4): an = a * math.pi / 2 + .78; w.beam((lx + .055 * math.cos(an), ly + .055 * math.sin(an), lz), (lx + .055 * math.cos(an), ly + .055 * math.sin(an), lz + .2), .01, .01, 'steel', bev=0)
    w.box(lx - .07, lx + .07, ly - .07, ly + .07, lz - .03, lz, 'steel', (.2, .2, .2, 1)); w.box(lx - .07, lx + .07, ly - .07, ly + .07, lz + .2, lz + .24, 'steel', (.2, .2, .2, 1)); w.beam((lx, ly, lz + .24), (lx, ly, lz + .3), .05, .05, 'steel'); w.box(lx - .042, lx + .042, ly - .042, ly + .042, lz + .01, lz + .19, 'glow')
    return w.obj('Treehouse')
def target():
    w = Wood(8); pts = [(-.23, .55), (.23, .55), (.27, .75), (.27, 1.25), (.2, 1.42), (.09, 1.47), (.1, 1.56), (.1, 1.72), (.05, 1.8), (-.05, 1.8), (-.1, 1.72), (-.1, 1.56), (-.09, 1.47), (-.2, 1.42), (-.27, 1.25), (-.27, .75)]
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, .012, z)) for x, z in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, -.024, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.003, segments=1, affect='EDGES')
    for f in bm.faces: w.add([(v.co.copy(), (v.co.x + .5, v.co.z * .5)) for v in f.verts], [tuple(range(len(f.verts)))], 'target', (1, 1, 1, 1), [f.normal.copy()] * len(f.verts))
    bm.free()
    for s in (-1, 1): w.beam((s * .34, -.05, -.3), (s * .34, -.05, 1.42), .07, .07); w.beam((s * .34, -.55, -.1), (s * .34, -.06, .95), .05, .05); w.beam((s * .16, -.015, 1.3), (s * .33, -.05, 1.33), .012, .012, 'steel', bev=0); w.beam((s * .16, -.015, .7), (s * .33, -.05, .72), .012, .012, 'steel', bev=0)
    w.beam((-.45, -.05, 1.46), (.45, -.05, 1.46), .09, .06); w.beam((-.45, -.05, .42), (.45, -.05, .42), .07, .05); return w.obj('Target')
