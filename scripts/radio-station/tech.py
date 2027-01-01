"""The technical room: racks, rack units, computers, transmitter, cooling, battery and the workbench."""
import math
import tex
from kit import rounded, region
from studio import Panel, playout, _meters, _eq, _clock, _vu, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET

U = .04445; BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'


def make_computer(m):
    W, D, H = .205, .43, .44; f = -D / 2
    with m.at(z=.014):
        # shell with an open left side (glass), closed right
        m.box(.006, D, H, W / 2 - .003, 0, 0, 'dark', BLACK, .002); m.box(W, D, .008, 0, 0, 0, 'dark', BLACK, .002); m.box(W, D, .010, 0, 0, H - .010, 'dark', BLACK, .003); m.box(W, .006, H, 0, D / 2 - .003, 0, 'dark', BLACK, .002)
        m.box(.006, D, .030, -W / 2 + .003, 0, 0, 'dark', BLACK, .002); m.box(.006, D, .020, -W / 2 + .003, 0, H - .020, 'dark', BLACK, .002); m.quad(D - .012, H - .052, -W / 2 + .0015, 0, .030 + (H - .05) / 2, '-x', 'Glass')
        # inside: board, cooler, memory, graphics card, cables
        m.box(.004, .30, .33, W / 2 - .010, .03, .075, 'dark', '#1d3a33', .001); m.box(.05, .09, .09, W / 2 - .040, .08, .28, 'metal', '#aab0bc', .003)
        for i in range(7):
            m.box(.050, .092, .0015, W / 2 - .045, .08, .283 + i * .0125, 'metal', STEEL, 0)
        for i in range(4):
            m.box(.034, .008, .10, W / 2 - .030, .005 - i * .013, .27, 'dark', '#2a2e3b', .001); m.led(W / 2 - .048, .005 - i * .013, .32, '-x', .004, ('teal', 'blue')[i % 2], True)
        m.box(.11, .24, .038, W / 2 - .066, .05, .17, 'dark', GRAPH, .005); m.box(.004, .20, .005, W / 2 - .122, .05, .187, 'Led', b=.001, led='teal'); m.box(.13, .15, .075, .02, .12, .010, 'dark', '#0c0d12', .004); m.vents(.13, .055, W / 2 - .147, .12, .046, 10, '-x', vertical=True)
        for i in range(5):
            m.cable([(-.01, .05, .05 + i * .006), (-.02, -.06, .07 + i * .012), (.03, -.10, .14 + i * .015), (W / 2 - .018, -.09, .19 + i * .02)], .0026, ('#e8eaf0', '#15171f', CORAL)[i % 3], 5, 4)
        # front: mesh panel, two lit fans behind it, trim, buttons
        m.box(W, .016, H, 0, f - .006, 0, 'dark', GRAPH, .005, 1); m.box(.15, .004, .30, -.004, f - .0135, .030, 'dark', '#07080c', .002)
        for i in range(2):
            z = .107 + i * .147; m.ring(.060, .0036, -.004, f - .0165, z, '-y', 'Led', n=32, m=6, led='teal'); m.fan(.056, -.004, f - .014, z, '-y', 7, '#2a2e3b', guard=False); m.cyl(.018, .004, -.004, f - .018, z, '-y', 'dark', '#0c0d12', n=16)
        for i in range(19):
            m.box(.0016, .002, .296, -.004 - .072 + i * .008, f - .0235, .032, 'dark', '#3a3f4f', 0, skip='y')
        for i in range(5):
            m.box(.148, .002, .0016, -.004, f - .0225, .06 + i * .06, 'dark', '#3a3f4f', 0)
        m.box(.012, .003, .30, .086, f - .0145, .030, 'metal', STEEL, .001); m.box(.15, .004, .046, -.004, f - .0145, .350, 'dark', '#0c0d12', .003); m.box(.11, .002, .003, -.014, f - .0185, .372, 'dark', '#2a2e3b', 0); m.led(.062, f - .0185, .372, '-y', .003, 'green'); m.led(.062, f - .0185, .360, '-y', .003, 'amber')
        m.cyl(.0095, .004, .086, f - .014, .380, '-y', 'metal', STEEL, n=18); m.ring(.0115, .0014, .086, f - .0145, .380, '-y', 'Led', n=20, m=5, led='teal')
        for i in range(3):
            m.box(.006, .002, .013, .086, f - .0145, .345 - i * .0 - .0, 'dark', '#05060a', 0) if i == 0 else m.box(.013, .002, .005, -.05 + i * .03, f - .0145, .412, 'dark', '#05060a', 0)
        # top vent and back
        m.vents(.15, .26, 0, .03, H, 16, 'z'); m.vents(.10, .10, .0, D / 2, .35, 9, 'y'); m.plug(.05, D / 2, .05, 'y', 'iec')
        for i in range(4):
            m.plug(-.06 + i * .02, D / 2, .22, 'y', 'rj45')
        m.cable([(.05, D / 2 + .004, .05), (.05, D / 2 + .012, .03), (.055, D / 2 + .010, -.008)], .004)
    for x in (-.075, .075):
        for y in (-.16, .16):
            m.box(.030, .045, .016, x, y, 0, 'rubber', '#0c0d12', .004)


def make_pctable(m):
    s = tex.Canvas(1024, 576); playout(s, 0, 0, 1024, 576, 1); D1 = .58; c = '#3a3f4f'
    for x in (-.925, .925):
        for y in (-.38, .38):
            h = 1.42 if y > 0 else D1 + .02; m.box(.040, .040, h, x, y, .012, 'dark', c, .004); m.cyl(.026, .014, x, y, 0, mat='rubber', c='#0c0d12', n=14, bottom=True)
            for i in range(int(h / .09)):
                m.cyl(.0055, .0012, x, y - .020, .06 + i * .09, '-y', 'dark', '#05060a', 0, 8)
        m.box(.030, .74, .030, x, 0, .14, 'dark', c, .003); m.box(.030, .74, .030, x, 0, D1 - .055, 'dark', c, .003)
    # decks: birch boards with a steel lip and marked places
    for z, k in ((D1 - .022, .84), (.172, .80)):
        m.box(1.86, k, .022, 0, 0, z, 'birch', '#ffffff', .003)
        for y in (-k / 2, k / 2):
            m.box(1.90, .018, .034, 0, y, z - .008, 'metal', '#9aa0ac', .003)
    for i in range(4):
        x = -.69 + i * .46; m.place('slot_%d' % (i + 1), x, -.06, D1); m.box(.27, .47, .003, x, -.06, D1 - .001, 'rubber', '#2a2e3b', .001, skip='-z'); m.quad(.07, .016, x, -.4295, D1 - .013, '-y', 'paper', c='#f4f5fb'); m.cyl(.007, .0016, x - .055, -.4292, D1 - .013, '-y', 'satin', (TEAL, PINK, AMBER, BLUE)[i], .0005, 12)
        m.cable([(x, .20, D1 + .003), (x + .02, .30, D1 + .004), (x + .03, .395, D1 + .05), (x + .02, .415, D1 + .16)], .0032, ('#15171f', '#2f6fc4', '#15171f', '#b8322e')[i])
    # back: perforated panel, cable duct, screen on an arm with keyboard shelf beneath
    m.box(1.83, .010, .44, 0, .385, .96, 'dark', '#2f3444', .002)
    for i in range(30):
        for j in range(6):
            m.cyl(.0055, .001, -.87 + i * .06, .3795, 1.01 + j * .065, '-y', 'dark', '#0c0d12', 0, 6)
    m.box(1.83, .05, .06, 0, .385, .77, 'dark', GRAPH, .004)
    for i in range(44):
        m.box(.012, .003, .046, -.89 + i * .0414, .3585, .777, 'dark', '#0c0d12', 0)
    m.box(.10, .03, .10, 0, .365, 1.15, 'dark', BLACK, .004); m.bar((0, .36, 1.20), (0, .27, 1.20), .016, 'metal', STEEL)
    with m.at(0, .24, 1.20):
        m.monitor(.60, .35, (0, 0, 1, 1), 6)
    for x, k in ((-.56, 0), (.56, 1)):
        m.box(.26, .05, .15, x, .355, 1.10, 'dark', '#1b1e28', .004)
        for i in range(8):
            m.plug(x - .105 + i * .030, .330, 1.205, '-y', 'rj45'); m.led(x - .105 + i * .030, .330, 1.228, '-y', .003, ('green', 'green', 'amber')[i % 3], True)
            if (i + k) % 3:
                m.cable([(x - .105 + i * .030, .326, 1.203), (x - .105 + i * .030, .300, 1.17), (x - .10 + i * .029, .318, 1.02), (x - .09 + i * .026, .345, .83)], .0028, (BLUE, AMBER, TEAL, CORAL)[i % 4], 5, 4)
    # lower shelf: boxes, cable, an old tower and a power strip
    from desks import socket_strip
    socket_strip(m, .2, .30, .194, 180, 7, '#2a2e3b', (0, 1, 2, 4)); m.coil(-.22, -.10, .194, .10, .005, 5, '#2f6fc4'); m.coil(.02, -.16, .194, .075, .004, 4, '#e0a63a')
    for x, w, d, h, cc, r in ((-.62, .34, .30, .20, '#b98a58', 4), (.60, .40, .34, .16, '#b98a58', -3), (.57, .26, .26, .12, '#a97a4c', 7)):
        z = .194 if h != .12 else .354
        with m.at(x, -.02, z, rz=r):
            m.box(w, d, h, 0, 0, 0, 'paper', cc, .002); m.box(w * 1.001, .05, .0012, 0, 0, h - .0006, 'satin', '#d8b27c', 0); m.quad(.07, .05, w * .25, -d / 2 - .0006, h * .5, '-y', 'paper', c='#f4f5fb'); m.quad(.045, .006, w * .25, -d / 2 - .0012, h * .55, '-y', 'paper', c='#4da3ff')
    m.look.screen = tex.save('pctable_screen', s.a, 90)


def make_audiorack(m):
    W, D, H = .62, .80, 1.96; f = -D / 2; c = BLACK; z0 = .11; fr = f + .045
    for x in (-W / 2 + .025, W / 2 - .025):
        for y in (f + .025, D / 2 - .025):
            m.box(.050, .050, H - .09, x, y, .065, 'dark', c, .006, 1)
    for z in (.05, H - .045):
        m.box(W, D, .040, 0, 0, z, 'dark', c, .006, 1)
    for s in (-1, 1):
        # side panels with pressed slots
        m.box(.006, D - .09, H - .16, s * (W / 2 - .008), 0, .09, 'dark', '#1d202a', .002); ax = 'x' if s > 0 else '-x'
        m.vents(.40, .16, s * (W / 2 - .005), 0, .30, 8, ax); m.vents(.40, .16, s * (W / 2 - .005), 0, H - .28, 8, ax)
        # rails with square holes
        for y, k in ((fr, '-y'), (D / 2 - .08, 'y')):
            m.box(.030, .0025, 40 * U, s * .2515, y, z0, 'metal', '#9aa0ac', .0006); m.box(.0025, .05, 40 * U, s * .2665, y + (.025 if k == '-y' else -.025), z0, 'metal', '#9aa0ac', 0)
            if k == '-y':
                for i in range(80):
                    m.quad(.0085, .0085, s * .2325 * 1.0 + s * .006, y - .0014, z0 + (i + .5) * U / 2, '-y', 'dark', c='#05060a')
        for i in range(0, 32, 4):
            for q in (.6, 2.4):
                zz = z0 + 40 * U - (i + q) * U; m.box(.012, .004, .012, s * .2385, fr - .0016, zz - .006, 'metal', '#d8c48a', .0015); m.cyl(.0032, .0008, s * .2385, fr - .0036, zz, '-y', 'dark', '#0c0d12', 0, 8)
        # vertical cable guides with rings and bundled cables
        for i in range(9):
            zz = .25 + i * .19; m.tube([(s * .288, fr - .002, zz), (s * .268, fr - .030, zz), (s * .288, fr - .036, zz), (s * .300, fr - .016, zz)], .0028, 'dark', '#2a2e3b', 6, 3)
        cols = (BLUE, '#15171f', CORAL) if s < 0 else ('#15171f', TEAL, AMBER)
        for i, cc in enumerate(cols):
            m.cable([(s * (.280 + .004 * i), fr - .020 - .003 * (i % 2), z) for z in (1.72, 1.5, 1.2, .9, .6, .35)] + [(s * .26, fr - .02, .22)], .0036, cc, 5, 2)
    for i in range(8):
        # slot i from the top: three units high, one unit between them
        m.place('slot_%d' % (i + 1), 0, fr + .2 - .0025, z0 + 40 * U - (4 * i + 3) * U)
        zz = z0 + 40 * U - (4 * i + 4) * U
        m.box(.482, .0025, U - .001, 0, fr - .0025, zz, 'dark', '#1d202a', .0008); m.box(.40, .002, .016, 0, fr - .0045, zz + .014, 'rubber', '#0c0d12', 0)
        for s in (-1, 1):
            m.screw(s * .232, fr - .0038, zz + U / 2)
    # lower part: power units, a drawer and a patch field
    zz = z0; m.box(.482, .012, 3 * U - .002, 0, fr - .006, zz, 'dark', GRAPH, .003); m.tube([(-.06, fr - .012, zz + .07), (-.06, fr - .030, zz + .07), (.06, fr - .030, zz + .07), (.06, fr - .012, zz + .07)], .005, 'chrome', '#c6cbd6', 8); m.cyl(.008, .003, .19, fr - .012, zz + .07, '-y', 'chrome', '#c6cbd6', n=14)
    zz += 3 * U; m.box(.482, .010, 2 * U - .002, 0, fr - .005, zz, 'dark', '#1b1e28', .002)
    for j in range(2):
        for i in range(16):
            m.plug(-.195 + i * .026, fr - .010, zz + .024 + j * .040, '-y', 'jack')
    for a, b, j, k, cc in ((1, 4, 0, 1, CORAL), (5, 7, 1, 0, TEAL), (9, 13, 0, 0, AMBER), (11, 15, 1, 1, BLUE)):
        x0, x1 = -.195 + a * .026, -.195 + b * .026; y = fr - .014
        for x, jj in ((x0, j), (x1, k)):
            m.cyl(.0052, .020, x, y, zz + .024 + jj * .040, '-y', 'dark', cc if cc != AMBER else '#15171f', .001, 10)
        m.cable([(x0, y - .018, zz + .024 + j * .04), (x0 + .006, y - .035, zz + .008 + j * .03), ((x0 + x1) / 2, y - .042, zz - .03), (x1 - .006, y - .035, zz + .008 + k * .03), (x1, y - .018, zz + .024 + k * .04)], .0026, cc)
    for q in range(2):
        zz = z0 + (5 + q) * U; m.box(.482, .010, U - .001, 0, fr - .005, zz, 'dark', '#14161e', .002); m.box(.022, .006, .014, .205, fr - .010, zz + .015, 'Led', b=.002, led='red'); m.led(.18, fr - .010, zz + .022, '-y', .003, 'green')
        for i in range(7):
            m.box(.030, .002, .026, -.20 + i * .050, fr - .011, zz + .009, 'dark', '#05060a', .0008)
    zz = z0 + 7 * U; m.box(.482, .0025, U - .001, 0, fr - .0025, zz, 'dark', '#1d202a', .0008)
    # cables and fans at the back, castors
    for i in range(6):
        m.cable([(-.20 + i * .03, .30, 1.7 - i * .1), (-.18 + i * .03, .345, 1.3), (-.2 + i * .02, .345, .8), (-.1 + i * .04, .33, .16)], .005, (BLUE, '#15171f', CORAL, '#15171f', '#e8e4d8', AMBER)[i], 5, 4)
    for x in (-.14, .14):
        m.cyl(.085, .004, x, .05, H - .005, 'z', 'dark', '#07080c', .001, 28); m.fan(.078, x, .05, H - .004, 'z', 7)
    for x in (-.25, .25):
        for y in (-.33, .33):
            m.cyl(.025, .022, x - .011, y, .025, 'x', 'rubber', '#101218', .004, 16, bottom=True); m.box(.034, .05, .014, x, y, .040, 'metal', '#8d94a4', .003)


# rack units: three units high, front at y = -0.2, origin under the middle -------------------------------------------
KW, KH, KP = .4826, 3 * U - .002, 2100


def _kit(m, face_c, body='#2a2e3b', depth=.38, extra=0):
    """Case with lid screws, ears, handles and sockets; gives the panel to fill."""
    c = tex.Canvas(1024, 288 + extra, face_c); f = -.2; p = Panel(m, c, 4, 4, KW, KH, KP)
    m.box(.440, depth, KH - .006, 0, f + .004 + depth / 2, .003, 'dark' if body[1] in '0123' else 'metal', body, .002); m.box(KW, .004, KH, 0, f + .002, 0, 'metal', '#9aa0ac', .0008, faces={'-y': ('art', p.uv())})
    p.print_frame(0, 0, KW - .004, KH - .004, '#ffffff', .0008, .002, .25)
    for s in (-1, 1):
        for z in (.014, KH - .014):
            m.cyl(.0052, .003, s * .2325, f, z, '-y', 'chrome', '#b9bec8', .001, 12); m.quad(.0055, .0012, s * .2325, f - .0032, z, '-y', 'dark', c='#0c0d12', spin=40 * s + z * 900)
        for i in range(5):
            m.screw(s * .18, f + .03 + i * (depth - .06) / 4, KH - .0031, 'z')
    b = f + .004 + depth; m.vents(.16, .07, .10, b, KH / 2, 7, 'y'); m.plug(-.17, b, .035, 'y', 'iec')
    for i in range(5):
        m.plug(-.13 + i * .030, b, .09, 'y', 'xlr')
    return c, p, f


def _handles(m, f, c='#c6cbd6', x=.212):
    for s in (-1, 1):
        m.tube([(s * x, f, .022), (s * x, f - .020, .024), (s * x, f - .027, .034), (s * x, f - .027, KH - .034), (s * x, f - .020, KH - .024), (s * x, f, KH - .022)], .0042, 'chrome', c, 8, 2)


def _save(m, c, s=None):
    m.look.art = tex.save(m.key, c.a, 92)
    if s:
        m.look.screen = tex.save(m.key + '_screen', s.a, 92)


def make_kit_pre(m):
    c, p, f = _kit(m, '#d8d2c2'); ink = '#4a4436'; _handles(m, f, '#8d94a4')
    with m.face(0, f, KH / 2):
        for i in range(4):
            x = -.144 + i * .0905; p.print_rect(x, 0, .086, .116, '#c9c2b0', .004); p.print_frame(x, 0, .086, .116, ink, .0006, .004, .5)
            X, Y = p.xy(x - .012, .018); c.ticks(X, Y, 48, 58, 21, 2.2, ink); c.ring(X, Y, 62, 3, ink, .5, 225, 495); m.cyl(.0215, .003, x - .012, .018, 0, 'z', 'metal', '#9aa0ac', .001, 32); m.knob(x - .012, .018, .003, 'z', .0165, .019, '#1b1e28', ('#b8322e', '#b8322e', '#2f6fc4', '#2f6fc4')[i], 28, (-50, 30, 70, -95)[i])
            n = (6, 7, 4, 2)[i]
            p.print_rect(x + .031, .014, .012, .076, '#2b2820', .002)
            for j in range(9):
                m.led(x + .031, -.018 + j * .008, 0, 'z', .0034, ('red' if j > 7 else 'amber' if j > 5 else 'green') if j < n else ('offred' if j > 7 else 'off'), True)
            m.plug(x - .024, -.037, 0, 'z', 'xlr'); p.button(x + .004, -.032, .013, .010, '#f4f5fb', 'red' if i < 2 else None, .005); p.button(x + .004, -.045, .013, .010, '#f4f5fb', 'amber' if i == 2 else None, .005); m.cyl(.0024, .012, x + .028, -.040, 0, 'z', 'chrome', '#d8dbe2', .001, 8); m.cyl(.0055, .002, x + .028, -.040, 0, 'z', 'chrome', '#b9bec8', .0005, 12)
            p.caption(x - .012, -.0135, .036, ink, .003, i); p.caption(x + .004, -.0245, .014, ink, .002, i + 9)
        p.button(.190, -.045, .010, .016, '#15171f', 'green', .005)
    _save(m, c)


def make_kit_port(m):
    c, p, f = _kit(m, '#1b1e29', depth=.34)
    with m.face(0, f, KH / 2):
        p.print_rect(-.196, 0, .040, .116, '#262a3a', .003); p.print_rect(.040, .0, .405, .104, '#11131b', .003)
        for i in range(4):
            m.led(-.205, .036 - i * .014, 0, 'z', .0036, ('green', 'teal', 'amber', 'off')[i]); p.caption(-.190, .036 - i * .014, .014, seed=i)
        m.plug(-.196, -.036, 0, 'z', 'rj45')
        pal = (BLUE, BLUE, '#e8eaf0', AMBER, TEAL, CORAL, VIOLET)
        for g in range(3):
            for i in range(6):
                for j in range(2):
                    x = -.150 + g * .112 + i * .0172; y = .022 - j * .034; m.plug(x, y, 0, 'z', 'rj45', '#8d94a4'); k = (g * 7 + i * 3 + j * 5) % 7
                    for q in (-1, 1):
                        m.led(x + q * .005, y + (.0105 if j == 0 else -.0105), 0, 'z', .0022, 'green' if (k + q) % 3 else 'amber', True)
                    if k in (0, 1, 3, 4, 6) and not (g == 2 and i > 3):
                        cc = pal[(k + g) % 7]; m.box(.0105, .0095, .014, x, y - .0005, .002, 'satin', cc, .001); m.cable([(x, y, .014), (x + .001, y - .004, .028), (x + .004, y - .03, .036), (x * .96 + .006, -.050 - j * .004, .030 - j * .006), (x * .90 - .02 * (1 if x < 0 else -1), -.060 - j * .002, .022 - j * .006)], .0026, cc, 5, 4)
            p.caption(-.105 + g * .112, .044, .08, seed=g + 4)
        for i in range(2):
            m.box(.016, .011, .005, .196, .022 - i * .030, 0, 'metal', '#8d94a4', .001); m.box(.012, .007, .002, .196, .022 - i * .030, .004, 'dark', '#05060a', 0); m.led(.210, .022 - i * .030, 0, 'z', .0025, 'blue')
        m.cable([(.196, .022, .006), (.198, .016, .03), (.203, -.03, .034), (.206, -.058, .022)], .0018, '#f2d23c', 5, 4)
    _save(m, c)


def make_kit_core(m):
    c, p, f = _kit(m, '#12141c', depth=.40); s = tex.Canvas(512, 320, '#070b16'); _handles(m, f, '#3fe0d0' if False else '#5b6170')
    _meters(s, 8, 8, 240, 180, 10, 1); _clock(s, 390, 98, 84); s.rect(8, 200, 496, 112, '#121a2e', 10)
    for i in range(3):
        s.rect(20, 210 + i * 33, 24, 24, (GREEN, TEAL, AMBER)[i], 6); s.label(58, 217 + i * 33, 190 + i * 30, 10, '#c9d2ea', .9, i); s.rect(330, 217 + i * 33, 160, 10, '#26304c', 5); s.rect(330, 217 + i * 33, 60 + i * 42, 10, (GREEN, TEAL, AMBER)[i], 5)
    with m.face(0, f, KH / 2):
        m.box(.112, .074, .004, -.136, .016, 0, 'glossdark', '#05060a', .0015); m.quad(.102, .064, -.136, .016, .0044, 'z', 'Screen')
        m.cyl(.011, .003, -.176, -.042, 0, 'z', 'Led', led='teal', n=18); m.knob(-.176, -.042, 0, 'z', .009, .015, STEEL, '#3a3f4f', 18, 30)
        for i in range(5):
            p.button(-.150 + i * .0165, -.042, .013, .010, '#3a3f50', ('green', None, 'blue', None, None)[i], .004)
        p.print_rect(.022, .012, .176, .082, '#07080c', .003)
        for i in range(16):
            n = (5, 6, 4, 7, 7, 5, 6, 3, 2, 6, 5, 7, 4, 4, 6, 1)[i]
            for j in range(8):
                m.led(-.056 + i * .0104, -.021 + j * .0094, 0, 'z', .0040, ('red' if j > 6 else 'amber' if j > 4 else 'green') if j < n else ('offred' if j > 6 else 'off'), True)
        p.caption(.022, -.036, .15, seed=3); m.vents(.176, .016, .022, -.050, 0, 26, 'z', vertical=True)
        for i in range(2):
            y = .029 - i * .058; m.box(.074, .052, .007, .158, y, 0, 'dark', GRAPH, .0015); m.fan(.019, .142, y, .007, 'z', 7, guard_c='#8d94a4'); m.tube([(.182, y - .016, .007), (.182, y - .014, .016), (.182, y + .014, .016), (.182, y + .016, .007)], .0028, 'satin', CORAL, 7, 2); m.led(.170, y + .018, .007, 'z', .003, 'green'); m.plug(.1695, y - .012, .007, 'z', 'jack')
    _save(m, c, s)


def make_kit_proc(m):
    c, p, f = _kit(m, '#c9661c', depth=.34); s = tex.Canvas(768, 320, '#0a0f1e'); _handles(m, f, '#2a2e3b')
    s.wave(10, 12, 500, 130, TEAL, 7, 6, 4); _eq(s, 10, 156, 500, 154, .7); _meters(s, 524, 12, 236, 298, 8, 2.2)
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .40, .116, '#d8762a', .006); p.print_rect(0, .0535, .40, .006, '#f2b27a', .002)
        m.box(.196, .090, .005, -.088, -.002, 0, 'dark', BLACK, .002); m.quad(.184, .0767, -.088, -.002, .0054, 'z', 'Screen')
        for i in range(5):
            p.button(.032, .034 - i * .018, .018, .011, '#2a2e3b', ('teal', None, 'amber', None, 'white')[i], .004)
        X, Y = p.xy(.094, .002); c.ticks(X, Y, 88, 100, 31, 3, '#3a1c08', 300); m.cyl(.0385, .004, .094, .002, 0, 'z', 'metal', '#8d94a4', .0015, 44); m.ring(.0365, .0014, .094, .002, .004, 'z', 'Led', n=44, m=5, led='teal'); m.lathe([(.033, 0), (.033, .016, 1), (.031, .018), (.022, .018), (.019, .0165), (0, .0165)], .094, .002, .004, 'z', 'metal', '#e0e3ea', 44); m.cyl(.006, .001, .094 + .024, .002 + .010, .0215, 'z', 'dark', '#2a2e3b', .0003, 14)
        for i in range(2):
            p.knob(.166, .030 - i * .034, .0095, .014, '#1b1e28', ('#f4f5fb', TEAL)[i], -40 + i * 90, 18, ink='#3a1c08')
        m.led(.155, -.040, 0, 'z', .004, 'green'); m.led(.168, -.040, 0, 'z', .004, 'amber'); p.caption(.166, -.050, .030, '#3a1c08', seed=6)
    _save(m, c, s)


def make_kit_amp(m):
    c, p, f = _kit(m, '#aab0bc', '#9aa0ac', .40, 200); _handles(m, f)
    _vu(c, 4, 296, 300, 176)
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .404, .118, '#9aa0ae', .004)
        for s in (-1, 1):
            x = s * .058; m.box(.104, .066, .007, x, .018, 0, 'dark', BLACK, .003); m.quad(.092, .054, x, .018, .0074, 'z', 'art', region(4, 296, 300, 176, 1024, 488)); m.box(.0010, .042, .0006, x - .006 * s, .014, .0082, 'dark', '#15130f', 0, rot=(0, 0, 18 * s + 4)); m.cyl(.005, .003, x, -.008, .0074, 'z', 'dark', '#0c0d12', n=12); m.quad(.092, .054, x, .018, .0115, 'z', 'Glass')
            X, Y = p.xy(s * .058, -.036); c.ticks(X, Y, 36, 46, 21, 2.2, '#2a2e3b'); m.knob(s * .058, -.036, 0, 'z', .0135, .017, '#dfe2e8', '#2a2e3b', 26, 35 * s)
            x = s * .157; m.cyl(.043, .0012, x, .012, 0, 'z', 'dark', '#07080c', 0, 32); m.fan(.040, x, .012, .0, 'z', 9, '#2a2e3b', guard_c='#dfe2e8'); m.ring(.0425, .0022, x, .012, .001, 'z', 'chrome', '#dfe2e8', 36, 6); m.vents(.072, .012, x, -.046, 0, 12, 'z', vertical=True)
        m.cyl(.010, .005, 0, -.036, 0, 'z', 'chrome', '#c6cbd6', .002, 20); m.cyl(.007, .004, 0, -.036, .004, 'z', 'Led', led='blue', n=16)
    for i in range(18):
        m.box(.0035, .26, .010, -.18 + i * .0212, 0, KH - .0035, 'metal', '#8d94a4', .0006)
    _save(m, c)


def make_kit_silence(m):
    c, p, f = _kit(m, '#232838', depth=.28); s = tex.Canvas(512, 256, '#0a0f1e'); _handles(m, f, '#8d94a4')
    s.wave(14, 30, 300, 120, TEAL, 3, 6, 4); s.line(314, 90, 498, 90, 4, CORAL); s.rect(312, 20, 3, 140, '#f4f5fb'); s.rect(14, 186, 484, 44, '#1a2440', 10); s.rect(14, 186, 300, 44, AMBER, 10)
    for i in range(1, 10):
        s.rect(14 + i * 48.4, 186, 3, 44, '#0a0f1e')
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .404, .116, '#1b1f2d', .004); m.box(.128, .072, .005, -.120, .012, 0, 'dark', '#0c0d12', .002); m.quad(.116, .058, -.120, .012, .0054, 'z', 'Screen')
        for i in range(4):
            p.button(-.165 + i * .030, -.042, .022, .012, '#3a3f50', (None, 'teal', None, None)[i], .004)
        # alarm lamp under a cage, buzzer, key switch, relays
        m.cyl(.030, .004, -.006, .012, 0, 'z', 'metal', '#9aa0ac', .0015, 32); m.lathe([(.022, 0), (.022, .010), (.019, .018), (.011, .024), (0, .026)], -.006, .012, .004, 'z', 'Led', n=28, led='red', sharp=60)
        for a in (0, 60, 120):
            t = math.radians(a); x, y = math.cos(t), math.sin(t); m.tube([(-.006 + x * .026, .012 + y * .026, .003), (-.006 + x * .025, .012 + y * .025, .020), (-.006 + x * .014, .012 + y * .014, .033), (-.006 - x * .014, .012 - y * .014, .033), (-.006 - x * .025, .012 - y * .025, .020), (-.006 - x * .026, .012 - y * .026, .003)], .0014, 'chrome', '#c6cbd6', 5, 2)
        p.caption(-.006, -.042, .05, CORAL, seed=2); m.cyl(.023, .003, .066, .012, 0, 'z', 'dark', '#2a2e3b', .001, 28)
        for r, n in ((.0, 1), (.007, 6), (.014, 12)):
            for i in range(n):
                t = i * 2 * math.pi / n; m.cyl(.0019, .0004, .066 + math.cos(t) * r, .012 + math.sin(t) * r, .003, 'z', 'dark', '#05060a', 0, 6)
        m.knob(.066, -.038, 0, 'z', .0085, .013, BLACK, AMBER, 16, -40)
        for i in range(4):
            y = .038 - i * .024; p.print_rect(.148, y, .084, .019, '#2b3145', .002); m.led(.114, y, 0, 'z', .0042, ('green', 'green', 'red', 'off')[i]); p.caption(.140, y, .034, seed=i); m.cyl(.0055, .002, .172, y, 0, 'z', 'chrome', '#b9bec8', .0005, 12); m.bar((.172, y, .002), (.172, y + (.005 if i % 2 else -.005), .014), .0019, 'chrome', '#e0e3ea', 7)
    _save(m, c, s)


def _hazard(m, x, y, z, s=.05, axis='-y'):
    """Yellow warning triangle with a lightning bolt."""
    with m.face(x, y, z, axis):
        t = [(-s / 2, -s * .43), (s / 2, -s * .43), (0, s * .43)]; m.prism(t, .0012, mat='dark', c='#14161e', b=0, bottom=False); k = .80; m.prism([(a * k, (b + s * .14) * k - s * .14) for a, b in t], .0016, mat='satin', c='#ffc53d', b=0, bottom=False)
        m.prism([(a * s, b * s) for a, b in ((.03, .16), (-.09, -.10), (-.01, -.09), (-.04, -.33), (.10, -.02), (.02, -.03), (.07, .16))], .0020, mat='dark', c='#14161e', b=0, bottom=False)


def make_txcabinet(m):
    W, D, H = .70, .78, 1.92; f = -D / 2 + .02; c = tex.Canvas(1024, 256, '#e4e1d6'); s = tex.Canvas(768, 384, '#0a0f1e'); body = '#3c5a78'
    m.box(W, D, .09, 0, 0, 0, 'dark', BLACK, .004); m.box(W, D, H - .09, 0, 0, .09, 'plastic', body, .012, 2); m.box(W - .05, .012, H - .15, 0, f - .020, .12, 'plastic', '#dfe3ea', .006, 1); y = f - .026
    # meter panel: three needle meters, screen, push buttons
    for i in range(3):
        _vu(c, 4 + i * 340, 4, 330, 190); x = -.205 + i * .205
        m.box(.176, .016, .116, x, y - .006, 1.69, 'dark', BLACK, .006, 1); m.quad(.158, .091, x, y - .0146, 1.752, '-y', 'art', region(4 + i * 340, 4, 330, 190, 1024, 256)); m.box(.0016, .001, .072, x + .004, y - .0155, 1.712, 'dark', '#15130f', 0, rot=(0, (-22, 14, 30)[i], 0)); m.cyl(.009, .006, x, y - .0146, 1.712, '-y', 'dark', '#0c0d12', n=14); m.quad(.158, .091, x, y - .0195, 1.752, '-y', 'Glass')
    _eq(s, 10, 10, 480, 220, 1.1); _meters(s, 504, 10, 254, 364, 7, 1.5); s.rect(10, 244, 480, 130, '#121a2e', 10)
    for i in range(3):
        s.circ(40, 268 + i * 41, 13, (GREEN, GREEN, AMBER)[i]); s.label(70, 261 + i * 41, 150, 13, '#c9d2ea', .9, i); s.rect(270, 261 + i * 41, 200, 14, '#26304c', 7); s.rect(270, 261 + i * 41, 150 - i * 34, 14, TEAL, 7)
    m.box(.30, .012, .165, -.14, y - .004, 1.475, 'dark', BLACK, .004, 1); m.quad(.28, .14, -.14, y - .0106, 1.5575, '-y', 'Screen')
    for i in range(3):
        for j in range(3):
            m.box(.040, .010, .030, .080 + i * .055, y - .004, 1.595 - j * .050, 'Led' if (i + j * 3) in (0, 4, 5, 8) else 'dark', '#3a3f4f', .004, 1, led=('green', 'teal', 'teal', 'teal', 'teal', 'amber', 'red', 'red', 'red')[i + j * 3])
    m.cyl(.026, .006, .270, y, 1.585, '-y', 'satin', '#ffc53d', .002, 28); m.lathe([(.012, 0), (.012, .012), (.021, .014), (.021, .024, 1), (.016, .028), (0, .029)], .270, y - .004, 1.585, '-y', 'satin', '#d8322e', 28); m.knob(.270, y, 1.500, '-y', .018, .022, BLACK, None, 24, 45)
    # window with the power stage: glowing tube between copper coils and fins
    zc = 1.05; m.box(.56, .016, .60, 0, y - .004, .775, 'dark', BLACK, .008, 1); yy = y - .0125
    m.box(.50, .002, .54, 0, yy, .805, 'dark', '#0a0b10', 0)
    with m.at(0, yy - .002, 0):
        # shallow relief: everything sits just before the back wall of the window
        for i in range(13):
            m.box(.006, .020, .48, -.228 + i * .0135, -.010, .835, 'metal', '#b9bec8', .001)
        for k in range(2):
            z = .905 + k * .235; x = .045 + 0 * k; m.cyl(.034, .018, x, -.002, z - .075, 'z', 'metal', '#8d94a4', .003, 24); m.lathe([(.024, 0), (.030, .01), (.030, .075), (.020, .10), (.006, .108), (0, .109)], x, -.002, z - .057, 'z', 'satin', '#f2e3c8', 24, sharp=60); m.cyl(.016, .070, x, -.018, z - .045, 'z', 'Glow', n=16)
            for q in range(3):
                m.ring(.0305, .0016, x, -.002, z - .035 + q * .028, 'z', 'chrome', '#c6cbd6', 24, 5)
        P = []
        for i in range(7 * 16 + 1):
            t = i / 16 * 2 * math.pi; P.append((.165 + math.cos(t) * .036, -.004 + math.sin(t) * .020, .86 + i * .0036))
        m.tube(P, .0062, 'chrome', '#e08a52', 8); m.tube([(.165, -.004, .835), (.10, -.01, .83), (.045, -.01, .83)], .006, 'chrome', '#e08a52', 8); m.tube([(.165, -.004, 1.275), (.10, -.01, 1.285), (.045, -.01, 1.26), (.045, -.01, 1.215)], .006, 'chrome', '#e08a52', 8, 3)
    m.look.glow = '#ff9a3c'; m.quad(.50, .54, 0, y - .040, 1.075, '-y', 'Glass')
    for x, z, w, h in ((0, .788, .53, .016), (0, 1.346, .53, .016)):
        m.box(w, .030, h, x, y - .027, z, 'dark', BLACK, .003)
    for x in (-.258, .258):
        m.box(.016, .030, .574, x, y - .027, .788, 'dark', BLACK, .003)
        for z in (.80, 1.35):
            m.screw(x, y - .042, z, '-y', .005)
    # lower door: louvres, filter, handle, warning sign
    m.box(.58, .008, .58, 0, y - .002, .150, 'plastic', '#cfd4de', .005, 1)
    for i in range(11):
        m.box(.44, .022, .018, -.03, y - .012, .20 + i * .034, 'plastic', '#b4bac8', .004, rot=(28, 0, 0))
    m.tube([(.245, y, .36), (.245, y - .035, .365), (.245, y - .038, .44), (.245, y - .035, .515), (.245, y, .52)], .009, 'chrome', '#dfe2e8', 10, 3); _hazard(m, -.20, y - .0065, .655, .085)
    for i in range(3):
        m.led(.06 + i * .05, y - .0065, .665, '-y', .009, ('green', 'green', 'amber')[i], n=14)
    # top: blower, flanged coax with elbow, thick feeder to the wall
    m.cyl(.115, .05, -.16, -.10, H, mat='dark', c='#2a2e3b', n=32, b=.005); m.fan(.10, -.16, -.10, H + .035, 'z', 9); x0, y0 = .16, .10
    m.cyl(.060, .014, x0, y0, H, mat='chrome', c='#d9b46a', n=28)
    for i in range(6):
        t = math.radians(i * 60); m.cyl(.006, .010, x0 + math.cos(t) * .048, y0 + math.sin(t) * .048, H + .012, mat='chrome', c='#c6cbd6', n=6, b=.001)
    m.cyl(.036, .10, x0, y0, H + .01, mat='chrome', c='#d9905a', n=26); m.ring(.037, .005, x0, y0, H + .105, mat='chrome', c='#d9b46a', n=26, m=8); m.tube([(x0, y0, H + .10), (x0, y0, H + .20), (x0, y0 + .035, H + .275), (x0, y0 + .12, H + .305), (x0, y0 + .30, H + .31)], .034, 'rubber', '#101218', 16, 5)
    for i in range(3):
        m.ring(.035, .004, x0, y0 + .15 + i * .05, H + .308, 'y', 'satin', (CORAL, '#f4f5fb', CORAL)[i], 20, 6)
    m.cable([(-.02, .30, H), (-.02, .31, H + .12), (.0, .37, H + .24), (.0, .40, H + .25)], .010, '#15171f', 8); m.look.art = tex.save('txcabinet', c.a, 92); m.look.screen = tex.save('txcabinet_screen', s.a, 92)


def make_backup(m):
    """Flight case on castors with the lid leaning behind it."""
    W, D, H = .62, .56, .46; s = tex.Canvas(512, 256, '#0a0f1e'); _meters(s, 8, 8, 200, 240, 6, 1); _eq(s, 220, 8, 284, 150, 1); s.rect(220, 170, 284, 78, '#1d4a52', 10); s.circ(262, 209, 22, AMBER); s.label(300, 200, 170, 18, '#f4f5fb', .9, 3); c = tex.Canvas(1024, 704, '#2b3145')
    for x in (-.24, .24):
        for y in (-.20, .20):
            m.cyl(.040, .030, x - .015, y, .040, 'x', 'rubber', '#101218', .006, 20, bottom=True); m.cyl(.018, .034, x - .017, y, .040, 'x', 'metal', STEEL, .003, 14, bottom=True); m.box(.07, .08, .010, x, y, .084, 'metal', STEEL, .002); m.box(.006, .05, .05, x + .022, y, .040, 'metal', STEEL, .001); m.box(.006, .05, .05, x - .022, y, .040, 'metal', STEEL, .001)

    def case(h, front):
        m.box(W, D, h, 0, 0, 0, 'dark', '#1b1e28', .004)
        for x in (-W / 2, W / 2):
            for y in (-D / 2, D / 2):
                m.box(.030, .030, h, x * .975, y * .97, 0, 'metal', STEEL, .006, 1)
                for z in (0, h):
                    m.ball(.024, x * .97, y * .965, min(max(z, .014), h - .014), 'chrome', '#c6cbd6', 14)
            for z in (0, h - .030):
                m.box(.030, D - .03, .030, x * .975, 0, z, 'metal', STEEL, .006, 1)
        for z in (0, h - .030):
            for y in (-D / 2, D / 2):
                m.box(W - .03, .030, .030, 0, y * .97, z, 'metal', STEEL, .006, 1)
    with m.at(z=.094):
        case(H, True); f = -D / 2; p = Panel(m, c, 4, 4, .54, .37, 1800); m.box(.54, .004, .37, 0, f - .003, .045, 'metal', '#9aa0ac', .001, faces={'-y': ('art', p.uv())})
        with m.face(0, f - .005, .23):
            p.print_rect(0, .11, .52, .13, '#363d55', .004); p.print_rect(0, -.055, .52, .18, '#1f2434', .004); m.box(.20, .105, .006, -.145, .110, 0, 'dark', BLACK, .003); m.quad(.186, .093, -.145, .110, .0064, 'z', 'Screen')
            for i in range(4):
                p.knob(.0 + i * .062, .125, .015, .018, BLACK, (TEAL, '#f4f5fb', '#f4f5fb', CORAL)[i], -60 + i * 40, 22); p.button(.0 + i * .062, .078, .030, .014, '#3a3f50', ('green', 'amber', None, None)[i], .005); p.caption(i * .062, .097, .03, seed=i)
            for s_ in (-1, 1):
                m.fan(.062, s_ * .175, -.055, .0, 'z', 9, '#2a2e3b'); m.ring(.066, .003, s_ * .175, -.055, .001, 'z', 'chrome', '#8d94a4', 36, 6)
            m.vents(.17, .11, 0, -.055, 0, 11, 'z')
        for s_ in (-1, 1):
            x = s_ * (W / 2 + .002); m.box(.004, .16, .09, x, 0, .24, 'metal', '#8d94a4', .003); m.tube([(x + s_ * .003, -.055, .305), (x + s_ * .022, -.055, .30), (x + s_ * .022, .055, .30), (x + s_ * .003, .055, .305)], .007, 'rubber', '#15171f', 8)
            m.box(.05, .014, .06, s_ * .18, f - .012, .405, 'metal', STEEL, .003)
        m.cyl(.018, .012, .14, .04, H, mat='chrome', c='#d9b46a', n=20); m.cyl(.013, .03, .14, .04, H + .01, mat='chrome', c='#c6cbd6', n=18); m.tube([(.14, .04, H + .03), (.14, .05, H + .10), (.10, .14, H + .14), (.0, .22, H + .09), (-.06, .30, H - .05), (-.08, .36, .0), (-.10, .40, -.085)], .011, 'rubber', '#101218', 10, 6)
        _hazard(m, -.18, .12, H + .0005, .09, 'z'); m.paper(.15, .21, .02, -.14, H + .0005, -8, lines=7)
    m.look.screen = tex.save('backup_screen', s.a, 92); m.look.art = tex.save('backup', c.a, 92)


def make_aircon(m):
    W, D, H = .80, .50, 1.80; yb = .18; f = yb - D / 2; w = '#cdd2da'
    with m.at(0, yb, 0):
        m.box(W - .04, D - .04, .06, 0, 0, 0, 'dark', BLACK, .004); m.box(W, D, H - .05, 0, 0, .05, 'plastic', w, .035, 3)
    # air intake below: filter behind rounded slats
    m.box(.66, .010, .50, 0, f - .001, .14, 'dark', '#3a3f4f', .008, 1)
    for i in range(12):
        m.box(.63, .020, .014, 0, f - .008, .165 + i * .038, 'plastic', w, .005, 1, rot=(-25, 0, 0))
    # middle: round fan behind rings
    zc = .965; m.cyl(.235, .006, 0, f + .002, zc, '-y', 'dark', '#0c0d12', .002, 48)
    with m.node('fan', 0, f - .006, zc):
        m.fan(.205, 0, f - .006, zc, '-y', 5, '#5b6170', guard=False)
    for i in range(9):
        m.ring(.040 + i * .0235, .0026, 0, f - .024, zc, '-y', 'chrome', '#c6cbd6', 44, 5)
    for i in range(8):
        t = math.radians(i * 45); m.bar((math.cos(t) * .03, f - .0225, zc + math.sin(t) * .03), (math.cos(t) * .234, f - .016, zc + math.sin(t) * .234), .0028, 'chrome', '#c6cbd6', 5)
    m.ring(.238, .010, 0, f - .008, zc, '-y', 'plastic', '#c9ced8', 56, 8); m.cyl(.034, .008, 0, f - .022, zc, '-y', 'plastic', '#c9ced8', .003, 24)
    # outlet above with swinging louvres
    m.box(.66, .012, .24, 0, f - .002, 1.475, 'dark', '#0c0d12', .010, 1)
    for i in range(6):
        m.box(.62, .034, .008, 0, f - .012, 1.497 + i * .036, 'plastic', w, .003, rot=(30, 0, 0))
    for i in range(7):
        m.box(.005, .010, .20, -.27 + i * .09, f - .006, 1.492, 'dark', '#5b6170', .001)
    # control panel
    s = tex.Canvas(256, 128, '#08121c'); s.ring(64, 64, 44, 10, '#26304c', a0=225, a1=495); s.ring(64, 64, 44, 10, BLUE, a0=225, a1=400)
    for i in range(3):
        s.line(64, 64 - 22, 64, 64 + 22, 5, '#f4f5fb') if i == 0 else s.line(64 - 19, 64 + (11 if i == 1 else -11), 64 + 19, 64 - (11 if i == 1 else -11), 5, '#f4f5fb')
    for i in range(8):
        s.rect(130 + i * 14, 100 - (i * 29 % 60) - 14, 10, (i * 29 % 60) + 14, TEAL, 3)
    m.box(.24, .010, .10, -.20, f - .004, 1.335, 'glossdark', '#0c0d12', .005, 1); m.quad(.15, .075, -.235, f - .0092, 1.385, '-y', 'Screen')
    for i in range(3):
        m.led(-.125, f - .0092, 1.408 - i * .022, '-y', .005, ('green', 'blue', 'off')[i], n=10)
    for s_ in (-1, 1):
        for i in range(5):
            m.box(.003, .20, .010, s_ * (W / 2 + .0005), yb, .25 + i * .03, 'dark', '#8d94a4', .001)
    for x in (-.37, .37):
        for z in (.10, .68, 1.28, 1.76):
            m.screw(x, f, z, '-y', .005, '#8d94a4')
    # pipes: two insulated lines and the drain
    yy = yb + .10
    for x, r, c in ((.22, .030, '#eceef4'), (.14, .019, '#2b2f3c')):
        m.cyl(r * 1.35, .016, x, yy, H, mat='chrome', c='#d9905a', n=20); m.tube([(x, yy, H + .01), (x, yy, H + .24), (x, yy + .025, H + .30), (x, yy + .08, H + .325), (x, yy + .195, H + .33)], r, 'rubber' if c[1] == '2' else 'matte', c, 14, 5)
        for z in (.08, .17):
            m.ring(r, .003, x, yy, H + z, mat='satin', c=BLUE if r > .02 else CORAL, n=18, m=5)
    m.box(.20, .020, .05, .18, yy + .03, H + .12, 'metal', '#8d94a4', .003); m.box(.03, .03, .13, .18, yy + .035, H, 'metal', '#8d94a4', .003); m.cable([(-.30, yb + .25, .30), (-.30, yb + .275, .25), (-.31, yb + .28, .10), (-.33, yb + .25, .012), (-.38, yb + .18, .010)], .009, '#c9ced8', 8, mat='satin')
    m.lathe([(.035, .002), (.035, .004), (.028, .004)], -.42, yb + .10, 0, mat='chrome', c='#b9bec8', n=20); m.lathe([(.028, .003), (0, .003)], -.42, yb + .10, 0, mat='dark', c='#14161e', n=16); m.cable([(-.38, yb + .18, .010), (-.41, yb + .13, .012), (-.42, yb + .10, .006)], .009, '#c9ced8', 8, mat='satin'); m.look.screen = tex.save('aircon_screen', s.a, 92)


def make_battery(m):
    W, D, H = .70, .76, 1.60; f = -D / 2 + .02; body = '#2f3646'; s = tex.Canvas(512, 256, '#0a0f1e')
    s.frame(20, 40, 210, 110, 8, '#f4f5fb', 14); s.rect(232, 74, 16, 42, '#f4f5fb', 5)
    for i in range(5):
        s.rect(36 + i * 37, 56, 30, 78, GREEN if i < 4 else '#1d3a2a', 5)
    s.wave(276, 30, 220, 110, TEAL, 5, 6, 4)
    for i in range(3):
        s.rect(20, 172 + i * 26, 476, 16, '#1a2440', 8); s.rect(20, 172 + i * 26, (380, 260, 440)[i], 16, (GREEN, AMBER, BLUE)[i], 8)
    # carcass with an open front behind glass
    for x in (-W / 2 + .02, W / 2 - .02):
        m.box(.04, D - .04, H - .08, x, 0, .08, 'dark', body, .010, 1)
    m.box(W - .04, .02, H - .1, 0, D / 2 - .03, .08, 'dark', body, .002); m.box(W, D - .04, .045, 0, 0, H - .045, 'dark', body, .012, 2); m.box(W - .02, D - .06, .08, 0, 0, 0, 'dark', BLACK, .004); m.box(W - .05, D - .08, .01, 0, 0, .08, 'dark', '#1b1e28', .001)
    # control head
    m.box(W - .05, .05, .30, 0, f + .016, 1.255, 'dark', '#3a4256', .010, 1); y = f - .009; m.box(.28, .010, .15, -.155, y - .002, 1.345, 'glossdark', '#05060a', .005, 1); m.quad(.26, .13, -.155, y - .0074, 1.42, '-y', 'Screen')
    for i in range(4):
        m.box(.036, .008, .026, .045 + i * .050, y - .002, 1.455, 'Led' if i in (0, 2) else 'dark', '#5b6170', .004, 1, led=('green', 'green', 'amber', 'off')[i])
    m.cyl(.030, .006, .085, y, 1.385, '-y', 'dark', BLACK, .002, 28); m.knob(.085, y - .006, 1.385, '-y', .021, .018, '#c9322e', None, 26, 45); m.cyl(.013, .005, .165, y, 1.385, '-y', 'chrome', '#c6cbd6', .002, 18); m.cyl(.0085, .004, .165, y - .004, 1.385, '-y', 'Led', led='blue', n=14); _hazard(m, .255, y - .0005, 1.385, .065); m.vents(.60, .045, 0, y, 1.292, 34, '-y', vertical=True)
    # four shelves with battery blocks, red and black links, a small light on each
    for k in range(4):
        z = .125 + k * .275; m.box(W - .08, D - .12, .012, 0, .0, z - .012, 'metal', '#8d94a4', .002)
        for i in range(4):
            x = -.2175 + i * .145; yy = f + .13
            m.box(.128, .20, .165, x, yy, z, 'plastic', '#e8eaf0' if False else '#3f6f8f', .006, 1); m.box(.130, .202, .030, x, yy, z + .150, 'dark', BLACK, .005); m.box(.094, .003, .070, x, yy - .1005, z + .050, 'satin', '#f4f5fb', .003); m.box(.094, .0036, .016, x, yy - .1005, z + .104, 'satin', (TEAL, TEAL, AMBER, TEAL)[(i + k) % 4], .002)
            for q in range(3):
                m.box(.014, .0036, .020, x - .025 + q * .025, yy - .1015, z + .068, 'dark', '#2a2e3b', .001)
            m.led(x + .048, yy - .101, z + .162, '-y', .0036, 'green' if (i * 3 + k) % 7 else 'amber')
            for q, cc in ((-.036, '#c9322e'), (.036, '#14161e')):
                m.cyl(.011, .016, x + q, yy - .05, z + .180, mat='chrome', c='#c9b06a', n=14); m.cyl(.014, .006, x + q, yy - .05, z + .180, mat='satin', c=cc, n=14)
            if i < 3:
                m.tube([(x + .036, yy - .05, z + .196), (x + .052, yy - .052, z + .214), (x + .092, yy - .052, z + .214), (x + .109, yy - .05, z + .196)], .0065, 'satin', '#c9322e' if i % 2 else '#1b1e28', 8, 3)
        m.cable([(.254, f + .08, z + .196), (.285, f + .07, z + .18), (.295, f + .06, z + .05), (.297, f + .055, z - .10 if k else z - .02)], .006, '#c9322e' if k % 2 else '#15171f', 7)
    # glass door in a steel frame
    for z, h in ((.095, .030), (1.215, .030)):
        m.box(W - .05, .020, h, 0, f - .002, z, 'metal', '#9aa0ac', .004, 1)
    for x in (-.31, .31):
        m.box(.030, .020, 1.15, x, f - .002, .095, 'metal', '#9aa0ac', .004, 1)
    m.quad(.595, 1.092, 0, f - .002, .67, '-y', 'Glass'); m.tube([(.31, f - .010, .58), (.31, f - .045, .585), (.31, f - .045, .755), (.31, f - .010, .76)], .008, 'chrome', '#dfe2e8', 10, 3)
    for z in (.20, .67, 1.13):
        m.cyl(.009, .07, -.322, f - .012, z, mat='chrome', c='#c6cbd6', n=12)
    m.box(.60, .006, .006, 0, f + .02, 1.212, 'Led', b=0, led='white')
    for s_ in (-1, 1):
        m.vents(.44, .12, s_ * W / 2, 0, 1.44, 7, 'x' if s_ > 0 else '-x'); m.vents(.44, .12, s_ * W / 2, 0, .2, 7, 'x' if s_ > 0 else '-x')
    m.fan(.11, 0, .06, H - .004, 'z', 9); m.ring(.114, .004, 0, .06, H + .001, mat='chrome', c='#8d94a4', n=40, m=6); m.tube([(.22, .24, H - .01), (.22, .24, H + .10), (.22, .27, H + .16), (.22, .38, H + .17)], .020, 'rubber', '#c96a1e', 12, 5); m.tube([(.15, .24, H - .01), (.15, .24, H + .08), (.15, .27, H + .14), (.15, .38, H + .15)], .014, 'rubber', '#15171f', 10, 5); m.look.screen = tex.save('battery_screen', s.a, 92)


def _tool(m, kind, x, y, z, c):
    """Hand tools flat against a board that looks along -Y."""
    with m.face(x, y, z, '-y'):
        m.cyl(.0035, .03, 0, 0, 0, 'z', 'chrome', '#9aa0ac', .001, 8)
        if kind == 'driver':
            m.tube([(0, .02, .014), (0, -.085, .014)], [.013, .011], 'satin', c, 10); m.bar((0, -.085, .014), (0, -.19, .014), .003, 'chrome', '#c6cbd6', 8)
        elif kind == 'pliers':
            for s in (-1, 1):
                m.tube([(s * .004, .035, .013), (s * .007, .015, .013), (-s * .004, 0, .013), (-s * .018, -.05, .013), (-s * .016, -.12, .013)], [.004, .007, .008, .0075, .0065], 'satin' if s > 0 else 'satin', c, 8, 3)
            m.cyl(.010, .022, 0, .004, .002, 'z', 'chrome', '#c6cbd6', .002, 14)
        elif kind == 'spanner':
            m.box(.014, .13, .006, 0, -.07, .008, 'chrome', '#c6cbd6', .002); m.ring(.011, .005, 0, 0, .011, 'z', 'chrome', '#c6cbd6', 16, 6); m.ring(.013, .005, 0, -.145, .011, 'z', 'chrome', '#c6cbd6', 16, 6, arc=270, start=-45)
        elif kind == 'hammer':
            m.tube([(0, .01, .016), (0, -.20, .016)], [.009, .012], 'birch', '#d9b07a', 10); m.cyl(.014, .075, -.035, .012, .016, 'x', 'metal', '#8d94a4', .003, 14, bottom=True)
        elif kind == 'snips':
            for s in (-1, 1):
                m.tube([(s * .005, .03, .013), (-s * .003, 0, .013), (-s * .022, -.04, .013), (-s * .024, -.09, .013)], [.003, .006, .006, .006], 'satin', c, 8, 3)


def make_techdesk(m):
    T = .76; yb = .52; s = tex.Canvas(1024, 1024, '#0a0f1e'); playout(s, 0, 0, 1024, 576, 1)
    s.rect(0, 580, 512, 440, '#08140f')
    for i in range(1, 10):
        s.line(i * 51, 580, i * 51, 1020, 1.5, '#1d4a38'); s.line(0, 580 + i * 44, 512, 580 + i * 44, 1.5, '#1d4a38')
    P = [(4 + i * 4, 740 + 90 * math.sin(i * .15) * (1 - .3 * math.sin(i * .021))) for i in range(126)]; Q = [(4 + i * 4, 920 + (36 if (i // 14) % 2 else -36)) for i in range(126)]
    for a, b in zip(P, P[1:]):
        s.line(*a, *b, 5, GREEN)
    for a, b in zip(Q, Q[1:]):
        s.line(*a, *b, 5, AMBER)
    s.rect(520, 580, 500, 440, '#9fb89a'); s.label(560, 760, 400, 90, '#1b2a1c', .9, 2); s.rect(560, 640, 120, 30, '#1b2a1c', 8); s.rect(560, 930, 400, 20, '#1b2a1c', 6, .5)
    # bench: laminated top, steel frame, drawers, back board with shelf and light
    m.box(1.86, .76, .036, 0, yb, T - .036, 'plastic', '#d9dde6', .004); m.box(1.865, .012, .040, 0, yb - .380, T - .038, 'birch', '#ffffff', .004)
    for x in (-.88, .88):
        for y in (yb - .33, yb + .33):
            m.box(.045, .045, T - .036, x, y, 0, 'dark', '#3a4256', .004)
        m.box(.035, .62, .035, x, yb, .10, 'dark', '#3a4256', .003); m.box(.035, .035, 1.0, x, yb + .345, T - .036, 'dark', '#3a4256', .003)
    m.box(1.72, .035, .05, 0, yb + .33, .30, 'dark', '#3a4256', .003)
    with m.at(.62, yb - .02, .03):
        m.box(.42, .62, .62, 0, 0, 0, 'plastic', '#b8433a', .008, 1)
        for i, (z, h) in enumerate(((.03, .24), (.285, .15), (.45, .15))):
            m.box(.385, .014, h, 0, -.314, z, 'plastic', '#cf5247', .005, 1); m.box(.20, .020, .016, 0, -.330, z + h - .035, 'metal', STEEL, .004, 1)
    m.box(1.76, .016, .62, 0, yb + .340, .98, 'birch', '#e9dcc4', .003); yy = yb + .331
    for i in range(24):
        for j in range(8):
            m.cyl(.0045, .0008, -.84 + i * .073, yy + .0008, 1.03 + j * .073, '-y', 'dark', '#4a3a26', 0, 6)
    for i, (k, c) in enumerate((('driver', CORAL), ('driver', AMBER), ('driver', BLUE), ('driver', GREEN), ('pliers', '#c9322e'), ('pliers', '#2f6fc4'), ('snips', '#ffc53d'), ('spanner', ''), ('spanner', ''), ('hammer', ''))):
        _tool(m, k, -.80 + i * .070 + (.02 if i > 3 else 0) + (.03 if i > 8 else 0), yy, 1.50, c)
    # cable spools on a rod, sorted boxes
    m.bar((.10, yy - .085, 1.44), (.84, yy - .085, 1.44), .007, 'chrome', '#c6cbd6')
    for x in (.10, .84):
        m.box(.016, .10, .05, x, yy - .048, 1.415, 'dark', '#3a4256', .003)
    for i, c in enumerate(('#c9322e', '#15171f', '#ffc53d', '#2f6fc4', '#3a9f76', '#e8eaf0')):
        x = .165 + i * .112; m.cyl(.034, .070, x - .035, yy - .085, 1.44, 'x', 'satin', c, .004, 22)
        for q in (-.041, .035):
            m.cyl(.058, .006, x + q, yy - .085, 1.44, 'x', 'plastic', '#2a2e3b', .0015, 26, bottom=True)
        for q in range(7):
            m.ring(.0345, .0022, x - .030 + q * .010, yy - .085, 1.44, 'x', 'satin', c, 18, 4)
        m.cable([(x, yy - .119, 1.43), (x + .004, yy - .122, 1.37), (x - .006, yy - .115, 1.31 - .02 * (i % 3))], .0025, c, 5, 4, 'satin')
    for i in range(7):
        x = .17 + i * .100; c = (BLUE, BLUE, CORAL, AMBER, BLUE, TEAL, AMBER)[i]; m.prism([(-.046, 0), (-.046, .045), (-.030, .045), (.040, .062), (.046, .062), (.046, 0)], .088, x - .044, yy - .050, 1.14, 'satin', c, .002, 'x', sharp=20); m.box(.076, .068, .006, x, yy - .046, 1.183, 'dark', ('#3a3f4f', '#15171f', '#2a2e3b')[i % 3], .002)
        for q in range(5):
            m.cyl(.006, .012, x - .026 + q * .013, yy - .064 + (q * 7 % 3) * .012, 1.188, mat='chrome', c=('#c9b06a', '#c6cbd6')[q % 2], b=.002, n=8)
    m.box(1.70, .05, .035, 0, yy - .05, 1.625, 'metal', '#9aa0ac', .004); m.box(1.62, .032, .006, 0, yy - .05, 1.620, 'Glow', b=.001); m.look.glow = '#fff1d8'
    for x in (-.80, .80):
        m.box(.018, .06, .035, x, yy - .01, 1.625, 'dark', '#3a4256', .002)
    z = T
    # monitor on a foot, keyboard, mouse
    with m.at(-.56, yb + .17, 0, rz=-14):
        m.box(.20, .16, .010, 0, 0, z, 'dark', BLACK, .004); m.box(.045, .020, .20, 0, .03, z, 'dark', BLACK, .004)
        with m.at(0, 0, z + .26):
            m.monitor(.50, .30, region(0, 0, 1024, 576, 1024, 1024), 4)
    from furniture import keyboard, mouse
    keyboard(m, -.60, yb - .14, z, -10); mouse(m, -.315, yb - .18, z, -10)
    # mat with a board under repair
    m.box(.46, .32, .003, .02, yb - .18, z, 'rubber', '#1f6f5a', .001); z2 = z + .003; m.box(.15, .10, .003, .0, yb - .16, z2, 'satin', '#1d7a4a', .0008, rot=(0, 0, 8))
    with m.at(0, yb - .16, z2 + .003, rz=8):
        for x, y, w, d, h, c in ((-.045, .02, .022, .022, .004, BLACK), (.015, .012, .030, .012, .005, BLACK), (.045, -.02, .018, .018, .003, BLACK), (-.03, -.028, .030, .008, .004, '#2a2e3b')):
            m.box(w, d, h, x, y, 0, 'dark', c, .0008)
        for i in range(6):
            m.cyl(.0042, .010, -.06 + i * .011, .042, 0, mat='satin', c=('#2f6fc4', '#15171f')[i % 2], n=10, top=('chrome', '#c6cbd6'))
        for i in range(9):
            m.box(.006, .0026, .002, .02 + (i % 3) * .011, -.035 + (i // 3) * .006, 0, 'satin', ('#d9b07a', '#c9322e', '#e8eaf0')[i % 3], 0)
    # soldering station with iron in its stand and a curl of tin
    with m.at(.34, yb + .10, z, rz=10):
        m.box(.14, .16, .095, 0, 0, 0, 'dark', '#2a2e3b', .010, 1); m.box(.10, .002, .035, 0, -.0805, .050, 'dark', '#05060a', .001); m.box(.060, .001, .018, -.012, -.0822, .058, 'Led', b=0, led='amber'); m.knob(.0, -.080, .027, '-y', .013, .014, BLACK, AMBER, 20, 30); m.led(.045, -.080, .027, '-y', .004, 'red')
    with m.at(.50, yb - .06, z):
        m.box(.085, .12, .014, 0, 0, 0, 'dark', BLACK, .004); m.lathe([(.027, 0), (.029, .012), (.020, .022)], .0, -.030, .014, mat='satin', c='#d9b04a', n=20); P = []
        for i in range(8 * 12 + 1):
            t = i / 12 * 2 * math.pi; r = .012 + .006 * i / 96; P.append((math.cos(t) * r, .020 - .0006 * i * .55 + math.sin(t) * r * .8 + .035 - .035, .025 + i * .0009))
        m.tube(P, .0016, 'chrome', '#c6cbd6', 5, caps=False); m.tube([(0, -.010, .07), (0, -.048, .150), (0, -.075, .205)], [.006, .009, .011], 'satin', '#2f6fc4', 12); m.tube([(0, -.010, .07), (0, .012, .028)], [.004, .0015], 'chrome', '#d9b46a', 8); m.cable([(0, -.075, .205), (0, -.10, .22), (-.06, -.06, .14), (-.12, .05, .03), (-.14, .10, .04)], .004, '#2f6fc4')
    # oscilloscope
    with m.at(.72, yb + .12, z, rz=16):
        m.box(.30, .15, .175, 0, 0, .012, 'plastic', '#c9ced8', .012, 1); m.box(.285, .006, .160, 0, -.0765, .0195, 'dark', '#2a2e3b', .004, 1); m.quad(.145, .118, -.060, -.0800, .110, '-y', 'Screen', region(0, 580, 512, 440, 1024, 1024)); m.tube([(-.10, .0, .187), (-.10, .0, .225), (.10, .0, .225), (.10, .0, .187)], .008, 'dark', BLACK, 8, 3)
        for i in range(3):
            for j in range(3):
                m.knob(.045 + i * .038, -.0795, .150 - j * .034, '-y', .0085 if j else .011, .012, BLACK, (None, GREEN, AMBER)[j], 14, i * 50 - 40)
        for i in range(3):
            m.plug(.045 + i * .038, -.0795, .040, '-y', 'bnc')
        m.cable([(.045, -.093, .040), (.04, -.13, .03), (-.05, -.20, .006), (-.18, -.25, .006), (-.34, -.30, .008)], .003); m.cable([(.083, -.093, .040), (.08, -.14, .02), (.0, -.24, .006), (-.25, -.33, .006), (-.38, -.33, .012)], .003, '#c9322e')
        for x in (-.12, .12):
            m.box(.02, .12, .014, x, 0, 0, 'rubber', BLACK, .003)
    # multimeter, mug, notes, magnifying lamp
    with m.at(.36, yb - .28, z, rz=-20):
        m.box(.075, .15, .032, 0, 0, 0, 'satin', '#f2b32a', .008, 1); m.box(.062, .136, .004, 0, 0, .030, 'dark', '#2a2e3b', .003); m.quad(.050, .036, 0, .042, .0345, 'z', 'Screen', region(520, 580, 500, 440, 1024, 1024)); m.knob(0, -.010, .034, 'z', .017, .008, BLACK, None, 20, 60)
        for i, c in enumerate(('#c9322e', '#15171f')):
            m.cyl(.005, .012, -.014 + i * .028, -.052, .034, mat='satin', c=c, n=10); m.cable([(-.014 + i * .028, -.052, .045), (-.02 + i * .03, -.09, .03), (-.10 + i * .02, -.07, .004), (-.20, .03 + i * .03, .005)], .0022, c, mat='satin')
    m.mug(-.84, yb - .22, z, '#4da3ff', 120); m.note(-.79, yy - .001, 1.10, '-y', '#ffe27a', .06, 6); m.note(-.71, yy - .001, 1.09, '-y', '#9fe6de', .06, -5); m.coil(-.82, yb + .05, z, .05, .003, 4, '#c9322e')
    with m.at(-.14, yb + .30, z):
        m.cyl(.022, .04, mat='dark', c='#3a4256', n=16); m.tube([(0, 0, .03), (0, .0, .30)], .006, 'chrome', '#c6cbd6', 8); m.tube([(0, 0, .30), (.06, -.26, .42)], .006, 'chrome', '#c6cbd6', 8); m.ball(.014, 0, 0, .30, 'dark', '#3a4256', 12)
        with m.at(.07, -.30, .40, rx=12):
            m.ring(.062, .012, mat='plastic', c='#e8eaf0', n=36, m=8); m.ring(.050, .004, z=-.010, mat='Glow', n=30, m=6); m.lathe([(.051, 0), (.03, .006), (0, .008)], mat='Glass', n=30)
    # chair, pulled back a little
    with m.at(-.08, -.36, 0, rz=172):
        m.chair('#3c6fb0')
    m.place('place_seat', -.08, -.36, 0, 180); m.look.screen = tex.save('techdesk_screen', s.a, 92)
