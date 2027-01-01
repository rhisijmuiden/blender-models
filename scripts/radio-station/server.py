"""The server room: the server cabinet, rack servers, network, storage and broadcast encoders, and the generator."""
import math
import tex
from kit import rounded, region
from studio import Panel, _meters, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from tech import U, KW, KH, KP, BLACK, GRAPH, STEEL, _kit, _handles, _save, _hazard

AQUA = '#39d3c6'; ORANGE = '#f08a24'


def holes(c, x, y, w, h, step, r, col):
    """Perforated sheet on a canvas: rows of holes, every other row shifted."""
    j = 0; yy = y + step / 2
    while yy < y + h - r:
        xx = x + step / 2 + (step / 2 if j % 2 else 0)
        while xx < x + w - r:
            c.circ(xx, yy, r, col); xx += step
        yy += step * .87; j += 1


def tray(m, x, y, w, h, c='#2a2e3b', lit='green', busy='blue', tab=TEAL, up=False):
    """Drive tray on a front: grille, lever, release tab and two lights. up = the tray stands on its end."""
    with m.at(x, y, 0, rz=90 if up else 0):
        if up:
            w, h = h, w
        m.box(w - .0022, h - .0022, .007, 0, 0, 0, 'dark', c, .0012, skip='-z')
        for i in range(3):
            m.quad(w * .60, h * .085, -w * .13, h * (.32 - i * .17), .0072, 'z', 'dark', c='#05060a')
        m.box(w * .66, h * .26, .0035, -w * .11, -h * .27, .0068, 'dark', '#4a5064', .0008, skip='-z'); m.box(w * .07, h * .60, .003, w * .29, 0, .0068, 'satin', tab, .0008, skip='-z')
        for i, q in enumerate((lit, busy)):
            m.led(w * .41, h * (.20 - .40 * i), .0068, 'z', min(.0026, h * .12), q, True)


def _case(m, u, depth, face_c):
    """Steel server case of u units, front at y = -0.2; gives the panel to fill, like a rack unit."""
    H = u * U - .002; c = tex.Canvas(1024, int(H * KP) + 8, face_c); f = -.2; p = Panel(m, c, 4, 4, KW, H, KP); b = f + .004 + depth
    m.box(.440, depth, H - .004, 0, f + .004 + depth / 2, .002, 'metal', '#8d94a4', .0015); m.box(KW, .006, H, 0, f + .003, 0, 'dark', BLACK, .0008, faces={'-y': ('art', p.uv())})
    for s in (-1, 1):
        for i in range(u):
            m.cyl(.0046, .003, s * .2335, f, (i + .5) * U - .001, '-y', 'chrome', '#b9bec8', .001, 10)
        # slide rail along the side
        m.box(.004, depth * .86, min(.030, H * .5), s * .2215, f + .03 + depth * .45, H * .25, 'metal', '#5b6170', .001)
    # lid: seam, latch, label, air slots
    t = H - .002; m.box(.436, .0016, .0008, 0, f + .17, t, 'dark', '#14161e', 0, skip='-z'); m.box(.060, .030, .004, 0, f + .215, t, 'satin', '#2f6fc4', .0015, skip='-z'); m.quad(.10, .06, -.13, f + .26, t + .0008, 'z', 'paper', c='#e8eaf0')
    for i in range(4):
        m.quad(.07 - i * .011, .004, -.137 - i * .0055 + .008, f + .278 - i * .012, t + .0014, 'z', 'paper', c='#56618a')
    m.vents(.36, .05, 0, b - .07, t, 20, 'z', vertical=True, rib='#8d94a4', depth=.0015)
    for x in (-.20, .20):
        for y in (.04, .14, .30, depth - .03):
            m.screw(x, f + y, t, 'z', .003)
    # back: power modules, ports, fans
    hh = min(.036, H * .82)
    for i in range(2):
        x = -.172 + i * .092; m.box(.086, .004, hh, x, b + .002, .004, 'dark', GRAPH, .001); m.box(.030, .003, hh * .55, x - .018, b + .005, .004 + hh * .22, 'dark', '#05060a', 0); m.tube([(x + .014, b + .004, .010), (x + .014, b + .018, .012), (x + .034, b + .018, .012), (x + .034, b + .004, .010)], .0026, 'dark', '#3a3f4f', 6); m.led(x + .034, b + .004, hh - .003, 'y', .002, 'green')
    for i in range(6):
        m.plug(.02 + i * .020, b, hh * .5 + .002, 'y', 'rj45')
    m.box(.030, .004, .012, .175, b + .002, hh * .30, 'dark', '#2a4fa0', .001)
    if u > 1:
        for i in range(4 if u == 2 else 3):
            r = .017 if u == 2 else .040; m.fan(r, -.14 + i * (.09 if u == 2 else .13), b, H - r - .006, 'y', 7, guard_c='#8d94a4')
    return c, p, f, H


def _power(m, x, y, r=.006, led='teal'):
    m.cyl(r, .003, x, y, 0, 'z', 'metal', STEEL, .0008, 18); m.ring(r * 1.25, r * .16, x, y, .0005, 'z', 'Led', n=20, m=5, led=led)


def make_server_1(m):
    c, p, f, H = _case(m, 1, .56, '#1b1e29'); s = tex.Canvas(256, 128, '#06121a')
    s.wave(8, 10, 150, 60, TEAL, 3, 6, 4); s.rect(8, 88, 240, 14, '#16304a', 6); s.rect(8, 88, 150, 14, GREEN, 6); s.rect(8, 108, 240, 12, '#16304a', 6); s.rect(8, 108, 96, 12, AMBER, 6); s.ring(206, 40, 28, 9, '#16304a', a0=0, a1=360); s.ring(206, 40, 28, 9, TEAL, a0=0, a1=230)
    with m.face(0, f, H / 2):
        for i in range(5):
            for j in range(2):
                tray(m, -.170 + i * .0665, .0088 - j * .0176, .0655, .0172, '#2a2e3b', 'green', ('blue', 'off')[(i * 3 + j) % 4 == 0], ORANGE)
        _power(m, -.2155, .008); m.led(-.2155, -.010, 0, 'z', .0022, 'green'); m.led(-.2095, -.010, 0, 'z', .0022, 'blue'); m.led(-.2215, -.010, 0, 'z', .0022, 'offred')
        m.box(.046, .030, .004, .160, .002, 0, 'glossdark', '#05060a', .0012, skip='-z'); m.quad(.041, .024, .160, .002, .0043, 'z', 'Screen')
        for i in range(2):
            m.box(.013, .006, .002, .197, .008 - i * .012, 0, 'metal', '#8d94a4', .0006); m.quad(.010, .003, .197, .007 - i * .012, .0024, 'z', 'dark', c='#1f4fa8')
        m.box(.010, .030, .010, .2145, 0, 0, 'satin', TEAL, .002, skip='-z'); m.box(.404, .0018, .0015, -.006, -H / 2 + .0016, 0, 'Led', b=0, led='teal', skip='-z')
    _save(m, c, s)


def _status(s, x, y, w, h, seed=0):
    """Server status picture: load curve, bars for the drives, a ring."""
    s.rect(x, y, w, h, '#071019', 0); s.rect(x, y, w, h * .14, '#12304a', 0); s.label(x + w * .04, y + h * .035, w * .3, h * .07, '#dff6f4', .9, seed); s.circ(x + w * .94, y + h * .07, h * .04, GREEN)
    s.wave(x + w * .03, y + h * .20, w * .58, h * .34, TEAL, seed + 2, w * .012, w * .007); s.ring(x + w * .80, y + h * .40, h * .17, h * .055, '#16304a', a0=0, a1=360); s.ring(x + w * .80, y + h * .40, h * .17, h * .055, (TEAL, AMBER, BLUE)[seed % 3], a0=0, a1=250 - seed * 30)
    for i in range(4):
        v = .9 - .18 * ((i * 3 + seed) % 5); s.label(x + w * .03, y + h * (.64 + i * .085), w * .16, h * .045, '#8f97b5', .9, seed + i); s.rect(x + w * .24, y + h * (.64 + i * .085), w * .72, h * .045, '#16304a', h * .02); s.rect(x + w * .24, y + h * (.64 + i * .085), w * .72 * v, h * .045, (GREEN, TEAL, AMBER, BLUE)[i], h * .02)


def make_server_2(m):
    c, p, f, H = _case(m, 2, .56, '#171a24'); s = tex.Canvas(512, 288); _status(s, 0, 0, 512, 288); _handles2(m, f, H)
    with m.face(0, f, H / 2):
        for g in (-1, 1):
            p.print_rect(g * .1315, 0, .142, .082, '#0b0c12', .002)
            for i in range(8):
                k = i + (8 if g > 0 else 0); tray(m, g * .1315 - .0602 + i * .0172, 0, .0170, .076, '#2a2e3b', 'green' if k != 11 else 'amber', ('blue', 'blue', 'off')[k % 3], TEAL, True)
        m.box(.106, .078, .004, 0, 0, 0, 'dark', '#22252f', .002, skip='-z'); m.box(.092, .052, .003, 0, .009, .004, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.086, .046, 0, .009, .0073, 'z', 'Screen')
        with m.at(0, 0, .004):
            _power(m, -.038, -.028, .0055)
            for i in range(3):
                m.led(-.020 + i * .010, -.028, 0, 'z', .0024, ('green', 'teal', 'amber')[i])
            for i in range(2):
                m.box(.013, .006, .002, .022 + i * .018, -.028, 0, 'metal', '#8d94a4', .0006); m.quad(.010, .003, .022 + i * .018, -.029, .0024, 'z', 'dark', c='#1f4fa8')
        m.box(.404, .002, .0015, 0, -H / 2 + .0018, 0, 'Led', b=0, led='teal', skip='-z')
    _save(m, c, s)


def _handles2(m, f, H, c='#5b6170'):
    for s in (-1, 1):
        x = s * .222; m.tube([(x, f, .012), (x, f - .018, .014), (x, f - .026, .022), (x, f - .026, H - .022), (x, f - .018, H - .014), (x, f, H - .012)], .0038, 'chrome', c, 8, 2)


def make_server_3(m):
    c, p, f, H = _case(m, 4, .56, '#141721'); s = tex.Canvas(512, 288); _status(s, 0, 0, 512, 288, 1); _handles2(m, f, H, '#8d94a4')
    with m.face(0, f, H / 2):
        # below: twelve wide drive bays; above: three lit fans and a control panel
        p.print_rect(0, -.036, .418, .094, '#07080c', .003)
        for i in range(4):
            for j in range(3):
                k = i * 3 + j; tray(m, -.1545 + i * .103, -.0075 - j * .0285, .1020, .0278, '#2a2e3b', 'green' if k != 7 else 'amber', ('blue', 'off', 'blue')[k % 3], TEAL)
        m.box(.304, .070, .004, -.056, .048, 0, 'dark', '#22252f', .003, skip='-z')
        for i in range(3):
            x = -.156 + i * .100; m.cyl(.033, .0012, x, .048, .004, 'z', 'dark', '#05060a', 0, 30); m.fan(.030, x, .048, .0035, 'z', 9, '#3a3f4f', guard_c='#8d94a4'); m.ring(.0335, .0018, x, .048, .0060, 'z', 'Led', n=32, m=5, led='teal')
            for a in range(4):
                t = math.radians(45 + a * 90); m.screw(x + math.cos(t) * .0405, .048 + math.sin(t) * .0405 * .76, .004, 'z', .002)
        m.box(.100, .070, .005, .156, .048, 0, 'dark', '#22252f', .003, skip='-z'); m.box(.088, .044, .003, .156, .0565, .005, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.082, .039, .156, .0565, .0083, 'z', 'Screen')
        with m.at(0, 0, .005):
            _power(m, .122, .0245, .0055)
            for i in range(4):
                m.led(.140 + i * .009, .0245, 0, 'z', .0024, ('green', 'teal', 'amber', 'offred')[i])
            for i in range(2):
                m.box(.012, .006, .002, .180 + i * .016, .0245, 0, 'metal', '#8d94a4', .0006); m.quad(.009, .003, .180 + i * .016, .0235, .0024, 'z', 'dark', c='#1f4fa8')
        m.box(.404, .0022, .0015, 0, -H / 2 + .0022, 0, 'Led', b=0, led='teal', skip='-z')
    _save(m, c, s)


def _fibre(m, x, y, c, side, k=0, z=.012):
    """Double fibre plug with two thin cables that bend down and run to the side."""
    m.box(.0125, .0095, .003, x, y, 0, 'metal', '#9aa0ac', .0006, skip='-z')
    for q in (-.0031, .0031):
        m.box(.0052, .0078, z, x + q, y, .002, 'satin', c, .001, skip='-z'); m.cyl(.0021, .007, x + q, y, z + .002, 'z', 'satin', '#f4f5fb', .0006, 7)
        e = .002 * k + q * .3; m.cable([(x + q, y, z + .007), (x + q, y - .005, z + .019), (x + q + side * .003, y - .022, z + .024 + e), (x + side * .020 + q, -.046 - e, z + .016), (x + side * .060, -.056 + e, z + .010 + e)], .0014, c, 5, 3, 'satin')


def make_kit_switch(m):
    c, p, f = _kit(m, '#243049', '#22283a', .40); s = tex.Canvas(256, 128, '#06121a')
    for i in range(12):
        v = .25 + .7 * abs(math.sin(i * 1.7)); s.rect(10 + i * 20, 70 - 56 * v, 13, 56 * v, (TEAL, TEAL, ORANGE)[i % 3], 3)
    s.label(10, 82, 150, 14, '#dff6f4', .9, 2); s.label(10, 104, 200, 12, '#6f8fb0', .9, 5); s.circ(226, 96, 14, GREEN)
    with m.face(0, f, KH / 2):
        # control part on the left
        p.print_rect(-.180, 0, .076, .118, '#1a2338', .003); m.box(.066, .038, .004, -.180, .032, 0, 'glossdark', '#05060a', .0012, skip='-z'); m.quad(.060, .030, -.180, .032, .0044, 'z', 'Screen')
        for i in range(4):
            m.led(-.207 + i * .0095, .004, 0, 'z', .0026, ('green', 'green', 'teal', 'amber')[i]); p.caption(-.207 + i * .0095, -.003, .006, seed=i)
        for i in range(2):
            m.plug(-.200 + i * .020, -.022, 0, 'z', 'rj45'); m.led(-.200 + i * .020, -.011, 0, 'z', .002, ('green', 'amber')[i], True)
        m.knob(-.153, -.022, 0, 'z', .008, .012, BLACK, TEAL, 16, 30); m.box(.066, .003, .002, -.180, -.050, 0, 'Led', b=0, led='teal', skip='-z')
        # two line cards with twelve fibre ports each, every card with levers
        for j in range(2):
            y = .030 - j * .050; m.box(.300, .046, .004, .018, y, 0, 'dark', '#1b2233', .0015, skip='-z'); m.quad(.300, .0024, .018, y + .0205, .0043, 'z', 'satin', c=(AQUA, ORANGE)[j])
            for q in (-1, 1):
                m.box(.009, .030, .008, .018 + q * .1435, y, .004, 'satin', (AQUA, ORANGE)[j], .002, skip='-z')
            with m.at(0, 0, .004):
                for i in range(12):
                    x = -.104 + i * .0216 + .003; k = (i * 5 + j * 3) % 8
                    m.box(.0135, .0115, .003, x, y - .003, 0, 'metal', '#9aa0ac', .0006, skip='-z'); m.quad(.0110, .0085, x, y - .003, .0032, 'z', 'dark', c='#05060a')
                    for q in (-1, 1):
                        m.led(x + q * .0032, y + .0085, 0, 'z', .0019, 'green' if k != 3 or q > 0 else 'amber', True)
                    if k not in (2, 5):
                        _fibre(m, x, y - .003, (AQUA if (i + j) % 3 else ORANGE) if j == 0 else (ORANGE if (i + j) % 4 else AQUA), -1 if i < 6 else 1, i % 4 + j)
        # four fast uplinks on the right
        p.print_rect(.204, 0, .044, .118, '#1a2338', .003)
        for i in range(4):
            y = .040 - i * .026; m.box(.024, .014, .005, .200, y, 0, 'metal', '#9aa0ac', .001, skip='-z'); m.quad(.020, .010, .200, y, .0053, 'z', 'dark', c='#05060a'); m.led(.2175, y, 0, 'z', .0025, ('blue', 'blue', 'off', 'off')[i])
            if i < 2:
                m.box(.019, .009, .016, .200, y, .004, 'satin', VIOLET, .002, skip='-z'); m.cable([(.200, y, .020), (.200, y - .004, .034), (.206, y - .03, .040), (.212, -.045, .030 - i * .008), (.214, -.058, .022 - i * .006)], .0024, VIOLET, 6, 4, 'satin')
    _save(m, c, s)


def _shield(w, h, n=9):
    P = [(0, h * .5)] + [(w * .5 * math.sin(i / 4 * math.pi / 2), h * (.5 - .14 * (i / 4) ** 2)) for i in range(1, 5)]
    P += [(w * .5 * math.cos(i / n * math.pi / 2) ** .8 if i < n else 0, h * (.30 - .80 * math.sin(i / n * math.pi / 2) ** 1.15)) for i in range(1, n + 1)]
    return P + [(-x, y) for x, y in P[-2:0:-1]]


def make_kit_firewall(m):
    c, p, f = _kit(m, '#2a2d38', depth=.36); s = tex.Canvas(512, 256, '#0a0f1e'); _handles(m, f, '#8d94a4')
    # traffic that is let through and traffic that is stopped
    s.rect(0, 0, 512, 40, '#3a1a26'); s.label(14, 12, 150, 16, '#f4f5fb', .9, 3); s.circ(490, 20, 10, GREEN); s.rect(250, 52, 12, 192, CORAL, 4)
    for i in range(6):
        y = 62 + i * 31; ok = i in (0, 2, 3, 5); q = GREEN if ok else CORAL
        for k in range(4):
            s.rect(14 + k * 58, y, 44, 16, q, 6, .4 + .2 * k)
        if ok:
            for k in range(4):
                s.rect(276 + k * 58, y, 44, 16, GREEN, 6, 1 - .2 * k)
        else:
            s.line(276, y, 292, y + 16, 4, CORAL); s.line(292, y, 276, y + 16, 4, CORAL)
    with m.face(0, f, KH / 2):
        # brick relief behind a shield on a coral field
        m.box(.118, .116, .003, -.140, 0, 0, 'satin', '#c9434a', .004, skip='-z')
        for j in range(7):
            for i in range(5):
                x = -.140 - .046 + i * .0255 - (.0128 if j % 2 else 0); w = .0235
                lo, hi = max(x - w / 2, -.196), min(x + w / 2, -.084)
                if hi - lo > .004:
                    m.box(hi - lo, .0135, .0035, (lo + hi) / 2, -.0465 + j * .0155, .0025, 'plastic', ('#d95a58', '#cf4b4c', '#e06a62')[(i * 2 + j) % 3], .001, skip='-z')
        m.prism(_shield(.066, .078), .007, -.140, 0, .004, 'dark', '#15171f', .002); m.prism(_shield(.052, .062), .0025, -.140, 0, .011, 'Led', led='teal', b=.0008); m.ring(.0085, .0022, -.140, .004, .0145, 'z', 'satin', '#0c2430', 16, 5, arc=180); m.box(.026, .020, .003, -.140, -.006, .0130, 'satin', '#0c2430', .002, skip='-z')
        m.box(.134, .074, .005, .002, .018, 0, 'dark', '#0c0d12', .002, skip='-z'); m.quad(.124, .062, .002, .018, .0054, 'z', 'Screen')
        for i in range(5):
            p.button(-.052 + i * .0165, -.034, .0135, .010, '#3a3f50', ('teal', None, None, 'red', None)[i], .004)
        for i in range(8):
            m.led(-.056 + i * .0085, -.051, 0, 'z', .0027, ('green', 'green', 'green', 'red', 'green', 'off', 'red', 'green')[i])
        m.cyl(.0105, .004, .052, -.042, 0, 'z', 'chrome', '#c6cbd6', .001, 20); m.box(.0025, .009, .0012, .052, -.042, .004, 'dark', '#0c0d12', 0)
        p.print_rect(.138, .016, .116, .078, '#1a1d28', .003); p.caption(.138, .049, .09, seed=7)
        for j in range(2):
            for i in range(5):
                x = .094 + i * .022; y = .032 - j * .032; m.plug(x, y, 0, 'z', 'rj45', '#8d94a4'); m.led(x - .004, y + .010, 0, 'z', .002, 'green', True); m.led(x + .004, y + .010, 0, 'z', .002, ('amber', 'off', 'green')[(i + j) % 3], True)
                if (i, j) in ((0, 0), (1, 0), (3, 0), (1, 1), (4, 1)):
                    cc = (CORAL, BLUE, '#e8eaf0')[(i + j) % 3]; m.box(.0105, .0095, .014, x, y - .0005, .002, 'satin', cc, .001); m.cable([(x, y, .014), (x, y - .005, .028), (x + .002, y - .03, .034), (x + .004, -.050, .026), (x + .006, -.060, .020)], .0025, cc, 5, 4)
        for i in range(2):
            m.box(.030, .018, .005, .104 + i * .040, -.042, 0, 'dark', '#15171f', .001, skip='-z'); m.led(.114 + i * .040, -.042, .005, 'z', .0025, 'green')
    _save(m, c, s)


def make_kit_nas(m):
    c, p, f = _kit(m, '#171a24', depth=.40); s = tex.Canvas(256, 384, '#071019')
    s.label(16, 16, 150, 18, '#dff6f4', .9, 1); s.ring(128, 128, 74, 26, '#16304a', a0=0, a1=360); s.ring(128, 128, 74, 26, TEAL, a0=0, a1=262); s.ring(128, 128, 74, 26, AMBER, a0=262, a1=300); s.rect(104, 118, 48, 20, '#f4f5fb', 6)
    for i in range(4):
        s.rect(16, 236 + i * 36, 224, 22, '#16304a', 8); s.rect(16, 236 + i * 36, (190, 120, 206, 64)[i], 22, (GREEN, BLUE, GREEN, AMBER)[i], 8)
    with m.face(0, f, KH / 2):
        m.box(.062, .118, .005, -.188, 0, 0, 'dark', '#22252f', .003, skip='-z'); m.box(.050, .072, .003, -.188, .016, .005, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.045, .067, -.188, .016, .0083, 'z', 'Screen')
        with m.at(0, 0, .005):
            _power(m, -.203, -.036, .006, 'blue')
            for i in range(3):
                m.led(-.186 + i * .009, -.036, 0, 'z', .0026, ('green', 'blue', 'amber')[i])
            m.box(.014, .0065, .002, -.203, -.051, 0, 'metal', '#8d94a4', .0006); m.quad(.011, .003, -.203, -.052, .0024, 'z', 'dark', c='#1f4fa8'); p.caption(-.178, -.051, .02, seed=3)
        p.print_rect(.034, 0, .366, .120, '#07080c', .003)
        for i in range(4):
            for j in range(4):
                k = i * 4 + j; tray(m, -.1015 + i * .0905, .0432 - j * .0288, .0896, .0281, '#39415a', 'green' if k != 9 else 'red', ('blue', 'blue', 'off', 'blue')[(k * 3) % 4], BLUE)
    _save(m, c, s)


def _spectrum(s, x, y, w, h, blocks=1, seed=0):
    """Digital radio signal: a flat-topped block with steep sides."""
    import random
    r = random.Random(seed); s.rect(x, y, w, h, '#0a0f22', 8)
    for i in range(1, 8):
        s.line(x + w * i / 8, y + 4, x + w * i / 8, y + h - 4, 1, '#26304c')
    for i in range(1, 5):
        s.line(x + 4, y + h * i / 5, x + w - 4, y + h * i / 5, 1, '#26304c')
    n = int(w / 4)
    for i in range(n):
        t = i / n * blocks % 1; v = .74 + r.random() * .09 if .17 < t < .83 else .10 + r.random() * .08; s.rect(x + i * 4, y + h * (1 - v), 3, h * v - 4, VIOLET if .17 < t < .83 else '#4a4f86', 0, .95)


def make_kit_dab(m):
    c, p, f = _kit(m, '#4a3f78', '#2b2840', .36); s = tex.Canvas(768, 320, '#0a0f1e'); _handles(m, f, '#c6cbd6')
    _spectrum(s, 10, 12, 440, 200, 1, 3); s.rect(10, 224, 440, 84, '#141a33', 8)
    for i in range(3):
        s.label(22, 234 + i * 24, 120 + i * 20, 13, '#c9d2ea', .9, i); s.rect(200, 234 + i * 24, 236, 13, '#26304c', 6); s.rect(200, 234 + i * 24, (200, 168, 120)[i], 13, (GREEN, TEAL, AMBER)[i], 6)
    # the stations in the block, each with a colour and its share of the room
    cols = (PINK, TEAL, AMBER, BLUE, GREEN, CORAL)
    for i in range(6):
        s.rect(464, 12 + i * 50, 292, 43, '#16203a', 8); s.rect(472, 20 + i * 50, 27, 27, cols[i], 6); s.label(512, 21 + i * 50, 130, 12, '#f4f5fb', .9, i + 9); s.rect(512, 41 + i * 50, 232, 6, '#26304c', 3); s.rect(512, 41 + i * 50, (210, 150, 190, 96, 120, 170)[i], 6, cols[i], 3)
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .402, .118, '#584c8c', .005); p.print_rect(0, .0555, .402, .004, '#8d7fd0', .001)
        m.box(.196, .088, .005, -.096, .004, 0, 'dark', BLACK, .002, skip='-z'); m.quad(.184, .0767, -.096, .004, .0054, 'z', 'Screen')
        for i in range(8):
            m.led(-.180 + i * .0125, -.050, 0, 'z', .0028, ('green', 'green', 'green', 'teal', 'teal', 'amber', 'off', 'off')[i])
        # jog wheel with arrows round it
        m.cyl(.029, .003, .060, .016, 0, 'z', 'dark', '#1b1930', .001, 36); m.ring(.0275, .0013, .060, .016, .003, 'z', 'Led', n=36, m=5, led='blue'); m.lathe([(.017, 0), (.017, .012, 1), (.0155, .014), (.0, .013)], .060, .016, .003, 'z', 'metal', '#dfe2e8', 30)
        for k in range(4):
            t = math.radians(k * 90); m.prism([(-.0028, -.002), (.0028, -.002), (0, .003)], .001, .060 + math.cos(t) * .0222, .016 + math.sin(t) * .0222, .003, 'satin', '#f4f5fb', 0, bottom=False)
        for i in range(3):
            p.button(.040 + i * .020, -.030, .016, .010, '#2b2840', ('teal', None, 'amber')[i], .004); p.caption(.040 + i * .020, -.040, .012, seed=i + 3)
        # radio output with two shiny sockets and a coax loop, a small antenna sign
        p.print_rect(.150, 0, .088, .104, '#3a3164', .004); p.caption(.150, .044, .06, seed=8)
        for i, y in enumerate((.026, -.018)):
            m.plug(.126, y, 0, 'z', 'bnc'); m.led(.126, y + .015, 0, 'z', .0026, ('green', 'blue')[i])
        m.cyl(.0105, .016, .126, .026, .006, 'z', 'chrome', '#d9b46a', .001, 16); m.cyl(.0105, .016, .126, -.018, .006, 'z', 'chrome', '#d9b46a', .001, 16); m.cable([(.126, .026, .020), (.128, .024, .034), (.136, .012, .040), (.136, -.004, .040), (.128, -.016, .034), (.126, -.018, .020)], .0034, '#15171f', 8, 4)
        with m.at(.170, .016, 0):
            m.bar((0, -.020, .002), (0, .010, .002), .0013, 'satin', '#f4f5fb', 6); m.ball(.0032, 0, .011, .002, 'satin', '#f4f5fb', 10)
            for s_ in (-1, 1):
                for r in (.0085, .0145):
                    m.ring(r, .0011, 0, .011, .002, 'z', 'satin', '#f4f5fb', 10, 5, arc=80, start=-40 if s_ > 0 else 140)
        for i in range(2):
            m.cyl(.0055, .002, .162 + i * .018, -.030, 0, 'z', 'chrome', '#b9bec8', .0005, 12); m.bar((.162 + i * .018, -.030, .002), (.162 + i * .018, -.025 - i * .010, .014), .0019, 'chrome', '#e0e3ea', 7)
    _save(m, c, s)


def make_kit_stream(m):
    c, p, f = _kit(m, '#dfe3ea', '#8d94a4', .34); s = tex.Canvas(1024, 320, '#07131c'); _handles(m, f, '#5b6170'); ink = '#3a4468'
    # two lying level meters, a waveform, and the listeners as a growing line
    for k in range(2):
        y = 16 + k * 44; n = (52, 47)[k]
        for i in range(60):
            s.rect(16 + i * 11, y, 8, 34, (GREEN if i < 40 else AMBER if i < 52 else CORAL) if i < n else '#14303c', 2)
    s.wave(16, 112, 656, 92, TEAL, 6, 7, 4, .72, '#1f5560'); s.rect(16 + 656 * .72, 108, 4, 100, '#f4f5fb')
    for i in range(3):
        s.rect(16 + i * 222, 222, 210, 84, '#0f2430', 10); s.circ(48 + i * 222, 264, 16, (GREEN, GREEN, AMBER)[i]); s.label(76 + i * 222, 240, 120, 14, '#dff6f4', .9, i + 2); s.rect(76 + i * 222, 272, 130, 12, '#1d4450', 5); s.rect(76 + i * 222, 272, (110, 92, 48)[i], 12, TEAL, 5)
    s.rect(692, 16, 316, 290, '#0f2430', 10); P = [(706 + i * 18, 280 - 190 * (i / 16) ** 1.3 - 18 * math.sin(i * 1.1)) for i in range(17)]
    for a, b in zip(P, P[1:]):
        s.line(a[0], a[1], a[0], 292, 19, PINK, .16); s.line(*a, *b, 5, PINK)
    s.circ(*P[-1], 11, '#ffffff'); s.label(710, 32, 130, 16, '#dff6f4', .9, 7)
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .402, .118, '#eceff4', .005); p.print_rect(0, -.0555, .402, .004, TEAL, .001)
        m.box(.262, .088, .005, -.066, .006, 0, 'dark', BLACK, .002, skip='-z'); m.quad(.250, .078, -.066, .006, .0054, 'z', 'Screen')
        for i in range(7):
            p.button(-.176 + i * .0245, -.0475, .019, .009, '#3a3f50', ('red', 'teal', None, None, 'amber', None, None)[i], .004)
        m.box(.084, .003, .002, .024, -.0475, 0, 'Led', b=0, led='teal', skip='-z')
        # sign: a globe with waves
        with m.at(.105, .026, 0):
            m.cyl(.021, .003, 0, 0, 0, 'z', 'satin', '#15323c', .001, 30); m.ring(.0165, .0011, 0, 0, .0033, 'z', 'Led', n=28, m=5, led='teal'); m.box(.033, .0016, .0012, 0, 0, .003, 'Led', b=0, led='teal')
            m.tube([(math.cos(t / 24 * 6.2832) * .0075, math.sin(t / 24 * 6.2832) * .0165, .0034) for t in range(25)], .0010, 'Led', n=5, caps=False, led='teal')
        m.cyl(.0165, .003, .105, -.026, 0, 'z', 'dark', '#22252f', .001, 26); p.knob(.105, -.026, .0125, .016, '#3a3f4f', TEAL, 30, 24, ink=ink)
        for i in range(2):
            x = .144 + i * .026
            m.plug(x, .030, 0, 'z', 'xlr'); p.caption(x, .046, .014, ink, seed=i); m.plug(x, -.004, 0, 'z', 'rj45', '#9aa0ac'); m.led(x - .004, .008, 0, 'z', .002, 'green', True); m.led(x + .004, .008, 0, 'z', .002, 'amber', True)
        m.box(.0105, .0095, .014, .144, -.0045, .002, 'satin', TEAL, .001); m.cable([(.144, -.004, .014), (.145, -.010, .028), (.150, -.035, .034), (.156, -.052, .026), (.158, -.060, .020)], .0026, TEAL, 6, 4)
        m.plug(.170, -.036, 0, 'z', 'jack'); m.led(.146, -.036, 0, 'z', .0035, 'red'); p.caption(.158, -.050, .04, ink, seed=5)
    _save(m, c, s)


def _ring_guide(m, x, y, z, w=.045, d=.040):
    """Open steel ring that holds cables, on a front at y."""
    m.tube([(x - w / 2, y, z), (x - w / 2, y - d, z), (x + w / 2, y - d, z), (x + w / 2, y, z)], .0024, 'dark', '#3a3f4f', 6, 0)


def make_serverrack(m):
    W, H = .62, 1.95; f, back = -.19, .48; D = back - f; yc = (f + back) / 2; fr = f + .050; z0 = .105; c = '#1d212d'; m.look.glow = TEAL; zu = lambda n: z0 + (40 - n) * U
    art = tex.Canvas(512, 1024, '#11141c'); holes(art, 8, 8, 496, 1008, 21, 7.2, '#040508'); s = tex.Canvas(512, 128, '#071019')
    for i in range(24):
        v = .25 + .7 * abs(math.sin(i * .9)); s.rect(150 + i * 10, 112 - 92 * v, 7, 92 * v, TEAL if i % 7 else AMBER, 2)
    s.circ(36, 40, 15, GREEN); s.label(62, 30, 70, 18, '#dff6f4', .9, 2); s.label(20, 82, 110, 16, '#6f8fb0', .9, 4); s.ring(450, 64, 38, 13, '#16304a', a0=0, a1=360); s.ring(450, 64, 38, 13, GREEN, a0=0, a1=255)
    # frame: base, four posts, top
    m.box(W, D, .040, 0, yc, .060, 'dark', c, .004); m.box(W, D, .045, 0, yc, H - .045, 'dark', c, .006, 1)
    for x in (-1, 1):
        for y in (f + .022, back - .022):
            m.box(.044, .044, H - .14, x * (W / 2 - .022), y, .098, 'dark', c, .004)
        for y in (-.10, .38):
            m.cyl(.026, .022, x * .25 - .011, y, .026, 'x', 'rubber', '#101218', .004, 16, bottom=True); m.box(.036, .05, .012, x * .25, y, .050, 'metal', '#8d94a4', .003)
        m.cyl(.016, .018, x * .285, f + .03, .0, mat='rubber', c='#101218', n=14, bottom=True); m.cyl(.006, .045, x * .285, f + .03, .016, mat='chrome', c='#c6cbd6', n=10)
        # side panel in two parts with pressed slots, a lock on each
        ax = 'x' if x > 0 else '-x'
        for k in range(2):
            z = .115 + k * .895; m.box(.008, D - .10, .875, x * (W / 2 - .006), yc, z, 'dark', '#2a3040', .003); m.vents(.42, .10, x * (W / 2 - .002), yc, z + .78, 6, ax, rib='#2a3040'); m.cyl(.009, .003, x * (W / 2 - .002), yc - .20, z + .08, ax, 'chrome', '#c6cbd6', .001, 14)
        # rails with square holes, runners for the servers, light strip on the post
        m.box(.030, .0025, 40 * U, x * .2515, fr, z0, 'metal', '#9aa0ac', .0006); m.box(.0025, .05, 40 * U, x * .2665, fr + .025, z0, 'metal', '#9aa0ac', 0); m.box(.030, .0025, 40 * U, x * .2515, back - .07, z0, 'metal', '#9aa0ac', 0)
        for i in range(80):
            m.quad(.0085, .0085, x * .2385, fr - .0014, z0 + (i + .5) * U / 2, '-y', 'dark', c='#05060a')
        for n in (8, 13, 18, 23):
            m.box(.010, .46, .004, x * .228, fr + .24, zu(n) - .003, 'galv', '#aab0bc', .0008); m.box(.003, .46, .024, x * .2325, fr + .24, zu(n) - .003, 'galv', '#aab0bc', .0005)
        m.box(.010, .008, 1.70, x * (W / 2 - .022), f - .002, .150, 'dark', '#0c0d12', .002); m.box(.005, .005, 1.66, x * (W / 2 - .022), f - .0045, .170, 'Glow', b=.001)
        # bundles that run up between rail and side, held by rings
        for i, cc in enumerate((BLUE, '#15171f', AQUA, ORANGE) if x < 0 else ('#15171f', CORAL, AQUA, '#e8eaf0')):
            m.cable([(x * (.2795 + .005 * (i % 2)), fr - .012 - .006 * (i // 2) - .003 * (i % 2), z) for z in (1.80, 1.5, 1.2, .9, .62)] + [(x * .262, fr - .010, .50)], .0032, cc, 5, 2)
        for i in range(6):
            _ring_guide(m, x * .281, fr, 1.74 - i * .222, .026, .034)
    # top panel: fans, cable entry with a brush, status beacon
    for x in (-.14, .14):
        m.cyl(.094, .004, x, yc - .03, H - .002, 'z', 'dark', '#07080c', .001, 30); m.fan(.084, x, yc - .03, H - .001, 'z', 7)
    m.box(.34, .07, .006, 0, back - .09, H - .001, 'metal', '#5b6170', .002); m.box(.30, .035, .008, 0, back - .09, H, 'rubber', '#0c0d12', .001)
    for i in range(7):
        m.cable([(-.11 + i * .036, back - .09, H - .03), (-.11 + i * .036, back - .088, H + .03), (-.09 + i * .030, back - .05, H + .055), (-.08 + i * .028, back - .004, H + .050)], .0062, (BLUE, '#15171f', AQUA, ORANGE, '#15171f', CORAL, '#e8eaf0')[i], 7, 4)
    # unit 1: status panel; 2 and 3: patch panel; 4: brush strip
    p = lambda n, h=1, d=.010, cc='#171a24', mat='dark': m.box(.482, d, h * U - .001, 0, fr - d / 2, zu(n), mat, cc, .0015)
    p(1); y = fr - .010; z = zu(1) + U / 2; m.box(.150, .003, .036, -.090, y - .0015, zu(1) + .004, 'glossdark', '#05060a', .001); m.quad(.142, .031, -.090, y - .0034, z, '-y', 'Screen'); m.box(.180, .003, .005, .105, y - .0015, z - .0025, 'Glow', b=.001)
    for i in range(5):
        m.led(-.195 + i * .0075 - .012, y, z, '-y', .0026, ('green', 'green', 'teal', 'amber', 'off')[i])
    p(3, 2); pal = (BLUE, AQUA, '#e8eaf0', ORANGE, CORAL, VIOLET)
    for j in range(2):
        m.quad(.44, .006, 0, y - .0006, zu(3) + .038 + j * .040, '-y', 'paper', c='#d8dce4')
        for i in range(20):
            x = -.209 + i * .022; z = zu(3) + .024 + j * .040; m.plug(x, y, z, '-y', 'rj45', '#8d94a4'); k = (i * 7 + j * 3) % 10
            if k < 7:
                cc = pal[(i // 4 + j + (k == 3)) % 6]; q = -1 if i < 10 else 1; m.box(.0105, .014, .0095, x, y - .009, z - .005, 'satin', cc, .001)
                m.cable([(x, y - .015, z), (x + q * .002, y - .030, z - .008), (x + q * .012, y - .036 - .003 * (i % 3), zu(4) + .030 - j * .004), (x + q * .040 * (1 - abs(x) / .3), y - .030 - .004 * (i % 2), zu(4) + .012 + .003 * (i % 4))], .0025, cc, 5, 3)
    for n in (4, 9, 14, 19, 24):
        p(n, 1, .004, '#22262f' if n > 4 else '#171a24'); m.box(.40, .003, .016, 0, fr - .0050, zu(n) + .014, 'rubber', '#0a0b10', 0)
        for x in (-.16, -.055, .055, .16):
            _ring_guide(m, x, fr - .004, zu(n) + .012, .040, .042)
        for q in (-1, 1):
            m.screw(q * .232, fr - .004, zu(n) + U / 2)
        for i in range(3 if n > 4 else 6):
            z = zu(n) + .018 + .0055 * (i % 3); m.cable([(-.276, fr - .016, z - .05), (-.24, fr - .020 - .004 * i, z), (-.10, fr - .024 - .004 * (i % 3), z - .003), (.06, fr - .022 - .004 * (i % 3), z + .002), (.235, fr - .020 - .003 * i, z), (.276, fr - .016, z - .05)], .0026, pal[(i * 2 + n) % 6], 5, 3)
    for i, n in enumerate((8, 13, 18, 23)):
        m.place('slot_%d' % (i + 1), 0, fr + .2 - .0025, zu(n))
    # 25: fold-out keyboard; 27-28: power strips with breakers; 30-32: emergency power; 34-36: its battery
    p(25, 1, .016, '#22252f'); m.box(.20, .012, .010, 0, fr - .021, zu(25) + .016, 'metal', STEEL, .003); m.led(.20, fr - .016, zu(25) + .022, '-y', .003, 'green')
    p(26); m.vents(.42, .026, 0, fr - .010, zu(26) + U / 2, 30, '-y', vertical=True)
    for n in (27, 28):
        p(n, 1, .012, '#14161e'); y = fr - .012; z = zu(n) + U / 2; m.box(.020, .006, .014, .205, y - .003, z - .007, 'Led', b=.002, led='red'); m.led(.185, y, z, '-y', .003, 'green')
        for i in range(8):
            x = -.205 + i * .046; m.box(.032, .002, .026, x, y - .001, z - .013, 'dark', '#05060a', .0008)
            if (i + n) % 3:
                m.box(.026, .020, .020, x, y - .011, z - .010, 'dark', '#2a2e3b', .003); q = -1 if i < 4 else 1; m.cable([(x, y - .020, z), (x, y - .034, z - .006), (x + q * .02, y - .036, z - .036), (x + q * .05 if abs(x + q * .05) < .23 else q * .24, y - .020, zu(29) + .010)], .0032, '#15171f' if i % 2 else CORAL, 5, 3)
    p(29)
    p(32, 3, .014, '#262b38'); y = fr - .014; z = zu(32); m.box(.13, .003, .062, -.120, y - .0015, z + .046, 'glossdark', '#05060a', .002); m.quad(.120, .030, -.120, y - .0034, z + .078, '-y', 'Screen'); m.vents(.20, .10, .105, y, z + .066, 14, '-y', vertical=True)
    for i in range(3):
        m.box(.022, .004, .012, -.160 + i * .030, y - .002, z + .022, 'Led' if i == 0 else 'dark', '#4a5064', .002, led='green')
    p(33); p(36, 3, .014, '#262b38'); z = zu(36)
    for i in range(3):
        x = -.145 + i * .145; m.box(.136, .004, .112, x, y - .002, z + .010, 'dark', '#323848', .003); m.tube([(x - .035, y - .004, z + .066), (x - .035, y - .022, z + .066), (x + .035, y - .022, z + .066), (x + .035, y - .004, z + .066)], .0042, 'chrome', '#8d94a4', 7); m.led(x + .054, y - .004, z + .110, '-y', .003, ('green', 'green', 'amber')[i]); _hazard(m, x - .046, y - .0045, z + .032, .026)
    p(40, 4, .004); m.vents(.42, .13, 0, fr - .004, zu(40) + 2 * U, 9, '-y')
    # back: perforated door, upright power strips and hanging cables behind the slots
    m.box(W - .06, .014, H - .17, 0, back - .008, .105, 'dark', '#11141c', .003, faces={'-y': ('art', (0, 0, 1, 1)), 'y': ('art', (0, 0, 1, 1))}); m.box(.020, .020, .16, .24, back + .002, .95, 'metal', STEEL, .004)
    for x in (-1, 1):
        m.box(.045, .040, 1.45, x * .20, back - .045, .25, 'dark', '#262b38', .004); m.box(.018, .004, .024, x * .20, back - .067, 1.64, 'Led', b=.001, led='red' if x > 0 else 'blue')
        for i in range(12):
            z = .32 + i * .108; m.box(.030, .003, .030, x * .20, back - .0665, z, 'dark', '#05060a', .001)
            if i % 3 != 1:
                m.box(.024, .024, .022, x * .20, back - .078, z + .004, 'dark', '#15171f', .003); m.cable([(x * .20, back - .090, z + .015), (x * .175, back - .11, z + .010), (x * .13, back - .09, z - .04), (x * .10, back - .07, z - .15)], .0034, '#15171f' if x < 0 else CORAL, 5, 3)
    for i in range(6):
        m.cable([(-.08 + i * .032, back - .06, 1.86), (-.07 + i * .030, back - .05, 1.5), (-.08 + i * .033, back - .05, 1.0), (-.06 + i * .026, back - .06, .4)], .0045, pal[i], 5, 3)
    # two narrow glass doors, folded open
    for x in (-1, 1):
        with m.at(x * (W / 2 - .004), f - .010, 0, rz=x * 120):
            L = .292; q = -x
            m.box(.022, .022, H - .13, q * .011, 0, .10, 'metal', '#aab0bc', .003); m.box(.022, .022, H - .13, q * (L - .011), 0, .10, 'metal', '#aab0bc', .003)
            for z in (.10, 1.0, H - .052):
                m.box(L - .04, .020, .022, q * L / 2, 0, z, 'metal', '#aab0bc', .002)
            m.quad(L - .04, H - .17, q * L / 2, -.002, .12 + (H - .17) / 2, '-y', 'Glass'); m.quad(L - .04, H - .17, q * L / 2, .002, .12 + (H - .17) / 2, 'y', 'Glass'); m.box(.012, .014, .15, q * (L - .013), -.018, .92, 'dark', BLACK, .003); m.led(q * (L - .013), -.025, 1.05, '-y', .003, 'green')
            for z in (.30, 1.66):
                m.cyl(.009, .06, 0, .006, z, mat='chrome', c='#c6cbd6', n=12)
    m.look.art = tex.save('serverrack', art.a, 85); m.look.screen = tex.save('serverrack_screen', s.a, 92)


def _gauge(c, x, y, r, v, red=.2):
    """Round gauge: scale, red part and a needle at v (0..1)."""
    c.circ(x, y, r, '#f4f1e4'); c.ring(x, y, r * .97, r * .07, '#22252f'); c.ring(x, y, r * .74, r * .11, CORAL, a0=225, a1=225 + 270 * red); c.ring(x, y, r * .74, r * .11, GREEN, a0=225 + 270 * red, a1=495); c.ticks(x, y, r * .56, r * .68, 9, r * .045, '#22252f'); t = math.radians(-135 + 270 * v)
    c.line(x, y, x + math.sin(t) * r * .62, y - math.cos(t) * r * .62, r * .07, '#15171f'); c.circ(x, y, r * .12, '#15171f')


def make_generator(m):
    W, D = 1.84, .84; z0, H = .20, 1.36; f = -D / 2 + .03; body = '#e2a233'; dark = '#22262f'; c = tex.Canvas(1024, 512, '#2b303e'); s = tex.Canvas(512, 256, '#0a0f1e')
    _meters(s, 8, 8, 190, 240, 3, 1.4); s.rect(210, 8, 294, 110, '#121a2e', 8); s.rect(210, 128, 294, 120, '#121a2e', 8); P = [(218 + i * 4, 63 - 40 * math.sin(i * .26)) for i in range(70)]
    for a, b in zip(P, P[1:]):
        s.line(*a, *b, 4, AMBER)
    for i in range(3):
        s.circ(232, 152 + i * 36, 9, (GREEN, GREEN, AMBER)[i]); s.label(252, 145 + i * 36, 90, 13, '#c9d2ea', .9, i); s.rect(360, 145 + i * 36, 130, 13, '#26304c', 6); s.rect(360, 145 + i * 36, (100, 74, 112)[i], 13, (GREEN, TEAL, AMBER)[i], 6)
    # skid with forklift pockets, rubber feet; the tank is in the skid
    m.box(W + .04, D + .04, .15, 0, 0, .04, 'dark', dark, .010, 1)
    for x in (-.72, -.24, .24, .72):
        for y in (-.33, .33):
            m.cyl(.045, .042, x, y, 0, mat='rubber', c='#0c0d12', n=16, bottom=True)
    for x in (-.40, .40):
        for y, a in ((-D / 2 - .02, '-y'), (D / 2 + .02, 'y')):
            with m.face(x, y, .115, a):
                m.box(.20, .075, .003, 0, 0, 0, 'metal', '#8d94a4', .002, skip='-z'); m.quad(.175, .055, 0, 0, .0034, 'z', 'dark', c='#05060a')
    # enclosure with rounded corners and a sloped front edge on the roof
    R = [(-D / 2 + .02, z0 - .01), (D / 2 - .02, z0 - .01), (D / 2 - .02, H - .07), (D / 2 - .09, H), (-D / 2 + .09, H), (-D / 2 + .02, H - .07)]; m.prism(R, W, -W / 2, 0, 0, 'plastic', body, .010, 'x', sharp=20)
    for x in (-W / 2 + .012, .40, W / 2 - .012):
        m.prism([(y * 1.006, z + (.004 if z > 1 else 0)) for y, z in R], .026, x - .013, 0, 0, 'dark', dark, .003, 'x', sharp=20)
    y = -D / 2 + .02
    # two doors with louvres on the front, hinges and sunk handles; the same again at the back
    for side in (-1, 1):
        for k, x in enumerate((-.575, .055)):
            with m.face(x if side < 0 else x, side * (D / 2 - .02), .74, '-y' if side < 0 else 'y'):
                q = 1 if side < 0 else -1; m.box(.605, .96, .010, 0, 0, 0, 'plastic', body, .005, 1, skip='-z')
                m.box(.490, .44, .003, 0, .175, .009, 'dark', '#0c0d12', .002, skip='-z')
                for i in range(12):
                    with m.at(0, -.022 + i * .036, .012, rx=28):
                        m.box(.490, .034, .004, 0, 0, 0, 'plastic', '#c98c28', .001)
                with m.at(q * (-.245 if k else .245), -.20, .010):
                    m.box(.075, .115, .004, 0, 0, 0, 'dark', dark, .004, skip='-z'); m.box(.030, .080, .014, 0, 0, .004, 'chrome', '#c6cbd6', .005, 1, skip='-z'); m.cyl(.007, .003, 0, .046, .004, 'z', 'chrome', '#dfe2e8', .001, 12)
                for z in (-.36, .36):
                    m.box(.022, .075, .012, q * (.289 if k else -.289), z, .006, 'dark', dark, .003, skip='-z')
                if side < 0:
                    m.box(.605, .034, .0015, 0, -.335, .0098, 'satin', TEAL, 0, skip='-z'); m.box(.605, .016, .0015, 0, -.366, .0098, 'satin', CORAL, 0, skip='-z')
    _hazard(m, .215, y - .0102, .600, .10); _hazard(m, -.775, y - .0102, .600, .085)
    with m.face(-.665, y - .0102, .600, '-y'):  # hot surface and ear protection: round blue sign
        m.cyl(.038, .0012, 0, 0, 0, 'z', 'satin', '#2f6fc4', 0, 26); m.ring(.017, .0032, 0, .002, .0012, 'z', 'satin', '#f4f5fb', 16, 5, arc=180)
        m.cyl(.0115, .0012, 0, -.003, .0012, 'z', 'satin', '#f4f5fb', 0, 16)
        for q in (-1, 1):
            m.box(.009, .020, .003, q * .017, -.005, .001, 'satin', '#f4f5fb', .002, skip='-z')
    # control end of the front: panel behind a raised frame, with a clear cover flipped up
    with m.face(.662, y, .92, '-y'):
        m.box(.440, .60, .012, 0, 0, 0, 'dark', dark, .006, 1, skip='-z'); m.quad(.404, .564, 0, 0, .0124, 'z', 'art', region(4, 4, 360, 504, 1024, 512)); ppm = 360 / .404; X = lambda a: 4 + (a + .202) * ppm; Y = lambda b: 4 + (.282 - b) * ppm
        c.rect(4, 4, 360, 504, '#2b303e'); c.frame(10, 10, 348, 492, 2, '#56618a', 10, .8)
        with m.at(0, 0, .0124):
            m.box(.236, .124, .008, -.068, .195, 0, 'glossdark', '#05060a', .003, 1, skip='-z'); m.quad(.220, .110, -.068, .195, .0084, 'z', 'Screen')
            for i in range(6):
                lit = ('green', None, 'amber', None, 'teal', None)[i]; m.box(.030, .022, .007, .078 + (i % 2) * .042 + .004, .240 - (i // 2) * .038, 0, 'Led' if lit else 'dark', '#4a5064', .003, 1, led=lit or 'off', skip='-z')
            for i, v in enumerate((.72, .45, .58)):
                x = -.130 + i * .130; gx = 440 + i * 130; _gauge(c, gx, 70, 58, v, (.18, .25, .12)[i]); m.cyl(.050, .010, x, .068, 0, 'z', 'chrome', '#9aa0ac', .003, 32); m.lathe([(.043, .0102), (0, .0102)], x, .068, 0, 'z', 'art', '#ffffff', 28)
                # the cap of a lathe has no picture of its own: a quad with the gauge goes on top
                m.quad(.078, .078, x, .068, .0106, 'z', 'art', region(gx - 55, 15, 110, 110, 1024, 512)); m.ring(.0445, .0050, x, .068, .011, 'z', 'dark', '#15171f', 32, 6); c.label(X(x) - 26, Y(.004), 52, 9, '#aeb6cc', .9, i)
            # emergency stop, key, breaker, sockets under caps
            m.cyl(.040, .006, -.130, -.066, 0, 'z', 'satin', '#ffc53d', .002, 30); m.lathe([(.016, 0), (.016, .014), (.029, .016), (.029, .028, 1), (.023, .033), (0, .034)], -.130, -.066, .005, 'z', 'satin', '#d8322e', 30)
            m.cyl(.018, .006, -.040, -.066, 0, 'z', 'chrome', '#c6cbd6', .002, 22); m.box(.005, .022, .016, -.040, -.066, .006, 'dark', BLACK, .001); m.box(.060, .078, .016, .040, -.066, 0, 'dark', '#15171f', .004, skip='-z'); m.box(.020, .028, .018, .040, -.054, .014, 'satin', GREEN, .004, skip='-z')
            for i in range(3):
                m.led(.100, -.040 - i * .026, 0, 'z', .0065, ('green', 'amber', 'offred')[i], n=14); c.label(X(.114), Y(-.036 - i * .026), 34, 9, '#aeb6cc', .9, i + 5)
            for i, cc in enumerate((BLUE, BLUE, CORAL)):
                x = -.130 + i * .130; m.box(.092, .092, .010, x, -.196, 0, 'dark', '#15171f', .005, skip='-z'); m.cyl(.034, .020, x, -.196, .010, 'z', 'satin', cc, .004, 26); m.box(.060, .012, .012, x, -.160, .012, 'satin', cc, .004, skip='-z'); m.cyl(.026, .003, x, -.196, .029, 'z', 'dark', '#15171f', .001, 22); m.bar((x, -.212, .032), (x, -.180, .032), .003, 'satin', cc, 6)
    # right end: fuel filler, big fuel gauge, earth terminal
    with m.face(W / 2, 0, .74, 'x'):
        m.box(.66, .96, .010, 0, 0, 0, 'plastic', body, .006, 1, skip='-z'); _gauge(c, 940, 76, 66, .68, .22); c.rect(905, 0, 0, 0, body); m.cyl(.085, .016, -.14, .24, .008, 'z', 'dark', dark, .004, 36); m.quad(.136, .136, -.14, .24, .0246, 'z', 'art', region(877, 13, 126, 126, 1024, 512)); m.ring(.079, .0075, -.14, .24, .025, 'z', 'chrome', '#9aa0ac', 36, 7)
        # drop sign and filler cap
        m.prism([(math.sin(a) * .026 * (1 if abs(a) > 1.2 else .7), -.010 - math.cos(a) * .026) for a in [x * .35 for x in range(-7, 8)]] + [(0, .046)], .0018, .01, .24, .0098, 'satin', dark, 0, bottom=False)
        m.cyl(.058, .012, .17, .24, .009, 'z', 'dark', '#0c0d12', .003, 30); m.cyl(.044, .032, .17, .24, .018, 'z', 'satin', '#c9322e', .006, 22); m.box(.066, .014, .012, .17, .24, .048, 'satin', '#a82824', .004)
        m.box(.50, .42, .003, 0, -.16, .009, 'dark', '#0c0d12', .002, skip='-z')
        for i in range(11):
            with m.at(0, -.345 + i * .037, .013, rx=28):
                m.box(.50, .034, .004, 0, 0, 0, 'plastic', '#c98c28', .001)
        for i, cc in enumerate(('#3a9f76', '#ffd24d')):
            m.cyl(.011, .012, .24 + i * .034, -.425, .009, 'z', 'chrome', '#d9b46a', .002, 12)
    # left end: radiator behind a guard
    with m.face(-W / 2, 0, .74, '-x'):
        m.box(.66, .96, .010, 0, 0, 0, 'plastic', body, .006, 1, skip='-z'); m.cyl(.285, .004, 0, .06, .009, 'z', 'dark', '#07080c', .001, 48); m.fan(.262, 0, .06, .012, 'z', 7, '#3a4256', guard=False)
        for i in range(9):
            m.ring(.045 + i * .030, .0030, 0, .06, .036, 'z', 'chrome', '#9aa0ac', 40, 5)
        for i in range(8):
            t = math.radians(i * 45 + 22); m.tube([(math.cos(t) * .03, .06 + math.sin(t) * .03, .037), (math.cos(t) * .28, .06 + math.sin(t) * .28, .037), (math.cos(t) * .292, .06 + math.sin(t) * .292, .010)], .0034, 'chrome', '#9aa0ac', 5)
        _hazard(m, .24, -.36, .0105, .09, 'z')
    # roof: exhaust with a rain flap, lifting eyes, air hood, signal lamp
    m.box(.52, .44, .05, -.42, 0, H - .004, 'dark', dark, .014, 2); m.vents(.44, .36, -.42, 0, H + .046, 12, 'z')
    x, yy = .18, .14; m.cyl(.085, .014, x, yy, H - .002, mat='dark', c=dark, n=30); m.cyl(.050, .30, x, yy, H + .01, mat='metal', c='#9aa0ac', n=26); m.cyl(.063, .15, x, yy, H + .05, mat='metal', c='#c3c8d2', n=26, b=.006)
    for i in range(6):
        for j in range(3):
            t = math.radians(-90 + (i - 2.5) * 24); m.quad(.006, .024, x + math.cos(t) * .0636, yy + math.sin(t) * .0636, H + .080 + j * .042, (math.cos(t), math.sin(t), 0), 'dark', c='#22252f')
    with m.at(x, yy + .050, H + .312, rx=-38):
        m.cyl(.056, .005, 0, -.050, 0, mat='metal', c='#aab0bc', n=26, bottom=True); m.cyl(.006, .05, -.025, 0, 0, 'x', 'chrome', '#c6cbd6', n=10)
    for a in (-.10, .46):
        m.ring(.032, .009, a, -.10, H + .024, 'x', 'chrome', '#c6cbd6', 22, 8); m.box(.07, .05, .010, a, -.10, H - .002, 'metal', '#9aa0ac', .003)
    m.cyl(.034, .012, .74, 0, H - .002, mat='dark', c=dark, n=22); m.lathe([(.027, 0), (.027, .034), (.020, .046), (0, .050)], .74, 0, H + .009, mat='Led', n=22, sharp=60, led='green')
    # supply cable leaves at the back
    m.box(.12, .03, .12, .66, D / 2 - .008, .30, 'dark', dark, .006); m.tube([(.66, D / 2, .36), (.66, D / 2 + .045, .34), (.66, D / 2 + .050, .20), (.60, D / 2 + .050, .035), (.40, D / 2 + .052, .020), (-.1, D / 2 + .050, .020)], .016, 'rubber', '#15171f', 10, 5)
    m.look.art = tex.save('generator', c.a, 92); m.look.screen = tex.save('generator_screen', s.a, 92)
