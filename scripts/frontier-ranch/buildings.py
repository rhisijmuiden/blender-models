"""Buildings of the ranch: house, barn, bunkhouse, storage shed, entrance gate, wind pump, water trough, hay stack."""
import math
import numpy as np
from timber import V, Z, move, turn, unit, lump
X, Y = V(1, 0, 0), V(0, 1, 0)


def sway(amount=.02, lean=(0., 0.), sag=None):
    """nothing stands quite straight: lean per metre of height, small waves, sag=(depth, half length, height where it starts, height of the ridge)"""
    def f(P):
        P = P.copy(); z = np.clip(P[:, 2], 0, None); w = np.clip(z / 2.5, 0, 1.2)
        if sag: d, hx, z0, z1 = sag; P[:, 2] -= d * np.clip((z - z0) / (z1 - z0), 0, 1) * np.clip(1 - (P[:, 0] / hx) ** 2, 0, 1)
        P[:, 0] += lean[0] * z + amount * w * lump(P * .45, 1); P[:, 1] += lean[1] * z + amount * w * lump(P * .45, 2); P[:, 2] += amount * .5 * w * lump(P * .5 * (1, 1, .2), 3); return P
    return f


def gable_roof(k, x0, x1, y0, y1, ze, zr, over=.38, gover=.36, yr=None, tails=.62, barge='grey', exposure=.30, width=.225, **o):
    """two shingled slopes, ridge along X at yr; ze is the height of the wall top at y0 and y1"""
    yr = (y0 + y1) / 2 if yr is None else yr; L = x1 - x0 + 2 * gover; xa = x0 - gover; th = .07
    for s, yw in ((-1, y0), (1, y1)):
        run, rise = abs(yr - yw), zr - ze; c, sn = run / math.hypot(run, rise), rise / math.hypot(run, rise); S = math.hypot(run, rise) + over; ey = V(0, -s * c, sn); n = V(0, s * sn, c); o['thick'] = .022 if rise / run > .5 else .015; foot = V(0, yw + s * over * c, ze - over * sn) + n * th
        k.shingles(foot + X * (xa if s < 0 else xa + L), X * -s, ey, L, S, exposure, width, **o)
        m = max(1, round(S / .30)) if not k.low else 1; e = S / m      # sheathing, seen from below and in the gable
        for i in range(m): k.board(foot + X * xa + ey * (i + .5) * e - n * .014, foot + X * (xa + L) + ey * (i + .5) * e - n * .014, e - .012, .022, -n, 'brown', tone=k.tone(.45, .6), sides=False, seg=2 if k.low else max(2, round(L / 1.3)), ends=True, bow=.002)
        if not k.low and tails:
            q = round((x1 - x0) / tails)
            for i in range(q + 1): x = x0 + .04 + (x1 - x0 - .08) * i / q; k.board(foot + X * x + ey * .05 - n * .085, foot + X * x + ey * (over + .25) - n * .085, .05, .12, X, 'grey', back=True, seg=1, nails=False, skew=(0, 0), tone=k.tone(.65, .85)); 
        for gx, d in ((xa + .012, -1), (xa + L - .012, 1)): k.board(foot + X * gx - ey * .03 - n * .085, foot + X * gx + ey * (S + .03) - n * .085, .17, .032, X * d, barge, back=True, strip=1, skew=(0, 0))
    for s in (-1, 1): k.board(V(xa - .02, yr + s * .075, zr + th * 1.35 + .012), V(xa + L + .02, yr + s * .075, zr + th * 1.35 + .012), .18, .022, V(0, s * .62, 1), 'grey', back=True, seg=6 if not k.low else 2, bow=.01)
    return yr


def gable(ze, zr, a, b): m = (a + b) / 2; return lambda s: ze + (zr - ze) * (1 - abs(s - m) / (m - a))


def corner_boards(k, x0, x1, y0, y1, z0, z1, kind='grey', tone=None, w=.13, o=.045):
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)):
            t = k.tone(.8, 1.) if tone is None else V(tone) * k.u(.88, 1); k.board((x + sx * (o - w / 2), y + sy * o, z0), (x + sx * (o - w / 2), y + sy * o, z1), w, .028, (0, sy, 0), kind, tone=t, ends=False, bow=.003); k.board((x + sx * o, y + sy * (o - w / 2), z0), (x + sx * o, y + sy * (o - w / 2), z1), w, .028, (sx, 0, 0), kind, tone=t * .97, ends=False, bow=.003)


def footing(k, x0, x1, y0, y1, zf, step=1.8, skirt=True):
    """stones under the corners, sill beams, dark space"""
    for i, x in enumerate(np.linspace(x0 + .18, x1 - .18, max(2, round((x1 - x0) / step) + 1))):
        for y in (y0 + .12, y1 - .12): k.stone((x, y, zf * .22), (k.u(.38, .55), k.u(.34, .45), zf * .78), .12, .4, [(2, -1)], rot=k.u(-15, 15)); k.stone((x + k.u(-.03, .03), y, zf * .55), (k.u(.3, .42), .34, zf * .4), .12, .4, [(2, -1)], rot=k.u(-20, 20)) if zf > .3 and not k.low else None
    for y, n in ((y0, -1), (y1, 1)): k.beam((x0 - .01, y, zf - .09), (x1 + .01, y, zf - .09), .19, .2, (0, n, 0), 'brown', back=False, bev=.02)
    for x, n in ((x0, -1), (x1, 1)): k.beam((x, y0, zf - .09), (x, y1, zf - .09), .19, .2, (n, 0, 0), 'brown', back=False, bev=.02)
    if skirt: k.box((x0 + .45, y0 + .4, -.02), (x1 - .45, y1 - .4, zf), 'iron', .05, 'zZ')


def deck(k, x0, x1, y0, y1, z, along='y', w=.17, kind='grey', edge=True):
    """boardwalk or porch floor"""
    a, b = (x0, x1) if along == 'y' else (y0, y1); m = max(1, round((b - a) / (w * (2 if k.low else 1)))); e = (b - a) / m
    for i in range(m):
        s = a + (i + .5) * e; r = k.u(-.015, .015); p, q = ((s, y0 + r, z - .018), (s, y1, z - .018)) if along == 'y' else ((x0 + r, s, z - .018), (x1 - r, s, z - .018)); k.board(p, q, e - .008, .035, Z, kind, tone=k.tone(.72, 1.), bow=.005, sides=not k.low)
    if edge:
        k.beam((x0 + .02, y0 + .07, z - .11), (x1 - .02, y0 + .07, z - .11), .14, .09, (0, -1, 0), kind, back=False, tone=k.tone(.6, .8))
        for x, n in ((x0 + .06, -1), (x1 - .06, 1)): k.beam((x, y0 + .05, z - .11), (x, y1, z - .11), .14, .08, (n, 0, 0), kind, back=False, tone=k.tone(.6, .8))


def house(k):
    x0, x1, y0, y1, zf, zw, zr = -5.35, 4.55, -1.65, 3.75, .44, 3.14, 5.15; hw = zw - zf; yr = (y0 + y1) / 2
    footing(k, x0, x1, y0, y1, zf); dx = -.55
    win = [(-3.35, .92, 1.18, 'curtain'), (2.35, .92, 1.18, 'gingham')]; s = lambda x: x - x0; sill = .82
    k.wall((x0, y0, zf), X, x1 - x0, hw, [(s(dx) - .5, s(dx) + .5, 0, 2.06)] + [(s(x) - w / 2, s(x) + w / 2, sill, sill + h) for x, w, h, _ in win], style='lap')
    k.wall((x1, y1, zf), -X, x1 - x0, hw, [(x1 - 2.6 - .4, x1 - 2.6 + .4, sill + .1, sill + 1.1), (x1 + 2.9 - .4, x1 + 2.9 + .4, sill + .1, sill + 1.1)], style='lap')
    g = gable(hw, zr - zf, 0, y1 - y0); L = y1 - y0
    k.wall((x0, y1, zf), -Y, L, 0, [(L / 2 - .45, L / 2 + .45, sill, sill + 1.15), (L / 2 - .26, L / 2 + .26, 3.0, 3.55)], style='lap', top=g); k.wall((x1, y0, zf), Y, L, 0, [], style='lap', top=g)
    corner_boards(k, x0, x1, y0, y1, zf - .02, zw + .02)
    for x, w, h, c in win: k.window((x, y0, zf + sill), X, w, h, (2, 2), 'grey', c, head=1)
    for x in (2.6, -2.9): k.window((x, y1, zf + sill + .1), -X, .8, 1.0, (2, 2), 'grey', 'curtain')
    k.window((x0, yr, zf + sill), -Y, .9, 1.15, (2, 2), 'grey', 'gingham', head=1); k.window((x0, yr, zf + 3.0), -Y, .52, .55, (2, 1), 'grey', None); k.door((dx, y0, zf), X, 1.0, 2.06, 'brown', 'grey')
    gable_roof(k, x0, x1, y0, y1, zw, zr)
    # porch
    pz, py, pt = zf - .05, -3.72, 2.50; deck(k, x0 + .1, x1 - .1, py, y0 - .03, pz); xs = [x0 + .28, -3.1, -1.55, .62, 2.55, x1 - .28]
    for x in np.linspace(x0 + .3, x1 - .3, 5): k.stone((x, py + .18, .10), (.42, .36, .36), .12, .4, [(2, -1)], rot=k.u(-20, 20))
    for i, x in enumerate(xs): k.pole((x, py + .16, pz), (x + k.u(-.02, .02), py + .16, pt), .07, .06, bend=.006); [k.pole((x, py + .16, pt - .48), (x + d * .46, py + .16, pt + .01), .038, .034, seg=7, rings=1) for d in (-1, 1) if x0 + .2 < x + d * .5 < x1 - .2]
    k.pole((x0 - .05, py + .16, pt + .06), (x1 + .05, py + .16, pt + .06), .085, .075, rings=8)
    p0 = V(0, py - .32, pt - .02); p1 = V(0, y0 - .02, zw - .12); ey = unit(p1 - p0); S = np.linalg.norm(p1 - p0); n = np.cross(X, ey); xa, W = x0 - .22, x1 - x0 + .44
    k.shingles(p0 + X * xa + n * .13, X, ey, W, S, .30, .225, bare=0)
    for i in range(9 if not k.low else 1): e = S / (9 if not k.low else 1); k.board(p0 + X * xa + ey * (i + .5) * e + n * .116, p0 + X * (xa + W) + ey * (i + .5) * e + n * .116, e - .012, .02, -n, 'brown', tone=k.tone(.55, .75), sides=False, ends=False, seg=2)
    if not k.low:
        for x in np.linspace(x0, x1, 13): k.pole(V(x, 0, 0) + p0 + n * .06 + ey * .04, V(x, 0, 0) + p1 + n * .05, .045, .04, seg=7, rings=2, caps=(True, False))
    for a, d in ((xa + .01, -1), (xa + W - .01, 1)): k.board(p0 + X * a + n * .07 - ey * .02, p0 + X * a + n * .07 + ey * S, .15, .03, X * d, 'grey', back=True)
    for a, b in ((xs[0], xs[1]), (xs[3], xs[4]), (xs[4], xs[5])):       # railing of thin poles
        k.pole((a, py + .16, pz + .82), (b, py + .16, pz + .84), .035, .032, seg=7); k.pole((a, py + .16, pz + .16), (b, py + .16, pz + .17), .03, .028, seg=7)
        if not k.low: m = round((b - a) / .24); [k.pole((a + (b - a) * (i + .5) / m, py + .16, pz + .15), (a + (b - a) * (i + .5) / m + k.u(-.02, .02), py + .16, pz + .83), .017, .015, seg=5, rings=1, caps=(False, False)) for i in range(m)]
    k.steps(dx, py + .02, pz, 1.6, 2)
    # chimney of field stone at the right gable
    cy = yr + .1; k.stones((x1 + .02, cy - .88, -.05), (x1 + .84, cy + .88, 2.35), .27, .40, .24, faces='XyY'); k.stones((x1 + .02, cy - .66, 2.35), (x1 + .74, cy + .66, 2.75), .22, .36, .22, faces='XyY'); k.stones((x1 + .02, cy - .46, 2.75), (x1 + .64, cy + .46, 5.62), .25, .36, .2, faces='xXyY'); k.stones((x1 - .04, cy - .52, 5.62), (x1 + .70, cy + .52, 5.80), .18, .42, .22, skip_up=False)
    for s in (-1, 1): k.lathe([(.11, 5.72), (.125, 5.75), (.105, 6.02), (.12, 6.05), (.12, 6.05), (.09, 6.05), (.08, 5.8)], 10, 'stone', c=(x1 + .33, cy + s * .20, 0), tone=(.75, .42, .28))
    # lived in
    k.barrel(x1 - .35, y0 - .42, pz, .86, .26, .32, True); k.bench(-3.4, y0 - .42, pz, 1.6, 0, True); k.bench(1.45, y0 - .36, pz, 1.1); k.woodpile(-1.85, y0 - .30, pz, .95, .72, .40); k.lantern(dx + .78, y0 - .16, zf + 1.72); k.strap([(dx + .78, y0 - .02, zf + 2.12), (dx + .78, y0 - .17, zf + 2.12)], .03, Z, .008)
    with k.push(move(dx, y0 - .075, zf + 1.66), turn('X', 90)): k.strap([(math.sin(a) * .07, -math.cos(a) * .085, 0) for a in np.linspace(.6, 5.68, 11)], .022, Z, .008)        # horseshoe
    k.crate(1.5, y0 - .30, pz + .47, .34, .26, .18, 8, True); k.sack(3.2, y0 - .35, pz, .55, .38, .3, 20, True); k.pole((x0 + .9, y0 - .12, pz), (x0 + .82, y0 - .04, pz + 1.45), .016, .014, seg=6, rings=1); k.lathe([(.07, 0), (.085, .05), (.05, .22), (.02, .30), (.02, .34)], 9, 'straw', axis=(-.05, .05, 1), c=(x0 + .9, y0 - .12, pz))
    return dict(door=dict(x=dx, z=-y0, height=zf), porch=dict(front_z=-py, floor=round(pz, 2)), smoke=[x1 + .33, 6.1, -cy])


MODELS = {
    'ranch-house': dict(make=house, seed=11, title='Ranch house', text='Small timber ranch house that leans a little, with porch, field stone chimney, shingle roof, curtains, rain barrel, bench and fire wood.', tags=['house', 'ranch', 'cabin', 'western', 'building', 'porch'], deform=sway(.03, (-.012, .006), (.11, 5.3, 3.0, 5.2)), yaw=-32, pitch=14,
        views=dict(front=((-6.2, -12.5, 1.75), (-.3, 0, 2.1), 50), side=((10.5, -9, 1.75), (.8, 0, 2.3), 50), top=((-9, -12, 8.5), (0, 0, 1.6), 46), close=((-4.6, -6.3, 1.65), (-1.2, -1.6, 1.7), 55))),
}


def sheathed(k, *a, **o): return gable_roof(k, *a, **o)


def ledged(k, w, h, kind='grey', tone=None, back=True):
    """big plank door, flat in the plane x 0..w, front -Y, with ledges and braces on the outside"""
    c = (lambda: k.tone(.7, .95)) if tone is None else (lambda: V(tone) * k.u(.85, 1)); m = max(4, round(w / .21)) if not k.low else max(3, round(w / .4)); e = w / m
    for i in range(m): k.board(((i + .5) * e, 0, .03 + k.u(0, .02)), ((i + .5) * e, 0, h - k.u(0, .02)), e - .008, .026, -Y, kind, tone=c(), back=back, ends=not k.low)
    for z in (.3, h * .5, h - .3): k.board((.04, -.026, z), (w - .04, -.026, z), .17, .028, -Y, kind, tone=c())
    for a, b in ((.3, h * .5), (h * .5, h - .3)): k.board((.1, -.025, a + .1), (w - .1, -.025, b - .1), .13, .024, -Y, kind, tone=c(), nails=False)


def barn(k):
    x0, x1, y0, y1, zw, zr = -4.6, 4.6, -6., 6., 3.5, 6.9; D = y1 - y0; B = x1 - x0; g = gable(zw, zr, 0, B); up = dict(style='upright', w=.24, back=True, liner=False, gap=.014); dw, dh = 1.75, 3.05
    for x in np.linspace(x0 + .1, x1 - .1, 4):
        for y in (y0, y1): k.stone((x, y, .07), (.5, .42, .32), .12, .4, [(2, -1)], rot=k.u(-20, 20))
    for y in np.linspace(y0 + 2.4, y1 - 2.4, 4): [k.stone((x, y, .07), (.42, .5, .32), .12, .4, [(2, -1)], rot=k.u(-20, 20)) for x in (x0, x1)]
    tt = lambda: k.tone(.62, 1., .07)
    k.wall((x0, y0, .10), X, B, 0, [(B / 2 - dw, B / 2 + dw, -.1, dh - .1), (B / 2 - .75, B / 2 + .75, 3.75, 5.2)], top=lambda s: g(s) - .12, tone=tt, **up); k.wall((x1, y1, .10), -X, B, 0, [], top=lambda s: g(s) - .12, tone=tt, **up)
    k.wall((x0, y1, .10), -Y, D, zw - .14, [(D / 2 - .5, D / 2 + .5, 1.3, 2.0)], tone=tt, **up); k.wall((x1, y0, .10), Y, D, zw - .14, [(3.5, 4.5, 1.3, 2.0)], tone=tt, **up)
    # frame: posts, tie beams, rafters, seen through the doors and the gaps
    ys = np.linspace(y0 + .14, y1 - .14, 5)
    for y in ys:
        for x in (x0 + .13, x1 - .13): k.beam((x, y, 0), (x, y, zw - .05), .18, .18, X if x < 0 else -X, 'brown')
        k.beam((x0 + .05, y, zw - .14), (x1 - .05, y, zw - .14), .2, .16, Y, 'brown')
        for s in (-1, 1):
            k.beam((s * 1.9, y, 0), (s * 1.9, y, zw - .2), .16, .16, V(-s, 0, 0), 'brown') if y not in (ys[0], ys[-1]) else None
            if not k.low: k.beam((s * (x1 - .15), y, zw - .1), (s * .03, y, zr - .16), .14, .1, V(-s * .6, 0, -1), 'brown', back=False, ends=False); k.beam((s * (x1 - .2), y, 2.5), (s * (x1 - 1.05), y, zw - .2), .12, .1, Y, 'brown', seg=1)
    for z in (1.15, 2.2):
        for s in (-1, 1): k.beam((s * (x1 - .08), y0, z), (s * (x1 - .08), y1, z), .14, .08, V(-s, 0, 0), 'brown', ends=False, seg=3)
    for i in range(20 if not k.low else 5): e = (x1 - x0 - .2) / (20 if not k.low else 5); k.board((x0 + .1 + (i + .5) * e, ys[1], zw - .02), (x0 + .1 + (i + .5) * e, y1 - .05, zw - .02), e - .012, .04, Z, 'brown', back=True, seg=2)
    gable_roof(k, *(-0., 0., 0, 0, 0, 0)) if 0 else None
    with k.push(turn('Z', 90)): gable_roof(k, y0, y1, -x1, -x0, zw, zr, .45, .42, exposure=.34, width=.27, tails=.9, bare=.02)
    corner_boards(k, x0, x1, y0, y1, .05, zw - .05, w=.16, o=.03)
    # door frame, leaves (own objects, they stand open), loft door, hoist
    for s in (-1, 1): k.board((s * (dw + .08), y0 - .03, 0), (s * (dw + .08), y0 - .03, dh + .05), .17, .04, -Y, 'grey')
    k.board((-dw - .25, y0 - .035, dh + .10), (dw + .25, y0 - .035, dh + .10), .22, .05, -Y, 'grey'); red = None
    for s, nm, ang in ((1, 'leaf-r', 118), (-1, 'leaf-l', -104)):
        k.own(nm, (s * -dw, y0 - .06, 0))
        with k.push(move(s * -dw, y0 - .06, .06), turn('Z', -ang if s > 0 else -ang)):
            with k.push(np.diag([float(s), 1, 1, 1])) if 0 else k.push(move(0 if s > 0 else -dw + .01, 0, 0)): ledged(k, dw - .01, dh - .08, 'brown')
            for z in (.3, dh - .38): k.strap([(s * -.02, -.044, z), (s * .75, -.044, z)], .07, -Y, .008)
        k.body()
    k.own('loft-door', (-.78, y0 - .05, 3.85))
    with k.push(move(-.78, y0 - .05, 3.87), turn('Z', -100)): ledged(k, 1.5, 1.4, 'brown')
    k.body()
    for s in (-1, 1): k.board((s * .81, y0 - .03, 3.82), (s * .81, y0 - .03, 5.35), .13, .035, -Y, 'grey', seg=1)
    k.board((-.95, y0 - .035, 5.36), (.95, y0 - .035, 5.36), .14, .04, -Y, 'grey'); k.board((-.95, y0 - .05, 3.80), (.95, y0 - .05, 3.80), .14, .06, -Y, 'grey'); k.beam((0, y0 + 1.2, zr - .62), (0, y0 - 1.05, zr - .62), .16, .18, Z, 'brown')
    k.lathe([(.05, -.03), (.10, -.03), (.10, -.03), (.08, 0), (.10, .03), (.10, .03), (.05, .03)], 12, axis=X, c=(0, y0 - .92, zr - .88)); k.tube([(0, y0 - .92, zr - .70), (0, y0 - .92, zr - .88)], .014, 5); k.tube([(0, y0 - 1.02, zr - .88), (.01, y0 - 1.02, 4.2), (0, y0 - 1.03, 2.5)], .016, 5, 'rope'); k.tube([(0, y0 - 1.03, 2.5), (.05, y0 - 1.03, 2.40), (.02, y0 - 1.03, 2.33), (-.05, y0 - 1.03, 2.38)], .013, 5)
    # windows are openings with bars
    for x, y, n in ((x0 - .02, 0, -1), (x1 + .02, y0 + 4, 1)):
        for o in (-.56, .56): k.board((x, y + o, 1.32), (x, y + o, 2.18), .12, .035, (n, 0, 0), 'grey', seg=1)
        for z in (1.36, 2.15): k.board((x + n * .01, y - .68, z), (x + n * .01, y + .68, z), .12, .04, (n, 0, 0), 'grey', seg=1)
        for o in (-.25, 0, .25): k.pole((x - n * .02, y + o, 1.35), (x - n * .02, y + o, 2.15), .022, .022, seg=6, rings=1)
    # hay in the loft and below, stalls, tools
    hay(k, (-1.9, 1.5, zw), 1.9, 1.35, 130); hay(k, (1.5, 3.3, zw), 2.1, 1.7, 130); hay(k, (-3.1, -3.9, 0), 1.2, 1.1, 110); k.box((x0 + .1, y1 - .3, 0), (x1 - .1, y1 - .2, zw), 'brown', .25, 'zZ')
    for y in (-1.2, 1.4): [k.board((x1 - .1, y, .25 + i * .32), (1.9, y, .25 + i * .32), .26, .035, -Y, 'brown', back=True) for i in range(4)]
    k.barrel(x0 - .45, y0 + .5, 0, .88, .27, .335, True); k.crate(-2.9, y0 - .45, 0, .6, .45, .4, 8); k.sack(-3.55, y0 - .40, 0, .62, .42, .32, 0, True); k.sack(-4.05, y0 - .36, 0, .58, .42, .32, 40, True); k.pole((2.3, y0 - .30, 0), (2.38, y0 - .05, 1.65), .018, .016, seg=6, rings=2)
    for o in (-.07, 0, .07): k.tube([(2.38 + o * .3, y0 - .06, 1.63), (2.38 + o, y0 - .06, 1.72), (2.38 + o, y0 - .08, 1.95)], .006, 4)
    with k.push(move(3.35, y0 - .16, .62), turn('X', -8)): k.wheel(.62, (0, 0, 0), (0, -1, 0), 12, .05, .09, tone=(.8, .74, .68))
    return dict(door=dict(x=0, z=-y0, width=2 * dw, height=dh), loft_height=zw, leaves='leaf-l, leaf-r and loft-door turn about y at their own origin; they stand open, rotation 0 is the open position')


def hay(k, c, r, h, wisps=200, pole=False, ry=None, flat=.0):
    """a heap of hay with loose stalks that break the outline"""
    c = V(c); n, m = (9, 4) if k.low else (26, max(5, round(h * 1.35 / .24))); ry = ry or r; sd = k.u(0, 50); an = np.linspace(0, 2 * np.pi, n + 1); ts = np.linspace(0, 1, m + 1); a_, b_ = k.strip('straw', 0, 4)
    f = lambda t, a: (1 - t ** 2.2) ** .75 * (1 + .07 * np.sin(3 * a + sd) + .05 * np.sin(7 * a + 9 * t + sd)) * (1 + .06 * math.sin(3.2 * math.pi * t)); g = lambda t, a: c + V(r * f(t, a) * math.cos(a), ry * f(t, a) * math.sin(a), h * t); P = np.array([[g(t, a) for a in an] for t in ts]); ln = ts * h * 1.35; UV = [[(a / 6.283 * max(1, round(2 * math.pi * r / 4)) + sd, a_ + (b_ - a_) * (i % 2)) for a in an] for i in range(m + 1)]; C = [[V(1, 1, 1) * (.72 + .28 * t) * (1 - .12 * math.sin(a * 5 + t * 11 + sd) ** 2) for a in an] for t in ts]; k.grid(P, UV, C, ('from', c))
    if k.low: return
    Q, U, T, NN = [], [], [], []
    for _ in range(round(wisps * 2.6)):
        t = k.q.random() ** .8 * .96; a = k.u(0, 6.283); p = g(t, a); o = unit(V(math.cos(a), math.sin(a), .45 + t)); d = unit(o * k.u(.25, .8) + V(-math.sin(a), math.cos(a), 0) * k.u(-1, 1) + Z * k.u(-1.0, .15)); l = k.u(.14, .46); w = np.cross(d, o); w = unit(w) * k.u(.004, .0085); u = k.q.random(); v = k.u(a_, b_ - .012); e = p + d * l - Z * l * .2; p = p - o * .01; tn = k.tone(.75, 1.); s = l / 4
        Q += [[p - w, p + w, e, e], [p + w, p - w, e, e]]; U += [[(u, v), (u, v + .004), (u + s, v + .002), (u + s, v + .002)], [(u, v + .004), (u, v), (u + s, v + .002), (u + s, v + .002)]]; T += [tn, tn * .9]; NN += [o, o]
    k.quads(Q, U, np.array(T), np.array(NN))


def bunkhouse(k):
    x0, x1, y0, y1, zf, zw, zr = -2.6, 2.3, -1.9, 1.9, .32, 2.55, 3.95; B, D = x1 - x0, y1 - y0; hw = zw - zf; footing(k, x0, x1, y0, y1, zf, 2.2); dx = -1.0; g = gable(hw, zr - zf, 0, D)
    up = dict(style='upright', w=.26, batten=True); k.wall((x0, y0, zf), X, B, hw, [(dx - x0 - .44, dx - x0 + .44, 0, 1.92), (1.0 - x0 - .4, 1.0 - x0 + .4, .85, 1.7)], **up); k.wall((x1, y1, zf), -X, B, hw, [(B / 2 - .35, B / 2 + .35, 1.0, 1.7)], **up); k.wall((x0, y1, zf), -Y, D, 0, [(D / 2 - .35, D / 2 + .35, .95, 1.7)], top=g, **up); k.wall((x1, y0, zf), Y, D, 0, [], top=g, **up)
    corner_boards(k, x0, x1, y0, y1, zf, zw); k.door((dx, y0, zf), X, .88, 1.92); k.window((1.0, y0, zf + .85), X, .8, .85, (2, 2), 'grey', 'curtain', head=1); k.window((-.15, y1, zf + 1.0), -X, .7, .7, (2, 1)); k.window((x0, 0, zf + .95), -Y, .7, .75, (2, 1), 'grey', 'curtain')
    gable_roof(k, x0, x1, y0, y1, zw, zr, .42, .34)
    deck(k, dx - .9, 2.2, y0 - 1.05, y0 - .03, zf - .06); [k.stone((x, y0 - .92, .06), (.36, .3, .28), .12, .4, [(2, -1)], rot=k.u(-20, 20)) for x in (dx - .75, .6, 2.05)]; k.steps(dx, y0 - 1.03, zf - .06, 1.1, 1)
    xs = (dx - .82, 2.12); k.pole((xs[0] - .2, y0 - .95, 2.16), (xs[1] + .2, y0 - .95, 2.18), .065, .06); p0, p1 = V(0, y0 - 1.3, 2.14), V(0, y0 - .02, 2.50); ey = unit(p1 - p0); S = np.linalg.norm(p1 - p0); n = np.cross(X, ey); W = xs[1] - xs[0] + .5; xa = xs[0] - .25
    for x in xs: k.pole((x, y0 - .95, zf - .06), (x, y0 - .95, 2.15), .06, .052, bend=.008)
    for i in range(round(W / .2)): k.board(p0 + X * (xa + (i + .5) * .2) + n * (.10 + .016 * (i % 2)), p0 + X * (xa + (i + .5) * .2) + ey * S + n * (.10 + .016 * (i % 2)), .215, .022, n, 'grey', back=True, rag=.03)
    # stove pipe, bench, wash stand
    k.lathe([(.075, 0), (.075, 1.5), (.085, 1.5), (.085, 1.56)], 10, 'iron', c=(1.35, .55, 3.15)); k.lathe([(.16, 1.60), (.001, 1.74)], 10, 'iron', c=(1.35, .55, 3.15)); k.lathe([(.14, .0), (.085, .12)], 10, 'iron', c=(1.35, .55, 3.50)); k.bench(1.05, y0 - .34, zf - .06, 1.3); k.barrel(x1 + .42, y0 + .5, 0, .86, .26, .32, True); k.lantern(dx + .68, y0 - .16, zf + 1.45); k.woodpile(x1 + .30, .95, 0, 1.5, .8, .42, 90)
    k.tube([(x0 - .03, -1.2, 1.9), (x0 - .10, -1.2, 1.9), (x0 - .11, -1.2, 1.95)], .009, 5)
    for j in range(5): k.tube([(x0 - .08 - .012 * (j % 2), -1.2 + (.16 + .01 * j) * math.sin(a), 1.68 - (.24 + .012 * j) * math.cos(a)) for a in np.linspace(0, 6.283, 15)], .010, 4, 'rope', k.u(.8, 1), False)
    return dict(door=dict(x=dx, z=-y0, height=zf), smoke=[1.35, 4.9, -.55])


def storage(k):
    x0, x1, y0, y1, zf, z0, z1 = -2.1, 2.1, -1.5, 1.5, .18, 2.75, 2.1; B, D = x1 - x0, y1 - y0; up = dict(style='upright', w=.23, gap=.014); ov = .35; sl = (z0 - z1) / D
    for x in (x0 + .1, 0, x1 - .1): [k.stone((x, y, .03), (.45, .36, .28), .12, .4, [(2, -1)], rot=k.u(-20, 20)) for y in (y0 + .05, y1 - .05)]
    tt = lambda: k.tone(.58, 1., .08); k.wall((x0, y0, zf), X, B, z0 - zf + .045, [(.75, 2.35, 0, 1.95)], tone=tt, **up); k.wall((x1, y1, zf), -X, B, z1 - zf, [], tone=tt, **up); k.wall((x0, y1, zf), -Y, D, 0, [], top=lambda s: z1 - zf + sl * s, tone=tt, **up); k.wall((x1, y0, zf), Y, D, 0, [(1.1, 1.8, 1.15, 1.65)], top=lambda s: z0 - zf - sl * s, tone=tt, **up)
    [k.board((x + s * (.03 - .065), y + n * .03, zf - .05), (x + s * (.03 - .065), y + n * .03, zz), .13, .028, (0, n, 0), 'grey', ends=False) or k.board((x + s * .03, y + n * (.03 - .065), zf - .05), (x + s * .03, y + n * (.03 - .065), zz), .13, .028, (s, 0, 0), 'grey', ends=False) for x, s in ((x0, -1), (x1, 1)) for y, n, zz in ((y0, -1, z0), (y1, 1, z1))]; k.window((x1, y0 + 1.45, zf + 1.15), Y, .7, .5, (2, 1))
    for s in (x0 + .67, x0 + 2.43): k.board((s, y0 - .03, .02), (s, y0 - .03, zf + 2.02), .15, .04, -Y, 'grey')
    k.board((x0 + .5, y0 - .035, zf + 2.05), (x0 + 2.6, y0 - .035, zf + 2.05), .18, .05, -Y, 'grey'); k.box((x0 + .75, y0 + .03, zf), (x0 + 2.35, y0 + .05, zf + 1.95), 'brown', .12, 'zZ')
    k.own('leaf-l', (x0 + .76, y0 - .03, 0)); k.push(move(x0 + .76, y0 - .03, zf + .02)); ledged(k, .79, 1.9, 'brown'); k.__exit__(); k.own('leaf-r', (x0 + 2.34, y0 - .03, 0)); k.push(move(x0 + 2.34, y0 - .03, zf + .02), turn('Z', 32), move(-.79, 0, 0)); ledged(k, .79, 1.9, 'brown'); k.__exit__(); k.body()
    ey = unit(V(0, D, z1 - z0)); S = (D + 2 * ov) / ey[1]; p = V(0, y0 - ov, z0 + sl * ov + .06); n = np.cross(X, ey)
    k.shingles(p + ey * S + X * (x1 + .3), -X, -ey, B + .6, S, .30, .225, bare=.03)
    for i in range(7): k.beam((x0 - .22 + i * (B + .44) / 6, 0, 0) + p - V(0, 0, .09), (x0 - .22 + i * (B + .44) / 6, 0, 0) + p + ey * S - V(0, 0, .09), .07, .11, X, 'brown', seg=1)
    for i in range(6 if k.low else 15): e = S / (6 if k.low else 15); k.board(p + X * (x0 - .3) + ey * (i + .5) * e - n * .012, p + X * (x1 + .3) + ey * (i + .5) * e - n * .012, e - .012, .022, -n, 'brown', tone=.55, sides=False, seg=2)
    for x, d in ((x0 - .31, -1), (x1 + .31, 1)): k.board(p + X * x - n * .075, p + X * x + ey * S - n * .075, .16, .03, X * d, 'grey', back=True)
    k.barrel(1.0, y0 - .42, 0); k.crate(1.62, y0 - .38, 0, .55, .45, .42, -12); k.crate(1.58, y0 - .36, .43, .42, .36, .28, 10, True); k.barrel(x0 - .42, .5, 0, .8, .25, .31); k.sack(1.0, y0 - .42, .87, .5, .36, .18, 20)
    with k.push(move(x0 - .15, -.75, .55), turn('Y', 8)): k.wheel(.54, (0, 0, 0), (-1, 0, 0), 12, .05, .09, tone=(.78, .72, .68))
    k.pole((.45, y0 - .22, 0), (.50, y0 - .05, 1.5), .017, .015, seg=6, rings=2); k.strap([(.45, y0 - .24, .30), (.449, y0 - .26, .15), (.449, y0 - .25, .0)], .2, (0, -1, .1), .005)
    return dict(door=dict(x=x0 + 1.55, z=-y0, height=zf))


def gate(k):
    w, h = 2.55, 4.1
    for s in (-1, 1):
        k.pole((s * w, 0, -.35), (s * (w - .05), 0, h + k.u(.05, .25)), .15, .115, seg=12, rings=8, knob=.09, bend=.01); [k.stone((s * w + math.cos(a) * .27, math.sin(a) * .25, .05), (k.u(.2, .34), k.u(.18, .28), k.u(.16, .26)), .14, .4, [(2, -1)], rot=k.u(0, 90)) for a in np.linspace(0, 5.2, 6) + k.u(0, 1)]
        k.pole((s * (w - .08), 0, h - 1.05), (s * (w - .92), 0, h - .30), .06, .055, seg=8, rings=2)
        for z in (h - .30, h - .12): k.tube([(s * (w - .05) + .15 * math.cos(a), .135 * math.sin(a), z + .03 * math.sin(a * 2)) for a in np.linspace(0, 6.283, 13)], .016, 5, 'rope', .8, False)
        k.pole((s * (w + .05), .02, .0), (s * (w + .95), .05, 1.2), .07, .06, seg=8, rings=3) if 0 else None
    k.pole((-w - .75, -.03, h - .22), (w + .75, .02, h - .16), .135, .115, seg=12, rings=12, knob=.08, bend=.008)
    k.pole((-w + .1, .0, h - .98), (w - .1, 0, h - .96), .055, .05, seg=8, rings=6) if 0 else None
    bz = h - .78; n = 2        # the board hangs on chains, left blank for the name of the ranch
    for i in range(n): k.board((-1.45, -.02, bz + (i - .5) * .265), (1.45, -.02, bz + (i - .5) * .265), .262, .045, -Y, 'brown', strip=i, back=True, bow=.014, rag=.02, nails=False, tone=(1, .95, .88), bev=.01)
    for s in (-1, 1): k.board((s * 1.18, -.05, bz - .27), (s * 1.18, -.05, bz + .27), .09, .025, -Y, 'grey', seg=1); k.board((s * 1.18, .02, bz - .25), (s * 1.18, .02, bz + .27), .09, .025, Y, 'grey', seg=1, nails=False); [k.tube([(s * 1.18 + (.022 * math.cos(a) if j % 2 else 0), -.01 + (0 if j % 2 else .022 * math.cos(a)), bz + .29 + j * .052 + .034 * math.sin(a)) for a in np.linspace(0, 6.283, 8)], .006, 4, caps=False) for j in range(5)]
    # a longhorn skull over the beam
    with k.push(move(0, -.13, h + .02), turn('X', -12)):
        P = []; an = np.linspace(0, 2 * np.pi, 7 if k.low else 13); prof = [(.05, .012, -.36), (.055, .03, -.33), (.062, .045, -.20), (.10, .06, -.08), (.125, .07, .0), (.10, .06, .07), (.02, .02, .09)]
        for rx, ry, z in prof: P.append([(rx * math.cos(a), -ry * (1 + .25 * math.cos(a * 2)) * math.sin(a), z) for a in an])
        p = k.patch('glow'); k.grid(P, [[(p[0] + (p[2] - p[0]) * i / 12, p[1] + (p[3] - p[1]) * j / 7) for i in range(len(an))] for j in range(7)], (.80, .72, .58), ('from', (0, 0, -.1)))
        for s in (-1, 1): k.stone((s * .072, -.060, -.045), (.05, .03, .055), .1, .8, tone=V(.10, .08, .06)); k.stone((s * .020, -.048, -.285), (.018, .02, .07), .1, .8, tone=V(.12, .09, .07)); hp = [(s * x, y, z) for x, y, z in ((.09, 0, .035), (.25, -.01, .05), (.45, -.04, .03), (.62, -.10, .07), (.74, -.13, .19), (.79, -.13, .31))]; f_ = lambda a, n: [np.interp(t, np.linspace(0, 1, 6), a) for t in np.linspace(0, 1, n)]; n_ = 6 if k.low else 14; k.horn(list(zip(*[f_([h[i] for h in hp], n_) for i in range(3)])), f_((.042, .040, .034, .026, .016, .002), n_), 10, tones=[V(1, .95, .85) * t for t in f_((.75, .95, .95, .8, .5, .2), n_)])
    return dict(passage=dict(width=round(2 * w - .35, 2), height=round(h - 1.06, 2)), board=dict(centre=[0, round(bz, 2), .043], width=2.9, height=.53, note='blank: the game can write the name of the ranch on it'))


def windpump(k):
    H = 7.6; r0, r1 = 1.15, .26; lv = (0, 2.0, 3.9, 5.7, H - .25); R = lambda z: r0 + (r1 - r0) * z / H; cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sy in cs: k.beam((sx * r0, sy * r0, -.1), (sx * r1, sy * r1, H), .13, .11, (sx, 0, 0), 'grey', seg=5, bev=.012); k.stone((sx * r0, sy * r0, .03), (.42, .42, .24), .12, .4, [(2, -1)], rot=k.u(0, 40))
    for i, z in enumerate(lv[1:]):
        for j in range(4):
            a, b = cs[j], cs[(j + 1) % 4]; n = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0); r = R(z) + .05; k.board(V(a[0] * r, a[1] * r, z) + n * .03, V(b[0] * r, b[1] * r, z) + n * .03, .12, .03, n, 'grey', back=True, seg=1)
            ra, rb = R(lv[i]) + .05, R(z) + .05; k.board(V(a[0] * ra, a[1] * ra, lv[i] + .1) + n * .02, V(b[0] * rb, b[1] * rb, z - .06) + n * .02, .08, .022, n, 'grey', back=True, seg=1, ends=False); k.board(V(b[0] * ra, b[1] * ra, lv[i] + .1) + n * .045, V(a[0] * rb, a[1] * rb, z - .06) + n * .045, .08, .022, n, 'grey', back=True, seg=1, ends=False)
    for i in range(9): k.board((-.72, -.72 + (i + .5) * .16, H - .05), (.72, -.72 + (i + .5) * .16, H - .05), .15, .035, Z, 'grey', back=True, seg=1, rag=.03) if not (k.low and i % 2) else None
    for i in range(18 if not k.low else 6): z = .5 + i * (H - .7) / (18 if not k.low else 6); r = R(z) + .04; k.board((-.2 * min(1, r), -r - .02, z), (.2 * min(1, r), -r - .02, z), .05, .025, -Y, 'grey', seg=1, nails=False, back=True)
    for s in (-1, 1): k.board((s * .21, -R(.3) - .0, .3), (s * .19, -R(H - .3) - .0, H - .25), .06, .035, (s, 0, 0), 'grey', back=True, seg=3)
    # head, pump rod, pipe
    zc = H + .62; k.lathe([(.05, H - .3), (.05, zc - .1)], 10); k.box((-.10, -.24, zc - .14), (.10, .24, zc + .12), 'iron'); k.lathe([(.035, -.20), (.035, .62)], 8, axis=(0, -1, 0), c=(0, 0, zc)); k.tube([(.0, .05, H), (0, .02, 1.2)], .016, 6, 'pole'); k.lathe([(.06, -.1), (.06, 1.25), (.085, 1.25), (.085, 1.33), (.03, 1.35)], 10, c=(0, .02, 0)); k.tube([(0, .02, 1.05), (.5, .02, 1.05), (1.72, .02, 1.02), (1.86, .02, .96), (1.88, .02, .88)], .035, 8)
    # vane
    k.tube([(0, .2, zc), (0, 1.55, zc + .02)], .022, 6); k.tube([(0, .22, zc + .1), (0, 1.35, zc + .26)], .010, 5); [k.board((-.0, 1.15 + i * .0 + .0, zc - .30 + (i + .5) * .165), (0, 2.25 - abs(i - 1.5) * .10, zc - .30 + (i + .5) * .165), .16, .018, X, 'paint', tone=(.50, .15, .10), back=True, strip=i % 3, seg=1) for i in range(4)]; [k.board((.016, y, zc - .3), (.016, y, zc + .36), .05, .02, X, 'grey', seg=1, back=True) for y in (1.25, 1.95)]
    # wheel: 18 slats set at an angle on two rings
    yw = -.52; k.own('wheel', (0, yw, zc)); N = 18; Rw = 1.28
    for i in range(N):
        a = 2 * math.pi * i / N; d = V(math.cos(a), 0, math.sin(a)); t = V(-math.sin(a), 0, math.cos(a)); q = d * .44; w0, w1 = .13, .30; pt = math.radians(33); sdv = unit(t * math.cos(pt) + Y * math.sin(pt)); n = np.cross(d, sdv); v0, v1 = k.strip('paint', i % 3, 4); u = k.q.random(); c = V(0, yw, zc); tn = V(.66, .64, .58) * k.u(.8, 1.) * ((1, 1, 1) if i % 6 else (.80, .30, .22)); m = 2 if k.low else 4; P = np.array([[c + d * (.44 + (Rw - .44) * s) + sdv * o * (w0 + (w1 - w0) * s) + n * .03 * (1 - 4 * o * o) for o in ((-.5, .5) if k.low else (-.5, 0, .5))] for s in np.linspace(0, 1, m)]); UV = [[(u + (Rw - .44) * s / 4, v0 + (v1 - v0) * (o + .5)) for o in ((-.5, .5) if k.low else (-.5, 0, .5))] for s in np.linspace(0, 1, m)]; k.grid(P, UV, tn, n); k.grid(P - n * .008, UV, tn * .7, -n)
    for r in (.56, 1.10): k.strap([V(r * math.cos(a), yw + .03, zc + r * math.sin(a)) for a in np.linspace(0, 6.2832, N + 1)], .05, [V(math.cos(a), 0, math.sin(a)) for a in np.linspace(0, 6.2832, N + 1)], .008); k.strap([V((r - .004) * math.cos(a), yw + .03, zc + (r - .004) * math.sin(a)) for a in np.linspace(0, 6.2832, N + 1)], .05, [V(-math.cos(a), 0, -math.sin(a)) for a in np.linspace(0, 6.2832, N + 1)], .002, .7)
    for i in range(6): a = 2 * math.pi * (i + .25) / 6; d = V(math.cos(a), 0, math.sin(a)); k.tube([V(0, yw - .05, zc) + d * .04, V(0, yw + .03, zc) + d * 1.10], .014, 6)
    k.lathe([(.085, -.10), (.095, -.06), (.095, .06), (.06, .10), (.001, .11)], 10, axis=(0, -1, 0), c=(0, yw, zc)); k.body()
    # stave tank
    with k.push(move(2.45, .02, 0)):
        n = 12 if k.low else 30; rt, ht = .78, .78
        for i in range(n): a0, a1 = 2 * math.pi * i / n + .004, 2 * math.pi * (i + 1) / n - .004; v0, v1 = k.strip('grey', None, 4); u = k.q.randrange(4) / 4 + .04; z1 = ht + k.u(-.01, .012); tn = k.tone(.7, .95); P = [[(rt * math.cos(a), rt * math.sin(a), z) for a in (a0, a1)] for z in (0, .3, z1)]; k.grid(P, [[(u + z / 4, v0), (u + z / 4, v1)] for z in (0, .3, z1)], tn, ('from', (0, 0, .4))); P = [[((rt - .045) * math.cos(a), (rt - .045) * math.sin(a), z) for a in (a0, a1)] for z in (.3, z1)]; am = (a0 + a1) / 2; k.grid(P, [[(u + z / 4, v0), (u + z / 4, v1)] for z in (.3, z1)], tn * .7, (-math.cos(am), -math.sin(am), 0)); k.grid([[(r * math.cos(a), r * math.sin(a), z1) for a in (a0, a1)] for r in (rt - .045, rt)], [[(u, v0), (u, v1)], [(u + .01, v0), (u + .01, v1)]], tn, Z)
        for z in (.14, .60): k.lathe([(rt + .001, z - .025), (rt + .009, z - .025), (rt + .009, z - .025), (rt + .009, z + .025), (rt + .009, z + .025), (rt + .001, z + .025)], n, 'iron')
        an = np.linspace(0, 2 * np.pi, 25); k.mat = 'Water'; k.cap(np.stack([np.cos(an) * (rt - .04), np.sin(an) * (rt - .04), an * 0 + ht - .12], 1), Z); k.mat = 'Frontier'
    return dict(wheel=dict(origin=[0, round(zc, 2), round(-yw, 2)], radius=Rw, axis='z', note='turns about its own z axis in glb axes'))


def trough(k):
    L, h = 2.3, .52
    for s in (-1, 1):
        for i in range(2): z = .17 + i * .185; k.board((-L / 2, s * (.245 + .035 * i), z + .09), (L / 2, s * (.245 + .035 * i), z + .09), .19, .045, V(0, s, -.19), 'grey', back=True, bow=.014, bev=.008, rag=.012)
    for x in (-L / 2 + .07, L / 2 - .07): [k.board((x, -.25 - .03 * i, .26 + i * .18), (x, .25 + .03 * i, .26 + i * .18), .18, .05, X * np.sign(x), 'grey', back=True, seg=1, nails=False) for i in range(2)]
    k.board((-L / 2 + .05, 0, .19), (L / 2 - .05, 0, .19), .48, .04, Z, 'brown', back=True, tone=.5)
    for x in (-.85, 0, .85):
        for s in (-1, 1): k.beam((x, s * .40, -.06), (x, s * .315, h + .04), .09, .06, (0, s, 0), 'brown', seg=2, nails=False)
        k.beam((x, -.45, .12), (x, .45, .12), .10, .09, Z, 'brown', seg=1, nails=False); k.strap([(x, -.33, h + .035), (x, .33, h + .035)], .05, Z, .012) if x == 0 else None
    k.mat = 'Water'; k.quad((-L / 2 + .09, -.27, h - .10), (L / 2 - .09, -.27, h - .10), (L / 2 - .09, .27, h - .10), (-L / 2 + .09, .27, h - .10), [(0, 0), (1, 0), (1, 1), (0, 1)]); k.mat = 'Frontier'
    for x, y, r in ((-1.2, .5, .22), (1.0, -.52, .16), (.2, .55, .13)): k.stone((x, y, .02), (r * 1.5, r, r), .14, .5, [(2, -1)], rot=k.u(0, 90))
    k.pole((L / 2 + .22, .02, -.3), (L / 2 + .2, 0, 1.12), .07, .06, seg=10, rings=4, tip=.03); k.pole((L / 2 + .24, .07, .78), (-L / 2 - .3, .07, .80), .045, .04, seg=8) if 0 else None; k.tube([(L / 2 + .2 + .068 * math.cos(a), .068 * math.sin(a), .86) for a in np.linspace(0, 6.283, 10)], .009, 5, caps=False)
    with k.push(move(-L / 2 - .32, -.05, 0)): k.lathe([(.115, 0), (.145, .25), (.145, .25), (.135, .25), (.108, .03), (.001, .02)], 14, patch='tin', tone=.75); k.tube([(-.145, 0, .24), (-.16, .06, .16), (-.12, .15, .10), (0, .18, .08), (.12, .15, .10), (.16, .06, .16), (.145, 0, .24)], .005, 4)
    return dict(drink_sides='both long sides (+z and -z)')


def haystack(k):
    hay(k, (0, 0, -.03), 1.75, 2.75, 950); hay(k, (1.35, -.75, -.03), .85, .55, 160); hay(k, (-1.2, -1.1, -.03), .6, .32, 90); k.pole((0, 0, 1.5), (.08, .03, 3.35), .055, .045, seg=9, rings=3, tip=.05)
    for a in (.4, 1.9, 3.5, 5.1): k.rope((0, 0, 2.72), (1.62 * math.cos(a), 1.62 * math.sin(a), .95), -.20, .014, 9); k.stone((1.63 * math.cos(a), 1.63 * math.sin(a), .82), (.18, .18, .24), .1, .5)
    k.pole((-1.55, -.95, 0), (-1.02, -.62, 1.75), .018, .016, seg=7, rings=2)
    return {}


W_ = dict(dust=.55)
MODELS.update({
    'ranch-barn': dict(make=barn, seed=21, title='Ranch barn', text='Weathered barn of upright boards with open doors, hay loft with hoist, stalls and hay; light falls through the gaps.', tags=['barn', 'ranch', 'farm', 'hay loft', 'western', 'building'], deform=(lambda f: lambda P: np.stack([*f(P[:, [1, 0, 2]])[:, [1, 0]].T, f(P[:, [1, 0, 2]])[:, 2]], 1))(sway(.035, (.0, .010), (.14, 6, 3.3, 6.9))), yaw=-32, pitch=14,
        views=dict(front=((-7.5, -16, 1.75), (0, -1, 2.9), 50), side=((15, -11, 1.8), (.5, 0, 2.8), 48), top=((-12, -16, 11), (0, 0, 2.2), 46), close=((-1.2, -8.8, 1.7), (.9, -2, 2.1), 65))),
    'ranch-bunkhouse': dict(make=bunkhouse, seed=31, title='Ranch bunkhouse', text='Small bunkhouse for two hands: board and batten walls, porch, stove pipe, fire wood.', tags=['bunkhouse', 'ranch', 'cabin', 'western', 'building'], deform=sway(.03, (.012, 0), (.07, 2.6, 2.4, 4.)), yaw=-32, pitch=14, views=dict(front=((-3.8, -7, 1.7), (.1, 0, 1.6), 50), side=((5.8, -5.5, 1.7), (.2, 0, 1.7), 50))),
    'ranch-storage': dict(make=storage, seed=41, title='Ranch storage shed', text='Storage shed with a shingled lean-to roof, double door that stands ajar, barrels, crates and a spare wheel.', tags=['shed', 'storage', 'ranch', 'western', 'building'], deform=sway(.03, (-.018, 0)), yaw=-32, pitch=16, views=dict(front=((-3.6, -5.8, 1.7), (.1, 0, 1.2), 48), side=((4.8, -4.5, 2.6), (0, 0, 1.1), 48))),
    'ranch-gate': dict(make=gate, seed=51, title='Ranch entrance gate', text='Entrance of two rough poles with a beam, a blank hanging board for the name and a longhorn skull.', tags=['gate', 'entrance', 'ranch', 'western', 'sign'], yaw=-25, pitch=6, views=dict(front=((-3, -8.5, 1.7), (0, 0, 2.5), 50), close=((.9, -2.6, 2.6), (0, 0, 3.6), 55))),
    'windpump': dict(make=windpump, seed=61, title='Wind pump', text='Wooden wind pump with a turning wheel, vane, ladder and a stave tank.', tags=['windmill', 'wind pump', 'water', 'ranch', 'western'], yaw=-38, pitch=10, views=dict(front=((-6.5, -12.5, 1.7), (.6, 0, 5.0), 54), close=((-1.9, -4.2, 7.6), (.1, 0, 7.9), 50))),
    'water-trough': dict(make=trough, seed=71, size=(2048, 2048, 1024), title='Water trough', text='Plank water trough with water, bucket and tether post.', tags=['trough', 'water', 'ranch', 'western', 'prop'], dust=.7, yaw=-35, pitch=22, views=dict(front=((-1.9, -2.6, 1.6), (.05, 0, .35), 45))),
    'hay-stack': dict(make=haystack, seed=81, size=(2048, 2048, 1024), title='Hay stack', text='Hay stack round a pole, held down with ropes and stones.', tags=['hay', 'stack', 'ranch', 'farm', 'western', 'prop'], dust=.3, yaw=-35, pitch=14, views=dict(front=((-3.4, -5.0, 1.7), (.05, 0, 1.4), 48))),
})
