"""Dutch buildings around the station: gabled shops, terraced houses, harbour sheds.

    blender -b -P tools/models/outdoor/houses.py

Origin in the middle of the front face on the pavement; the front looks to +z and the building goes back to -depth.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import Build


def gable_shape(kind, w, base, top):
    """Outline of the front above the eaves, anticlockwise, from left to right over the top."""
    h = w / 2
    if kind == 'step':
        n = 5; sx = (h - .55) / n; sy = (top - base) / (n + .6); p = [(-h, base), (h, base)]; x, y = h, base
        for i in range(n): y += sy; p.append((x, y)); x -= sx; p.append((x, y))
        y += sy * .9; p += [(x, y), (-x, y)]
        q = [(-a, b) for a, b in p[2:-1]]; return p[:-1] + [(-x, y)] + [c for c in reversed(q[:-1])] 
    if kind == 'neck':
        nw = h * .46; s = [(-h, base), (h, base), (h, base + .35)]
        s += [(nw + (h - nw) * (1 - math.sin(t * math.pi / 2 / 6)), base + .35 + (top - base) * .42 * (1 - math.cos(t * math.pi / 2 / 6))) for t in range(1, 7)]
        s += [(nw, top - .7), (nw + .12, top - .7), (nw + .12, top - .5), (0, top)]
        return s + [(-a, b) for a, b in reversed(s[2:-1])]
    if kind == 'bell':
        s = [(-h, base), (h, base), (h, base + .3)]
        for t in range(1, 11):
            k = t / 10; s.append((h * (1 - k) ** .5 * (1 - .34 * math.sin(k * math.pi)) * .96 + .5 * k, base + .3 + (top - base - .6) * k))
        s += [(.3, top - .1), (0, top)]
        return s + [(-a, b) for a, b in reversed(s[2:-1])]
    return [(-h, base), (h, base), (h, base + .25), (.45, top - .5), (.45, top), (-.45, top), (-.45, top - .5), (-h, base + .25)]  # spout


def gabled(name, kind, w, floors, seed, shop=True, brick='brick', d=9.5, fh=3.0, shutters=False):
    b = Build(seed); r = b.r; h = w / 2; g = 3.5; eaves = g + fh * (floors - 1); top = eaves + (w * .78 if kind != 'cornice' else 0)
    cols = 3 if w > 5.2 else 2; holes = []; wins = []
    for f in range(1, floors):
        y0 = g + (f - 1) * fh + .75; y1 = y0 + 1.75 - .12 * f
        for c in range(cols): cx = -h + w * (c + .5) / cols; hw = .52 if cols == 3 else .62; wins.append((cx - hw, y0, cx + hw, y1))
    if shop:
        dx = -h + 1.15; ground = [(-h + .35, .1, dx + .5, 2.55), (dx + .75, .55, h - .35, 2.55)]
    else:
        ground = [(-h + .4, .1, -h + 1.45, 2.75)] + [(-h + 1.9 + i * 1.35, .85, -h + 2.9 + i * 1.35, 2.65) for i in range(int((w - 2.1) / 1.35))]
    b.wall(-h, h, 0, eaves, 0, brick, holes + wins + ground)
    # plinth, string course, side walls, back with windows
    for a, c in ((-h, ground[0][0]), (ground[-1][2], h)): b.box(a, 0, 0, c, .45, .05, 'stone', 'b')
    b.face([(h, 0, 0), (h, 0, -d), (h, eaves, -d), (h, eaves, 0)], brick); b.face([(-h, 0, -d), (-h, 0, 0), (-h, eaves, 0), (-h, eaves, -d)], brick)
    bh = [(-h + .5, .1, -h + 1.4, 2.3), (-h + 1.9, .5, h - .5, 2.3)] + [(x0, y0, x1, y1) for x0, y0, x1, y1 in wins if cols == 2 or abs(x0 + x1) > .5]
    b.wall(-h, h, 0, eaves, -d, brick, bh, front=False)
    for i, q in enumerate(bh): b.window(*q, -d, 2 if i else 1, 1 if i else 2, front=False)
    for x0, y0, x1, y1 in wins:
        b.window(x0, y0, x1, y1, 0, 2, 2, top=.5); b.box(x0 - .12, y1, -.02, x1 + .12, y1 + .24, .035, 'trim' if seed % 2 else 'stone', 'b')
        if shutters:
            for s in (-1, 1): a = x0 if s < 0 else x1; b.box(a + s * .02, y0, 0, a + s * .36, y1, .05, 'frame', 'b'); 
    if shop:
        x0, y0, x1, y1 = ground[1]; b.window(x0, y0, x1, y1, 0, 3 if x1 - x0 > 3 else 2, 1, frame='frame', top=.45, curtain=False)
        b.box(x0 - .05, .1, -.02, x1 + .05, .55, .06, 'frame', 'b')
        a0, c0, a1, c1 = ground[0]; b.window(a0 + .1, .9, a1 - .1, c1, .0, 1, 1, frame='door', sill=False, curtain=False); b.box(a0, .1, -.14, a1, .9, -.06, 'door'); b.box(a0, .9, -.14, a0 + .1, c1, -.06, 'door'); b.box(a1 - .1, .9, -.14, a1, c1, -.06, 'door'); b.cyl(a1 - .16, 1.0, -.03, .02, .25, 'metal', 8)
        b.box(a0 - .1, 0, -.3, a1 + .1, .1, .22, 'stone')
        # fascia, cornice and a striped awning
        b.box(-h + .2, 2.68, 0, h - .2, 3.18, .09, 'frame', 'b'); b.box(-h + .1, 3.18, 0, h - .1, 3.32, .24, 'trim', 'b')
        for x in (-h + .2, h - .32): b.box(x, .45, 0, x + .12, 2.68, .07, 'trim', 'b')
        if seed % 3 != 1:
            n = max(6, int((x1 - x0) / .28)); sw = (x1 - x0 + .2) / n
            for i in range(n):
                a = x0 - .1 + i * sw; m = 'awning' if i % 2 else 'trim'
                b.face([(a, 2.1, 1.15), (a + sw, 2.1, 1.15), (a + sw, 2.66, .1), (a, 2.66, .1)], m); b.face([(a + sw, 2.09, 1.15), (a, 2.09, 1.15), (a, 2.65, .1), (a + sw, 2.65, .1)], m)
                b.face([(a, 1.92, 1.15), (a + sw, 1.92, 1.15), (a + sw, 2.1, 1.15), (a, 2.1, 1.15)], m); b.face([(a + sw, 1.92, 1.14), (a, 1.92, 1.14), (a, 2.1, 1.14), (a + sw, 2.1, 1.14)], m)
            for a in (x0 - .05, x1 + .05): b.tube([(a, 2.35, .05), (a, 2.1, 1.12)], .012, 'metal', 6)
    else:
        a0, c0, a1, c1 = ground[0]; b.box(a0 + .07, .1, -.14, a1 - .07, 2.2, -.07, 'door'); b.box(a0, .1, -.16, a0 + .07, c1, -.05, 'trim'); b.box(a1 - .07, .1, -.16, a1, c1, -.05, 'trim')
        for y in (.35, 1.25): b.box(a0 + .2, y, -.07, a1 - .2, y + .7, -.05, 'door')
        b.window(a0 + .07, 2.2, a1 - .07, c1, 0, 1, 1, sill=False); b.box(a0 - .1, 0, -.1, a1 + .1, .1, .35, 'stone'); b.cyl(a1 - .2, 1.05, -.06, .02, .12, 'chrome', 8)
        for q in ground[1:]: b.window(*q, 0, 2, 2, top=.45); b.box(q[0] - .1, q[3], -.02, q[2] + .1, q[3] + .22, .035, 'trim', 'b')
    rt = 'rooftile' if seed % 4 else 'roofdark'
    if kind == 'cornice':
        b.box(-h - .03, eaves - .45, 0, h + .03, eaves + .12, .12, 'trim', 'b'); b.box(-h - .08, eaves + .12, -.3, h + .08, eaves + .3, .36, 'trim')
        for i in range(int(w / .55)): x = -h + .3 + i * (w - .6) / (int(w / .55) - 1); b.box(x - .06, eaves - .25, .1, x + .06, eaves + .12, .28, 'trim', 'b')
        ry = eaves + 2.1
        b.face([(-h, eaves + .15, -.1), (h, eaves + .15, -.1), (h, ry, -2.4), (-h, ry, -2.4)], rt, [(-h, 0), (h, 0), (h, 3), (-h, 3)]); b.face([(-h, ry, -2.4), (h, ry, -2.4), (h, ry, -d + 2.4), (-h, ry, -d + 2.4)], 'roofdark')
        b.face([(h, eaves + .1, -d - .1), (-h, eaves + .1, -d - .1), (-h, ry, -d + 2.4), (h, ry, -d + 2.4)], rt, [(-h, 0), (h, 0), (h, 3), (-h, 3)])
        for s in (-1, 1): p = [(s * h, eaves, 0), (s * h, eaves, -d), (s * h, ry, -d + 2.4), (s * h, ry, -2.4)]; b.face(p if s > 0 else p[::-1], brick)
        # dormer
        b.box(-.8, eaves + .5, -1.9, .8, eaves + 1.85, -.55, 'trim', 'd'); b.window(-.65, eaves + .6, .65, eaves + 1.7, -.43, 2, 1, sill=False); b.box(-.95, eaves + 1.85, -2, .95, eaves + 1.97, -.4, 'roofdark')
        peak = ry
    else:
        p = gable_shape(kind, w, eaves, top); b.prism(p, -.32, 0, brick, 'stone')
        # coping stones follow the outline
        for (ax, ay), (bx, by) in zip(p[1:], p[2:] + p[:1]):
            if (ax, ay) == (bx, by): continue
            if by == ay and by == eaves: continue
            l = math.hypot(bx - ax, by - ay); nx, ny = (by - ay) / l * .09, -(bx - ax) / l * .09; q = [(ax, ay), (ax + nx, ay + ny), (bx + nx, by + ny), (bx, by)]
            b.prism(q[::1], -.38, .07, 'trim' if kind != 'step' else 'stone')
        peak = eaves + w * .62; o = .0
        for s in (-1, 1):
            q = [(s * (h + .05), eaves - .03, -.3), (s * (h + .05), eaves - .03, -d - .15), (0, peak, -d - .15), (0, peak, -.3)]; l = math.hypot(h, peak - eaves); uv = [(0, 0), (d, 0), (d, l), (0, l)]
            b.face(q if s > 0 else q[::-1], rt, uv if s > 0 else uv[::-1])
        b.face([(h, eaves, -d), (-h, eaves, -d), (0, peak, -d)], brick); b.box(-.1, peak - .06, -d - .15, .1, peak + .06, -.3, rt)
        y = eaves + .45; b.box(-.5, y, -.05, .5, y + 1.3, .03, 'trim', 'b'); b.window(-.42, y + .08, .42, y + 1.22, .15, 2, 2, sill=False)
        # hoisting beam
        b.box(-.07, top - 1.0 if kind != 'step' else top - 1.5, -.1, .07, (top - 1.0 if kind != 'step' else top - 1.5) + .16, .75, 'frame'); b.ring((0, (top - 1.0 if kind != 'step' else top - 1.5) - .08, .68), .07, .015, 'darkmetal', 'x', 12)
    b.box(h - 1.1, peak - 1.4, -d * .6, h - .5, peak + .55, -d * .6 + .6, brick); b.box(h - 1.16, peak + .55, -d * .6 - .06, h - .44, peak + .65, -d * .6 + .66, 'stone')
    for i in (0, 1): b.cyl(h - .95 + i * .3, peak + .65, -d * .6 + .3, .09, .35, 'rooftile', 10, .07)
    b.cyl(h - .1, .05, .07, .045, eaves - .2, 'metal', 8)  # drainpipe
    b.box(-h, eaves - .12, -d - .16, h, eaves, -d, 'metal')
    b.save(name)


def terraced(name, seed, mirrored=False, brick='brick'):
    """Terraced house from the thirties: bay window, porch door, tiled roof along the street and a dormer."""
    b = Build(seed); w, d, e = 5.6, 8.6, 5.5; h = w / 2; s = -1 if mirrored else 1
    X = lambda a, c: (a, c) if s > 0 else (-c, -a)
    def o(a, y0, c, y1): a, c = X(a, c); return (a, y0, c, y1)
    door = o(1.35, .12, 2.45, 2.5); up = [o(-2.3, 3.55, -.1, 4.95), o(1.1, 3.75, 2.3, 4.95)]; bay = o(-2.4, .6, .5, 2.55)
    b.wall(-h, h, 0, e, 0, brick, [door, *up]); b.box(-h, 0, 0, h, .3, .04, 'stone', 'b')
    for q in up: b.window(*q, 0, 3 if q[2] - q[0] > 2 else 2, 1, top=.38); b.box(q[0] - .1, q[3], -.02, q[2] + .1, q[3] + .18, .04, 'trim', 'b')
    a0, _, a1, _ = door; b.box(a0 + .08, .12, -.14, a1 - .08, 2.1, -.07, 'door'); b.window(a0 + .3, 1.2, a1 - .3, 1.95, .1, 1, 1, sill=False, frame='door'); b.window(a0 + .05, 2.1, a1 - .05, 2.5, 0, 2, 1, sill=False)
    b.box(a0 - .2, 2.6, 0, a1 + .2, 2.72, .75, 'trim'); b.box(a0 - .1, 0, 0, a1 + .1, .12, .6, 'stone'); b.cyl((a0 + a1) / 2 + .33 * s, 1.05, -.06, .018, .14, 'chrome', 8)
    # bay window
    x0, y0, x1, y1 = bay; z = .62; c = .42
    for p, q in (((x0, 0), (x0 + c, z)), ((x0 + c, z), (x1 - c, z)), ((x1 - c, z), (x1, 0))):
        b.face([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], y0, q[1]), (p[0], y0, p[1])], brick)
        b.face([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], 'win', [(0, 0), (1, 0), (1, 1), (0, 1)], col=(b.r.random(), .5, 1))
        b.tube([(p[0], y0 - .02, p[1]), (q[0], y0 - .02, q[1])], .05, 'trim', 6); b.tube([(p[0], y1 - .42, p[1]), (q[0], y1 - .42, q[1])], .03, 'trim', 6)
        for t in (p, q): b.tube([(t[0], y0, t[1]), (t[0], y1, t[1])], .045, 'trim', 6)
    m = (x0 + x1) / 2
    for t in (m - .35, m + .35): b.tube([(t, y0, z), (t, y1, z)], .03, 'trim', 6)
    def slab(y, yy, g, mat):
        o_ = [(x0 - g, 0), (x0 + c - g * .4, z + g), (x1 - c + g * .4, z + g), (x1 + g, 0)]
        b.face([(x, yy, q) for x, q in o_], mat); b.face([(x, y, q) for x, q in reversed(o_)], mat)
        for p, q in zip(o_, o_[1:]): b.face([(p[0], y, p[1]), (q[0], y, q[1]), (q[0], yy, q[1]), (p[0], yy, p[1])], mat)
    slab(y1, y1 + .28, .12, 'trim'); slab(y1 + .28, y1 + .33, .16, 'metal')
    back = [(-2.3, .1, .3, 2.35), (.9, .1, 1.8, 2.3), (-2.2, 3.6, -.3, 4.9), (.8, 3.7, 2.0, 4.9)]; b.wall(-h, h, 0, e, -d, brick, back, front=False)
    for q in back: b.window(*q, -d, 2, 1, front=False)
    p = e + 3.5; l = math.hypot(d / 2 + .4, 3.8)
    for zz, sg in ((.4, 1), (-d - .4, -1)):
        q = [(-h, e - .22, zz), (h, e - .22, zz), (h, p, -d / 2), (-h, p, -d / 2)]; uv = [(-h, 0), (h, 0), (h, l), (-h, l)]; b.face(q if sg > 0 else [q[1], q[0], q[3], q[2]], 'rooftile', uv if sg > 0 else [uv[1], uv[0], uv[3], uv[2]])
    b.box(-h, e - .3, .0, h, e - .2, .42, 'trim'); b.box(-h, e - .22, .38, h, e - .1, .5, 'metal'); b.box(-h, e - .22, -d - .5, h, e - .1, -d - .38, 'metal')
    b.tube([(-h, p + .02, -d / 2), (h, p + .02, -d / 2)], .11, 'rooftile', 8)
    for x in (-h, h): q = [(x, 0, 0), (x, 0, -d), (x, e, -d), (x, p - .1, -d / 2), (x, e, 0)]; b.face(q if x > 0 else q[::-1], brick)
    b.box(-1.5, e + .55, -2.6, 1.2, e + 1.95, -.55, 'trim', 'd'); b.window(-1.4, e + .65, 1.1, e + 1.85, -.43, 3, 1, sill=False); b.box(-1.65, e + 1.95, -2.9, 1.35, e + 2.08, -.35, 'roofdark')
    b.box(h - .75, p - .8, -d / 2 - .35, h - .05, p + .85, -d / 2 + .35, brick); b.box(h - .8, p + .85, -d / 2 - .4, h, p + .94, -d / 2 + .4, 'stone')
    for i in (0, 1): b.cyl(h - .56 + i * .3, p + .94, -d / 2, .08, .3, 'rooftile', 10)
    b.cyl((h - .1) * s, 0, .07, .04, e - .2, 'metal', 8)
    b.save(name)


def shed(name, seed, w=13, d=16, e=5.2, sides='corrugated'):
    """Harbour shed: brick below, corrugated sheets above, roller doors and a shallow roof with light strips."""
    b = Build(seed); h = w / 2; p = e + 2.3; n = 3
    doors = [(-h + .9 + i * (w - .6) / n, 0, -h + .9 + i * (w - .6) / n + 2.9, 3.4) for i in range(n - 1)]; x = h - 3.6; office = [(x, .1, x + 1, 2.3), (x + 1.3, .9, x + 3.1, 2.3)]
    for z, f in ((0, True), (-d, False)):
        ho = doors + office if f else [(-h + 1.5 + i * 3, 2.4, -h + 3.6 + i * 3, 3.4) for i in range(int((w - 2) / 3))]
        b.wall(-h, h, 0, 1.4, z, 'brick', [(q[0], q[1], q[2], min(q[3], 1.4)) for q in ho if q[1] < 1.4], front=f); b.wall(-h, h, 1.4, e, z, sides, [(q[0], max(1.4, q[1]), q[2], q[3]) for q in ho if q[3] > 1.4], front=f)
        for q in ho:
            if q in doors:
                for k in range(11): b.box(q[0], k * .31, -.16 - .0, q[2], k * .31 + .3, -.1, 'metal' if seed % 2 else 'awning')
                for a in (q[0] - .12, q[2]): b.box(a, 0, -.05, a + .12, 3.5, .07, 'paint')
                b.box(q[0] - .12, 3.4, -.05, q[2] + .12, 3.62, .07, 'paint')
            elif f and q is office[0]: b.box(q[0], .1, -.14, q[2], 2.3, -.06, 'door'); b.cyl(q[2] - .15, 1, -.04, .02, .14, 'chrome', 8)
            else: b.window(*q, z, 3, 1, front=f)
        t = [(-h, e), (h, e), (0, p)]; b.face([(a, y, z) for a, y in (t if f else t[::-1])], sides)
    for s in (-1, 1):
        for y0, y1, m in ((0, 1.4, 'brick'), (1.4, e, sides)): q = [(s * h, y0, 0), (s * h, y0, -d), (s * h, y1, -d), (s * h, y1, 0)]; b.face(q if s > 0 else q[::-1], m)
        l = math.hypot(h, p - e); q = [(s * (h + .3), e - .1, .35), (s * (h + .3), e - .1, -d - .35), (0, p, -d - .35), (0, p, .35)]; uv = [(0, 0), (d, 0), (d, l), (0, l)]; b.face(q if s > 0 else q[::-1], 'corrugated', uv if s > 0 else uv[::-1])
        for i in range(3):
            z0 = -2 - i * 4.6; k0, k1 = .25, .7; f = lambda k: (s * h * k, e + (p - e) * (1 - k) + .07); (ax, ay), (bx, by) = f(k1), f(k0); q = [(ax, ay, z0), (ax, ay, z0 - 1.4), (bx, by, z0 - 1.4), (bx, by, z0)]; b.face(q if s > 0 else q[::-1], 'win', [(0, 0), (1, 0), (1, 1), (0, 1)], col=(b.r.random(), .2, 0))
        b.box(s * (h + .28), e - .22, .35, s * (h + .42), e - .08, -d - .35, 'metal')
    b.box(-.15, p - .05, .35, .15, p + .08, -d - .35, 'metal')
    for i in (0, 1, 2): b.tube([(0, p, -3 - i * 5), (0, p + .45, -3 - i * 5)], .22, 'metal', 12); b.tube([(0, p + .45, -3 - i * 5), (0, p + .62, -3 - i * 5)], .34, 'metal', 12, .05)
    for q in doors: b.tube([((q[0] + q[2]) / 2, 4.0, 0), ((q[0] + q[2]) / 2, 4.15, .5)], .025, 'darkmetal', 6); b.tube([((q[0] + q[2]) / 2, 4.15, .5), ((q[0] + q[2]) / 2, 3.95, .55)], .08, 'darkmetal', 12, .2)
    b.save(name)


def storehouse(name, seed, w=9, floors=4):
    """Old brick storehouse: arched windows, loading doors above each other, hoist beam."""
    b = Build(seed); d = 12; h = w / 2; fh = 3.0; e = floors * fh; holes = []; load = []
    for f in range(floors):
        y = f * fh + .9; load.append((-.75, f * fh + .15, .75, f * fh + 2.35))
        for x in (-h + 1.5, h - 1.5): holes.append((x - .55, y, x + .55, y + 1.4))
    b.wall(-h, h, 0, e, 0, 'brick2', holes + load); b.wall(-h, h, 0, e, -d, 'brick2', holes, front=False)
    for x0, y0, x1, y1 in holes:
        for f, z in ((True, 0), (False, -d)): b.window(x0, y0, x1, y1, z, 3, 3, front=f, frame='darkmetal', t=.04, curtain=False)
        b.box(x0 - .1, y1, -.02, x1 + .1, y1 + .25, .04, 'stone', 'b')
    for x0, y0, x1, y1 in load: b.box(x0, y0, -.13, -.01, y1, -.06, 'frame'); b.box(.01, y0, -.13, x1, y1, -.06, 'frame'); b.box(x0 - .1, y0 - .12, -.1, x1 + .1, y0, .25, 'stone'); b.box(x0 - .1, y1, -.02, x1 + .1, y1 + .25, .04, 'stone', 'b')
    for s in (-1, 1): q = [(s * h, 0, 0), (s * h, 0, -d), (s * h, e, -d), (s * h, e, 0)]; b.face(q if s > 0 else q[::-1], 'brick2')
    p = e + w * .5
    b.prism([(-h, e), (h, e), (h, e + .4), (.7, p), (.7, p + .5), (-.7, p + .5), (-.7, p), (-h, e + .4)], -.35, 0, 'brick2', 'stone'); b.face([(h, e, -d), (-h, e, -d), (0, p, -d)], 'brick2')
    for s in (-1, 1): l = math.hypot(h, p - e); q = [(s * (h + .05), e, -.3), (s * (h + .05), e, -d - .1), (0, p, -d - .1), (0, p, -.3)]; uv = [(0, 0), (d, 0), (d, l), (0, l)]; b.face(q if s > 0 else q[::-1], 'rooftile', uv if s > 0 else uv[::-1])
    b.box(-.1, p - .7, -.2, .1, p - .45, 1.1, 'darkmetal'); b.tube([(0, p - .75, .95), (0, e - 2.2, .95)], .012, 'rope', 6); b.ring((0, e - 2.3, .95), .08, .02, 'darkmetal', 'x', 12)
    for f in range(1, floors):
        for x in (-h + .5, h - .5, -1.4, 1.4): b.box(x - .03, f * fh - .2, 0, x + .03, f * fh + .2, .03, 'darkmetal', 'b')  # wall anchors
    b.save(name)


gabled('house_step', 'step', 5.2, 3, 1); gabled('house_neck', 'neck', 5.0, 4, 2, brick='brick2'); gabled('house_bell', 'bell', 5.6, 3, 3)
gabled('house_spout', 'spout', 4.8, 3, 5, shop=False, shutters=True); gabled('house_cornice', 'cornice', 6.2, 3, 4, brick='brick2'); gabled('house_cornice2', 'cornice', 5.4, 4, 7, shop=False)
terraced('terrace_a', 11); terraced('terrace_b', 12, True); terraced('terrace_c', 13, False, 'brick2')
shed('shed_a', 21); shed('shed_b', 22, 17, 14, 4.6, 'boards'); storehouse('storehouse', 31); storehouse('storehouse2', 32, 7.4, 3)
