"""A survivors' fort: palisade, scrap walls, huts, sheds, two watchtowers, yard, truck. Blender Z-up metres, built with the gate on +Y.
The origin is the middle of the yard, on the ground. FAR = True builds the light version without bevels."""
import math, random
from nature import V, Wood, Matrix, noise, rock
FAR = False
H = 3.25                    # height of the palisade
RUST = [(.26, .13, .075, 1), (.19, .115, .08, 1), (.21, .195, .17, 1), (.10, .145, .15, 1), (.25, .22, .175, 1), (.14, .125, .11, 1)]


class Fort(Wood):
    def add(s, vs, fs, mat, *r, **k):
        """the plain version uses fewer materials: every one is a draw call"""
        if FAR: mat = s.plain.get(mat, mat)
        return super().add(vs, fs, mat, *r, **k)
    plain = {'wood': 'plank', 'canvas': 'plank', 'brass': 'steel', 'rubber': 'steel', 'pane': 'steel', 'pane_dark': 'steel'}
    def beam(s, a, b, w, d, mat='plank', *r, **k):
        if FAR: k['bev'] = 0
        super().beam(a, b, w, d, mat, *r, **k)

    def log(s, x, y, h, r, lean=(0, 0), mat='log', tip=.42, z0=-.35):
        """upright pointed log with a dark foot"""
        n = 5 if FAR else 10; k = s.q.randrange(8); o = s.q.random(); t = s.q.uniform(.72, 1.16); ph = s.q.uniform(0, 6.28)
        rings = [(z0, 1.03, .5), (.5, 1.0, .92), (h - tip, .90, 1.0), (h - tip * .10, .16, 1.25)]
        if FAR: rings = [rings[0], rings[2], rings[3]]
        vs, fs, col, nr = [], [], [], []
        for z, q, c in rings:
            for i in range(n + 1):
                a = ph + 6.2832 * i / n; d = V((math.cos(a), math.sin(a), 0)); w = 1 + .07 * math.sin(a * 3 + o * 9)
                u = abs((i / n * 2) % 2 - 1)      # mirrored, so the bark joins without a seam
                vs.append((V((x + lean[0] * z, y + lean[1] * z, z)) + d * r * q * w, ((k + .08 + u * .84) / 8 if mat == 'log' else u * 1.6, o + z / 1.6))); col.append((t * c, t * c, t * c * (1.06 if z > h - .2 else 1), 1)); nr.append((d + V((0, 0, .5 if z > h - .2 else 0))).normalized())
        for j in range(len(rings) - 1):
            for i in range(n): b = j * (n + 1) + i; fs.append((b, b + 1, b + n + 2, b + n + 1))
        b = (len(rings) - 1) * (n + 1); fs.append(tuple(range(b, b + n))); s.add(vs, fs, mat, col, nr)

    def pole(s, a, b, r, r2=None, mat='log', tone=None, seg=8, caps=True):
        """round pole or trunk between two points"""
        a, b = V(a), V(b); n = 5 if FAR else seg + seg % 2; z = (b - a).normalized(); x = z.cross(V((0, 0, 1)) if abs(z.z) < .9 else V((0, 1, 0))).normalized(); y = z.cross(x); r2 = r if r2 is None else r2; k = s.q.randrange(8); o = s.q.random(); t = tone or s.q.uniform(.75, 1.15); L = (b - a).length; vs, nr, fs = [], [], []
        for p, q in ((a, r), (b, r2)):
            for i in range(n + 1): c = 6.2832 * i / n; d = x * math.cos(c) + y * math.sin(c); u = abs((i / n * 2) % 2 - 1); vs.append((p + d * q, ((k + .08 + u * .84) / 8 if mat == 'log' else u * 1.4, o + (0 if p is a else L / 1.6)))); nr.append(d)
        for i in range(n): fs.append((i, i + 1, i + n + 2, i + n + 1))
        s.add(vs, fs, mat, (t, t, t, 1), nr)
        if caps:
            for p, q, sg in ((a, r, -1), (b, r2, 1)):
                R = [(p + (x * math.cos(6.2832 * i / n) + y * math.sin(6.2832 * i / n)) * q, ((k + .5 + .4 * math.cos(6.2832 * i / n)) / 8, o + .06 * math.sin(6.2832 * i / n))) for i in range(n)]; s.add(R, [tuple(range(n)) if sg > 0 else tuple(range(n - 1, -1, -1))], 'wood', (1.25 * t, 1.12 * t, .95 * t, 1), [z * sg] * n)

    def sheet(s, p, d, w, h, col=None, tilt=.0, up=None, fold=.105, amp=.018, mat='scrap'):
        """corrugated sheet; p lower left corner, d direction of the width"""
        p, d = V(p), V(d).normalized(); u = V(up).normalized() if up else (V((0, 0, 1)) + d.cross(V((0, 0, 1))) * tilt).normalized(); nn = d.cross(u).normalized(); n = max(2, int(w / fold * (1 if FAR else 2))); col = col or s.q.choice(RUST); t = s.q.uniform(.8, 1.15); col = (col[0] * t, col[1] * t, col[2] * t, 1); o = s.q.random()
        for sg in (1, -1):
            vs, nr, fs = [], [], []
            for i in range(n + 1):
                a = i * (math.pi / (1 if FAR else 1)); f = (i % 2 * 2 - 1) if not FAR else 0; q = p + d * (w * i / n) + nn * (amp * f + sg * .0015); sl = 0
                for z in (0, h): vs.append((q + u * z, (o + w * i / n * .5, (z / h if z else 0)))); nr.append(nn * sg)
            for i in range(n):
                a = i * 2; f = (a, a + 2, a + 3, a + 1); fs.append(f if sg > 0 else f[::-1])
            # flat faces: split the vertices so every fold catches the light
            for f in fs: q = [vs[i] for i in f]; m = (q[1][0] - q[0][0]).cross(q[2][0] - q[0][0]).normalized(); s.add(q, [(0, 1, 2, 3)], mat, col, [m] * 4)

    def cyl(s, c, r, h, mat, col, seg=14, axis=(0, 0, 1), rings=()):
        """closed drum; rings: (height 0..1, extra radius)"""
        c, z = V(c), V(axis).normalized(); n = 7 if FAR else seg; x = z.cross(V((0, 0, 1)) if abs(z.z) < .9 else V((0, 1, 0))).normalized(); y = z.cross(x); prof = [(0, r)]
        if not FAR:
            for q, e in rings: prof += [(h * q - .012, r), (h * q, r + e), (h * q + .012, r)]
        prof += [(h, r)]; vs, nr, fs = [], [], []
        for k, q in prof:
            for i in range(n + 1): a = 6.2832 * i / n; d = x * math.cos(a) + y * math.sin(a); vs.append((c + z * k + d * q, (i / n * 1.5, k))); nr.append(d)
        for j in range(len(prof) - 1):
            for i in range(n): b = j * (n + 1) + i; fs.append((b, b + 1, b + n + 2, b + n + 1))
        s.add(vs, fs, mat, col, nr)
        for k, sg in ((0, -1), (h, 1)): s.add([(c + z * k + (x * math.cos(6.2832 * i / n) + y * math.sin(6.2832 * i / n)) * (r - .004), (.5 + .3 * math.cos(6.2832 * i / n), .5 + .3 * math.sin(6.2832 * i / n))) for i in range(n)], [tuple(range(n)) if sg > 0 else tuple(range(n - 1, -1, -1))], mat, tuple(k_ * .8 for k_ in col[:3]) + (1,), [z * sg] * n)

    def blob(s, c, a, b, h, mat, col, yaw=0):
        """sandbag: a box with round corners"""
        import bmesh, bpy
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); R = Matrix.Rotation(yaw, 3, 'Z'); c = V(c)
        if not FAR: bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
        vs = []; idx = {}
        for v in bm.verts: p = v.co * 2; l = p.length; p = p.lerp(p / l * 1.12, .55); q = R @ V((p.x * a / 2, p.y * b / 2, p.z * h / 2 + .012 * math.sin(p.x * 5 + c.x * 7))); idx[v] = len(vs); vs.append((c + q, (p.x * .5 + p.z * .2, p.y * .5 + p.z * .3)))
        nr = [(R @ V((v.co.x * h, v.co.y * h, v.co.z * a))).normalized() for v in bm.verts]; s.add(vs, [tuple(idx[v] for v in f.verts) for f in bm.faces], mat, col, nr); bm.free()

    def crate(s, x, y, z, a, yaw=0, h=None, solid=True):
        h = h or a; c, d = math.cos(yaw), math.sin(yaw); P = lambda u, v, w: V((x + c * u - d * v, y + d * u + c * v, z + w)); k = 3; hs = a / 2; up = (-d, c, 0)
        for i in range(k):
            w0 = (i + .5) * h / k
            for sg in (-1, 1): s.beam(P(-hs, sg * hs, w0), P(hs, sg * hs, w0), .022, h / k - .008); s.beam(P(sg * hs, -hs, w0), P(sg * hs, hs, w0), .022, h / k - .008)
            u = -hs + (i + .5) * a / k; s.beam(P(u, -hs, h), P(u, hs, h), a / k - .008, .022)
        for u in (-1, 1):
            for v in (-1, 1): s.beam(P(u * hs, v * (hs + .015), .01), P(u * hs, v * (hs + .015), h), .07, .022, up=up)
        if solid: s.solid(V((x, y, z + h / 2)), V((c, d, 0)), V((-d, c, 0)), V((0, 0, 1)), a + .04, a + .04, h)

    def drum(s, x, y, col, z=0, lying=None):
        if lying is None: s.cyl((x, y, z), .29, .88, 'scrap', col, 14, rings=((.03, .012), (.35, .014), (.67, .014), (.97, .012))); s.aabb(x - .27, x + .27, y - .27, y + .27, z, z + .88)
        else: d = V((math.cos(lying), math.sin(lying), 0)); s.cyl(V((x, y, z + .29)) - d * .44, .29, .88, 'scrap', col, 14, d, ((.35, .014), (.67, .014))); s.solid(V((x, y, z + .28)), d, d.cross(V((0, 0, 1))), V((0, 0, 1)), .88, .5, .56)

    def bags(s, a, b, rows=3):
        a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; d = (b - a) / L; yaw = math.atan2(d.y, d.x); n = int(L / .56)
        for r in range(rows):
            for i in range(n - (r % 2)): p = a + d * ((i + .5 + (r % 2) * .5) * L / n); t = s.q.uniform(.8, 1.2); s.blob((p.x + s.q.uniform(-.02, .02), p.y + s.q.uniform(-.02, .02), .11 + r * .185), .60, .36, .21, 'canvas', (1.35 * t, 1.25 * t, 1.1 * t, 1), yaw + s.q.uniform(-.06, .06))
        m = (a + b) / 2; s.solid(m + V((0, 0, rows * .095)), d, d.cross(V((0, 0, 1))), V((0, 0, 1)), L, .36, rows * .19)

    def firewood(s, a, b, rows, ln=.45):
        a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; d = (b - a) / L; nn = V((-d.y, d.x, 0)); r = .075
        for j in range(rows):
            for i in range(int(L / (2 * r)) - j % 2): q = s.q.uniform(.75, 1.05); p = a + d * (r * (2 * i + 1 + j % 2)) + V((0, 0, r + j * r * 1.75)); o = s.q.uniform(-.04, .04); s.pole(p - nn * (ln / 2 - o), p + nn * (ln / 2 + o), r * q, mat='bark', seg=6)
        h = rows * r * 1.75; s.solid((a + b) / 2 + V((0, 0, h / 2)), d, nn, V((0, 0, 1)), L, ln, h)


# ---------------------------------------------------------------- outline of the wall, clockwise from the north-west
NW, NB, GL, GR, NE = (-22.5, 20.), (-9., 23.), (1., 23.4), (5.8, 23.4), (20., 22.5)
GAP0, GAP1, SCR, SE, S1, S0, SW, WE = (23.3, 6.7), (23.4, 5.4), (23.1, -6.), (22.5, -19.5), (8., -23.2), (-1., -23.1), (-16., -22.2), (-23., -11.)
CRAWL = (V((-19.05, -17.12)), 1.3)       # middle of the broken part, width of the hole
NOTCH = (-3.2, -1.2)                     # x of the low spot in the south wall, under the fallen pine
HUTS = [(-9.2, 14.2, 11., 6.2, .12), (13.6, -13.4, 10., 5.2, -.16), (18.6, 1.6, 4.2, 7.0, 0)]


def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def palisade():
    f = Fort(41); q = f.q; f.plain = {**Fort.plain, 'steel': 'plank'}
    def rails(a, b, zs=(.85, 2.35), side=1):
        d = V((b[0] - a[0], b[1] - a[1], 0)).normalized(); n = V((d.y, -d.x, 0)) * .24 * side; L = (V((*b, 0)) - V((*a, 0))).length; k = max(1, round(L / 4.5))
        for z in zs:
            for i in range(k): p, r = V((*lerp(a, b, i / k), 0)), V((*lerp(a, b, (i + 1) / k), 0)); f.pole(p + n + V((0, 0, z + q.uniform(-.05, .05))) - d * .2, r + n + V((0, 0, z + q.uniform(-.05, .05))) + d * .2, .075, .065)
    def run(a, b, h=H, solid=True, skip=None):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = round(L / .295); d = V((b[0] - a[0], b[1] - a[1], 0)) / L
        for i in range(n):
            x, y = lerp(a, b, (i + .5) / n); hh = h + q.uniform(-.24, .24); r = q.uniform(.135, .172); lean = (q.gauss(0, .008), q.gauss(0, .008)); m = 'bark' if q.random() < .13 else 'log'; jx, jy = q.uniform(-.03, .03), q.uniform(-.03, .03)
            if skip and skip(x, y): continue
            f.log(x + jx, y + jy, hh, r, lean, m)
        if solid: wallbox(a, b, 0, h)
    def wallbox(a, b, z0, z1, t=.34):
        a_, b_ = V((*a, 0)), V((*b, 0)); d = (b_ - a_); L = d.length; d /= L; f.solid((a_ + b_) / 2 + V((0, 0, (z0 + z1) / 2)), d, d.cross(V((0, 0, 1))), V((0, 0, 1)), L + .1, t, z1 - z0)
    run(NW, NB); run(NB, GL); run(GR, NE); run(NE, GAP0); rails(NW, NB); rails(NB, GL); rails(GR, NE); rails(NE, GAP0)
    # scrap wall south of the side gap: sheets on a frame
    def scrap(a, b, top=2.9):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = V((b[0] - a[0], b[1] - a[1], 0)) / L; nn = V((d.y, -d.x, 0)); k = round(L / 1.9)
        for i in range(k + 1): x, y = lerp(a, b, i / k); f.log(x + nn.x * .12, y + nn.y * .12, top + q.uniform(.1, .5), .11)
        for z in (.5, 1.6, 2.6): f.beam(V((*a, z)) + nn * .02, V((*b, z)) + nn * .02, .05, .10)
        t = 0
        while t < L - .3:
            w = min(q.uniform(.85, 1.25), L - t + .1); f.sheet(V((*a, q.uniform(-.05, .12))) + d * t - nn * (.06 + .03 * q.random()), d, w, top + q.uniform(-.35, .2), tilt=q.uniform(-.015, .015)); t += w - .1
        for i in range(5): u = q.uniform(.05, .8) * L; z = q.uniform(.3, 2.3); f.beam(V((*a, z)) + d * u - nn * .12, V((*a, z + q.uniform(-.25, .25))) + d * (u + q.uniform(1, 1.9)) - nn * .12, .025, .16)
        wallbox(a, b, 0, top, .28)
    scrap(GAP1, SCR); run(SCR, SE); rails(SCR, SE); run(SE, S1); rails(SE, S1); run(S1, S0); rails(S1, (-.9, -23.1))
    # low spot: snapped logs, the fallen pine rests on them
    a, b = NOTCH; yy = lambda x: S0[1] + (S0[0] - x) / 15 * .9
    for i in range(7): x = b - .15 - i * .29; f.pole((x, yy(x), -.3), (x + q.uniform(-.02, .02), yy(x), 2.0 + q.uniform(-.10, .10)), .155, .15)
    for i in range(4): x = b - .3 - i * .45; h = 2.02; f.beam((x, yy(x) + q.uniform(-.05, .05), h), (x + q.uniform(-.08, .08), yy(x) + q.uniform(-.1, .1), h + q.uniform(.12, .34)), .06, .03)
    wallbox((b, yy(b)), (a, yy(a)), 0, 2.05); wallbox(S0, (b, yy(b)), 0, H); run((a, yy(a)), SW); rails((a - .1, yy(a)), SW); run(S0, (b, yy(b)), solid=False)
    # broken part in the south-west: the logs fell inward, a heavy log lies across, boards patch the top
    c, w = CRAWL; d = (V(WE) - V(SW)).normalized(); d = V((d.x, d.y, 0)); nn = V((d.y, -d.x, 0)); c3 = V((c.x, c.y, 0)); hw = w / 2
    l0, l1 = c - V((d.x, d.y)) * hw, c + V((d.x, d.y)) * hw; run(SW, tuple(l0)); run(tuple(l1), WE); rails(SW, tuple(l0 - V((d.x, d.y)) * .1)); rails(tuple(l1 + V((d.x, d.y)) * .1), WE)
    f.pole(c3 - d * 1.35 - nn * .31 + V((0, 0, .92)), c3 + d * 1.25 - nn * .29 + V((0, 0, .88)), .15, .13, seg=10)
    for i in range(5): x = c3 + d * (-hw + .15 + i * .27); f.log(x.x, x.y, 3.0 + q.uniform(-.5, .1), .14, (nn.x * .0, nn.y * .0), z0=.95 + q.uniform(0, .06))
    f.beam(c3 - d * .95 - nn * .2 + V((0, 0, 1.35)), c3 + d * 1.0 - nn * .2 + V((0, 0, 1.55)), .03, .19); f.beam(c3 - d * .9 - nn * .2 + V((0, 0, 1.95)), c3 + d * .95 - nn * .2 + V((0, 0, 1.75)), .03, .17)
    for sg in (-1, 1): x = c3 + d * sg * (hw + .55) + nn * (1.6 if sg > 0 else 1.2); f.pole(x + nn * 1.1 + V((0, 0, .12)), x - nn * 1.0 + V((0, 0, .15)), .14, .12)        # the logs that broke out, lying beside the hole
    wallbox(tuple(l0), tuple(l1), .72, H); rails(WE, NW); run(WE, NW)
    # gate posts, lintel, walkway beam
    for p in (GL, GR): f.log(p[0], p[1], 4.5, .24, tip=.3)
    f.beam((GL[0] - .5, 23.4, 3.9), (GR[0] + .5, 23.4, 3.9), .26, .22); f.beam((GL[0], 23.4, 3.55), (GL[0] + .75, 23.4, 3.9), .12, .12); f.beam((GR[0], 23.4, 3.55), (GR[0] - .75, 23.4, 3.9), .12, .12)
    for p in (GL, GR): f.aabb(p[0] - .24, p[0] + .24, p[1] - .24, p[1] + .24, 0, 4)
    for x in (GL[0] + .3, GR[0] - .3): f.beam((x, 23.15, 3.62), (x, 23.15, 3.78), .01, .01, 'steel', bev=0); f.box(x - .07, x + .07, 23.08, 23.22, 3.40, 3.60, 'glow'); f.box(x - .09, x + .09, 23.06, 23.24, 3.60, 3.64, 'steel', (.3, .3, .3, 1))
    # stakes against zombies
    def stakes(a, b, gap=()):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = int(L / 1.05); d = V((b[0] - a[0], b[1] - a[1], 0)) / L; o = V((-d.y, d.x, 0))
        f.pole(V((*a, .62)), V((*b, .62)), .06)
        for i in range(n + 1):
            x = V((*lerp(a, b, i / n), 0)); j = q.uniform(-.12, .12)
            for sg in (-1, 1): p0 = x + o * sg * .62 + d * j + V((0, 0, -.1)); p1 = x - o * sg * .72 + d * (j + .10) + V((0, 0, 1.33 + q.uniform(-.1, .1))); f.pole(p0, p0.lerp(p1, .86), .055, .05, seg=6, caps=False); f.pole(p0.lerp(p1, .86), p1, .05, .008, seg=6, tone=1.3, caps=False)
        f.solid(V((*lerp(a, b, .5), .5)), d, o, V((0, 0, 1)), L, .8, 1.)
    stakes((-20.5, 24.), (-10.5, 26.2)); stakes((9.2, 27.2), (19.5, 26.4)); stakes((26.9, 19.5), (27.1, 10.5)); stakes((26.6, -8.5), (26.3, -17.5)); stakes((-26.3, 14.5), (-26.7, 1.5)); stakes((12., -26.6), (3.5, -27.))
    return f


def house(f, cx, cy, L, B, h, rz, wins, doors, hollow=False, rise=.62, chimney=None, roof='roof'):
    """boarded hut; L along x, B along y. wins/doors: (side s n e w, position, width, z0, z1)"""
    q = f.q; R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(rz, 4, 'Z'); R3 = R.to_3x3(); P = lambda *p: R @ V(p); rh = B / 2 * rise; bh = .20; n = round(h / bh); bh = h / n; bw = bh + .014 if hollow else bh - .007; lap = .006 if hollow else 0      # inside a hut you may look at the walls from within: lap the boards, no specks of light
    X, Y, Z = R3 @ V((1, 0, 0)), R3 @ V((0, 1, 0)), V((0, 0, 1)); beam = lambda a, b, *r, **k: f.beam(P(*a), P(*b), *r, **k)
    sides = {'s': ((-L / 2, -B / 2), (1, 0), L, (0, -1)), 'n': ((-L / 2, B / 2), (1, 0), L, (0, 1)), 'w': ((-L / 2, -B / 2), (0, 1), B, (-1, 0)), 'e': ((L / 2, -B / 2), (0, 1), B, (1, 0))}
    ops = [(*w, 'w') for w in wins] + [(*d, 'd') for d in doors]
    for k, (o, d, ln, nn) in sides.items():
        at = lambda u, z, e=0: (o[0] + d[0] * u + nn[0] * e, o[1] + d[1] * u + nn[1] * e, z); mine = sorted([(u + ln / 2 - w / 2, u + ln / 2 + w / 2, z0, z1, t) for s, u, w, z0, z1, t in ops if s == k])
        for i in range(n):
            z = (i + .5) * bh; t = .50 + .50 * min(1, z / .7) - .12 * max(0, (z - h + .4) / .4); u = 0
            for a, b, z0, z1, _ in [m for m in mine if m[2] < z < m[3]] + [(ln, ln, 0, 0, 0)]:
                if a - u > .05: 
                    cut = u + (a - u) * q.uniform(.3, .7) if a - u > 4 else a
                    e = lap * (i % 2); beam(at(u, z, e), at(cut, z, e), .045, bw, tone=t * q.uniform(.72, 1.12)); a - cut > .05 and beam(at(cut + .006, z, e), at(a, z, e), .045, bw, tone=t * q.uniform(.72, 1.12))
                u = b
        for a, b, z0, z1, t in mine:
            for u in (a, b): beam(at(u, z0 - .05, .035), at(u, z1 + .05, .035), .08, .09)
            beam(at(a - .1, z1 + .02, .04), at(b + .1, z1 + .02, .04), .09, .11)
            if t == 'w':
                beam(at(a - .12, z0 - .02, .06), at(b + .12, z0 - .02, .06), .14, .05); m = (a + b) / 2; beam(at(m, z0, .0), at(m, z1, .0), .04, .04); beam(at(a, (z0 + z1) / 2, .0), at(b, (z0 + z1) / 2, .0), .035, .035)
                if not hollow: f.add([(P(*at(a, z0, -.01)), (0, 0)), (P(*at(b, z0, -.01)), (0, 0)), (P(*at(b, z1, -.01)), (0, 0)), (P(*at(a, z1, -.01)), (0, 0))], [(0, 1, 2, 3), (3, 2, 1, 0)][0 if k in 'se' else 1:][:1], 'pane', (1, 1, 1, 1), [R3 @ V((*nn, 0))] * 4)
                if q.random() < .6:     # shutter
                    sg = q.choice((-1, 1)); u0 = a if sg < 0 else b
                    for i in range(3): beam(at(u0 + sg * (.11 + i * .17), z0, .075), at(u0 + sg * (.11 + i * .17), z1, .075), .15, .025)
                    beam(at(u0 + sg * .03, z0 + .15, .10), at(u0 + sg * .53, z0 + .15, .10), .03, .08); beam(at(u0 + sg * .03, z1 - .15, .10), at(u0 + sg * .53, z1 - .15, .10), .03, .08)
            elif not hollow:
                w = (b - a) / 5
                for i in range(5): beam(at(a + (i + .5) * w, z0 + .03, .0), at(a + (i + .5) * w, z1, .0), w - .008, .04, tone=q.uniform(.55, .8))
                for z in (.45, 1.65): beam(at(a + .05, z, .03), at(b - .05, z, .03), .03, .12, tone=.7)
                f.box(*[g for c_ in zip(P(*at(b - .12, .98, .03)) - V((.03, .03, 0)), P(*at(b - .12, .98, .03)) + V((.03, .03, .14))) for g in c_], 'steel', (.5, .45, .4, 1))
            else:                       # open door leaf against the wall
                w = (b - a) / 5
                for i in range(5): beam(at(b + .06 + (i + .5) * w, .06, .10), at(b + .06 + (i + .5) * w, z1 - .02, .10), w - .008, .035, tone=q.uniform(.6, .85))
                for z in (.45, 1.65): beam(at(b + .1, z, .135), at(b + (b - a), z, .135), .03, .12)
        # collision
        if hollow:
            u = 0; parts = []
            for a, b, z0, z1, _ in mine: parts += [(u, a, 0, h), (a, b, 0, z0), (a, b, z1, h)]; u = b
            for a, b, z0, z1 in parts + [(u, ln, 0, h)]:
                if b - a > .04 and z1 - z0 > .04: m = P(*at((a + b) / 2, (z0 + z1) / 2)); dd = R3 @ V((*d, 0)); f.solid(m, dd, dd.cross(Z), Z, b - a, .1, z1 - z0)
    if not hollow: f.solid(P(0, 0, h * .5), X, Y, Z, L, B, h)
    for i in range(int(rh / bh) + 1):                                    # gables
        z = h + (i + .5) * bh; k = B / 2 * (1 - (i + .5) * bh / rh)
        if k > .1:
            for s in (-1, 1): beam((s * (L / 2 + lap * (i % 2)), -k, z), (s * (L / 2 + lap * (i % 2)), k, z), .045, bw)
    for a in (-1, 1):
        for b in (-1, 1): beam((a * L / 2, b * B / 2, -.4), (a * L / 2, b * B / 2, h), .17, .17)
        m = 9; ov = .45; sl = B / 2 + ov
        for i in range(m):                                              # roof boards, lapped
            t = (i + .5) / m; y = a * sl * (1 - t); z = h + rh * (1 - sl * (1 - t) / (B / 2)) + .07 + (i % 2) * .014; k = q.uniform(-.05, .05); c_ = q.uniform(.3, .7) * L - L / 2; up = R3 @ V((0, a * rh, B / 2))
            for x0, x1 in ((-L / 2 - .42 + k, c_), (c_ + .008, L / 2 + .42 + k)): f.beam(P(x0, y, z), P(x1, y, z), math.hypot(sl, sl * rise) / m * 1.17, .028, roof, up=up)
        c = P(0, a * B / 4, h + rh / 2 + .05); yy = (R3 @ V((0, B / 2 * -a, rh))).normalized(); f.solid(c, X, X.cross(yy) * -1 if 0 else yy.cross(X), yy, L + .8, .10, math.hypot(B / 2 + .4, rh) + .05)
        for i in range(5): x = -L / 2 + i * L / 4; beam((x, a * (B / 2 + .4), h - rh * .4 / (B / 2) + .0), (x, 0, h + rh), .09, .11)
    beam((-L / 2 - .44, 0, h + rh + .10), (L / 2 + .44, 0, h + rh + .10), .22, .05, 'roof')
    for i in range(int(2 * (L + B) / .62)):                             # stones under the walls
        u = i * .62; e = [(u - L / 2, -B / 2), (L / 2, u - L - B / 2), (L / 2 - (u - L - B), B / 2), (-L / 2, B / 2 - (u - 2 * L - B))][0 if u < L else 1 if u < L + B else 2 if u < 2 * L + B else 3]
        if any(t == 'd' and abs((e[0] if s in 'sn' else e[1]) - p) < w / 2 + .1 and abs((e[1] - (B / 2 if s == 'n' else -B / 2)) if s in 'sn' else (e[0] - (L / 2 if s == 'e' else -L / 2))) < .1 for s, p, w, _, _, t in ops): continue
        k_ = .16 if hollow else 0.; p = P(e[0] + (math.copysign(k_, e[0]) if abs(abs(e[0]) - L / 2) < .01 else 0), e[1] + (math.copysign(k_, e[1]) if abs(abs(e[1]) - B / 2) < .01 else 0), .03); f.blob(p, q.uniform(.45, .62), q.uniform(.22, .32), q.uniform(.2, .34), 'stone', (1, .8, 1, 1), rz + q.uniform(-.2, .2) + (0 if abs(abs(e[1]) - B / 2) < .01 else math.pi / 2))
    if chimney:
        x, y = chimney; c = P(x, y, 0); top = h + rh + .75; f.box(c.x - .28, c.x + .28, c.y - .28, c.y + .28, h - .3, top, 'stone', (1, .8, 1, 1)); f.box(c.x - .33, c.x + .33, c.y - .33, c.y + .33, top - .12, top - .02, 'stone', (1, .9, 1, 1)); f.cyl((c.x, c.y, top - .05), .10, .4, 'steel', (.4, .36, .33, 1), 10)
    if hollow:                                                          # floor
        m = round(L / .24)
        for i in range(m): x = -L / 2 + (i + .5) * L / m; beam((x, -B / 2 + .03, .03), (x, B / 2 - .03, .03), L / m - .008, .06, tone=q.uniform(.55, .85))
        f.solid(P(0, 0, -.03), X, Y, Z, L, B, .18)
    return P, R3


def huts():
    a = Fort(52); b = Fort(53); a.plain = b.plain = {**Fort.plain, 'log': 'plank'}
    # main hut: you can walk in
    P, R = house(a, -9.2, 14.2, 11., 6.2, 2.6, .12, [('s', -3.6, 1.0, .95, 1.75), ('s', 3.7, 1.0, .95, 1.75), ('n', -1.5, .9, 1.0, 1.7), ('e', .3, .9, 1.0, 1.75)], [('s', 0.2, 1.05, 0, 2.05)], True, chimney=(3.4, 1.5))
    B = lambda p, r, *k, **o: a.beam(P(*p), P(*r), *k, **o); F = .06
    B((-3.6, .6, F + .74), (-1.4, .6, F + .74), .85, .05); [B((x, y, F), (x, y, F + .72), .07, .07) for x in (-3.4, -1.6) for y in (.3, .9)]
    for y in (-.15, 1.35): B((-3.5, y, F + .44), (-1.5, y, F + .44), .26, .045); [B((x, y, F), (x, y, F + .42), .05, .2) for x in (-3.3, -1.7)]
    a.solid(P(-2.5, .6, F + .38), R @ V((1, 0, 0)), R @ V((0, 1, 0)), V((0, 0, 1)), 2.2, .85, .76)
    for x in (-4.5,):                                                   # bunk bed in the corner
        for z in (.45, 1.45):
            for i in range(4): B((x - .55 + i * .27, -2.7, F + z), (x - .55 + i * .27, -.75, F + z), .25, .03)
            c = P(x - .15, -1.75, F + z + .08); a.blob(c, .98, 1.85, .16, 'canvas', (1.0, 1.05, .95, 1), .12); a.blob(P(x - .15, -2.45, F + z + .2), .7, .35, .14, 'canvas', (1.7, 1.6, 1.4, 1), .12)
        for y in (-2.75, -.72): [B((x + e, y, F), (x + e, y, F + 1.95), .08, .08) for e in (-.72, .42)]
        a.solid(P(x - .15, -1.73, F + .8), R @ V((1, 0, 0)), R @ V((0, 1, 0)), V((0, 0, 1)), 1.2, 2.1, 1.6)
    a.cyl(P(3.4, 1.5, F), .30, .78, 'steel', (.42, .38, .36, 1), 14, rings=((.1, .015), (.85, .02))); a.cyl(P(3.4, 1.5, F + .78), .07, 1.8, 'steel', (.42, .38, .36, 1), 9); c = P(3.4, 1.5, 0); a.aabb(c.x - .3, c.x + .3, c.y - .3, c.y + .3, 0, .95)
    for z in (1.1, 1.5, 1.9):                                           # shelf with tins
        B((.7, 2.92, z), (2.9, 2.92, z), .28, .03)
        for i in range(7): x = .8 + i * .3 + a.q.uniform(-.05, .05); a.cyl(P(x, 2.9, z + .015), a.q.uniform(.04, .06), a.q.uniform(.1, .2), 'scrap', a.q.choice(RUST), 8)
    a.box(*[g for c_ in zip(P(-2.9, .5, F + .77), P(-2.55, .75, F + .80)) for g in sorted(c_)], 'canvas', (1.9, 1.8, 1.5, 1))
    lamp = P(-2.4, .6, 2.05); a.beam(lamp + V((0, 0, .24)), lamp + V((0, 0, .9)), .008, .008, 'steel', bev=0); a.box(lamp.x - .06, lamp.x + .06, lamp.y - .06, lamp.y + .06, lamp.z, lamp.z + .18, 'glow'); a.box(lamp.x - .09, lamp.x + .09, lamp.y - .09, lamp.y + .09, lamp.z + .18, lamp.z + .22, 'steel', (.3, .3, .3, 1)); a.lamp = lamp
    B((-5.3, 0, 2.6), (5.3, 0, 2.6), .1, .14); [B((x, -3, 2.6), (x, 3, 2.6), .1, .13) for x in (-2.7, 0, 2.7)]
    # porch step, bench and rain barrel
    B((-.7, -3.45, .06), (1.1, -3.45, .06), .5, .10); a.solid(P(.2, -3.45, .03), R @ V((1, 0, 0)), R @ V((0, 1, 0)), V((0, 0, 1)), 1.8, .5, .12); B((-3.9, -3.5, .45), (-2.1, -3.5, .45), .3, .05); [B((x, -3.5, 0), (x, -3.5, .43), .06, .26) for x in (-3.7, -2.3)]
    c = P(5.0, -3.5, 0); a.drum(c.x, c.y, RUST[3])
    # bunks
    house(b, 13.6, -13.4, 10., 5.2, 2.5, -.16, [('n', -3.2, .9, 1.0, 1.7), ('n', 2.8, .9, 1.0, 1.7), ('s', 0, .9, 1.0, 1.7), ('w', .4, .8, 1.0, 1.7)], [('n', -.2, 1.0, 0, 2.05)], chimney=(-2.6, 1.2))
    # storage against the east wall; the passage behind it leads to the side gap
    house(b, 18.6, 1.6, 4.2, 7.0, 2.7, 0, [('w', -2.0, .7, 1.4, 1.9)], [('w', 1.2, 1.5, 0, 2.1)], rise=.5)
    # workshop: open to the north-east
    w = a; cx, cy, rz = -10.6, -14.2, .22; R = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(rz, 4, 'Z'); P = lambda *p: R @ V(p); X, Y, Z = R.to_3x3() @ V((1, 0, 0)), R.to_3x3() @ V((0, 1, 0)), V((0, 0, 1)); L, D = 7.4, 4.6; zb, zf = 2.25, 3.0; q = w.q
    rz_ = lambda y: zb + (zf - zb) * (y + D / 2) / D; B = lambda p, r, *k, **o: w.beam(P(*p), P(*r), *k, **o)
    for x in (-L / 2, 0, L / 2):
        for y in (-D / 2, D / 2): c = P(x, y, 0); w.pole(c - Z * .3, c + Z * rz_(y), .10); w.aabb(c.x - .1, c.x + .1, c.y - .1, c.y + .1, 0, 2.3)
    for y in (-D / 2, D / 2): B((-L / 2 - .3, y, rz_(y) + .05), (L / 2 + .3, y, rz_(y) + .05), .12, .14)
    for i in range(6): x = -L / 2 + i * L / 5; B((x, -D / 2 - .4, rz_(-D / 2 - .4) + .15), (x, D / 2 + .5, rz_(D / 2 + .5) + .15), .07, .11)
    up = (Y * D + Z * (zf - zb)).normalized(); x = -L / 2 - .35
    while x < L / 2 + .3: wd = 1.0; w.sheet(P(x, -D / 2 - .5, rz_(-D / 2 - .5) + .23 + q.uniform(0, .012)), X, wd + .1, D + 1.05, tilt=0, up=up); x += wd
    c = P(0, 0, rz_(0) + .2); w.solid(c, X, X.cross(up) * -1, up, L + .8, .08, D + 1.)
    n = 11
    for i in range(n):
        z = (i + .5) * 2.2 / n; t = .55 + .45 * min(1, z / .7); B((-L / 2, -D / 2, z), (L / 2, -D / 2, z), .04, .19, tone=t * q.uniform(.7, 1.1)); B((-L / 2, -D / 2, z), (-L / 2, D / 2 - .1, z), .04, .19, tone=t * q.uniform(.7, 1.1)); i < 6 and B((L / 2, -D / 2, z), (L / 2, .3, z), .04, .19, tone=t * q.uniform(.7, 1.1))
    w.solid(P(0, -D / 2, 1.12), X, Y, Z, L, .1, 2.25); w.solid(P(-L / 2, -.05, 1.12), X, Y, Z, .1, D - .1, 2.25); w.solid(P(L / 2, -1.0, .6), X, Y, Z, .1, 2.6, 1.2)
    for i in range(3): B((-2.9, -1.95 + i * .24, .90), (.7, -1.95 + i * .24, .90), .235, .06)                      # bench with vice and tools
    for x in (-2.7, -1.1, .5): B((x, -1.95, 0), (x, -1.95, .87), .09, .09); B((x, -1.5, 0), (x, -1.5, .87), .09, .09)
    B((-2.8, -1.7, .3), (.6, -1.7, .3), .5, .04); w.solid(P(-1.1, -1.72, .46), X, Y, Z, 3.6, .75, .93)
    c = P(.25, -1.5, .93); w.box(c.x - .06, c.x + .06, c.y - .12, c.y + .12, c.z, c.z + .16, 'steel', (.6, .65, .7, 1)); w.cyl(c + V((0, .1, .08)), .018, .22, 'steel', (1, 1, 1, 1), 8, (0, 1, 0))
    for i in range(7): x = -2.7 + i * .42; c = P(x, -D / 2 + .06, 1.55 + .1 * (i % 2)); w.beam(c, c + V((0, 0, q.uniform(.22, .42))), .03, .02, 'wood' if i % 2 else 'steel'); w.beam(c + V((-.06, 0, 0)), c + V((.06, 0, 0)), .05, .03, 'steel', up=(0, 0, 1))
    w.cyl(P(-2.4, -1.75, .93), .1, .16, 'scrap', RUST[0], 10); w.cyl(P(-2.1, -1.8, .93), .06, .2, 'scrap', RUST[3], 10); c = P(2.7, -1.6, 0); w.crate(c.x, c.y, 0, .75, rz); c = P(2.65, -1.62, .75); w.crate(c.x, c.y, .77, .5, rz + .3)
    a.shop = (P(-1.1, -.75, 0), rz); a.shoplamp = P(-1.0, -.8, 2.1); l = a.shoplamp; w.beam(l + V((0, 0, .2)), l + V((0, 0, .72)), .008, .008, 'steel', bev=0); w.box(l.x - .06, l.x + .06, l.y - .06, l.y + .06, l.z, l.z + .18, 'glow'); w.box(l.x - .09, l.x + .09, l.y - .09, l.y + .09, l.z + .18, l.z + .22, 'steel', (.3, .3, .3, 1))
    return a, b


def tower(f, cx, cy, T, side):
    """side: direction of the ladder (unit x). Platform 3.5 m wide, legs lean inward."""
    q = f.q; P = lambda x, y, z: V((cx + x * side, cy + y, z)); beam = lambda a, b, *r, **k: f.beam(P(*a), P(*b), *r, **k); e = 1.7; a1 = 1.45; a0 = a1 + T * .055; top = T + 2.35; k_ = lambda z: a0 - (a0 - a1) * min(z / T, 1)
    for a in (-1, 1):
        for b in (-1, 1): f.pole(P(a * a0, b * a0, -.5), P(a * a1, b * a1, T), .15, .13, seg=10); beam((a * a1, b * a1, T), (a * a1, b * a1, top), .13, .13); f.solid(P(a * (a0 + a1) / 2, b * (a0 + a1) / 2, T / 2), V((1, 0, 0)), V((0, 1, 0)), (P(a * a1, b * a1, T) - P(a * a0, b * a0, 0)).normalized(), .26, .26, T)
    lv = round(T / 2.7)
    for i in range(lv):
        z0, z1 = i * T / lv + .15, (i + 1) * T / lv - .1; u, v = k_(z0) + .02, k_(z1) + .02
        for s in (-1, 1):
            beam((-u, s * u, z0), (v, s * v, z1), .05, .15); beam((u, s * (u + .05), z0), (-v, s * (v + .05), z1), .05, .15)
            if s > 0: beam((-s * u, -u, z0), (-s * v, v, z1), .05, .15); beam((-s * (u + .05), u, z0), (-s * (v + .05), -v, z1), .05, .15)       # not on the ladder side
            beam((-v - .2, s * v, z1 + .04), (v + .2, s * v, z1 + .04), .1, .17); beam((s * v, -v - .2, z1 + .04), (s * v, v + .2, z1 + .04), .1, .17)
    for y in (-1.2, 0, 1.2): beam((-e, y, T - .13), (e, y, T - .13), .1, .17)
    for i in range(14): x = -e + (i + .5) * 2 * e / 14; beam((x, -e - q.uniform(0, .05), T - .025), (x, e + q.uniform(0, .05), T - .025), 2 * e / 14 - .012, .05)
    f.solid(P(0, 0, T - .1), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2 * e, 2 * e, .2)
    # parapet: boards to 1.05 m, open on the ladder side beside the opening
    def par(a, b):
        d = V((b[0] - a[0], b[1] - a[1], 0)); L = d.length; d /= L; n = max(1, round(L / .17))
        for i in range(n):
            if q.random() < .06: continue
            u = (i + .5) * L / n; x, y = a[0] + d.x * u, a[1] + d.y * u; beam((x, y, T + .04 + q.uniform(0, .04)), (x, y, T + .98 + q.uniform(-.05, .05)), .155, .025, up=(d.y, -d.x, 0))
        beam((*a, T + 1.03), (*b, T + 1.03), .10, .05); beam((*a, T + .35), (*b, T + .35), .04, .09); c = P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, T + .53); f.solid(c, V((abs(d.x), abs(d.y), 0)), V((-abs(d.y), abs(d.x), 0)), V((0, 0, 1)), L, .08, 1.06)
    g = a1 + .16; par((-g, -g), (-g, g)); par((-g, g), (g, g)); par((-g, -g), (g, -g)); par((g, -g), (g, -.42)); par((g, .42), (g, g))
    r = 2.25; ap = P(0, 0, top + 1.15); C = [P(-r, -r, top - .05), P(r, -r, top - .05), P(r, r, top - .05), P(-r, r, top - .05)]
    for i in range(4):                                                  # roof: lapped boards on four slopes
        a, b = C[i], C[(i + 1) % 4]; m = 8; nn = (b - a).cross(ap - a).normalized(); nn = nn if nn.z > 0 else -nn
        for j in range(m): t0, t1 = j / m, (j + 1.12) / m; t = (t0 + t1) / 2; p, s_ = a.lerp(ap, t), b.lerp(ap, t); lft = nn * (.03 + .012 * (j % 2)); f.beam(p + lft - (s_ - p).normalized() * .05, s_ + lft + (s_ - p).normalized() * .05, (ap - (a + b) / 2).length / m * 1.12, .025, 'roof', up=nn)
        f.beam(a, ap, .08, .08)
        beam_ = P(0, 0, 0)
    for s in (-1, 1): beam((-r + .4, s * a1, top - .02), (r - .4, s * a1, top - .02), .1, .12); beam((s * a1, -r + .4, top - .02), (s * a1, r - .4, top - .02), .1, .12)
    f.solid(P(0, 0, top + .5), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 2.6, 2.6, .9)
    lx = e + .13                                                        # ladder, upright on the outside
    for s in (-1, 1): beam((lx, s * .26, -.2), (lx, s * .26, T + 1.05), .055, .09, up=(1, 0, 0))
    z = .3
    while z < T: beam((lx, -.31, z), (lx, .31, z), .035, .05); z += .31
    i = 2.6
    while i < T: beam((k_(i), -.26, i), (lx, -.26, i), .06, .05); beam((k_(i), .26, i), (lx, .26, i), .06, .05); beam((k_(i), -k_(i), i), (k_(i), k_(i), i), .08, .1); i += 2.7
    c = P(-.9, .9, T + 1.95); f.beam(c + V((0, 0, .2)), c + V((0, 0, .5)), .01, .01, 'steel', bev=0); f.box(c.x - .06, c.x + .06, c.y - .06, c.y + .06, c.z, c.z + .18, 'glow'); f.box(c.x - .09, c.x + .09, c.y - .09, c.y + .09, c.z + .18, c.z + .22, 'steel', (.3, .3, .3, 1)); f.crate(*P(-.95, -.95, 0)[:2], T, .5, .1); f.blob(P(.5, 1.25, T + .1), .55, .34, .2, 'canvas', (1.3, 1.2, 1., 1))
    return dict(lamp=c, top=P(.55, 0, T + .05), box=P(lx + .38, 0, (T + 1.3) / 2), h=T + 1.3, stand=P(-.25, 0, T + .02))

TOWERS = [(11.6, 17.6, 8., 1), (-18.6, 2.6, 12., 1)]


def truck(f, x, y, yaw):
    R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, 'Z'); R3 = R.to_3x3(); P = lambda *p: R @ V(p); g = (.22, .29, .25, 1); d = (.12, .12, .12, 1)
    import bmesh
    def shell(prof, w, col, mat='scrap', y0=0):
        """side profile (x, z) pulled across the width"""
        n = len(prof); c = V((sum(p[0] for p in prof) / n, 0, sum(p[1] for p in prof) / n))
        for i in range(n):
            a, b = prof[i], prof[(i + 1) % n]; e = V((b[0] - a[0], 0, b[1] - a[1])); nn = V((e.z, 0, -e.x)).normalized(); nn = nn if nn.dot(V((a[0], 0, a[1])) - c) > 0 else -nn; vs = [V((a[0], y0 - w / 2, a[1])), V((b[0], y0 - w / 2, b[1])), V((b[0], y0 + w / 2, b[1])), V((a[0], y0 + w / 2, a[1]))]
            if (vs[1] - vs[0]).cross(vs[2] - vs[0]).dot(nn) < 0: vs.reverse()
            f.add([(R @ p, (p.x * .5, p.z * .5 + p.y * .3)) for p in vs], [(0, 1, 2, 3)], mat, col, [R3 @ nn] * 4)
        for s in (-1, 1):
            vs = [V((p[0], y0 + s * w / 2, p[1])) for p in prof]; nn = V((0, s, 0)); area = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n)); f.add([(R @ p, (p.x * .5, p.z * .5)) for p in vs], [tuple(range(n)) if (area > 0) == (s < 0) else tuple(range(n - 1, -1, -1))], mat, col, [R3 @ nn] * n)
    for s in (-1, 1): shell([(-3.1, .62), (3.0, .62), (3.0, .82), (-3.1, .82)], .12, d, 'steel', s * .42)
    shell([(1.25, .78), (3.05, .78), (3.12, 1.05), (3.05, 1.38), (2.0, 1.46), (1.25, 1.46)], 1.25, g); shell([(.15, .78), (1.35, .78), (1.35, 1.46), (1.12, 2.16), (.95, 2.25), (.25, 2.25), (.15, 2.1)], 1.92, g)
    for s in (-1, 1):
        shell([(1.55, .95), (1.75, 1.18), (2.2, 1.24), (2.65, 1.14), (2.9, .85), (2.85, .8), (2.55, 1.05), (2.2, 1.14), (1.8, 1.08), (1.6, .85)], .36, g, y0=s * .80)
        f.add([(R @ V((x_, s * .965, z_)), (0, 0)) for x_, z_ in ((.35, 1.5), (1.18, 1.5), (1.02, 2.08), (.35, 2.08))], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], 'pane_dark', (1, 1, 1, 1), [R3 @ V((0, s, 0))] * 4); f.cyl(P(3.06, s * .42, 1.08), .10, .05, 'steel', (1.4, 1.4, 1.3, 1), 12, R3 @ V((1, 0, 0)))
        for a in (2.2, -1.35, -2.35): f.cyl(P(a, s * .82 - .13, .47), .47, .26, 'rubber', (1, 1, 1, 1), 18, R3 @ V((0, 1, 0))); f.cyl(P(a, s * .82 + s * .11 - .025, .47), .24, .05, 'scrap', (.3, .28, .24, 1), 12, R3 @ V((0, 1, 0)))
    a0, a1 = V((1.37, -.82, 1.52)), V((1.15, .82, 2.1)); f.add([(R @ p, (0, 0)) for p in (V((1.362, -.84, 1.5)), V((1.362, .84, 1.5)), V((1.155, .78, 2.1)), V((1.155, -.78, 2.1)))], [(0, 1, 2, 3)], 'pane_dark', (1, 1, 1, 1), [R3 @ V((.95, 0, .3)).normalized()] * 4)
    for i in range(6): f.beam(P(3.09, -.35, .9 + i * .08), P(3.09, .35, .9 + i * .08), .03, .03, 'steel', bev=0)
    f.beam(P(3.2, -.95, .72), P(3.2, .95, .72), .08, .16, 'steel')
    for i in range(9): f.beam(P(-3.05 + i * .36, -1., .92), P(-3.05 + i * .36, 1., .92), .34, .05)
    for s in (-1, 1):
        for z in (1.05, 1.25, 1.45): f.beam(P(-3.2, s * 1.0, z), P(-.02, s * 1.0, z), .03, .18)
        for a in (-3.1, -1.6, -.1): f.beam(P(a, s * 1.03, .85), P(a, s * 1.03, 1.6), .06, .04, 'steel')
    prof = []; n = 9                                                    # canvas hood over the bed
    ring = [(-1.02, 1.5), (-1.02, 1.95), (-.86, 2.3), (-.45, 2.48), (0, 2.52), (.45, 2.48), (.86, 2.3), (1.02, 1.95), (1.02, 1.5)]
    for j in range(6):
        for i in range(8): 
            xs = [-3.15 + j * .52, -3.15 + (j + 1) * .52]; sg = lambda k: .05 * (1 if k % 2 else -1) * .5; q_ = [V((xs[0], ring[i][0], ring[i][1] + sg(j))), V((xs[1], ring[i][0], ring[i][1] + sg(j + 1))), V((xs[1], ring[i + 1][0], ring[i + 1][1] + sg(j + 1))), V((xs[0], ring[i + 1][0], ring[i + 1][1] + sg(j)))]; nn = (q_[1] - q_[0]).cross(q_[2] - q_[0]).normalized(); c = V((q_[0].x, 0, 1.6))
            if nn.dot((q_[0] + q_[2]) / 2 - c) < 0: q_.reverse(); nn = -nn
            f.add([(R @ p, (p.x, p.y + p.z)) for p in q_], [(0, 1, 2, 3)], 'canvas', (1.05, 1.15, .95, 1), [R3 @ nn] * 4)
    f.add([(P(-.05, y_, z_), (y_, z_)) for y_, z_ in ring], [tuple(range(8, -1, -1))], 'canvas', (1, 1.1, .9, 1), [R3 @ V((1, 0, 0))] * 9); f.add([(P(-3.1, y_, z_), (y_, z_)) for y_, z_ in ring], [tuple(range(9))], 'canvas', (.5, .55, .45, 1), [R3 @ V((-1, 0, 0))] * 9)
    X, Y, Z = R3 @ V((1, 0, 0)), R3 @ V((0, 1, 0)), V((0, 0, 1)); f.solid(P(-1.6, 0, 1.5), X, Y, Z, 3.2, 2.1, 2.); f.solid(P(.72, 0, 1.5), X, Y, Z, 1.3, 1.95, 1.5); f.solid(P(2.2, 0, .95), X, Y, Z, 1.8, 1.9, 1.); f.solid(P(-1.8, 0, .4), X, Y, Z, 1.9, 1.9, .8)


def yard():
    f = Fort(64); q = f.q; f.plain = {**Fort.plain, 'log': 'bark', 'canvas': 'canvas'}
    # fire place with seats, tripod and kettle
    for i in range(11): a = i * .571; f.blob((1.2 + .62 * math.cos(a), -2.4 + .62 * math.sin(a), .08), .34, .26, .24, 'stone', (1, .7, 1, 1), a + 1.57)
    for i in range(6): a = i * 1.05 + .3; f.pole((1.2 + .36 * math.cos(a), -2.4 + .36 * math.sin(a), .05), (1.2 - .1 * math.cos(a), -2.4 - .1 * math.sin(a), .24), .055, .045, 'bark', .35, 6)
    for i in range(3): a = i * 2.094 + .5; f.pole((1.2 + .75 * math.cos(a), -2.4 + .75 * math.sin(a), 0), (1.2 - .03 * math.cos(a), -2.4 - .03 * math.sin(a), 1.55), .022, .02, seg=6)
    f.beam((1.2, -2.4, .85), (1.2, -2.4, 1.5), .012, .012, 'steel', bev=0); f.cyl((1.2, -2.4, .58), .15, .24, 'steel', (.25, .23, .22, 1), 12, rings=((.95, .012),)); f.aabb(.75, 1.65, -2.85, -1.95, 0, .5)
    for a, r in ((.35, 1.95), (2.35, 1.9), (4.4, 2.0)):
        c = V((1.2 + r * math.cos(a), -2.4 + r * math.sin(a), 0)); d = V((-math.sin(a), math.cos(a), 0)); f.pole(c - d * .85 + V((0, 0, .22)), c + d * .85 + V((0, 0, .22)), .21, .19, 'bark', seg=10); f.solid(c + V((0, 0, .2)), d, d.cross(V((0, 0, 1))), V((0, 0, 1)), 1.7, .36, .42)
    # crates, drums, sandbags: cover across the yard
    for x, y, a, yaw in ((-2.4, 7.0, .85, .2), (-1.45, 7.3, .85, .35), (-1.9, 7.1, .7, .9), (8.2, 4.1, .9, .1), (8.3, 5.05, .9, .22), (9.2, 4.4, .75, .6), (-3.6, -8.4, .85, .5), (-4.4, -7.7, .7, 1.1), (19.6, -5.2, .9, 0), (18.6, -5.4, .8, .2), (3.4, -18.3, .8, .3), (16.2, 13.3, .85, .1), (17.1, 13.6, .7, .5)):
        f.crate(x, y, .62 + .22 if (x, y) == (-1.9, 7.1) else 0, a, yaw)
    f.crate(8.25, 4.55, .9, .7, .4); f.crate(19.2, -5.25, .9, .6, .3)
    for x, y, c, l in ((10.3, 9.2, 0, None), (10.95, 9.5, 3, None), (10.6, 10.15, 1, None), (-15.2, 7.1, 4, None), (-15.9, 7.6, 0, None), (5.9, -6.6, 2, None), (6.6, -6.2, 5, .4), (-16.6, -4.6, 1, None), (9.1, 21.3, 3, None), (-.6, 20.9, 0, None), (.05, 21.3, 5, None)): f.drum(x, y, RUST[c], lying=l)
    f.bags((-3.2, 18.9), (-.6, 19.4), 5); f.bags((7.2, 19.9), (9.4, 18.9), 5); f.bags((-9.4, -2.0), (-6.4, -1.2), 5); f.bags((4.2, 9.0), (6.6, 8.6), 4)
    f.firewood((-2.6, 12.1), (-2.2, 15.0), 9); f.firewood((8.8, -9.2), (11.6, -9.65), 7); f.firewood((-16.9, -14.6), (-15.2, -16.9), 8)
    # steps inside the low spot: two crates high, then one
    f.crate(-2.2, -21.9, 0, 1.1, .05); f.crate(-1.05, -21.7, 0, .62, .2); f.crate(-3.4, -21.65, 0, .7, -.1)
    # flag pole on a stone foot; notice board, bell post
    f.pole((3.4, 4.2, -.3), (3.4, 4.2, 9.2), .075, .045, seg=8); [f.blob((3.4 + .33 * math.cos(i * 1.05), 4.2 + .33 * math.sin(i * 1.05), .1), .42, .3, .3, 'stone', (1, .8, 1, 1), i * 1.05 + 1.57) for i in range(6)]; f.aabb(3.25, 3.55, 4.05, 4.35, 0, 9); f.blob((3.4, 4.2, 9.25), .16, .16, .16, 'steel', (1, .9, .7, 1))
    f.pole((7.4, 14.6, -.3), (7.4, 14.6, 2.5), .08); f.pole((8.5, 14.75, -.3), (8.5, 14.75, 2.5), .08); f.beam((7.2, 14.57, 2.42), (8.7, 14.78, 2.42), .12, .12); f.cyl((7.95, 14.68, 1.98), .17, .06, 'brass', (1, 1, 1, 1), 14); f.cyl((7.95, 14.68, 2.04), .13, .18, 'brass', (1, 1, 1, 1), 14); f.cyl((7.95, 14.68, 2.22), .05, .12, 'brass', (1, 1, 1, 1), 8); f.beam((7.95, 14.68, 1.55), (7.95, 14.68, 2.05), .012, .012, 'canvas', bev=0); f.aabb(7.3, 8.6, 14.55, 14.8, 0, 2.5)
    # washing line between the bunks and the storage
    a, b = V((9.0, -5.2, 2.1)), V((15.2, -4.0, 2.1)); f.pole((a.x, a.y, -.3), a, .05); f.pole((b.x, b.y, -.3), b, .05); prev = a
    for i in range(1, 11): t = i / 10; p = a.lerp(b, t) - V((0, 0, .5 * t * (1 - t))); f.beam(prev, p, .008, .008, 'canvas', bev=0); prev = p
    for t0, w, h, c in ((.12, .7, .95, (1.8, 1.7, 1.5)), (.30, .9, .8, (.7, .85, .95)), (.52, .5, 1.0, (1.2, .8, .6)), (.68, 1.0, .9, (1.5, 1.5, 1.45))):
        d = (b - a).normalized(); n = 6; L = (b - a).length; nn = V((-d.y, d.x, 0))
        for sg in (1, -1):
            vs = []
            for i in range(n + 1):
                t = t0 + w * i / n / L; p = a.lerp(b, t) - V((0, 0, .5 * t * (1 - t)))
                for z in (0, .5, 1): vs.append((p + nn * (.035 * math.sin(i * 1.9 + t0 * 20) * z * 1.5 + sg * .002) - V((0, 0, h * z)), (i / n, z)))
            fs = [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(n) for k in (0, 1)]; f.add(vs, fs if sg > 0 else [x[::-1] for x in fs], 'canvas', (*c, 1), [-nn * sg] * len(vs))
    # water tank on a stand
    for a in (-1, 1):
        for b in (-1, 1): f.beam((16.6 + a * .6, 8.9 + b * .6, 0), (16.6 + a * .6, 8.9 + b * .6, 1.4), .12, .12)
    f.beam((15.9, 8.3, 1.45), (17.3, 8.3, 1.45), .14, .1); f.beam((15.9, 9.5, 1.45), (17.3, 9.5, 1.45), .14, .1); [f.beam((16.05 + i * .28, 8.15, 1.53), (16.05 + i * .28, 9.65, 1.53), .25, .04) for i in range(5)]; f.cyl((16.6, 8.9, 1.55), .68, 1.25, 'scrap', (.34, .36, .34, 1), 18, rings=((.3, .02), (.65, .02), (.97, .02))); f.aabb(15.95, 17.25, 8.25, 9.55, 0, 2.8)
    f.beam((16.6, 8.18, 1.62), (16.6, 8.05, 1.62), .03, .03, 'steel')
    # hand cart, chopping block, axe
    c = V((-6.6, 5.2, 0)); [f.beam(c + V((-.8, -.45 + i * .3, .62)), c + V((.8, -.45 + i * .3, .62)), .28, .04) for i in range(4)]; [f.beam(c + V((-.8, s * .58, .78)), c + V((1.5, s * .58, .70)), .04, .18) for s in (-1, 1)]; [f.cyl(c + V((-.1, s * .68 - .03, .42)), .42, .06, 'wood', (.8, .8, .8, 1), 14, (0, 1, 0)) for s in (-1, 1)]; f.beam(c + V((1.1, 0, 0)), c + V((1.1, 0, .6)), .06, .06); f.solid(c + V((.1, 0, .5)), V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), 1.9, 1.4, .9)
    f.pole((-.7, 10.2, 0), (-.7, 10.2, .5), .24, .23, 'bark', seg=11); f.aabb(-.9, -.5, 10., 10.4, 0, .5); f.beam((-.75, 10.2, .52), (-.25, 10.05, .92), .03, .035); f.beam((-.80, 10.2, .50), (-.68, 10.2, .62), .025, .14, 'steel')
    # tyres
    for x, y, z in ((21.0, -8.6, 0), (21.0, -8.6, .2), (21.05, -8.55, .4), (20.3, -9.4, 0)): f.cyl((x, y, z), .36, .19, 'rubber', (1, 1, 1, 1), 16, rings=((.2, .02), (.8, .02)))
    f.aabb(20.7, 21.3, -8.9, -8.3, 0, .6)
    truck(f, -5.2, 27.6, .10)
    # the fallen pine over the south wall, with the boulder you climb it from
    a, b = V((-4.3, -31.2, .78)), V((-1.95, -21.95, 2.33)); f.pole(a, b, .30, .235, 'bark', 1., 12); d = (b - a).normalized(); s = d.cross(V((0, 0, 1))).normalized()
    for t, sg, l in ((.18, 1, .5), (.34, -1, .7), (.52, 1, .9), (.66, -1, .55), (.80, 1, .45), (.93, -1, .3)): p = a.lerp(b, t); f.pole(p, p + (s * sg + V((0, 0, .45)) + d * .3).normalized() * (l + .2), .045, .012, 'bark', seg=5)
    c = (a + b) / 2; u = s.cross(d); f.solid(c + u * .05, s, u, d, .56, .44, (b - a).length)
    for i in range(7): t = 6.2832 * i / 7; p = a - d * .1; f.pole(p, p - d * q.uniform(.4, .8) + (s * math.cos(t) + u * math.sin(t)) * q.uniform(.4, .8), .07, .02, 'bark', seg=5)          # torn roots
    return f

def boulders():
    """rocks from the valley's rock shapes: position, size, turn"""
    out = []; f = Fort(7)
    for i, (x, y, s, r, sd) in enumerate(((-5.15, -30.1, 1.02, .4, 3), (-6.4, -31.2, .8, 2., 8), (-3.3, -32.4, .6, 1., 15), (-20.9, -20.2, .55, 2.2, 8), (-18.3, -21.3, .75, .7, 3), (25.4, 7.9, .7, 1.9, 15), (25.2, 3.6, .55, .2, 8))):
        o = rock('fr%d' % i, sd, 1.0, .85, .72, 3); o.location = (x, y, -.12 * s); o.scale = (s, s, s); o.rotation_euler = (0, 0, r); out.append(o); f.solid(V((x, y, .28 * s)), V((math.cos(r), math.sin(r), 0)), V((-math.sin(r), math.cos(r), 0)), V((0, 0, 1)), 1.45 * s, 1.2 * s, .66 * s)
    return out, f

def leaf(sg):
    """gate leaf, 2.35 m wide, hinge at the origin, closed along +x * sg; battens on the inside (-y)"""
    f = Fort(80 + sg); w = 2.36; n = 9
    for i in range(n): x = (i + .5) * w / n; f.beam((sg * x, 0, .10 + f.q.uniform(0, .04)), (sg * x, 0, 3.0 + f.q.uniform(-.07, .07)), w / n - .01, .06)
    for z in (.45, 1.55, 2.6): f.beam((sg * .02, -.06, z), (sg * (w - .03), -.06, z), .06, .16)
    f.beam((sg * .1, -.07, .5), (sg * (w - .1), -.07, 1.5), .05, .14); f.beam((sg * .1, -.07, 1.6), (sg * (w - .1), -.07, 2.55), .05, .14)
    for z in (.45, 2.6): f.beam((sg * -.05, .045, z), (sg * .9, .045, z), .012, .07, 'scrap')
    f.sheet((sg * w * (.25 if sg > 0 else .8), .05, .5), (1, 0, 0), .9, 1.5, RUST[0 if sg > 0 else 3])
    return f

