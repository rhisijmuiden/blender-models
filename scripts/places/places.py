"""What makes the places to start in recognisable: a chapel, a radio mast, a beach and a lifeboat house.

    blender -b -P tools/models/outdoor/places.py
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import Build

WIN = [(0, 0), (1, 0), (1, 1), (0, 1)]


def arch(x, y, w, h, n=10):
    """Outline of a pointed window, anticlockwise from the bottom left; h is the height of the straight part."""
    r = w; p = [(x - w / 2, y), (x + w / 2, y)]
    for i in range(n + 1):  # right arc round the left springing point, then mirrored
        a = math.radians(60) * i / n; p.append((x - w / 2 + r * math.cos(a), y + h + r * math.sin(a)))
    for i in range(n - 1, -1, -1): a = math.radians(60) * i / n; p.append((x + w / 2 - r * math.cos(a), y + h + r * math.sin(a)))
    return p


def turned(b, turn, draw):
    """Draws something that faces the street and turns it round the middle by quarters."""
    i = len(b.v); draw(); c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[turn]
    b.v[i:] = [(x * c + z * s, y, -x * s + z * c) for x, y, z in b.v[i:]]


def lancet(b, x, y, w, h, z, fill='win'):
    """Pointed window in a stone surround, a little in front of the wall."""
    o, q = arch(x, y - .1, w + .24, h + .1), arch(x, y, w, h); n = len(o)
    b.prism(o, z, z + .05, 'stone', back=False); g = [(px, py, z + .054) for px, py in q]
    top = max(p[1] for p in q); uv = [((px - x) / w + .5, (py - y) / (top - y)) for px, py in q]; b.face(g, fill, uv, col=(b.r.random(), b.r.random(), 1))
    if fill == 'win':
        b.box(x - .02, y, z + .05, x + .02, top - .04, z + .085, 'darkmetal')
        for k in range(1, 5): yy = y + h * k / 4.4; b.box(x - w / 2 + .01, yy - .012, z + .05, x + w / 2 - .01, yy + .012, z + .075, 'darkmetal')
    b.box(x - w / 2 - .18, y - .16, z, x + w / 2 + .18, y - .06, z + .12, 'stone')


def chapel_tower():
    """Small brick tower, 2.8 m square: stepped corners, sound holes, a clock and a low slate roof with room for a mast on top."""
    b = Build(41); h = 1.4; H = 7.2
    b.box(-h, 0, -h, h, H, h, 'brick', 'td'); b.box(-h - .07, 0, -h - .07, h + .07, .45, h + .07, 'stone', 'd')
    for x in (-1, 1):
        for z in (-1, 1):  # buttresses in two steps
            for top, out in ((3.0, .30), (5.0, .18)):
                b.box(x * (h - .42), .45, z * h, x * h, top, z * (h + out), 'brick'); b.box(x * h, .45, z * (h - .42), x * (h + out), top, z * h, 'brick')
                b.box(x * (h - .45), top, z * h, x * (h + .03), top + .1, z * (h + out + .04), 'stone'); b.box(x * h, top, z * (h - .45), x * (h + out + .04), top + .1, z * (h + .03), 'stone')
    for y, o in ((3.3, .05), (5.25, .05), (H - .18, .14)): b.box(-h - o, y, -h - o, h + o, y + .13, h + o, 'stone')
    def side(k):
        def draw():
            for x in (-.5, .5):  # sound holes with boards
                o = arch(x, 5.62, .62, .62); b.prism(arch(x, 5.54, .8, .7), h, h + .05, 'stone', back=False); b.face([(px, py, h + .053) for px, py in o], 'darkmetal')
                for i in range(6): y = 5.68 + i * .14; w = .3 if i < 5 else .22; b.face([(x - w, y - .03, h + .11), (x + w, y - .03, h + .11), (x + w, y + .08, h + .055), (x - w, y + .08, h + .055)], 'boards')
            if k != 2:  # clock
                for r, m, d in ((.52, 'stone', .07), (.45, 'white', .08)): b.face([(r * math.cos(t), 4.3 + r * math.sin(t), h + d) for t in (2 * math.pi * j / 32 for j in range(32))], m)
                b.ring((0, 4.3, h + .05), .49, .045, 'stone', 'z', 32)
                for j in range(12): t = 2 * math.pi * j / 12; b.tube([(.34 * math.sin(t), 4.3 + .34 * math.cos(t), h + .085), (.42 * math.sin(t), 4.3 + .42 * math.cos(t), h + .085)], .016 if j % 3 == 0 else .008, 'darkmetal', 5)
                b.box(-.018, 4.25, h + .085, .018, 4.64, h + .1, 'darkmetal'); b.tube([(-.04, 4.28, h + .1), (.2, 4.42, h + .1)], .02, 'darkmetal', 5)
            if k == 0:  # door under a pointed arch
                b.prism(arch(0, .0, 1.3, 1.75), h, h + .1, 'stone', back=False); q = arch(0, .06, 1.02, 1.66); b.face([(px, py, h + .105) for px, py in q], 'door')
                for i in range(5): x = -.4 + i * .2; b.box(x - .008, .08, h + .105, x + .008, 2.1, h + .113, 'darkmetal')
                for y in (.55, 1.55): b.box(-.48, y, h + .108, .3, y + .05, h + .12, 'darkmetal')
                b.ring((.34, 1.1, h + .13), .05, .01, 'darkmetal', 'z', 14)
            elif k != 3: lancet(b, 0, 1.25, .55, 1.0, h)
        return draw
    for k in range(4): turned(b, k, side(k))
    # slate roof in two slopes; the flat middle carries the mast
    def slope(r0, y0, r1, y1):
        l = math.hypot(r0 - r1, y1 - y0)
        for k in range(4): turned(b, k, lambda: b.face([(-r0, y0, r0), (r0, y0, r0), (r1, y1, r1), (-r1, y1, r1)], 'roofdark', [(-r0, 0), (r0, 0), (r1, l), (-r1, l)]))
    slope(h + .26, H - .05, h - .1, H + .5); slope(h - .1, H + .5, .5, H + 2.3); b.box(-.5, H + 2.26, -.5, .5, H + 2.34, .5, 'metal')
    b.save('chapel_tower')


def chapel_gable(w=15.56):
    """The tall end wall behind the altar: brick with a rose window, three pointed windows, stone edges and a strip of the roof."""
    b = Build(42); h = w / 2; e = 2.846; p = e + 6.4; z = .28
    b.prism([(-h, e), (h, e), (h, e + .5), (0, p), (-h, e + .5)], 0, z, 'brick')
    for s in (-1, 1):  # stone along the slopes, feet and the roof behind
        a, c = (s * (h + .12), e + .42), (0, p + .06); q = [a, (s * (h + .12), e + .66), (0, p + .3), c]; q = q if s < 0 else q[::-1]
        b.prism(q[::-1] if s < 0 else q[::-1], -.06, z + .08, 'stone'); b.box(s * (h - .35), e + .3, -.1, s * (h + .3), e + .62, z + .14, 'stone')
        n = [(s * h, e + .5, -.06), (0, p + .1, -.06), (0, p + .1, -1.5), (s * h, e + .5, -1.5)]; l = math.hypot(h, p - e); uv = [(0, 0), (0, l), (1.5, l), (1.5, 0)]
        b.face(n if s > 0 else n[::-1], 'roofdark', uv if s > 0 else uv[::-1]); b.face(n[::-1] if s > 0 else n, 'boards')
        for x in (.45, .8):  # buttresses on the outside
            x *= s * h; b.box(x - .28, 0, -.75, x + .28, e + 1.2, 0, 'brick'); b.face([(x - .32, e + 1.2, -.8), (x - .32, e + 1.9, 0), (x + .32, e + 1.9, 0), (x + .32, e + 1.2, -.8)], 'stone')
    for x, y, hh in ((-2.3, e + .55, .9), (0, e + .55, 1.25), (2.3, e + .55, .9)): lancet(b, x, y, .95, hh, z)
    c = e + 4.1; r = .78  # rose
    b.ring((0, c, z + .02), r + .1, .1, 'stone', 'z', 36); b.face([(r * math.cos(t), c + r * math.sin(t), z + .03) for t in (2 * math.pi * j / 36 for j in range(36))], 'win', [(.5 + .5 * math.cos(t), .5 + .5 * math.sin(t)) for t in (2 * math.pi * j / 36 for j in range(36))], col=(.3, .8, 1))
    for j in range(8): t = math.pi * j / 4; b.tube([(.2 * math.cos(t), c + .2 * math.sin(t), z + .05), (r * math.cos(t), c + r * math.sin(t), z + .05)], .03, 'stone', 6)
    b.ring((0, c, z + .05), .2, .04, 'stone', 'z', 18)
    b.box(-.05, p + .2, .05, .05, p + 1.25, .15, 'stone'); b.box(-.32, p + .78, .05, .32, p + .88, .15, 'stone')
    b.save('chapel_gable')


def radio_mast(H=22.0):
    """Self-supporting lattice mast: four legs that come together, red and white, with a ladder, two platforms and cables."""
    b = Build(43); n = 11; half = lambda y: 1.05 - .72 * min(1, y / H)
    b.box(-1.4, 0, -1.4, 1.4, .3, 1.4, 'concrete', 'd')
    c = ((1, 1), (1, -1), (-1, -1), (-1, 1)); y0 = .3
    for x, z in c: b.box(x * 1.05 - .2, .3, z * 1.05 - .2, x * 1.05 + .2, .36, z * 1.05 + .2, 'darkmetal')
    for i in range(n):
        a, t = y0 + (H - y0) * i / n, y0 + (H - y0) * (i + 1) / n; m = 'redpaint' if i % 2 == 0 else 'white'; p, q = half(a), half(t); th = .075 - .035 * i / n
        for k in range(4):
            (x, z), (u, v) = c[k], c[(k + 1) % 4]; mid = (a + t) / 2; o = half(mid)
            b.tube([(x * p, a, z * p), (x * q, t, z * q)], th, m, 6)
            b.tube([(x * p, a, z * p), (u * o, mid, v * o)], .024, m, 5, caps=False); b.tube([(u * o, mid, v * o), (x * q, t, z * q)], .024, m, 5, caps=False)
            b.tube([(x * q, t, z * q), (u * q, t, v * q)], .028, m, 5, caps=False); b.tube([(x * o, mid, z * o), (u * o, mid, v * o)], .018, m, 5, caps=False)
    # ladder inside with hoops, cable tray
    for s in (-.2, .2): b.tube([(s, .3, -.1), (s * .7, H, -.05)], .02, 'metal', 6)
    for i in range(int((H - .6) / .32)): y = .55 + i * .32; b.tube([(-.19, y, -.1), (.19, y, -.1)], .012, 'metal', 4, caps=False)
    for i in range(7): x = -.09 + i * .03; b.tube([(x + .32, .3, .12), (x * .5 + .12, H, .08)], .013, 'rubber', 5)
    for y in (11.3, H - .05):  # platforms with a rail
        r = half(y) + .5
        for g in range(9): x = -r + 2 * r * g / 8; b.box(x - .03, y, -r, x + .03, y + .035, r, 'metal')
        for k in range(4):
            (x, z), (u, v) = c[k], c[(k + 1) % 4]; b.tube([(x * r, y + .02, z * r), (u * r, y + .02, v * r)], .04, 'metal', 6)
            for d in (.55, 1.05): b.tube([(x * r, y + d, z * r), (u * r, y + d, v * r)], .02, 'metal', 6)
            b.tube([(x * r, y, z * r), (x * r, y + 1.05, z * r)], .025, 'metal', 6); b.tube([(x * half(y - 1), y - 1, z * half(y - 1)), (x * r, y, z * r)], .025, 'metal', 5)
    # fence of the mast foot and the cabinet with the lightning lead
    b.box(.55, .3, .85, 1.25, 1.75, 1.3, 'white'); b.box(.6, .4, 1.3, 1.2, 1.65, 1.32, 'metal'); b.box(1.1, .95, 1.32, 1.13, 1.1, 1.35, 'darkmetal')
    b.save('radio_mast')


def beach_hut(name, paint, seed):
    """Wooden hut for the day at the beach: painted boards, white edges, a veranda with a step."""
    b = Build(seed); w, d, e, p = 1.15, 2.5, 2.05, 2.85
    b.box(-w - .1, .1, -d, w + .1, .25, .9, 'boards')
    for x in (-w, w): b.box(x - .06, -.1, -d + .1, x + .06, .1, -d + .2, 'boards'); b.box(x - .06, -.1, .6, x + .06, .1, .7, 'boards')
    s = [(-w, .25), (w, .25), (w, e), (0, p), (-w, e)]; b.prism(s, -d, 0, paint)
    for i in range(1, 9): y = .25 + i * .22; b.box(-w - .008, y, -d - .008, w + .008, y + .012, .008, 'darkmetal', 'td')
    for x in (-w, w): b.box(x - .05, .25, -.02, x + .05, e, .04, 'white')
    l = math.hypot(w + .2, p - e + .14)
    for k in (-1, 1):
        q = [(k * (w + .2), e - .12, .45), (k * (w + .2), e - .12, -d - .15), (0, p + .04, -d - .15), (0, p + .04, .45)]; uv = [(0, 0), (3, 0), (3, l), (0, l)]
        b.face(q if k > 0 else q[::-1], 'corrugated', uv if k > 0 else uv[::-1]); b.face([(x, y - .05, z) for x, y, z in (q[::-1] if k > 0 else q)], 'white')
        b.prism([(0, p - .14), (0, p + .05), (k * (w + .2), e - .1), (k * (w + .2), e - .28)][::k], .43, .48, 'white')
    b.box(-.45, .25, 0, .45, 2.0, .05, 'white'); b.box(.02, .3, .05, .4, 1.95, .07, paint); b.box(-.4, .3, .05, -.02, 1.95, .07, paint)
    for x in (-.24, .2): b.window(x - .12, 1.25, x + .14, 1.75, .19, 1, 2, sill=False, t=.03, frame='white')
    for x in (-w, w): b.tube([(x, .25, .85), (x, 1.05, .85)], .03, 'white', 6); b.tube([(x, 1.05, .85), (x, 1.05, 0)], .03, 'white', 6)
    b.box(-.5, -.02, .9, .5, .12, 1.25, 'boards'); b.save(name)


def lifeboat():
    """Small rescue boat on its launching trailer."""
    b = Build(46); n = 12; L = 6.4
    X = lambda t: 1.05 * (1 if t < .55 else math.sqrt(max(.0, 1 - ((t - .55) / .46) ** 2)))
    for s in (-1, 1):  # round float all the way to the bow
        path = [(s * X(i / n) * .98, 1.35 + .35 * max(0, i / n - .5) ** 1.5, -L / 2 + L * i / n) for i in range(n + 1)]; b.tube(path, .27, 'orange', 12); b.tube([(x + s * .27, y, z) for x, y, z in path], .03, 'rubber', 6)
    for i in range(n):  # hull and floor
        a, c = i / n, (i + 1) / n; z0, z1 = -L / 2 + L * a, -L / 2 + L * c; k0, k1 = .68 + .5 * max(0, a - .6) ** 1.5, .68 + .5 * max(0, c - .6) ** 1.5
        for s in (-1, 1): q = [(0, k0, z0), (s * X(a), 1.2, z0), (s * X(c), 1.2, z1), (0, k1, z1)]; b.face(q if s < 0 else q[::-1], 'hull')
        b.face([(-X(a), 1.25, z0), (-X(c), 1.25, z1), (X(c), 1.25, z1), (X(a), 1.25, z0)], 'deck')
    b.face([(0, .68, -L / 2), (-1.05, 1.2, -L / 2), (-1.05, 1.5, -L / 2), (1.05, 1.5, -L / 2), (1.05, 1.2, -L / 2)], 'hull')
    b.box(-.35, 1.25, -.5, .35, 2.15, .15, 'white'); b.face([(-.35, 2.15, .15), (.35, 2.15, .15), (.3, 2.6, -.1), (-.3, 2.6, -.1)], 'win', WIN, col=(.2, .2, 0)); b.box(-.28, 1.25, -1.6, .28, 1.75, -.8, 'rubber')
    for s in (-.4, .4): b.box(s - .17, 1.5, -3.55, s + .17, 2.25, -3.05, 'darkmetal'); b.tube([(s, 1.5, -3.4), (s, .6, -3.5)], .07, 'darkmetal', 8)
    for s in (-.8, .8): b.tube([(s, 1.5, -2.5), (s * .8, 2.9, -2.5)], .035, 'metal', 8)
    b.tube([(-.64, 2.9, -2.5), (.64, 2.9, -2.5)], .035, 'metal', 8); b.cyl(0, 2.9, -2.5, .06, .16, 'orange', 10)
    for s in (-.75, .75): b.tube([(s, .5, -2.9), (s, .5, 1.6), (0, .5, 4.2)], .06, 'metal', 8); b.ring((s * 1.5, .36, -1.1), .25, .12, 'rubber', 'x', 20); b.tube([(s * 1.35, .36, -1.1), (s * 1.6, .36, -1.1)], .15, 'metal', 12)
    for z in (-2.5, -1.1, .9): b.tube([(-1.1 if z == -1.1 else -.75, .46, z), (1.1 if z == -1.1 else .75, .46, z)], .05, 'metal', 8)
    for s in (-.5, .5): b.box(s - .08, .5, -2.6, s + .08, .95, 1.2, 'boards')
    b.cyl(0, 0, 3.7, .05, .5, 'metal', 8); b.save('lifeboat')


chapel_tower(); chapel_gable(); radio_mast(); lifeboat()
for k, (nm, c) in enumerate((('beach_hut_a', 'hull'), ('beach_hut_b', 'redpaint'), ('beach_hut_c', 'paint'))): beach_hut(nm, c, 50 + k)
