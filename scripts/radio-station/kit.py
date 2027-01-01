"""Modelling kit: fast soft-edged shapes with normals, UVs and vertex colours, gathered into few surfaces per model.

Coordinates are Blender's: X right, Y depth, Z up, metres. A model faces -Y, which becomes +Z (the front) in Godot.
Shapes stand on the given point: z is the bottom of a box or cylinder. Colours are vertex colours, so one material
serves every colour of plastic or paint. Turns are in degrees.
"""
import bpy, math, os, random
import numpy as np
from contextlib import contextmanager
from mathutils import Matrix, Vector, Euler
from mathutils.geometry import tessellate_polygon
import tex

# surface: maps, metres per tile, roughness factor, metallic factor, base factor (dark ones keep more colour steps)
SURFACE = {
    'plastic': ('plastic', .25, 1.0, 0.0, 1.0), 'dark': ('plastic', .25, 1.0, 0.0, .12),
    'satin': (None, 1, .28, 0.0, 1.0), 'gloss': (None, 1, .12, 0.0, 1.0), 'glossdark': (None, 1, .14, 0.0, .12),
    'matte': (None, 1, .8, 0.0, 1.0), 'paper': (None, 1, .9, 0.0, 1.0),
    'metal': ('metal', .3, 1.0, 1.0, 1.0), 'chrome': (None, 1, .14, 1.0, 1.0),
    'rubber': ('rubber', .2, 1.0, 0.0, .12), 'fabric': ('fabric', .22, 1.0, 0.0, 1.0), 'leather': ('leather', .13, 1.0, 0.0, .5),
    'oak': ('oak', 1.1, 1.0, 0.0, 1.0), 'walnut': ('walnut', 1.1, 1.0, 0.0, 1.0), 'birch': ('birch', 1.1, 1.0, 0.0, 1.0),
    'worn': ('worn', 1.2, 1.0, 0.0, 1.0), 'stone': ('stone', .5, 1.0, 0.0, 1.0), 'soil': ('soil', .3, 1.0, 0.0, 1.0),
    'leaf': ('leaf', 1, 1.0, 0.0, 1.0), 'galv': ('galv', .4, 1.0, 1.0, 1.0),
}
GRAIN = {'oak', 'walnut', 'birch', 'worn', 'metal'}
# the lights palette: one texture, so leds of every colour share the material Led
LEDS = ['#57f07c', '#ffb03a', '#ff4b46', '#3fe0d0', '#4da3ff', '#f4f6ff', '#14351f', '#3a1613']
LED = dict(green=0, amber=1, red=2, teal=3, blue=4, white=5, off=6, offred=7)


def lin(c):
    v = tex.rgb(c) if isinstance(c, str) else np.array(c[:3], np.float32)
    return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)


def _image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    return im


class Look:
    """Colours of the materials the game changes at run time, and the pictures of this model."""

    def __init__(self):
        self.glow = '#3fe0d0'; self.glow_k = 1.7; self.onair = '#ff5a5f'; self.onair_k = 1.7
        self.art = None; self.screen = None; self.glass = ('#dceff2', .11)


def material(name, look):
    m = bpy.data.materials.new(name); m.name = name
    if not m.node_tree:
        m.use_nodes = True
    t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    m.use_backface_culling = name not in ('leaf', 'paper')

    def image(path, data=False):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = _image(path, data); return n

    def lit(path, colour, k):
        if path:
            n = image(path); t.links.new(n.outputs[0], b.inputs['Base Color']); t.links.new(n.outputs[0], b.inputs['Emission Color'])
        else:
            c = (*map(float, lin(colour)), 1); b.inputs['Base Color'].default_value = c; b.inputs['Emission Color'].default_value = c
        b.inputs['Emission Strength'].default_value = k; b.inputs['Roughness'].default_value = .3

    if name == 'Glass':
        c, a = look.glass
        b.inputs['Base Color'].default_value = (*map(float, lin(c)), 1); b.inputs['Alpha'].default_value = a
        b.inputs['Roughness'].default_value = .04
        m.surface_render_method = 'BLENDED'; return m
    if name == 'Screen':
        lit(look.screen, '#0b1424', 1.0); b.inputs['Roughness'].default_value = .32; return m
    if name == 'Led':
        lit(led_palette(), '#57f07c', 1.4); return m
    if name == 'Glow':
        lit(None, look.glow, look.glow_k); return m
    if name == 'OnAir':
        lit(None, look.onair, look.onair_k); return m
    if name == 'art':
        n = image(look.art); t.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; return m
    maps, _, rough, metal, base = SURFACE[name]
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Color'
    mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    a_in, b_in = [i for i in mix.inputs if i.type == 'RGBA'][:2]
    out = [o for o in mix.outputs if o.type == 'RGBA'][0]
    t.links.new(vc.outputs[0], b_in); a_in.default_value = (base, base, base, 1)
    t.links.new(out, b.inputs['Base Color'])
    p = tex.surface(maps) if maps else {}
    if 'col' in p:
        t.links.new(image(p['col']).outputs[0], a_in)
    if 'orm' in p:
        s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(image(p['orm'], True).outputs[0], s.inputs[0])
        t.links.new(s.outputs[1], b.inputs['Roughness'])
        t.links.new(s.outputs[2], b.inputs['Metallic'])
    if 'nrm' in p:
        q = t.nodes.new('ShaderNodeNormalMap'); t.links.new(image(p['nrm'], True).outputs[0], q.inputs['Color'])
        t.links.new(q.outputs[0], b.inputs['Normal'])
    return m


def led_palette():
    p = os.path.join(tex.CACHE, 'leds.jpg')
    if not os.path.exists(p):
        c = tex.Canvas(128, 16)
        for i, q in enumerate(LEDS):
            c.rect(i * 16, 0, 16, 16, q)
        tex.save('leds', c.a, 98)
    return p


AXES = {'z': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), '-z': ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
        '-y': ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 'y': ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
        'x': ((0, 1, 0), (0, 0, 1), (1, 0, 0)), '-x': ((0, -1, 0), (0, 0, 1), (-1, 0, 0))}


def frame(axis):
    """3x3 whose columns are right, up and out for a face that looks along 'axis'."""
    if isinstance(axis, str):
        return np.array(AXES[axis], float).T
    w = Vector(axis).normalized()
    u = Vector((0, 0, 1)).cross(w)
    u = Vector((1, 0, 0)) if u.length < 1e-4 else u.normalized()
    v = w.cross(u)
    return np.array((u, v, w), float).T


def smooth(points, n=6):
    """Catmull-Rom through the points, so cables bend softly."""
    P = [Vector(p) for p in points]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def rounded(w, d, r, n=5, x=0, y=0):
    """Outline of a rounded rectangle."""
    out = []
    for cx, cy, a in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n)
            out.append((x + cx + math.cos(t) * r, y + cy + math.sin(t) * r))
    return out


class Model:
    def __init__(self, key):
        self.key = key; self.look = Look(); self.nodes = {}; self.origin = {'Body': (0, 0, 0)}
        self.cur = 'Body'; self.M = np.eye(4); self.places = []; self.rnd = random.Random(key)

    # where things go -------------------------------------------------------------------------------------------
    @contextmanager
    def at(self, x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1):
        old = self.M
        k = Matrix.LocRotScale(Vector((x, y, z)), Euler((math.radians(rx), math.radians(ry), math.radians(rz))), Vector((s, s, s) if not hasattr(s, '__len__') else s))
        self.M = old @ np.array(k); yield self; self.M = old

    @contextmanager
    def node(self, name, x=0, y=0, z=0):
        """A part that stays a node of its own, with its origin at the given point (for things that turn)."""
        old = self.cur; self.cur = name
        self.origin[name] = tuple((self.M @ np.array((x, y, z, 1)))[:3]); yield self; self.cur = old

    def place(self, name, x, y, z, rz=0):
        p = (self.M @ np.array((x, y, z, 1)))[:3]
        self.places.append((name, tuple(p), rz))

    def add(self, v, n, uv, faces, mat, c):
        v = np.asarray(v, float); n = np.asarray(n, float); R = self.M[:3, :3]
        v = v @ R.T + self.M[:3, 3] - np.array(self.origin[self.cur])
        n = n @ np.linalg.inv(R)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        if np.linalg.det(R) < 0:
            faces = [f[::-1] for f in faces]
        d = self.nodes.setdefault(self.cur, dict(v=[], n=[], uv=[], c=[], f=[], m=[], count=0, mats=[]))
        if mat not in d['mats']:
            d['mats'].append(mat)
        col = c if isinstance(c, np.ndarray) and c.ndim == 2 else np.tile(lin(c), (len(v), 1))
        if mat in SURFACE:
            col = np.clip(col / SURFACE[mat][4], 0, 1)
        k = d['count']; mi = d['mats'].index(mat)
        d['v'].append(v); d['n'].append(n); d['uv'].append(np.asarray(uv, float)); d['c'].append(col)
        d['f'] += [tuple(i + k for i in f) for f in faces]; d['m'] += [mi] * len(faces); d['count'] += len(v)

    def _tile(self, mat):
        return 1 / (SURFACE[mat][1] if mat in SURFACE else 1)

    def _uvfix(self, mat, uv, led):
        return np.tile(((LED[led] + .5) / 8, .5), (len(uv), 1)) if mat == 'Led' else uv

    # shapes ----------------------------------------------------------------------------------------------------
    def box(self, w, d, h, x=0, y=0, z=0, mat='plastic', c='#ffffff', b=.004, s=0, rot=(0, 0, 0), faces=None, skip='', led='green', puff=0, div=1):
        """Box w x d x h on (x, y, z). b = edge radius, s = extra edge steps, puff = how far soft sides bulge out.
        faces = {'-y': (material, (u0, v0, u1, v1))} gives a side a picture; skip = sides to leave out, like '-z'."""
        H = np.array((w, d, h)) / 2; b = min(b, H.min() * .98); full = puff
        faces = faces or {}; skip = skip.split()
        uvk = self._tile(mat); off = np.array((self.rnd.random(), self.rnd.random())); long_ = int(np.argmax(H))
        with self.at(x, y, z + h / 2, *rot):
            for ax in ('z', '-z', 'y', '-y', 'x', '-x'):
                if ax in skip:
                    continue
                F = frame(ax); ui, vi, wi = (int(np.argmax(np.abs(F[:, i]))) for i in range(3))
                hu, hv, hw = H[ui], H[vi], H[wi]; puff = full * min(1, max(0, min(hu, hv) - b) / .15)
                if b <= 0 or s == 0:
                    g = [(-1, 0), (1, 0)]
                else:
                    ang = [math.tan(math.radians(45 * (1 - i / s))) for i in range(s + 1)]
                    g = [(-1, -a) for a in ang] + [(-1 + 2 * i / div, 0) for i in range(1, div)] + [(1, a) for a in ang[::-1]]
                P = []; N = []
                for q, nv in g:
                    for p, nu in g:
                        nn = np.array((nu, nv, 1.0)); nn /= np.linalg.norm(nn)
                        cu, cv = p * (hu - b), q * (hv - b)
                        if b <= 0 or s == 0:
                            P.append((cu, cv, hw)); N.append((0, 0, 1))
                        else:
                            bulge = puff * (1 - p * p) * (1 - q * q) if puff else 0
                            P.append((cu + nn[0] * b, cv + nn[1] * b, hw - b + nn[2] * b + bulge)); N.append(nn)
                P = np.array(P); N = np.array(N, float); k = len(g)
                Q = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(k - 1) for i in range(k - 1)]
                if puff and s:
                    G = P.reshape(k, k, 3)
                    nn = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-9)
                    inner = np.zeros((k, k), bool); inner[s + 1:-s - 1, s + 1:-s - 1] = True
                    N[inner.ravel()] = nn.reshape(-1, 3)[inner.ravel()]
                fm = faces.get(ax)
                if fm:
                    u0, v0, u1, v1 = fm[1]
                    uv = np.stack([u0 + (P[:, 0] / (2 * hu) + .5) * (u1 - u0), v0 + (P[:, 1] / (2 * hv) + .5) * (v1 - v0)], 1)
                else:
                    uv = P[:, :2] * uvk + off
                    if mat in GRAIN and (vi == long_ or (ui != long_ and hv > hu)):
                        uv = uv[:, ::-1]
                self.add(P @ F.T, N @ F.T, self._uvfix(fm[0] if fm else mat, uv, led), Q, fm[0] if fm else mat, '#ffffff' if fm else c)
            if b > 0 and s == 0:
                self._chamfer(H, b, mat, c, uvk, off, skip, led)

    def _chamfer(self, H, b, mat, c, uvk, off, skip, led):
        """The slanted edges of a box; normals run from side to side, so they look round."""
        P = []; N = []; F = []

        def pt(s, a):
            q = s * (H - b); q[a] = s[a] * H[a]; n = np.zeros(3); n[a] = s[a]; P.append(q); N.append(n); return len(P) - 1

        def face(ids):
            o = sum(P[i] for i in ids) / len(ids)
            nn = np.cross(P[ids[1]] - P[ids[0]], P[ids[2]] - P[ids[0]])
            F.append(tuple(ids) if nn @ np.sign(sum(N[i] for i in ids)) > 0 else tuple(ids[::-1]))
        bad = {('xyz'.index(q[-1]), -1 if q[0] == '-' else 1) for q in skip}
        for a in range(3):
            i, j = [k for k in range(3) if k != a]
            for si in (-1, 1):
                for sj in (-1, 1):
                    if (i, si) in bad or (j, sj) in bad:
                        continue
                    lo = np.zeros(3); lo[a], lo[i], lo[j] = -1, si, sj; hi = lo.copy(); hi[a] = 1
                    face([pt(lo, i), pt(hi, i), pt(hi, j), pt(lo, j)])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    if any((k, v) in bad for k, v in enumerate((sx, sy, sz))):
                        continue
                    s = np.array((sx, sy, sz), float); face([pt(s, 0), pt(s, 1), pt(s, 2)])
        if not P:
            return
        P = np.array(P); uv = np.stack([P[:, 0] + P[:, 1], P[:, 2] + P[:, 1]], 1) * uvk + off
        self.add(P, N, self._uvfix(mat, uv, led), F, mat, c)

    def lathe(self, prof, x=0, y=0, z=0, axis='z', mat='plastic', c='#ffffff', n=20, led='green', sharp=32, uv=None, arc=360):
        """Turns a profile [(radius, height), ...] around the axis that starts at (x, y, z). A point with a third value
        starts a soft edge. Order the profile from the bottom, over the outside, to the top."""
        F = frame(axis); pts = [(p[0], p[1]) for p in prof]; soft = [len(p) > 2 for p in prof]; nrm = []
        for (r0, z0), (r1, z1) in zip(pts, pts[1:]):
            dr, dz = r1 - r0, z1 - z0; l = math.hypot(dr, dz) or 1; nrm.append((dz / l, -dr / l))
        L = len(nrm); ends = []
        for i in range(L):
            e = []
            for j in (i - 1, i + 1):
                if soft[i] and 0 <= j < L:
                    e.append(nrm[j])
                elif 0 <= j < L and not soft[j] and nrm[i][0] * nrm[j][0] + nrm[i][1] * nrm[j][1] > math.cos(math.radians(sharp)):
                    a = (nrm[i][0] + nrm[j][0], nrm[i][1] + nrm[j][1]); l = math.hypot(*a); e.append((a[0] / l, a[1] / l))
                else:
                    e.append(nrm[i])
            ends.append(e)
        cols = n + 1; t = np.radians(np.arange(cols) * arc / n); C, S = np.cos(t), np.sin(t)
        V = []; N = []; U = []; Q = []; run = 0; k = self._tile(mat); rm = max(p[0] for p in pts)
        for i in range(L):
            (r0, z0), (r1, z1) = pts[i], pts[i + 1]; a0, a1 = ends[i]; l = math.hypot(r1 - r0, z1 - z0); base = len(V) * cols
            for r, h, q, w in ((r0, z0, a0, run), (r1, z1, a1, run + l)):
                V.append(np.stack([C * r, S * r, np.full(cols, h)], 1)); N.append(np.stack([C * q[0], S * q[0], np.full(cols, q[1])], 1))
                if uv == 'flat':
                    U.append(np.stack([.5 + C * r / rm * .5, .5 + S * r / rm * .5], 1))
                elif mat in GRAIN and mat != 'metal':
                    U.append(np.stack([np.full(cols, w) * k, t * rm * k], 1))
                else:
                    U.append(np.stack([t * rm * k, np.full(cols, w) * k], 1))
            run += l
            for j in range(n):
                a, b_, c_, d = base + j, base + j + 1, base + cols + j + 1, base + cols + j
                Q.append((a, c_, d) if r0 < 1e-6 else (a, b_, d) if r1 < 1e-6 else (a, b_, c_, d))
        V = np.concatenate(V) @ F.T + np.array((x, y, z)); N = np.concatenate(N) @ F.T
        self.add(V, N, self._uvfix(mat, np.concatenate(U), led), Q, mat, c)

    def cyl(self, r, h, x=0, y=0, z=0, axis='z', mat='plastic', c='#ffffff', b=.002, n=20, r2=None, bottom=False, led='green', top=None, arc=360):
        """Cylinder or cone from (x, y, z) along the axis, with a soft top edge. top = (material, colour) for the cap."""
        r2 = r if r2 is None else r2; b = min(b, r2 * .6, h * .45)
        p = [(0, 0), (r, 0)] if bottom else [(r, 0)]; e = [(r2, h - b, 1), (r2 - b, h)] if b > 0 else [(r2, h)]
        self.lathe(p + e + ([] if top else [(0, h)]), x, y, z, axis, mat, c, n, led, arc=arc)
        if top:
            q = frame(axis)[:, 2] * h
            self.lathe([(r2 - b, 0), (0, 0)], x + q[0], y + q[1], z + q[2], axis, top[0], top[1], n, led, uv='flat')

    def ball(self, r, x=0, y=0, z=0, mat='plastic', c='#ffffff', n=16, m=None, sq=(1, 1, 1), led='green', part=(0, 1), axis='z'):
        """Sphere with its middle at (x, y, z); part = (from, to) along the axis, 0 bottom to 1 top."""
        m = m or max(4, n // 2); a = [math.pi * (part[0] + (part[1] - part[0]) * i / m) for i in range(m + 1)]
        with self.at(x, y, z, s=sq):
            self.lathe([(max(0, r * math.sin(t)) if 1e-6 < t < math.pi - 1e-6 else 0, -r * math.cos(t)) for t in a], axis=axis, mat=mat, c=c, n=n, led=led, sharp=80)

    def ring(self, R, r, x=0, y=0, z=0, axis='z', mat='plastic', c='#ffffff', n=28, m=8, led='green', arc=360, start=0):
        F = frame(axis); k = self._tile(mat); V = []; N = []; U = []
        for i in range(n + 1):
            t = math.radians(start + arc * i / n)
            for j in range(m + 1):
                p = 2 * math.pi * j / m; q = (math.cos(t) * math.cos(p), math.sin(t) * math.cos(p), math.sin(p))
                V.append((math.cos(t) * R + q[0] * r, math.sin(t) * R + q[1] * r, q[2] * r)); N.append(q); U.append((t * R * k, p * r * k))
        Q = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]
        self.add(np.array(V) @ F.T + np.array((x, y, z)), np.array(N) @ F.T, self._uvfix(mat, np.array(U), led), Q, mat, c)

    def tube(self, pts, r, mat='rubber', c='#16181f', n=8, soft=0, caps=True, led='green', flat=1.0):
        """Round bar through the points; soft = steps per span to bend it smoothly; r may be a list."""
        P = smooth(pts, soft) if soft else [Vector(p) for p in pts]
        R = list(r) if hasattr(r, '__len__') else [r] * len(P)
        if len(R) != len(P):
            R = list(np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(R)), R))
        T = []
        for i in range(len(P)):
            a = (P[i] - P[i - 1]).normalized() if i else None; b = (P[i + 1] - P[i]).normalized() if i < len(P) - 1 else None
            T.append((a + b).normalized() if a and b and (a + b).length > 1e-4 else (a or b))
        up = T[0].orthogonal().normalized() if abs(T[0].z) > .95 else Vector((0, 0, 1)).cross(T[0]).normalized()
        k = self._tile(mat); V = []; N = []; U = []; run = 0
        for i, p in enumerate(P):
            if i:
                run += (p - P[i - 1]).length; up = T[i - 1].rotation_difference(T[i]) @ up
            side = T[i].cross(up).normalized()
            for j in range(n + 1):
                t = 2 * math.pi * j / n
                V.append(tuple(p + (up * math.cos(t) + side * math.sin(t) * flat) * R[i])); N.append(tuple(up * math.cos(t) + side * math.sin(t))); U.append((run * k, j / n * 6.28 * R[i] * k))
        Q = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(P) - 1) for j in range(n)]
        if caps:
            for i, d in ((0, -1), (len(P) - 1, 1)):
                s = len(V)
                for j in range(n):
                    V.append(V[i * (n + 1) + j]); N.append(tuple(T[i] * d)); U.append((0, 0))
                f = tuple(range(s, s + n)); Q.append(f if d > 0 else f[::-1])
        self.add(V, N, self._uvfix(mat, np.array(U), led), Q, mat, c)

    def bar(self, a, b, r, mat='metal', c='#9aa0ac', n=10, r2=None):
        self.tube([a, b], [r, r if r2 is None else r2], mat, c, n)

    def prism(self, out, h, x=0, y=0, z=0, mat='plastic', c='#ffffff', b=.004, axis='z', sharp=30, bottom=True, b2=None, led='green', top=None):
        """Extrudes an outline along the axis, with soft edges. top = (material, colour) for the upper side."""
        P = np.array(out, float); n = len(P)
        if sum(P[i, 0] * P[(i + 1) % n, 1] - P[(i + 1) % n, 0] * P[i, 1] for i in range(n)) < 0:
            P = P[::-1]
        b2 = b if b2 is None else b2
        d = np.roll(P, -1, 0) - P; l = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); d = d / l
        en = np.stack([d[:, 1], -d[:, 0]], 1); pn = np.roll(en, 1, 0)
        dot = (en * pn).sum(1); mid = en + pn; mid /= np.maximum(np.linalg.norm(mid, axis=1, keepdims=True), 1e-9)
        inset = mid / np.maximum((mid * en).sum(1, keepdims=True), .3)
        sm = dot > math.cos(math.radians(sharp))
        F = frame(axis); o = np.array((x, y, z)); k = self._tile(mat); off = np.array((self.rnd.random(), self.rnd.random()))
        ext = P.max(0) - P.min(0); swap = mat in GRAIN and ext[1] > ext[0]

        def uvs(a):
            a = a * k + off; return a[:, ::-1] if swap else a

        def put(V, N, U, Q, m=mat, col=c):
            self.add(np.array(V) @ F.T + o, np.array(N) @ F.T, self._uvfix(m, np.array(U), led), Q, m, col)

        def area(t):
            a, b_, c_ = P[t[0]], P[t[1]], P[t[2]]; return (b_[0] - a[0]) * (c_[1] - a[1]) - (b_[1] - a[1]) * (c_[0] - a[0])
        tri = [tuple(t) for t in tessellate_polygon([[Vector((*p, 0)) for p in P]])]
        tri = [t if area(t) > 0 else t[::-1] for t in tri if abs(area(t)) > 1e-12]
        T = P - inset * b; put(np.c_[T, np.full(n, h)], np.tile((0, 0, 1.), (n, 1)), uvs(T), tri, *(top or (mat, c)))
        if bottom:
            T2 = P - inset * b2; put(np.c_[T2, np.zeros(n)], np.tile((0, 0, -1.), (n, 1)), uvs(T2), [t[::-1] for t in tri])
        per = np.r_[0, np.cumsum(l[:, 0])]; V = []; N = []; U = []; Q = []
        rows = [(P, 0, 0)] if b2 <= 0 or not bottom else [(P - inset * b2, 0, -1), (P, b2, 0)]
        rows += [(P, h - b, 0)] + ([(P - inset * b, h, 1)] if b > 0 else [])
        for i in range(n):
            j = (i + 1) % n; s = len(V); ni = mid[i] if sm[i] else en[i]; nj = mid[j] if sm[j] else en[i]
            for q, zz, up in rows:
                for a, na, pa in ((i, ni, per[i]), (j, nj, per[i + 1])):
                    V.append((*q[a], zz)); N.append((0, 0, up) if up else (*na, 0)); U.append((pa * k, zz * k))
            Q += [(s + 2 * r, s + 2 * r + 1, s + 2 * r + 3, s + 2 * r + 2) for r in range(len(rows) - 1)]
        put(V, N, U, Q)

    def sweep(self, prof, path, mat='plastic', c='#ffffff', closed=False, caps=True, sharp=30, led='green'):
        """Moves a closed profile [(out, up), ...] along a path of (x, y, z); 'out' points to the right of the path."""
        W = [Vector(p) for p in path]; n = len(prof); pr = np.array(prof, float); k = self._tile(mat)
        if sum(pr[i, 0] * pr[(i + 1) % n, 1] - pr[(i + 1) % n, 0] * pr[i, 1] for i in range(n)) < 0:
            pr = pr[::-1]
        d = np.roll(pr, -1, 0) - pr; l = np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); d = d / l
        en = np.stack([d[:, 1], -d[:, 0]], 1); pn = np.roll(en, 1, 0); mid = en + pn; mid /= np.maximum(np.linalg.norm(mid, axis=1, keepdims=True), 1e-9)
        sm = (en * pn).sum(1) > math.cos(math.radians(sharp)); loop = []; per = 0
        for i in range(n):
            j = (i + 1) % n; loop += [(i, mid[i] if sm[i] else en[i], per), (j, mid[j] if sm[j] else en[i], per + l[i, 0])]; per += l[i, 0]
        V = []; N = []; U = []; run = 0; m = len(W); rings = []
        for i, p in enumerate(W):
            t0 = (p - W[i - 1]).normalized() if (i or closed) else None; t1 = (W[(i + 1) % m] - p).normalized() if (i < m - 1 or closed) else None
            t = (t0 + t1).normalized() if t0 and t1 else (t0 or t1); side = Vector((t.y, -t.x, 0)).normalized()
            w = 1 / max(.4, side.dot(Vector((t1.y, -t1.x, 0)).normalized())) if t1 and t0 else 1
            run += (p - W[i - 1]).length if i else 0
            rings.append((p, side))
            for q, nn, a in loop:
                V.append(tuple(p + side * pr[q, 0] * w + Vector((0, 0, pr[q, 1])))); N.append(tuple(side * nn[0] + Vector((0, 0, nn[1])))); U.append((run * k, a * k))
        L = len(loop); Q = []
        for i in range(m if closed else m - 1):
            a, b = i * L, ((i + 1) % m) * L
            Q += [(a + j, b + j, b + j + 1, a + j + 1) for j in range(0, L, 2)]
        if caps and not closed:
            tri = tessellate_polygon([[Vector((*p, 0)) for p in pr]])
            for idx, sg in ((0, -1), (m - 1, 1)):
                p, side = rings[idx]; s = len(V); nn = Vector((-side.y, side.x, 0)) * sg
                for q in pr:
                    V.append(tuple(p + side * q[0] + Vector((0, 0, q[1])))); N.append(tuple(nn)); U.append((q[0] * k, q[1] * k))
                for t in tri:
                    a, b, c_ = (Vector(V[s + i]) for i in t)
                    Q.append(tuple(s + i for i in (t if (b - a).cross(c_ - a).dot(nn) > 0 else t[::-1])))
        self.add(V, N, self._uvfix(mat, np.array(U), led), Q, mat, c)

    def quad(self, w, h, x=0, y=0, z=0, axis='-y', mat='art', uv=(0, 0, 1, 1), c='#ffffff', spin=0):
        """Flat picture with its middle at (x, y, z), looking along the axis."""
        F = frame(axis); t = math.radians(spin); cs, sn = math.cos(t), math.sin(t)
        V = np.array([(a * cs - b * sn, a * sn + b * cs, 0) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))])
        u0, v0, u1, v1 = uv
        self.add(V @ F.T + np.array((x, y, z)), np.tile(F[:, 2], (4, 1)), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], [(0, 1, 2, 3)], mat, c)

    def surf(self, fn, nu, nv, mat, c='#ffffff', uvk=(1, 1), flip=False):
        """Any surface: fn(u, v) gives a point, u and v run from 0 to 1."""
        G = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float)
        nn = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-12)
        U = [(i / nu * uvk[0], j / nv * uvk[1]) for j in range(nv + 1) for i in range(nu + 1)]
        Q = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        if flip:
            Q = [q[::-1] for q in Q]; nn = -nn
        self.add(G.reshape(-1, 3), nn.reshape(-1, 3), U, Q, mat, c)

    def pillow(self, w, d, h, x=0, y=0, z=0, rot=(0, 0, 0), mat='fabric', c='#ffb057', n=10, e=.42):
        """Scatter cushion: thick in the middle, pinched at the corners; (x, y, z) is its middle, h its thickness."""
        def half(sg):
            def f(u, v):
                a, b = u * 2 - 1, v * 2 - 1
                t = max(0, (1 - a ** 4) * (1 - b ** 4)) ** e
                return (a * w / 2 * (1 - .07 * (1 - b * b) * abs(a) ** 3), b * d / 2 * (1 - .07 * (1 - a * a) * abs(b) ** 3), sg * h / 2 * t)
            return f
        with self.at(x, y, z, *rot):
            k = (w / .22, d / .22)
            self.surf(half(1), n, n, mat, c, k); self.surf(half(-1), n, n, mat, c, k, flip=True)

    # ready-made details ------------------------------------------------------------------------------------------
    def screw(self, x, y, z, axis='-y', r=.0035, c='#b9bec8'):
        self.cyl(r, .0015, x, y, z, axis, 'chrome', c, .0006, 8)

    def led(self, x, y, z, axis='-y', r=.003, colour='green', square=False, h=.0015, n=8):
        if square:
            F = frame(axis)
            V = np.array([(a * r, b * r * .6, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            self.add(V @ F.T + np.array((x, y, z)), np.tile(F[:, 2], (4, 1)), self._uvfix('Led', np.zeros((4, 2)), colour), [(0, 1, 2, 3)], 'Led', '#ffffff')
        else:
            self.cyl(r, h, x, y, z, axis, 'Led', b=h * .4, n=n, led=colour)

    def knob(self, x, y, z, axis='-y', r=.01, h=.014, c='#22242c', cap=None, n=14, turn=0, skirt=True):
        """Pot knob with a skirt, a coloured cap and a pointer line."""
        mat = 'dark' if max(lin(c)) < .11 else 'plastic'
        p = [(r * 1.18, 0), (r * 1.18, h * .16, 1), (r, h * .22)] if skirt else [(r, 0)]
        self.lathe(p + [(r * .9, h * .9, 1), (r * .78, h)] + ([] if cap else [(0, h)]), x, y, z, axis, mat, c, n)
        with self.face(x, y, z, axis), self.at(rz=-turn):
            if cap:
                self.lathe([(r * .78, h), (0, h)], mat='satin', c=cap, n=n)
            self.quad(r * .16, r * .5, 0, r * .5, h + .0004, 'z', 'satin', c='#f4f5fb' if not cap or max(lin(cap)) < .5 else '#1a1d2c')

    def plug(self, x, y, z, axis='-y', kind='xlr', c='#c6ccd6'):
        """Panel socket: xlr, jack, rj45, bnc or iec."""
        with self.face(x, y, z, axis):
            if kind == 'xlr':
                self.lathe([(.0125, 0), (.0125, .0025, 1), (.0115, .0035), (.0092, .0035)], mat='metal', c=c, n=14)
                self.lathe([(.0092, .0008), (0, .0008)], mat='dark', c='#08090d', n=14)
                for a in (90, 210, 330):
                    t = math.radians(a); self.cyl(.0011, .003, math.cos(t) * .0045, math.sin(t) * .0045, 0, 'z', 'chrome', '#e8c979', 0, 6)
            elif kind == 'jack':
                self.lathe([(.0075, 0), (.0075, .004, 1), (.0062, .0048), (.0036, .0048)], mat='metal', c=c, n=12)
                self.lathe([(.0037, .0046), (0, .0046)], mat='dark', c='#030407', n=10)
            elif kind == 'bnc':
                self.lathe([(.008, 0), (.008, .004), (.0055, .004), (.0055, .013, 1), (.005, .0135), (.0036, .0135)], mat='metal', c=c, n=12)
                self.lathe([(.0037, .013), (0, .013)], mat='dark', c='#e8e2cf', n=10)
            elif kind == 'rj45':
                self.box(.0155, .0135, .002, 0, 0, 0, 'metal', c, 0); self.box(.0125, .010, .0008, 0, -.0005, .002, 'dark', '#05060a', 0, skip='-z')
            elif kind == 'iec':
                self.box(.05, .03, .004, 0, 0, 0, 'dark', '#14161e', .002); self.box(.03, .02, .001, 0, 0, .004, 'dark', '#05060a', 0, skip='-z')
                for q in (-.008, 0, .008):
                    self.box(.0018, .006, .004, q, 0 if q else .004, .005, 'chrome', '#d8dbe2', 0)

    @contextmanager
    def face(self, x, y, z, axis='-y'):
        """Work on a side as if it were a table: x right, y up along it, z outwards."""
        old = self.M; k = np.eye(4); k[:3, :3] = frame(axis); k[:3, 3] = (x, y, z); self.M = old @ k; yield self; self.M = old

    def vents(self, w, h, x, y, z, n, axis='-y', c='#0a0c12', vertical=False, t=.5, depth=.004, rib='#2a2e3b'):
        """A field of slots: dark grooves between raised ribs."""
        with self.face(x, y, z, axis):
            self.box(w, h, .0006, 0, 0, 0, 'dark', c, 0, skip='-z')
            for i in range(n):
                p = (i + .5) / n - .5; q = dict(mat='dark' if max(lin(rib)) < .11 else 'plastic', c=rib, b=.0008, skip='-z')
                if vertical:
                    self.box(w / n * t, h, depth, p * w, 0, 0, **q)
                else:
                    self.box(w, h / n * t, depth, 0, p * h, 0, **q)

    def fan(self, r, x, y, z, axis='-y', blades=7, c='#1a1d26', guard=True, name=None, guard_c='#aab0bc'):
        """Fan behind a wire guard. With a name the rotor is a node of its own."""
        def rotor():
            with self.face(x, y, z, axis):
                self.cyl(r * .32, .012, mat='dark', c=c, n=16)
                for k in range(blades):
                    def f(u, v):
                        q = r * (.3 + .64 * u); a = (v - .5) * .62 + u * .25
                        return (math.cos(a) * q, math.sin(a) * q, .006 - (v - .5) * .014)
                    with self.at(rz=360 * k / blades):
                        self.surf(f, 4, 3, 'paper', c)
        if name:
            with self.node(name, x, y, z):
                rotor()
        else:
            rotor()
        if guard:
            with self.face(x, y, z, axis):
                for k in (.34, .56, .78, .99):
                    self.ring(r * k, .0013, 0, 0, .016, 'z', 'chrome', guard_c, 28, 4)
                for a in (45, 135, 225, 315):
                    t = math.radians(a); p = Vector((math.cos(t) * r, math.sin(t) * r, 0)); o = Vector((0, 0, .016))
                    self.bar(o + p * .34, o + p * 1.02, .0013, 'chrome', guard_c, 4)

    def cable(self, pts, r=.0035, c='#15171f', n=6, soft=5, mat='rubber'):
        if mat == 'rubber' and max(tex.rgb(c)) > .45:
            mat = 'satin'
        self.tube(pts, r, mat, c, n, soft, caps=False)

    def coil(self, x, y, z, R=.05, r=.0035, turns=4, c='#15171f', mat='rubber'):
        """A loose coil of cable lying flat."""
        P = []
        for i in range(int(turns * 14) + 1):
            t = i / 14 * 2 * math.pi; q = R * (1 + .07 * math.sin(i * 1.7))
            P.append((x + math.cos(t) * q, y + math.sin(t) * q * .92, z + r + i / 14 * r * 1.1))
        self.tube(P, r, mat, c, 6)

    def mug(self, x, y, z, c='#f4f5fb', turn=0, k=1.0, drink='#3a2012'):
        with self.at(x, y, z, rz=turn, s=k):
            self.lathe([(0, 0), (.032, 0), (.036, .004), (.038, .092, 1), (.0365, .094, 1), (.035, .092), (.033, .006)], mat='gloss', c=c, n=20)
            self.lathe([(.034, .078), (0, .078)], mat='gloss', c=drink, n=16)
            self.tube([(.036, 0, .078), (.056, 0, .076), (.064, 0, .052), (.056, 0, .026), (.036, 0, .02)], .0048, 'gloss', c, 7, 4)

    def paper(self, w, d, x, y, z, rz=0, c='#fbfaf5', lines=6, seed=1):
        with self.at(x, y, z, rz=rz):
            self.box(w, d, .0012, 0, 0, 0, 'paper', c, 0, skip='-z')
            r = random.Random(seed)
            for i in range(lines):
                l = w * (.35 + .4 * r.random()); self.quad(l, d * .022, -w * .4 + l / 2, d * (.36 - .72 * i / max(1, lines - 1)), .0016, 'z', 'paper', c='#8f97b5' if i else '#4da3ff')

    def note(self, x, y, z, axis='z', c='#ffe27a', s=.045, spin=5):
        """Sticky note whose lower edge curls up."""
        with self.face(x, y, z, axis), self.at(rz=spin):
            self.surf(lambda u, v: ((u - .5) * s, (v - .5) * s, .0008 + .010 * max(0, .5 - v) ** 2 * 4), 2, 5, 'paper', c)
            for i in range(3):
                self.quad(s * (.6 - .13 * i), s * .035, -s * .05 * i, s * (.3 - .17 * i), .0014, 'z', 'paper', c='#6a5a2a')

    def chair(self, c='#4da3ff', frame_c='#1b1e28', lift=.47, arms=True):
        """Office chair on castors, at the origin, its back towards +Y."""
        for i in range(5):
            a = math.radians(90 + 72 * i); p = (math.cos(a) * .27, math.sin(a) * .27)
            self.tube([(0, 0, .105), (p[0] * .5, p[1] * .5, .1), (p[0], p[1], .075)], [.022, .019, .013], 'dark', frame_c, 8, flat=.7)
            with self.at(p[0], p[1], 0, rz=math.degrees(a) + 35 * (i % 3 - 1)):
                for q in (-.014, .014):
                    self.cyl(.026, .016, 0, q - .008, .026, 'y', 'dark', '#0b0c12', .004, 12, bottom=True)
                self.box(.03, .036, .014, 0, 0, .046, 'dark', frame_c, .005)
        self.cyl(.032, .1, z=.08, mat='dark', c=frame_c, n=14); self.cyl(.017, lift - .24, z=.17, mat='chrome', c='#c6cbd6', n=14)
        self.box(.2, .17, .035, 0, .01, lift - .085, 'dark', frame_c, .008)
        self.tube([(.09, .0, lift - .07), (.2, .0, lift - .075), (.235, .0, lift - .07)], [.005, .005, .009], 'dark', frame_c, 6)
        self.box(.47, .46, .035, 0, 0, lift - .05, 'dark', frame_c, .014, 1)
        self.box(.49, .48, .075, 0, -.005, lift - .025, 'fabric', c, .034, 2, puff=.012, div=4)
        self.tube([(0, .1, lift - .07), (0, .25, lift - .05), (0, .285, lift + .1), (0, .265, lift + .36)], [.02, .022, .02, .014], 'dark', frame_c, 8, 4, flat=1.8)

        def back(s):
            def f(u, v):
                a = u * 2 - 1; w = .225 * (1 - .16 * v ** 3); e = (1 - abs(a) ** 4) * (1 - abs(2 * v - 1) ** 6)
                return (a * w, .245 - .03 * a * a - .04 * math.sin(v * 3.1) + s * .032 * max(0, e) ** .4 + v * .04, lift + .1 + v * .52)
            return f
        self.surf(back(-1), 10, 12, 'fabric', c, (2, 2.3)); self.surf(back(1), 10, 12, 'dark', frame_c, (2, 2.3), flip=True)
        if arms:
            for s in (-1, 1):
                self.tube([(s * .2, .03, lift - .035), (s * .275, .03, lift - .03), (s * .285, .03, lift + .05), (s * .285, .03, lift + .17)], .014, 'dark', frame_c, 8, 3, flat=1.5)
                self.box(.065, .25, .026, s * .285, 0, lift + .17, 'rubber', '#14161e', .012, 1)

    def monitor(self, w, h, uv, tilt=0, back='#1a1c26', bezel=.007, t=.022):
        """Flat display with its middle at the origin, looking at -Y."""
        with self.at(rx=-tilt):
            self.box(w, t * .5, h, 0, 0, -h / 2, 'dark', '#101219', .003)
            self.box(w * .82, t, h * .72, 0, t * .6, -h * .38, 'dark', back, .01, 1)
            self.quad(w - bezel * 2, h - bezel * 2.9, 0, -t * .25 - .0006, bezel * .45, '-y', 'Screen', uv)
            self.led(w / 2 - .018, -t * .25, -h / 2 + bezel * .8, r=.0016, colour='white', square=True)
            self.vents(w * .4, h * .1, 0, t * 1.1, h * .18, 9, 'y', vertical=True)

    # to Blender and out --------------------------------------------------------------------------------------------
    def build(self):
        mats = {}; objs = []
        for name, d in self.nodes.items():
            me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(d['v']).tolist(), [], d['f'])
            for q in d['mats']:
                mats[q] = mats.get(q) or material(q, self.look); me.materials.append(mats[q])
            me.polygons.foreach_set('material_index', d['m'])
            me.polygons.foreach_set('use_smooth', [True] * len(d['f']))
            li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
            me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(d['uv'])[li].astype(np.float32).ravel())
            col = np.concatenate(d['c']); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
            ca.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel()); me.color_attributes.active_color = ca
            me.normals_split_custom_set_from_vertices(np.concatenate(d['n']).tolist())
            ob = bpy.data.objects.new(name, me); ob.location = self.origin[name]; bpy.context.scene.collection.objects.link(ob); objs.append(ob)
        for name, p, rz in self.places:
            e = bpy.data.objects.new(name, None); e.empty_display_size = .08; e.location = p; e.rotation_euler = (0, 0, math.radians(rz))
            bpy.context.scene.collection.objects.link(e); objs.append(e)
        return objs

    def tris(self):
        return sum(len(f) - 2 for d in self.nodes.values() for f in d['f'])

    def export(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_image_format='AUTO', export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                                  export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_yup=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def region(x, y, w, h, W, H):
    """A rectangle of a canvas (pixels, y down) as (u0, v0, u1, v1)."""
    return (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)
