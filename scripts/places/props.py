"""Harbour, street and school yard things around the station.

    blender -b -P tools/models/outdoor/props.py
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import Build
T = 2 * math.pi


def cutter(name, L, W, seed, beams=True):
    """Fishing boat, bow towards +z, waterline at y = 0."""
    b = Build(seed); n = 26; H = W / 2; rows = []
    def sect(t):  # t 0 stern .. 1 bow
        z = -L / 2 + L * t; w = H * (min(1, .78 + t * .9) if t < .35 else 1) * (1 - max(0, (t - .55) / .45) ** 2.3)
        deck = .95 + 1.25 * max(0, t - .35) ** 1.6 * 1.9 + .25 * max(0, .25 - t); return z, max(w, .03), deck
    for i in range(n + 1):
        t = i / n; z, w, dk = sect(t); flare = .78 + .1 * (1 - t); zz = z + (L * .055 if t > .9 else 0) * (t - .9) * 10
        rows.append([(0, -.9, z - .25 * (t > .9)), (w * .55, -.75, z), (w * flare, 0, z), (w * (flare + .08), .28, z), (w, dk, zz), (w, dk + .55, zz)])
    for a, c in zip(rows, rows[1:]):
        for j in range(5):
            m = 'hullred' if j < 2 else 'white' if j == 2 else 'hull'
            b.face([a[j], a[j + 1], c[j + 1], c[j]][::-1], m, smooth=j < 4); f = lambda p: (-p[0], p[1], p[2]); b.face([f(a[j]), f(a[j + 1]), f(c[j + 1]), f(c[j])], m, smooth=j < 4)
        # inside of the bulwark, rail and deck
        for s in (-1, 1):
            p = [(s * (a[5][0] - .07), a[4][1], a[4][2]), (s * (c[5][0] - .07), c[4][1], c[4][2]), (s * (c[5][0] - .07), c[5][1], c[5][2]), (s * (a[5][0] - .07), a[5][1], a[5][2])]; b.face(p if s > 0 else p[::-1], 'white')
            p = [(s * a[5][0], a[5][1] + .02, a[5][2]), (s * (a[5][0] - .1), a[5][1] + .02, a[5][2]), (s * (c[5][0] - .1), c[5][1] + .02, c[5][2]), (s * c[5][0], c[5][1] + .02, c[5][2])]; b.face(p if s < 0 else p[::-1], 'deck')
        b.face([(-a[4][0], a[4][1], a[4][2]), (a[4][0], a[4][1], a[4][2]), (c[4][0], c[4][1], c[4][2]), (-c[4][0], c[4][1], c[4][2])][::-1], 'deck')
    r = rows[0]; b.face([(-p[0], p[1], p[2]) for p in reversed(r)] + [p for p in r], 'hull')
    # wheelhouse aft
    dk = sect(.25)[2]; z0, z1 = -L * .34, -L * .1; w = H * .62
    b.box(-w, dk, z0, w, dk + 1.15, z1, 'white'); b.box(-w - .06, dk + 2.15, z0 - .15, w + .06, dk + 2.27, z1 + .25, 'white')
    for s in (-1, 1):
        q = [(s * w, dk + 1.15, z1), (s * w, dk + 1.15, z0), (s * w, dk + 2.15, z0), (s * w, dk + 2.15, z1)]; b.face(q if s > 0 else q[::-1], 'win', [(0, 0), (1, 0), (1, 1), (0, 1)], col=(.1, .5, 0))
    for z, q in ((z1, 1), (z0, -1)): p = [(-w, dk + 1.15, z), (w, dk + 1.15, z), (w, dk + 2.15, z), (-w, dk + 2.15, z)]; b.face(p if q > 0 else p[::-1], 'win', [(0, 0), (1, 0), (1, 1), (0, 1)], col=(.2, .5, 0))
    for x in (-w, -w / 3, w / 3, w): b.box(x - .035, dk + 1.1, z1 - .03, x + .035, dk + 2.2, z1 + .03, 'white')
    for z in (z0, (z0 + z1) / 2, z1):
        for s in (-1, 1): b.box(s * w - .03, dk + 1.1, z - .035, s * w + .03, dk + 2.2, z + .035, 'white')
    b.box(-.3, dk + .05, z1 - .01, .3, dk + 1.1, z1 + .03, 'door'); b.ring((w * .75, dk + .6, z1 + .05), .24, .055, 'orange', 'z', 18)
    # mast, radar, lamps, funnel
    zm = (z0 + z1) / 2; b.cyl(0, dk + 2.27, zm, .05, 2.6, 'white', 8); b.box(-.6, dk + 3.3, zm - .05, .6, dk + 3.42, zm + .05, 'white'); b.box(-.45, dk + 4.0, zm - .02, .45, dk + 4.03, zm + .02, 'darkmetal')
    b.cyl(0, dk + 4.87, zm, .05, .12, 'lampglass', 8); b.cyl(-w * .6, dk + 2.27, z0 + .4, .14, .8, 'hull', 12); b.cyl(-w * .6, dk + 3.07, z0 + .4, .1, .12, 'darkmetal', 12)
    # gantry with booms and nets
    zg = L * .06; dg = sect(.56)[2]
    for s in (-1, 1): b.tube([(s * H * .8, dg, zg), (s * H * .55, dg + 3.9, zg)], .07, 'paint', 8)
    b.tube([(-H * .6, dg + 3.85, zg), (H * .6, dg + 3.85, zg)], .07, 'paint', 8); b.tube([(0, dg + 3.85, zg), (0, dk + 3.6, zm)], .012, 'darkmetal', 4)
    for s in (-1, 1):
        if beams:
            e = (s * (H + 1.2), dg + 5.6, zg + .3); b.tube([(s * H * .72, dg + .6, zg + .3), e], .06, 'paint', 8, .04); b.tube([e, (s * .2, dg + 3.85, zg)], .012, 'darkmetal', 4)
            b.tube([e, (e[0] * .98, 1.9, zg + .35)], .01, 'darkmetal', 4)
            for k in range(7): a = e[0] * .98; y = 1.9 + k * .38; b.tube([(a, y, zg + .35), (a + .02, y + .4, zg + .35)], .05 + .05 * (6 - k), 'net', 8, .05 + .05 * (5.2 - k), caps=False)
    # deck gear: winch, hatch, crates, buoys, rope
    b.box(-.7, dg, -L * .02, .7, dg + .35, L * .04, 'paint'); b.tube([(-.6, dk + .45, -L * .05), (.6, dk + .45, -L * .05)], .22, 'darkmetal', 14); b.tube([(-.45, dk + .45, -L * .05), (.45, dk + .45, -L * .05)], .27, 'rope', 14)
    for i in range(6): x = -H * .5 + (i % 3) * .55; y = sect(.66)[2] + (i // 3) * .3; b.box(x, y, L * .15, x + .5, y + .28, L * .15 + .75, ('orange', 'hull', 'net')[i % 3])
    for i in range(3): b.ring((H * .3, sect(.8)[2] + .06 + i * .07, L * .29), .22 - i * .02, .04, 'rope', 'y', 16)
    for s in (-1, 1):
        for i in range(4): z, w_, d_ = sect(.2 + i * .17); b.tube([(s * (w_ + .1), d_ + .1, z), (s * (w_ + .1), d_ - .45, z)], .12, 'rubber' if i % 2 else 'orange', 10)
    b.save(name)


def crane():
    """Travelling harbour crane on four legs with a lifted jib."""
    b = Build(5); m = 'paint'
    for x in (-2.6, 2.6):
        for z in (-2.4, 2.4): b.box(x - .2, .5, z - .2, x + .2, 6.2, z + .2, m); b.box(x - .3, 0, z - .75, x + .3, .55, z + .75, 'darkmetal')
        b.box(x - .18, 1.0, -2.4, x + .18, 1.4, 2.4, m); b.tube([(x, 1.4, -2.3), (x, 5.9, 2.3)], .07, m, 6); b.tube([(x, 1.4, 2.3), (x, 5.9, -2.3)], .07, m, 6)
    b.box(-3, 6.0, -2.8, 3, 6.6, 2.8, m); b.cyl(0, 6.6, 0, 1.2, .7, 'darkmetal', 24); b.box(-1.5, 7.3, -3.2, 1.5, 9.6, 1.4, 'white'); b.box(-1.55, 9.6, -3.25, 1.55, 9.75, 1.45, 'darkmetal'); b.box(-1.3, 7.3, -4.4, 1.3, 8.7, -3.2, 'concrete')
    b.box(.4, 7.6, 1.4, 1.5, 9.3, 2.3, 'white'); p = [(.45, 8.2, 2.31), (1.45, 8.2, 2.31), (1.45, 9.2, 2.31), (.45, 9.2, 2.31)]; b.face(p, 'win', [(0, 0), (1, 0), (1, 1), (0, 1)], col=(.3, .5, 0))
    a = (0, 8, 1.3); e = (0, 19, 13); k = 14
    P = lambda t, x, y: (x * (1 - t * .7), a[1] + (e[1] - a[1]) * t + y * (1 - t * .6), a[2] + (e[2] - a[2]) * t)
    for x, y in ((-.7, 0), (.7, 0), (0, 1.1)): b.tube([P(0, x, y), P(1, x, y)], .09, m, 6, .06)
    for i in range(k):
        t, u = i / k, (i + 1) / k
        for (x, y), (q, r) in (((-.7, 0), (.7, 0)), ((.7, 0), (0, 1.1)), ((0, 1.1), (-.7, 0))): b.tube([P(t, x, y), P(u, q, r)], .035, m, 5)
    b.tube([(0, 9.7, -2.6), (0, 13.5, -1.6)], .1, m, 6); b.tube([(0, 13.5, -1.6), e], .03, 'darkmetal', 5); b.tube([(0, 13.5, -1.6), (0, 8.5, -4.2)], .03, 'darkmetal', 5)
    b.ring((0, 18.8, 13), .35, .07, 'darkmetal', 'x', 20); b.tube([(0, 18.7, 13.3), (0, 7.5, 13.3)], .025, 'darkmetal', 5); b.box(-.25, 6.8, 13.1, .25, 7.5, 13.5, m); b.ring((0, 6.6, 13.3), .16, .045, 'darkmetal', 'z', 14)
    for i in range(18): b.box(2.7, .6 + i * .31, -1.2 + i * .1, 3.3, .64 + i * .31, -.95 + i * .1, 'metal')
    b.save('harbour_crane')


def container(name, mat):
    b = Build(3); w, h, l = 1.22, 2.6, 3.03
    b.box(-w, .0, -l, w, .14, l, 'darkmetal')
    for s in (-1, 1):
        n = 20; dz = (2 * l - .2) / n
        for i in range(n):
            z = -l + .1 + i * dz; x0, x1 = s * (w - .0), s * (w - .05)
            pts = [(x0, z), (x0, z + dz * .35), (x1, z + dz * .5), (x1, z + dz * .85), (x0, z + dz)]
            for (a, c), (d, e) in zip(pts, pts[1:]): q = [(d, .14, e), (a, .14, c), (a, h - .1, c), (d, h - .1, e)]; b.face(q if s > 0 else q[::-1], mat)
        for z in (-l, l - .1): b.box(s * w, 0, z, s * (w - .1), h, z + .1, mat)
        b.box(s * w, h - .12, -l, s * (w - .08), h, l, mat)
    b.box(-w, h - .06, -l + .02, w, h - .02, l - .02, mat); b.box(-w, .1, -l, w, h, -l + .05, mat)
    for s in (-1, 1): b.box(s * .01, .1, l - .06, s * (w - .08), h - .1, l - .02, mat); [b.cyl(s * x, .1, l + .01, .02, h - .2, 'metal', 6) for x in (.3, .85)]; [b.box(s * .25, y, l, s * .9, y + .05, l + .03, 'metal') for y in (.7, 1.2)]
    b.save(name)


def quay():
    b = Build(4)
    b.cyl(0, 0, 0, .2, .06, 'darkmetal', 16); b.cyl(0, .06, 0, .14, .28, 'darkmetal', 16, .12); b.tube([(-.26, .38, 0), (.26, .38, 0)], .09, 'darkmetal', 12); b.cyl(0, .3, 0, .13, .16, 'darkmetal', 16, .15); b.save('quay_bollard')
    b = Build(6)
    for i in range(12):
        x, y, z = (i % 3) * .62 - .93, (i // 6) * .32, ((i // 3) % 2) * .84 - .8; m = ('orange', 'hull', 'net', 'redpaint')[(i * 7 // 3) % 4]
        if i in (7, 11): continue
        b.box(x, y, z, x + .58, y + .05, z + .78, m)
        for a in (x, x + .54): b.box(a, y + .05, z, a + .04, y + .3, z + .78, m)
        for c in (z, z + .74): b.box(x, y + .05, c, x + .58, y + .3, c + .04, m)
    b.save('fish_crates')
    b = Build(8)  # heap of nets with floats
    for i in range(16):
        a = i * 2.4; r = .9 * (1 - i / 20); b.ring((math.cos(a) * .18, .12 + i * .042, math.sin(a) * .18), r, .13, 'net' if i % 4 else 'rope', 'y', 18)
    for i in range(9): a = i * .7; b.tube([(math.cos(a) * .8, .3 + (i % 3) * .16, math.sin(a) * .8), (math.cos(a) * .8 + .1, .34 + (i % 3) * .16, math.sin(a) * .8 + .14)], .07, 'orange', 10)
    b.save('net_heap')
    b = Build(9)
    b.cyl(0, 0, 0, .045, 1.55, 'redpaint', 8); b.box(-.34, .85, -.05, .34, 1.5, .03, 'redpaint'); b.ring((0, 1.18, .07), .25, .055, 'orange', 'z', 24)
    for i in range(4): a = i * math.pi / 2 + .78; b.ring((math.cos(a) * .25, 1.18 + math.sin(a) * .25, .07), .001, .066, 'white', 'z', 6)
    b.box(-.4, 1.5, -.1, .4, 1.55, .14, 'redpaint'); b.save('lifebuoy')
    b = Build(10)
    for y in (0, .1):
        for i in range(5 if y else 3): (b.box(-.6, y, -.4 + i * .18, .6, y + .025, -.4 + i * .18 + .12, 'boards') if y else b.box(-.6 + i * .55, 0, -.4, -.5 + i * .55, .1, .44, 'boards'))
    for i in range(8): x, y, z = (i % 2) * .58 - .58, .125 + (i // 4) * .36, ((i // 2) % 2) * .42 - .4; b.box(x, y, z, x + .55, y + .34, z + .4, 'white')
    b.save('ice_pallet')


def street():
    b = Build(12)  # classic Dutch street lantern
    b.cyl(0, 0, 0, .16, .12, 'frame', 8, .13); b.cyl(0, .12, 0, .1, .75, 'frame', 12, .075); b.ring((0, .87, 0), .07, .03, 'frame', 'y', 14); b.cyl(0, .87, 0, .05, 2.45, 'frame', 12, .035)
    b.ring((0, 1.5, 0), .04, .02, 'frame', 'y', 12); b.tube([(-.28, 3.05, 0), (.28, 3.05, 0)], .015, 'frame', 8); b.cyl(0, 3.32, 0, .04, .1, 'frame', 8, .12)
    for i in range(6):
        a, c = i * T / 6, (i + 1) * T / 6; f = lambda r, y, t: (math.cos(t) * r, y, math.sin(t) * r); b.face([f(.13, 3.43, c), f(.13, 3.43, a), f(.2, 3.85, a), f(.2, 3.85, c)], 'lampglass'); b.tube([f(.135, 3.42, a), f(.205, 3.86, a)], .012, 'frame', 5); b.face([f(.25, 3.85, c), f(.25, 3.85, a), f(.07, 4.08, a), f(.07, 4.08, c)], 'frame'); b.face([f(.25, 3.85, a), f(.25, 3.85, c), f(0.01, 3.85, c)], 'frame')
    b.cyl(0, 4.08, 0, .05, .1, 'frame', 8, .02); b.save('lantern')
    b = Build(13)  # street lamp with a curved arm
    b.cyl(0, 0, 0, .09, 1, 'metal', 12, .08); b.cyl(0, 1, 0, .06, 4.6, 'metal', 12, .045); b.tube([(0, 5.6, 0)] + [(0, 5.6 + .5 * math.sin(a), .9 * (1 - math.cos(a))) for a in (.3, .6, .9, 1.2, 1.5)] + [(0, 6.12, 1.3)], .04, 'metal', 8); b.box(-.12, 6.05, 1.1, .12, 6.17, 1.75, 'metal'); b.box(-.09, 6.03, 1.2, .09, 6.05, 1.7, 'lampglass'); b.save('street_lamp')
    for name, m in (('bike_black', 'darkmetal'), ('bike_green', 'frame'), ('bike_red', 'redpaint')): bike(name, m)
    b = Build(15)
    for i in range(4): x = -1.5 + i; b.tube([(x, 0, -.35), (x, .72, -.35), (x, .8, -.27), (x, .8, .27), (x, .72, .35), (x, 0, .35)], .024, 'metal', 8)
    b.save('bike_stand')
    b = Build(16)  # clipped beech hedge, 2 m
    n, k = 20, 9; P = {}
    for i in range(n + 1):
        for j in range(k + 1):
            t = j / k * 3; x = -1 + 2 * i / n; w, h = .3, 1.05
            y, z = (t * h, w) if t < 1 else (h, w - (t - 1) * 2 * w) if t < 2 else (h - (t - 2) * h, -w); q = .05
            P[i, j] = (x, max(0, y + b.r.uniform(-q, q)) if 0 < j < k else 0, z + b.r.uniform(-q, q)) if 0 < i < n else (x, y, z)
    for i in range(n):
        for j in range(k): b.face([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]], 'hedge', smooth=True)
    b.save('hedge')
    b = Build(17)  # low brick garden wall, 2 m
    b.box(-1, 0, -.11, 1, .6, .11, 'brick'); b.box(-1, .6, -.15, 1, .68, .15, 'stone'); b.save('garden_wall')
    b = Build(19)  # waiting bench and sandwich board without text
    for s in (-1, 1): b.prism([(s * .0 - .3, 0), (s * .0 + .3, 0), (.28, .95), (-.28, .95)], s * .16 - .015, s * .16 + .015, 'frame')
    b.face([(-.25, .15, .177), (.25, .15, .177), (.23, .88, .177), (-.23, .88, .177)], 'awning'); b.save('street_board')
    b = Build(20)  # planter tub with a clipped ball tree
    b.cyl(0, 0, 0, .26, .5, 'darkmetal', 20, .32); b.cyl(0, .47, 0, .29, .02, 'soil', 20); b.cyl(0, .48, 0, .035, .7, 'leather', 8)
    n = 12
    R = [[(.42 * math.sin(math.pi * i / n) * math.cos(T * j / 18) * b.r.uniform(.94, 1.05), 1.45 - .42 * math.cos(math.pi * i / n) * b.r.uniform(.97, 1.03), .42 * math.sin(math.pi * i / n) * math.sin(T * j / 18) * b.r.uniform(.94, 1.05)) for j in range(18)] for i in range(n + 1)]
    for i in range(n):
        for j in range(18): k = (j + 1) % 18; b.face([R[i][j], R[i + 1][j], R[i + 1][k], R[i][k]], 'hedge', smooth=True)
    b.save('tub_tree')


def bike(name, m):
    b = Build(14); r = .34; rz, fz = -.55, .55
    for z in (rz, fz):
        b.ring((0, r, z), r - .02, .022, 'rubber', 'x', 28); b.ring((0, r, z), r - .05, .01, 'chrome', 'x', 28); b.tube([(-.04, r, z), (.04, r, z)], .028, 'chrome', 10)
        for k in range(10): a = T * k / 10; b.tube([(0, r, z), (0, r + math.sin(a) * .29, z + math.cos(a) * .29)], .003, 'chrome', 3, caps=False)
        g = [(0, r + (r + .04) * math.sin(a), z + (r + .04) * math.cos(a)) for a in [(.5 + i * .23 if z < 0 else .1 + i * .23) for i in range(11)]]; b.tube(g, .026, m, 6)
    t = lambda p, rr, mm=m: b.tube(p, rr, mm, 8)
    t([(0, .3, -.05), (0, .36, .14), (0, .52, .3), (0, .66, .38)], .024); t([(0, .3, -.05), (0, .86, -.2)], .021); t([(0, .66, .38), (0, .88, .335)], .026)
    for s in (-1, 1):
        t([(s * .04, .3, -.05), (s * .04, r, rz)], .012); t([(s * .03, .74, -.17), (s * .04, r, rz)], .011); t([(s * .035, .66, .38), (s * .035, r, fz)], .013); t([(s * .07, .76, -.7), (s * .05, r, rz)], .008)
        t([(s * .3, 1.02, .1), (s * .2, 1.03, .24), (0, 1.0, .31)], .011, 'chrome'); t([(s * .3, 1.02, .14), (s * .31, 1.01, .02)], .017, 'leather')
    t([(0, .88, .335), (0, 1.0, .31)], .014, 'chrome'); t([(0, .86, -.2), (0, .93, -.22)], .013, 'chrome')
    b.box(-.09, .93, -.37, .09, .99, -.2, 'leather'); b.box(-.045, .94, -.2, .045, .985, -.09, 'leather'); b.box(-.08, .755, -.72, .08, .77, -.3, m); b.box(.045, .26, -.62, .075, .38, .03, m)
    b.ring((.06, .3, -.05), .08, .012, 'chrome', 'x', 16); t([(.09, .3, -.05), (.1, .15, .03)], .01, 'chrome'); t([(-.07, .3, -.05), (-.1, .45, -.13)], .01, 'chrome'); b.box(.08, .135, -.0, .18, .16, .07, 'rubber'); b.box(-.18, .44, -.17, -.08, .465, -.1, 'rubber')
    b.tube([(0, .74, .44), (0, .74, .5)], .035, 'chrome', 10, .045); b.box(-.03, .7, -.74, .03, .73, -.72, 'glow_red'); t([(.05, .3, -.12), (.17, .0, -.2)], .008, 'chrome'); b.save(name)


def yard():
    b = Build(30)  # climbing frame with slide
    for x in (-.9, .9):
        for z in (-.9, .9): b.box(x - .06, 0, z - .06, x + .06, 2.9, z + .06, 'boards')
    b.box(-.95, 1.4, -.95, .95, 1.5, .95, 'boards'); b.face([(-1.15, 2.75, 1.1), (1.15, 2.75, 1.1), (1.15, 3.55, 0), (-1.15, 3.55, 0)], 'redpaint'); b.face([(1.15, 2.75, -1.1), (-1.15, 2.75, -1.1), (-1.15, 3.55, 0), (1.15, 3.55, 0)], 'redpaint')
    b.face([(1.15, 2.74, 1.1), (-1.15, 2.74, 1.1), (-1.15, 3.54, 0), (1.15, 3.54, 0)], 'redpaint'); b.face([(-1.15, 2.74, -1.1), (1.15, 2.74, -1.1), (1.15, 3.54, 0), (-1.15, 3.54, 0)], 'redpaint')
    for z in (-.9, .9): b.box(-.9, 2.0, z - .02, .9, 2.25, z + .02, 'paint')
    n = 12; C = [(.95 + 2.9 * i / n, 1.5 - 1.3 * (i / n) ** .9 - .02 * math.sin(i)) for i in range(n + 1)]
    for (a, c), (d, e) in zip(C, C[1:]): b.face([(a, c, .3), (d, e, .3), (d, e, -.3), (a, c, -.3)], 'chrome', smooth=True); b.face([(a, c - .02, -.3), (d, e - .02, -.3), (d, e - .02, .3), (a, c - .02, .3)], 'paint')
    for s in (-.3, .3): b.tube([(a, c + .12, s) for a, c in C], .035, 'paint', 8)
    for i in range(6): b.tube([(-.95 - .5 * (1 - i / 6), .2 + i * .24, -.35), (-.95 - .5 * (1 - i / 6), .2 + i * .24, .35)], .025, 'metal', 8)
    for s in (-.35, .35): b.tube([(-1.5, 0, s), (-.92, 1.55, s)], .035, 'hull', 8)
    b.save('climbing_frame')
    b = Build(31)  # table tennis table of concrete
    b.box(-1.37, .7, -.76, 1.37, .78, .76, 'frame'); b.box(-1.0, 0, -.5, -.8, .7, .5, 'concrete'); b.box(.8, 0, -.5, 1.0, .7, .5, 'concrete'); b.box(-.01, .78, -.78, .01, .93, .78, 'metal'); b.box(-1.37, .781, -.01, 1.37, .783, .01, 'white'); b.save('pingpong')
    b = Build(32)
    for s in (-1, 1): b.tube([(s * 1.5, 0, 0), (s * 1.5, 2, 0)], .05, 'white', 8); b.tube([(s * 1.5, 2, 0), (s * 1.5, 0, -.9)], .03, 'white', 6)
    b.tube([(-1.5, 2, 0), (1.5, 2, 0)], .05, 'white', 8)
    for i in range(13): x = -1.5 + i * .25; b.tube([(x, 2, 0), (x, 0, -.9)], .006, 'white', 4, caps=False)
    for i in range(8): t = i / 8; b.tube([(-1.5, 2 - 2 * t, -.9 * t), (1.5, 2 - 2 * t, -.9 * t)], .006, 'white', 4, caps=False)
    b.save('goal')


cutter('boat_a', 15, 4.6, 1); cutter('boat_b', 11, 3.6, 2, False); crane(); container('container', 'hull'); quay(); street(); yard()
