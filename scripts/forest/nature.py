"""Trees, rocks and what lies between them in the forest, for world/nature/.

python nature.py <folder>       makes nature.glb and bark.png. The pictures on the cards come from foliage.py.
Every object is one mesh with its origin on the ground. What the game reads from the colour of a point:
  needles, leaves   r = 0 at the heart of the tree and 1 outside, g = height of 0..1, b = along the branch, or chance per card
  bark, wood        r = 1 on a cut, g = how much light gets there, b = 1 where moss likes to grow
  plant             the colour itself, a = how far it moves in the wind
"""
import math
import random
import sys

import bpy
import bmesh                          # comes with bpy, so after it
import numpy as np
from mathutils import Matrix, Vector, kdtree, noise
from PIL import Image

V = Vector
UP = V((0, 0, 1))
# corner and size of the pictures on the two sheets, from the top left
CELLS = {"a": (0, 0), "b": (.5, 0), "c": (0, .5), "d": (.5, .5)}


class Heap:
    """Indexed faces with everything that a point has."""

    def __init__(self):
        self.v, self.f, self.uv, self.c, self.n, self.m, self.mats = [], [], [], [], [], [], []

    def add(self, mat, rows, faces):
        """rows: (point, uv, colour, normal)"""
        o = len(self.v)
        if mat not in self.mats:
            self.mats.append(mat)
        for p, uv, c, n in rows:
            self.v.append(tuple(p)), self.uv.append(uv), self.c.append(c if len(c) == 4 else (*c, 1)), self.n.append(tuple(n.normalized()))
        for f in faces:
            p = [V(rows[i][0]) for i in f]
            face, lit = (p[1] - p[0]).cross(p[2] - p[0]), sum((V(rows[i][3]) for i in f), V())
            self.f.append([o + i for i in (f if face.dot(lit) >= 0 else reversed(f))])      # the front is where the light comes from
            self.m.append(self.mats.index(mat))

    def make(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        loops = np.zeros(len(me.loops), "i")
        me.loops.foreach_get("vertex_index", loops)
        me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(self.uv, "f")[loops].ravel())
        me.color_attributes.new("Colour", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.array(self.c, "f").ravel())
        for m in self.mats:
            me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set("material_index", self.m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.update()
        me.normals_split_custom_set_from_vertices(self.n)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        print("%-12s %5d points %5d triangles" % (name, len(self.v), sum(len(f) - 2 for f in self.f)))
        return o


def picture(cell, u, v):
    """Place on a sheet; v runs from the foot of the twig to its tip."""
    x, y = CELLS[cell]
    return (x + .5 * min(.996, max(.004, u)), 1 - y - .5 + .5 * min(.996, max(.004, v)))


# ---------------------------------------------------------------- stems

def stem(h, way, radius, tall, rings, sides, mat="bark", flare=.5, roots=0, foot=.9, wrap=2, seed=0.0, dark=.55):
    """A round stem along way(f). `roots`: ridges that run out into the ground."""
    rows, faces = [], []
    for r in range(rings + 1):
        f = (r / rings) ** 1.35
        c = way(f)
        d = (way(min(1, f + .01)) - way(max(0, f - .01))).normalized()
        a = d.cross(V((0, 1, 0))).normalized()
        b = d.cross(a)
        down = math.exp(-f * tall / foot)
        for s in range(sides + 1):
            t = s * math.tau / sides
            wide = radius(f) * (1 + flare * down)
            if roots:
                wide *= 1 + .55 * down * max(0, math.cos(t * roots + seed)) ** 1.5 + .07 * noise.noise(V((math.cos(t) * 2, math.sin(t) * 2, f * tall * 1.3 + seed)))
            out = a * math.cos(t) + b * math.sin(t)
            light = min(1, dark + f * tall * .12)
            rows.append((c + out * wide, (s / sides * wrap, f * tall / 1.6), (0, light, down), out + UP * .35 * flare * down))
    for r in range(rings):
        for s in range(sides):
            i = r * (sides + 1) + s
            faces.append((i, i + sides + 1, i + sides + 2, i + 1))
    h.add(mat, rows, faces)


def limb(h, points, thick, thin, sides=3, mat="bark", light=.7):
    rows, faces = [], []
    n = len(points) - 1
    for i, p in enumerate(points):
        d = (points[min(i + 1, n)] - points[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        for k in range(sides + 1):
            t = k * math.tau / sides
            out = a * math.cos(t) + b * math.sin(t)
            rows.append((p + out * (thick + (thin - thick) * i / n), (k / sides * .5, (p - points[0]).length / 1.2), (0, light, 0), out))
    w = sides + 1
    h.add(mat, rows, [(i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k) for i in range(n) for k in range(sides)])


# ---------------------------------------------------------------- trees

def branch(h, q, root, a, long, slope, sag, up, tall, cell, rows_n, wide=1.0, droop=.30, roll=0.0):
    """A twig from the sheet, folded like a roof and bent down by its own weight."""
    d = V((math.cos(a), math.sin(a), 0))
    s = V((-d.y, d.x, 0))
    rows, faces = [], []
    for k in range(rows_n + 1):
        f = k / rows_n
        c = root + d * long * f + UP * (slope * long * f - sag * long * f * f + .10 * long * f ** 4)
        for e in (-1, 0, 1):
            p = c + s * (e * long * .5 * wide) + UP * (-abs(e) * long * droop * (.35 + .65 * math.sin(math.pi * min(1, f * .9 + .1))) * .5 + e * roll * long * .5)
            p.z = max(p.z, .05)
            depth = min(1, max(0, math.hypot(p.x, p.y) / (tall * .17) * .8 + .22 * abs(e) + up * .30 - .05))
            out = V((p.x, p.y, 0)) * .55 + UP * (.85 + .25 * slope) + s * e * .42
            rows.append((p, picture(cell, .5 + .5 * e, f), (depth, min(1, max(0, p.z / tall)), f), out))
    for k in range(rows_n):
        for e in range(2):
            i = k * 3 + e
            faces.append((i, i + 1, i + 4, i + 3))
    h.add("needles", rows, faces)


def curtain(h, root, a, long, slope, sag, tall, cell, deep):
    """Twigs that hang down from a branch, seen from the side."""
    d = V((math.cos(a), math.sin(a), 0))
    rows = []
    for k in range(3):
        f = .22 + .70 * k / 2
        c = root + d * long * f + UP * (slope * long * f - sag * long * f * f)
        for e in (0, 1):
            p = c - UP * deep * e * (1.1 - .5 * f)
            p.z = max(p.z, .03)
            rows.append((p, picture(cell, .5 + .40 * e, .1 + .85 * (k / 2)), (min(1, .30 + .45 * f - .12 * e), max(0, p.z / tall), f), V((d.x, d.y, .35))))
    h.add("needles", rows, [(0, 1, 3, 2), (2, 3, 5, 4)])


def spruce(name, seed, tall, wide, low, per, gaps):
    """Whorls of branches that hang below and rise above."""
    h, q = Heap(), random.Random(seed)
    lean = V((q.uniform(-.12, .12), q.uniform(-.12, .12), 0))
    way = lambda f: UP * f * tall + lean * math.sin(f * 2.6)
    stem(h, way, lambda f: .012 * tall * (1 - f) ** .9 + .012, tall, 8, 8, roots=4, flare=.35, seed=seed)
    z = low * tall
    while z < tall * .955:
        up = z / tall
        long = (wide * (1 - up) ** .82 + .22) * q.uniform(.88, 1.08) * min(1, .72 + (up - low) * 3)
        count = per if up < .72 else 5 if up < .9 else 4
        turn = q.uniform(0, math.tau)
        for b in range(count):
            if q.random() < gaps and up < .8:
                continue
            a = turn + b * math.tau / count + q.uniform(-.22, .22)
            l = long * q.uniform(.74, 1.14)
            slope = -.34 + 1.15 * up ** 1.5 + q.uniform(-.07, .07)
            sag = .26 * (1 - up)
            root = way(up) + UP * q.uniform(-.16, .16)
            branch(h, q, root, a, l, slope, sag, up, tall, "ab"[q.random() < .4], 3 if up < .55 else 2, 1.02, .40 - .22 * up, q.uniform(-.12, .12))
            if up < .62 and b % 2 == 0:
                curtain(h, root, a + .05, l, slope, sag, tall, "b", .30 * l)
        z += .50 * (1 - up) + .25
    top = way(.93)
    for a in (0, math.pi / 2):
        s = V((math.cos(a), math.sin(a), 0)) * tall * .030
        rows = [(top + s * x + UP * tall * .078 * y, picture("a", .5 + .5 * x, .30 + .69 * y), (.95, .97, .2), V((s.y, -s.x, .2))) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        h.add("needles", rows, [(0, 1, 2, 3)])
    return h.make(name)


def card(h, mat, cell, foot, way, face, long, wide, heart, size, tall, chance, bent=.18, rows_n=2):
    """One twig with leaves, lit as a part of the whole crown."""
    side = way.cross(face).normalized()
    rows = []
    for k in range(rows_n + 1):
        f = k / rows_n
        for e in (-1, 1):
            p = foot + way * long * f + side * e * long * .5 * wide - UP * bent * long * f * f
            out = V(((p.x - heart.x) / size.x, (p.y - heart.y) / size.y, (p.z - heart.z) / size.z))
            rows.append((p, picture(cell, .5 + .5 * e, f), (min(1, max(0, out.length * .80 + .08)), min(1, max(0, p.z / tall)), chance), out.normalized() + UP * .40 + face * .18))
    h.add(mat, rows, [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(rows_n)])


def birch(name, seed, tall, limbs, cards, lean):
    """A white stem with thin limbs that rise, and twigs that hang."""
    h, q = Heap(), random.Random(seed)
    bow = V((q.uniform(-1, 1), q.uniform(-1, 1), 0)).normalized() * lean
    way = lambda f: UP * f * tall * .95 + bow * (f * f + .12 * math.sin(f * 7))
    stem(h, way, lambda f: .0115 * tall * (1 - f) ** .8 + .010, tall, 9, 8, "birch", roots=5, flare=.30, foot=.5, seed=seed, dark=.75)
    heart, size = way(.62), V((tall * .19, tall * .19, tall * .38))
    ends = []
    for i in range(limbs):
        f = .24 + .66 * (i + q.random() * .7) / limbs
        a = i * 2.4 + q.uniform(-.4, .4)
        d = V((math.cos(a), math.sin(a), 0))
        long = tall * (.055 + .17 * math.sin(math.pi * min(1, (1 - f) * 1.15 + .08))) * q.uniform(.8, 1.15)
        points = [way(f) + d * long * t + UP * long * (1.15 * t - .55 * t * t) for t in (0, .35, .7, 1)]
        limb(h, points, .0042 * tall * (1.15 - f), .006, 4, "birch", .9)
        ends.append((points, long, d))
    for i in range(cards):
        points, long, d = ends[i % limbs] if i < cards * .86 else ([way(t) for t in (.80, .87, .93, 1)], tall * .05, V((math.cos(i * 2.4), math.sin(i * 2.4), 0)))
        t = .25 + .75 * ((i // limbs + q.random()) / (cards / limbs))
        g = min(2.999, max(0, t * 3))
        foot = points[int(g)].lerp(points[int(g) + 1], g - int(g))
        foot += V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(-.25, .8))) * tall * .030
        a = q.uniform(0, math.tau)
        way2 = (d * .55 + V((math.cos(a), math.sin(a), 0)) * .9 + UP * q.uniform(-.55, .55)).normalized()
        face = (UP * .7 + V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, .5)))).normalized()
        l = q.uniform(.095, .150) * tall
        card(h, "leaves", "ab"[q.random() < .55], foot - way2 * l * .12, way2, face, l, .98, heart, size, tall, q.random(), .30)
    return h.make(name)


def pine(name, seed, tall, limbs):
    """A bare stem that turns orange higher up, with a loose crown."""
    h, q = Heap(), random.Random(seed)
    bow = V((q.uniform(-1, 1), q.uniform(-1, 1), 0)) * .5
    way = lambda f: UP * f * tall * .96 + bow * (f * f + .22 * math.sin(f * 6))
    stem(h, way, lambda f: .0165 * tall * (1 - f) ** .7 + .018, tall, 9, 9, roots=5, flare=.35, seed=seed)
    heart, size = way(.70), V((tall * .22, tall * .22, tall * .34))
    for i in range(6):                     # old stumps of branches
        f, a = q.uniform(.16, .46), q.uniform(0, math.tau)
        d = V((math.cos(a), math.sin(a), q.uniform(-.3, .25)))
        limb(h, [way(f), way(f) + d * q.uniform(.25, .95)], .022, .007, 3)
    for i in range(limbs):
        f = .46 + .52 * (i + .5 * q.random()) / limbs
        a = i * 2.4 + q.uniform(-.35, .35)
        d = V((math.cos(a), math.sin(a), 0))
        long = tall * .205 * math.sin(math.pi * min(1, (1 - f) * 1.45 + .17)) ** .7 * q.uniform(.75, 1.15)
        points = [way(f) + d * long * t + UP * long * (.15 * t + .38 * t * t * (1 if f < .8 else 1.8)) for t in (0, .4, .75, 1)]
        limb(h, points, .0052 * tall * (1.35 - f), .012, 4)
        for k in range(8 if f < .9 else 5):
            g = (.30 + .70 * k / 7) * 3
            g = min(2.999, g)
            foot = points[int(g)].lerp(points[int(g) + 1], g - int(g))
            b = a + (-1 if k % 2 else 1) * q.uniform(.1, 1.15)
            way2 = (V((math.cos(b), math.sin(b), 0)) + UP * q.uniform(.0, .55)).normalized()
            l = tall * q.uniform(.092, .130)
            for turn in (0, 1):
                face = (UP if turn == 0 else way2.cross(UP)) + V((q.gauss(0, .25), q.gauss(0, .25), 0))
                card(h, "needles", "c", foot - way2 * l * .15, way2, face.normalized(), l, 1, heart, size, tall, q.random(), .04, 1)
    return h.make(name)


def dead(name, seed, tall):
    """Grey and without bark, its top broken off."""
    h, q = Heap(), random.Random(seed)
    bow = V((.35, .2, 0))
    way = lambda f: UP * f * tall + bow * f * f
    stem(h, way, lambda f: .014 * tall * (1 - f) ** .6 + .035, tall, 7, 8, "deadwood", roots=4, flare=.4, seed=seed, dark=.8)
    for i in range(26):
        f, a = .16 + .80 * (i + q.random()) / 26, i * 2.4 + q.uniform(-.4, .4)
        d = V((math.cos(a), math.sin(a), q.uniform(-.5, .05)))
        long = tall * .13 * (1.1 - f) * q.uniform(.35, 1.25)
        root = way(f)
        limb(h, [root, root + d * long * .55, root + d * long - UP * long * .12], .020, .005, 3, "deadwood", 1)
        if i % 2:
            s = d.cross(UP).normalized()
            rows = [(root + d * long * (.3 + 1.25 * y) + (s * x) * long * .62, picture("d", .5 + .5 * x, y), (.9, min(1, root.z / tall), q.random()), UP + d) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
            h.add("needles", rows, [(0, 1, 2, 3)])
    return h.make(name)


def far_birch():
    h, q = Heap(), random.Random(8)
    heart, size = V((0, 0, 7.6)), V((2.5, 2.5, 4.6))
    for i in range(13):
        up = (i + .5) / 13
        a = i * 2.4
        out = 1.35 * math.sin(math.pi * (.14 + .78 * up))
        foot = V((math.cos(a) * out, math.sin(a) * out, 2.9 + 7.7 * up))
        way = V((math.cos(a + 1), math.sin(a + 1), .5)).normalized()
        card(h, "leaves", "a", foot - way * 1.3, way, V((q.gauss(0, 1), q.gauss(0, 1), .5)).normalized(), 2.9, 1.05, heart, size, 12, q.random(), .1, 1)
    limb(h, [V((0, 0, 0)), V((0, 0, 9.5))], .17, .05, 3, "birch", 1)
    return h.make("birch_far")


def far_pine():
    h, q = Heap(), random.Random(9)
    heart, size = V((0, 0, 10)), V((2.9, 2.9, 4.6))
    for i in range(12):
        up = (i + .5) / 12
        a = i * 2.4
        out = 2.0 * math.sin(math.pi * (.22 + .70 * up))
        foot = V((math.cos(a) * out * .4, math.sin(a) * out * .4, 6.9 + 7.0 * up))
        way = V((math.cos(a), math.sin(a), .35)).normalized()
        card(h, "needles", "c", foot, way, V((q.gauss(0, .7), q.gauss(0, .7), .8)).normalized(), 3.1, 1.15, heart, size, 15, q.random(), .1, 1)
    limb(h, [V((0, 0, 0)), V((0, 0, 14))], .22, .07, 3)
    return h.make("pine_far")


def far_dead():
    h = Heap()
    for a in (0, math.pi / 2):
        s = V((math.cos(a), math.sin(a), 0))
        rows = [(s * x * 1.5 + UP * (1.5 + 8.5 * y), picture("d", .5 + .5 * x, y), (.9, y, .5), UP) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
        h.add("needles", rows, [(0, 1, 2, 3)])
    limb(h, [V((0, 0, 0)), V((.3, .2, 10.5))], .17, .05, 3, "deadwood", 1)
    return h.make("dead_far")


# ---------------------------------------------------------------- between the trees

def sapling():
    h, q = Heap(), random.Random(31)
    tall = 2.3
    way = lambda f: UP * f * tall
    limb(h, [V((0, 0, -.05)), V((0, 0, tall * .9))], .030, .008, 4)
    for w in range(8):
        up = .06 + .80 * w / 8
        for b in range(5):
            a = w * 1.1 + b * math.tau / 5 + q.uniform(-.25, .25)
            branch(h, q, way(up), a, (.78 * (1 - up) + .16) * q.uniform(.8, 1.15), .28 + .5 * up, .12, up, tall, "ab"[b % 2], 1, .95, .2)
    for a in (0, 1.57):
        s = V((math.cos(a), math.sin(a), 0)) * .17
        h.add("needles", [(way(.80) + s * x + UP * .5 * y, picture("a", .5 + .5 * x, .3 + .69 * y), (.95, .95, .2), V((s.y, -s.x, .05))) for x, y in ((-1, 0), (1, 0), (1, 1), (-1, 1))], [(0, 1, 2, 3)])
    return h.make("sapling")


def bush():
    h, q = Heap(), random.Random(41)
    heart, size = V((0, 0, .45)), V((.95, .95, .95))
    for i in range(7):
        a = i * 2.4
        limb(h, [V((0, 0, -.05)), V((math.cos(a) * .3, math.sin(a) * .3, .55)), V((math.cos(a) * .55, math.sin(a) * .55, .95))], .016, .005, 3)
    for i in range(34):
        a, up = i * 2.4 + q.uniform(-.3, .3), (i + .5) / 34
        el = math.asin(min(1, .05 + .95 * up))
        way = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el) * .9 + .12)).normalized()
        foot = V((way.x * .20, way.y * .20, .10 + .35 * up))
        face = (UP * .6 + V((q.gauss(0, .8), q.gauss(0, .8), .2))).normalized()
        card(h, "leaves", "c", foot, way, face, q.uniform(.70, .98), .92, heart, size, 1.3, q.random(), .16)
    return h.make("bush")


def fern():
    h, q = Heap(), random.Random(51)
    for i in range(10):
        a = i * 2.4 + q.uniform(-.2, .2)
        d, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        long, rise = q.uniform(.55, .82), q.uniform(1.25, 1.65)
        left = i % 2 * .5
        rows = []
        for k in range(5):
            f = k / 4
            c = d * long * (.04 + .88 * f) + UP * long * (rise * f - 1.05 * f * f) - UP * .02
            for e in (-1, 0, 1):
                p = c + s * e * long * .20 - UP * abs(e) * long * .05
                rows.append((p, picture("d", left + .25 + .245 * e, f), (.25 + .75 * f, f, .3), UP + d * (.9 * f - .3) + s * e * .35))
        h.add("leaves", rows, [(k * 3 + e, k * 3 + e + 1, k * 3 + e + 4, k * 3 + e + 3) for k in range(4) for e in range(2)])
    return h.make("fern")


def berries():
    """A low carpet of bilberry, with berries."""
    h, q = Heap(), random.Random(61)
    for i in range(30):
        a, r = i * 2.4, .62 * math.sqrt((i + .5) / 30)
        foot = V((math.cos(a) * r, math.sin(a) * r, -.03))
        b = q.uniform(0, math.tau)
        way = (V((math.cos(b), math.sin(b), 0)) * .75 + UP * q.uniform(.6, 1.1)).normalized()
        face = (UP + V((q.gauss(0, .5), q.gauss(0, .5), 0))).normalized()
        long = q.uniform(.26, .40)
        card(h, "leaves", "c", foot, way, face, long, .95, V((0, 0, -.5)), V((1.2, 1.2, .85)), .4, q.random(), .2, 1)
        if i % 2:
            c, w = foot + way * long * .8, .013
            p = [c + V(x) * w for x in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            h.add("plant", [(x, (0, 0), (.030, .035, .11, .2), x - c) for x in p], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
    return h.make("berries")


def reeds():
    h, q = Heap(), random.Random(71)
    for i in range(30):
        a, r = i * 2.4, .42 * math.sqrt((i + .5) / 30)
        foot = V((math.cos(a) * r, math.sin(a) * r, -.25))
        b = q.uniform(0, math.tau)
        d = V((math.cos(b), math.sin(b), 0))
        s = V((-d.y, d.x, 0))
        tall = q.uniform(1.05, 1.95)
        if i % 5 == 0:                     # a stalk with a cigar
            top = foot + UP * tall * 1.08 + d * .10
            points = [foot, foot.lerp(top, .76), top]
            green = (.11, .15, .035)
            rows = [(p + (d if k == 0 else d * -.5 + s * .8 * (1 if k == 1 else -1)) * .007, (0, 0), (*green, f * f), d) for p, f in zip(points, (0, .76, 1)) for k in range(3)]
            h.add("plant", rows, [(j * 3 + k, j * 3 + (k + 1) % 3, j * 3 + 3 + (k + 1) % 3, j * 3 + 3 + k) for j in range(2) for k in range(3)])
            head = [foot.lerp(top, f) for f in (.78, .80, .91, .93)]
            rows = [(p + (d * math.cos(k * 1.2566) + s * math.sin(k * 1.2566)) * w, (0, 0), (.075, .036, .016, .8), d * math.cos(k * 1.2566) + s * math.sin(k * 1.2566)) for p, w in zip(head, (.004, .022, .022, .004)) for k in range(5)]
            h.add("plant", rows, [(j * 5 + k, j * 5 + (k + 1) % 5, j * 5 + 5 + (k + 1) % 5, j * 5 + 5 + k) for j in range(3) for k in range(5)])
            continue
        over = q.uniform(.12, .55)
        tone = [x * q.uniform(.75, 1.2) for x in ((.085, .125, .028) if q.random() < .8 else (.20, .165, .060))]
        rows = []
        for f in (0, .4, .75, 1):
            c = foot + UP * tall * (f - .16 * over * f ** 3) + d * over * tall * .42 * f ** 2.4
            w = .0135 * (1 - f) ** .6 + .001
            for e in (-1, 1):
                rows.append((c + s * e * w, (0, 0), (*[x * (.35 + .75 * f) for x in tone], f * f), d + UP * .6))
        h.add("plant", rows, [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(3)])
    return h.make("reeds")


def mushrooms():
    h, q = Heap(), random.Random(81)
    for i, (x, y, tall, wide) in enumerate(((0, 0, .15, .085), (.13, .05, .10, .060), (-.07, .12, .075, .045), (.05, -.13, .055, .036))):
        c = V((x, y, -.01))
        cap = ((.30, .11, .035), (.34, .14, .045), (.27, .10, .03), (.36, .17, .06))[i]
        pale = (.52, .46, .36)
        rings = [(0, wide * .34, pale), (tall * .5, wide * .22, pale), (tall * .84, wide * .26, pale), (tall * .80, wide * .95, tuple(v * .55 for v in pale)), (tall * .86, wide, cap), (tall * 1.06, wide * .74, cap), (tall * 1.17, wide * .30, tuple(v * 1.15 for v in cap))]
        rows = []
        for z, r, col in rings:
            for k in range(9):
                d = V((math.cos(k * math.tau / 9), math.sin(k * math.tau / 9), 0))
                rows.append((c + d * r + UP * z, (0, 0), (*col, 0), d + UP * (1.2 if z > tall * .85 else -.3 if r > wide * .9 else 0)))
        rows.append((c + UP * tall * 1.19, (0, 0), (*cap, 0), UP))
        last = len(rings) - 1
        h.add("plant", rows, [(j * 9 + k, j * 9 + (k + 1) % 9, j * 9 + 9 + (k + 1) % 9, j * 9 + 9 + k) for j in range(last) for k in range(9)] + [(last * 9 + k, last * 9 + (k + 1) % 9, len(rows) - 1) for k in range(9)])
    return h.make("mushrooms")


def cut(h, middle, a, b, radius, out, rings=3):
    """The end of a sawn stem: u runs from the heart to the bark."""
    n = len(radius)
    rows = [(middle + out * .004, (0, 0), (1, .8, 0), out)]
    for r in range(1, rings + 1):
        for k in range(n):
            t = k * math.tau / n
            g = r / rings
            p = middle + (a * math.cos(t) + b * math.sin(t)) * radius[k] * g
            rows.append((p, (g, k / n), (1, .95, 0), out if r < rings else out + (a * math.cos(t) + b * math.sin(t)) * .4))
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    faces += [(1 + (r - 1) * n + k, 1 + r * n + k, 1 + r * n + (k + 1) % n, 1 + (r - 1) * n + (k + 1) % n) for r in range(1, rings) for k in range(n)]
    h.add("wood", rows, faces)


def stump():
    """An old one, broken on one side, with roots that grip the ground."""
    h = Heap()
    sides, rings = 20, 8
    high = lambda t: .46 + .05 * math.cos(t * 2 + .6) + .16 * max(0, math.cos(t - 2.2)) ** 5
    wide = lambda t, z: .27 * (1 + .9 * math.exp(-max(0, z) / .13) * (.35 + max(0, math.cos(t * 5 + .7)) ** 1.6) + .035 * math.sin(t * 9) + .05 * noise.noise(V((math.cos(t) * 2, math.sin(t) * 2, z * 3))))
    rows, top = [], []
    for r in range(rings + 1):
        for s in range(sides + 1):
            t = s % sides * math.tau / sides
            z = -.08 + (high(t) + .08) * (r / rings) ** 1.3
            d = V((math.cos(t), math.sin(t), 0))
            rows.append((d * wide(t, z) + UP * z, (s / sides * 2, z / 1.3), (0, min(1, .45 + z * 1.2), min(1, .55 + .45 * math.cos(t - .4))), d + UP * .9 * math.exp(-max(0, z) / .13)))
            if r == rings and s < sides:
                top.append((wide(t, z), z))
    w = sides + 1
    h.add("wood", rows, [(r * w + s, r * w + s + 1, (r + 1) * w + s + 1, (r + 1) * w + s) for r in range(rings) for s in range(sides)])
    rows = [(UP * .43, (0, 0), (1, .55, .5), UP)]
    for g in (.45, .8, 1):
        for s in range(sides):
            t = s * math.tau / sides
            d = V((math.cos(t), math.sin(t), 0))
            rows.append((d * top[s][0] * g + UP * (.43 + (top[s][1] - .43) * g ** 2.5), (g, s / sides), (1, .6 + .4 * g, .5), UP * 1.4 - d * .4))
    h.add("wood", rows, [(0, 1 + s, 1 + (s + 1) % sides) for s in range(sides)] + [(1 + r * sides + s, 1 + (r + 1) * sides + s, 1 + (r + 1) * sides + (s + 1) % sides, 1 + r * sides + (s + 1) % sides) for r in range(2) for s in range(sides)])
    return h.make("stump")


def log():
    """Blew over long ago. Lies along X, half sunk in."""
    h, q = Heap(), random.Random(91)
    sides, rings, long = 12, 9, 4.6
    thick = lambda f: .235 - .085 * f
    mid = lambda f: V(((f - .5) * long, .10 * math.sin(f * 4), thick(f) * .62 + .03 * math.sin(f * 9)))
    rows = []
    for r in range(rings + 1):
        f = r / rings
        for s in range(sides + 1):
            t = s % sides * math.tau / sides
            d = V((0, math.cos(t), math.sin(t)))
            wide = thick(f) * (1 + .09 * noise.noise(V((f * 9, math.cos(t) * 1.5, math.sin(t) * 1.5))))
            rows.append((mid(f) + d * wide, (s / sides * 1.5, f * long / 1.4), (0, min(1, .35 + .65 * max(0, .5 + .6 * math.sin(t))), min(1, max(0, .35 + .8 * math.sin(t)))), d))
    w = sides + 1
    h.add("wood", rows, [(r * w + s, (r + 1) * w + s, (r + 1) * w + s + 1, r * w + s + 1) for r in range(rings) for s in range(sides)])
    for f, out in ((0, -1), (1, 1)):
        ring = [(rows[(rings if f else 0) * w + s][0] - mid(f)).length for s in range(sides)]
        cut(h, mid(f), V((0, 1, 0)) * 1, V((0, 0, 1)), ring, V((out, 0, 0)), 2)
    for i in range(6):
        f, t = q.uniform(.25, .95), q.uniform(.3, 2.8)
        d = V((q.uniform(.1, .6), math.cos(t), math.sin(t))).normalized()
        limb(h, [mid(f), mid(f) + d * q.uniform(.35, .75)], .035, .010, 4, "wood", .8)
    for i in range(9):                     # brackets of a fungus
        f, side = .30 + .06 * i, 1 if i % 3 else -1
        t = .35 if side > 0 else math.pi - .35
        d = V((0, math.cos(t), math.sin(t)))
        c = mid(f) + d * thick(f) * .96
        r = q.uniform(.05, .095)
        rows = [(c + UP * .018, (0, 0), (.34, .25, .14, 0), UP)]
        for k in range(6):
            b = (k / 5 - .5) * math.pi
            rows.append((c + V((math.sin(b) * r, math.cos(b) * r * side, 0)), (0, 0), (.62, .52, .36, 0), UP + V((0, side * .5, 0))))
        rows.append((c - UP * .025, (0, 0), (.20, .15, .09, 0), -UP))
        h.add("plant", rows, [(0, k, k + 1) for k in range(1, 6)] + [(7, k + 1, k) for k in range(1, 6)])
    return h.make("log")


def boulder(name, seed, size, cuts, faces=380):
    """Broken along flat planes, worn on the edges. The light falls on it as on a far finer one."""
    q = random.Random(seed)
    planes = [(V((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, .75))).normalized(), q.uniform(.60, .90)) for _ in range(cuts)]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1)
    for v in bm.verts:
        p = v.co.copy()
        for d, k in planes:
            over = p.dot(d) - k
            if over > -.05:
                p -= d * (over + .05) ** 2 / .2 if over < .05 else d * over
        rough = noise.fractal(p * 1.5 + V((seed, 0, 0)), .9, 2.1, 6) * .11
        crack = noise.noise(p * 2.1 + V((0, seed, 0)))
        rough -= .075 * math.exp(-(crack / .035) ** 2)
        p += p.normalized() * rough
        v.co = V((p.x * size[0], p.y * size[1], p.z * size[2]))
    fine = bpy.data.meshes.new("fine")
    bm.to_mesh(fine)
    bm.free()
    tree = kdtree.KDTree(len(fine.vertices))
    for v in fine.vertices:
        tree.insert(v.co, v.index)
    tree.balance()
    o = bpy.data.objects.new(name, fine)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = faces / len(fine.polygons)
    less = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    h = Heap()
    rows = []
    for v in less.vertices:
        near = tree.find_n(v.co, 7)
        n = sum((fine.vertices[i].normal for _, i, _ in near), V())
        hollow = sum((c - v.co).dot(n.normalized()) for c, _, _ in tree.find_n(v.co, 60)) / 60
        rows.append((v.co, (0, 0), (0, min(1, max(.25, .80 - hollow * 26) * min(1, .62 + v.co.z / size[2] * .5)), 0), n))
    h.add("rock", rows, [tuple(p.vertices) for p in less.polygons])
    return h.make(name)


# ---------------------------------------------------------------- bark

def bark(path, n=512):
    """Plates with deep grooves between them, that repeat on every side. r, g: the slope, b: the height."""
    rng = np.random.default_rng(4)
    y, x = np.mgrid[0:n, 0:n] / n

    def cells(nx, ny, seed):
        r = np.random.default_rng(seed)
        p = np.stack([(np.tile(np.arange(nx), ny) + r.random(nx * ny)) / nx, (np.repeat(np.arange(ny), nx) + r.random(nx * ny)) / ny], 1)
        first, second = np.full((n, n), 9.0), np.full((n, n), 9.0)
        for px, py in p:
            dx = np.abs(x + bend - px)
            dy = np.abs(y - py)
            dx, dy = np.minimum(dx % 1, 1 - dx % 1) * nx, np.minimum(dy, 1 - dy) * ny
            d = np.hypot(dx, dy)
            second = np.where(d < first, first, np.minimum(second, d))
            first = np.minimum(first, d)
        return second - first

    def soft(scale, seed):
        r = np.random.default_rng(seed).standard_normal((n, n))
        fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n
        k = np.exp(-((fx / scale[0]) ** 2 + (fy / scale[1]) ** 2))
        out = np.fft.ifft2(np.fft.fft2(r) * k).real
        return out / out.std()

    bend = soft((3, 5), 1) * .018
    plates = np.clip(cells(9, 3, 2) * 1.5, 0, 1) ** .6
    small = np.clip(cells(22, 9, 3) * 1.6, 0, 1) ** .7
    high = plates * (.62 + .22 * small) + .10 * plates * soft((70, 22), 5) * .5 + .05 * soft((160, 90), 6)
    high = np.clip((high - high.min()) / (np.percentile(high, 99.5) - high.min()), 0, 1)
    gx = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) * 5
    gy = (np.roll(high, -1, 0) - np.roll(high, 1, 0)) * 5
    z = np.sqrt(1 + gx * gx + gy * gy)
    out = np.stack([-gx / z * .5 + .5, gy / z * .5 + .5, high], -1)
    Image.fromarray((out * 255 + .5).astype("u1")).save(path, optimize=True)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return [
        spruce("spruce_0", 11, 13.6, 2.75, .07, 7, .04),
        spruce("spruce_1", 12, 15.4, 2.55, .15, 6, .14),
        spruce("spruce_2", 13, 14.4, 3.15, .05, 7, .07),
        birch("birch_0", 21, 12.2, 19, 170, .9),
        birch("birch_1", 23, 13.8, 20, 165, 1.5),
        pine("pine_0", 31, 14.8, 15),
        pine("pine_1", 35, 16.2, 14),
        dead("dead_0", 41, 10.5),
        far_birch(), far_pine(), far_dead(),
        sapling(), bush(), fern(), berries(), reeds(), mushrooms(), stump(), log(),
        boulder("boulder_0", 3, (1.0, .84, .70), 11), boulder("boulder_1", 8, (.95, .92, .74), 13), boulder("boulder_2", 15, (1.05, .74, .58), 9),
    ]


if __name__ == "__main__":
    folder = sys.argv[1]
    build()
    bark(folder + "/bark.png")
    bpy.ops.export_scene.gltf(filepath=folder + "/nature.glb", export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_active_vertex_color_when_no_material=True, export_animations=False, export_yup=True)
