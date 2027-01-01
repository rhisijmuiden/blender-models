"""Mesh writer for the surroundings. Everything is given in the game's own axes: x right, y up, z towards the street.

One Build collects faces by material and writes one .glb. Texture coordinates are in metres, so bricks keep their size.
Window panes carry a random number in their vertex colour: the game uses it to light some of them at night.
"""
import bpy, math, os, random
from common import export, reset

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
OUT = os.path.join(ROOT, 'game/assets/models/outdoor'); os.makedirs(OUT, exist_ok=True)
COLORS = {  # only for a preview in Blender; the game puts its own materials on these names
    'brick': (.62, .3, .22), 'brick2': (.45, .26, .2), 'trim': (.93, .91, .86), 'frame': (.12, .25, .2), 'win': (.1, .14, .18), 'rooftile': (.6, .28, .18),
    'roofdark': (.2, .2, .22), 'stone': (.66, .63, .57), 'door': (.16, .25, .32), 'awning': (.8, .3, .25), 'metal': (.6, .62, .64), 'darkmetal': (.13, .14, .16),
    'corrugated': (.55, .62, .66), 'boards': (.6, .5, .4), 'concrete': (.6, .6, .58), 'hull': (.1, .25, .45), 'hullred': (.5, .12, .1), 'deck': (.5, .36, .22),
    'white': (.95, .95, .93), 'paint': (.9, .6, .15), 'rubber': (.04, .04, .04), 'rope': (.75, .6, .35), 'net': (.1, .4, .35), 'lampglass': (1, .9, .7),
    'orange': (.95, .4, .1), 'redpaint': (.75, .14, .12), 'hedge': (.2, .4, .16), 'soil': (.25, .17, .11), 'chrome': (.8, .8, .82), 'leather': (.3, .17, .1), 'glow_red': (1, .1, .05),
}


class Build:
    def __init__(self, seed=1):
        self.v, self.f, self.m, self.uv, self.col, self.sm = [], [], [], [], [], []
        self.r = random.Random(seed)

    def face(self, pts, mat, uv=None, smooth=False, col=None):
        """Points go round anticlockwise seen from outside."""
        i = len(self.v); self.v += [tuple(p) for p in pts]; self.f.append(tuple(range(i, i + len(pts))))
        if uv is None:
            ax, ay, az = (pts[1][k] - pts[0][k] for k in range(3)); bx, by, bz = (pts[-1][k] - pts[0][k] for k in range(3))
            n = (abs(ay * bz - az * by), abs(az * bx - ax * bz), abs(ax * by - ay * bx)); k = n.index(max(n))
            if k == 1: uv = [(p[0], p[2]) for p in pts]
            elif k == 0: uv = [(p[2], p[1]) for p in pts]
            else: uv = [(p[0], p[1]) for p in pts]
        self.m.append(mat); self.uv.append(uv); self.sm.append(smooth); self.col.append(col or (1, 1, 1))

    def box(self, x0, y0, z0, x1, y1, z1, mat, skip=''):
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if z0 > z1: z0, z1 = z1, z0
        q = {'f': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'b': [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
             'r': [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], 'l': [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             't': [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 'd': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for k, p in q.items():
            if k not in skip: self.face(p, mat)

    def prism(self, pts, z0, z1, mat, side=None, back=True):
        """A flat shape in the x/y plane (anticlockwise seen from the street) with thickness."""
        self.face([(x, y, z1) for x, y in pts], mat)
        if back: self.face([(x, y, z0) for x, y in reversed(pts)], mat)
        n = len(pts)
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            self.face([(ax, ay, z1), (ax, ay, z0), (bx, by, z0), (bx, by, z1)], side or mat)

    def tube(self, path, r, mat, seg=8, r2=None, caps=True):
        """A round bar through points; r2 is the radius at the end."""
        rings = []; n = len(path)
        for i, p in enumerate(path):
            a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
            d = [b[k] - a[k] for k in range(3)]; l = math.sqrt(sum(c * c for c in d)) or 1; d = [c / l for c in d]
            h = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)
            s = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]); l = math.sqrt(sum(c * c for c in s)); s = [c / l for c in s]
            t = (d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0])
            rr = r if r2 is None else r + (r2 - r) * i / max(1, n - 1)
            rings.append([tuple(p[k] + (s[k] * math.cos(w) + t[k] * math.sin(w)) * rr for k in range(3)) for w in (2 * math.pi * j / seg for j in range(seg))])
        for a, b in zip(rings, rings[1:]):
            for j in range(seg): k = (j + 1) % seg; self.face([a[j], a[k], b[k], b[j]], mat, smooth=True)
        if caps: self.face(list(reversed(rings[0])), mat); self.face(rings[-1], mat)

    def cyl(self, x, y, z, r, h, mat, seg=16, r2=None):
        self.tube([(x, y, z), (x, y + h, z)], r, mat, seg, r2)

    def ring(self, c, R, r, mat, axis='x', seg=24):
        """A tyre, lifebuoy or hoop."""
        rows = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; row = []
            for j in range(6):
                b = 2 * math.pi * j / 6; q = R + r * math.cos(b); w = r * math.sin(b)
                p = (w, q * math.sin(a), q * math.cos(a)) if axis == 'x' else (q * math.cos(a), q * math.sin(a), w) if axis == 'z' else (q * math.sin(a), w, q * math.cos(a))
                row.append(tuple(c[k] + p[k] for k in range(3)))
            rows.append(row)
        for i in range(seg):
            a, b = rows[i], rows[(i + 1) % seg]
            for j in range(6): k = (j + 1) % 6; self.face([a[j], b[j], b[k], a[k]], mat, smooth=True)

    def wall(self, x0, x1, y0, y1, z, mat, holes=(), depth=.12, front=True):
        """A wall facing the street (or the back) at z, with real openings (x0, y0, x1, y1) and their reveals."""
        xs = sorted({x0, x1, *[h[0] for h in holes], *[h[2] for h in holes]}); ys = sorted({y0, y1, *[h[1] for h in holes], *[h[3] for h in holes]})
        s = 1 if front else -1
        def q(a, b, c, d, m): self.face([a, b, c, d] if front else [b, a, d, c], m)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                if any(h[0] - 1e-6 <= a and b <= h[2] + 1e-6 and h[1] - 1e-6 <= c and d <= h[3] + 1e-6 for h in holes): continue
                q((a, c, z), (b, c, z), (b, d, z), (a, d, z), mat)
        for a, c, b, d in holes:
            i = z - s * depth
            q((a, c, z), (a, c, i), (b, c, i), (b, c, z), 'stone') if False else None
            self.face([(a, c, z), (b, c, z), (b, c, i), (a, c, i)][::s], 'stone'); self.face([(a, d, i), (b, d, i), (b, d, z), (a, d, z)][::s], mat)
            self.face([(a, c, i), (a, d, i), (a, d, z), (a, c, z)][::-s], mat); self.face([(b, c, z), (b, d, z), (b, d, i), (b, c, i)][::-s], mat)

    def window(self, x0, y0, x1, y1, z, cols=2, rows=1, front=True, frame='trim', t=.07, sill=True, top=None, curtain=True):
        """Frame, bars and glass just behind the wall face; top = height of a separate upper light."""
        s = 1 if front else -1; zi = z - s * .11
        def bar(a, c, b, d, dz=.05): self.box(a, c, zi - s * .03, b, d, zi + s * dz, frame)
        bar(x0, y0, x0 + t, y1); bar(x1 - t, y0, x1, y1); bar(x0 + t, y0, x1 - t, y0 + t); bar(x0 + t, y1 - t, x1 - t, y1)
        w = x1 - x0
        for i in range(1, cols): c = x0 + w * i / cols; bar(c - .025, y0 + t, c + .025, y1 - t, .035)
        for i in range(1, rows): c = y0 + (y1 - y0) * i / rows; bar(x0 + t, c - .02, x1 - t, c + .02, .035)
        if top: bar(x0 + t, y1 - top - .03, x1 - t, y1 - top + .03, .045)
        p = [(x0 + t, y0 + t, zi), (x1 - t, y0 + t, zi), (x1 - t, y1 - t, zi), (x0 + t, y1 - t, zi)]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        c = (self.r.random(), self.r.random(), 1 if curtain else 0)
        self.face(p if front else [p[1], p[0], p[3], p[2]], 'win', uv, col=c)
        if sill: self.box(x0 - .05, y0 - .07, z - s * .1, x1 + .05, y0, z + s * .06, 'stone')

    def save(self, name):
        reset(); mats = sorted(set(self.m)); me = bpy.data.meshes.new(name)
        me.from_pydata([(x, -z, y) for x, y, z in self.v], [], self.f)
        for n in mats:
            k = bpy.data.materials.new(n); k.use_nodes = True; c = COLORS.get(n, (.5, .5, .5)); k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); me.materials.append(k)
        uv = me.uv_layers.new(name='UVMap'); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); li = 0
        for i, p in enumerate(me.polygons):
            p.material_index = mats.index(self.m[i]); p.use_smooth = self.sm[i]
            for j in range(len(self.f[i])): uv.data[li].uv = self.uv[i][j]; col.data[li].color = (*self.col[i], 1); li += 1
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); smooth = [v for v in bm.verts if all(f.smooth for f in v.link_faces)]
        bmesh.ops.remove_doubles(bm, verts=smooth, dist=1e-4); bm.to_mesh(me); bm.free()
        me.color_attributes.active_color = me.color_attributes[0]
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        export(os.path.join(OUT, name + '.glb'), [ob]); print('model', name, len(self.f), 'faces')
