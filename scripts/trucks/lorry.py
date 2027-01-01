"""Lorries: a high-roof 4x2 tractor, box, refrigerated and curtain trailers, and a yard shunter.

  blender -b --factory-startup -P scripts/trucks/lorry.py -- share OUT_DIR [names]   whole models (.glb) with pictures
  blender -b --factory-startup -P scripts/trucks/lorry.py -- preview OUT_DIR         quick pictures

Own design with real EU sizes, in neutral white, without badges or signs. Names: tractor, artic-box, artic-reefer,
artic-curtain, trailer-box, trailer-curtain, shunter. Frame: see meshkit.py.
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
from mathutils.bvhtree import BVHTree

WHEELBASE, FRONT, REAR, KINGPIN = 3.6, 5.05, -1.05, .55
T_FRONT, T_REAR, T_TOP, T_FLOOR, T_HALF = 2.15, -11.45, 4.0, 1.25, 1.3
AXLES = (-6.0, -7.31, -8.62)
CAB_BACK, CAB_LOW = 2.78, .875
sides = (-1, 1)

# ---------------------------------------------------------------- the cab's skin
# rows going up: height, half width, front on the centre line, how far the front curves back, corner radius, back
CAB = [(CAB_LOW, 1.222, 4.965, .05, .20, 2.78), (1.10, 1.24, 4.985, .06, .21, 2.78), (1.55, 1.25, 4.995, .075, .23, 2.78),
       (1.95, 1.25, 4.975, .085, .25, 2.78), (2.2, 1.248, 4.925, .095, .27, 2.78), (2.65, 1.238, 4.79, .115, .29, 2.78),
       (3.06, 1.226, 4.655, .13, .30, 2.78), (3.3, 1.215, 4.585, .14, .32, 2.78), (3.55, 1.19, 4.47, .15, .35, 2.78),
       (3.74, 1.135, 4.28, .15, .40, 2.79), (3.85, 1.06, 4.03, .14, .44, 2.81), (3.91, .95, 3.70, .12, .46, 2.84), (3.925, .80, 3.40, .10, .46, 2.90)]


def cab_row(t):
    i = min(int(t), len(CAB) - 2); f = t - i
    p = [CAB[max(0, min(len(CAB) - 1, i + k))] for k in (-1, 0, 1, 2)]
    def cr(a, b, c, d): return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
    return [cr(*(q[k] for q in p)) for k in range(6)]


_rows = {}
def at_height(y):
    k = round(y, 4)
    if k in _rows: return _rows[k]
    lo, hi = 0, len(CAB) - 1.0001
    for _ in range(40):
        m = (lo + hi) / 2
        if cab_row(m)[0] < y: lo = m
        else: hi = m
    _rows[k] = cab_row(lo)
    return _rows[k]


def front_of(row, x):
    _, hw, zf, cr, r, _ = row
    x = min(abs(x), hw * .9995); z = zf - cr * (x / hw) ** 2
    if x > hw - r: z -= r * (1 - math.sqrt(max(0, 1 - ((x - hw + r) / r) ** 2)))
    return z


def fz(x, y): return front_of(at_height(y), x)
def side_x(z, y):
    row = at_height(y); hw = row[1]
    if z < front_of(row, hw - row[4] * .1) - .12: return hw
    lo, hi = .4, hw
    for _ in range(30):
        m = (lo + hi) / 2
        if front_of(row, m) > z: lo = m
        else: hi = m
    return lo


def on_front(a, b, d=0):
    e = .004; n = V((-(fz(a + e, b) - fz(a - e, b)) / (2 * e), -(fz(a, b + e) - fz(a, b - e)) / (2 * e), 1)).normalized()
    return V((a, b, fz(a, b))) + n * d, n


def on_side(a, b, d=0):
    """a = z, b = height; the left side."""
    e = .004; n = V((1, -(side_x(a, b + e) - side_x(a, b - e)) / (2 * e), -(side_x(a + e, b) - side_x(a - e, b)) / (2 * e))).normalized()
    return V((side_x(a, b), b, a)) + n * d, n


def patch(k, m, poly, on, d, step=.09, thick=0):
    """An outline laid on the cab's skin at height d, cut up so that it follows the curve; thick gives it an edge."""
    poly = resample(poly, step)
    bm = bmesh.new(); bm.faces.new([bm.verts.new((a, b, 0)) for a, b in poly])
    lo = [min(p[i] for p in poly) for i in (0, 1)]; hi = [max(p[i] for p in poly) for i in (0, 1)]
    for i in (0, 1):
        c = math.ceil((hi[i] - lo[i]) / step)
        for j in range(1, c):
            co = V((0, 0, 0)); no = V((0, 0, 0)); co[i] = lerp(lo[i], hi[i], j / c); no[i] = 1
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=co, plane_no=no)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ids = {}
    for v in bm.verts: p, n = on(v.co.x, v.co.y, d); ids[v] = k._vert(p, n)
    for f in bm.faces: k.face(m, [ids[v] for v in f.verts])
    bm.free()
    if thick: rim(k, m, poly, on, d, d - thick)


def rim(k, m, poly, on, d0, d1):
    c = V((sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)))
    mid = on(c.x, c.y)[0]
    for i in range(len(poly)):
        a, b = poly[i - 1], poly[i]
        q = [on(*a, d0)[0], on(*b, d0)[0], on(*b, d1)[0], on(*a, d1)[0]]
        n = (q[1] - q[0]).cross(q[3] - q[0])
        if n.length < 1e-9: continue
        if n.dot(q[0] - mid) < 0: n = -n
        k.quad(m, *q, n=n.normalized())


def band(k, m, poly, w, on, d, step=.07, thick=0):
    """A strip of width w along the inside of an outline (w < 0: outside), on the skin."""
    a = resample(poly, step); b = inset(a, w)
    ra, rb = [on(*p, d) for p in a], [on(*p, d) for p in b]
    k.grid(m, [[p for p, _ in ra], [p for p, _ in rb]], [[n for _, n in ra], [n for _, n in rb]], closed=True)
    if thick:
        rim(k, m, a, on, d, d - thick)
        rim(k, m, b, on, d, d - thick)


def line(k, m, pts, w, on, d):
    """A thin line (a shut line, a trim) along points on the skin."""
    p = [V(q) for q in pts]; fine = []
    for a, b in zip(p, p[1:]):
        c = max(1, math.ceil((b - a).length / .08)); fine += [a.lerp(b, i / c) for i in range(c)]
    fine.append(p[-1]); l, r, nl, nr = [], [], [], []
    for i, q in enumerate(fine):
        t = (fine[min(i + 1, len(fine) - 1)] - fine[max(0, i - 1)]).normalized(); s = V((-t.y, t.x)) * w / 2
        for lst, nn, e in ((l, nl, q + s), (r, nr, q - s)): x, n = on(e.x, e.y, d); lst.append(x); nn.append(n)
    k.grid(m, [l, r], [nl, nr])


def solid(rows, around, name):
    """A closed Blender mesh (in the vehicle frame) through rows of cab parameters."""
    bm = bmesh.new(); rings = []
    for row in rows:
        y, hw, zf, cr, r, zb = row
        xs = [hw - r + r * math.sin(math.pi / 2 * i / around) for i in range(around + 1)]
        xs = [(hw - r) * i / 5 for i in range(5)] + xs
        pts = [(x, front_of(row, x)) for x in xs[:-1]] + [(hw, zf - cr - r)]
        z1 = pts[-1][1]; rb = .05
        pts += [(hw, lerp(z1, zb + rb, i / 4)) for i in range(1, 5)] + [(hw - rb * .3, zb + rb * .3), (hw - rb, zb)]
        ring = pts + [(-x, z) for x, z in reversed(pts) if x > 1e-6]
        rings.append([bm.verts.new((x, y, z)) for x, z in ring])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)): bm.faces.new((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def cutter(poly, fn, d0, d1):
    bm = bmesh.new()
    a = [bm.verts.new(fn(x, y, d0)) for x, y in poly]; b = [bm.verts.new(fn(x, y, d1)) for x, y in poly]
    bm.faces.new(a); bm.faces.new(b)
    for i in range(len(a)): bm.faces.new((a[i - 1], a[i], b[i], b[i - 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('cut', me); bpy.context.scene.collection.objects.link(ob)
    return ob


def subtract(ob, cuts):
    for c in cuts:
        m = ob.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = c; m.solver = 'EXACT'
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    for o in (ob, *cuts): bpy.data.objects.remove(o)
    return me


FRONT_FN = lambda a, b, d: V((a, b, d))      # outline in x and y
SIDE_FN = lambda a, b, d: V((d, b, a))       # outline in z and y
def mirror(poly): return [(-a, b) for a, b in reversed(poly)]
def circle(z, y, r, n=40): return [(z + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)]


SCREEN = rounded([(-1.10, 2.235), (1.10, 2.235), (1.055, 3.03), (-1.055, 3.03)], .09)
DOOR_WIN = rounded([(3.40, 2.27), (4.33, 2.27), (4.42, 2.44), (4.28, 2.99), (3.40, 2.99)], [.06, .05, .1, .1, .06])
REAR_WIN = rounded([(2.98, 2.42), (3.26, 2.36), (3.26, 2.94), (2.98, 2.90)], .05)
GRILLE = rounded([(-.70, .93), (.70, .93), (.86, 1.78), (-.86, 1.78)], [.05, .05, .08, .08])
LIGHT = rounded([(.79, .935), (1.195, .95), (1.195, 1.20), (.99, 1.185), (.845, 1.10)], [.04, .05, .05, .06, .05])
DOOR = [(3.34, .90), (3.34, 3.02), (3.38, 3.06), (4.33, 3.06), (4.52, 2.3), (4.62, 1.9), (4.62, 1.20)]


def cab(k, d):
    rows = [cab_row(t / 3) for t in range(3 * (len(CAB) - 1) + 1)]
    rows[-1] = list(CAB[-1])
    skin = solid(rows, 9, 'skin')
    inner = solid([(y, hw - .05, zf - .05, cr, r, zb + .05) for y, hw, zf, cr, r, zb in (at_height(1.02), at_height(1.6), at_height(2.2), at_height(2.65), at_height(3.1), at_height(3.5))], 6, 'inner')
    cuts = [inner, cutter(SCREEN, FRONT_FN, 4.2, 5.4), cutter(GRILLE, FRONT_FN, 4.6, 5.4)]
    for s in sides:
        cuts += [cutter(DOOR_WIN, SIDE_FN, s * .9, s * 1.5), cutter(REAR_WIN, SIDE_FN, s * .9, s * 1.5),
                 cutter(LIGHT if s > 0 else mirror(LIGHT), FRONT_FN, 4.45, 5.4), cutter(circle(WHEELBASE, .5, .655), SIDE_FN, s * .72, s * 1.5)]
    me = subtract(skin, cuts)

    def smooth(p):
        """The skin's own normal where a point lies on it, so the cuts do not disturb the reflections."""
        y = p.y
        if y > CAB[-1][0] - 1e-4: return V((0, 1, 0))
        ax = abs(p.x); row = at_height(max(y, CAB_LOW + .002)); hw = row[1]
        if p.z < row[5] + .051: return None
        if ax < hw - .02:
            n = on_front(ax, min(max(y, CAB_LOW + .005), 3.919))[1]
        else:
            n = on_side(min(p.z, front_of(row, hw - .004)), min(max(y, CAB_LOW + .005), 3.919))[1]
        return V((math.copysign(n.x, p.x) if ax > 1e-5 else 0, n.y, n.z))

    def classify(c, n):
        row = at_height(min(max(c.y, CAB_LOW), 3.924)); ax = abs(c.x)
        if c.y > 3.92 and n.y > .9: return 'P', lambda p: V((0, 1, 0))
        if c.y > CAB_LOW + .001 and c.z > row[5] + .03:
            s = smooth(c)
            outer = max(ax - side_x(min(c.z, 4.9), c.y), c.z - fz(c.x, c.y) if ax < row[1] - .002 else -1) > -.02
            if s and outer and s.dot(n) > .9: return 'P', smooth
        inside = ax < row[1] - .03 and c.z < fz(c.x, c.y) - .03 and c.z > row[5] + .03 and c.y > CAB_LOW + .05
        return ('I' if inside else 'B'), lambda p: None
    names = {'P': ('paint', 0), 'I': 'trim', 'B': 'black'}
    k.add_mesh(me, lambda c, n: (lambda r: (('paint', 0) if r[0] == 'B' and n.z < -.9 and c.z < 2.95 else names[r[0]], r[1]))(classify(c, n)))

    # ---- glass with its black edge, sunk a little into the body
    for poly, on in ((SCREEN, on_front),):
        patch(k, ('glass', 0), poly, on, -.012, .11); band(k, 'gloss_black', poly, .035, on, -.009)
    # ---- cowl, wipers, washer
    patch(k, 'black', rounded([(-1.10, 2.165), (1.10, 2.165), (1.09, 2.245), (-1.09, 2.245)], .03), on_front, .006, .08, .02)
    for x0, x1 in ((.12, .95), (-.80, .03)):
        a, n = on_front(x0 + .02, 2.215, .03); b, _ = on_front(x1, 2.33, .02)
        d.tube('black', [on_front(lerp(x0, x1, t), lerp(2.215, 2.33, t ** 1.3), .028)[0] for t in (0, .2, .4, .6, .8, 1)], .009, 6)
        d.cyl('black', a - n * .025, a + n * .012, .022, 10)
        line(d, 'rubber', [(lerp(x0 + .1, x1 + .05, t), lerp(2.25, 2.37, t)) for t in (0, 1)], .016, on_front, -.006)

    # ---- sun visor above the windscreen with its marker lamps
    xs = [-1.13 + 2.26 * i / 20 for i in range(21)]
    prof = [(-.03, -.045), (.10, -.055), (.13, -.04), (.13, -.02), (.05, .035), (-.03, .05)]
    k.sweep('gloss_black', prof, [on_front(x, 3.105)[0] for x in xs], lambda i: ((lambda n: V((n.x, 0, n.z)).normalized())(on_front(xs[i], 3.105)[1]), V((0, 1, 0))))

    # ---- grille: black surround, slats with a mesh behind, all following the curve of the front
    patch(k, 'hole', inset(GRILLE, -.02), on_front, -.075, .2)
    band(k, 'gloss_black', GRILLE, -.05, on_front, .01, thick=.02)
    band(k, 'black', GRILLE, .012, on_front, .004, thick=.05)
    def half(y): return lerp(.70, .86, (y - .93) / .85)
    for i in range(6):
        y = 1.0 + i * .142; w = half(y) - .006; xs2 = [-w + 2 * w * j / 14 for j in range(15)]
        k.sweep('gloss_black' if i % 2 else 'steel', [(-.05, .018), (-.005, .030), (.012, .020), (.014, -.004), (.004, -.022), (-.05, -.028)],
                [on_front(x, y)[0] for x in xs2], lambda j, xs2=xs2, y=y: ((lambda n: V((n.x, 0, n.z)).normalized())(on_front(xs2[j], y)[1]), V((0, 1, 0))))
        line(d, 'alu', [(-w + .03, y + .0035), (w - .03, y + .0035)], .007, on_front, .0155)
    for i in range(5):
        y = 1.071 + i * .142
        for j in range(44):
            for s in sides:
                x = lerp(-half(y), half(y), (j + .5) / 44)
                a = on_front(x - .008 * s, y - .045, -.04)[0]; b = on_front(x + .008 * s, y + .045, -.04)[0]
                u = V((.0035, 0, 0)); d.quad('grille', a - u, a + u, b + u, b - u, V((0, 0, 1)))
    # the radar behind the bumper grille and a camera under the cowl
    k.box('black', on_front(0, 2.20, .012)[0], (.16, .05, .04), .01)

    # ---- headlights: black housing, two lenses, the daytime light as a blade, a clear cover
    def light(k2):
        patch(k2, 'black', inset(LIGHT, -.01), on_front, -.10, .08)
        band(k2, 'black', LIGHT, .01, on_front, -.004, thick=.10)
    k.mirrored(light)
    def lenses(k2, rich=True):
        for x, y, r in ((.925, 1.035, .052), (1.065, 1.055, .056)):
            p = on_front(x, y, -.085)[0]
            k2.lathe('chrome', p, (0, 0, 1), [(0, r + .012), (.03, r + .016), (.032, r + .004), (.016, r)], 20)
            k2.lathe(('lamp', 0), p + V((0, 0, .012)), (0, 0, 1), [(0, r), (.008, r * .9), (.018, r * .55), (.022, 0)], 18, 60)
    k.mirrored(lenses)
    def drl(k2):
        o = resample(inset(LIGHT, .024), .05)
        path = [(.855, 1.085), (.995, 1.165), (1.165, 1.18)]
        line(k2, ('lamp', 1), path, .022, on_front, -.02)
        line(k2, ('lamp', 1), [(.81, .962), (1.0, .962), (1.17, .972)], .012, on_front, -.02)
        line(k2, ('lamp', 4), [(1.178, 1.0), (1.178, 1.15)], .018, on_front, -.02)
        patch(k2, ('glass', 1), LIGHT, on_front, -.006, .07)
    k.mirrored(drl)

    # ---- the sides
    def side(k2):
        for w in (DOOR_WIN, REAR_WIN):
            patch(k2, ('glass', 0), w, on_side, -.012, .2); band(k2, 'black', w, .022, on_side, -.008)
            band(k2, 'rubber', w, -.012, on_side, .004, thick=.012)
    k.mirrored(side)
    def fine(k2):
        line(k2, 'hole', DOOR + [(4.5, 1.12)], .009, on_side, .0012)
        line(k2, 'hole', [(3.34, .90), (3.10, .90)], .008, on_side, .0012)
        # handle in its cup, lock, grab rail, side indicator
        patch(k2, 'black', rounded([(3.42, 1.80), (3.62, 1.80), (3.62, 1.895), (3.42, 1.895)], .03), on_side, .002, .1)
        k2.box('gloss_black', on_side(3.52, 1.862, .02)[0], (.022, .03, .17), .008)
        k2.tube('steel', [on_side(3.22, 1.12, -.01)[0], on_side(3.22, 1.14, .05)[0], on_side(3.22, 1.98, .05)[0], on_side(3.22, 2.0, -.01)[0]], .014, 8)
        k2.box(('lamp', 4), on_side(4.56, 1.52, .004)[0], (.014, .035, .11), .005)
        line(k2, 'hole', [(2.84, 1.0), (2.84, 3.5)], .006, on_side, .0012)
        # a flat locker lid behind the door
        line(k2, 'hole', rounded([(2.90, 1.10), (3.16, 1.10), (3.16, 1.66), (2.90, 1.66)], .03) + [(2.90, 1.13)], .006, on_side, .0012)
    d.mirrored(fine)

    # ---- mirrors on two arms, a kerb mirror over the door
    def mirrors(k2):
        for y, h, dz in ((2.68, .44, 0), (2.31, .22, .01)):
            k2.box('gloss_black', (1.475, y, 4.47 + dz), (.17, h, .13), .045, 3, rot=(0, .18, 0))
            k2.box('chrome', (1.468, y, 4.402 + dz), (.125, h - .06, .008), .003, rot=(0, .18, 0))
        k2.tube('black', [(1.17, 2.95, 4.50), (1.33, 2.95, 4.52), (1.455, 2.93, 4.50), (1.47, 2.88, 4.48)], .022, 8)
        k2.tube('black', [(1.20, 2.14, 4.60), (1.36, 2.15, 4.56), (1.455, 2.17, 4.49), (1.47, 2.21, 4.48)], .022, 8)
    k.mirrored(mirrors)
    d.mirrored(lambda k2: (k2.box('gloss_black', (1.31, 3.07, 4.05), (.16, .07, .24), .03, 2), k2.tube('black', [(1.18, 3.11, 4.05), (1.28, 3.10, 4.05)], .018, 6)))
    # front-view mirror at the passenger's corner
    d.tube('black', [(-1.02, 3.14, 4.50), (-1.03, 3.20, 4.68), (-1.03, 3.13, 4.80)], .016, 8)
    d.box('gloss_black', (-1.03, 3.08, 4.81), (.22, .13, .07), .03, 2, rot=(.5, 0, 0))

    # ---- bumper: painted, wrapped round to the wheel arch, steps in its sides, fog lamps, plate, lower lip
    brow = [(.37, 1.20, 4.97, .06, .20, 4.0), (.40, 1.225, 5.0, .06, .21, 4.0), (.55, 1.238, 5.032, .065, .21, 4.0), (.72, 1.242, 5.035, .065, .21, 4.0), (.84, 1.238, 5.01, .06, .21, 4.0), (.862, 1.23, 4.995, .06, .21, 4.0)]
    fogs = rounded([(.74, .50), (1.14, .53), (1.14, .68), (.78, .655)], .03)
    slot = rounded([(-.56, .745), (.56, .745), (.60, .84), (-.60, .84)], .02)
    steps = [rounded([(4.33, y), (4.66, y), (4.69, y + .13), (4.28, y + .13)], .02) for y in (.44, .66)]
    b = solid(brow, 8, 'bumper')
    cuts = [cutter(slot, FRONT_FN, 4.85, 5.3)]
    for s in sides:
        cuts += [cutter(circle(WHEELBASE, .5, .655), SIDE_FN, s * .72, s * 1.5), cutter(fogs if s > 0 else mirror(fogs), FRONT_FN, 4.80, 5.3)]
        cuts += [cutter(q, SIDE_FN, s * 1.06, s * 1.5) for q in steps]
    me = subtract(b, cuts)
    hull = solid(brow, 8, 'hull'); hm = hull.data.copy(); bpy.data.objects.remove(hull)
    tree = BVHTree.FromPolygons([v.co for v in hm.vertices], [p.vertices for p in hm.polygons])
    vn = [v.normal.copy() for v in hm.vertices]
    def near(p):
        c, n, i, dist = tree.find_nearest(p)
        ps = [hm.vertices[j] for j in hm.polygons[i].vertices]
        w = [1 / ((q.co - p).length + 1e-4) for q in ps]
        return sum((vn[q.index] * x for q, x in zip(ps, w)), V((0, 0, 0))).normalized(), dist
    def bclass(c, n):
        q, dist = near(c)
        if dist < .012 and q.dot(n) > .8 and abs(n.y) < .9: return ('paint', 0), lambda p: near(p)[0]
        return 'black', lambda p: None
    k.add_mesh(me, bclass)
    k.sweep('black', [(-.10, -.035), (.02, -.035), (.035, -.01), (.02, .03), (-.10, .03)],
            [V((x, .375, 4.975 - .065 * (x / 1.2) ** 2 - (0 if abs(x) < 1.0 else .9 * (abs(x) - 1.0) ** 1.6 * 2.5))) for x in [-1.18 + 2.36 * i / 18 for i in range(19)]], lambda i: (V((0, 0, 1)), V((0, 1, 0))))
    def fog(k2):
        k2.box('hole', (.96, .59, 4.80), (.42, .2, .02), 0)
        k2.lathe('chrome', (.90, .59, 4.88), (0, 0, 1), [(0, .05), (.03, .058), (.032, .046)], 16)
        k2.lathe(('lamp', 1), (.90, .59, 4.885), (0, 0, 1), [(0, .046), (.012, .03), (.015, 0)], 14, 60)
        k2.box(('lamp', 1), (1.05, .605, 4.87), (.12, .03, .02))
        for y in (.44, .66):
            k2.box('chequer', (1.13, y + .012, 4.49), (.17, .024, .36), .006)
    k.mirrored(fog)
    k.box('hole', (0, .79, 4.86), (1.2, .1, .02), 0)
    for i in range(3): d.box('steel', (0, .765 + i * .027, 4.965), (1.12, .009, .03), .003)
    plate(k, (0, .585, 5.041), 1)
    d.box('black', (0, .585, 5.034), (.56, .145, .008), .003)
    # towing eye covers
    for s in sides: d.cyl('black', (s * .48, .60, 5.02), (s * .48, .60, 5.036), .035, 14)

    # ---- front wheel arches
    def arch(k2):
        pts = [V((1.0, .5 + .655 * math.sin(a), WHEELBASE + .655 * math.cos(a))) for a in [math.radians(-8 + 196 * i / 20) for i in range(21)]]
        out = lambda i: (V((0, math.sin(math.radians(-8 + 196 * i / 20)), math.cos(math.radians(-8 + 196 * i / 20)))), V((1, 0, 0)))
        k2.sweep('black', [(-.022, -.26), (.0, -.26), (.0, .245), (.045, .245), (.045, .262), (-.022, .262)], pts, out)
        k2.box('rubber', (1.02, .33, WHEELBASE - .665), (.34, .34, .015), .004)
    k.mirrored(arch)

    # ---- the roof: air horns, spot lamps, aerial, a rail at the back for the deflector
    def roof(k2):
        x, y = .80, 3.86; z = 3.98
        k2.tube('chrome', [(x, y - .06, z), (x, y + .05, z), (x, y + .06, z + .03)], .014, 8)
        k2.lathe('chrome', (x, y + .085, z - .07), (0, 0, 1), [(0, 0), (.012, .04), (.06, .070), (.12, .080), (.13, .077)], 20, 40)
        k2.lathe(('lamp', 0), (x, y + .085, z + .045), (0, 0, 1), [(0, .073), (.012, .05), (.018, 0)], 18, 70)
        k2.lathe('chrome', (.34, 3.965, 3.05), (0, 0, 1), [(0, 0), (0, .025), (.05, .022), (.32, .028), (.42, .045), (.47, .07), (.475, .066), (.40, .03)], 14, 40)
        k2.box('black', (.34, 3.94, 3.16), (.05, .05, .06), .01)
        # marker lamps in the brow
        for x2 in (.22, .62, 1.0): patch(k2, ('lamp', 7), rounded([(x2 - .05, 3.168), (x2 + .05, 3.168), (x2 + .05, 3.19), (x2 - .05, 3.19)], .008), on_front, .004, .1, .006)
    d.mirrored(roof)
    d.tube('black', [(-.55, 3.88, 3.3), (-.55, 4.0, 3.27), (-.55, 4.25, 3.18)], .006, 5)

    # ---- side deflectors from the back of the cab to the trailer, with a rubber edge
    def fairing(k2):
        ys = [1.05 + (3.74 - 1.05) * i / 12 for i in range(13)]; o, i2, e0, e1 = [], [], [], []
        for y in ys:
            x = at_height(y)[1] - .006; z1 = CAB_BACK + .045; z0 = CAB_BACK - (.40 if y > 1.3 else .40 * max(.45, (y - .8) / .5))
            o.append([(x, y, z1), (x - .004, y, z0)]); i2.append([(x - .03, y, z1), (x - .034, y, z0)]); e0.append((x - .004, y, z0)); e1.append((x - .034, y, z0))
        k2.grid(('paint', 0), o, [[(1, .02, 0)] * 2] * 13, ao=False); k2.grid('black', i2, [[(-1, 0, 0)] * 2] * 13)
        k2.sweep('rubber', [(-.05, -.02), (.015, -.02), (.03, 0), (.015, .018), (-.05, .018)], [V(p) + V((-.013, 0, .0)) for p in e0], lambda i: (V((0, 0, -1)), V((1, 0, 0))))
    k.mirrored(fairing)
    # roof deflector closing the gap above
    k.prism(('paint', 0), rounded([(2.84, 3.70), (2.84, 3.90), (2.72, 3.955), (2.46, 3.985), (2.44, 3.955), (2.70, 3.78)], .015), SIDE_FN, -.95, .95, .01)


def interior(k):
    k.box('trim', (0, 1.02, 3.78), (2.3, .05, 1.95), 0)
    k.box('trim', (0, 1.98, 4.53), (2.28, .30, .42), .08, 3); k.box('seat', (.25, 2.13, 4.42), (1.25, .05, .30), .02, 2)
    k.box('hole', (.58, 2.12, 4.30), (.44, .17, .02), .01); k.box('hole', (.05, 2.10, 4.27), (.30, .18, .02), .01)
    for x in (.58, -.58):
        k.box('seat', (x, 1.58, 3.66), (.52, .16, .52), .05, 3); k.box('seat', (x, 1.98, 3.42), (.50, .74, .15), .05, 3, rot=(-.14, 0, 0))
        k.box('seat', (x, 2.46, 3.35), (.28, .20, .10), .04, 3, rot=(-.14, 0, 0)); k.box('steel', (x, 1.28, 3.64), (.3, .44, .3), .03)
    wheel_c = V((.58, 2.02, 4.10)); ax = V((0, .72, -.7)).normalized(); u = V((1, 0, 0)); w = ax.cross(u)
    k.tube('seat', [wheel_c + (u * math.cos(math.tau * i / 24) + w * math.sin(math.tau * i / 24)) * .225 for i in range(25)], .017, 6)
    for a in (0, math.pi, math.pi * 1.5): k.tube('seat', [wheel_c, wheel_c + (u * math.cos(a) + w * math.sin(a)) * .22], .014, 5)
    k.cyl('seat', wheel_c - ax * .03, wheel_c + ax * .02, .07, 14); k.tube('seat', [wheel_c, wheel_c - ax * .35], .035, 8)
    # the bunk, its curtain half open, the lining of the back wall
    k.box('curtain', (0, 1.86, 3.07), (2.2, .16, .42), .05, 2); k.box('panel', (0, 2.3, 2.85), (2.3, 1.6, .02), 0)
    for s in sides:
        for i in range(5): k.cyl('curtain', (s * (1.10 - i * .05), 1.95, 3.30), (s * (1.10 - i * .05), 3.02, 3.30), .03, 7, caps=False)


def driver():
    """The driver behind the wheel (shown while the lorry is on the road)."""
    k = Kit(); x = .58
    k.box('hivis', (x, 1.96, 3.58), (.40, .56, .24), .10, 4, rot=(-.10, 0, 0)); k.box('trousers', (x, 1.70, 3.72), (.36, .15, .46), .06, 3)
    k.lathe('skin', (x, 2.22, 3.585), (0, 1, 0), [(0, .05), (.06, .052), (.09, .075), (.15, .092), (.21, .09), (.26, .065), (.285, 0)], 14, 80)
    k.lathe('seat', (x, 2.40, 3.57), (0, 1, 0), [(0, .088), (.05, .097), (.10, .075), (.125, 0)], 14, 80)
    for s in sides:
        k.tube('hivis', [(x + s * .20, 2.14, 3.60), (x + s * .27, 1.98, 3.74), (x + s * .23, 1.97, 3.92)], .05, 8); k.tube('skin', [(x + s * .23, 1.97, 3.91), (x + s * .20, 2.03, 4.07)], .036, 7)
    for y in (1.84, 2.0): k.box('galva', (x, y, 3.70 + (1.9 - y) * .1), (.34, .035, .012), .002)
    return k


def plate(k, c, f):
    """A Dutch number plate, facing forwards (f = 1) or back (-1); stripes instead of characters."""
    c = V(c); k.box('plate_yellow', c, (.52, .11, .01), .003)
    k.box('plate_blue', c + V((-.235 * f, 0, .002 * f)), (.045, .106, .01), .002)
    for i, x in enumerate((-.165, -.105, -.02, .04, .1, .2)): k.box('black', c + V((x * f, 0, .004 * f)), (.04, .066, .005), .001)


def chassis(k, d):
    for s in sides:
        k.prism('steel', [(-.96, .76), (2.5, .76), (2.8, .70), (4.5, .70), (4.5, .95), (2.8, .98), (-.96, 1.04)], SIDE_FN, s * .39, s * .46, .004)
    for z in (-.88, -.35, .5, 1.3, 2.2, 3.0): k.box('steel', (0, .88, z), (.8, .16, .09), .01)
    k.box('steel', (0, .78, 3.9), (.9, .5, 1.1), .08, 2)                      # engine underside
    k.cyl('steel', (-.45, .95, 2.68), (-.45, .95, 2.45), .11, 14)
    # axles with their springs, the drive axle's housing, air bags and dampers
    k.cyl('steel', (-.85, .48, WHEELBASE), (.85, .48, WHEELBASE), .06, 10)
    k.lathe('steel', (-.5, .5, 0), (1, 0, 0), [(0, .09), (.25, .11), (.36, .21), (.5, .25), (.64, .21), (.75, .11), (1, .09)], 18, 60)
    k.cyl('steel', (0, .55, .2), (0, .74, 2.5), .055, 10)
    for s in sides:
        for z in (-.42, .42): d.lathe('rubber', (s * .43, .5, z), (0, 1, 0), [(0, 0), (0, .10), (.05, .135), (.11, .12), (.17, .135), (.24, .12), (.26, 0)], 14, 60)
        d.box('steel', (s * .43, .47, 0), (.09, .06, 1.1), .01); d.cyl('grey', (s * .33, .5, -.3), (s * .33, .9, -.15), .035, 8)
    # the fifth wheel: a plate with its slot and ramps on two brackets
    jaw = [(-.47, -.05), (-.43, .34), (-.22, .47), (.22, .47), (.43, .34), (.47, -.05), (.36, -.36), (.16, -.50), (.05, -.10), (-.05, -.10), (-.16, -.50), (-.36, -.36)]
    k.prism('steel', jaw, lambda a, b, e: V((a, 1.16 + e, KINGPIN + b)), 0, .055, .008)
    for s in sides: k.box('steel', (s * .42, 1.07, KINGPIN), (.07, .2, .42), .01); k.box('steel', (s * .26, 1.15, KINGPIN - .52), (.16, .03, .32), .008, rot=(-.28, 0, 0))
    d.cyl('grey', (0, 1.217, KINGPIN), (0, 1.219, KINGPIN), .10, 16)
    # catwalk with its slots, air tanks beneath
    k.box('chequer', (0, 1.08, 1.98), (1.05, .035, .85), .006)
    for i in range(7): d.box('hole', (0, 1.0985, 1.64 + i * .11), (.86, .002, .035), 0)
    for s in sides: d.lathe('galva', (s * .18, .66, .75), (0, 0, 1), [(0, 0), (.02, .09), (.06, .115), (.84, .115), (.88, .09), (.9, 0)], 16, 50)

    def side(k2):
        # the skirt between the axles: painted, with a black step panel, an aluminium edge and its marker lamps
        o = rounded([(.72, .40), (2.90, .40), (2.90, .865), (2.62, 1.0), (.72, 1.0)], [.05, .03, .02, .05, .12])
        k2.prism(('paint', 0), o, SIDE_FN, 1.195, 1.232, .007, ao=False)
        k2.prism('black', rounded([(2.12, .44), (2.86, .44), (2.86, .85), (2.58, .96), (2.12, .96)], .025), SIDE_FN, 1.222, 1.238, .004)
        for y in (.50, .72): k2.box('hole', (1.237, y + .06, 2.48), (.006, .10, .58), 0); k2.box('chequer', (1.232, y, 2.48), (.03, .022, .60), .005)
        k2.box('black', (1.212, .385, 1.80), (.045, .05, 2.16), .012)
        k2.box('steel', (.84, .70, 1.72), (.62, .50, 1.9), .04, 2)
        for z in (1.0, 1.75): k2.lamp('marker', (1.236, .93, z), (.012, .03, .09), .004)
        # drive axle: one round mudguard over the twin tyres, on its stay, with a flap
        aa = [math.radians(8 + 158 * i / 16) for i in range(17)]
        k2.sweep('black', [(0, -.33), (.018, -.33), (.018, .335), (-.055, .345), (-.055, .33), (0, .322)],
                 [V((.865, .5 + .585 * math.sin(a), .585 * math.cos(a))) for a in aa], lambda i: (V((0, math.sin(aa[i]), math.cos(aa[i]))), V((1, 0, 0))))
        k2.box('rubber', (.865, .40, -.60), (.62, .46, .014), .004); k2.tube('steel', [(.42, .95, .35), (.9, 1.04, .22)], .02, 6)
        # rear lamps: round-edged cluster on the end beam
        k2.box('black', (.86, .83, REAR - .005), (.50, .15, .07), .025, 2)
        k2.lamp('brake', (.97, .83, REAR - .042), (.15, .105, .014)); k2.lamp('left', (.82, .83, REAR - .042), (.10, .105, .014)); k2.lamp('reverse', (.70, .83, REAR - .042), (.08, .105, .014))
        k2.lamp('tail', (1.075, .83, REAR - .042), (.04, .105, .014))
    k.mirrored(side)
    k.box('black', (0, .83, REAR + .06), (2.0, .14, .07), .012)
    plate(k, (0, .83, REAR + .018), -1)
    # air and light lines to the trailer: three coils from the cab's back wall
    k.box('black', (0, 2.02, CAB_BACK - .03), (.7, .2, .06), .02, 2)
    for m, x in (('coil_red', -.2), ('coil_yellow', 0), ('coil_blue', .2)):
        pts = []
        for i in range(97):
            t = i / 96; a = t * math.tau * 11; r = .05 * min(1, 8 * t, 8 * (1 - t))
            pts.append((x + math.cos(a) * r, 2.0 - .5 * math.sin(t * math.pi / 2) - .16 * math.sin(t * math.pi) + math.sin(a) * r, CAB_BACK - .07 - t * .42))
        d.tube(m, pts, .009, 5)


# ---------------------------------------------------------------- wheels (radius 1, facing +x)
def tyre(k, x, w, seg=44):
    R, h = .5, w / 2; g, e = .009, .006
    half = [(h - .012, .292), (h - .002, .32), (h, .37), (h - .004, .42), (h - .014, .458), (h - .028, .482), (h - .045, .494), (h - .052, .498)]
    grooves = [w * f for f in (.30, .105)]
    for c in grooves: half += [(c + e, .5), (c + e * .7, .5 - g), (c - e * .7, .5 - g), (c - e, .5)]
    prof = [(-a, r) for a, r in half] + [(a, r) for a, r in reversed(half)]
    k.lathe('rubber', (x, 0, 0), (1, 0, 0), prof, seg, 32)


def rim_(k, x, w, dish, seg=36):
    h = w / 2
    k.lathe('rim', (x, 0, 0), (1, 0, 0), [(-h + .012, .296), (-h + .012, .282), (-h + .03, .272), (h - .05, .262), (h - .03, .276), (h - .013, .284), (h - .010, .297)], seg, 50)
    if dish == 'front': disc = [(h - .055, .262), (h - .035, .235), (h - .012, .205), (h - .002, .180), (h - .002, .135)]; hub = h - .002
    else: disc = [(-h + .05, .262), (-h + .06, .235), (-h + .035, .20), (-h + .03, .18), (-h + .03, .135)]; hub = -h + .03
    k.lathe('rim', (x, 0, 0), (1, 0, 0), disc, seg, 50)
    cap = [(hub, .137), (hub + .03, .128), (hub + .06, .115), (hub + .068, .095), (hub + .068, 0)] if dish == 'front' else [(hub, .137), (hub + .10, .128), (h - .02, .118), (h + .01, .095), (h + .012, 0)]
    k.lathe('steel' if dish != 'front' else 'grey', (x, 0, 0), (1, 0, 0), cap, 24, 40)
    for i in range(10):
        a = math.tau * i / 10
        c = V((0, math.cos(a), math.sin(a))); t = V((0, -math.sin(a), math.cos(a)))
        k.cyl('chrome', V((x + hub - .002, 0, 0)) + c * .158, V((x + hub + .028, 0, 0)) + c * .158, .0135, 6, bev=.004)
        # hand holes
        b = a + math.pi / 10; c = V((0, math.cos(b), math.sin(b))); t = V((0, -math.sin(b), math.cos(b)))
        p0, p1 = [V((x + q[0], 0, 0)) + c * q[1] for q in (disc[1], disc[2])]
        m, ax = (p0 + p1) / 2, (p0 - p1).normalized(); n = ax.cross(t); n = n if n.x > 0 else -n
        ring = [m + n * .0025 + ax * math.cos(math.tau * j / 12) * .017 + t * math.sin(math.tau * j / 12) * .030 for j in range(12)]
        ids = [k._vert(p, n) for p in ring]; k.face('hole', ids)
        big = [m + n * .0015 + ax * math.cos(math.tau * j / 12) * .021 + t * math.sin(math.tau * j / 12) * .034 for j in range(12)]
        k.face('grey', [k._vert(p, n) for p in big])


def wheel(kind):
    k = Kit()
    if kind == 'front': tyre(k, 0, .315); rim_(k, 0, .315, 'front')
    elif kind == 'drive':
        tyre(k, 0, .295); rim_(k, 0, .295, 'deep'); tyre(k, -.36, .295, 32); k.lathe('steel', (-.36, 0, 0), (1, 0, 0), [(-.1, .29), (-.1, .1), (-.1, 0)], 24)
    else: tyre(k, 0, .385); rim_(k, 0, .385, 'deep'); k.lathe('brake', (-.19, 0, 0), (1, 0, 0), [(-.02, 0), (-.02, .2), (.03, .2), (.03, .1)], 24)
    return k


def unit(k):
    """Wheels are stored at radius 1: the builder scales them to the tyre."""
    u = Kit(); u.add(k, scale=2); return u


def static_wheels():
    """The six wheels of a standing trailer in one mesh."""
    k = Kit(); w = wheel('trailer')
    for z in AXLES:
        for s in sides: k.add(w, (s * .95, .48, z), mirror=s < 0, scale=.96)
    return k


# ---------------------------------------------------------------- trailers
def underside(k, d):
    L, mid = T_FRONT - T_REAR, (T_FRONT + T_REAR) / 2
    for s in sides:
        # I-beams that step up over the tractor: web and flanges
        web = [(T_REAR + .15, .86), (-1.5, .86), (-.9, 1.02), (T_FRONT - .1, 1.02), (T_FRONT - .1, 1.19), (T_REAR + .15, 1.19)]
        k.prism('steel', web, SIDE_FN, s * .47, s * .485, 0)
        k.prism('steel', [(T_REAR + .15, .845), (-1.5, .845), (-.9, 1.005), (T_FRONT - .1, 1.005), (T_FRONT - .1, 1.02), (-.9, 1.02), (-1.5, .86), (T_REAR + .15, .86)], SIDE_FN, s * .41, s * .55, 0)
    for i in range(18): (k if i % 3 == 0 else d).box('steel', (0, 1.145, T_FRONT - .5 - i * .72), (2.4, .09, .06), 0)
    k.box('steel', (0, 1.205, KINGPIN + .1), (1.9, .02, 2.2), 0); d.cyl('grey', (0, 1.2, KINGPIN), (0, 1.1, KINGPIN), .045, 12)

    def side(k2):
        # landing legs: outer and inner tube, foot, brace
        z = -1.6
        k2.box('black', (.95, .86, z), (.13, .68, .13), .012); k2.box('galva', (.95, .42, z), (.10, .62, .10), .01)
        k2.box('black', (.95, .05, z), (.24, .03, .28), .01); k2.box('black', (.95, .09, z), (.10, .06, .12), .02)
        k2.tube('black', [(.95, .70, z), (.95, 1.08, z - .55)], .025, 6)
        # side guard: two rounded aluminium rails on brackets
        for y in (.60, .90): k2.box('alu', (1.235, y, -3.76), (.035, .12, 3.72), .012)
        for zz in (-2.2, -3.76, -5.3): k2.box('steel', (1.205, .86, zz), (.03, .62, .06), .005); k2.box('steel', (.88, 1.10, zz), (.66, .05, .06), 0)
        # mudguards: a round one per wheel, flap behind the last
        for z2 in AXLES:
            aa = [math.radians(24 + 132 * i / 10) for i in range(11)]
            k2.sweep('black', [(0, -.2), (.014, -.2), (.014, .2), (-.03, .212), (-.03, .2), (0, .194)], [V((.95, .48 + .545 * math.sin(a), z2 + .545 * math.cos(a))) for a in aa], lambda i, aa=aa: (V((0, math.sin(aa[i]), math.cos(aa[i]))), V((1, 0, 0))))
            # hub carrier, trailing arm, air bag, brake cylinder, damper
            d2.box('steel', (.5, .62, z2 + .25), (.10, .09, .78), .015, rot=(-.28, 0, 0)); d2.box('steel', (.5, .85, z2 + .6), (.12, .32, .14), .02)
            d2.lathe('rubber', (.5, .62, z2 - .33), (0, 1, 0), [(0, 0), (0, .11), (.05, .145), (.12, .13), (.19, .145), (.25, .12), (.25, 0)], 12, 60)
            d2.cyl('galva', (.33, .56, z2 + .12), (.33, .56, z2 + .32), .075, 12); d2.cyl('grey', (.36, .5, z2), (.36, .95, z2 + .22), .028, 7)
        k2.box('rubber', (.95, .46, AXLES[-1] - .60), (.40, .52, .014), .004)
        # rear: lamp cluster in a rounded housing, bumper stay, side marker lamps and tape
        k2.box('black', (.95, .96, T_REAR + .085), (.60, .18, .09), .03, 2)
        k2.lamp('brake', (1.10, .96, T_REAR + .038), (.20, .125, .014)); k2.lamp('left', (.90, .96, T_REAR + .038), (.16, .125, .014)); k2.lamp('reverse', (.75, .96, T_REAR + .038), (.09, .125, .014))
        k2.lamp('tail', (1.222, .96, T_REAR + .038), (.03, .125, .014))
        k2.box('steel', (.56, .74, T_REAR + .20), (.07, .50, .12), .01)
        k2.cyl('rubber', (1.18, 1.14, T_REAR + .06), (1.18, 1.14, T_REAR - .012), .055, 12)
        k2.lamp('tail', (T_HALF - .10, T_TOP - .07, T_REAR - .027), (.13, .04, .014))
    def small(k2):
        for i in range(5): k2.lamp('marker', (T_HALF + .016, 1.18, T_FRONT - 1.0 - i * 2.9), (.02, .032, .10), .005)
        for i in range(15): k2.box('tape_yellow', (T_HALF + .0265, 1.305, T_FRONT - .6 - i * .9), (.002, .045, .45), 0)
        k2.lamp('marker', (T_HALF - .12, T_TOP - .07, T_FRONT + .012), (.09, .03, .02))
    d2 = Kit(); k.mirrored(side); dd = Kit(); dd.add(d2)
    # side() filled d2 once (left); both sides belong in the detail mesh
    d.add(dd); d.add(dd, mirror=True); d.mirrored(small)
    for z2 in AXLES: d.cyl('steel', (-.8, .48, z2), (.8, .48, z2), .065, 10)
    k.box('black', (0, .78, -1.6), (1.78, .06, .05), .01)
    d.tube('galva', [(1.02, .92, -1.6), (1.15, .92, -1.6), (1.17, .90, -1.6), (1.17, .68, -1.66), (1.24, .66, -1.67)], .014, 7)
    # pallet box on the left, its lid and latches; air tank and electronic box on the right
    k.box('black', (.80, .76, -2.95), (.72, .56, 1.3), .02, 2); d.box('grey', (1.166, .76, -2.95), (.012, .46, 1.18), .004)
    for z in (-2.55, -3.35): d.box('galva', (1.176, .95, z), (.018, .09, .05), .005)
    k.lathe('galva', (-.78, .76, -3.5), (0, 0, 1), [(0, 0), (.03, .12), (.08, .15), (.92, .15), (.97, .12), (1.0, 0)], 18, 50)
    d.box('black', (-.75, .80, -2.25), (.3, .3, .2), .03, 2)
    # spare wheel lying in its basket
    k.lathe('rubber', (0, .62, -10.0), (0, 1, 0), [(0, .27), (.01, .44), (.05, .485), (.25, .485), (.29, .44), (.30, .27)], 28, 50); k.lathe('rim', (0, .66, -10.0), (0, 1, 0), [(0, .28), (.06, .2), (.06, 0)], 20)
    for s in sides: d.box('galva', (s * .3, .60, -10.0), (.05, .03, 1.1), .005)
    # underrun bar, plate, tape
    k.box('galva', (0, .53, T_REAR + .12), (2.38, .14, .09), .03, 2); plate(k, (0, .90, T_REAR + .05), -1); k.box('black', (0, .90, T_REAR + .075), (.56, .15, .04), .01)
    d.box('tape_red', (0, 1.19, T_REAR - .032), (T_HALF * 2 - .5, .05, .002), 0)
    # front wall: connector panel with its couplings
    k.box('grey', (0, 1.55, T_FRONT + .015), (.62, .26, .03), .01)
    for m, x in (('coil_red', -.2), ('coil_yellow', -.07), ('coil_blue', .07), ('black', .2)): d.cyl(m, (x, 1.55, T_FRONT + .03), (x, 1.55, T_FRONT + .055), .035, 10)


def box_trailer():
    k, d = Kit(), Kit(); L, mid, H = T_FRONT - T_REAR, (T_FRONT + T_REAR) / 2, T_TOP - T_FLOOR; ym = (T_TOP + T_FLOOR) / 2
    for s in sides: k.box('white', (s * 1.27, ym, mid), (.06, H, L), 0, ao=False)
    k.box('white', (0, T_TOP - .03, mid), (2.48, .06, L), 0, ao=False); k.box('white', (0, ym, T_FRONT - .04), (2.48, H - .12, .08), 0, ao=False)
    k.box('deck', (0, T_FLOOR - .03, mid), (2.48, .06, L), 0, ao=False)
    def side(k2):
        # rails along top and bottom, the front corner post with its hinge blocks, the steel rear frame
        k2.box('alu', (T_HALF + .002, T_TOP - .045, mid), (.03, .09, L), .012, ao=False); k2.box('alu', (T_HALF + .006, T_FLOOR + .055, mid), (.036, .15, L), .012, ao=False)
        k2.box('alu', (T_HALF - .012, ym, T_FRONT - .035), (.05, H, .10), .02, 2, ao=False); k2.box('galva', (T_HALF - .028, ym, T_REAR + .04), (.085, H, .09), .01, ao=False)
    k.mirrored(side)
    k.box('galva', (0, T_TOP - .05, T_REAR + .03), (T_HALF * 2, .10, .10), .01, ao=False); k.box('galva', (0, T_FLOOR - .065, T_REAR + .02), (T_HALF * 2, .12, .10), .012, ao=False)
    k.box('alu', (0, T_TOP - .03, T_FRONT - .01), (T_HALF * 2 - .02, .07, .05), .02, 2, ao=False)
    def small(k2):
        for i in range(1, 11): k2.box('grey', (T_HALF + .0008, ym, T_FRONT - i * L / 11), (.0012, H - .20, .005), 0, ao=False)
        k2.box('alu', (T_HALF - .07, T_FLOOR + .14, mid), (.02, .26, L - .2), 0, ao=False)
        for y in (1.5, 2.3, 3.1, 3.75): k2.box('galva', (T_HALF + .008, y, T_REAR + .05), (.03, .10, .09), .008)
        for i in range(27): k2.box('galva', (T_HALF + .0245, T_FLOOR + .10, T_FRONT - .3 - i * .5), (.003, .012, .012), 0)
    d.mirrored(small)
    # LED strip and load-securing rails in the hold
    for s in sides: d.box('alu', (s * 1.235, 2.55, mid), (.012, .05, L - .3), 0, ao=False); d.box('led', (s * 1.1, T_TOP - .068, mid), (.05, .012, L - .6), 0, ao=False)
    underside(k, d)
    return k, d


def curtain_trailer():
    k, d = Kit(), Kit(); L, mid, H = T_FRONT - T_REAR, (T_FRONT + T_REAR) / 2, T_TOP - T_FLOOR; ym = (T_TOP + T_FLOOR) / 2
    k.box('panel', (0, T_TOP - .05, mid), (T_HALF * 2 - .03, .06, L), .01, ao=False); k.box('alu', (0, ym, T_FRONT - .04), (T_HALF * 2 - .02, H, .08), .02, 2, ao=False)
    k.box('deck', (0, T_FLOOR - .03, mid), (2.5, .06, L), 0, ao=False)
    k.box('galva', (0, T_TOP - .06, T_REAR + .04), (T_HALF * 2, .11, .10), .01, ao=False)
    k.box('galva', (0, T_FLOOR - .065, T_REAR + .02), (T_HALF * 2, .12, .10), .012, ao=False)
    def side(k2):
        k2.box('alu', (T_HALF - .005, T_TOP - .06, mid), (.05, .12, L), .015, ao=False); k2.box('alu', (T_HALF, T_FLOOR + .005, mid), (.05, .11, L), .015, ao=False)
        k2.box('galva', (T_HALF - .03, ym, T_REAR + .05), (.09, H, .11), .01, ao=False)
        # the tarpaulin: soft folds between the straps, pulled flat at the top, drawn in at the bottom
        nz, zs = 132, []; rows, nn = [], []; ys = [T_TOP - .115, T_TOP - .3, 3.0, 2.2, T_FLOOR + .25, T_FLOOR + .07]
        amp = [0, .006, .012, .013, .010, .003]
        f = lambda z: math.sin((z - T_FRONT) / .62 * math.tau) + .45 * math.sin((z - T_FRONT) / .207 * math.tau + .8)
        for y, a in zip(ys, amp):
            r, q = [], []
            for i in range(nz + 1):
                z = lerp(T_FRONT - .02, T_REAR + .10, i / nz); e = .01
                r.append((T_HALF - .006 + a * f(z), y, z)); q.append((1, 0, -a * (f(z + e) - f(z - e)) / (2 * e)))
            rows.append(r); nn.append(q)
        k2.grid(('paint', 0), rows, nn, ao=False)
        k2.quad('panel', (1.262, T_FLOOR, T_FRONT - .08), (1.262, T_FLOOR, T_REAR + .1), (1.262, T_TOP - .08, T_REAR + .1), (1.262, T_TOP - .08, T_FRONT - .08), n=(-1, 0, 0))
    k.mirrored(side)
    def small(k2):
        for i in range(21):
            z = T_FRONT - .47 - i * .62
            k2.box('grey', (T_HALF + .016, T_FLOOR + .17, z), (.003, .24, .045), 0); k2.box('galva', (T_HALF + .024, T_FLOOR + .14, z), (.022, .10, .05), .006); k2.box('grey', (T_HALF + .018, T_FLOOR + .06, z), (.006, .16, .03), 0)
        for z in (T_FRONT - .05, T_REAR + .12): k2.cyl('galva', (T_HALF - .0, T_FLOOR + .05, z), (T_HALF - .0, T_TOP - .1, z), .02, 8)
    d.mirrored(small); underside(k, d)
    return k, d


def door(s):
    """A rear door, hinged at the origin; s = which side its hinge is on. Outside faces -z."""
    k = Kit(); h, w = 2.67, 1.29; c = -s * (w / 2 + .035)
    k.box(('paint', 0), (c, 0, 0), (w, h, .04), .008, ao=False)
    k.box('rubber', (-s * (w + .030), 0, -.022), (.03, h - .02, .012), .004)
    for y in (-h / 2 + .012, h / 2 - .012): k.box('rubber', (c, y, -.022), (w - .03, .02, .010), .003)
    for f in (.30, .74):
        x = -s * (.035 + w * f)
        k.cyl('galva', (x, -h / 2 + .03, -.045), (x, h / 2 - .03, -.045), .017, 10)
        for y in (-h / 2 + .06, h / 2 - .06): k.box('galva', (x, y, -.038), (.10, .07, .045), .012)
        for y in (-.95, -.05, .85): k.box('galva', (x, y, -.034), (.085, .045, .035), .010)
        # the handle lies flat in its keeper
        k.tube('galva', [(x, -.42, -.058), (x - s * .05, -.42, -.066), (x - s * .30, -.40, -.066)], .011, 7); k.box('galva', (x - s * .27, -.40, -.040), (.07, .09, .04), .01)
    for y in (-1.05, -.35, .35, 1.05): k.box('galva', (-s * .075, y, -.026), (.15, .085, .014), .004); k.cyl('galva', (0, y - .06, -.01), (0, y + .06, -.01), .017, 8)
    k.box('tape_red', (-s * (.035 + w * .52), -h / 2 + .10, -.0215), (w - .12, .05, .002), 0); k.box('tape_red', (-s * .175, 0, -.0215), (.045, h - .3, .002), 0)
    return k


def reefer():
    k = Kit(); z = T_FRONT; y0, y1 = 1.98, 3.86
    for lo, hi, m, dz in ((y0, 2.56, 'grey', .46), (2.56, y1, 'panel', .54)):
        rows, nn = [], []
        for y in ([lo, lo + .05, hi] if m == 'grey' else [lo, hi - .12, hi - .03, hi]):
            e = .06 if (m != 'grey' and y == hi) else .02 if (m != 'grey' and y == hi - .03) else .03 if y == lo and m == 'grey' else 0
            w, r, f = 1.03 - e, .14, dz - e; pts, q = [], []
            pts.append((w, y, z)); q.append((1, 0, 0))
            for i in range(7):
                a = math.pi / 2 * i / 6; pts.append((w - r + r * math.cos(a), y, z + f - r + r * math.sin(a))); q.append((math.cos(a), .0 if e == 0 else .5, math.sin(a)))
            pts += [(-p[0], p[1], p[2]) for p in reversed(pts)]; q += [(-p[0], p[1], p[2]) for p in reversed(q)]
            rows.append(pts); nn.append(q)
        k.grid(m, rows, nn)
        ids = [k._vert(p, (0, 1, 0)) for p in rows[-1]]; k.face(m, ids); k.face(m, [k._vert(p, (0, -1, 0)) for p in rows[0]])
    f = z + .54
    # two fans behind a round guard, slatted intake below, the display
    for s in sides:
        k.lathe('black', (s * .45, 3.34, f - .01), (0, 0, 1), [(.012, 0), (.012, .33), (.03, .345), (.03, .365), (.005, .375)], 28, 50)
        for r in (.07, .14, .21, .28): k.lathe('grey', (s * .45, 3.34, f + .012), (0, 0, 1), [(0, r), (.008, r + .005), (0, r + .010)], 24, 20)
        for a in range(3): k.box('grey', (s * .45, 3.34, f + .016), (.66, .014, .008), .002, rot=(0, 0, math.pi * a / 3))
    for i in range(9): k.box('black', (0, 2.64 + i * .034, f + .004), (1.62, .016, .016), .004)
    for i in range(6): k.box('black', (0, 2.10 + i * .062, z + .464), (1.5, .03, .014), .004)
    k.box('black', (.80, 2.30, z + .44), (.22, .30, .07), .02, 2); k.box('hole', (.80, 2.36, z + .477), (.15, .08, .004), 0)
    line_x = [(-.995, 1), (.995, 1)]
    for x, _ in line_x: k.box('hole', (x, 3.2, z + .25), (.085, 1.1, .006), 0)
    return k


# ---------------------------------------------------------------- the yard shunter
def shunter():
    k = Kit(); cx, cz = .42, 3.15
    for s in sides: k.prism('steel', [(-1.25, .66), (4.0, .62), (4.0, .95), (1.6, .98), (-1.25, .92)], SIDE_FN, s * .40, s * .50, .006)
    for z in (-1.1, -.2, .9, 2.0, 3.0, 3.9): k.box('steel', (0, .80, z), (.84, .2, .12), .01)
    k.box('steel', (0, .74, 4.08), (2.42, .46, .20), .05, 3); k.box('tape_yellow', (0, .90, 4.183), (2.2, .05, .006), .002)
    # wheels: a wide single tyre each
    w = Kit(); tyre(w, 0, .44, 36); rim_(w, 0, .44, 'deep', 30)
    for z in (0, 2.85):
        k.cyl('steel', (-.8, .56, z), (.8, .56, z), .08, 10)
        for s in sides: k.add(w, (s * .98, .56, z), mirror=s < 0, scale=1.12)
    def guards(k2):
        for z in (0, 2.85):
            aa = [math.radians(22 + 136 * i / 12) for i in range(13)]
            k2.sweep('black', [(0, -.25), (.02, -.25), (.02, .25), (-.04, .262), (-.04, .245), (0, .24)], [V((.98, .56 + .64 * math.sin(a), z + .64 * math.cos(a))) for a in aa], lambda i, aa=aa: (V((0, math.sin(aa[i]), math.cos(aa[i]))), V((1, 0, 0))))
        k2.box('black', (1.04, .76, 4.196), (.24, .17, .03), .02, 2); k2.lamp('headlight', (1.00, .76, 4.213), (.12, .11, .012)); k2.lamp('left', (1.105, .76, 4.213), (.06, .11, .012))
        k2.box('black', (.60, .80, -1.27), (.34, .14, .05), .02, 2); k2.lamp('brake', (.68, .80, -1.298), (.13, .09, .012)); k2.lamp('left', (.54, .80, -1.298), (.10, .09, .012))
    k.mirrored(guards)
    # the cab: one seat, glass all round between slim posts
    hw, hz = .775, .875; x = lambda s: cx + s * hw
    k.box(('paint', 0), (cx, 1.43, cz), (hw * 2, .96, hz * 2), .05, 3); k.box(('paint', 0), (cx, 3.17, cz), (hw * 2 + .03, .15, hz * 2 + .05), .06, 3)
    for s in sides:
        for t in sides: k.box(('paint', 0), (x(s) - s * .045, 2.5, cz + t * (hz - .045)), (.09, 1.25, .09), .025, 2)
        k.box(('glass', 0), (x(s) - s * .03, 2.5, cz), (.012, 1.2, hz * 2 - .16), 0); k.box('black', (x(s) - s * .028, 1.94, cz), (.02, .05, hz * 2 - .16), .005)
    for t in sides: k.box(('glass', 0), (cx, 2.5, cz + t * (hz - .03)), (hw * 2 - .16, 1.2, .012), 0); k.box('black', (cx, 1.94, cz + t * (hz - .028)), (hw * 2 - .16, .05, .02), .005)
    k.box('seat', (cx, 1.98, cz - .15), (.5, .14, .5), .05, 3); k.box('seat', (cx, 2.32, cz - .40), (.48, .66, .13), .05, 3); k.box('trim', (cx, 2.0, cz + .62), (1.2, .28, .24), .05, 2)
    k.tube('seat', [(cx + .18 * math.cos(math.tau * i / 18), 2.24 + .09 * math.sin(math.tau * i / 18), cz + .38 + .13 * math.sin(math.tau * i / 18)) for i in range(19)], .014, 6)
    k.tube('black', [(cx - .35, 2.06, cz + hz + .01), (cx + .15, 2.55, cz + hz + .012)], .012, 6)
    line_ = [(x(1) + .002, y, cz - .52) for y in (1.02, 1.9)]; k.box('hole', (line_[0][0], 1.46, cz - .52), (.003, .84, .008), 0); k.box('hole', (line_[0][0], 1.46, cz + .45), (.003, .84, .008), 0)
    k.box('black', (x(1) + .012, 1.72, cz - .38), (.03, .04, .16), .01)
    k.tube('steel', [(x(1), 1.2, cz - .62), (x(1) + .07, 1.22, cz - .62), (x(1) + .07, 2.4, cz - .62), (x(1), 2.42, cz - .62)], .016, 8)
    for y in (.62, .88): k.box('chequer', (x(1) - .06, y, 1.98), (.46, .035, .34), .008)
    for s in sides: k.tube('black', [(x(s), 2.95, cz + hz - .05), (x(s) + s * .22, 2.9, cz + hz + .10)], .014, 6); k.box('gloss_black', (x(s) + s * .24, 2.72, cz + hz + .10), (.16, .32, .07), .03, 2)
    # work lamps on the roof, back and front
    for s in sides:
        for t in sides: k.box('black', (cx + s * .6, 3.29, cz + t * .78), (.15, .10, .07), .02, 2); k.lamp('headlight', (cx + s * .6, 3.29, cz + t * .819), (.12, .07, .008))
    # battery pack beside the cab with its vents and plug
    k.box(('paint', 0), (-.72, 1.42, 3.2), (.90, 1.12, 1.62), .05, 3)
    for i in range(6): k.box('hole', (-1.172, 1.62 - i * .06, 3.2), (.003, .025, 1.1), 0)
    k.box('black', (-1.165, 1.75, 3.75), (.02, .14, .14), .03, 2); k.box('chequer', (.0, .99, 1.85), (1.3, .03, .75), .008)
    k.box('black', (.2, 2.1, 2.2), (.5, .5, .06), .03, 2)
    for m, xx in (('coil_red', .05), ('coil_yellow', .2), ('coil_blue', .35)):
        k.tube(m, [(xx + .045 * min(1, 6 * t, 6 * (1 - t)) * math.cos(t * 50), 2.0 - .75 * t + .045 * math.sin(t * 50), 2.14 - .6 * t) for t in [i / 60 for i in range(61)]], .009, 5)
    lift = Kit()
    lift.prism('steel', [(-.47, -.05), (-.43, .34), (-.22, .47), (.22, .47), (.43, .34), (.47, -.05), (.36, -.36), (.16, -.50), (.05, -.10), (-.05, -.10), (-.16, -.50), (-.36, -.36)], lambda a, b, e: V((a, -.04 + e, -.35 + b)), 0, .06, .008)
    for s in sides: lift.box('tape_yellow', (s * .30, -.13, -.25), (.12, .15, 1.5), .02, 2); lift.cyl('galva', (s * .30, -.35, -.2), (s * .30, -.12, -.5), .04, 10)
    lift.box('steel', (0, -.09, -.42), (.9, .1, .5), .02)
    return k, lift


# ---------------------------------------------------------------- output
def tractor():
    k, d = Kit(), Kit(); cab(k, d); chassis(k, d); interior(k)
    return k, d


def far_tractor():
    """The tractor for further away: no interior, thinned out, dark glass instead of a view inside."""
    k, d = Kit(), Kit(); cab(k, d); chassis(k, d); return k


def far_wheel(x=(0,), w=.34, seg=14):
    k = Kit(); h = w / 2
    for c in x:
        k.lathe('rubber', (c, 0, 0), (1, 0, 0), [(-h, .29), (-h, .46), (-h + .04, .498), (h - .04, .498), (h, .46), (h, .29)], seg, 50)
        k.lathe('rim', (c, 0, 0), (1, 0, 0), [(h - .01, .29), (h - .07, .25), (h - .05, .14)], seg, 50); k.lathe('grey', (c, 0, 0), (1, 0, 0), [(h - .05, .14), (h - .01, .10), (h - .01, 0)], 8, 50)
    return k


def far_static_wheels():
    k = Kit(); w = far_wheel(w=.385)
    for z in AXLES:
        for s in sides: k.add(w, (s * .95, .48, z), mirror=s < 0, scale=.96)
    return k


def models():
    t, td = tractor(); b, bd = box_trailer(); c, cd = curtain_trailer(); s, sl = shunter()
    return {'tractor': t, 'tractor_detail': td, 'driver': driver(), 'wheel_front': unit(wheel('front')), 'wheel_drive': unit(wheel('drive')), 'wheel_trailer': unit(wheel('trailer')),
            'trailer_wheels': static_wheels(), 'trailer_box': b, 'trailer_box_detail': bd, 'trailer_curtain': c, 'trailer_curtain_detail': cd, 'leaf_left': door(-1), 'leaf_right': door(1),
            'reefer': reefer(), 'shunter': s, 'shunter_lift': sl,
            'tractor_far': far_tractor(), 'wheel_far': unit(far_wheel()), 'wheel_drive_far': unit(far_wheel((0, -.36), .295)), 'trailer_wheels_far': far_static_wheels()}


AO = {'tractor': (1.0, True), 'tractor_detail': None, 'trailer_box': (1.0, True), 'trailer_curtain': (1.0, True), 'trailer_wheels': (.4, False), 'shunter': (.9, True), 'reefer': (.4, False),
      'wheel_front': (.35, False), 'wheel_drive': (.35, False), 'wheel_trailer': (.35, False), 'driver': (.3, False), 'tractor_far': (1.0, True), 'trailer_wheels_far': (.4, False), 'wheel_far': (.35, False), 'wheel_drive_far': (.35, False)}
THIN = {'tractor_far': .2}


def main():
    args = sys.argv[sys.argv.index('--') + 1:]; mode = args[0]
    here = os.path.dirname(os.path.abspath(__file__)); root = os.path.abspath(os.path.join(here, '..', '..', '..'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import lorry_out
    (lorry_out.preview if mode == 'preview' else lorry_out.share)(sys.modules[__name__], args[1], args[2:])


if __name__ == '__main__': main()
