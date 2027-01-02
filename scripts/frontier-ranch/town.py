"""The cattle town: shops with false fronts, boardwalks and painted signs, church, stable, water tower and cattle market.
Lettering: town_sign.py (our own letters)."""
import math
import numpy as np
from timber import V, Z, move, turn, unit, lump
from buildings import sway, gable_roof, gable, corner_boards, footing, deck, hay, ledged
from town_sign import SIGNS
X, Y = V(1, 0, 0), V(0, 1, 0); KEYS = list(SIGNS)
RED, GREEN, CREAM, WHITE, BLUE, OCHRE, SLATE = V(.58, .225, .165), V(.40, .52, .43), V(1., .90, .70), V(1., .97, .90), V(.34, .45, .56), V(.90, .66, .34), V(.40, .45, .48)


# ---- pieces
def sign(k, key, x, y, z, w, h=None, crop=(0., 1.), frame=None, n=-Y, ex=X, t=.05):
    """painted board; x, y, z is its middle, w wide"""
    c = V(x, y, z); u0, u1 = crop; h = h or w / (8 * (u1 - u0)) * 1.05; i = KEYS.index(key); m = 4; v0, v1 = (i + .012) / 8, (i + .988) / 8; f = c + n * t; k.mat = 'Sign'; xs = np.linspace(-w / 2, w / 2, m + 1); us = u0 + (u1 - u0) * np.linspace(.004, .996, m + 1); bow = .012 * np.sin(np.linspace(0, 3.1, m + 1))
    k.grid([[f + ex * a + Z * s * h / 2 + n * b for a, b in zip(xs, bow)] for s in (-1, 1)], [[(u, v1) for u in us], [(u, v0) for u in us]], .95, n); k.mat = 'Frontier'
    fr = V(.8, .7, .55) if frame is None else V(frame)
    for s in (-1, 1): k.board(f + ex * (-w / 2 - .05) + Z * s * (h / 2 + .03), f + ex * (w / 2 + .05) + Z * s * (h / 2 + .03), .08, .06, n, 'paint', tone=fr * k.u(.88, 1), back=True, seg=2, nails=False); k.board(f + ex * s * (w / 2 + .03) - Z * h / 2, f + ex * s * (w / 2 + .03) + Z * h / 2, .08, .06, n, 'paint', tone=fr * k.u(.88, 1), back=True, seg=1, nails=False)
    for s in (-.5, .5): k.board(f + Z * s * h / 2 - ex * w / 2 - n * .02, f + Z * s * h / 2 + ex * w / 2 - n * .02, h / 2, .02, -n, 'brown', seg=1, sides=False, ends=False, tone=.6)


def cornice(k, xa, xb, y, z, tone, proj=.30, step=.72, fr=.30):
    """moulded top of a false front, on brackets; z is the underside of the cover board"""
    t = lambda: tone * k.u(.88, 1.); k.board((xa, y - .03, z - fr / 2), (xb, y - .03, z - fr / 2), fr, .03, -Y, 'paint', tone=t(), ends=False); k.board((xa - .04, y - .05, z - fr), (xb + .04, y - .05, z - fr), .06, .07, -Y, 'paint', tone=t(), nails=False)
    k.board((xa - proj * .8, y - proj / 2 + .05, z + .02), (xb + proj * .8, y - proj / 2 + .05, z + .02), proj + .12, .04, Z, 'grey', back=True, bow=.008, tone=k.tone(.7, .9)); k.board((xa - proj * .7, y - proj + .02, z - .06), (xb + proj * .7, y - proj + .02, z - .06), .13, .035, V(0, -1, -.25), 'paint', tone=t())
    for s, x in ((-1, xa), (1, xb)): k.board((x + s * proj * .7, y - proj + .02, z - .06), (x + s * proj * .7, y + .08, z - .06), .13, .03, X * s, 'paint', tone=t(), seg=1, nails=False)
    m = max(2, round((xb - xa) / step)); m = max(2, m // 2) if k.low else m
    for i in range(m + 1):
        x = xa + .06 + (xb - xa - .12) * i / m; k.beam((x, y - .05 - proj * .36, z - .01), (x, y - .05 - proj * .36, z - .12), .10, proj * .72, X, 'paint', tone=t(), seg=1, nails=False, back=True); k.beam((x, y - .10, z - .12), (x, y - .10, z - fr - .06), .10, .12, X, 'paint', tone=t(), seg=1, nails=False, back=True) if not k.low else None


def sq_post(k, x, y, z0, z1, tone, w=.13, arms=(-1, 1), arm=.42):
    t = tone * k.u(.88, 1.); kind = 'paint' if tone is not None else 'grey'; k.beam((x, y, z0), (x + k.u(-.01, .01), y, z1), w, w, -Y, kind, tone=t, bev=.016, bow=.004)
    if not k.low:
        for z in (z0 + .22, z1 - .34): k.board((x - w * .68, y, z), (x + w * .68, y, z), .05, w + .05, -Y, kind, tone=t * .95, back=True, seg=1, nails=False)
    for s in arms: k.beam((x + s * .03, y, z1 - arm), (x + s * arm, y, z1 - .02), .07, .07, -Y, kind, tone=t, seg=1, nails=False, bev=.01)


def lean(k, xa, xb, yo, yw, zo, zw, cover='shingle', step=.62, sides=True, tone=None, soffit=True):
    """roof over the boardwalk, from the outer edge yo, zo up to the wall"""
    p0, p1 = V(0, yo, zo), V(0, yw, zw); ey = unit(p1 - p0); S = np.linalg.norm(p1 - p0); n = np.cross(X, ey); W = xb - xa
    if cover == 'shingle': k.shingles(p0 + X * xa + n * .05, X, ey, W, S, .29, .23, bare=0)
    if cover == 'plank':
        m = round(W / .22) if not k.low else round(W / .6); e = W / m
        for i in range(m): k.board(p0 + X * (xa + (i + .5) * e) + n * (.045 + .018 * (i % 2)) - ey * k.u(0, .04), p0 + X * (xa + (i + .5) * e) + ey * S + n * (.045 + .018 * (i % 2)), e + .012, .022, n, 'grey', rag=.02, seg=2)
    m = max(1, round(S / .24)) if not k.low else 1; e = S / m
    for i in range(m): k.board(p0 + X * xa + ey * (i + .5) * e + n * .030, p0 + X * xb + ey * (i + .5) * e + n * .030, e - .01, .02, -n, 'brown', tone=k.tone(.6, .8), sides=False, seg=2 if k.low else 6, bow=.002)
    if not k.low: [k.board(V(x, 0, 0) + p0 - n * .04 + ey * .03, V(x, 0, 0) + p1 - n * .04, .11, .05, X, 'grey', back=True, seg=1, nails=False, tone=k.tone(.65, .9)) for x in np.linspace(xa + .1, xb - .1, max(2, round(W / step) + 1))]
    for a, d in ((xa, -1), (xb, 1)): k.board(p0 + X * a - ey * .01, p0 + X * a + ey * S, .14, .03, X * d, 'paint' if tone is not None else 'grey', back=True, tone=tone, seg=1)


def rail(k, xa, xb, y, z, h=.95, tone=WHITE, along='x', step=.15):
    """balustrade with square balusters"""
    P = (lambda s, zz: (s, y, zz)) if along == 'x' else (lambda s, zz: (y, s, zz)); n = -Y if along == 'x' else X; t = lambda: tone * k.u(.86, 1.)
    k.board(P(xa, z + h), P(xb, z + h), .10, .05, Z, 'paint', tone=t(), back=True); k.board(P(xa, z + h - .07), P(xb, z + h - .07), .06, .04, n, 'paint', tone=t(), back=True, nails=False); k.board(P(xa, z + .10), P(xb, z + .10), .07, .045, n, 'paint', tone=t(), back=True, nails=False); m = max(1, round((xb - xa) / (step * (3 if k.low else 1))))
    for i in range(m): s = xa + (xb - xa) * (i + .5) / m; k.board(P(s, z + .12), P(s, z + h - .08), .042, .03, n, 'paint', tone=t(), back=True, seg=1, ends=False, nails=False, rag=0)


def niche(k, xa, xb, y, z0, z1, depth, tone=.5, floor='brown'):
    """dark room behind an open door"""
    a, b, c, d = k.patch('soot'); uv = [(a, d), (c, d), (c, b), (a, b)]; y1 = y + depth
    for i in range(round(depth / .2) if not k.low else 2): e = depth / (round(depth / .2) if not k.low else 2); k.board((xa, y + (i + .5) * e, z0 - .01), (xb, y + (i + .5) * e, z0 - .01), e - .008, .03, Z, floor, tone=tone, seg=1, sides=False, ends=False)
    k.quad((xa, y1, z0), (xb, y1, z0), (xb, y1, z1), (xa, y1, z1), uv, tone); k.quad((xa, y, z0), (xa, y1, z0), (xa, y1, z1), (xa, y, z1), uv, tone); k.quad((xb, y1, z0), (xb, y, z0), (xb, y, z1), (xb, y1, z1), uv, tone); k.quad((xa, y1, z1), (xb, y1, z1), (xb, y, z1), (xa, y, z1), uv, tone)


def body(k, B, y0, y1, zf, zw, zr, tone=None, side=(), rear=(), kind='paint', front=False, cover=.34, trim=None, over=.32, curtain='curtain', gover=.30, upright=False):
    """side walls, back and roof (ridge along y). side, rear: windows (place along the wall, height, width, height of the pane)"""
    x0, x1 = -B / 2, B / 2; D = y1 - y0; hw = zw - zf; T = (lambda: tone * k.u(.84, 1.)) if tone is not None else None; st = dict(style='upright' if upright else 'lap', kind=kind, tone=T, w=.22 if not upright else .24); hs = [(s - w / 2, s + w / 2, z, z + h) for s, z, w, h in side]; g = gable(hw, zr - zf, 0, B)
    k.wall((x1, y0, zf), Y, D, hw, hs, **st); k.wall((x0, y1, zf), -Y, D, hw, [(D - b, D - a, c, d) for a, b, c, d in hs], **st); k.wall((x1, y1, zf), -X, B, 0, [(s - w / 2, s + w / 2, z, z + h) for s, z, w, h in rear], top=g, **st)
    for s, z, w, h in side: k.window((x1, y0 + s, zf + z), Y, w, h, (2, 2), 'paint' if trim is not None else 'grey', curtain, tone=trim); k.window((x0, y0 + s, zf + z), -Y, w, h, (2, 2), 'paint' if trim is not None else 'grey', curtain, tone=trim)
    for s, z, w, h in rear: k.window((x1 - s, y1, zf + z), -X, w, h, (2, 2), 'paint' if trim is not None else 'grey', None, tone=trim)
    with k.push(turn('Z', 90)): gable_roof(k, y0 + (gover + .02 if not front else 0), y1, x0, x1, zw, zr, over, gover, exposure=cover, width=.27, tails=.8)
    corner_boards(k, x0, x1, y0 + .02, y1, zf - .02, zw, 'paint' if trim is not None else 'grey', trim)
    for x, n in ((x0, -1), (x1, 1)): k.beam((x, y0, zf - .09), (x, y1, zf - .09), .19, .2, (n, 0, 0), 'brown', back=False, ends=False)
    k.beam((x0, y1, zf - .09), (x1, y1, zf - .09), .19, .2, Y, 'brown', back=False, ends=False)
    for y in np.linspace(y0 + .5, y1 - .1, 5): [k.stone((x, y, .03), (.36, .5, zf), .12, .4, [(2, -1)], rot=k.u(-15, 15)) for x in (x0 + .05, x1 - .05)]
    k.box((x0 + .3, y0 + .1, 0), (x1 - .3, y1 - .3, zf), 'iron', .05, 'zZ')


def front(k, B, y0, zf, zt, holes, tone, style='lap', w=.19, kind='paint', top=None, trim=WHITE, post=.16, zroof=99.):
    """false front: stands higher than the roof behind it; seen from the back too"""
    x0 = -B / 2 - .08; W = B + .16; T = lambda: tone * k.u(.85, 1.); L = [(h[0] - x0, h[1] - x0, h[2], h[3]) for h in holes]; k.wall((x0, y0, zf), X, W, zt - zf, L, style=style, kind=kind, tone=T, w=w, top=(lambda s: top(s + x0) - zf) if top else None, back=not k.low)
    zc = zt if not top else top(x0 + .1)
    if k.low:       # back of the front in a few sheets
        xs = np.linspace(x0, -x0, 41); hs = [(top(x) if top else zt) for x in (xs[1:] + xs[:-1]) / 2]; i = 0; v0, v1 = k.strip('brown', 0)
        for j in range(1, 41):
            if j == 40 or hs[j] != hs[i]: a, b, h = xs[i], xs[j], hs[i]; k.quad((b, y0 + .05, zf), (a, y0 + .05, zf), (a, y0 + .05, h), (b, y0 + .05, h), [(0, v1), ((b - a) / 4, v1), ((b - a) / 4, v0), (0, v0)], .7); i = j
    for s in (-1, 1): k.board((s * (W / 2 - post / 2), y0 - .035, zf), (s * (W / 2 - post / 2), y0 - .035, zc), post, .035, -Y, 'paint', tone=trim * k.u(.9, 1), ends=False); k.board((s * (W / 2 + .012), y0 - .02 + .05, zf), (s * (W / 2 + .012), y0 + .03, zc), .15, .03, X * s, 'paint', tone=trim * k.u(.9, 1), ends=False)
    for x in np.linspace(x0 + .6, -x0 - .6, 4): k.beam((x, y0 + .18, zc - 1.9), (x, y0 + .18, zc - .1), .09, .09, Y, 'grey', back=False, seg=2) if not k.low else None; k.beam((x, y0 + .22, zc - .35), (x, y0 + 1.5, zc - 1.7), .08, .08, Z, 'grey', seg=1, nails=False) if not k.low else None


def hitch(k, xa, xb, y):
    for x in (xa, (xa + xb) / 2, xb): k.pole((x, y, -.3), (x + k.u(-.02, .02), y, 1.02), .065, .055, seg=9, rings=3, tip=.03)
    k.pole((xa - .18, y - .02, .90), (xb + .18, y - .02, .93), .048, .042, seg=8, rings=6); k.tube([(xa + .6 + .055 * math.cos(a), y - .02 + .055 * math.sin(a), .91 + .02 * math.sin(a)) for a in np.linspace(0, 6.283, 8)], .010, 4, 'rope', .8, False); k.rope((xa + .6, y - .08, .90), (xa + .62, y - .09, .42), 0, .010, 4)


def walk(k, xa, xb, ya, yb, z):
    deck(k, xa, xb, ya, yb, z, w=.19); [k.stone((x, ya + .14, .04), (.42, .30, z * 1.3), .12, .4, [(2, -1)], rot=k.u(-15, 15)) for x in np.linspace(xa + .3, xb - .3, max(3, round((xb - xa) / 2.4)))]; k.box((xa + .2, ya + .3, 0), (xb - .2, ya + .32, z - .15), 'iron', .05, 'zZxXY')


# ---- houses
def saloon(k):
    B, y0, y1, zf, zt = 8.6, -4.4, 6.5, .34, 7.1; tr = V(.96, .86, .68); up = [(-2.7, 1.0), (0., 1.0), (2.7, 1.0)]; uz = 4.35
    body(k, B, y0, y1, zf, 5.0, 6.6, RED * 1.02, cover=.38, side=[(2.2, .95, .9, 1.4), (5.3, .95, .9, 1.4), (8.4, .95, .9, 1.4)], rear=[(2.2, 3.1, .8, 1.1), (6.4, 3.1, .8, 1.1)], trim=tr, kind='paint')
    gl = [(-2.75, 1.85, 1.75), (2.75, 1.85, 1.75)]; front(k, B, y0, zf, zt, [(-.85, .85, zf - zf, 2.35)] + [(x - w / 2, x + w / 2, .72, .72 + h) for x, w, h in gl] + [(x - w / 2, x + w / 2, uz - zf, uz - zf + 1.35) for x, w in up], RED, trim=tr)
    for x, w, h in gl: k.window((x, y0, zf + .72), X, w, h, (3, 2), 'paint', 'curtain', tone=tr, head=1); [k.board((x - w / 2 + (i + .5) * w / 3, y0 - .03, zf + .12), (x - w / 2 + (i + .5) * w / 3, y0 - .03, zf + .52), w / 3 - .08, .03, -Y, 'paint', tone=V(.30, .36, .30) * k.u(.9, 1), seg=1, nails=False) for i in range(3)]
    for x, w in up: k.window((x, y0, uz), X, w, 1.35, (2, 2), 'paint', 'curtain', tone=tr, head=1)
    cornice(k, -B / 2 - .08, B / 2 + .08, y0, zt, tr, .36); sign(k, 'saloon', 0, y0 - .03, 6.32, 5.6, .78, frame=tr)
    niche(k, -.85, .85, y0 + .03, zf, zf + 2.35, 2.6, .35)
    for s in (-1, 1): k.board((s * .92, y0 - .035, zf), (s * .92, y0 - .035, zf + 2.38), .15, .045, -Y, 'paint', tone=tr); k.board((s * .845, y0 + .05, zf), (s * .845, y0 + .05, zf + 2.35), .18, .03, X * -s, 'paint', tone=tr * .8, seg=1, ends=False)
    k.board((-1.05, y0 - .04, zf + 2.44), (1.05, y0 - .04, zf + 2.44), .17, .05, -Y, 'paint', tone=tr)
    for nm, s in (('leaf-l', -1), ('leaf-r', 1)):       # swing doors
        k.own(nm, (s * .82, y0 + .02, zf))
        with k.push(move(s * .82, y0 + .02, zf), turn('Z', s * 14), np.diag([1., 1, 1, 1])):
            c = lambda: V(.60, .40, .24) * k.u(.85, 1); w = .79
            for x in (.045, w - .05): k.board((-s * x, 0, .48), (-s * x, 0, 1.62 - (.10 if x > .1 else 0)), .09, .032, -Y, 'brown', back=True, seg=1, nails=False)
            for z in (.53, 1.02, 1.50): k.board((-s * .09, 0, z), (-s * (w - .09), 0, z + (0 if z < 1.4 else .02)), .10, .030, -Y, 'brown', back=True, seg=1, nails=False)
            if not k.low: [k.board((-s * .09, 0, z), (-s * (w - .09), 0, z), .055, .012, V(0, -1, .8), 'brown', back=True, seg=1, nails=False) for z in list(np.linspace(.62, .93, 7)) + list(np.linspace(1.11, 1.42, 7))]
            else: k.board((-s * .09, 0, .98), (-s * (w - .09), 0, .98), .9, .01, -Y, 'brown', back=True, seg=1, tone=.6, nails=False)
        k.body()
    yo = y0 - 2.45; walk(k, -B / 2 - .1, B / 2 + .1, yo, y0 - .03, zf); k.steps(0, yo + .02, zf, 2.2, 1); lean(k, -B / 2 - .2, B / 2 + .2, yo - .25, y0 - .02, 3.05, 3.62, 'shingle', tone=tr); [sq_post(k, x, yo + .15, zf, 3.0, tr, arms=[a for a in (-1, 1) if abs(x + a * .4) < B / 2]) for x in (-4.15, -1.5, 1.5, 4.15)]; k.beam((-B / 2 - .1, yo + .15, 3.03), (B / 2 + .1, yo + .15, 3.03), .13, .13, -Y, 'paint', tone=tr * .95)
    hitch(k, -3.9, -1.6, yo - .75); k.barrel(-1.35, y0 - .42, zf); k.barrel(3.95, y0 - .42, zf, .8, .25, .30); k.bench(2.75, y0 - .40, zf, 1.5, 0, True); k.bench(-2.9, y0 - .36, zf, 1.3); [k.lantern(s * 1.25, y0 - .16, zf + 1.85) for s in (-1, 1)]; k.crate(B / 2 + .6, y0 + 1.5, 0, .6, .45, .4, 84); k.crate(B / 2 + .58, y0 + 2.1, 0, .55, .45, .4, 95); k.crate(B / 2 + .6, y0 + 1.75, .41, .5, .4, .3, 80, True); k.barrel(B / 2 + .55, y0 + 3., 0)
    return dict(door=dict(x=0, z=-y0, height=zf, width=1.7), leaves='leaf-l and leaf-r swing about y; rotation 0 is a little ajar')


def store(k):
    B, y0, y1, zf, zt = 7.8, -3.6, 6.0, .34, 5.5; tr = CREAM; body(k, B, y0, y1, zf, 3.5, 5.0, GREEN, side=[(3.0, 1.0, .9, 1.2), (6.6, 1.0, .9, 1.2)], rear=[(2.0, 1.0, .8, 1.1)], trim=tr); gl = [(-2.3, 2.0, 1.75), (2.3, 2.0, 1.75)]
    stepf = lambda x: zt if abs(x) < 2.7 else zt - .75
    front(k, B, y0, zf, zt, [(-.55, .55, 0, 2.3)] + [(x - w / 2, x + w / 2, .65, .65 + h) for x, w, h in gl], GREEN, trim=tr, top=stepf); cornice(k, -2.78, 2.78, y0, zt, tr, .28); [cornice(k, *sorted((s * 2.86, s * (B / 2 + .06))), y0, zt - .75, tr, .20, .5, .2) for s in (-1, 1)]
    for s in (-1, 1): k.board((s * 2.70, y0 - .035, zt - .78), (s * 2.70, y0 - .035, zt - .02), .15, .035, -Y, 'paint', tone=tr); k.board((s * 2.76, y0 + .03, zt - .78), (s * 2.76, y0 + .03, zt - .02), .14, .03, X * s, 'paint', tone=tr, seg=1)
    for x, w, h in gl: k.window((x, y0, zf + .65), X, w, h, (4, 2), 'paint', None, tone=tr, head=1)
    for i, (x, hh) in enumerate(((-3.0, .3), (-2.6, .45), (-2.1, .25), (-1.7, .38), (1.6, .42), (2.1, .28), (2.6, .36), (3.0, .5))): k.lathe([(.001, hh * .999), (.08, hh), (.085, hh * .5), (.07, 0)][::-1], 9, patch=('tin', 'sack', 'gingham', 'wool')[i % 4], c=(x, y0 + .045, zf + .70), tone=.75) if not k.low else None
    k.door((0, y0, zf), X, 1.1, 2.3, 'paint', 'paint', V(.62, .24, .16), tr, glass=.48); sign(k, 'store', 0, y0 - .03, 4.62, 5.2, .74, frame=tr)
    yo = y0 - 2.3; walk(k, -B / 2 - .1, B / 2 + .1, yo, y0 - .03, zf); k.steps(0, yo + .02, zf, 1.9, 1)
    xs = np.linspace(-B / 2 + .05, B / 2 - .05, 9 if k.low else 33); ts = np.linspace(0, 1, 3 if k.low else 7); xp = (-3.8, -1.25, 1.25, 3.8); sg = lambda x: min(abs(x - p) for p in xp); P = np.array([[(x, yo - .05 + (y0 - .05 - yo) * t, 2.62 + .78 * t - .10 * math.sin(math.pi * t) - .07 * min(1, sg(x) / 1.2) * (1 - t)) for x in xs] for t in ts]); k.canvas(P, V(1., .97, .90), Z + -Y * .3, turn_=True)        # awning of canvas with a scalloped edge
    Q = np.array([[(x, yo - .055, P[0][i][2] - v * (.20 + .07 * abs(math.sin(x * math.pi / .42)))) for i, x in enumerate(xs)] for v in (0, 1)]); k.canvas(Q, V(.84, .50, .42), -Y, turn_=True); [k.pole((x, yo + .10, zf), (x, yo + .02, 2.60), .045, .04, seg=9, rings=4, band='pole', tone=(1, .95, .88)) for x in xp]; k.pole((-B / 2, yo - .03, 2.60), (B / 2, yo - .03, 2.60), .035, .033, seg=8, rings=10)
    sign(k, 'goods', 0, yo + .03, 2.43, 2.3, .26, frame=tr, t=.03); [k.rope((s * .9, yo + .0, 2.55), (s * .9, yo + .0, 2.62), 0, .008, 2) for s in (-1, 1)]
    k.barrel(-3.5, y0 - .42, zf); k.barrel(-2.85, y0 - .42, zf, .8, .25, .31); k.sack(-2.15, y0 - .36, zf, .62, .42, .32, 0, True); k.sack(-1.68, y0 - .40, zf, .58, .42, .32, 40, True); k.sack(-1.95, y0 - .82, zf, .7, .42, .24, 8); k.crate(1.5, y0 - .38, zf, .6, .45, .42, 4); k.crate(2.15, y0 - .36, zf, .55, .45, .36, -5, True); k.crate(1.55, y0 - .36, zf + .44, .5, .38, .3, -8); k.crate(3.35, y0 - .40, zf, .6, .5, .5, 2); k.bedroll(3.35, y0 - .40, zf + .53, .6, .11, 5, 'wool'); k.bedroll(3.35, y0 - .22, zf + .53, .6, .10, -4, 'wool2')
    for i, x in enumerate((2.72, 2.80, 2.88)): k.pole((x, y0 - .30, zf), (x + .03, y0 - .06, zf + 1.45), .016, .014, seg=6, rings=1)
    with k.push(move(-3.55, y0 - .09, zf + 1.35)): k.wheel(.36, (0, 0, 0), (0, -1, 0), 10, .04, .06, tone=(.85, .78, .7)) if 0 else None; k.lathe([(.001, 0), (.15, 0), (.19, .09), (.19, .09), (.18, .09), (.14, .01), (.001, .01)], 14, patch='tin', axis=(0, -1, 0))
    return dict(door=dict(x=0, z=-y0, height=zf))


def hotel(k):
    B, y0, y1, zf, zt = 11., -3.5, 6.0, .36, 8.3; z2 = 3.72; tr = BLUE; w0 = WHITE; sw = [(1.8, .9), (4.7, .9), (7.6, .9)]
    body(k, B, y0, y1, zf, 6.6, 8.0, w0, side=[(s, z, w, 1.4) for s, w in sw for z in (.95, 4.15)], rear=[(s, z, .9, 1.3) for s in (2.2, 5.5, 8.8) for z in (1.0, 4.2)], trim=tr, cover=.46)
    lo = [(-4.1, 1.15), (-2.1, 1.15), (2.1, 1.15), (4.1, 1.15)]; hi = [(-4.3, 1.), (-2.3, 1.), (2.3, 1.), (4.3, 1.)]; front(k, B, y0, zf, zt, [(-.8, .8, 0, 2.5), (-.5, .5, z2 - zf + .02, z2 - zf + 2.2)] + [(x - w / 2, x + w / 2, .8, 2.4) for x, w in lo] + [(x - w / 2, x + w / 2, z2 - zf + .75, z2 - zf + 2.2) for x, w in hi], w0, trim=tr)
    for x, w in lo: k.window((x, y0, zf + .8), X, w, 1.6, (2, 2), 'paint', 'curtain', tone=tr, head=1)
    for x, w in hi: k.window((x, y0, z2 + .75), X, w, 1.45, (2, 2), 'paint', 'curtain', tone=tr, head=1, shutters=V(.30, .40, .50))
    for s in (-1, 1): k.door((s * .40, y0, zf), X, .76, 2.5, 'paint', 'paint', V(.34, .20, .13) * 1.3, tr, glass=.5, frame=.07)
    k.door((0, y0, z2 + .02), X, 1., 2.18, 'paint', 'paint', V(.34, .20, .13) * 1.3, tr, glass=.5); cornice(k, -B / 2 - .08, B / 2 + .08, y0, zt, tr, .42, .8, .36); sign(k, 'hotel', 0, y0 - .03, 7.18, 4.4, 1.0, (.2, .8), frame=tr)
    yo = y0 - 2.5; walk(k, -B / 2 - .1, B / 2 + .1, yo, y0 - .03, zf); k.steps(0, yo + .02, zf, 2.6, 1); xs = (-5.35, -3.2, -1.3, 1.3, 3.2, 5.35)
    for x in xs: sq_post(k, x, yo + .15, zf, z2 - .30, w0, .15, [a for a in (-1, 1) if abs(x + a * .4) < B / 2]); k.beam((x, yo + .15, z2), (x, yo + .15, z2 + 1.08), .12, .12, -Y, 'paint', tone=w0 * .95, seg=1); k.lathe([(.05, 0), (.075, .03), (.06, .10), (.001, .13)], 8, 'paint', c=(x, yo + .15, z2 + 1.08), tone=tr)
    deck(k, -B / 2 - .1, B / 2 + .1, yo, y0 - .03, z2, w=.21, edge=False); k.beam((-B / 2 - .1, yo + .15, z2 - .17), (B / 2 + .1, yo + .15, z2 - .17), .24, .14, -Y, 'paint', tone=w0 * .95); k.board((-B / 2 - .14, yo - .01, z2 - .10), (B / 2 + .14, yo - .01, z2 - .10), .18, .03, -Y, 'paint', tone=tr); [k.board((s * (B / 2 + .11), yo, z2 - .10), (s * (B / 2 + .11), y0, z2 - .10), .18, .03, X * s, 'paint', tone=tr) for s in (-1, 1)]
    for i in range(18 if not k.low else 2): x = -B / 2 + B * (i + .5) / (18 if not k.low else 2); k.board((x, yo + .1, z2 - .13), (x, y0, z2 - .13), .16, .05, X, 'brown', back=True, seg=1, tone=.75, nails=False)
    k.board((-B / 2, (yo + y0) / 2, z2 - .05), (B / 2, (yo + y0) / 2, z2 - .05), 2.4, .01, -Z, 'brown', seg=6, sides=False, ends=False, tone=.45, nails=False)
    for a, b in zip(xs[:-1], xs[1:]): rail(k, a + .07, b - .07, yo + .15, z2, .95, w0, step=.21)
    for s in (-1, 1): rail(k, yo + .22, y0 - .05, s * (B / 2 - .1), z2, .95, w0, 'y', .21)
    sign(k, 'rooms', 0, yo - .03, z2 - .14, 3.9, .36, frame=w0, t=.04)
    for x in (-3.1, 3.1): k.bench(x, y0 - .42, zf, 1.5, 0, True)
    for s in (-1, 1): k.lantern(s * 1.12, y0 - .16, zf + 1.95); k.barrel(s * 5.05, y0 - .42, zf, .78, .22, .27)
    k.crate(-.2 - 1.1, y0 - .40, zf, .62, .36, .34, 10, kind='brown'); hitch(k, 2.2, 4.8, yo - .8); k.stones((1.9, 1.5, 7.0), (2.5, 2.1, 8.9), .2, .3, .16); k.stones((-2.5, 3.2, 7.0), (-1.9, 3.8, 8.9), .2, .3, .16)
    return dict(door=dict(x=0, z=-y0, height=zf, width=1.6), balcony=dict(floor=z2))


def stable(k):
    B, y0, y1, zf = 8.4, -5.9, 6.1, .10; zw, zr = 3.7, 6.5; hw = zw - zf; D = y1 - y0; tt = lambda: k.tone(.62, 1., .07); g = gable(zw, zr, 0, B); up = dict(style='upright', w=.24, gap=.012); x0, x1 = -B / 2, B / 2
    zt = lambda x: 7.15 if abs(x) < 1.9 else (5.9 if abs(x) < 3.3 else 4.9)
    front(k, B, y0, zf, 7.15, [(-1.55, 1.55, -.1, 3.05), (-.7, .7, 3.75, 5.05)], RED, 'upright', .25, trim=CREAM, top=zt)
    for a, b, z in ((-1.95, 1.95, 7.15), (-3.35, -1.95, 5.9), (1.95, 3.35, 5.9), (-B / 2 - .1, -3.35, 4.9), (3.35, B / 2 + .1, 4.9)): k.board((a - .06, y0 - .06, z + .02), (b + .06, y0 - .06, z + .02), .26, .04, Z, 'grey', back=True); k.board((a, y0 - .045, z - .09), (b, y0 - .045, z - .09), .18, .04, -Y, 'paint', tone=CREAM * k.u(.9, 1))
    for s in (-1, 1):
        for x, a, b in ((1.95, 5.9, 7.1), (3.35, 4.9, 5.85)): k.board((s * (x + .0), y0 - .02, a), (s * (x + .0), y0 - .02, b), .14, .06, X * s, 'paint', tone=CREAM, seg=1); k.board((s * (x - .08), y0 - .04, a), (s * (x - .08), y0 - .04, b), .15, .03, -Y, 'paint', tone=CREAM, seg=1)
    k.wall((x1, y0, zf), Y, D, hw, [(6.5, 7.3, 1.3, 1.9), (9.3, 10.1, 1.3, 1.9)], tone=tt, **up); k.wall((x0, y1, zf), -Y, D, hw, [(3.0, 3.8, 1.3, 1.9), (7.0, 7.8, 1.3, 1.9)], tone=tt, **up); k.wall((x1, y1, zf), -X, B, 0, [], top=lambda s: g(s) - zf, tone=tt, **up)
    for y in (y0 + 6.9, y0 + 9.7): k.window((x1, y, zf + 1.3), Y, .8, .6, (2, 1))
    for y in (y1 - 3.4, y1 - 7.4): k.window((x0, y, zf + 1.3), -Y, .8, .6, (2, 1))
    corner_boards(k, x0, x1, y0 + .05, y1, zf, zw, w=.15)
    with k.push(turn('Z', 90)): gable_roof(k, y0 + .32, y1, x0, x1, zw, zr, .4, .3, exposure=.36, width=.28, tails=.9, bare=.02)
    niche(k, -1.55, 1.55, y0 + .03, .03, 3.1, 7., .32, 'grey'); hay(k, (-.75, y0 + 4.6, 0), .9, .75, 90); [k.board((s * 1.5, y0 + 2. + i * 1.7, 0), (s * 1.5, y0 + 2. + i * 1.7, 3.), .16, .16, -Y, 'brown', seg=1) for s in (-1, 1) for i in range(3)]; [k.board((s * 1.50, y0 + .4, z), (s * 1.50, y0 + 6.8, z), .2, .04, X * -s, 'brown', tone=.8) for s in (-1, 1) for z in (.5, .8, 1.1, 1.4)]
    for s in (-1, 1): k.board((s * 1.63, y0 - .035, 0), (s * 1.63, y0 - .035, 3.1), .16, .045, -Y, 'paint', tone=CREAM)
    k.board((-3.35, y0 - .07, 3.24), (3.35, y0 - .07, 3.24), .14, .07, -Y, 'grey'); k.strap([(-3.35, y0 - .11, 3.25), (3.35, y0 - .11, 3.25)], .05, -Y, .012)
    for nm, s in (('leaf-l', -1), ('leaf-r', 1)):       # sliding doors on a rail
        k.own(nm, (s * 2.45, y0 - .13, 0)); k.push(move(s * 2.45 - .80, y0 - .13, .08)); ledged(k, 1.6, 3.0, 'paint', RED * .92); [k.strap([(x, -.05, 2.75), (x, -.05, 3.14), (x, .0, 3.22)], .06, -Y, .01) for x in (.3, 1.3)]; k.__exit__(); k.body()
    k.own('loft-door', (-.72, y0 - .05, 3.8)); k.push(move(-.72, y0 - .05, 3.82), turn('Z', -72)); ledged(k, 1.42, 1.25, 'paint', CREAM * .95); k.__exit__(); k.body(); niche(k, -.7, .7, y0 + .03, 3.85, 5.15, 1.4, .3); hay(k, (.1, y0 + .75, 3.84), .62, .7, 90); [k.board((s * .76, y0 - .035, 3.78), (s * .76, y0 - .035, 5.18), .12, .035, -Y, 'paint', tone=CREAM, seg=1) for s in (-1, 1)]; k.board((-.9, y0 - .04, 5.14), (.9, y0 - .04, 5.14), .13, .04, -Y, 'paint', tone=CREAM); k.beam((0, y0 + .6, 6.72), (0, y0 - 1.05, 6.72), .15, .17, Z, 'brown'); k.tube([(0, y0 - .92, 6.62), (.01, y0 - .92, 5.), (0, y0 - .92, 3.7)], .016, 5, 'rope')
    sign(k, 'livery', 0, y0 - .03, 5.72, 3.5, .58, frame=RED * .9)
    with k.push(move(-2.6, y0 - .30, .62), turn('X', -10)): k.wheel(.62, (0, 0, 0), (0, -1, 0), 12, .05, .09, tone=(.8, .74, .68))
    k.barrel(3.75, y0 - .5, 0, water=True); hitch(k, 2.0, 3.9, y0 - 1.9); hay(k, (-3.6, y0 - .7, 0), .7, .55, 90); k.pole((-3.05, y0 - .5, 0), (-3.0, y0 - .14, 1.6), .017, .015, seg=6, rings=2); k.woodpile(x1 + .35, 2., 0, 2., .8, .42, 90)
    return dict(door=dict(x=0, z=-y0, width=3.1, height=3.05), leaves='leaf-l and leaf-r slide along x: move them 1.68 m to the middle to close; loft-door turns about y')


def town_house(k):
    B, y0, y1, zf, zw, zr = 6.2, -2.3, 4.6, .42, 3.35, 5.75; x0 = -B / 2; tr = WHITE; T = lambda: OCHRE * k.u(.86, 1.); body(k, B, y0, y1, zf, zw, zr, OCHRE, side=[(1.7, .85, .9, 1.3), (4.9, .85, .9, 1.3)], rear=[(1.6, .95, .85, 1.1), (4.5, .95, .85, 1.1)], trim=tr, front=True, over=.38, gover=.38, cover=.32); g = gable(zw - zf, zr - zf, 0, B); dx = 1.35
    k.wall((x0, y0, zf), X, B, 0, [(dx - x0 - .5, dx - x0 + .5, 0, 2.15), (-1.35 - x0 - .8, -1.35 - x0 + .8, .8, 2.2), (B / 2 - .42, B / 2 + .42, 3.25, 4.15)], kind='paint', tone=T, w=.22, top=g); k.beam((x0, y0, zf - .09), (-x0, y0, zf - .09), .19, .2, -Y, 'brown', back=False, ends=False); k.window((-1.35, y0, zf + .8), X, 1.6, 1.4, (4, 2), 'paint', 'curtain', tone=tr, head=1); k.window((0, y0, zf + 3.25), X, .84, .9, (2, 2), 'paint', 'curtain', tone=tr, head=1); k.door((dx, y0, zf), X, 1., 2.15, 'paint', 'paint', V(.32, .42, .36), tr, glass=.35)
    for s in (-1, 1): k.board((s * .35, y0 - .40, zr - .42), (s * 1.0, y0 - .40, zr - 1.0), .10, .03, -Y, 'paint', tone=tr, back=True, seg=1) if 0 else None
    k.beam((-.85, y0 - .36, zr - .72), (.85, y0 - .36, zr - .72), .10, .05, -Y, 'paint', tone=tr, seg=1); k.beam((0, y0 - .36, zr - .78), (0, y0 - .36, zr - .02), .10, .05, -Y, 'paint', tone=tr, seg=1)
    yo = y0 - 1.9; walk(k, x0 + .02, -x0 - .02, yo, y0 - .03, zf); k.steps(dx, yo + .02, zf, 1.3, 2); lean(k, x0 - .22, -x0 + .22, yo - .28, y0 - .02, 2.72, 3.22, tone=tr); xs = (x0 + .12, -.75, .55, 2.15, -x0 - .12); [sq_post(k, x, yo + .14, zf, 2.66, tr, .11, [a for a in (-1, 1) if abs(x + a * .4) < B / 2 and not (x == 2.15 and a == 1) and not (x > 2.5)], .32) for x in xs]; k.beam((x0, yo + .14, 2.69), (-x0, yo + .14, 2.69), .12, .12, -Y, 'paint', tone=tr * .95); [rail(k, a + .05, b - .05, yo + .14, zf, .85, tr, step=.15) for a, b in ((xs[0], xs[1]), (xs[1], xs[2]), (xs[3], xs[4]))]
    for s in (-1, 1): rail(k, yo + .2, y0 - .05, s * (B / 2 - .12), zf, .85, tr, 'y')
    k.stones((-2.0, 1.9, 4.0), (-1.4, 2.5, 6.6), .2, .3, .16); k.bench(-1.5, y0 - .42, zf, 1.5, 0, True); k.barrel(-x0 + .45, y0 + .6, 0, water=True); k.lantern(dx - .72, y0 - .16, zf + 1.75)
    k.board((-2.15, y0 - .16, zf + .66), (-.55, y0 - .16, zf + .66), .17, .2, -Y, 'paint', tone=V(.5, .2, .15), back=True, nails=False); [k.stone((-2.05 + i * .2, y0 - .17, zf + .80), (.24, .24, .20), .35, .8, tone=(V(.30, .38, .16) if i % 3 else V(.75, .30, .22))) for i in range(8)]
    yf = yo - 1.5      # picket fence
    for a, b in ((x0 - .3, dx - .65), (dx + .65, -x0 + .3)):
        for z in (.28, .74): k.board((a, yf + .03, z), (b, yf + .03, z), .08, .035, Y, 'paint', tone=tr * .9, back=True)
        m = round((b - a) / .135) if not k.low else round((b - a) / .45)
        for i in range(m): x = a + (b - a) * (i + .5) / m; h = .98 + k.u(-.015, .015); k.board((x, yf, .03), (x + k.u(-.006, .006), yf, h), .078, .02, -Y, 'paint', tone=tr * k.u(.82, 1), back=True, seg=1, rag=0, nails=False); k.board((x, yf, h), (x, yf, h + .05), .045, .02, -Y, 'paint', tone=tr * .95, back=False, seg=1, rag=0, nails=False, ends=False) if not k.low else None
        for x in (a, b): k.beam((x, yf + .04, -.1), (x, yf + .04, 1.15), .11, .11, -Y, 'paint', tone=tr * .95, seg=1); k.lathe([(.065, 0), (.08, .02), (.04, .07), (.001, .11)], 6, 'paint', c=(x, yf + .04, 1.15), tone=tr)
    return dict(door=dict(x=dx, z=-y0, height=zf))


def sheriff(k):
    B, y0, y1, zf, zt = 5.8, -2.4, 4.2, .32, 4.95; wd = V(1, .96, .90); tr = V(.36, .40, .42); body(k, B, y0, y1, zf, 3.25, 4.45, None, side=[(1.7, 1.0, .8, 1.1)], rear=[], kind='brown', cover=.34, curtain=None); x1 = B / 2; gl = [(-1.55, 1.3, 1.35)]
    top = lambda x: zt if abs(x) < 1.75 else zt - .6
    front(k, B, y0, zf, zt, [(.35, 1.4, 0, 2.15), (-2.2, -.9, .85, 2.2)], V(1, 1, 1), kind='brown', trim=tr, top=top); cornice(k, -1.8, 1.8, y0, zt, tr, .26, .6); [cornice(k, *sorted((s * 1.9, s * (B / 2 + .06))), y0, zt - .6, tr, .18, .5, .2) for s in (-1, 1)]; [k.board((s * 1.76, y0 - .035, zt - .62), (s * 1.76, y0 - .035, zt), .13, .035, -Y, 'paint', tone=tr, seg=1) for s in (-1, 1)]
    k.window((-1.55, y0, zf + .85), X, 1.3, 1.35, (2, 2), 'paint', None, tone=tr, head=1); [k.tube([(x, y0 - .045, zf + .84), (x, y0 - .045, zf + 2.21)], .012, 6) for x in np.linspace(-2.08, -1.02, 7)]; [k.strap([(-2.2, y0 - .05, zf + z), (-.9, y0 - .05, zf + z)], .04, -Y, .008) for z in (1.15, 1.9)]
    k.door((.875, y0, zf), X, 1.05, 2.15, 'brown', 'paint', V(.8, .72, .62), tr); [k.strap([(.38, y0 - .005, zf + z), (1.37, y0 - .005, zf + z)], .07, -Y, .012) for z in (.95, 1.35)]; sign(k, 'sheriff', 0, y0 - .03, 4.22, 3.2, .60, (.10, .88), frame=tr)
    for y in (y0 + 4.1, y0 + 5.4):       # cell windows at the back of the side wall
        for s in (-1, 1): k.box((s * x1 - .03, y - .28, zf + 1.7), (s * x1 + .035, y + .28, zf + 2.15), 'iron', .10); [k.board((s * (x1 + .05), y + o, zf + 1.62), (s * (x1 + .05), y + o, zf + 2.23), .10, .05, X * s, 'brown', seg=1) for o in (-.33, .33)]; [k.board((s * (x1 + .055), y - .38, zf + z), (s * (x1 + .055), y + .38, zf + z), .10, .06, X * s, 'brown', seg=1) for z in (1.66, 2.19)]; [k.tube([(s * (x1 + .055), y + o, zf + 1.68), (s * (x1 + .055), y + o, zf + 2.17)], .012, 6) for o in np.linspace(-.2, .2, 5)]
    yo = y0 - 2.0; walk(k, -B / 2 - .1, B / 2 + .1, yo, y0 - .03, zf); k.steps(.875, yo + .02, zf, 1.5, 1); lean(k, -B / 2 - .2, B / 2 + .2, yo - .22, y0 - .02, 2.78, 3.25, 'plank'); [k.pole((x, yo + .14, zf), (x, yo + .14, 2.76), .065, .058, bend=.006) for x in (-2.8, -.35, 2.1, 2.8) if x != 2.1]; k.pole((-B / 2 - .1, yo + .14, 2.76), (B / 2 + .1, yo + .14, 2.76), .07, .065, rings=6)
    k.bench(-1.5, y0 - .40, zf, 1.5, 0, True); k.barrel(2.45, y0 - .4, zf, .8, .25, .31); k.lantern(.12, y0 - .16, zf + 1.75); hitch(k, -2.6, -.6, yo - .7)
    with k.push(move(2.15, y0 - .05, zf + 1.55)):       # notice board with papers
        for i in range(4): k.board((-.38, 0, -.27 + i * .18), (.38, 0, -.27 + i * .18), .175, .02, -Y, 'grey', seg=1)
        for s in (-1, 1): k.board((s * .39, -.012, -.38), (s * .39, -.012, .38), .06, .04, -Y, 'brown', seg=1, nails=False)
        pa = k.patch('glow'); pp = lambda x, z, w, h, t, r: k.quads([[(x + (a * math.cos(r) - b * math.sin(r)), -.018 - .012 * (a > 0) * (b < 0), z + (a * math.sin(r) + b * math.cos(r))) for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))]], [[(pa[0], pa[3]), (pa[2], pa[3]), (pa[2], pa[1]), (pa[0], pa[1])]], V(t)[None])
        for x, z, w, h, t, r in ((-.18, .08, .11, .15, (.95, .82, .58), .05), (.14, .12, .12, .16, (.90, .76, .52), -.04), (.10, -.20, .10, .09, (1, .9, .7), .08), (-.20, -.19, .08, .07, (.88, .78, .6), -.1)): pp(x, z, w, h, t, r)
        if not k.low: [k.board((x + o, -.030, z), (x + o + w, -.030, z), .012, .002, -Y, 'brown', tone=.3, seg=1, sides=False, ends=False, rag=0) for x, z, w, o in ((-.18, .17, .12, -.06), (-.18, .04, .14, -.07), (-.18, .0, .1, -.05), (.14, .22, .16, -.08), (.14, .03, .14, -.07), (.14, -.005, .1, -.05))]
    return dict(door=dict(x=.875, z=-y0, height=zf))


def spire(k, c, r, z0, z1, n=4, e=.27, a0=45., over=.0, width=.19):
    """pointed roof with n sides covered with shingles"""
    c = V(c); N = 2 if k.low else max(3, round(math.hypot(r, z1 - z0) / e)); an = [math.radians(a0 + 360 * i / n) for i in range(n + 1)]; C = [V(math.cos(a), math.sin(a), 0) for a in an]; a_, b_, c_, d_ = k.patch('soot')
    for i in range(n):
        A, Bb = c + C[i] * r + Z * z0, c + C[i + 1] * r + Z * z0; T = c + Z * z1; ex = unit(Bb - A); inn = np.cross(ex, unit(T - (A + Bb) / 2)) * .07; mid = (A + Bb) / 2; ey = unit(T - mid); S = np.linalg.norm(T - mid); L = np.linalg.norm(Bb - A); k.quads([[A - inn, Bb - inn, T - inn, T - inn]], [[(a_, d_), (c_, d_), (c_, b_), (a_, b_)]], V(.6, .6, .6)[None])
        if k.low:       # four courses that taper with the side
            v0, v1 = k.strip('shingle', 0); u = k.q.random(); nn = np.cross(ex, ey)
            for j in range(4):
                t0, t1 = j / 4, (j + 1) / 4; f0, f1 = mid + ey * S * t0 + nn * .05, mid + ey * S * t1 + nn * .01; a, b = L / 2 * (1 - t0) + .02, L / 2 * (1 - t1) + .005; k.quad(f0 - ex * a, f0 + ex * a, f1 + ex * b, f1 - ex * b, [(u - a / 3.4, v1), (u + a / 3.4, v1), (u + b / 3.4, v0), (u - b / 3.4, v0)], k.u(.72, .9)); q0, q1 = f0 - ex * a, f0 + ex * a; k.quad(q0 - nn * .05, q1 - nn * .05, q1, q0, [(u, v1), (u + .3, v1), (u + .3, v1 - .004), (u, v1 - .004)], .5)
            k.board(A + C[i] * .03, T, .10, .02, C[i] * (z1 - z0) + Z * r, 'grey', seg=1, nails=False) if n < 6 else None; continue
        for j in range(N):
            t0 = j / N; w = L * (1 - t0) + .03; k.shingles(mid + ey * S * t0 - ex * w / 2, ex, ey, w, S / N + .02, S / N, width, bare=0)
        if not k.low or n < 6: k.board(A + Z * .035 + C[i] * .03, T + Z * .03, .10, .025, C[i] * (z1 - z0) + Z * r, 'grey', seg=4, back=True, nails=False)


def church(k):
    B, y0, y1, zf, zw, zr = 6.4, -4.1, 6.3, .48, 4.0, 7.0; W = WHITE; tr = V(.94, .92, .86); x0, x1 = -B / 2, B / 2; D = y1 - y0; T = lambda: W * k.u(.86, 1.); sw = [(2.2, .9), (5.2, .9), (8.2, .9)]; g = gable(zw - zf, zr - zf, 0, B)
    hs = [(s - .42, s + .42, 1., 3.05) for s, w in sw]; st = dict(kind='paint', tone=T, w=.20); k.wall((x1, y0, zf), Y, D, zw - zf, hs, **st); k.wall((x0, y1, zf), -Y, D, zw - zf, [(D - b, D - a, c, d) for a, b, c, d in hs], **st); k.wall((x1, y1, zf), -X, B, 0, [], top=g, **st); k.wall((x0, y0, zf), X, B, 0, [], top=g, **st)
    def lancet(x, y, ex):       # pointed window
        n = np.cross(ex, Z); k.window((x, y, zf + 1.), ex, .84, 1.62, (2, 3), 'paint', None, tone=tr); P = lambda s, z, o: V(x, y, zf) + ex * s + Z * z + n * o; k.glass(P(-.42, 2.62, .045), P(.42, 2.62, .045), P(0, 3.25, .045), P(0, 3.25, .045))
        a_, b_, c_, d_ = k.patch('soot'); k.quad(P(-.42, 2.6, -.03), P(.42, 2.6, -.03), P(.42, 3.1, -.03), P(-.42, 3.1, -.03), [(a_, d_), (c_, d_), (c_, b_), (a_, b_)]); v0, v1 = k.strip('paint', 0)
        for s in (-1, 1): q = [P(s * .44, 2.6, .02), P(s * .44, 3.09, .02), P(s * .08, 3.09, .02), P(s * .40, 2.6, .02)][::-s]; k.quad(*q, [(x @ ex / 4, v0 + (v1 - v0) * (x[2] - zf - 2.6) / .5) for x in q], W * .9)
        for s in (-1, 1): k.board(P(s * .50, 2.60, .055), P(s * -.03, 3.34, .055), .11, .05, n, 'paint', tone=tr, seg=1, nails=False)
        k.board(P(0, 2.66, .055), P(0, 3.25, .055), .03, .03, n, 'paint', tone=tr, seg=1, nails=False)
    for s, w in sw: lancet(x1, y0 + s, Y); lancet(x0, y0 + s, -Y)
    with k.push(turn('Z', 90)): gable_roof(k, y0, y1, x0, x1, zw, zr, .36, .34, exposure=.33, width=.25, tails=.8)
    corner_boards(k, x0, x1, y0, y1, zf, zw, 'paint', tr, .16)
    k.stones((x0 - .06, y0 - .06, -.06), (x1 + .06, y1 + .06, zf), .27, .48, .22)
    # tower
    a = 1.25; ty0, ty1 = y0 - 1.35, y0 + 1.15; ht = 8.3; tc = (ty0 + ty1) / 2
    with k.push(move(0, tc, 0)):
        for i, ang in enumerate((0, 90, 180, 270)):
            with k.push(turn('Z', ang)):
                hole = [(a - .8, a + .8, 0, 2.55)] if i == 0 else []; hole += [(a - .5, a + .5, 4.3, 5.1)] if i == 0 else []; k.wall((-a, -a, zf), X, 2 * a, ht - zf, hole + [(a - .55, a + .55, 6.0, 7.35)], **st)
                for s in (-1, 1): k.board((s * (a - .05), -a - .04, zf), (s * (a - .05), -a - .04, ht), .15, .03, -Y, 'paint', tone=tr, ends=False)
                k.board((-a, -a + .12, zf + 6.68), (a, -a + .12, zf + 6.68), 1.4, .01, -Y, 'iron', tone=.06, seg=1, sides=False, ends=False, nails=False)
                for j in range(9 if not k.low else 3): z = zf + 6.06 + (j + .5) * 1.28 / (9 if not k.low else 3); k.board((-.54, -a + .0, z), (.54, -a + .0, z), .16 if not k.low else .36, .02, V(0, -1, .9), 'paint', tone=tr * .9, seg=1, nails=False, back=not k.low)
                for s in (-1, 1): k.board((s * .61, -a - .035, zf + 5.95), (s * .61, -a - .035, zf + 7.4), .13, .04, -Y, 'paint', tone=tr, seg=1)
                for z in (5.95, 7.42): k.board((-.74, -a - .045, zf + z), (.74, -a - .045, zf + z), .13, .05, -Y, 'paint', tone=tr, seg=1)
                for z, p in ((5.55, .16), (ht - zf - .03, .26)): k.board((-a - p * .8, -a - p / 2 + .02, zf + z), (a + p * .8, -a - p / 2 + .02, zf + z), p + .06, .05, Z, 'paint', tone=tr, back=True, seg=1); k.board((-a - .03, -a - .05, zf + z - .11), (a + .03, -a - .05, zf + z - .11), .17, .05, -Y, 'paint', tone=tr, seg=1)
        spire(k, (0, 0, 0), (a + .30) * math.sqrt(2), ht - .01, 13.4, 4, .29); k.beam((0, 0, 13.2), (0, 0, 14.55), .09, .07, -Y, 'paint', tone=tr, seg=1, nails=False); k.beam((-.36, 0, 14.12), (.36, 0, 14.12), .09, .07, -Y, 'paint', tone=tr, seg=1, nails=False)
        k.stones((-a - .06, -a - .06, -.06), (a + .06, a, zf), .27, .46, .22, faces='xXy')
        for s in (-1, 1): k.door((s * .39, -a, zf), X, .76, 2.5, 'paint', 'paint', V(.36, .20, .14), tr, frame=.05)
        P = lambda s, z, o: V(s, -a - o, zf + z)
        for s in (-1, 1): k.board(P(s * 1.02, 2.62, .05), P(s * -.03, 3.42, .05), .13, .05, -Y, 'paint', tone=tr, seg=1, nails=False); k.board(P(s * .86, 0, .04), P(s * .86, 2.66, .04), .15, .045, -Y, 'paint', tone=tr)
        k.window((0, -a, zf + 4.3), X, 1., .8, (3, 1), 'paint', None, tone=tr, head=1)
        for i in range(3): h = zf * (3 - i) / 3.2; k.stone((0, -a - .28 - i * .32, h / 2), (2.3 - .0 * i, .36, h), .03, .16, [(2, -1)])
    for x in (x0 - .9, x1 + .9): k.stone((x, y0 - .5, .1), (.5, .4, .36), .16, .5, [(2, -1)])
    return dict(door=dict(x=0, z=round(-ty0, 2), height=zf, width=1.55), ridge=zr)


def water_tower(k):
    H, r, ht = 5.6, 1.75, 2.9; a0 = 1.55; a1 = 1.25; cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; R = lambda z: a0 + (a1 - a0) * z / H
    for sx, sy in cs: k.stones((sx * a0 - .36, sy * a0 - .36, -.1), (sx * a0 + .36, sy * a0 + .36, .32), .2, .36, .2); k.beam((sx * a0, sy * a0, .28), (sx * a1, sy * a1, H), .27, .27, X * sx, 'grey', seg=5, bev=.025)
    lv = (.45, 3.0, H - .35)
    for i in range(3):
        for j in range(4):
            a, b = cs[j], cs[(j + 1) % 4]; n = V((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0); q = R(lv[i]); k.beam(V(a[0] * q, a[1] * q, lv[i]) + n * .15, V(b[0] * q, b[1] * q, lv[i]) + n * .15, .2, .09, n, 'grey', seg=2) if i else None
            if i < 2: q2 = R(lv[i + 1]); k.beam(V(a[0] * q, a[1] * q, lv[i]) + n * .21, V(b[0] * q2, b[1] * q2, lv[i + 1]) + n * .21, .16, .05, n, 'grey', seg=2, bev=.006); k.beam(V(b[0] * q, b[1] * q, lv[i]) + n * .27, V(a[0] * q2, a[1] * q2, lv[i + 1]) + n * .27, .16, .05, n, 'grey', seg=2, bev=.006)
    for s in (-1, 1): k.beam((s * a1, -2.1, H + .1), (s * a1, 2.1, H + .1), .2, .24, Z, 'brown')
    for i in range(7): k.beam((-2.1, -1.8 + i * .6, H + .30), (2.1, -1.8 + i * .6, H + .30), .14, .18, Z, 'brown', nails=False)
    for i in range(22 if not k.low else 8): e = 4.2 / (22 if not k.low else 8); x = -2.1 + (i + .5) * e; m = math.sqrt(max(.2, 2.15 ** 2 - x * x)); k.board((x, -m, H + .42), (x, m, H + .42), e - .012, .045, Z, 'grey', back=True, seg=2)
    zb = H + .45; n = 14 if k.low else 44
    for i in range(n):
        a, b = 2 * math.pi * i / n + .003, 2 * math.pi * (i + 1) / n - .003; v0, v1 = k.strip('grey' if k.q.random() < .6 else 'brown', None, 4); u = k.q.randrange(4) / 4 + .04; o = k.u(-.006, .006); tn = k.tone(.66, .98, .06); z1 = ht + k.u(-.01, .02); zz = (0, .9, 1.9, z1) if not k.low else (0, z1); k.grid([[((r - .03 * z / ht + o) * math.cos(t), (r - .03 * z / ht + o) * math.sin(t), zb + z) for t in (a, b)] for z in zz], [[(u + z / 4, v0), (u + z / 4, v1)] for z in zz], tn, ('from', (0, 0, zb + 1)), [[(math.cos(t), math.sin(t), 0) for t in (a, b)] for z in zz])
    k.lathe([(r - .06, zb), (r - .09, zb + ht - .05)], n, patch='soot', tone=.6)
    for z in (.14, .42, .74, 1.12, 1.56, 2.06, 2.6): q = r - .03 * z / ht + .008; k.lathe([(q, zb + z - .03), (q + .010, zb + z - .03), (q + .010, zb + z - .03), (q + .010, zb + z + .03), (q + .010, zb + z + .03), (q, zb + z + .03)], n, 'iron') if not (k.low and z in (.42, 1.12, 2.06)) else None; k.box((q - .0, -.05, zb + z - .05), (q + .06, .05, zb + z + .05), 'iron') if not k.low else None
    spire(k, (0, 0, 0), r + .32, zb + ht - .04, zb + ht + 1.25, 10, .27, 0, width=.2); k.lathe([(.16, zb + ht + 1.13), (.18, zb + ht + 1.20), (.05, zb + ht + 1.32), (.001, zb + ht + 1.5)], 10, 'iron'); k.lathe([(r + .24, zb + ht - .09), (r - .1, zb + ht - .02)], 20, 'brown', tone=.4)
    # spout with counterweight, pipe, ladder
    k.lathe([(.11, 0), (.11, .5)], 12, 'iron', axis=(0, -1, 0), c=(0, -r + .2, zb + .28)); k.tube([(0, -r - .28, zb + .28), (0, -r - .40, zb + .22), (0, -r - .46, zb + .06), (0, -r - .50, zb - .5), (0, -r - .62, zb - 1.75)], .095, 12); k.tube([(0, -r - .58, zb - 1.5), (0, -r - .42, zb + 1.35), (0, -r + .03, zb + 1.5)], .012, 5, 'rope', .7); k.tube([(0, 0, H + .3), (0, 0, .3), (0, .1, -.1)], .07, 10)
    for s in (-1, 1): k.board((s * .22 + 1.0, -2.05, 0), (s * .22 + 1.0, -2.02, zb + ht + .05), .09, .05, X * s, 'grey', back=True, seg=5)
    m = 26 if not k.low else 8; [k.pole((.78, -2.04, .3 + i * (zb + ht - .4) / m), (1.22, -2.04, .3 + i * (zb + ht - .4) / m), .02, .02, seg=6, rings=1, bend=0) for i in range(m)]
    k.barrel(-2.1, -1.4, 0, water=True); hitch(k, -1.0, .9, -3.2) if 0 else None; return dict(spout=dict(x=0, z=round(r + .62, 2), height=round(zb - 1.75, 2)))


def rails(k, pts, h=1.5, n=4, r=.055):
    """pole fence along points; every stretch of about 2.6 m has its own poles"""
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        L = math.hypot(bx - ax, by - ay); m = max(1, round(L / 2.7)); d = V(bx - ax, by - ay, 0) / L; s = V(-d[1], d[0], 0)
        for i in range(m + 1):
            p = V(ax, ay, 0) + d * L * i / m; k.pole(p - Z * .3, p + V(k.u(-.03, .03), k.u(-.03, .03), h + .18 + k.u(-.05, .08)), .082, .07, seg=8, rings=2, tip=.04, caps=(False, True))
            if i < m: q = V(ax, ay, 0) + d * L * (i + 1) / m; [k.pole(p - d * .14 + s * .10 + Z * (.30 + (h - .32) * j / (n - 1) + .03), q + d * .14 + s * .10 + Z * (.30 + (h - .32) * j / (n - 1) - .03), r, r * .88, seg=7 if not k.low else 5, rings=1 if k.low else 3, split=k.q.choice((0, 0, .25)) if not k.low else 0, bend=.01, caps=(not k.low,) * 2) for j in range(n if not k.low else 3)]


def pen_gate(k, x, y, w, yaw, h=1.45):
    with k.push(move(x, y, 0), turn('Z', yaw)):
        for i in range(5): k.board((0, 0, .25 + i * (h - .25) / 4), (w, 0, .25 + i * (h - .25) / 4), .13, .03, -Y, 'grey', back=True, seg=2)
        for a in (.07, w / 2, w - .07): k.board((a, -.03, .18), (a, -.03, h + .06), .12, .03, -Y, 'grey', back=True, seg=1)
        k.board((.1, .03, .3), (w - .1, .03, h - .05), .10, .025, Y, 'grey', back=True, seg=1, nails=False)


def market(k):
    """24 x 18 m: pens at the back, sale ring and covered stand in front, loading ramp on the right"""
    gx = -2.4
    rails(k, [(-11.8, 8.7), (-11.8, -1.0)]); rails(k, [(-11.8, 8.7), (11.8, 8.7)]); rails(k, [(11.8, 8.7), (11.8, .9)]); [rails(k, [(x, 8.7), (x, 2.6)]) for x in (-5.9, 0, 5.9)]
    for x in (-11.8, -5.9, 0., 5.9): rails(k, [(x, 2.6), (x + 3.4, 2.6)]); pen_gate(k, x + 5.9 - .1, 2.6, 2.35, 180 + (28 if x == 0 else -4 if x < 0 else 0)); 
    rails(k, [(11.8, 2.6), (11.8, .9)]); rails(k, [(-11.8, -1.0), (-8.1, -1.0)]); rails(k, [(1.2, -1.0), (8.6, -1.0)])
    # sale ring before the stand
    rails(k, [(-8.1, -1.0), (-8.1, -6.2), (-6.9, -7.4), (-.1, -7.4), (1.2, -6.2), (1.2, -1.0)], 1.35); [k.sack(-8.1 + 1, -5, -.5) if 0 else None]
    # covered stand over the alley between ring and pens
    x0, x1, ya, yb, zf = -6.6, -.4, -1.25, 1.35, 1.0; deck(k, x0, x1, ya, yb, zf, w=.2)
    for x in np.linspace(x0 + .15, x1 - .15, 4):
        for y in (ya + .15, yb - .15): k.beam((x, y, -.15), (x, y, 3.9 if y < 0 else 3.5), .16, .16, -Y, 'grey', seg=3); k.beam((x, y, 3.2), (x + (.5 if x < -3.5 else -.5), y, 3.72 if y < 0 else 3.35), .09, .08, -Y, 'grey', seg=1)
    for i in range(3 if not k.low else 1): h = zf - .18; k.board((x0 + .1, ya + .05, .12 + (i + .5) * h / (3 if not k.low else 1)), (x1 - .1, ya + .05, .12 + (i + .5) * h / (3 if not k.low else 1)), h / (3 if not k.low else 1) - .015, .03, -Y, 'paint', tone=RED * k.u(.85, 1), back=True)
    for y, z in ((ya + .15, 3.95), (yb - .15, 3.55)): k.beam((x0 - .3, y, z), (x1 + .3, y, z), .16, .16, -Y, 'grey')
    p0 = V(0, yb + .55, 3.47); p1 = V(0, ya - .65, 4.22); S = np.linalg.norm(p1 - p0); ey = unit(p1 - p0); n = unit(np.cross(-X, ey)); k.shingles(p0 + X * (x1 + .55) + n * .10, -X, ey, x1 - x0 + 1.1, S, .32, .25, bare=0)
    for i in range(12 if not k.low else 1): e = S / (12 if not k.low else 1); k.board(p0 + X * (x0 - .55) + ey * (i + .5) * e + n * .085, p0 + X * (x1 + .55) + ey * (i + .5) * e + n * .085, e - .01, .02, -n, 'brown', tone=.65, sides=False, seg=2)
    for x in np.linspace(x0 - .45, x1 + .45, 10 if not k.low else 2): k.beam(V(x, 0, 0) + p0 + n * .02, V(x, 0, 0) + p1 + n * .02, .07, .11, n, 'brown', seg=1, nails=False)
    for a, d in ((x0 - .56, -1), (x1 + .56, 1)): k.board(p0 + X * a + n * .05, p1 + X * a + n * .05, .18, .03, X * d, 'grey', back=True)
    fy = ya - .68; [k.board((x0 - .55, fy, 4.22 + i * .22), (x1 + .55, fy, 4.22 + i * .22), .215, .026, -Y, 'paint', tone=CREAM * k.u(.85, 1), back=True) for i in range(5)]; cornice(k, x0 - .55, x1 + .55, fy, 5.36, RED * .9, .2, .9, .16); sign(k, 'market', (x0 + x1) / 2, fy - .01, 4.66, 6.0, .82, frame=RED * .9)
    rail_ = lambda a, b, y: [k.board((a, y, z), (b, y, z), .10, .04, -Y, 'grey', back=True) for z in (zf + .45, zf + .95)]; rail_(x0 + .1, -4.6, ya + .15); rail_(-2.4, x1 - .1, ya + .15); [k.board((x, ya + .1, zf + z), (x, yb - .1, zf + z), .10, .04, X, 'grey', back=True) for x in (x0 + .1,) for z in (.45, .95)]
    with k.push(move(-3.5, ya + .42, zf)):        # desk of the auctioneer
        for i in range(5): k.board((-.5 + .1 + i * .2, 0, 0), (-.5 + .1 + i * .2, 0, 1.05), .195, .03, -Y, 'brown', back=True, seg=1)
        for s in (-1, 1): k.board((s * .5, .02, .52), (s * .5, .5, .52), 1.04, .03, X * s, 'brown', back=True, seg=1)
        k.board((-.58, .2, 1.08), (.58, .2, 1.08), .6, .035, V(0, .25, 1), 'brown', back=True); k.pole((.3, .16, 1.12), (.3, .34, 1.20), .012, .012, seg=6, rings=1); k.pole((.24, .36, 1.20), (.36, .36, 1.20), .03, .03, seg=8, rings=1)
    k.lathe([(.001, .19), (.035, .18), (.06, .12), (.075, .04), (.11, 0)][::-1], 14, 'iron', c=(-2.1, ya + .2, 3.1)); k.tube([(-2.1, ya + .2, 3.28), (-2.1, ya + .2, 3.82)], .008, 4); k.rope((-2.1, ya + .2, 3.08), (-2.1, ya + .2, 2.6), 0, .010, 4); k.bench(-5.6, yb - .5, zf, 1.5); k.barrel(-.8, yb - .5, zf); k.lantern(-4.95, ya + .15, 3.2)
    with k.push(move(x0 - .02, .05, 0), turn('Z', -90)): k.steps(0, 0, zf, 1.3, 4, .28)
    # seats for the buyers on both sides of the ring
    for i in range(3): z = .42 + i * .40; x = 1.95 + i * .62; k.board((x, -6.3, z), (x, -1.7, z), .30, .045, Z, 'grey', back=True); k.board((x - .33, -6.3, z - .30), (x - .33, -1.7, z - .30), .28, .04, Z, 'grey', back=True) if i else None
    for y in (-6.1, -4.0, -1.9): k.beam((1.85, y, .2), (3.35, y, 1.17), .14, .06, Y, 'brown', seg=1); [k.beam((1.95 + i * .62, y + .06, -.1), (1.95 + i * .62, y + .06, .40 + i * .40), .10, .08, Y, 'brown', seg=1) for i in range(3)]
    # loading ramp: chute from the alley up to the height of a wagon
    rx, rz = 9.9, 1.12; m = 24 if not k.low else 8; yt, yb_ = -7.6, -2.6
    for i in range(m): t = (i + .5) / m; y = yb_ + (yt - yb_) * t; k.board((rx - .72, y, rz * t + .03), (rx + .72, y, rz * t + .03), (yb_ - yt) / m - .012, .05, V(0, .22, 1), 'grey', back=True, seg=1)
    if not k.low: [k.board((rx - .62, yb_ + (yt - yb_) * (i + .5) / 11, rz * (i + .5) / 11 + .075), (rx + .62, yb_ + (yt - yb_) * (i + .5) / 11, rz * (i + .5) / 11 + .075), .06, .04, V(0, .22, 1), 'brown', back=True, seg=1, nails=False) for i in range(11)]
    for i in range(4 if not k.low else 2): k.board((rx - .72, yt - .1 - i * .24 * (1 if not k.low else 2), rz + .03), (rx + .72, yt - .1 - i * .24 * (1 if not k.low else 2), rz + .03), .23 * (1 if not k.low else 2), .05, Z, 'grey', back=True, seg=1)
    for s in (-1, 1):
        for t in (0, .25, .5, .75, 1., 1.18): y = yb_ + (yt - yb_) * t; z = rz * min(t, 1); k.beam((rx + s * .80, y, -.3), (rx + s * .82, y, z + 1.55), .14, .13, X * s, 'grey', seg=2, nails=False)
        k.beam((rx + s * .68, yb_, .0), (rx + s * .68, yt, rz - .08), .16, .10, X * s, 'brown')
        for j in range(4): zz = .32 + j * .38; k.board((rx + s * .72, yb_ + .1, zz), (rx + s * .72, yt, rz + zz), .17, .035, X * -s, 'grey', back=True); k.board((rx + s * .72, yt + .02, rz + zz), (rx + s * .72, yt - 1.0, rz + zz), .17, .035, X * -s, 'grey', back=True, seg=1)
    rails(k, [(rx - .8, -2.5), (8.6, -1.0)]); rails(k, [(rx + .8, -2.5), (11.8, .9)]); pen_gate(k, rx - .6, -2.35, 1.3, 62)
    # things in the pens
    for x, y, yaw in ((-8.9, 7.6, 2), (3.0, 7.7, -2)):       # troughs of hollowed planks
        with k.push(move(x, y, 0), turn('Z', yaw)): [k.board((-1.2, s * .24, .30), (1.2, s * .24, .30), .30, .045, V(0, s, -.1), 'grey', back=True, bow=.012) for s in (-1, 1)]; [k.board((s * 1.15, -.23, .30), (s * 1.15, .23, .30), .30, .045, X * s, 'grey', back=True, seg=1) for s in (-1, 1)]; k.mat = 'Water'; k.quad((-1.13, -.22, .38), (1.13, -.22, .38), (1.13, .22, .38), (-1.13, .22, .38), [(0, 0)] * 4); k.mat = 'Frontier'
    hay(k, (-3.1, 7.6, -.02), .95, .62, 120); hay(k, (8.9, 7.3, -.02), 1.05, .7, 120); hay(k, (-10.9, 1.9, -.02), .6, .35, 50); hitch(k, 3.2, 6.6, -8.3); k.crate(7.4, -2.0, 0, .6, .5, .45, 12); k.barrel(8.2, -2.1, 0)
    return dict(pens=[dict(x=x, z=-5.65, width=5.7, depth=5.9) for x in (-8.85, -2.95, 2.95, 8.85)], ring=dict(x=-3.45, z=4.2, width=9., depth=6.), ramp=dict(x=rx, z_low=2.6, z_high=8.5, height=rz, note='a wagon or cattle car backs up to the high end'), stand=dict(x=-3.5, z=0, floor=zf))


T = ['town', 'western', 'building']
def e(f, seed, title, text, tags, h, half, yaw=-30, pitch=13, **o):
    d = o.pop('dist', half * 2.05); return dict(make=f, seed=seed, sign=o.pop('sign', 'sign'), title=title, text=text, tags=T + tags, yaw=yaw, pitch=pitch, deform=o.pop('deform', sway(.022, (k_(seed), .002))), views=o.pop('views', dict(front=((-d * .52, -d * .98, 1.75), (0, -.5, h * .42), 50), side=((d * .95, -d * .62, 1.8), (0, .3, h * .40), 50))), **o)
def k_(s): return ((s * 37 % 11) - 5) * .0012
MODELS = {
    'town-saloon': e(saloon, 2, 'Saloon', 'Saloon with false front, swing doors, boardwalk under a shingled roof and a painted sign.', ['saloon', 'false front', 'bar'], 7.1, 8.), 'town-general-store': e(store, 3, 'General store', 'General store with stepped false front, canvas awning and goods on the boardwalk.', ['store', 'shop', 'false front'], 5.5, 7.),
    'town-hotel': e(hotel, 4, 'Hotel', 'Hotel of two floors with balcony, balustrade, shutters and painted signs.', ['hotel', 'false front', 'balcony'], 8.3, 9.5), 'town-stable': e(stable, 5, 'Livery stable', 'Livery stable with stepped false front, sliding doors, hay loft and sign.', ['stable', 'livery', 'barn'], 7.2, 8.5),
    'town-house': e(town_house, 6, 'Town house', 'Small painted town house with porch, balustrade and picket fence.', ['house', 'porch', 'picket fence'], 5.8, 6.6), 'town-sheriff': e(sheriff, 7, "Sheriff's office", "Sheriff's office with barred windows, notice board, boardwalk and sign.", ['sheriff', 'jail', 'office'], 5., 5.6),
    'town-church': e(church, 8, 'Church', 'Small white church with a belfry, shingled steeple and pointed windows.', ['church', 'chapel', 'steeple'], 14.5, 11., views=dict(front=((-9, -19, 1.75), (0, -1, 6.3), 54), side=((15, -12, 1.8), (0, 0, 5.2), 54))), 'town-water-tower': e(water_tower, 9, 'Water tower', 'Wooden water tower with hoops, pointed shingle roof, spout and ladder.', ['water tower', 'tank', 'railway'], 10., 7., views=dict(front=((-7, -13, 1.75), (0, 0, 4.9), 52), close=((-3.5, -6.5, 1.7), (0, 0, 5.2), 60))),
    'cattle-market': e(market, 10, 'Cattle market', 'Cattle market with four pens, sale ring, covered auction stand with a painted sign, seats and a loading ramp.', ['market', 'cattle', 'auction', 'pens'], 4., 12., pitch=28, deform=sway(.012), views=dict(front=((-9, -15.5, 1.9), (-2.5, 0, 1.9), 55), top=((-15, -21, 13), (0, -.5, 0), 48), ramp=((15.5, -11, 2.2), (6, -2, 1.2), 52)))}
