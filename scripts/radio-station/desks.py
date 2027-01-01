"""Radio desks. The host stands at the back (+Y here), the guests at the front. All desks share the places for equipment."""
import math
import tex
from mathutils import Vector
from kit import smooth, rounded, region
from studio import _meters, _eq, _clock, _vu, TEAL, CORAL, AMBER, PINK, BLUE


def places(m, top, tt=(1.235, 0)):
    """Where equipment stands: the front of a part (-Y) turns towards the one who uses it."""
    for name, x, y, rz in (('mixer', 0, .17, 180), ('screens', 0, -.24, 180), ('mic1', -.64, .30, 116.6), ('mic2', -.95, -.36, 60.5), ('mic3', .95, -.36, -60.5), ('speaker_l', -.85, -.02, 133), ('speaker_r', .85, -.02, -133),
                           ('phone', .71, .30, 180), ('camera', 0, -.42, 180), ('turntables', *tt, -90)):
        m.place('slot_' + name, x, y, top, rz)
    m.place('place_host', 0, .78, 0, 180); m.place('place_guest1', -.45, -.80, 0, 0); m.place('place_guest2', .45, -.80, 0, 0)


def socket_strip(m, x, y, z, rz=0, n=5, c='#f1f2f6', plugs=(0, 1, 3)):
    """Power strip with round sockets and a few plugs in it."""
    with m.at(x, y, z, rz=rz):
        w = .055 * n + .05; m.box(w, .056, .036, 0, 0, 0, 'plastic', c, .007, 1); m.box(.018, .026, .006, w / 2 - .022, 0, .034, 'Led', b=.002, led='red')
        for i in range(n):
            q = -w / 2 + .038 + i * .055; m.lathe([(.0215, .0365), (.019, .0365, 1), (.018, .030)], q, 0, 0, 'z', 'plastic', c, 18); m.lathe([(.018, .030), (0, .030)], q, 0, 0, 'z', 'dark', '#2a2e3b', 18)
            if i in plugs:
                m.cyl(.019, .024, q, 0, .030, mat='dark', c='#14161e', n=16, b=.004)


def plug_cable(m, pts, r=.0035, c='#15171f'):
    m.cable(pts, r, c)


def tape(m, x, y, z, L, rz, c, w=.024):
    """Strip of gaffer tape with torn ends."""
    with m.at(x, y, z, rz=rz):
        P = [(-L / 2, -w / 2), (L / 2, -w / 2), (L / 2 - .003, -w * .2), (L / 2 + .002, w * .1), (L / 2 - .002, w / 2), (-L / 2, w / 2), (-L / 2 + .003, w * .15), (-L / 2 - .002, -w * .15)]; m.prism(P, .0008, mat='matte', c=c, b=0, bottom=False)


def make_desk_old(m):
    T = .985; rnd = m.rnd
    # main table: worn top, apron, turned legs on wooden blocks
    m.prism(rounded(2.40, .96, .012, 2, -.215, 0), .036, 0, 0, T - .036, 'worn', '#ffffff', .006)
    for y in (-.40, .40):
        m.box(2.2, .024, .10, -.215, y, T - .136, 'worn', '#d8c6b4', .003)
    for x in (-1.335, .905):
        m.box(.024, .78, .10, x, 0, T - .136, 'worn', '#d8c6b4', .003)
    m.box(.52, .020, .078, .30, .404, T - .126, 'worn', '#f0e2d0', .004); m.tube([(.25, .416, T - .088), (.255, .436, T - .09), (.345, .436, T - .09), (.35, .416, T - .088)], .005, 'chrome', '#a89c80', 8, 3)
    for i, x in enumerate((-1.325, .895)):
        for j, y in enumerate((-.39, .39)):
            with m.at(x, y, 0):
                b = .09 if (i + j) % 2 else .075; m.box(.13, .13, b, 0, 0, 0, 'birch', '#c9b28c', .006, rot=(0, 0, 8 * (i - j) + 3)); m.box(.068, .068, .18, 0, 0, T - .216, 'worn', '#d8c6b4', .005)
                m.lathe([(.031, b), (.033, b + .02), (.024, b + .035), (.024, b + .05), (.030, b + .08), (.0335, b + .30), (.033, T - .31), (.025, T - .275), (.032, T - .250), (.032, T - .230), (.026, T - .214)], mat='worn', c='#d8c6b4', n=18, sharp=50)
    m.box(2.16, .03, .045, -.215, 0, .24, 'worn', '#c9b6a2', .004)
    for x in (-1.325, .895):
        m.box(.03, .76, .045, x, 0, .24, 'worn', '#c9b6a2', .004)
    # side table for the turntables: another set, white top with a chipped corner, trestles
    m.prism([(1.035, -.495), (1.440, -.495), (1.452, -.478), (1.452, .470), (1.430, .492), (1.035, .492)], .028, 0, 0, T - .028, 'plastic', '#e4e1d8', .003)
    m.prism([(1.400, -.4965), (1.4535, -.4965), (1.4535, -.45), (1.44, -.475)], .0272, 0, 0, T - .0280, 'birch', '#c7a877', .001)
    for y in (-.36, .36):
        for s in (-1, 1):
            m.bar((1.243 + s * .07, y, T - .06), (1.243 + s * .185, y, .012), .016, 'birch', '#d9c19a', 4); m.bar((1.243 + s * .07, y * .9, T - .06), (1.243 + s * .185, y * .84, .012), .016, 'birch', '#d9c19a', 4)
        m.box(.20, .09, .04, 1.243, y * .95, T - .068, 'birch', '#d9c19a', .004); m.box(.30, .018, .035, 1.243, y * .92, .30, 'birch', '#d9c19a', .003)
    z = T
    # tape marks where things belong, cables taped down
    for x, y, r, c in ((-.33, .445, 0, '#f4f0e6'), (.33, .445, 0, '#f4f0e6'), (-.50, -.03, 90, PINK), (.50, -.03, 90, PINK), (-.95, -.445, 4, '#ffd24d'), (.95, -.445, -5, '#ffd24d')):
        tape(m, x, y, z, .10, r, c)
    for s in (-1, 1):
        tape(m, -1.28, .40, z + (s + 1) * .0003, .13, 45 * s, '#4da3ff')
    for q in (-.018, 0, .018):
        m.cable([(-.72 + q, -.17, z + .004), (-.58, -.20 + q * 2, z + .005), (-.38 - q, -.30 + q, z + .004), (-.30, -.44 + q, z + .004), (-.28 + q, -.478, z + .003), (-.27 + q, -.50, z - .03), (-.26 + q * 2, -.47, z - .25), (-.20 + q * 3, -.30, .30), (-.15 + q * 5, -.22, .10), (-.1 + q * 8, -.18, .045), (.1 + q * 9, -.06 + q * 3, .05)], .0038, ('#15171f', '#b8322e', '#e8e4d8')[int(q / .018) + 1])
    for x, y, r in ((-.47, -.26, 40), (-.31, -.40, 78)):
        tape(m, x, y, z + .0078, .075, r + 90, '#8d93a6', .04)
    # the corner of the host: papers, mug with a ring, pencil, notes, old lamp
    m.paper(.21, .297, -1.20, .16, z, 12, lines=9, seed=3); m.paper(.21, .297, -1.17, .13, z + .0016, -6, '#fdf6df', 8, 5); m.mug(-1.30, -.12, z, '#e2725b', 200); m.lathe([(.040, .0006), (.046, .0006)], -1.17, -.17, z, 'z', 'matte', '#6a4424', 24)
    m.note(-1.06, -.10, z, 'z', '#ffe27a', .07, 12); m.note(-1.02, -.03, z, 'z', '#ff9fc9', .07, -9); m.note(-.40, .4165 + .0, T - .085, 'y', '#9fe6de', .06, 6); m.note(.74, -.4135, T - .09, '-y', '#ffe27a', .065, -7); m.note(.66, -.4135, T - .082, '-y', '#9fe6de', .065, 5)
    m.tube([(-1.24, .04, z + .0095), (-1.10, .09, z + .0095)], .0036, 'satin', '#ffc53d', 6); m.tube([(-1.10, .09, z + .0095), (-1.091, .0932, z + .0095)], [.0036, .0006], 'satin', '#e8c9a0', 6)
    with m.at(-1.30, -.36, z):
        m.lathe([(0, 0), (.072, 0), (.075, .006, 1), (.070, .020), (.022, .028), (.012, .038)], mat='satin', c='#2f7f74', n=28); m.tube([(0, 0, .03), (0, .005, .19), (.01, .012, .21)], .006, 'chrome', '#c6cbd6', 10); m.tube([(.01, .012, .21), (.12, .11, .36)], .006, 'chrome', '#c6cbd6', 10); m.ball(.013, .01, .012, .21, 'chrome', '#c6cbd6', 12); m.ball(.013, .12, .11, .36, 'chrome', '#c6cbd6', 12)
        with m.at(.13, .118, .352, rx=-38, ry=30):
            m.lathe([(.064, -.085), (.058, -.045), (.034, -.008), (.020, .020), (.014, .030), (0, .032)], mat='satin', c='#2f7f74', n=28, sharp=60); m.lathe([(0, -.006), (.030, -.012), (.055, -.045), (.061, -.084)][::1], mat='paper', c='#f6f1e4', n=28, sharp=60); m.ball(.022, 0, 0, -.048, 'Glow', n=14)
        m.cable([(0, .06, .006), (-.05, .11, .005), (-.10, .12, .004), (-.137, .12, -.01), (-.140, .10, -.25), (-.10, .05, -.70), (-.03, .07, -z + .08), (.1, .1, -z + .02), (.55, .2, -z + .01), (.95, .33, -z + .04)], .003)
    m.look.glow = '#ffdca0'
    # cable mess under the table
    socket_strip(m, -.20, .02, 0, 8, 6, plugs=(0, 1, 2, 4)); socket_strip(m, .42, -.14, 0, -24, 4, '#2a2e3b', (0, 2)); m.coil(-.62, -.12, 0, .11, .0045, 5, '#e8e4d8'); m.coil(.72, .10, 0, .09, .004, 4, '#b8322e'); m.coil(.16, -.26, 0, .08, .004, 3)
    cols = ['#15171f', '#e8e4d8', '#15171f', '#b8322e', '#2f6fc4', '#15171f', '#e0a63a']
    for i in range(7):
        x0 = -.9 + i * .28; a = rnd.uniform(-.1, .1); sg = rnd.uniform(.30, .55); m.cable([(x0, -.33 + a * .4, T - .10), (x0 + .05, -.30 + a, T - .10 - sg * .55), (x0 * .6 + .05, -.20, T - .22 - sg * .6), (x0 * .5, -.05 + a, .20), (x0 * .45 - .02, -.01 + a * .7, .085), (x0 * .42 - .05, .02 + a * .5, .045), (x0 * .35 - .1, .02, .055)], .0036, cols[i])
    for i in range(3):
        m.cable([(-1.0 + i * .5, -.36, T - .07), (-.75 + i * .5, -.35, T - .16 - .03 * i), (-.5 + i * .5, -.36, T - .07)], .0036, cols[i + 2])
    # a crate with records keeps the table company
    with m.at(-1.02, -.02, 0, rz=6):
        for y in (-.17, .17):
            for k in range(3):
                m.box(.36, .012, .075, 0, y, .01 + k * .088, 'birch', '#d9bd92', .002)
        for x in (-.174, .174):
            for k in range(3):
                m.box(.012, .33, .075, x, 0, .01 + k * .088, 'birch', '#d9bd92', .002)
        m.box(.35, .33, .010, 0, 0, .004, 'birch', '#cdb083', .001)
        for i in range(22):
            m.box(.005, .305, .30, -.155 + i * .0140, 0, .016, 'paper', rnd.choice(['#e2525c', '#3c8fc0', '#ffb057', '#3a9f76', '#f4f5fb', '#2b3148', '#a98bff', '#ff6fb5', '#d8cdb4']), .0005, rot=(0, rnd.uniform(1, 6), 0))
    places(m, T)


def _leg(m, x, top, T, dark='#22252f'):
    """Telescopic leg with a flat foot."""
    m.box(.09, .80, .028, x, 0, .006, 'dark', dark, .010, 1)
    for y in (-.36, .36):
        m.cyl(.022, .008, x, y, 0, mat='rubber', c='#0c0d12', n=14)
    m.box(.085, .060, .40, x, 0, .030, 'dark', dark, .006, 1); m.box(.072, .047, .32, x, 0, .42, 'metal', '#c3c8d2', .005); m.box(.060, .036, top - .74, x, 0, .735, 'metal', '#dfe2e8', .004)
    m.box(.075, .74, .03, x, 0, top - .03, 'dark', dark, .005)


def make_desk_standup(m):
    T = 1.02; z = T; U = T - .032
    m.prism(rounded(2.90, .98, .07, 8), .030, 0, 0, T - .030, 'birch', '#ffffff', .004, b2=.012)
    for x in (-1.12, 0, 1.12):
        _leg(m, x, U, T)
    for y in (-.20, .20):
        m.box(2.24, .035, .035, 0, y, U - .05, 'dark', '#22252f', .004)
    for x in (-.56, .62):
        m.box(.16, .09, .055, x, 0, U - .057, 'dark', '#14161e', .006); m.led(x, .046, U - .03, 'y', .004, 'green')
    # controller on the host's side
    m.box(.13, .05, .022, -1.18, .462, U - .020, 'dark', '#14161e', .005)
    for i in range(4):
        m.led(-1.225 + i * .03, .487, U - .009, 'y', .006, ('teal', 'white', 'white', 'off')[i])
    # wire cable tray under the back half, with cables that drop through a chain
    for i in range(5):
        y, d = (-.13, -.10, -.02, .06, .09)[i], (0, .07, .085, .07, 0)[i]; m.bar((-1.02, y - .02, U - .06 - d), (1.02, y - .02, U - .06 - d), .003, 'chrome', '#8d94a4', 6)
    for i in range(18):
        x = -1.0 + i * 2.0 / 17; m.tube([(x, -.15, U - .05), (x, -.12, U - .13), (x, -.04, U - .147), (x, .04, U - .13), (x, .07, U - .05)], .0024, 'chrome', '#8d94a4', 5)
    for i, c in enumerate(('#15171f', '#2f6fc4', '#15171f', '#b8322e', '#e8e4d8')):
        m.cable([(-.95 + i * .05, -.06, U - .10), (-.5, -.07 + i * .018, U - .13), (0 + i * .05, -.02 - i * .01, U - .125), (.45, -.07 + i * .018, U - .13), (.9 - i * .06, -.05, U - .10)], .0045, c)
    for i in range(26):
        a = i * .42; m.box(.030, .020, .026, .28 + .015 * math.sin(a), -.06, .01 + i * .032, 'dark', '#2a2e3b', .004, rot=(0, 10 * math.sin(a), 0))
    # felt screen on the guest side, with stitched panels and a turquoise edge
    for i in range(3):
        x = -.93 + i * .93; m.box(.90, .022, .42, x, -.452, .50, 'fabric', '#2f7f86', .010, 1); m.box(.90, .006, .010, x, -.4645, .705, 'fabric', '#3fb6b0', .002)
        for q in (-.36, .36):
            m.box(.03, .05, .06, x + q, -.425, U - .065, 'metal', '#c3c8d2', .003)
            m.cyl(.008, .003, x + q, -.463, .88, '-y', 'chrome', '#c6cbd6', n=12)
    # grommets, notebook, pen, mug, small plant, tablet
    for x in (-.64, .66):
        m.lathe([(.036, 0), (.036, .003, 1), (.033, .004), (.026, .004), (.026, .001)], x, -.20, z, 'z', 'dark', '#14161e', 28); m.lathe([(.026, .0012), (0, .0012)], x, -.20, z, 'z', 'dark', '#050609', 20); m.cable([(x, -.20, z), (x + .01, -.19, z + .012), (x + .05, -.15, z + .004), (x * .92, -.10, z + .004)], .003)
    m.box(.148, .210, .013, -1.18, .18, z, 'leather', '#2b3a66', .002, rot=(0, 0, 14)); m.box(.142, .203, .010, -1.1785, .18, z + .0012, 'paper', '#f6f2e6', 0, rot=(0, 0, 14)); m.box(.006, .213, .0146, -1.135, .191, z, 'satin', CORAL, .0005, rot=(0, 0, 14))
    m.tube([(-1.20, .10, z + .0185), (-1.16, .23, z + .0185)], .0042, 'metal', '#c6cbd6', 8); m.mug(-1.31, -.02, z, '#3fb6a8', 150)
    succulent(m, -1.28, -.30, z); places(m, T)


def succulent(m, x, y, z, k=1.0):
    """Small plant in a stone pot."""
    with m.at(x, y, z, s=k):
        m.lathe([(0, 0), (.040, 0), (.048, .010), (.052, .070, 1), (.050, .073), (.044, .073), (.043, .060)], mat='stone', c='#d8d2c6', n=26, sharp=40); m.lathe([(.044, .062), (0, .066)], mat='soil', c='#4a3525', n=18)
        for r in range(4):
            n = 9 - r
            for i in range(n):
                a = i * 2 * math.pi / n + r * .37; L = .058 - r * .010; t = .35 + r * .34

                def leaf(u, v, a=a, L=L, t=t):
                    w = .013 * math.sin(math.pi * min(1, u * .92 + .08)) ** .7 * (1 if u < .99 else 0); s = (v - .5) * 2; d = .006 + L * u; up = .066 + math.sin(t) * d * 1.05 + .004 * u * u - .004 * s * s + .0
                    return (math.cos(a) * d * math.cos(t) - math.sin(a) * s * w, math.sin(a) * d * math.cos(t) + math.cos(a) * s * w, up + .004)
                m.surf(leaf, 5, 2, 'leaf', ('#6fae7c', '#7cbf8a', '#8fcf96', '#b6e0a4')[r])


FRONT = [(-1.47, .70), (-1.478, .30), (-1.47, -.05), (-1.43, -.26), (-1.28, -.40), (-1.0, -.485), (-.55, -.545), (0, -.565), (.55, -.545), (1.0, -.485), (1.28, -.40), (1.43, -.26), (1.47, -.05), (1.478, .30), (1.47, .70)]
BACK = [(1.035, .70), (1.02, .60), (.93, .515), (.70, .478), (.35, .466), (0, .462), (-.35, .466), (-.70, .478), (-.93, .515), (-1.02, .60), (-1.035, .70)]


def _curve(P, n=5):
    return [(p.x, p.y) for p in smooth([(x, y, 0) for x, y in P], n)]


def offset(P, d):
    """Moves a path to its right (negative = left)."""
    out = []
    for i in range(len(P)):
        a, b = Vector(P[max(i - 1, 0)]), Vector(P[min(i + 1, len(P) - 1)]); t = (b - a).normalized(); out.append((P[i][0] + t.y * d, P[i][1] - t.x * d))
    return out


def along(P, step):
    """Points at a fixed distance along a path, with the turn of the path there."""
    out = []; left = step / 2
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b); l = (b - a).length; d = (b - a).normalized()
        while left <= l:
            p = a + d * left; out.append((p.x, p.y, math.degrees(math.atan2(d.y, d.x)))); left += step
        left -= l
    return out


def _top(m, T, mat, c, h=.045):
    f = _curve(FRONT); b = _curve(BACK); m.prism(f + b, h, 0, 0, T - h, mat, c, .006); return f, b


def _inside(m, T, body):
    """What the host sees under the desk: two cabinets, a cable tray, cables and a foot rail."""
    for s in (-1, 1):
        x = s * 1.205
        m.box(.30, .62, T - .10, x, .34, .045, 'dark', body, .008, 1); m.box(.26, .56, .045, x, .34, 0, 'dark', '#0c0d12', .004)
        m.box(.27, .012, T - .17, x, .651, .08, 'dark', '#2a2e3b', .004, 1); m.tube([(x - s * .11, .655, .50), (x - s * .11, .678, .51), (x - s * .11, .678, .64), (x - s * .11, .655, .65)], .0055, 'chrome', '#c6cbd6', 8, 3); m.vents(.22, .16, x, .6575, .24, 8, 'y')
        m.vents(.36, .10, x - s * .1505, .34, .78, 7, '-x' if s > 0 else 'x')
    m.box(2.1, .16, .004, 0, -.20, T - .20, 'galv', '#c3c8d2', .001); m.box(2.1, .004, .05, 0, -.12, T - .20, 'galv', '#c3c8d2', .001)
    for i, c in enumerate(('#15171f', '#2f6fc4', '#15171f', '#b8322e', '#e8e4d8', '#15171f')):
        m.cable([(-1.04, -.26 + i * .02, T - .188), (-.5, -.16 - i * .015, T - .186), (.1, -.25 + i * .016, T - .186), (.6, -.16 - i * .015, T - .186), (1.04, -.24 + i * .016, T - .188)], .005, c)
    m.bar((-1.07, -.05, .16), (1.07, -.05, .16), .018, 'chrome', '#c6cbd6', 16)
    for x in (-.55, .55):
        m.bar((x, -.05, .16), (x, -.05, .0), .012, 'metal', '#8d94a4', 12)


def make_desk_curved(m):
    T = 1.0; z = T; f, b = _top(m, T, 'satin', '#d9d7d0')
    m.sweep([(-.004, -.047), (.007, -.047), (.007, -.007), (-.004, -.007)], [(x, y, T) for x, y in f], 'walnut', '#ffffff')
    # padded arm rest along the host's side and a slim one for the guests
    roll = lambda r, k=1.0: [(math.cos(t * math.pi / 6) * r, math.sin(t * math.pi / 6) * r * k) for t in range(12)]
    m.sweep(roll(.026, .8), [(x, y, T - .018) for x, y in _curve(BACK)], 'leather', '#1b1d26', sharp=60)
    for x, y, a in along(_curve(BACK), .16):
        with m.at(x, y, T - .018, rz=a - 90):
            m.ring(.0262, .0008, 0, 0, 0, 'y', 'dark', '#3a3f4f', 14, 4)
    g = offset(_curve(FRONT[4:11]), -.030); m.sweep([(-.030, .0), (.030, .0), (.034, .006), (.026, .014), (-.026, .014), (-.034, .006)], [(x, y, T) for x, y in g], 'leather', '#1b1d26', sharp=50)
    # front: dark panel with walnut slats, a shadow line and a steel plinth
    p = offset(f, -.075); pts = [(x, y, 0) for x, y in p]; m.sweep([(-.02, .07), (0, .07), (0, .945), (-.02, .945)], pts, 'dark', '#1b1e28'); m.sweep([(-.06, 0), (-.022, 0), (-.022, .075), (-.06, .075)], pts, 'metal', '#8d94a4')
    for x, y, a in along(offset(f, -.064), .0365):
        with m.at(x, y, .085, rz=a):
            m.box(.020, .022, .80, 0, 0, 0, 'walnut', '#ffffff', .003, skip='y')
    m.sweep([(0, .885), (.012, .885), (.012, .905), (0, .905)], pts, 'chrome', '#c6cbd6'); _inside(m, T, '#1b1e28')
    # left wing: script stand, mug, pen, notes; lids over the cable ducts
    for x, y, a in ((-.52, -.37, 0), (.52, -.37, 0), (-1.02, .12, 90)):
        with m.at(x, y, z, rz=a):
            m.box(.17, .060, .003, 0, 0, 0, 'metal', '#9aa0ac', .001, skip='-z'); m.box(.12, .012, .0012, 0, -.014, .003, 'rubber', '#101218', 0, skip='-z')
            for q in (-.025, .01, .035):
                m.cable([(q, -.014, z * 0 + .002), (q + .005, -.040, .012), (q * 1.6, -.085, .004)], .003)
    with m.at(-1.25, .22, z, rz=-72):
        m.prism([(-.10, 0), (.085, .060), (.088, .054), (-.085, 0)], .30, -.15, 0, 0, 'metal', '#c6cbd6', .001, 'x', sharp=20); m.box(.30, .012, .016, 0, -.096, .002, 'metal', '#c6cbd6', .002)
        with m.at(0, -.005, .0335, rx=18):
            m.paper(.21, .185, 0, 0, 0, 1, lines=8, seed=4); m.note(.11, .05, .002, 'z', '#ffe27a', .05, -8)
    m.mug(-1.30, .55, z, '#ff8f6b', 20); m.tube([(-1.17, .50, z + .0045), (-1.14, .63, z + .0045)], .0042, 'satin', TEAL, 8); places(m, T, (1.235, .235))


def make_desk_lit(m):
    T = 1.01; z = T; f, b = _top(m, T, 'walnut', '#ffffff', .05); s = tex.Canvas(1024, 512, '#05070d'); c = tex.Canvas(512, 256, '#12141c')
    pts = lambda d: [(x, y, 0) for x, y in offset(f, d)]
    # brass line in the edge, stone inlay for the equipment, leather arm rest
    m.sweep([(-.002, -.030), (.0035, -.030), (.0035, -.022), (-.002, -.022)], [(x, y, T) for x, y in f], 'chrome', '#e0b96e')
    m.prism(rounded(2.02, .80, .05, 6, 0, -.045), .0015, 0, 0, T - .0005, 'stone', '#2c3040', .0006, bottom=False)
    m.sweep([(math.cos(t * math.pi / 6) * .027, math.sin(t * math.pi / 6) * .022) for t in range(12)], [(x, y, T - .02) for x, y in _curve(BACK)], 'leather', '#6b3f28', sharp=60)
    # body: white shells that step in, with light in the gaps
    m.sweep([(-.10, 0), (-.06, 0), (-.06, .08), (-.10, .08)], pts(0), 'dark', '#0c0d12')
    rows = ((.085, .300, -.052, -.040), (.330, .580, -.040, -.026), (.610, .945, -.026, -.050))
    for z0, z1, a, e in rows:
        m.sweep([(-.12, z0), (a, z0), (a + .004, z0 + .006), (e + .004, z1 - .006), (e, z1), (-.12, z1)], pts(0), 'gloss', '#dde0e8', sharp=25)
    for zz in (.0685, .303, .583):
        m.sweep([(-.085, zz), (-.056, zz), (-.056, zz + .024), (-.085, zz + .024)], pts(0), 'Glow')
    m.sweep([(-.050, -.064), (-.012, -.064), (-.012, -.050), (-.050, -.050)], [(x, y, T) for x, y in f], 'Glow')
    # seams between the shells
    for x, y, a in along(offset(f, -.022), .62):
        with m.at(x, y, 0, rz=a):
            m.box(.004, .010, .325, 0, .0135, .615, 'dark', '#5b6170', 0, rot=(-4.1, 0, 0))
    # emblem: a mast with waves, lit from behind
    with m.at(0, -.565 + .020, .775):
        m.cyl(.150, .012, 0, 0, 0, '-y', 'glossdark', '#14161f', .003, 48); m.ring(.150, .004, 0, -.011, 0, '-y', 'Glow', n=56, m=6)
        for r in (.052, .084, .116):
            for st in (-38, 142):
                m.ring(r, .0062, 0, -.014, .018, '-y', 'Glow', n=14, m=6, arc=76, start=st)
        m.ball(.019, 0, -.015, .018, 'OnAir', n=18); m.prism([(-.005, .0), (.005, .0), (.034, -.112), (.022, -.112), (0, -.03), (-.022, -.112), (-.034, -.112)], .010, 0, -.011, 0, 'chrome', '#eef0f6', .002, '-y'); m.box(.036, .006, .006, 0, -.018, -.075, 'chrome', '#eef0f6', .001)
    _inside(m, T, '#22252f')
    # meter bridge on the left wing, turned to the host
    _meters(s, 0, 0, 512, 250, 18, 1); _eq(s, 512, 0, 512, 250, .6); s.rect(0, 256, 1024, 256, '#0a1020'); _clock(s, 128, 384, 112); s.wave(262, 290, 740, 86, TEAL, 6, 6, 4, .55, '#33405f'); s.wave(262, 400, 740, 86, PINK, 9, 6, 4, .55, '#33405f'); s.rect(262 + 740 * .55, 280, 5, 214, CORAL)
    for i in range(2):
        _vu(c, 8 + i * 252, 8, 240, 168)
    with m.at(-1.27, .20, z, rz=90):
        # its front looks at +X: shelf, leaning face, two displays and two needle meters
        m.prism([(-.10, 0), (-.045, .165), (-.025, .175), (.045, .160), (.065, 0)], .80, -.40, 0, 0, 'dark', '#1b1e28', .004, 'x', sharp=20)
        for q in (-1, 1):
            m.prism([(-.108, 0), (-.049, .174), (-.024, .184), (.050, .168), (.072, 0)], .018, .40 if q > 0 else -.418, 0, 0, 'walnut', '#ffffff', .004, 'x', sharp=20)
        with m.at(0, -.0725, .0825, rx=71.6):
            for i, x in enumerate((-.255, 0)):
                m.box(.235, .130, .004, x, 0, 0, 'glossdark', '#05060a', .0015); m.quad(.224, .118, x, 0, .0044, 'z', 'Screen', region(0, 0, 1024, 250, 1024, 512) if i else region(0, 256, 1024, 256, 1024, 512))
            for i in range(2):
                x = .185 + i * .125; m.box(.114, .096, .006, x, .008, 0, 'dark', '#0c0d12', .002); m.quad(.102, .072, x, .014, .0064, 'z', 'art', region(8 + i * 252, 8, 240, 168, 512, 256)); m.box(.0009, .055, .0006, x + .004, .008, .0072, 'dark', '#15130f', 0, rot=(0, 0, 16 - 30 * i)); m.cyl(.006, .004, x + .004, -.019, .0064, 'z', 'dark', '#0c0d12', n=12); m.quad(.102, .072, x, .014, .0105, 'z', 'Glass'); m.led(x, -.046, .0045, 'z', .004, ('red', 'green')[i])
        m.box(.78, .004, .006, 0, -.1005, .003, 'Glow', b=.001)
    m.mug(-1.09, .60, z, '#14161e', -30); m.look.art = tex.save('desk_lit', c.a, 92); m.look.screen = tex.save('desk_lit_screen', s.a, 92); places(m, T + .001, (1.235, .235))
