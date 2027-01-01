"""Branches, leaves and fronds modelled needle by needle, and photographed from above for the cards on the trees.

python foliage.py <folder>      makes conifer.png, conifer_n.png, leaves.png and leaves_n.png (2 x 2 pictures each)
"""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from PIL import Image

V = Vector
CELL = 1024                     # pixels of one picture, which shows one by one metre


class Heap:
    """Loose faces with a colour each, all in one mesh."""

    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def add(self, points, faces, colour):
        o = len(self.v)
        self.v += [tuple(p) for p in points]
        self.c += [(*colour, 1)] * len(points)
        self.f += [[o + i for i in f] for f in faces]

    def tube(self, points, radii, colour, sides=5):
        rings = []
        for i, p in enumerate(points):
            d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
            a = d.orthogonal().normalized()
            b = d.cross(a)
            rings += [p + (a * math.cos(k * math.tau / sides) + b * math.sin(k * math.tau / sides)) * radii[i] for k in range(sides)]
        faces = [(r * sides + k, r * sides + (k + 1) % sides, (r + 1) * sides + (k + 1) % sides, (r + 1) * sides + k) for r in range(len(points) - 1) for k in range(sides)]
        self.add(rings, faces, colour)

    def needle(self, at, way, long, wide, colour):
        """Three-sided, pointed at the end."""
        a = way.orthogonal().normalized() * wide
        b = way.cross(a)
        foot = [at + a, at - a * .5 + b * .86, at - a * .5 - b * .86]
        self.add(foot + [at + way * long], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], colour)

    def leaf(self, at, way, up, long, wide, colour, teeth=0.0, fold=.25):
        """A blade with a midrib, folded a little, with a bend in it."""
        side = way.cross(up).normalized()
        up = side.cross(way).normalized()
        rows = [(0, .05), (.18, .72), (.42, 1), (.68, .74), (.88, .32), (1, 0)]
        left, mid, right = [], [], []
        for k, (f, w) in enumerate(rows):
            c = at + way * long * f + up * long * .16 * f * (1 - f) * 2
            w *= wide * (1 + teeth * (1 if k % 2 else -1))
            left.append(c - side * w + up * w * fold)
            right.append(c + side * w + up * w * fold)
            mid.append(c)
        n = len(rows)
        dark = tuple(x * .80 for x in colour)
        self.add(left + mid, [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)], colour)
        self.add(mid + right, [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)], dark)

    def make(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        col = me.color_attributes.new("Colour", "FLOAT_COLOR", "POINT")
        col.data.foreach_set("color", np.array(self.c, "f").ravel())
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o


def mix(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


WOOD = (.11, .068, .04)


def bend(a, b, sag, steps=8, wild=0.0, seed=0.0):
    """Points from a to b that hang through, with a little chance in them."""
    d = b - a
    side = V((-d.y, d.x, 0))
    return [a + d * f - V((0, 0, sag * f * f)) + side * wild * noise.noise(V((f * 2.3, seed, 0))) * f for f in (k / steps for k in range(steps + 1))]


def along(points, f):
    f = min(.999, max(0, f)) * (len(points) - 1)
    i = int(f)
    return points[i].lerp(points[i + 1], f - i), (points[i + 1] - points[i]).normalized()


def needles(h, q, points, long, gap, fresh, old=(.022, .050, .020), young=(.085, .145, .045), stand=.9):
    """Needles around a twig. `fresh`: how light the last part is."""
    whole = sum((b - a).length for a, b in zip(points, points[1:]))
    n = int(whole / gap)
    for k in range(n):
        f = (k + q.random()) / n
        at, d = along(points, f)
        for _ in range(4):
            a = d.orthogonal().normalized()
            out = (Matrix.Rotation(q.uniform(0, math.tau), 3, d) @ a)
            way = (d * q.uniform(.55, 1.0) + out * stand).normalized()
            way.z = max(way.z, -.35)
            tone = mix(old, young, min(1, max(0, fresh * f ** 1.6 + q.uniform(-.14, .22))))
            h.needle(at, way.normalized(), long * q.uniform(.7, 1.1) * (1 - .25 * f ** 6), long * .052, tone)


def spruce(seed, full):
    """A flat branch: one twig with side twigs, and those have twigs as well."""
    h, q = Heap(), random.Random(seed)
    main = bend(V((.5, 0, 0)), V((.5 + q.uniform(-.02, .02), .965, 0)), .05, 10, .10, seed)
    h.tube(main, [.011 * (1 - .8 * k / 10) for k in range(11)], WOOD)
    needles(h, q, main[3:], .028, .0042, .9)
    n = 11
    for i in range(n):
        for s in (-1, 1):
            if q.random() > full:
                continue
            f = .05 + .90 * (i + .5 * (s > 0) + q.uniform(-.2, .2)) / n
            at, d = along(main, f)
            reach = (.46 * (1 - f) ** .62 * min(1, .55 + f * 2.6) + .035) * q.uniform(.80, 1.06)
            a = math.radians(q.uniform(50, 62) - 14 * f) * s
            way = V((math.sin(a), math.cos(a), 0))
            end = at + way * reach
            end.x = min(.992, max(.008, end.x))
            twig = bend(at, end, .05 * reach + .02, 6, .22, seed + i * s)
            h.tube(twig, [.0042 * (1 - .7 * k / 6) for k in range(7)], WOOD, 4)
            needles(h, q, twig, .026, .0042, 1)
            if reach < .10:
                continue
            for k in range(int(reach / .070)):
                for t in (-1, 1):
                    if q.random() < .16:
                        continue
                    g = .16 + .80 * (k + q.random() * .6) / (reach / .070)
                    at2, d2 = along(twig, g)
                    long = reach * .40 * (1 - g) ** .8 + .028
                    w = (Matrix.Rotation(math.radians(48) * t, 3, V((0, 0, 1))) @ d2)
                    small = bend(at2 - V((0, 0, .004)), at2 + w * long - V((0, 0, .012)), .015, 3)
                    needles(h, q, small, .024, .0046, 1)
    return h


def pine(seed):
    """Long needles in tufts at the end of bare, rising twigs."""
    h, q = Heap(), random.Random(seed)
    main = bend(V((.5, .0, 0)), V((.5, .62, .0)), 0, 8, .25, seed)
    h.tube(main, [.013 * (1 - .55 * k / 8) for k in range(9)], (.17, .085, .04))
    ends = [(main[-1], V((0, 1, .2)))]
    for i in range(10):
        s = -1 if i % 2 else 1
        at, _ = along(main, .22 + .74 * i / 10)
        a = math.radians(q.uniform(30, 82)) * s
        far = at + V((math.sin(a), math.cos(a), q.uniform(-.1, .25))) * q.uniform(.22, .40)
        twig = bend(at, far, -.02, 4, .2, i)
        h.tube(twig, [.006, .005, .004, .0035, .003], (.15, .08, .04), 4)
        ends.append((far, (far - twig[2]).normalized()))
        if i % 3 == 0:
            ends.append((along(twig, .45)[0], (far - at).normalized()))
    for at, d in ends:
        for k in range(210):
            f = q.random()
            out = Matrix.Rotation(q.uniform(0, math.tau), 3, d) @ d.orthogonal().normalized()
            way = (d * q.uniform(.15, 1.25) + out * .9).normalized()
            foot = at + d * (f - .55) * .085
            tone = mix((.030, .062, .030), (.105, .160, .060), min(1, max(0, f * .7 + q.uniform(-.2, .3))))
            h.needle(foot, way, q.uniform(.060, .095), .0021, tone)
    return h


def bare(seed):
    """A twig without leaves, with some lichen on it."""
    h, q = Heap(), random.Random(seed)

    def grow(at, way, long, thick, deep):
        points = [at]
        for _ in range(5):
            way = (way + V((q.gauss(0, .16), q.gauss(0, .10), q.gauss(0, .06)))).normalized()
            points.append(points[-1] + way * long / 5)
        h.tube(points, [thick * (1 - .14 * k) for k in range(6)], mix((.16, .14, .12), (.27, .255, .23), q.random()), 4)
        if deep:
            for k in range(7 if deep > 1 else 5):
                p, d = along(points, .15 + .8 * q.random())
                a = math.radians(q.uniform(28, 66)) * q.choice((-1, 1))
                grow(p, Matrix.Rotation(a, 3, V((0, 0, 1))) @ d, long * q.uniform(.26, .50), thick * .5, deep - 1)
    grow(V((.5, 0, 0)), V((0, 1, 0)), .88, .011, 2)
    return h


def spray(seed, kind):
    """Twigs with leaves. kind 0: birch, 1: birch with fewer, 2: a bush with rounder leaves."""
    h, q = Heap(), random.Random(seed)
    main = bend(V((.5, 0, 0)), V((.5 + q.uniform(-.06, .06), .90, 0)), .03, 8, .22, seed)
    bark = (.10, .058, .042)
    h.tube(main, [.0065 * (1 - .7 * k / 8) for k in range(9)], bark, 4)
    twigs = [main]
    for i in range(13 if kind != 1 else 10):
        s = -1 if i % 2 else 1
        f = .06 + .84 * i / 13
        at, _ = along(main, f)
        a = math.radians(q.uniform(38, 68)) * s
        reach = (.44 - .24 * f) * q.uniform(.75, 1.08)
        twig = bend(at, at + V((math.sin(a), math.cos(a), 0)) * reach, .03, 5, .3, seed + i)
        h.tube(twig, [.0032, .0028, .0024, .002, .0016, .001], bark, 3)
        twigs.append(twig)
    dark, light = ((.050, .105, .018), (.165, .245, .045)) if kind < 2 else ((.040, .085, .022), (.120, .190, .050))
    size = .050 if kind < 2 else .056
    for t, twig in enumerate(twigs):
        whole = (twig[-1] - twig[0]).length
        n = int(whole / (.0135 if kind != 1 else .019))
        for k in range(n):
            at, d = along(twig, .10 + .90 * k / max(1, n - 1))
            a = math.radians(q.uniform(25, 85)) * (1 if k % 2 else -1)
            way = (Matrix.Rotation(a, 3, V((0, 0, 1))) @ d + V((0, 0, q.uniform(-.5, .45)))).normalized()
            up = V((q.gauss(0, .38), q.gauss(0, .38), 1)).normalized()
            at = at + V((0, 0, q.uniform(-.03, .03)))
            long = size * q.uniform(.7, 1.15)
            if not (.01 < at.x + way.x * long < .99 and .004 < at.y + way.y * long < .996):
                continue
            tone = mix(dark, light, min(1, max(0, .5 + q.gauss(0, .26))))
            if q.random() < .03:
                tone = (.26, .21, .035)
            h.leaf(at + way * .008, way, up, long, long * (.36 if kind < 2 else .44), tone, .06 if kind < 2 else 0)
    return h


def frond(seed):
    """A fern: leaflets on both sides, each with leaflets of its own. Two of them, next to each other."""
    h, q = Heap(), random.Random(seed)
    for middle, high in ((.25, .985), (.75, .93)):
        main = bend(V((middle, 0, 0)), V((middle + q.uniform(-.02, .02), high, 0)), .0, 10, .05, middle)
        h.tube(main, [.0055 * (1 - .8 * k / 10) for k in range(11)], (.13, .125, .035), 4)
        n = 20
        for i in range(n):
            f = .10 + .89 * i / n
            at, d = along(main, f)
            reach = .235 * math.sin(math.pi * min(1, (f * .93 + .07)) ** .74) ** .9 + .006
            for s in (-1, 1):
                a = math.radians(74 - 26 * f) * s
                way = V((math.sin(a), math.cos(a), q.uniform(-.06, .06)))
                tip = at + way * reach * q.uniform(.9, 1.04)
                rib = bend(at, tip, .02, 4, .1, i * s)
                h.tube(rib, [.0017, .0015, .0012, .0009, .0006], (.10, .13, .03), 3)
                m = max(3, int(reach / .0185))
                for k in range(m):
                    g = (k + .5) / m
                    p, e = along(rib, g)
                    long = (.040 * (1 - g) ** .7 + .007) * min(1, reach / .13 + .25)
                    for t in (-1, 1):
                        w = (Matrix.Rotation(math.radians(64) * t, 3, V((0, 0, 1))) @ e + V((0, 0, q.uniform(-.15, .15)))).normalized()
                        h.leaf(p, w, V((q.gauss(0, .15), q.gauss(0, .15), 1)), long, .0068, mix((.050, .115, .018), (.130, .215, .040), min(1, max(0, .25 + .5 * f + q.gauss(0, .15)))), 0, .15)
    return h


def photograph(h, path):
    """The colour with the shadow between the leaves, and the way the leaves face."""
    S = bpy.context.scene
    for o in list(S.collection.objects):
        bpy.data.objects.remove(o)
    o = h.make("h")
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    S.collection.objects.link(cam)
    S.camera = cam
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1
    cam.location = (.5, .5, 3)
    S.render.engine = "CYCLES"
    S.render.film_transparent = True
    S.render.resolution_x = S.render.resolution_y = CELL
    S.view_settings.view_transform = "Raw"
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGBA"
    S.render.image_settings.color_depth = "16"
    S.cycles.use_denoising = False
    S.render.use_stamp = False
    out = []
    for normal in (False, True):
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        glow, end = t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
        t.links.new(glow.outputs[0], end.inputs[0])
        if normal:
            g = t.nodes.new("ShaderNodeNewGeometry")
            k = t.nodes.new("ShaderNodeVectorMath")
            k.operation = "MULTIPLY_ADD"
            k.inputs[1].default_value = k.inputs[2].default_value = (.5, .5, .5)
            t.links.new(g.outputs["Normal"], k.inputs[0])
            t.links.new(k.outputs[0], glow.inputs[0])
        else:
            c = t.nodes.new("ShaderNodeVertexColor")
            c.layer_name = "Colour"
            ao = t.nodes.new("ShaderNodeAmbientOcclusion")
            ao.samples = 6
            ao.inputs["Distance"].default_value = .09
            lift = t.nodes.new("ShaderNodeMapRange")
            lift.inputs["To Min"].default_value = .16
            mul = t.nodes.new("ShaderNodeVectorMath")
            mul.operation = "SCALE"
            t.links.new(c.outputs[0], mul.inputs[0])
            t.links.new(ao.outputs["AO"], lift.inputs["Value"])
            t.links.new(lift.outputs[0], mul.inputs["Scale"])
            t.links.new(mul.outputs[0], glow.inputs[0])
        o.data.materials.clear()
        o.data.materials.append(m)
        S.cycles.samples = 24
        S.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path)
        im.colorspace_settings.name = "Non-Color"
        im.alpha_mode = "CHANNEL_PACKED"
        a = np.array(im.pixels[:], "f").reshape(CELL, CELL, 4)[::-1]
        bpy.data.images.remove(im)
        out.append(a)
    return out


def spread(rgb, alpha):
    """Colour for the empty pixels too, from their neighbours, or the edges turn dark further away."""
    w = (alpha > .5).astype("f")
    steps = [(rgb * w[..., None], w)]
    while steps[-1][1].shape[0] > 1:
        c, k = steps[-1]
        half = lambda x: (x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]) / 4
        steps.append((half(c), half(k)))
    c, k = steps[-1]
    full = c / max(k.max(), 1e-6)
    for c, k in reversed(steps[:-1]):
        full = full.repeat(2, 0).repeat(2, 1)
        own = c / np.maximum(k, 1e-6)[..., None]
        full = np.where((k > 0)[..., None], own, full)
    return full


def sheet(parts, folder, name):
    colour = np.zeros((CELL * 2, CELL * 2, 4), "f")
    face = np.zeros((CELL * 2, CELL * 2, 3), "f")
    for i, h in enumerate(parts):
        c, n = photograph(h, folder + "/_part.png")
        y, x = (i // 2) * CELL, (i % 2) * CELL
        a = c[..., 3]
        rgb = spread(c[..., :3], a)
        lin = np.clip(rgb, 0, 1)
        colour[y:y + CELL, x:x + CELL, :3] = np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
        colour[y:y + CELL, x:x + CELL, 3] = a
        v = spread(n[..., :3], n[..., 3]) * 2 - 1
        v[..., 2] = np.abs(v[..., 2]) + .55           # seen from above, and a little smoother than it is
        v /= np.linalg.norm(v, axis=-1, keepdims=True)
        face[y:y + CELL, x:x + CELL] = v * .5 + .5
        print(name, i, len(h.f), "faces, covers %.2f" % a.mean(), "mean", rgb[a > .5].mean(0).round(3))
    Image.fromarray((colour * 255 + .5).astype("u1"), "RGBA").save(folder + "/" + name + ".png", optimize=True)
    Image.fromarray((face * 255 + .5).astype("u1"), "RGB").save(folder + "/" + name + "_n.png", optimize=True)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sheet([spruce(3, 1), spruce(8, .86), pine(5), bare(4)], sys.argv[1], "conifer")
    sheet([spray(2, 0), spray(6, 1), spray(9, 2), frond(7)], sys.argv[1], "leaves")
