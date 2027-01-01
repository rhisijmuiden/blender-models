"""The van for outside broadcasts, in the colours of the station, with the satellite dish and the antennas for its roof. No real make.

The van stands with its nose to the front (-Y); 6 m long, 2.1 m wide over the mirrors, 2.7 m high with the rack.
"""
import math
from kit import rounded
from studio import TEAL, CORAL, VIOLET
from tvstudio import emblem

BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'; CHROME = '#c6cbd6'; PAINT = '#eef0f5'; INDIGO = '#232a52'; GLASS = '#121826'
Y0, Y1 = -2.97, 2.95; AX = (-2.06, 1.62); ZW = .355; ARCH = .445; ZB = .30; WB = .955


def _ip(P, x):
    """Value on a smooth line through points (x, value)."""
    if x <= P[0][0]:
        return P[0][1]
    for i, ((a, va), (b, vb)) in enumerate(zip(P, P[1:])):
        if x <= b:
            t = (x - a) / (b - a); s = lambda j: (P[j + 1][1] - P[j - 1][1]) / (P[j + 1][0] - P[j - 1][0]) if 0 < j < len(P) - 1 else (P[min(j + 1, len(P) - 1)][1] - P[max(j - 1, 0)][1]) / (P[min(j + 1, len(P) - 1)][0] - P[max(j - 1, 0)][0])
            m0, m1 = s(i) * (b - a), s(i + 1) * (b - a); return (2 * t ** 3 - 3 * t * t + 1) * va + (t ** 3 - 2 * t * t + t) * m0 + (-2 * t ** 3 + 3 * t * t) * vb + (t ** 3 - t * t) * m1
    return P[-1][1]


TOP = [(-2.97, .96), (-2.93, 1.03), (-2.84, 1.09), (-2.62, 1.16), (-2.34, 1.235), (-2.22, 1.32), (-2.00, 1.58), (-1.72, 1.925), (-1.54, 2.13), (-1.38, 2.25), (-1.15, 2.315), (-.7, 2.34), (.4, 2.35), (2.6, 2.34), (2.88, 2.325), (2.95, 2.29)]
WID = [(-2.97, .800), (-2.94, .855), (-2.86, .905), (-2.66, .938), (-2.3, .950), (-1.5, WB), (2.6, WB), (2.89, .950), (2.95, .925)]


def top(y):
    return _ip(TOP, y)


def half(y, z):
    """Half width of the body at a height; the sides lean in above the belt line."""
    return _ip(WID, y) - .115 * max(0, (z - 1.15) / 1.2) ** 1.5 - .018 * max(0, (.62 - z) / .3) ** 2


def low(y):
    """Lower edge of the sides, with the wheel arches cut out."""
    for a in AX:
        if abs(y - a) < ARCH:
            return max(ZB, ZW + math.sqrt(ARCH ** 2 - (y - a) ** 2))
    return ZB


def _section(y):
    zt = top(y); r = min(.17, (zt - .80) * .42); zs = zt - r; zb = low(y); P = [(half(y, zb + (zs - zb) * i / 9), zb + (zs - zb) * i / 9) for i in range(10)]; X = P[-1][0]
    P += [(X - r * (1 - math.cos(t)), zs + r * .92 * math.sin(t)) for t in [i * math.pi / 14 for i in range(1, 7)]]; xe, ze = P[-1]
    return P + [(xe * (1 - k), ze + (zt - ze + .012) * (1 - (1 - k) ** 2)) for k in (.2, .45, .72, 1)]


def side(m, s, y0, y1, z0, z1, off, mat, c, ny=12, nz=6, lean=0):
    """Patch that follows the side of the body; y and z may be functions of the other one."""
    F = lambda q, t: q(t) if callable(q) else q

    def f(u, v):
        y = F(y0, v) + (F(y1, v) - F(y0, v)) * u; z = F(z0, y) + (F(z1, y) - F(z0, y)) * v; y += lean * (z - .3); return (s * (half(y, z) + off), y, z)
    m.surf(f, ny, nz, mat, c, flip=s < 0)


def line(m, s, pts, off=.0045, r=.0045, c='#4a5064'):
    """Gap between two panels along points (y, z)."""
    m.tube([(s * (half(y, z) + off - r * .6), y, z) for y, z in pts], r, 'dark', c, 5, caps=False)


def _wheel(m, s, y):
    with m.face(s * (WB - .030), y, ZW, 'x' if s > 0 else '-x'):
        m.lathe([(.20, -.21), (.315, -.21), (.350, -.19), (ZW, -.16), (ZW, -.055), (.350, -.022), (.315, 0), (.250, .004), (.235, -.006)], mat='rubber', c='#15171f', n=36, sharp=50)
        for i in range(3):
            m.ring(ZW - .001, .0035, 0, 0, -.075 - i * .032, 'z', 'rubber', '#05060a', 36, 4)
        m.lathe([(.237, -.008), (.226, -.018), (.214, -.060), (.120, -.046), (.085, -.016), (.066, -.010), (0, -.010)], mat='metal', c='#dfe2e8', n=30, sharp=40)
        for i in range(10):
            t = math.radians(i * 36); m.prism([(math.cos(t + a) * r, math.sin(t + a) * r) for r, a in ((.200, -.10), (.200, .10), (.135, .09), (.135, -.09))], .002, 0, 0, -.0565, 'dark', '#15171f', 0, bottom=False)
        for i in range(5):
            t = math.radians(i * 72 + 10); m.cyl(.011, .012, math.cos(t) * .050, math.sin(t) * .050, -.012, 'z', 'chrome', '#8d94a4', .002, 6)
        m.cyl(.026, .010, 0, 0, -.011, 'z', 'satin', VIOLET, .004, 20)


def make_obvan(m):
    m.look.glow = '#fff1d2'; m.look.glow_k = 1.3; ys = sorted(set([-2.97, -2.96, -2.94, -2.90, -2.84, -2.74, -2.62, -2.5, -2.34, -2.27, -2.16, -2.05, -1.9, -1.78, -1.64, -1.54, -1.44, -1.34, -1.2, -1.0, -.75, -.4, 0, .4, .8, 1.1, 2.1, 2.35, 2.6, 2.8, 2.88, 2.92, 2.95] + [round(a + ARCH * k, 4) for a in AX for k in (-1.0001, -.9999, -.96, -.88, -.76, -.6, -.42, -.22, 0, .22, .42, .6, .76, .88, .96, .9999, 1.0001)])); S = [_section(y) for y in ys]; n = len(S[0])

    def body(u, v):
        j = round(v * (len(ys) - 1)); i = round(u * (2 * n - 2)); x, z = S[j][i] if i < n else S[j][2 * n - 2 - i]; return (-x if i < n else x, ys[j], z)
    m.surf(body, 2 * n - 2, len(ys) - 1, 'plastic', PAINT)
    # closed front and back, floor, dark wheel wells
    for j, y, ax in ((0, Y0, '-y'), (-1, Y1, 'y')):
        O = [(x, z) for x, z in S[j]]; k = -1 if ax == 'y' else 1; P = [(k * x, z) for x, z in O] + [(-k * x, z) for x, z in O[::-1][1:]]; m.prism(P, .004, 0, y + (.0035 if ax == '-y' else -.0035), 0, 'plastic', PAINT, 0, ax, bottom=False)
    m.box(1.44, 5.70, .30, 0, 0, .30, 'dark', '#0c0d12', .01); m.box(1.42, 5.5, .34, 0, 0, .55, 'dark', '#0c0d12', 0)
    for a in AX:
        for s in (-1, 1):
            _wheel(m, s, a); m.tube([(s * (half(a, .8) + .006), a + ARCH * math.cos(t), ZW + ARCH * math.sin(t)) for t in [math.radians(-7 + i * 194 / 18) for i in range(19)]], .016, 'dark', '#2a2e3b', 7, flat=1.4)
    # lower band in indigo, sweeping stripes that rise to the back
    gaps = (Y0 + .07, AX[0] - ARCH, AX[0] + ARCH, AX[1] - ARCH, AX[1] + ARCH, Y1 - .05)
    belt = lambda y: .80 + .20 * max(0, min(1, (y + 1.6) / 4.2)) ** 1.6
    for s in (-1, 1):
        side(m, s, Y0 + .075, Y1 - .05, lambda y: max(low(y), ZB), belt, .0022, 'satin', INDIGO, 90, 5)
        for o, h, c in ((.004, .085, TEAL), (.104, .045, VIOLET), (.162, .020, CORAL)):
            side(m, s, Y0 + .085, Y1 - .05, lambda y, o=o: belt(y) + o * (.5 + .5 * (y + 3) / 6), lambda y, o=o, h=h: belt(y) + (o + h) * (.5 + .5 * (y + 3) / 6), .0026, 'satin', c, 60, 1)
        # slanted bars that end the stripes at the back
        for i, (w, c) in enumerate(((.34, VIOLET), (.15, TEAL), (.07, CORAL))):
            y = (1.62, 2.03, 2.24)[i]; side(m, s, y, y + w, 1.235, 2.10, .0024, 'satin', c, 3, 8, lean=.34)
        z = ZB + .02
        for a, b in ((gaps[2] + .03, gaps[3] - .03), (gaps[4] + .03, gaps[5] - .02)):
            m.tube([(s * (half(a, z) + .004), a, z), (s * (half(b, z) + .004), b, z)], .020, 'dark', GRAPH, 8)
        side(m, s, gaps[2] + .03, gaps[3] - .03, .555, .605, .014, 'dark', GRAPH, 14, 1); side(m, s, gaps[2] + .03, gaps[3] - .03, .604, .606, .008, 'dark', GRAPH, 14, 1)
        # station mark in a ring on the closed side
        x = half(.15, 1.55) + .004; yl = .15 if s > 0 else .95
        with m.at(s * x, yl, 1.56, rz=90 * s), m.at(rx=-7):
            m.cyl(.300, .006, 0, .004, 0, '-y', 'satin', INDIGO, .002, 56); m.ring(.300, .012, 0, -.002, 0, '-y', 'satin', TEAL, 56, 7); emblem(m, 0, .010, .05, .215, 'satin', '#ffffff')
        for i, (w, c) in enumerate(((.62, INDIGO), (.44, '#7f88a8'))):
            z = 1.62 - i * .125
            for k in range(3):
                l = w * (.42, .24, .30)[k]; yy = .56 + sum((w * q + .035) for q in (.42, .24, .30)[:k]); side(m, s, yy, yy + l, z - (.030, .020)[i], z + (.030, .020)[i], .0026, 'satin', c, 2, 1) if s > 0 else side(m, s, .53 - (yy - .56) - l, .53 - (yy - .56), z - (.030, .020)[i], z + (.030, .020)[i], .0026, 'satin', c, 2, 1)
        # front door: window, gaps, handle, mirror, step
        zt = lambda y: min(1.985, top(y) - .205); side(m, s, -1.975, -.83, 1.205, lambda y: max(1.21, zt(y)), .0035, 'glossdark', GLASS, 24, 8); side(m, s, -1.60, -1.575, 1.20, lambda y: zt(y) + .005, .006, 'dark', GRAPH, 1, 6)
        yq = [(-1.975, 1.205)] + [(-1.975 + i * 1.145 / 14, max(1.21, zt(-1.975 + i * 1.145 / 14))) for i in range(15)] + [(-.83, 1.205), (-1.975, 1.205)]; line(m, s, yq, .003, .008, '#15171f')
        line(m, s, [(-.755, .62), (-.755, 1.2), (-.755, 2.02), (-.80, 2.075), (-1.2, 2.07), (-1.44, 1.99)]); line(m, s, [(-1.60, .74), (-1.68, .90), (-1.70, 1.15)]); line(m, s, [(-.755, .62), (-1.50, .615)])
        for y, z in ((-.94, 1.10),):
            m.box(.012, .190, .060, s * (half(y, z) + .001), y, z - .030, 'dark', GRAPH, .010, 1); m.tube([(s * (half(y, z) + q), y + d, z) for d, q in ((-.085, .002), (-.065, .030), (.065, .030), (.085, .002))], .012, 'dark', BLACK, 8)
        with m.at(s * .955, -1.80, 1.235):
            m.tube([(-s * .030, .06, .0), (s * .020, .03, .03), (s * .040, .0, .08)], .018, 'dark', BLACK, 8); m.box(.100, .085, .270, s * .043, 0, .055, 'dark', GRAPH, .030, 2); m.quad(.080, .225, s * .043, .0432, .190, 'y', 'chrome', c='#c9dbe4'); m.box(.05, .006, .016, s * .055, -.0425, .12, 'Glow', b=.002)
        m.box(.012, .07, .032, s * (half(-2.44, .93) + .001), -2.44, .915, 'Glow', b=.004)
        # fuel flap or power inlet, hatch with sockets, side marks
        line(m, s, [(.62, .70), (.62, 1.02), (1.06, 1.02), (1.06, .70), (.62, .70)]); m.box(.014, .060, .020, s * (half(.84, .76) + .002), .84, .740, 'chrome', CHROME, .004)
        for y in (-.35, .9, 2.45):
            m.box(.010, .070, .022, s * (half(y, .50) + .003), y, .49, 'Led', b=.003, led='amber')
    # sliding door with its rail on the passenger side; on the other side a closed awning under the roof
    line(m, 1, [(-.70, .62), (-.70, 2.06), (.56, 2.06), (.56, .62), (-.70, .62)]); m.tube([(half(y, 1.18) + .003, y, 1.18) for y in (.58, 1.2, 1.8, 2.35)], .014, 'dark', GRAPH, 7); m.box(.012, .060, .190, half(-.60, 1.12) + .001, -.60, 1.02, 'dark', GRAPH, .010, 1); m.tube([(half(-.6, 1.1) + q, -.60, z) for z, q in ((1.035, .002), (1.055, .030), (1.175, .030), (1.195, .002))], .012, 'dark', BLACK, 8)
    m.box(.10, .95, .030, .90, -.07, .245, 'metal', '#8d94a4', .008)
    for i in range(6):
        m.box(.075, .012, .003, .905, -.42 + i * .14, .274, 'rubber', '#15171d', 0)
    m.cyl(.058, 2.30, -.845, -.55, 2.165, 'y', 'satin', '#e3e6ee', .012, 20, bottom=True)
    for y in (-.55, .6, 1.72):
        m.box(.030, .05, .10, -.835, y, 2.12, 'dark', GRAPH, .006)
    # windscreen on the slope, wipers, bonnet lines
    wy0, wy1 = -2.215, -1.475; gx = lambda y: half(y, top(y) - .15) - .135

    def screen(off, k):
        def f(u, v):
            y = wy0 + (wy1 - wy0) * v; x = (u * 2 - 1) * gx(y) * k; d = (top(y + .01) - top(y - .01)) / .02; l = math.hypot(d, 1); return (x, y - off * d / l, top(y) + .012 - .035 * (abs(x) / gx(y)) ** 3 + off / l)
        return f
    m.surf(screen(.008, 1.02), 16, 14, 'glossdark', GLASS); m.surf(screen(.0045, 1.07), 16, 14, 'dark', BLACK)
    for x, e in ((-.62, .10), (.10, .74)):
        g = lambda x, y, o: (x, y, top(y) + .012 + o); m.tube([g(x, -2.25, .010), g(x + .10, -2.17, .024), g((x + e) / 2, -2.10, .022)], .008, 'dark', BLACK, 6); m.tube([g(x - .02, -2.135, .020), g((x + e) / 2, -2.10, .018), g(e + .02, -2.065, .018)], .006, 'rubber', '#05060a', 5)
    for s in (-1, 1):
        m.tube([(s * .70, -2.87, top(-2.87) - .016), (s * .735, -2.62, top(-2.62) - .012), (s * .76, -2.30, top(-2.3) - .010)], .0045, 'dark', '#4a5064', 5); m.tube([(s * .26, -2.84, top(-2.84) + .008), (s * .33, -2.34, top(-2.34) + .008)], .010, 'plastic', PAINT, 6, flat=2)
    m.box(1.30, .050, .012, 0, -2.285, top(-2.285) - .008, 'dark', BLACK, .004)
    # nose: grille, lamps that reach round the corner, bumper, blank number plate
    f = Y0; m.prism(rounded(1.02, .200, .05, 5), .010, 0, f, .79, 'dark', BLACK, .003, '-y')
    for i in range(4):
        m.box(.96, .016, .014, 0, f - .009, .715 + i * .042, 'chrome' if i == 3 else 'dark', CHROME if i == 3 else '#3a3f4f', .004)
    emblem(m, 0, f - .004, .835, .070, 'chrome', '#eef0f6')
    for s in (-1, 1):
        m.prism([(s * x, z) for x, z in (((.50, .745), (.79, .775), (.80, .925), (.60, .895)) if s > 0 else ((.60, .895), (.80, .925), (.79, .775), (.50, .745)))], .014, 0, f + .004, 0, 'glossdark', '#1b2030', .004, '-y', sharp=20)
        for x, r in ((.615, .040), (.715, .046)):
            m.cyl(r, .005, s * x, f - .0095, .830, '-y', 'chrome', '#8d94a4', .001, 24); m.cyl(r * .80, .004, s * x, f - .0140, .830, '-y', 'Glow', b=.001, n=20)
        m.box(.20, .006, .010, s * .665, f - .010, .895, 'Glow', b=.002, rot=(0, -s * 9, 0)); m.box(.022, .012, .09, s * .783, f - .002, .80, 'Led', b=.003, led='amber')
    bump = lambda z0, z1, d, W: m.prism([(-W, 0), (-W, -.16), (-W * .93, -.23 - d), (-W * .55, -.262 - d), (W * .55, -.262 - d), (W * .93, -.23 - d), (W, -.16), (W, 0)], z1 - z0, 0, f + .235, z0, 'dark', GRAPH, .018, sharp=25)
    bump(.29, .58, .0, .945); bump(.583, .640, -.020, .90); m.box(.90, .012, .10, 0, f - .028, .36, 'dark', '#05060a', .004)
    for i in range(3):
        m.box(.88, .006, .008, 0, f - .035, .378 + i * .028, 'dark', '#4a5064', .001)
    for s in (-1, 1):
        m.cyl(.042, .010, s * .66, f - .006, .44, '-y', 'chrome', '#8d94a4', .002, 20); m.cyl(.034, .006, s * .66, f - .015, .44, '-y', 'Glow', b=.001, n=18)
    m.box(.52, .008, .11, 0, f - .034, .475, 'satin', '#e3b43a', .004); m.box(.50, .002, .09, 0, f - .0425, .485, 'satin', '#f2c65a', 0)
    for i in range(3):
        m.box(.09, .0015, .035, -.14 + i * .14, f - .044, .512, 'dark', '#2a2e3b', 0)
    # back: two doors with windows, hinges, handle, lamps, bumper with a step, ladder, reversing camera
    b = Y1; m.box(.006, .006, 1.55, 0, b + .001, .62, 'dark', '#4a5064', 0)
    for s in (-1, 1):
        m.tube([(s * .80, b + .001, .62), (s * .79, b + .001, 1.3), (s * .745, b + .001, 2.02), (s * .70, b + .001, 2.13), (s * .02, b + .001, 2.17)], .0045, 'dark', '#4a5064', 5); m.prism(rounded(.56, .50, .06, 5), .008, s * .375, b, 1.70, 'glossdark', GLASS, .002, 'y'); m.box(.50, .010, .006, s * .375, b + .006, 1.46, 'chrome', CHROME, .002)
        for z in (.80, 1.30, 1.95):
            m.cyl(.014, .10, s * (.815 - .06 * max(0, z - 1.3)), b + .006, z, 'z', 'dark', GRAPH, .003, 10)
        m.box(.095, .030, .46, s * .852, b - .006, .82, 'glossdark', '#3a0f16', .008, 1)
        for z, c in ((.84, 'red'), (.98, 'white'), (1.05, 'amber'), (1.14, 'red')):
            m.box(.066, .004, (.12, .05, .07, .12)[('red', 'white', 'amber').index(c) if z < 1.1 else 3], s * .852, b + .010, z, 'Led', b=.002, led=c)
        m.box(.58, .0016, .30, s * .375, b + .0045, .98, 'satin', (TEAL, VIOLET)[s > 0], 0); m.box(.58, .0016, .05, s * .375, b + .0045, 1.30, 'satin', CORAL, 0); m.box(.58, .0016, .28, s * .375, b + .0045, .66, 'satin', INDIGO, 0)
    m.box(.035, .024, .20, .055, b + .012, 1.05, 'dark', BLACK, .008, 1); m.cyl(.011, .004, .055, b + .024, 1.09, 'y', 'chrome', CHROME, .001, 12); m.box(1.72, .13, .20, 0, b - .030, .33, 'dark', GRAPH, .020, 2); m.box(1.30, .09, .010, 0, b - .016, .530, 'rubber', '#3a3f4f', .002); m.box(.52, .006, .11, 0, b + .036, .375, 'satin', '#e3b43a', .002)
    for i in range(3):
        m.box(.09, .0015, .035, -.14 + i * .14, b + .0395, .412, 'dark', '#2a2e3b', 0)
    m.box(.16, .04, .04, 0, b - .01, 2.215, 'dark', BLACK, .010, 1); m.cyl(.010, .005, 0, b + .010, 2.235, 'y', 'glossdark', '#2a2358', .001, 12); m.box(.36, .016, .020, -.45, b - .006, 2.195, 'Led', b=.004, led='red')
    for x in (.40, .70):
        m.tube([(x, b + .008, .70), (x, b + .036, .74), (x, b + .036, 2.22), (x, b + .010, 2.45), (x, b - .10, 2.515)], .013, 'metal', STEEL, 8)
    for i in range(6):
        m.bar((.40, b + .036, .86 + i * .26), (.70, b + .036, .86 + i * .26), .010, 'metal', STEEL, 8)
    # roof: rack with slatted deck, cooling unit, folded mast, lamps, marker lights
    zr = 2.50
    for s in (-1, 1):
        m.tube([(s * .70, -.92, 2.37), (s * .70, -.86, zr + .05), (s * .70, 0, zr + .07), (s * .70, 2.60, zr + .07), (s * .70, 2.68, zr), (s * .70, 2.70, 2.36)], .019, 'dark', GRAPH, 9, 2); m.bar((s * .70, -.84, zr), (s * .70, 2.66, zr), .014, 'dark', GRAPH, 8)
        for y in (-.5, .3, 1.1, 1.9, 2.5):
            m.box(.050, .09, zr - 2.300, s * .70, y, 2.300, 'dark', GRAPH, .006); m.bar((s * .70, y, zr), (s * .70, y, zr + .07), .010, 'dark', GRAPH, 7)
    m.tube([(-.70, -.87, zr + .055), (0, -.93, zr + .055), (.70, -.87, zr + .055)], .019, 'dark', GRAPH, 9)
    for i in range(14):
        m.box(1.38, .105, .022, 0, -.72 + i * .255, zr - .012, 'metal', '#9aa0ac', .004)
    for i in range(4):
        m.cyl(.055, .050, -.48 + i * .32, -.935, zr + .005, '-y', 'dark', BLACK, .008, 20, bottom=True); m.cyl(.045, .006, -.48 + i * .32, -.983, zr + .005, '-y', 'Glow', b=.002, n=18)
    m.box(.66, .56, .15, .22, .36, zr + .010, 'satin', '#e9ecf2', .030, 2); m.fan(.17, .22, .36, zr + .1605, 'z', 9, '#3a3f4f', guard_c='#8d94a4'); m.vents(.50, .08, .22, .08, zr + .085, 10, '-y')
    m.cyl(.040, 1.95, -.52, .55, zr + .055, 'y', 'metal', STEEL, .006, 18, bottom=True); m.cyl(.052, .09, -.52, .52, zr + .055, 'y', 'dark', BLACK, .008, 18, bottom=True); m.cyl(.052, .06, -.52, 2.44, zr + .055, 'y', 'satin', CORAL, .008, 18, bottom=True)
    for y in (.75, 1.5, 2.25):
        m.box(.11, .040, .06, -.52, y, zr + .008, 'dark', GRAPH, .006)
    # round base plates for the dish and the antennas, with a cable gland
    for x, y, r in ((.14, 1.66, .30), (.10, -.42, .17)):
        m.box(r * 2.1, r * 2.1, .010, x, y, zr + .010, 'metal', '#8d94a4', .003); m.cyl(r * .97, .010, x, y, zr + .020, mat='dark', c=GRAPH, n=36, b=.003)
        for i in range(4):
            t = math.radians(45 + i * 90); m.cyl(.012, .010, x + math.cos(t) * r * 1.28, y + math.sin(t) * r * 1.28, zr + .019, mat='chrome', c=CHROME, n=6, b=.002)
    m.cable([(.14, 1.30, zr + .03), (.10, 1.10, zr + .03), (-.20, .85, zr + .03), (-.22, .2, zr + .03), (.0, -.18, zr + .03)], .012, BLACK, 7); m.cyl(.035, .04, -.22, .40, zr + .008, mat='dark', c=BLACK, n=16, b=.01)
    m.place('slot_dish', .14, 1.66, zr + .030, 0); m.place('slot_modem', .10, -.42, zr + .030, 0)


def make_vandish(m):
    """Dish on a turntable, tilted upwards; it looks to the front (-Y) and folds down on its arm."""
    m.lathe([(0, 0), (.265, 0), (.270, .006), (.270, .050, 1), (.255, .066), (.20, .072), (0, .072)], mat='dark', c='#2a2e3b', n=44, sharp=50); m.ring(.2705, .004, z=.030, mat='Led', n=44, m=5, led='teal'); m.lathe([(.18, .070), (.175, .115, 1), (.165, .125), (0, .125)], mat='satin', c='#e9ecf2', n=40); m.box(.16, .18, .09, 0, .12, .070, 'satin', '#e9ecf2', .016, 2)
    for s in (-1, 1):
        ax = 'x' if s > 0 else '-x'; m.prism([(-.09, .11), (-.035, .37), (.035, .37), (.11, .11)], .030, s * .125 - .015, 0, 0, 'satin', '#e9ecf2', .008, 'x', sharp=25); m.cyl(.052, .018, s * .138, 0, .345, ax, 'dark', GRAPH, .004, 26); m.cyl(.026, .004, s * .156, 0, .345, ax, 'satin', VIOLET, .001, 20)
    m.cyl(.030, .24, -.12, 0, .345, 'x', 'metal', STEEL, n=20); m.bar((.06, .13, .15), (.06, .165, .37), .016, 'chrome', CHROME, 12); m.bar((.06, .12, .12), (.06, .145, .26), .024, 'dark', BLACK, 12); el = 34; R = .56; F = .46
    with m.at(0, 0, .345, rx=-el):
        # bowl: paraboloid seen from the front and the back, rolled edge, ribs
        D = .10; g = lambda r: r * r / (4 * F); P = [(R * i / 12, g(R * i / 12) - D) for i in range(13)]; off = .10 + D
        m.lathe([(r, h) for r, h in P[::-1]], 0, -off + .06, .18, '-y', 'satin', '#f1f3f7', 52); m.lathe([(r, h - .008) for r, h in P], 0, -off + .06, .18, '-y', 'satin', '#dfe3ea', 52); yc = -off + .06; m.ring(R, .009, 0, yc - P[-1][1], .18, '-y', 'satin', '#dfe3ea', 52, 7); zc = .18
        for r in (.20, .38):
            m.ring(r, .0016, 0, yc - g(r) + D - .0005, zc, '-y', 'satin', '#c3c8d2', 44, 4)
        m.cyl(.15, .05, 0, yc + D + .008, zc, 'y', 'metal', '#8d94a4', .010, 30)
        for i in range(8):
            t = math.radians(i * 45 + 22); d = (math.cos(t), math.sin(t)); m.tube([(d[0] * q, yc + D - g(q) + .018, zc + d[1] * q) for q in (.12, .24, .36, .49)], .009, 'metal', '#8d94a4', 7)
        m.box(.14, .10, .16, 0, .01, -.02, 'dark', GRAPH, .012, 1); m.box(.12, .06, .20, 0, .0, .08, 'dark', GRAPH, .012, 1)
        # feed on three arms in front of the bowl
        fy = yc + D - F
        for a in (-90, 30, 150):
            t = math.radians(a); m.bar((math.cos(t) * R * .97, yc + D - g(R * .97), zc + math.sin(t) * R * .97), (math.cos(t) * .035, fy, zc + math.sin(t) * .035), .0085, 'metal', STEEL, 8)
        m.lathe([(.048, -.040), (.052, -.030), (.030, .010), (.030, .050, 1), (.040, .055), (.040, .120, 1), (.034, .126), (0, .126)], 0, fy, zc, '-y', 'dark', GRAPH, 26, sharp=40); m.ring(.0405, .004, 0, fy - .085, zc, '-y', 'satin', CORAL, 26, 6);  m.cyl(.045, .003, 0, fy + .038, zc, 'y', 'satin', '#e9ecf2', .001, 24)
        m.cable([(0, fy - .05, zc - .03), (0, fy + .02, zc - .07), (0, yc + D - g(.5) - .03, zc - R * .92), (.02, yc + D + .02, zc - R * .80), (.03, .05, zc - .25)], .005)
    m.cable([(.10, .20, .11), (.16, .26, .05), (.19, .285, .006), (.10, .30, .006)], .008)


def make_vanmodem(m):
    """Box that sends the picture over several mobile networks, with four flat antennas on a short mast."""
    m.cyl(.155, .010, mat='dark', c=GRAPH, n=36, b=.003, bottom=True); m.box(.22, .20, .12, 0, 0, .010, 'satin', '#e9ecf2', .022, 2); m.vents(.14, .05, 0, -.1005, .085, 8, '-y')
    for i in range(6):
        m.led(-.055 + i * .022, -.1005, .040, '-y', .0045, ('green', 'green', 'teal', 'blue', 'amber', 'green')[i])
    for s in (-1, 1):
        m.box(.006, .10, .05, s * .112, 0, .045, 'satin', VIOLET, .002)
    m.cyl(.020, .40, 0, 0, .125, mat='metal', c=STEEL, n=18, b=.002); m.cyl(.034, .035, 0, 0, .128, mat='dark', c=BLACK, n=20, b=.005); m.cyl(.030, .030, 0, 0, .505, mat='dark', c=BLACK, n=20, b=.005)
    for i in range(4):
        t = math.radians(45 + 90 * i)
        with m.at(0, 0, .30, rz=math.degrees(t)):
            m.box(.032, .060, .014, 0, -.040, .03, 'dark', GRAPH, .003); m.box(.032, .060, .014, 0, -.040, .15, 'dark', GRAPH, .003)
            with m.at(0, -.085, .10, rx=-5):
                m.box(.115, .030, .27, 0, 0, -.135, 'satin', '#f4f5fb', .012, 2); m.box(.075, .002, .012, 0, -.0155, .085, 'satin', (TEAL, VIOLET, TEAL, VIOLET)[i], 0); m.cable([(.02, 0, -.135), (.02, .02, -.17), (.01, .07, -.19)], .0035, n=6)
    for x, y, h in ((-.085, .075, .42), (.085, .075, .42)):
        m.cyl(.011, .05, x, y, .128, mat='dark', c=BLACK, n=12, b=.003); m.lathe([(.0065, .17), (.0045, h), (0, h + .006)], x, y, 0, mat='rubber', c='#1c1f29', n=10); m.ball(.0075, x, y, h + .004, 'satin', CORAL, 10)
    m.lathe([(.024, .535), (.024, .555, 1), (.016, .570), (0, .574)], mat='OnAir', n=20)
    m.cable([(.06, .10, .05), (.08, .135, .03), (.05, .148, .014), (-.05, .148, .014)], .006)
