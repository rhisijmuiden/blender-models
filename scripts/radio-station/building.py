"""Parts of the building: doors, wall panel, live lamp, and the headphones people wear."""
import math
import tex
from kit import rounded, region
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN

BLACK = '#14161e'; STEEL = '#c3c8d2'; W = .90; HX = -.452


def _lever(m, x, z, side, t, c='#c6cbd6', sgn=-1):
    """Plate, lever and key hole on one side of a leaf; side -1 = front."""
    ax = '-y' if side < 0 else 'y'; y = side * t / 2
    m.prism(rounded(.040, .20, .016, 5), .004, x, y, z - .02, 'chrome', c, .0015, ax); m.cyl(.011, .030, x, y + side * .003, z, ax, 'chrome', c, .002, 18); m.tube([(x, y + side * .030, z), (x, y + side * .046, z), (x + sgn * .020, y + side * .050, z), (x + sgn * .125, y + side * .048, z)], .0088, 'chrome', c, 12, 4); m.cyl(.008, .003, x, y + side * .003, z - .075, ax, 'chrome', '#8d94a4', .001, 16); m.box(.0025, .002, .009, x, y + side * .0065, z - .0795, 'dark', '#05060a', 0)


def _hinges(m, t, zs, c):
    for z in zs:
        m.cyl(.009, .10, HX - .003, -t / 2 - .006, z, 'z', 'chrome', c, .002, 16, bottom=True)
        for k in (.033, .066):
            m.ring(.0091, .0008, HX - .003, -t / 2 - .006, z + k, mat='dark', c='#2a2e3b', n=16, m=4)
        m.box(.035, .003, .10, HX + .018, -t / 2 - .001, z, 'chrome', c, .001)
        for k in (.02, .05, .08):
            m.screw(HX + .024, -t / 2 - .0025, z + k, '-y', .0035)


def _frame(m, mat, c, jamb, depth, top=2.10, trim=0):
    for s in (-1, 1):
        m.box(jamb, depth, top, s * (.5 - jamb / 2), 0, 0, mat, c, .003)
    m.box(1 - 2 * jamb, depth, jamb, 0, 0, top - jamb, mat, c, .003, skip='x -x')


def make_door(m):
    J = .040; T = .046; _frame(m, 'satin', '#3a4458', J, .14)
    for s in (-1, 1):  # rebate with a rubber seal
        m.box(.012, .050, 2.10 - J, s * (.5 - J - .006), .050, 0, 'satin', '#3a4458', .001); m.box(.006, .010, 2.06 - J, s * (.5 - J - .010), .023, 0, 'rubber', BLACK, .002)
    m.box(1 - 2 * J, .050, .012, 0, .050, 2.10 - J - .012, 'satin', '#3a4458', .001); m.box(.92, .13, .006, 0, 0, 0, 'metal', '#8d94a4', .002)
    m.box(.006, .040, .16, .5 - J - .001, 0, .95, 'chrome', STEEL, .001)
    with m.node('leaf', HX, 0, 0):
        L, R, B, H = HX + .004, .454, .010, 2.050; wx0, wx1, wz0, wz1 = .02, .28, .98, 1.78; w = R - L; cx = (L + R) / 2
        # oak leaf around the window
        m.box(wx0 - L, T, H - B, (L + wx0) / 2, 0, B, 'oak', '#ffffff', .003); m.box(R - wx1, T, H - B, (wx1 + R) / 2, 0, B, 'oak', '#ffffff', .003)
        m.box(wx1 - wx0, T, wz0 - B, (wx0 + wx1) / 2, 0, B, 'oak', '#ffffff', 0, skip='x -x'); m.box(wx1 - wx0, T, H - wz1, (wx0 + wx1) / 2, 0, wz1, 'oak', '#ffffff', 0, skip='x -x')
        for s in (-1, 1):
            y = s * (T / 2 + .003); k = .022; cxw = (wx0 + wx1) / 2
            for x, z, a, b in ((wx0 + k / 2 - .006, wz0 - .006, k, wz1 - wz0 + .012), (wx1 - k / 2 + .006, wz0 - .006, k, wz1 - wz0 + .012)):
                m.box(a, .010, b, x, y, z, 'satin', '#22303c', .003)
            for z in (wz0 - .006, wz1 - k + .006):
                m.box(wx1 - wx0 - 2 * k + .012, .010, k, cxw, y, z, 'satin', '#22303c', .003, skip='x -x')
            m.quad(wx1 - wx0, wz1 - wz0, cxw, s * .012, (wz0 + wz1) / 2, 'y' if s > 0 else '-y', 'Glass')
            m.box(w - .03, .002, .20, cx, s * (T / 2 + .0008), B + .015, 'metal', '#aab0bc', .0005)
            for x in (L + .03, cx, R - .03):
                for z in (.045, .205):
                    m.screw(x, s * (T / 2 + .0016), z, 'y' if s > 0 else '-y', .004)
            _lever(m, .395, 1.03, s, T)
        # round sign with a microphone, and a soft stripe
        y = -T / 2
        m.cyl(.065, .004, -.215, y, 1.55, '-y', 'satin', TEAL, .001, 40); m.ring(.058, .0015, -.215, y - .004, 1.55, '-y', 'satin', '#ffffff', 40, 5)
        m.prism(rounded(.022, .042, .0109, 6), .0012, -.215, y - .004, 1.563, 'satin', '#ffffff', 0, '-y'); m.ring(.020, .0017, -.215, y - .0045, 1.560, '-y', 'satin', '#ffffff', 20, 5, arc=180, start=180); m.box(.0035, .0015, .014, -.215, y - .0045, 1.527, 'satin', '#ffffff', 0); m.box(.020, .0015, .0035, -.215, y - .0045, 1.525, 'satin', '#ffffff', 0)
        m.box(w, .012, .012, cx, 0, .002, 'rubber', BLACK, .002); _hinges(m, T, (.22, 1.0, 1.72), '#c6cbd6')
        for z in (1.0,):
            m.box(.003, .024, .16, R, 0, .95, 'chrome', STEEL, .0005); m.box(.010, .014, .022, R + .002, 0, 1.02, 'chrome', STEEL, .003)


def make_frontdoor(m):
    J = .045; T = .050; dk = '#232a36'; c = tex.Canvas(512, 512, '#f4f5fb')
    _frame(m, 'metal', '#3a4250', J, .12); m.box(.91, .14, .014, 0, 0, 0, 'metal', '#8d94a4', .004)
    for i in range(5):
        m.box(.88, .006, .003, 0, -.045 + i * .0225, .013, 'dark', BLACK, .001)
    for s in (-1, 1):
        m.box(.008, .012, 2.03, s * (.5 - J - .003), .028, .014, 'rubber', BLACK, .002)
    # sticker sheet: waves, opening hours as dashes, bell
    c.rect(0, 0, 256, 256, '#14324a'); c.circ(128, 150, 20, '#ffffff')
    for r, col in ((52, TEAL), (80, '#ffffff'), (108, CORAL)):
        c.ring(128, 150, r, 13, col, a0=305, a1=415)
    c.rect(120, 150, 16, 84, '#ffffff'); c.rect(256, 0, 256, 512, '#ffffff'); c.rect(256, 0, 256, 74, TEAL); c.label(286, 28, 150, 20, '#0a1220', .95, 2)
    for i in range(7):
        c.circ(292, 112 + i * 54, 9, (CORAL if i == 6 else GREEN)); c.label(314, 105 + i * 54, 62, 13, '#26304c', .95, i); c.label(404, 105 + i * 54, 70, 13, '#56618a', .9, i + 9)
    with m.node('leaf', HX, 0, 0):
        L, R, B, H = HX + .004, .449, .018, 2.045; cx = (L + R) / 2; w = R - L; s_ = .062
        for x in (L + s_ / 2, R - s_ / 2):
            m.box(s_, T, H - B, x, 0, B, 'metal', '#3a4250', .004)
        for z, h in ((B, .17), (H - .075, .075)):
            m.box(w - 2 * s_, T, h, cx, 0, z, 'metal', '#3a4250', .003, skip='x -x')
        gx, gz0, gz1 = w - 2 * s_, B + .17, H - .075
        for s in (-1, 1):
            a = 'y' if s > 0 else '-y'; m.quad(gx, gz1 - gz0, cx, s * .010, (gz0 + gz1) / 2, a, 'Glass')
            P = [(cx + u, s * .0165, (gz0 + gz1) / 2 + v) for u, v in rounded(gx - .006, gz1 - gz0 - .006, .004, 2)]; m.tube(P + P[:1], .0055, 'rubber', BLACK, 6, caps=False)
            # long round handle
            x = R - .031; y = s * (T / 2 + .050); m.tube([(x, y, .78), (x, y, 1.42)], .0135, 'birch' if s < 0 else 'chrome', '#d9a566' if s < 0 else '#c6cbd6', 18)
            for z in (.79, 1.41):
                m.cyl(.0152, .030, x, y, z - .015, 'z', 'chrome', '#c6cbd6', .002, 18, bottom=True)
            for z in (.88, 1.32):
                m.cyl(.0085, .052, x, s * T / 2, z, a, 'chrome', '#c6cbd6', 0, 14); m.cyl(.016, .004, x, s * T / 2, z, a, 'chrome', '#c6cbd6', .001, 20)
        y = -T / 2
        m.box(.28, .004, .060, cx, y - .001, .085, 'chrome', '#aab0bc', .003); m.box(.24, .006, .034, cx, y - .003, .098, 'chrome', '#d8dbe2', .003); m.cyl(.0035, .24, cx - .12, y - .006, .132, 'x', 'chrome', '#8d94a4', n=8)
        m.cyl(.013, .008, R - .031, y, .66, '-y', 'chrome', '#c6cbd6', .002, 22); m.box(.003, .002, .012, R - .031, y - .009, .654, 'dark', '#05060a', 0)
        # stickers on the inside of the glass, seen from both sides
        m.cyl(.092, .0006, cx - .10, -.0102, 1.52, '-y', 'satin', '#14324a', 0, 44); m.quad(.13, .13, cx - .10, -.0112, 1.52, '-y', 'art', region(0, 0, 256, 256, 512, 512)); m.quad(.13, .13, cx - .10, .0108, 1.52, 'y', 'art', region(0, 0, 256, 256, 512, 512)); m.cyl(.092, .0003, cx - .10, .0102, 1.52, 'y', 'satin', '#14324a', 0, 44); m.ring(.092, .0022, cx - .10, -.0105, 1.52, '-y', 'satin', '#ffffff', 44, 5)
        m.quad(.105, .21, cx + .19, -.0108, 1.28, '-y', 'art', region(256, 0, 256, 512, 512, 512)); m.quad(.105, .21, cx + .19, .0104, 1.28, 'y', 'paper', c='#e8eaf0')
        for i in range(12):  # dots that make the glass visible
            m.cyl(.008, .0003, L + s_ + .035 + i * (gx - .07) / 11, -.0102, 1.02, '-y', 'satin', '#ffffff', 0, 12)
        # closer with its arm, inside
        m.box(.24, .045, .055, L + .20, T / 2 + .024, H - .066, 'metal', '#aab0bc', .008, 1); m.cyl(.011, .012, L + .27, T / 2 + .024, H - .011 - .0, 'z', 'chrome', '#c6cbd6', .002, 14); m.bar((L + .27, T / 2 + .024, H - .002), (L + .44, T / 2 + .105, H - .002), .006, 'metal', '#8d94a4', 8)
        m.box(w - .01, .010, .016, cx, 0, .006, 'rubber', BLACK, .002); _hinges(m, T, (.20, 1.74), '#8d94a4')
    m.look.art = tex.save('frontdoor', c.a, 92)


def make_panel(m):
    n = 4; a = 1 / n; base = .018; cols = {(1, 2): '#2f8d84', (2, 2): '#2f8d84', (2, 1): '#e0913c'}; g = '#4a5266'; g2 = '#3d4458'
    m.box(1, base, 1, 0, -base / 2, 0, 'fabric', '#2c3142', 0)
    for i in range(n):
        for j in range(n):
            cx, cz = -.5 + (i + .5) * a, (j + .5) * a; c = cols.get((i, j), g if (i + j) % 2 else g2); turn = (i + j) % 2; w = a - .004; k = 4; s = w / k
            def put(P, N, F, cc):
                Q = []; M = []
                for (u, v, h), (nu, nv, nh) in zip(P, N):
                    if turn:
                        u, v, nu, nv = v, -u, nv, -nu
                    Q.append((cx + u, -base - h, cz + v)); M.append((nu, -nh, nv))
                m.add(Q, M, [(q[0] * 4, q[2] * 4) for q in Q], F, 'fabric', cc)
            for q in range(k):  # one wedge: soft ridge, two slopes, two ends
                u0 = -w / 2 + q * s; r = .007; hi = .048; lo = .004; um = u0 + s / 2; P = []; N = []; F = []
                prof = [(u0, lo, (-.35, 0, .93)), (u0 + .002, lo + .002, (-.80, 0, .60)), (um - r, hi - .006, (-.86, 0, .5)), (um - r * .5, hi - .001, (-.5, 0, .86)), (um, hi, (0, 0, 1)), (um + r * .5, hi - .001, (.5, 0, .86)), (um + r, hi - .006, (.86, 0, .5)), (u0 + s - .002, lo + .002, (.80, 0, .60)), (u0 + s, lo, (.35, 0, .93))]
                for v in (-w / 2, w / 2):
                    for u, h, nn in prof:
                        P.append((u, v, h)); N.append(nn)
                e = len(prof)
                for t in range(e - 1):
                    F.append((t, t + 1, e + t + 1, e + t))
                put(P, N, F, c)
                for v, d in ((-w / 2, -1), (w / 2, 1)):
                    E = [(u, v, h) for u, h, _ in prof] + [(u0 + s, v, 0), (u0, v, 0)]; f = tuple(range(len(E))); put(E, [(0, d, 0)] * len(E), [f[::-1] if d < 0 else f], c)


def make_onair(m):
    m.look.onair = '#ff3038'; m.look.onair_k = 1.25
    m.box(.36, .012, .15, 0, -.006, 0, 'metal', '#8d94a4', .004, 1); m.box(.34, .060, .13, 0, -.042, .010, 'satin', '#22252f', .012, 2)
    with m.face(0, -.072, .075, '-y'):
        m.prism(rounded(.318, .108, .016, 6), .010, 0, 0, 0, 'OnAir', b=.005); P = [(x, y, .004) for x, y in rounded(.322, .112, .018, 6)]; m.tube(P + P[:1], .0035, 'chrome', '#c6cbd6', 8, caps=False)
        Z = .0102; k = '#3a0a10'
        m.prism(rounded(.026, .050, .0129, 7, 0, .014), .0015, 0, 0, Z, 'satin', k, 0); m.ring(.024, .0024, 0, .010, Z, 'z', 'satin', k, 24, 5, arc=180, start=180); m.box(.0048, .018, .0015, 0, -.022, Z, 'satin', k, 0); m.box(.026, .0048, .0015, 0, -.033, Z, 'satin', k, 0)
        for s in (-1, 1):
            for i, r in enumerate((.050, .078, .106)):
                m.ring(r, .0032, 0, 0, Z, 'z', 'satin', k, 14, 5, arc=46, start=(-23 if s > 0 else 157))
    for x in (-.155, .155):
        m.cyl(.006, .003, x, -.012, .004, '-y', 'chrome', '#c6cbd6', .001, 12)
    m.cyl(.012, .016, .12, -.040, .139, 'z', 'dark', BLACK, .003, 18); m.cable([(.12, -.040, .15), (.12, -.036, .17), (.125, -.015, .185), (.13, -.004, .20)], .0042); m.vents(.12, .030, -.04, -.042, .1402, 7, 'z')


def make_headphones(m):
    dk = '#1b1e28'; X = .101
    # band: sprung steel, soft pad below it, leather on top
    def band(r, zr, a0, a1, n=26, y=0):
        return [(math.sin(math.radians(a0 + (a1 - a0) * i / n)) * r, y, math.cos(math.radians(a0 + (a1 - a0) * i / n)) * zr - .004) for i in range(n + 1)]
    m.tube(band(.1235, .1485, -84, 84), .0026, 'chrome', '#d8dbe2', 8, 0)
    def strip(r0, z0, a, w, t, mat, c, n=30):
        def f(u, v):
            q = math.radians(-a + 2 * a * u); e = (v * 2 * math.pi); s = math.sin(e); cc = math.cos(e); sx = abs(cc) ** .6 * (1 if cc > 0 else -1); edge = min(1, (1 - abs(2 * u - 1)) * 12) ** .5; h = (r0 + s * t * edge); return (math.sin(q) * h, sx * w * (.55 + .45 * edge), math.cos(q) * (z0 + s * t * edge) - .004)
        m.surf(f, n, 12, mat, c, (6, 2), flip=True)
    strip(.125, .150, 62, .0165, .0042, 'leather', '#2a2d38'); strip(.118, .1425, 46, .0150, .0058, 'fabric', '#3a4052')
    for s in (-1, 1):
        # slider and fork
        m.box(.0055, .022, .062, s * .1190, 0, .018, 'dark', dk, .002, rot=(0, -s * 13, 0)); m.box(.0025, .010, .046, s * .1219, 0, .025, 'chrome', '#c6cbd6', .0008, rot=(0, -s * 13, 0))
        for i in range(5):
            m.box(.0008, .008, .0012, s * (.1250 - i * .0016), 0, .034 + i * .007, 'dark', dk, 0)
        m.ring(.045, .0032, s * .1235, 0, -.012, 'x', 'chrome', '#c6cbd6', 30, 7, arc=180, start=0)
        for y in (-.045, .045):
            m.cyl(.0055, .012, s * .1235 - .006, y, -.012, 'x', 'dark', dk, .002, 12, bottom=True)
        with m.at(s * X, 0, -.012, rz=90 if s > 0 else -90, s=1.0):
            # now: local -Y points away from the head
            with m.face(0, 0, 0, '-y'):
                P = [(x, y, -.004) for x, y in rounded(.066, .080, .031, 8)]; m.tube(P + P[:2], .0118, 'leather', '#22242d', 10, caps=False)
                m.prism(rounded(.064, .078, .030, 8), .002, 0, 0, .001, 'fabric', '#15171f', 0); m.prism(rounded(.078, .092, .037, 8), .024, 0, 0, .004, 'dark', dk, .006, b2=.002); m.prism(rounded(.058, .072, .028, 8), .004, 0, 0, .0265, 'satin', '#2a2e3b', .0015)
                m.cyl(.021, .002, 0, 0, .030, 'z', 'chrome', '#c6cbd6', .0008, 28); m.cyl(.0165, .0015, 0, 0, .0315, 'z', 'satin', TEAL, .0005, 26); m.ring(.0085, .0012, 0, 0, .0332, 'z', 'satin', '#ffffff', 18, 5, arc=250, start=-35)
                for i in range(9):
                    for q in (-1, 1):
                        m.box(.0022, .008, .0012, -.018 + i * .0045, q * .0285, .0302, 'dark', '#05060a', 0) if abs(i - 4) < 4 else None
    m.cyl(.0055, .016, -.116, -.004, -.072, 'z', 'dark', dk, .002, 12, bottom=True)
    # curly cord hangs from the left cup to the chest
    P = []
    for i in range(20 * 8 + 1):
        t = i / 8 * 2 * math.pi; q = i / 160; P.append((-.116 + .010 * q + math.cos(t) * .0058, -.004 - .055 * q ** 1.5 + math.sin(t) * .0058, -.082 - .15 * q))
    m.tube([(-.116, -.004, -.072), (-.114, -.004, -.079)] + P, .0016, 'dark', BLACK, 5)
