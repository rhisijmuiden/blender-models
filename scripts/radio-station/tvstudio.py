"""The television studio: three sets, cameras, lights, backdrops, table microphone, make-up table, cases and camera shelf.

A set is 5 x 4 m. The host looks to the front (-Y), the cameras stand at the front and look back at the host. Every set
has the same places, so every version of the equipment fits everywhere.
"""
import math, random
import tex
from mathutils import Vector
from kit import rounded, region, smooth
from studio import Panel, _meters, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from desks import _curve, offset, along
from newsroom import broadcast, weather, worldmap, charts, tub
from furniture import leafy, pot

BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'; CHROME = '#c6cbd6'; NAVY = '#26345a'; PAD = .006
CAMS = ((-.52, -1.00), (.56, -1.00), (-1.50, -.72)); LIGHTS = ((-2.14, -.12), (2.14, -.12), (-2.14, 1.10), (2.14, 1.10)); BACK = .72
WHITE = (5.5 / 8, .5, 5.5 / 8, .5)  # white in the palette of the lights


def aim(x, y, to):
    """Turn that makes the front of a thing at (x, y) look at a point."""
    return math.degrees(math.atan2(to[0] - x, -(to[1] - y)))


def places(m, zs, host, guests, mics):
    """zs = height of the stage; guests = (x, y, turn) and mics = (x, y, z, turn) per person, the host first."""
    m.place('place_host', *host, zs, 0)
    for i, (x, y, rz) in enumerate(guests):
        m.place('place_guest%d' % (i + 1), x, y, zs, rz)
    for i, (x, y) in enumerate(CAMS):
        a = aim(x, y, host); t = math.radians(a); m.place('slot_cam%d' % (i + 1), x, y, PAD, a); m.place('place_cam%d' % (i + 1), x - math.sin(t) * BACK, y + math.cos(t) * BACK, PAD, a)
    for i, (x, y) in enumerate(LIGHTS):
        m.place('slot_light%d' % (i + 1), x, y, PAD, aim(x, y, host))
    m.place('slot_wall', 0, 1.79, PAD + .018, 0)
    for i, q in enumerate(mics):
        m.place('slot_mic%d' % (i + 1), *q)


def floor(m, mat, c, tape=('#f4f0e6', TEAL, AMBER)):
    """Studio floor of the set with taped crosses for the cameras, the rail for the backdrop and a cable cover."""
    m.prism(rounded(4.96, 3.96, .06, 4), PAD, mat=mat, c=c, b=.003, bottom=False)
    for (x, y), q in zip(CAMS, tape):
        with m.at(x, y, PAD, rz=aim(x, y, (0, 1.05))):
            for a in (0, 90):
                m.box(.20, .030, .0010, 0, 0, 0, 'matte', q, 0, skip='-z', rot=(0, 0, a))
            m.box(.34, .030, .0010, 0, BACK, 0, 'matte', q, 0, skip='-z')
    m.box(3.60, .060, .016, 0, 1.79, PAD, 'metal', '#8d94a4', .003, skip='-z')
    for i in range(9):
        m.box(.030, .110, .018, -1.72 + i * .43, 1.79, PAD, 'dark', GRAPH, .003, skip='-z')
    # cover over the camera cables
    with m.at(.02, -.36, PAD):
        m.prism([(-.06, 0), (-.030, .016), (.030, .016), (.06, 0)], 3.0, -1.5, 0, 0, 'rubber', '#1a1c24', 0, 'x', sharp=10)
        for i in range(10):
            m.box(.14, .052, .002, -1.35 + i * .30, 0, .0155, 'satin', '#e3b43a', 0, skip='-z')


def foldback(m, x, y, rz, uv):
    """Monitor in a wedge on the floor, for the people on the set."""
    with m.at(x, y, PAD, rz=rz):
        m.prism([(-.15, 0), (-.15, .05), (.045, .30), (.13, .30), (.16, .26), (.16, 0)], .52, -.26, 0, 0, 'dark', BLACK, .010, 'x', sharp=20); a = math.degrees(math.atan2(.25, .195))
        with m.at(0, -.0535, .1745, rx=a):
            m.box(.48, .288, .006, 0, 0, 0, 'glossdark', '#05060a', .002, skip='-z'); m.quad(.462, .262, 0, .002, .0064, 'z', 'Screen', uv); m.led(.215, -.138, .0065, 'z', .003, 'green')
        for q in (-1, 1):
            m.tube([(q * .262, -.02, .19), (q * .285, -.01, .20), (q * .285, .07, .20), (q * .262, .08, .19)], .008, 'rubber', BLACK, 7)
        m.cable([(.10, .16, .05), (.12, .24, .008), (.02, .34, .006), (-.10, .38, .006)], .005)


def emblem(m, x, y, z, r=.15, mat='chrome', c='#eef0f6', k=1.0):
    """A mast with waves: nobody's logo."""
    with m.at(x, y, z, s=r / .15):
        for q in (.052, .084, .116):
            for st in (-38, 142):
                m.ring(q, .0060, 0, -.006, .018, '-y', mat, c, 14, 6, arc=76, start=st)
        m.ball(.018, 0, -.008, .018, mat, c, 16); m.prism([(-.005, 0), (.005, 0), (.034, -.112), (.022, -.112), (0, -.03), (-.022, -.112), (-.034, -.112)], .010, 0, 0, 0, mat, c, .002, '-y'); m.box(.036, .006, .006, 0, -.008, -.075, mat, c, .001)


def tumbler(m, x, y, z, k=1.0):
    m.lathe([(.026, 0), (.031, .098, 1), (.0295, .099), (.0265, .006), (0, .006)], x, y, z, mat='Glass', n=18); m.lathe([(0, .005), (.0262, .005), (.0284, .066 * k), (0, .066 * k)], x, y, z, mat='satin', c='#a9d8e6', n=16)


def tablet(m, x, y, z, rz, uv):
    with m.at(x, y, z, rz=rz):
        m.box(.250, .178, .008, 0, 0, 0, 'dark', BLACK, .003, 1); m.quad(.232, .160, 0, 0, .0083, 'z', 'Screen', uv)


def _pictures(key, m):
    """Six pictures for the screens of a set."""
    s = tex.Canvas(1536, 600, '#0b1626'); broadcast(s, 0, 0, 512, 288, 0); broadcast(s, 512, 0, 512, 288, 1); weather(s, 1024, 0, 512, 288)
    s.rect(0, 300, 512, 288, '#0e1424')
    for i in range(7):
        s.rect(14, 312 + i * 39, 484, 33, '#1d4a52' if i == 1 else '#16203a', 6); s.rect(14, 312 + i * 39, 7, 33, (TEAL, CORAL, AMBER, BLUE, VIOLET, TEAL, AMBER)[i], 3); s.label(34, 322 + i * 39, 220 + (i * 61) % 130, 13, '#f4f5fb', .95, i); s.label(430, 323 + i * 39, 52, 11, '#8f97b5', .9, i + 20)
    worldmap(s, 512, 300, 512, 288); charts(s, 1024, 300, 512, 288); return s, lambda i, j: region(i * 512, j * 300, 512, 288, 1536, 600)


def make_tvset_news(m):
    s, V = _pictures('news', m); zs = PAD + .10; T = zs + 1.00; cy = .79
    floor(m, 'matte', '#4b5468'); foldback(m, 1.36, -.66, aim(1.36, -.66, (0, 1.05)), V(0, 0))
    # stage: carpet on a frame, steel nosing, kick board with a shadow gap
    m.prism(rounded(3.44, 1.56, .04, 3, 0, cy), .030, 0, 0, PAD, 'dark', BLACK, .002, bottom=False); m.prism(rounded(3.50, 1.62, .06, 4, 0, cy), .066, 0, 0, PAD + .030, 'satin', '#dfe3ea', .004); m.prism(rounded(3.44, 1.56, .04, 4, 0, cy), .005, 0, 0, zs - .005, 'fabric', '#3a4868', .002, bottom=False)
    m.sweep([(-.030, 0), (.004, 0), (.004, .010), (-.030, .010)], [(x, y, zs - .0085) for x, y in rounded(3.50, 1.62, .06, 4, 0, cy)][::-1], 'metal', STEEL, closed=True)
    for x in (-1.1, 0, 1.1):
        m.box(.004, .0016, .060, x, cy - .8108, PAD + .033, 'dark', '#8d94a4', 0)
    F = [(-1.10, .76), (-1.06, .50), (-.84, .26), (-.42, .165), (0, .14), (.42, .165), (.84, .26), (1.06, .50), (1.10, .76)]; B = [(.80, .80), (.66, .67), (.32, .625), (0, .615), (-.32, .625), (-.66, .67), (-.80, .80)]; f = _curve(F, 5); b = _curve(B, 4)
    # desk: oak top with a dark inlay, white shell with one navy band, plinth
    m.prism(f + b, .045, 0, 0, T - .045, 'oak', '#ffffff', .006); m.prism(rounded(1.24, .30, .03, 4, 0, .385), .0014, 0, 0, T - .0004, 'leather', '#232838', .0005, bottom=False)
    P = [(x, y, zs) for x, y in f]; m.sweep([(-.13, 0), (-.085, 0), (-.085, .08), (-.13, .08)], P, 'metal', '#8d94a4')
    for z0, z1, mat, c, d in ((.070, .300, 'satin', '#e9ecf2', -.055), (.306, .640, 'satin', NAVY, -.045), (.646, .945, 'satin', '#e9ecf2', -.055)):
        m.sweep([(-.10, z0), (d, z0), (d + .004, z0 + .004), (d + .004, z1 - .004), (d, z1), (-.10, z1)], P, mat, c, sharp=25)
    m.sweep([(-.05, .300), (-.0395, .300), (-.0395, .311), (-.05, .311)], P, 'chrome', CHROME); m.sweep([(-.05, .635), (-.0395, .635), (-.0395, .646), (-.05, .646)], P, 'satin', CORAL)
    for x, y, a in along(offset(f, -.0505), .46):
        with m.at(x, y, zs, rz=a):
            m.box(.0035, .003, .222, 0, 0, .074, 'dark', '#9aa0ac', 0); m.box(.0035, .003, .290, 0, 0, .650, 'dark', '#9aa0ac', 0)
    emblem(m, 0, .14 + .0385, zs + .472, .145)
    # back of the desk: shelf, drawers, screen let into the top, cables
    for q in (-1, 1):
        m.box(.022, .36, .87, q * .78, .52, zs + .075, 'satin', '#e9ecf2', .003); m.box(.022, .30, .80, q * .30, .45, zs + .10, 'satin', '#e9ecf2', .003)
        m.box(.46, .30, .018, q * .54, .46, zs + .52, 'oak', '#ffffff', .002); m.box(.46, .30, .018, q * .54, .46, zs + .12, 'oak', '#ffffff', .002)
        for k in range(2):
            m.box(.44, .016, .17, q * .54, .615, zs + .145 + k * .185, 'satin', NAVY, .004); m.box(.12, .014, .010, q * .54, .628, zs + .27 + k * .185, 'metal', STEEL, .002)
    for i in range(5):
        m.box(.21, .285, .005, -.56 + (i % 2) * .010, .46, zs + .538 + i * .005, 'paper', ('#fbfaf5', '#f2e9d2')[i % 2], 0, rot=(0, 0, i * 3 - 5))
    m.box(.30, .22, .060, .54, .46, zs + .538, 'dark', '#1b1e28', .004); m.led(.42, .571, zs + .565, 'y', .004, 'green'); m.led(.44, .571, zs + .565, 'y', .004, 'teal')
    with m.at(0, .475, T + .001, rz=180), m.at(rx=9):
        m.box(.42, .255, .012, 0, 0, 0, 'glossdark', '#05060a', .003); m.quad(.396, .223, 0, .004, .0124, 'z', 'Screen', V(0, 1))
    m.box(.44, .05, .030, 0, .350, T, 'dark', BLACK, .004)
    for q, rz in ((-1, 166), (1, 193)):
        m.paper(.21, .297, q * .46, .44, T + .001, rz, seed=3 + q, lines=8)
    m.paper(.21, .297, -.448, .425, T + .0026, 176, seed=6, lines=8); m.tube([(.40, .52, T + .007), (.53, .49, T + .007)], .0045, 'satin', CORAL, 8); tumbler(m, .68, .45, T); tumbler(m, -.70, .47, T, .8); m.mug(-.93, .55, T, '#f4f5fb', 200); tablet(m, .92, .56, T, 128, V(0, 1))
    m.cable([(.20, .36, T - .05), (.22, .42, zs + .62), (.16, .40, zs + .3), (.18, .46, zs + .03), (.10, .62, zs + .005), (-.3, .70, zs + .005)], .005)
    # towers on both sides of the backdrop: navy cloth in a steel frame, a white fin and three colour bars
    for q in (-1, 1):
        x = q * 2.14; m.box(.62, .36, .05, x, 1.76, PAD, 'dark', BLACK, .004, skip='-z'); m.box(.60, .30, 2.33, x, 1.77, PAD + .05, 'satin', '#e9ecf2', .008, 1); m.box(.50, .020, 2.17, x + q * .025, 1.618, PAD + .13, 'fabric', NAVY, .008, 1)
        for k, (cc, h) in enumerate(((TEAL, 1.72), (VIOLET, 1.28), (CORAL, .84))):
            m.box(.030, .010, h, x + q * (-.135 + k * .055), 1.606, PAD + .22, 'satin', cc, .003)
        m.box(.014, .024, 2.20, x - q * .245, 1.617, PAD + .115, 'chrome', CHROME, .003)
        for z in (.13, 2.27):
            m.box(.53, .024, .012, x + q * .018, 1.617, z, 'chrome', CHROME, .002)
        for z in (.5, 1.2, 1.9):
            m.box(.10, .012, .05, x, 1.924, z, 'metal', STEEL, .003); m.screw(x - .03, 1.931, z + .025, 'y'); m.screw(x + .03, 1.931, z + .025, 'y')
    places(m, zs, (0, 1.05), ((-1.27, 1.02, 48), (1.27, 1.02, -48)), ((.235, .40, T, 168), (-.93, .36, T, 200), (.93, .36, T, 160)))
    m.look.screen = tex.save('tvset_news_screen', s.a, 90)


def make_tvset_talk(m):
    s, V = _pictures('talk', m); zs = PAD + .07; cy = .79; m.look.glow = '#ffc98a'; m.look.glow_k = 1.5
    floor(m, 'matte', '#6a5f58', ('#f4f0e6', TEAL, CORAL)); foldback(m, 1.36, -.66, aim(1.36, -.66, (0, 1.05)), V(0, 0))
    # stage of walnut boards with a rounded front
    O = [(-1.75, 1.60)] + _curve([(-1.75, .42), (-1.60, .12), (-1.15, -.01), (0, -.03), (1.15, -.01), (1.60, .12), (1.75, .42)], 5) + [(1.75, 1.60)]
    m.prism([(x * .985, (y - cy) * .97 + cy) for x, y in O], .022, 0, 0, PAD, 'dark', BLACK, 0, bottom=False); m.prism(O, .048, 0, 0, PAD + .022, 'walnut', '#ffffff', .005)
    front = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(O[1:], O[2:]) if a[0] <= x <= b[0] and b[0] > a[0])
    for i in range(1, 22):
        x = -1.75 + i * .159; y0 = front(x) + .008; m.quad(.003, 1.595 - y0, x, (1.595 + y0) / 2, zs + .0005, 'z', 'dark', c='#1d120b')
    # round rug with a pattern of rings and tassels, laid on the boards
    with m.at(0, .66, zs, s=(1.18, .655, .4)):
        R = (1.02, .97, .90, .84, .60, .56, .30, .26); C = ('#c9553f', '#f0e2c8', '#2f5f6a', '#f0e2c8', '#c9553f', '#e0a24a', '#2f5f6a', '#f0e2c8'); m.lathe([(R[0], 0), (R[0], .007, 1), (R[0] - .006, .010), (R[1], .010)], mat='fabric', c=C[0], n=64)
        for i in range(1, 8):
            m.lathe([(R[i], .010), (R[i + 1] if i < 7 else 0, .010)], mat='fabric', c=C[i], n=64)
        for i in range(24):
            t = i / 24 * 2 * math.pi; m.prism([(-.035, 0), (0, -.10), (.035, 0), (0, .10)], .0016, math.cos(t) * .72, math.sin(t) * .72, .0095, 'fabric', '#f0e2c8', 0, bottom=False)
    zr = zs + .004
    # low round table with a brass rim, books, flowers and glasses
    tx, ty = 0, .20; top = zr + .44
    m.lathe([(0, 0), (.20, 0), (.205, .008, 1), (.19, .018), (.05, .030), (.032, .06), (.030, .36), (.07, .395), (.16, .408)], tx, ty, zr, mat='dark', c='#2a2420', n=36, sharp=50); m.lathe([(0, .405), (.36, .405), (.385, .418), (.39, .430, 1), (.385, .438), (.375, .440), (0, .440)], tx, ty, zr, mat='walnut', c='#ffffff', n=56); m.ring(.3905, .0035, tx, ty, zr + .424, mat='chrome', c='#d9b46a', n=56, m=6)
    for i, (w, cc) in enumerate(((.24, '#2f5f6a'), (.22, '#e0a24a'), (.20, '#c9553f'))):
        m.box(w, w * .70, .024, tx + .13, ty + .03, top + i * .024, 'paper', '#f4efe2', .001, rot=(0, 0, 12 - i * 16)); m.box(w + .006, w * .70 + .008, .003, tx + .13, ty + .03, top + .0225 + i * .024, 'satin', cc, .001, rot=(0, 0, 12 - i * 16))
    with m.at(tx + .13, ty + .03, top + .0735):
        m.lathe([(0, 0), (.030, 0), (.043, .030), (.036, .075), (.020, .100), (.024, .112, 1), (.020, .112)], mat='gloss', c='#3fa79b', n=24, sharp=50); rn = random.Random(4)
        for i in range(9):
            a = i * 2.4; r = .03 + .010 * i * .8; h = .20 + rn.random() * .07; x, y = math.cos(a) * r, math.sin(a) * r; m.tube([(x * .1, y * .1, .10), (x * .6, y * .6, h - .06), (x, y, h)], .0018, 'satin', '#5d8f4e', 5, 3); m.ball(.018, x, y, h, 'matte', ('#f2c14e', '#e2725b', '#f6ead2')[i % 3], 10, 5, (1, 1, .65))
    tumbler(m, tx - .03, ty + .27, top); tumbler(m, tx - .26, ty + .08, top, .7); tumbler(m, tx + .27, ty - .13, top, .9)
    # three arm chairs; the host in the middle
    seats = ((0, 1.02, 0, '#d9574f'), (-1.06, .58, 62, '#3b7f84'), (1.06, .58, -62, '#3b7f84'))
    for x, y, rz, cc in seats:
        with m.at(x, y, zr, rz=rz, s=(1.30, 1.28, .98)):
            tub(m, cc, wood=True)
        with m.at(x, y, zr, rz=rz):
            m.pillow(.34, .28, .10, .02, .135, .575, (74, 0, 4), c=('#f0e2c8', '#e0a24a')[rz != 0])
    # plant and a lamp at the back corners of the stage
    pot(m, -1.47, 1.36, zs, .135, .24, '#e9e1d2'); leafy(m, -1.47, 1.36, zs + .21, .60, 13, seed=5)
    with m.at(1.47, 1.37, zs):
        m.lathe([(0, 0), (.13, 0), (.135, .008, 1), (.125, .018), (.02, .026), (.010, .04)], mat='dark', c='#2a2420', n=30); m.cyl(.009, 1.30, z=.03, mat='chrome', c='#d9b46a', n=12); m.lathe([(.170, 1.20), (.115, 1.46)], mat='paper', c='#f6e6c8', n=32); m.lathe([(.113, 1.46), (.168, 1.20)], mat='paper', c='#fff3dc', n=32); m.ball(.050, z=1.31, mat='Glow', n=14); m.ring(.170, .003, z=1.20, mat='chrome', c='#d9b46a', n=32, m=5); m.ring(.115, .003, z=1.46, mat='chrome', c='#d9b46a', n=32, m=5)
        for a in (0, 120, 240):
            t = math.radians(a); m.bar((0, 0, 1.31), (math.cos(t) * .145, math.sin(t) * .145, 1.31), .0025, 'chrome', '#d9b46a', 5)
    # towers of wooden slats with warm light behind them; shelves with things in the outer half
    for q in (-1, 1):
        x = q * 2.14; m.box(.64, .32, .05, x, 1.78, PAD, 'dark', '#2a2420', .004, skip='-z'); m.box(.62, .06, 2.33, x, 1.90, PAD + .05, 'walnut', '#ffffff', .004); m.box(.62, .28, .030, x, 1.79, PAD + 2.35, 'walnut', '#ffffff', .004)
        for i in range(6):
            m.box(.026, .060, 2.30, x - q * .29 + q * i * .050, 1.70, PAD + .05, 'oak', '#ffffff', .005)
        m.box(.26, .012, 2.24, x - q * .165, 1.862, PAD + .08, 'Glow', b=0, skip='y -z z')
        m.box(.022, .28, 2.30, x + q * .020, 1.79, PAD + .05, 'walnut', '#ffffff', .002); m.box(.022, .28, 2.30, x + q * .298, 1.79, PAD + .05, 'walnut', '#ffffff', .002)
        for k in range(5):
            z = PAD + .05 + k * .46; xs = x + q * .16; m.box(.26, .26, .022, xs, 1.79, z, 'walnut', '#ffffff', .002); z += .022
            if (k + (q > 0)) % 3 == 0:
                for i in range(6):
                    h = .20 + .035 * ((i * 5 + k) % 4); m.box(.028, .16, h, xs - .095 + i * .032, 1.76, z, 'satin', ('#c9553f', '#f0e2c8', '#2f5f6a', '#e0a24a', '#3b4a5e', '#8fa37a')[(i + k) % 6], .002, rot=(0, 7 if i == 5 else 0, 0))
            elif (k + (q > 0)) % 3 == 1:
                m.lathe([(0, 0), (.045, 0), (.075, .06), (.060, .16), (.024, .22), (.030, .245, 1), (.024, .245)], xs - .03, 1.76, z, mat='stone', c=('#e0a24a', '#3fa79b')[q > 0], n=26, sharp=50); m.lathe([(0, 0), (.028, 0), (.040, .035), (.030, .085), (.018, .10)], xs + .07, 1.73, z, mat='stone', c='#f0e2c8', n=18, sharp=50)
            else:
                m.box(.17, .020, .13, xs, 1.80, z, 'satin', '#2a2420', .003, rot=(-9, 0, 0)); m.quad(.15, .11, xs, 1.7862, z + .0685, (0, -math.cos(math.radians(9)), math.sin(math.radians(9))), 'satin', c='#8fc4cf'); m.ball(.040, xs + .075, 1.73, z + .040, 'chrome', '#d9b46a', 16)
    hx, hy, _, _ = seats[0]; chair = lambda q: (q[0] + math.sin(math.radians(q[2])) * .02, q[1] - math.cos(math.radians(q[2])) * .02, q[2])
    places(m, zr, chair(seats[0])[:2], (chair(seats[1]), chair(seats[2])), ((-.13, ty + .245, top, aim(-.13, ty + .245, (0, 1.02))), (-.30, ty - .03, top, aim(-.30, ty - .03, (-1.06, .58))), (.30, ty + .06, top, aim(.30, ty + .06, (1.06, .58)))))
    m.look.screen = tex.save('tvset_talk_screen', s.a, 90)


def make_tvset_lit(m):
    s, V = _pictures('lit', m); zs = PAD + .16; T = zs + 1.0; w = tex.Canvas(1536, 912, '#071019'); w.a[:600] = s.a; m.look.glow_k = 1.9
    # strip for the curved display in the front of the desk: a sound wave on violet and blue
    import numpy as np
    g = np.linspace(0, 1, 1536)[None, :, None]; w.a[610:910] = tex.rgb('#1b2c6e') * (1 - g) + tex.rgb('#3a1f6a') * g
    for i in range(3):
        w.wave(0, 640 + i * 20, 1536, 220 - i * 30, (VIOLET, BLUE, TEAL)[i], i + 3, 12, 6)
    floor(m, 'satin', '#232838', (TEAL, '#f4f5fb', VIOLET)); foldback(m, 1.36, -.66, aim(1.36, -.66, (0, 1.05)), region(0, 0, 512, 288, 1536, 912))
    # two curved steps with light under each edge
    def step(k, yb=1.60):
        return [(-1.75 + k, yb)] + _curve([(-1.75 + k, .55), (-1.62 + k, .24 + k * .5), (-1.10 + k * .7, .03 + k), (0, -.06 + k), (1.10 - k * .7, .03 + k), (1.62 - k, .24 + k * .5), (1.75 - k, .55)], 6) + [(1.75 - k, yb)]
    for k, z in ((0, PAD), (.17, PAD + .08)):
        O = step(k); I = [(x * .975, (y - .8) * .97 + .8) for x, y in O]; m.prism(I, .030, 0, 0, z, 'dark', '#0c0d12', 0, bottom=False); m.sweep([(.001, .008), (.016, .008), (.016, .026), (.001, .026)], [(x, y, z) for x, y in I], 'Glow'); m.prism(O, .050, 0, 0, z + .030, 'gloss', ('#dde1ea', '#eef0f5')[k > 0], .006)
        m.sweep([(-.060, .0796), (-.040, .0796), (-.040, .0808), (-.060, .0808)], [(x, y, z) for x, y in O[1:-1]], 'rubber', '#3a4052')
    for r in (.62, .66):
        m.ring(r, .004, 0, 1.0, zs + .0005, mat='Glow', n=64, m=4)
    F = [(-1.14, .92), (-1.16, .64), (-1.02, .40), (-.62, .22), (0, .15), (.62, .22), (1.02, .40), (1.16, .64), (1.14, .92)]; B = [(.86, .93), (.76, .76), (.42, .655), (0, .63), (-.42, .655), (-.76, .76), (-.86, .93)]; f = _curve(F, 6); b = _curve(B, 5)
    # desk: glass layer on a walnut top, white shells, light in the gaps and the display in the middle
    m.prism(f + b, .040, 0, 0, T - .052, 'walnut', '#ffffff', .005); m.prism([(x * .992, (y - .5) * .985 + .5) for x, y in f + b], .012, 0, 0, T - .012, 'glossdark', '#151a2c', .003); m.sweep([(-.002, -.046), (.0035, -.046), (.0035, -.038), (-.002, -.038)], [(x, y, T) for x, y in f], 'chrome', '#e0b96e')
    P = [(x, y, zs) for x, y in f]; m.sweep([(-.14, 0), (-.10, 0), (-.10, .09), (-.14, .09)], P, 'dark', '#0c0d12')
    for z0, z1, a, e in ((.090, .275, -.085, -.062), (.665, .930, -.040, -.064)):
        m.sweep([(-.13, z0), (a, z0), (a + .004, z0 + .006), (e + .004, z1 - .006), (e, z1), (-.13, z1)], P, 'gloss', '#e6e9f0', sharp=25)
    for zz in (.064, .279, .638):
        m.sweep([(-.10, zz), (-.066, zz), (-.066, zz + .022), (-.10, zz + .022)], P, 'Glow')
    m.sweep([(-.060, -.066), (-.018, -.066), (-.018, -.053), (-.060, -.053)], [(x, y, T) for x, y in f], 'Glow'); m.sweep([(-.13, .300), (-.060, .300), (-.046, .640), (-.13, .640)], P, 'glossdark', '#0a0d18', sharp=25)
    G = offset(f, -.0475); n = len(G); cum = [0]
    for a, c_ in zip(G, G[1:]):
        cum.append(cum[-1] + math.dist(a, c_))

    def at(u):
        d = cum[-1] * (.09 + .82 * u); i = max(j for j in range(n - 1) if cum[j] <= d); k = (d - cum[i]) / (cum[i + 1] - cum[i]); return G[i][0] + (G[i + 1][0] - G[i][0]) * k, G[i][1] + (G[i + 1][1] - G[i][1]) * k
    r0 = region(0, 610, 1536, 300, 1536, 912); import numpy as np
    Q = []; U = []; N = []
    for i in range(41):
        for z in (.322, .618):
            x, y = at(i / 40); xa, ya = at(max(0, i / 40 - .01)); xb, yb = at(min(1, i / 40 + .01)); t = Vector((xb - xa, yb - ya, 0)).normalized(); o = .0025 if z > .5 else -.0095; Q.append((x + t.y * o, y - t.x * o, zs + z)); N.append((t.y, -t.x, -.04)); U.append((r0[0] + (r0[2] - r0[0]) * i / 40, r0[1] if z < .5 else r0[3]))
    m.add(Q, N, U, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(40)], 'Screen', '#ffffff')
    with m.at(0, .15 + .050, zs + .80):
        m.cyl(.100, .012, 0, 0, 0, '-y', 'glossdark', '#14161f', .003, 40); m.ring(.100, .0032, 0, -.011, 0, '-y', 'Glow', n=44, m=6); emblem(m, 0, -.011, 0, .088, 'Glow')
    # host's side: two cabinets, rack drawer, screens let into the top
    for q in (-1, 1):
        m.box(.30, .27, .84, q * .68, .565, zs + .09, 'gloss', '#e6e9f0', .008, 1); m.box(.27, .012, .36, q * .68, .703, zs + .50, 'glossdark', '#151a2c', .004); m.box(.27, .012, .34, q * .68, .703, zs + .13, 'glossdark', '#151a2c', .004); m.box(.27, .006, .008, q * .68, .705, zs + .482, 'Glow', b=.001)
        with m.at(q * .235, .50, T, rz=180 - q * 7), m.at(rx=10):
            m.box(.40, .242, .012, 0, 0, 0, 'glossdark', '#05060a', .003); m.quad(.378, .212, 0, .004, .0124, 'z', 'Screen', region((0, 1024)[q > 0], 300, 512, 288, 1536, 912))
        m.box(.38, .04, .030, q * .222, .385, T, 'dark', BLACK, .004)
    m.box(1.06, .012, .50, 0, .32, zs + .38, 'glossdark', '#151a2c', .002); m.bar((-.52, .44, zs + .15), (.52, .44, zs + .15), .016, 'chrome', CHROME, 14)
    for i, cc in enumerate((BLACK, '#2f6fc4', CORAL)):
        m.cable([(-.45, .36 + i * .015, zs + .84), (-.1, .37 + i * .02, zs + .70 - i * .04), (.25, .36, zs + .82), (.48, .38 + i * .02, zs + .60)], .005, cc)
    m.paper(.21, .297, -.60, .49, T + .0005, 190, seed=4, lines=8); m.paper(.21, .297, .60, .48, T + .0005, 171, seed=9, lines=8); tumbler(m, -.78, .46, T); tumbler(m, .80, .55, T, .8); tablet(m, -.98, .70, T, 226, region(0, 300, 512, 288, 1536, 912)); tablet(m, .99, .72, T, 134, region(512, 300, 512, 288, 1536, 912))
    # light columns beside the backdrop: fins that grow in width, tubes of light between them
    for q in (-1, 1):
        x = q * 2.14; m.box(.64, .34, .06, x, 1.77, PAD, 'dark', '#0c0d12', .004, skip='-z'); m.box(.62, .05, 2.33, x, 1.90, PAD + .06, 'gloss', '#151a2c', .004); m.box(.64, .32, .035, x, 1.78, PAD + 2.37, 'gloss', '#e6e9f0', .008, 1)
        for i in range(5):
            xx = x - q * .27 + q * i * .135; d = .26 - .030 * i; m.box(.034, d, 2.32, xx, 1.875 - d / 2, PAD + .06, 'gloss', '#e6e9f0', .006, 1)
            if i < 4:
                m.cyl(.014, 2.18, xx + q * .0675, 1.845, PAD + .12, mat='Glow', n=10)
                for z in (.10, 2.29):
                    m.cyl(.018, .035, xx + q * .0675, 1.845, PAD + z, mat='chrome', c=CHROME, n=12)
    places(m, zs, (0, 1.07), ((-1.34, 1.11, 50), (1.34, 1.11, -50)), ((0, .44, T, 180), (-.90, .46, T, 210), (.90, .46, T, 150)))
    m.look.screen = tex.save('tvset_lit_screen', w.a, 90)


# cameras ---------------------------------------------------------------------------------------------------------------
def _tripod(m, h, R=.37):
    """Three double legs with a spreader and rubber feet; h = height of the bowl."""
    for i in range(3):
        a = math.radians(-90 + i * 120 + 180); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); A = d * .055 + Vector((0, 0, h - .03)); F = d * R + Vector((0, 0, .03)); k = A.lerp(F, .52); e = A.lerp(F, .48)
        for q in (-.022, .022):
            m.bar(A + s * q, k + s * q, .0115, 'metal', '#3a3f4f' if q < 0 else '#3a3f4f', 9); m.bar(e + s * q * .55, F + s * q * .25, .0085, 'metal', STEEL, 8)
        u = k; m.box(.070, .034, .060, u.x, u.y, u.z - .03, 'dark', BLACK, .006, 1, rot=(0, 0, math.degrees(a) + 90)); m.knob(u.x + d.x * .018, u.y + d.y * .018, u.z, (d.x, d.y, 0), .013, .018, '#1c1f29', CORAL, 10)
        m.box(.075, .05, .05, d.x * .06, d.y * .06, h - .055, 'dark', BLACK, .008, 1, rot=(0, 0, math.degrees(a) + 90)); m.cyl(.026, .032, F.x, F.y, 0, mat='rubber', c='#15171d', n=14, b=.008, bottom=True); g = A.lerp(F, .80); m.bar((0, 0, g.z - .02), g, .0065, 'metal', '#5b6170', 7)
    m.cyl(.026, .03, 0, 0, h * .20 - .01, mat='dark', c=BLACK, n=14); m.lathe([(.045, h - .07), (.072, h - .045), (.078, h - .012, 1), (.074, h), (0, h)], mat='dark', c='#1c1f29', n=28); m.bar((0, 0, h - .07), (0, 0, h - .15), .014, 'dark', BLACK, 10); m.ball(.020, 0, 0, h - .155, 'rubber', '#15171d', 12)


def _head(m, z, bars=2):
    """Fluid head; the camera plate is .125 above z. Pan bars run back (+Y) to the operator."""
    m.cyl(.058, .035, 0, 0, z, mat='dark', c=BLACK, n=26); m.ring(.0585, .002, 0, 0, z + .018, mat='chrome', c=CHROME, n=26, m=5); m.box(.095, .105, .075, 0, 0, z + .033, 'dark', '#2a2e3b', .012, 2)
    for q in (-1, 1):
        ax = 'x' if q > 0 else '-x'; m.cyl(.037, .026, q * .046, 0, z + .072, ax, 'dark', BLACK, .005, 24); m.cyl(.024, .004, q * .072, 0, z + .072, ax, 'satin', AMBER if bars < 2 else VIOLET, .001, 20)
        for k in range(8):
            t = math.radians(k * 45); m.led(q * .0725, math.cos(t) * .031, z + .072 + math.sin(t) * .031, ax, .002, 'white') if k == 2 else None
        if q > 0 or bars > 1:
            m.tube([(q * .072, .02, z + .060), (q * .125, .10, z + .050), (q * .165, .405, z - .045)], .0095, 'metal', '#8d94a4', 10, 3); m.tube([(q * .165, .385, z - .040), (q * .170, .505, z - .072)], [.016, .014], 'rubber', '#15171d', 12)
    m.box(.085, .200, .018, 0, 0, z + .107, 'metal', '#5b6170', .004, 1)
    if bars > 1:
        # zoom grip and focus grip on the bars
        m.box(.040, .050, .045, .168, .44, z - .045, 'dark', '#2a2e3b', .010, 1); m.led(.168, .44, z + .0005, 'z', .005, 'red'); m.lathe([(.022, 0), (.026, .004), (.026, .026, 1), (.022, .030), (0, .030)], -.182, .44, z - .055, '-x', 'rubber', '#15171d', 20)


def _lens(m, y, z, r=.052, L=.21, c='#22252f'):
    """Zoom lens looking at -Y with rings, a zoom rocker box and coated glass. Returns the y of the front."""
    k = r / .052; m.lathe([(r * .72, 0), (r * .72, .02), (r * .86, .026), (r * .86, L * .30, 1), (r * .92, L * .31), (r * .92, L * .56, 1), (r, L * .60), (r, L * .78), (r * 1.16, L * .88), (r * 1.20, L, 1), (r * 1.13, L), (r * 1.02, L - .020)], 0, y, z, '-y', 'dark', c, 32, sharp=30)
    for i in range(3):
        m.ring(r * .925, .0016, 0, y - L * (.36 + i * .06), z, '-y', 'rubber', '#3a3f4f', 30, 5)
    m.ring(r * .935, .0022, 0, y - L * .585, z, '-y', 'satin', CORAL, 30, 5); m.ring(r * 1.01, .0016, 0, y - L * .70, z, '-y', 'satin', '#f4f5fb', 30, 5)
    m.lathe([(r * 1.02, 0), (r * .70, .012), (0, .020)], 0, y - L + .022, z, '-y', 'glossdark', '#2a2358', 28, sharp=80); m.ring(r * .72, .0016, 0, y - L + .0085, z, '-y', 'glossdark', '#4a5a9a', 26, 5)
    m.box(.040 * k, L * .44, .062 * k, -r * 1.20, y - L * .36, z - .030 * k, 'dark', '#1b1e28', .008, 1); m.box(.004, .046, .016, -r * 1.20 - .0205 * k, y - L * .32, z + .004, 'rubber', '#3a3f4f', .004); return y - L


def _finder(m, x, y, z, uv, k=1.0):
    """Viewfinder screen with a sun hood that looks back at the operator (+Y)."""
    with m.at(x, y, z, rz=180, s=k):
        m.box(.168, .050, .112, 0, .025, -.056, 'dark', BLACK, .008, 1); m.quad(.150, .0844, 0, -.0006, .003, '-y', 'Screen', uv); m.box(.172, .060, .005, 0, -.030, .055, 'dark', '#1c1f29', .001)
        for q in (-1, 1):
            m.prism([(0, -.052), (0, .058), (-.060, .058), (-.060, .035)], .004, q * .085 - .002, 0, 0, 'dark', '#1c1f29', .001, 'x', sharp=20)
        for i in range(4):
            m.cyl(.0045, .004, -.055 + i * .018, -.0005, -.0485, '-y', 'dark', '#4a5064', .001, 8)
        m.led(.070, -.0005, -.0485, '-y', .003, 'red')


def _body(m, z, c, L=.30, W=.125, H=.19):
    """Camera body on a plate at z: cheek with controls, top handle, battery at the back. Lens mount at y = -L/2."""
    dk = 'dark' if c[1] in '0123' else 'plastic'; m.box(W, L, H, 0, 0, z, dk, c, .014, 2); f = -L / 2; m.box(W * .9, .014, H * .86, 0, f - .006, z + H * .07, 'dark', '#1c1f29', .008, 1)
    for q, ax in ((-1, '-x'), (1, 'x')):
        with m.face(q * W / 2, 0, z + H / 2, ax):
            e = q; m.box(L * .80, H * .66, .006, 0, 0, 0, 'dark', '#1c1f29', .004, 1, skip='-z')
            if q > 0:
                # operator's side: switches, two wheels, small display
                m.box(.070, .044, .003, .055, .025, .006, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.064, .037, .055, .025, .0094, 'z', 'Screen', (0, 0, .5, .5))
                for i in range(5):
                    m.box(.012, .008, .004, -.085 + i * .022, -.030, .006, 'plastic' if i % 2 else 'Led', '#aeb6cc', .0015, skip='-z', led=('red', 'green', 'amber', 'teal', 'white')[i])
                for i in range(3):
                    m.cyl(.0055, .004, -.085 + i * .024, .008, .006, 'z', 'chrome', '#b9bec8', .001, 10); m.bar((-.085 + i * .024, .008, .008), (-.085 + i * .024, .008 + (.006 if i % 2 else -.006), .018), .0019, 'chrome', '#e0e3ea', 6)
                m.knob(-.083, .038, .006, 'z', .009, .010, '#2a2e3b', CORAL, 14, 30); m.knob(-.050, .038, .006, 'z', .009, .010, '#2a2e3b', '#f4f5fb', 14, -40)
            else:
                m.vents(.10, .07, -.03, .010, .006, 8, 'z', vertical=True); m.box(.060, .030, .004, .075, -.030, .006, 'satin', VIOLET, .002, skip='-z')
                for i in range(3):
                    m.plug(.062 + i * .020, .022, .006, 'z', 'bnc')
    # handle on two posts
    t = z + H; m.tube([(0, f + .035, t - .01), (0, f + .040, t + .060), (0, f + .075, t + .078), (0, L / 2 - .070, t + .078), (0, L / 2 - .045, t + .050), (0, L / 2 - .042, t - .01)], .0125, 'dark', '#1c1f29', 12, 3, flat=1.3); m.box(.030, .095, .018, 0, 0, t + .070, 'rubber', '#15171d', .007, 1)
    # battery and sockets at the back
    b = L / 2; m.box(W * .86, .050, H * .74, 0, b + .022, z + H * .13, 'dark', '#2a2e3b', .008, 1); m.box(W * .6, .002, .030, 0, b + .048, z + H * .62, 'satin', AMBER, .001)
    for i in range(4):
        m.led(-.030 + i * .020, b + .0472, z + H * .42, 'y', .004, ('green', 'green', 'green', 'off')[i], True)


def _prompter(m, y, z, uv, lines):
    """Autocue: a flat screen below and a slanted glass in front of the lens, in a hood that is open to the front. y = front of the lens."""
    W = .36; f = y - .40; zl = z - .190
    m.box(.030, .46, .018, -.10, y - .07, zl - .028, 'metal', '#8d94a4', .003); m.box(.030, .46, .018, .10, y - .07, zl - .028, 'metal', '#8d94a4', .003)
    m.box(W + .02, .30, .024, 0, f + .17, zl - .008, 'dark', BLACK, .005, 1); m.quad(W - .02, .235, 0, f + .17, zl + .0165, 'z', 'Screen', uv)
    # glass at 45 degrees with the mirrored lines on it
    n = Vector((0, -1, 1)).normalized(); c = Vector((0, f + .175, z - .012)); m.quad(W - .01, .395, *c, tuple(n), 'Glass')
    for i, w in enumerate(lines):
        p = c + Vector((0, 1, 1)).normalized() * (.125 - i * .050) + n * .002; x = 0
        for j in range(3):
            l = W * (.13 + .06 * ((i * 3 + j * 5) % 4)) * w; m.quad(l, .022, -W * .36 + x + l / 2, p.y, p.z, tuple(n), 'Led', WHITE); x += l + .016
    for q in (-1, 1):
        m.tube([(q * W / 2, f + .030, zl + .016), (q * W / 2, f + .315, z + .135)], .005, 'metal', '#8d94a4', 7)
        m.prism([(f + .315, z + .145), (y + .030, z + .120), (y + .030, z - .120), (f + .060, zl + .012), (f + .022, zl + .012)], .004, q * (W / 2 + .004) - .002, 0, 0, 'dark', '#15171f', .001, 'x', sharp=20)
    a = Vector((0, f + .315, z + .147)); b = Vector((0, y + .035, z + .122)); m.prism([(f + .315, z + .143), (f + .315, z + .147), (y + .035, z + .124), (y + .035, z + .120)], W + .012, -W / 2 - .006, 0, 0, 'dark', '#15171f', 0, 'x', sharp=20)
    # cloth at the back, closed round the lens
    hole = .070
    for x0, x1, z0, z1 in ((-W / 2, -hole, z - .125, z + .122), (hole, W / 2, z - .125, z + .122), (-hole, hole, z + hole, z + .122), (-hole, hole, z - .125, z - hole)):
        m.box(x1 - x0, .006, z1 - z0, (x0 + x1) / 2, y + .030, z0, 'fabric', '#1b1d26', 0)
    m.ring(hole, .007, 0, y + .029, z, '-y', 'fabric', '#1b1d26', 26, 6)


def _tally(m, x, y, z, w=.11, axis='-y'):
    with m.face(x, y, z, axis):
        m.box(w + .012, .040, .008, 0, 0, -.006, 'dark', BLACK, .003, skip='-z'); m.box(w, .028, .006, 0, 0, .001, 'OnAir', b=.0025, skip='-z')


def _cam_screen(m):
    s = tex.Canvas(1024, 576); broadcast(s, 0, 0, 512, 288, 0); broadcast(s, 512, 0, 512, 288, 1); s.rect(0, 288, 1024, 288, '#05060a')
    for i, w in enumerate((.9, .8, .95, .7, .86)):
        s.label(40, 306 + i * 52, 900 * w, 34, '#f4f5fb' if i != 1 else AMBER, .95, i)
    for k in range(2):
        s.frame(k * 512 + 50, 28, 412, 232, 3, '#f4f5fb', 0, .6)
    m.look.screen = tex.save(m.key + '_screen', s.a, 90); return region(0, 0, 512, 288, 1024, 576), region(512, 0, 512, 288, 1024, 576), region(0, 288, 1024, 288, 1024, 576)


def _snake(m, c, z=.006, x=.10):
    """Camera cable that hangs off the stand and lies in a loop on the floor."""
    m.cable([(x, .15, .55), (x + .03, .19, .28), (x + .02, .24, .05), (x - .02, .30, z), (x - .12, .345, z), (x - .22, .30, z), (x - .20, .23, z + .004), (x - .10, .25, z + .010), (x - .05, .33, z + .012), (x - .02, .385, z)], .0065, c, 7)


def make_tvcam_1(m):
    a, b, _ = _cam_screen(m); h = 1.235; _tripod(m, h); _head(m, h, 1); z = h + .125; _body(m, z, '#2a2e3b', .28, .115, .165); e = _lens(m, -.152, z + .088, .045, .165)
    # square hood on the lens, microphone on the handle, finder on the operator's left
    m.prism([(-.052, -.040), (.052, -.040), (.052, .040), (-.052, .040)], .012, 0, e + .012, z + .088, 'dark', BLACK, .003, '-y')
    for x0, z0, w, d in ((0, .052, .150, 1), (0, -.052, .150, 1)):
        m.box(w, .070, .004, x0, e - -.035, z + .088 + z0 - .002, 'dark', BLACK, .001)
    for q in (-1, 1):
        m.box(.004, .070, .104, q * .073, e - -.035, z + .036, 'dark', BLACK, .001)
    m.box(.030, .05, .020, -.035, -.075, z + .245, 'dark', BLACK, .004); m.ring(.019, .004, -.035, -.085, z + .280, '-y', 'rubber', '#15171d', 18, 6); m.cyl(.011, .12, -.035, -.02, z + .280, '-y', 'dark', '#1c1f29', .002, 14, bottom=True); m.lathe([(.016, 0), (.019, .01), (.019, .10), (.012, .115), (0, .118)], -.035, -.115, z + .280, '-y', 'rubber', '#2a2d36', 18, sharp=70)
    m.bar((.03, -.02, z + .225), (.10, .03, z + .225), .006, 'chrome', CHROME, 8); _finder(m, .110, .070, z + .215, a, .80); m.cable([(-.035, .005, z + .28), (-.06, .04, z + .25), (-.055, .06, z + .17)], .0028); _snake(m, BLACK); m.led(.03, -.147, z + .150, '-y', .005, 'red')


def _pedestal(m, h, body='#2a2e3b', ring=True):
    """Studio pedestal: three steered double wheels under a skirt, a column of three stages and a steering ring."""
    for i in range(3):
        a = math.radians(90 + i * 120); x, y = math.cos(a) * .275, math.sin(a) * .275
        with m.at(x, y, 0, rz=20):
            for q in (-1, 1):
                m.cyl(.052, .024, q * .022 - .012, 0, .052, 'x', 'rubber', '#15171d', .008, 22, bottom=True); m.cyl(.030, .004, q * .034, 0, .052, 'x' if q > 0 else '-x', 'metal', STEEL, .001, 16)
            m.box(.018, .05, .07, 0, 0, .05, 'metal', '#8d94a4', .003)
        m.lathe([(.085, .060), (.092, .066), (.090, .118, 1), (.070, .140), (0, .142)], x, y, 0, mat='dark', c=body, n=24, sharp=50); m.ring(.0925, .005, x, y, .064, mat='rubber', c='#e3b43a', n=24, m=5); b = math.radians(210 + i * 120)
        m.tube([(x, y, .115), (x * .45, y * .45, .125), (0, 0, .130)], [.045, .060, .085], 'dark', body, 14, flat=1.0)
    m.lathe([(.16, .10), (.165, .112), (.150, .165, 1), (.118, .185), (.105, .19)], mat='dark', c=body, n=30, sharp=40); m.lathe([(.100, .18), (.100, .66, 1), (.094, .668), (.080, .668)], mat='dark', c='#1c1f29', n=30)
    z = .66
    for r, t in ((.078, .30), (.060, 1)):
        e = min(h - .02, z + t); m.cyl(r, e - z, 0, 0, z, mat='metal', c='#dfe2e8', n=28, b=.001); z = e
        if z < h - .03:
            m.cyl(r + .008, .030, 0, 0, z - .012, mat='dark', c=BLACK, n=28, b=.004)
    m.cyl(.072, .03, 0, 0, h - .03, mat='dark', c=BLACK, n=28); m.box(.110, .012, .16, 0, -.101, .36, 'metal', STEEL, .004, 1); m.lathe([(.032, 0), (.032, .004, 1), (.028, .006), (0, .006)], 0, -.107, .47, '-y', 'dark', '#e8eaf0', 22); m.box(.003, .002, .024, .004, -.1138, .462, 'satin', CORAL, 0, rot=(0, 30, 0))
    if ring:
        zr = h - .17; m.ring(.215, .013, 0, 0, zr, mat='rubber', c='#1c1f29', n=44, m=9); m.cyl(.080, .030, 0, 0, zr - .020, mat='dark', c='#2a2e3b', n=26, b=.005)
        for i in range(4):
            a = math.radians(45 + 90 * i); m.tube([(math.cos(a) * .07, math.sin(a) * .07, zr - .006), (math.cos(a) * .21, math.sin(a) * .21, zr)], .008, 'chrome', CHROME, 8)
        m.ring(.215, .0138, 0, 0, zr, mat='satin', c=CORAL, n=5, m=9, arc=14, start=-97)


def make_tvcam_2(m):
    a, b, t = _cam_screen(m); h = 1.215; _pedestal(m, h); _head(m, h, 2); z = h + .125; c = '#dfe3ea'; _body(m, z, c, .34, .15, .215)
    # box lens with vents and a round front, behind the glass of the autocue
    zl = z + .110; m.box(.190, .215, .190, 0, -.285, zl - .095, 'dark', '#2a2e3b', .016, 2); m.box(.150, .004, .060, 0, -.30, zl + .094, 'dark', BLACK, .002); m.vents(.10, .10, .095, -.285, zl, 7, 'x'); m.box(.002, .11, .036, -.0955, -.285, zl - .018, 'satin', TEAL, .001); y = -.392
    m.lathe([(.082, 0), (.082, .010, 1), (.076, .016), (.068, .006)], 0, y, zl, '-y', 'dark', BLACK, 34); m.lathe([(.068, .004), (.046, .014), (0, .020)], 0, y, zl, '-y', 'glossdark', '#2a2358', 30, sharp=80); m.ring(.050, .0016, 0, y - .0145, zl, '-y', 'glossdark', '#4a5a9a', 28, 5)
    _prompter(m, y - .006, zl, t, (1, .9, 1, .8, .95)); _finder(m, 0, .085, z + .385, a, 1.25); m.box(.05, .10, .10, 0, .05, z + .24, 'dark', '#1c1f29', .008, 1)
    _tally(m, 0, .018, z + .495, .130); m.box(.10, .03, .03, 0, .035, z + .462, 'dark', BLACK, .004); m.box(.024, .018, .010, .045, .0865, z + .308, 'OnAir', b=.003)
    # number plate and a script clip on the side, thick cable
    m.cable([(.02, .215, z + .05), (.03, .27, z - .05), (.05, .22, z - .35), (.10, .15, .62), (.10, .15, .55)], .0065, '#e3b43a', 7); _snake(m, '#e3b43a')


def make_tvcam_3(m):
    a, b, t = _cam_screen(m); h = 1.16
    # round motor base with a light ring and a safety bumper, smooth white column
    m.lathe([(0, .022), (.33, .022), (.345, .030), (.350, .060), (.345, .090, 1), (.33, .104)], mat='rubber', c='#1c1f29', n=52); m.lathe([(.330, .104), (.325, .150), (.300, .176, 1), (.20, .200), (.135, .215)], mat='plastic', c='#e9ecf2', n=52, sharp=50); m.ring(.338, .0055, 0, 0, .108, mat='Led', n=56, m=6, led='teal')
    for i in range(3):
        a_ = math.radians(90 + i * 120); m.cyl(.040, .036, math.cos(a_) * .25 - .018, math.sin(a_) * .25, .040, 'x', 'rubber', '#0c0d12', .006, 16, bottom=True)
    for q in (-1, 1):
        m.box(.060, .014, .020, q * .15, -.3075, .128, 'glossdark', '#05060a', .004, rot=(-14, 0, q * 25)); m.led(q * .15, -.318, .139, '-y', .005, 'red')
    m.lathe([(.130, .205), (.118, .24), (.112, .62, 1), (.104, .635), (.085, .638)], mat='plastic', c='#e9ecf2', n=36, sharp=40); m.cyl(.082, h - .62, 0, 0, .62, mat='metal', c='#dfe2e8', n=30, b=.001); m.cyl(.090, .025, 0, 0, .628, mat='dark', c=BLACK, n=30, b=.004); m.box(.120, .030, .20, 0, -.098, .34, 'dark', BLACK, .010, 1); m.box(.090, .003, .120, 0, -.1145, .40, 'glossdark', '#05060a', .001); m.quad(.082, .046, 0, -.1166, .485, '-y', 'Screen', a)
    m.lathe([(.016, 0), (.018, .006), (.016, .016, 1), (.012, .020), (0, .021)], 0, -.113, .370, '-y', 'satin', '#d8322e', 18)
    # motor head: turntable and a fork that holds the camera
    m.lathe([(.082, h), (.105, h + .008), (.105, h + .050, 1), (.098, h + .058), (0, h + .058)], mat='dark', c='#2a2e3b', n=34); m.ring(.106, .0024, 0, 0, h + .030, mat='Led', n=36, m=5, led='blue'); z = h + .120; W = .104
    m.box(.28, .12, .026, 0, 0, h + .058, 'dark', '#2a2e3b', .010, 2)
    for q in (-1, 1):
        ax = 'x' if q > 0 else '-x'; m.box(.034, .12, .19, q * .128, 0, h + .062, 'dark', '#2a2e3b', .012, 2); m.cyl(.048, .020, q * .143, 0, h + .195, ax, 'plastic', '#e9ecf2', .005, 28); m.cyl(.026, .003, q * .163, 0, h + .195, ax, 'satin', TEAL, .001, 22)
    _body(m, z, '#e9ecf2', .29, .150, .175); zl = z + .090; e = _lens(m, -.155, zl, .050, .15); _prompter(m, e + .004, zl, t, (1, .9, 1, .8, .95)); _tally(m, 0, -.02, z + .288, .11); m.box(.03, .05, .050, 0, .010, z + .245, 'dark', BLACK, .005)
    # status box and antenna on top of the body, cable inside a drag chain
    m.cyl(.0045, .14, .050, .10, z + .172, mat='dark', c=BLACK, n=8); m.ball(.007, .050, .10, z + .314, 'satin', CORAL, 8)
    for i in range(27):
        t_ = i / 26; m.box(.036, .020, .032, 0, .128 + .045 * math.sin(t_ * math.pi), .215 + t_ * .88, 'dark', '#3a3f4f', .005, rot=(-9 * math.cos(t_ * math.pi), 0, 0))
    m.cable([(0, .128, .23), (.01, .20, .215), (.03, .315, .15), (.03, .37, .05), (-.03, .385, .007), (-.10, .385, .006)], .006, BLACK, 7)


# lights ------------------------------------------------------------------------------------------------------------------
def _stand(m, h, R=.325):
    """Light stand with three folding legs, collars with knobs and a sand bag."""
    for i in range(3):
        a = math.radians(90 + i * 120); d = Vector((math.cos(a), math.sin(a), 0)); m.tube([d * .022 + Vector((0, 0, .44)), d * R + Vector((0, 0, .020))], .0095, 'metal', '#3a3f4f', 9); m.bar(d * .020 + Vector((0, 0, .15)), d * R * .54 + Vector((0, 0, .215)), .0065, 'metal', '#8d94a4', 7); m.ball(.0150, d.x * (R - .002), d.y * (R - .002), .0150, 'rubber', '#15171d', 12)
    for r, a, b in ((.0175, .10, .86), (.0140, .86, 1.46), (.0105, 1.46, h)):
        m.cyl(r, b - a, 0, 0, a, mat='metal', c='#3a3f4f' if r > .017 else STEEL, n=16, b=.001)
    for z, r in ((.13, .027), (.43, .027), (.84, .024), (1.44, .020)):
        m.cyl(r, .040, 0, 0, z, mat='dark', c=BLACK, n=16, b=.005)
        if z > .8:
            m.cyl(.0055, .022, r - .004, 0, z + .020, 'x', 'chrome', CHROME, .001, 8); m.box(.014, .010, .044, r + .020, 0, z - .002, 'satin', CORAL, .004, 1)
    # sand bag over a leg
    m.ball(.062, .060, .100, .135, 'fabric', '#c9553f', 16, 8, (.75, 1.1, 1.15)); m.ball(.062, -.060, .100, .135, 'fabric', '#c9553f', 16, 8, (.75, 1.1, 1.15)); m.box(.12, .050, .012, 0, .100, .205, 'fabric', '#2a2e3b', .004)


def make_tvlight_1(m):
    h = 2.02; m.look.glow = '#fff0d6'; m.look.glow_k = 2.6; _stand(m, h)
    m.box(.030, .060, .07, 0, 0, h - .02, 'dark', BLACK, .006, 1); m.knob(.015, 0, h + .015, 'x', .014, .030, BLACK, CORAL, 12)
    with m.at(0, 0, h + .045, rx=24):
        # lamp housing, cone of black cloth, front with a grid and diffuser
        m.lathe([(0, -.155), (.052, -.155), (.060, -.145), (.062, .03, 1), (.072, .036), (.072, .055)], 0, 0, .030, '-y', 'dark', '#2a2e3b', 28); m.vents(.07, .05, 0, .157, .030, 6, 'y'); m.led(.030, .1555, -.008, 'y', .004, 'green'); m.knob(-.03, .1555, -.008, 'y', .009, .012, BLACK, AMBER, 12); a, b = .068, .315; y0, y1 = -.05, -.290; c = .030
        A = [(-a, c - a), (a, c - a), (a, c + a), (-a, c + a)]; B = [(-b, c - b), (b, c - b), (b, c + b), (-b, c + b)]
        for i in range(4):
            j = (i + 1) % 4
            for off, flip, cc in ((0, False, '#191b24'), (.035, True, '#dfe2e8')):
                def f(u, v, i=i, j=j, off=off):
                    p = Vector((A[i][0] + (A[j][0] - A[i][0]) * u, 0, A[i][1] + (A[j][1] - A[i][1]) * u)); q = Vector((B[i][0] + (B[j][0] - B[i][0]) * u, 0, B[i][1] + (B[j][1] - B[i][1]) * u)); k = v ** .85; r = p.lerp(q, k); s = 1 - .035 * math.sin(u * math.pi) * math.sin(v * math.pi) * 2 - off; return (r.x * s, y0 + (y1 - y0) * v, c + (r.z - c) * s)
                m.surf(f, 6, 5, 'fabric', cc, (2, 1), flip=flip)
            m.bar((A[i][0], y0, A[i][1]), (B[i][0], y1, B[i][1]), .0045, 'metal', '#8d94a4', 6)
        m.quad(.612, .612, 0, y1 + .012, c, '-y', 'Glow')
        for i in range(4):
            q = B[i]; r = B[(i + 1) % 4]; m.tube([(q[0], y1, q[1]), (r[0], y1, r[1])], .0085, 'fabric', '#191b24', 7)
        for i in range(1, 6):
            p = -b + i * b / 3; m.box(.0025, .022, .625, p, y1 - .003, c - .3125, 'dark', '#0c0d12', 0); m.box(.625, .022, .0025, 0, y1 - .003, c + p, 'dark', '#0c0d12', 0)
    m.cable([(0, .155, h + .11), (.02, .19, h + .02), (.02, .06, h - .20), (-.016, .018, 1.7), (.020, .016, 1.2), (-.020, .020, .75), (.0, .03, .46), (.02, .15, .22), (.035, .21, .08), (.055, .25, .022), (.085, .275, .010), (.13, .29, .008)], .0045); 
    for z in (1.62, 1.10, .62):
        m.ring(.022, .0032, 0, .006, z, mat='fabric', c=TEAL, n=14, m=5)


def make_tvlight_2(m):
    h = 2.00; m.look.glow = '#e8f2ff'; m.look.glow_k = 2.4; _stand(m, h)
    # yoke, panel with cooling fins, four flaps
    m.cyl(.020, .035, 0, 0, h - .01, mat='dark', c=BLACK, n=16); y = -.06; zc = h + .245; W, H = .47, .30
    m.tube([(-W / 2 - .030, y + .03, zc), (-W / 2 - .030, y + .10, h + .055), (-W / 2 - .010, y + .105, h + .034), (0, y + .09, h + .030), (W / 2 + .010, y + .105, h + .034), (W / 2 + .030, y + .10, h + .055), (W / 2 + .030, y + .03, zc)], .0095, 'metal', '#8d94a4', 9, 0)
    for q in (-1, 1):
        m.knob(q * (W / 2 + .022), y + .02, zc, 'x' if q > 0 else '-x', .020, .030, BLACK, CORAL, 16)
    with m.at(0, y + .02, zc, rx=24):
        m.box(W, .046, H, 0, 0, -H / 2, 'dark', '#22252f', .010, 2); f = -.0235; m.box(W - .03, .003, H - .03, 0, f - .0005, -H / 2 + .015, 'dark', '#0c0d12', .001); m.quad(W - .045, H - .045, 0, f - .0028, 0, '-y', 'Glow')
        for i in range(1, 12):
            m.box(.0016, .0028, H - .045, -W / 2 + .0225 + i * (W - .045) / 12, f - .0035, -H / 2 + .0225, 'paper', '#b9c2d4', 0, skip='y')
        for i in range(1, 7):
            m.box(W - .045, .0028, .0016, 0, f - .0035, -H / 2 + .0225 + i * (H - .045) / 7, 'paper', '#b9c2d4', 0, skip='y')
        for i in range(15):
            m.box(.004, .034, H * .80, -W * .42 + i * W * .06, .038, -H * .40, 'metal', '#5b6170', .001)
        m.box(.15, .040, .10, 0, .052, -H / 2 + .01, 'dark', BLACK, .006, 1); m.quad(.055, .026, -.03, .0726, -H / 2 + .065, 'y', 'Led', c='#ffffff')
        for i in range(2):
            m.knob(.020 + i * .030, .0725, -H / 2 + .060, 'y', .009, .012, '#2a2e3b', (TEAL, AMBER)[i], 14, 40 - i * 90)
        # barn doors: top and bottom wide, the sides with slanted corners
        D = .17
        for sg, ang in ((1, 52), (-1, -52)):
            with m.at(0, f - .002, sg * H / 2, rx=-ang if sg > 0 else -ang):
                P = [(-W / 2, 0), (W / 2, 0), (W / 2 + .03, D * .96), (-W / 2 - .03, D * .96)]; m.prism([(x, -v) for x, v in P], .0035, 0, 0, -.0018, 'dark', '#15171f', .001)
            m.cyl(.006, W - .02, -W / 2 + .01, f - .002, sg * H / 2, 'x', 'dark', BLACK, 0, 8)
        for sg in (-1, 1):
            with m.at(sg * W / 2, f - .002, 0, rz=sg * 58):
                P = [(0, -H / 2), (0, H / 2), (-D * .8, H / 2 - .045), (-D * .8, -H / 2 + .045)]; m.prism(P, .0035, -.0018, 0, 0, 'dark', '#15171f', .001, 'x')
            m.cyl(.006, H - .02, sg * W / 2, f - .002, -H / 2 + .01, 'z', 'dark', BLACK, 0, 8)
    m.cable([(.05, .02, h + .12), (.07, .06, h), (.03, .04, h - .25), (-.016, .018, 1.7), (.020, .016, 1.2), (-.020, .020, .75), (.0, .03, .46), (.02, .15, .22), (.035, .21, .08), (.055, .25, .022), (.085, .275, .010), (.13, .29, .008)], .0045)
    for z in (1.62, 1.10, .62):
        m.ring(.022, .0032, 0, .006, z, mat='fabric', c=VIOLET, n=14, m=5)


# backdrops ---------------------------------------------------------------------------------------------------------------
def skyline(c, x, y, w, h):
    """The region at dusk in flat layers: sea and dunes, chimneys with steam, the canal with a ship, old roofs and a mast."""
    import numpy as np
    X = lambda a: x + a * w; Y = lambda b: y + b * h; r = random.Random(12); stops = ((0, '#1b2a5e'), (.38, '#4a4f9a'), (.62, '#c76f8f'), (.78, '#f6a86a'), (1, '#ffd79a'))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        c.grad(X(0), Y(a * .74), w, (b - a) * .74 * h + 2, ca, cb)
    c.circ(X(.30), Y(.60), h * .085, '#ffe9b8', .35); c.circ(X(.30), Y(.60), h * .060, '#fff4d2')
    for i in range(16):
        a, b, l = r.random(), .10 + r.random() * .36, .05 + r.random() * .11; c.rect(X(a), Y(b), w * l, h * .010, '#f9c9b0', h * .005, .30); c.rect(X(a + .02), Y(b + .014), w * l * .6, h * .007, '#ffe0c0', h * .004, .25)
    for i in range(44):
        c.circ(X(r.random()), Y(r.random() * .22), 1.2 + r.random(), '#ffffff', .75)

    def hill(base, amp, f, ph, col, al=1.0):
        n = 96
        for i in range(n):
            t = i / n; b = base - amp * (.55 * math.sin(t * f + ph) + .3 * math.sin(t * f * 2.3 + ph * 2) + .15 * math.sin(t * f * 5.1)); c.rect(X(t) - 1, Y(b), w / n + 2, h * (.80 - b), col, 0, al)
    hill(.665, .030, 9, .4, '#7a5a92')
    # steelworks on the left: halls, blast furnace, chimneys with steam
    q = '#3d2f63'
    for a, b, l in ((.02, .60, .10), (.12, .63, .08), (.19, .585, .05)):
        c.rect(X(a), Y(b), w * l, h * (.74 - b), q)
    for i in range(7):
        c.line(X(.02 + i * .0143), Y(.60), X(.034 + i * .0143), Y(.585), h * .006, q)
    for a, t, k in ((.045, .36, .010), (.085, .42, .009), (.135, .33, .011), (.205, .44, .008)):
        c.rect(X(a), Y(t), w * k, h * (.74 - t), q); c.rect(X(a) - 1, Y(t + .02), w * k + 2, h * .016, CORAL, 0, .9); c.circ(X(a + k / 2), Y(t - .004), h * .005, '#ff8a80')
        for j in range(7):
            c.circ(X(a + .008 + j * .017), Y(t - .018 - j * .014), h * (.014 + j * .0052), '#f3d6d8', .30)
    c.rect(X(.162), Y(.50), w * .026, h * .24, q); c.line(X(.15), Y(.66), X(.175), Y(.50), h * .010, q); c.circ(X(.175), Y(.50), h * .022, q)
    # wind turbines
    for a, t, k in ((.255, .47, 1), (.285, .51, .8), (.96, .49, .9)):
        c.line(X(a), Y(.74), X(a), Y(t), h * .006 * k, '#f2e4ee'); 
        for g in (20, 140, 260):
            t_ = math.radians(g + a * 300); c.line(X(a), Y(t), X(a) + math.sin(t_) * h * .085 * k, Y(t) - math.cos(t_) * h * .085 * k, h * .007 * k, '#f2e4ee')
    hill(.715, .020, 14, 2.2, '#4a3b70')
    # old town on the right: stepped gables, church, lit windows
    a = .60; i = 0
    while a < .94:
        l = (.030, .024, .036, .027, .033)[i % 5]; t = .60 + .035 * ((i * 7) % 4) / 3; col = ('#33264f', '#3a2b58', '#2d2248')[i % 3]; c.rect(X(a), Y(t), w * l + 1, h * (.78 - t), col)
        if i % 3 == 0:
            for s_ in range(3):
                c.rect(X(a + l * (.14 + s_ * .13)), Y(t - .016 * (s_ + 1)), w * l * (.72 - s_ * .26), h * .018, col)
        else:
            for s_ in range(14):
                c.rect(X(a + l * s_ / 28), Y(t - .0032 * s_), w * l * (1 - s_ / 14), h * .0045, col)
        for j in range(2):
            for k in range(3):
                if r.random() > .35:
                    c.rect(X(a + l * (.22 + j * .36)), Y(t + .022 + k * .036), w * l * .18, h * .018, '#ffd27a')
        a += l; i += 1
    c.rect(X(.755), Y(.43), w * .020, h * .30, '#2d2248')
    for s_ in range(20):
        c.rect(X(.755 + .0005 * s_), Y(.43 - .0058 * (s_ + 1)), w * (.020 - .001 * s_), h * .007, '#2d2248')
    c.circ(X(.765), Y(.47), h * .010, '#ffe9b8')
    # transmitting mast in the middle with waves
    mx = .485; c.line(X(mx - .020), Y(.76), X(mx), Y(.14), h * .007, '#241b3e'); c.line(X(mx + .020), Y(.76), X(mx), Y(.14), h * .007, '#241b3e'); c.line(X(mx), Y(.14), X(mx), Y(.075), h * .006, '#241b3e')
    for j in range(13):
        k0, k1 = j / 13, (j + 1) / 13; A = lambda k, s_: (X(mx + s_ * .020 * k), Y(.14 + .62 * k)); c.line(*A(k0, -1), *A(k1, 1), h * .0035, '#241b3e'); c.line(*A(k0, 1), *A(k1, -1), h * .0035, '#241b3e'); c.line(*A(k1, -1), *A(k1, 1), h * .0035, '#241b3e')
    c.circ(X(mx), Y(.070), h * .014, CORAL)
    for j, rr in enumerate((.055, .095, .135)):
        for g in (45, 225):
            c.ring(X(mx), Y(.070), h * rr, h * .009, TEAL, .9 - j * .22, g, g + 90)
    # canal with reflections, a ship and a lock light; reeds in front
    c.grad(X(0), Y(.755), w, h * .245, '#e8946a', '#2a2a5c')
    for i in range(150):
        b = .765 + r.random() * .22; c.rect(X(r.random()), Y(b), w * (.01 + r.random() * .05), h * .0035, ('#ffd9a0', '#8a5a8f', '#4a4f9a')[i % 3], 1, .45)
    for i in range(14):
        c.rect(X(.28 + r.random() * .04), Y(.77 + i * .016), w * (.018 + r.random() * .02), h * .006, '#fff0c8', 2, .7)
    c.rect(X(.345), Y(.800), w * .20, h * .040, '#1f1836', h * .012); c.rect(X(.345), Y(.800), w * .20, h * .008, CORAL); c.rect(X(.360), Y(.755), w * .030, h * .05, '#f4eef2'); c.rect(X(.365), Y(.765), w * .020, h * .012, '#ffd27a')
    for i in range(5):
        c.rect(X(.400 + i * .026), Y(.772), w * .023, h * .030, (TEAL, AMBER, VIOLET, '#e2725b', BLUE)[i])
    hill2 = [(0, .93), (.10, .90), (.22, .94), (.34, .975), (.50, 1.0)]
    for i in range(48):
        t = i / 96; b = .90 + .10 * (t / .5) ** 1.5 - .012 * math.sin(t * 30); c.rect(X(t) - 1, Y(b), w / 96 + 2, h * (1 - b) + 1, '#1a1533')
        for k in range(3):
            g = X(t + r.random() * .01); c.line(g, Y(b + .01), g + (r.random() - .5) * w * .008, Y(b - .03 - r.random() * .035), 1.8, '#1a1533')


def make_tvwall_1(m):
    c = tex.Canvas(1536, 1024, '#1b2a5e'); skyline(c, 0, 0, 1536, 1024); W, H = 3.60, 2.40
    # stretched print in an aluminium frame, rubber edge, seams where the cloth is joined
    m.quad(W - .050, H - .050, 0, -.0235, H / 2, '-y', 'art'); m.quad(W - .05, H - .05, 0, .016, H / 2, 'y', 'matte', c='#dfe2e8')
    for z in (0, H - .034):
        m.box(W, .050, .034, 0, 0, z, 'metal', STEEL, .005, 1)
    for x in (-W / 2 + .017, W / 2 - .017):
        m.box(.034, .050, H - .060, x, 0, .030, 'metal', STEEL, .005, 1)
    for x in (-1.2, 0, 1.2):
        m.box(.040, .024, H - .07, x, .030, .035, 'metal', '#8d94a4', .003)
    for z in (.80, 1.60):
        m.box(W - .07, .024, .040, 0, .030, z, 'metal', '#8d94a4', .003)
    for x in (-W / 2 + .017, W / 2 - .017):
        for z in (.017, H - .017):
            m.cyl(.010, .003, x, -.025, z, '-y', 'dark', '#3a3f4f', .001, 12)
    # braces with feet and weights behind it
    for x in (-1.2, 1.2):
        m.box(.050, .30, .024, x, .020, 0, 'metal', '#8d94a4', .004); m.bar((x, .155, .02), (x, .040, 1.30), .014, 'metal', '#8d94a4', 10)
        for i in range(3):
            m.box(.20, .10, .030, x, .105, .024 + i * .032, 'dark', '#2a2e3b', .006, 1)
    for i in range(13):
        m.cyl(.006, .004, -1.74 + i * .29, .0165, H - .05, 'y', 'satin', CORAL, .001, 8)
    m.look.art = tex.save('tvwall_1', c.a, 92)


def make_tvwall_2(m):
    import numpy as np
    s = tex.Canvas(1536, 1024, '#0a1230'); W, H = 3.60, 2.40; v, u = np.mgrid[0:1024, 0:1536].astype(np.float32); u /= 1536; v /= 1024; t = np.clip(u * .7 + v * .4, 0, 1)[:, :, None]; s.a = tex.rgb('#102a5c') * (1 - t) + tex.rgb('#4a2470') * t
    for i in range(9):
        s.line(-200 + i * 230, 1100, 260 + i * 230, -80, 60, '#ffffff', .035)
    for k, (r, al) in enumerate(((560, .10), (440, .14), (320, .18), (200, .24))):
        s.ring(1120, 420, r, 26, TEAL, al)
    for j in range(5):
        P = [(i * 24, 800 - j * 34 + 46 * math.sin(i * .11 + j * .8) * math.sin(i / 64 * math.pi)) for i in range(65)]
        for a, b in zip(P, P[1:]):
            s.line(*a, *b, 7 - j, (TEAL, BLUE, VIOLET, PINK, AMBER)[j], .9 - j * .1)
    s.rect(110, 210, 560, 300, '#0a1230', 26, .55); s.rect(110, 210, 18, 300, CORAL, 8); s.label(170, 256, 420, 52, '#f4f5fb', .95, 3); s.label(170, 338, 320, 30, '#c9d2ea', .9, 4); s.label(170, 392, 380, 30, '#c9d2ea', .9, 8); s.rect(170, 452, 150, 26, TEAL, 12)
    # 6 x 4 cabinets: thin seams, one picture
    m.box(W, .070, H, 0, .012, 0, 'dark', '#101218', .004); m.quad(W - .012, H - .012, 0, -.0240, H / 2, '-y', 'Screen')
    for i in range(1, 6):
        m.box(.0022, .0014, H - .012, -W / 2 + i * .6, -.0242, .006, 'dark', '#05060a', 0, skip='y')
    for j in range(1, 4):
        m.box(W - .012, .0014, .0022, 0, -.0242, j * .6 - .0011, 'dark', '#05060a', 0, skip='y')
    # back: cabinets with handles, power boxes, lights and daisy chained cables
    for i in range(6):
        for j in range(4):
            x, z = -W / 2 + .3 + i * .6, j * .6 + .3; m.box(.585, .016, .585, x, .054, z - .2925, 'metal', '#3a3f4f', .004); m.box(.24, .030, .17, x, .074, z - .06, 'dark', '#22252f', .006, 1); m.led(x - .09, .0895, z + .085, 'y', .005, 'green'); m.led(x - .07, .0895, z + .085, 'y', .005, 'blue')
            for q in (-1, 1):
                m.tube([(x + q * .225, .06, z - .06), (x + q * .225, .092, z - .05), (x + q * .225, .092, z + .05), (x + q * .225, .06, z + .06)], .006, 'chrome', '#8d94a4', 6)
            if i < 5:
                m.cable([(x + .10, .088, z - .02), (x + .20, .105, z - .09), (x + .40, .105, z - .09), (x + .50, .088, z - .02)], .0042, (BLUE, BLACK)[j % 2], 5, 3)
    for x in (-1.5, -.5, .5, 1.5):
        m.box(.050, .050, H - .06, x, .120, .03, 'metal', '#8d94a4', .004); m.box(.07, .30, .030, x, .010, 0, 'metal', '#8d94a4', .004); m.box(.16, .09, .10, x, .125, .030, 'dark', '#2a2e3b', .008, 1)
    m.look.screen = tex.save('tvwall_2_screen', s.a, 92)


def make_tvmic(m):
    m.lathe([(0, 0), (.046, 0), (.049, .003, 1), (.047, .012), (.030, .018), (.010, .022), (.009, .030)], mat='dark', c='#1c1f29', n=30); m.ring(.0485, .0012, z=.005, mat='chrome', c=CHROME, n=30, m=5); m.box(.022, .010, .006, 0, -.030, .0150, 'OnAir', b=.0015); m.ring(.0098, .0016, z=.030, mat='satin', c=TEAL, n=14, m=5)
    P = [(0, 0, .025), (0, .004, .09), (0, -.002, .145), (0, -.030, .190), (0, -.052, .208)]; m.tube(P, .0042, 'dark', '#2a2e3b', 9, 5)
    for i in range(16):
        k = i / 15; a = Vector(P[0]).lerp(Vector((0, .0035, .135)), k); m.ring(.0044, .0011, 0, a.y * (1 - (k - .5) ** 2), a.z, mat='chrome', c='#5b6170', n=9, m=4)
    with m.at(0, -.050, .206, rx=-38):
        m.lathe([(.0052, 0), (.0075, .004), (.0078, .020, 1), (.0068, .022)], mat='dark', c='#1c1f29', n=16, axis='-y'); m.lathe([(.010, .016), (.0145, .022), (.0150, .042), (.011, .055), (.004, .060), (0, .060)], mat='rubber', c='#262932', n=20, axis='-y', sharp=70); m.ring(.0098, .0018, 0, -.017, 0, '-y', 'OnAir', n=18, m=6)
    m.cable([(0, .046, .006), (.004, .070, .0035), (.020, .082, .0030)], .0028)


# studio furniture ----------------------------------------------------------------------------------------------------------
def make_directorchair(m):
    """Folding chair of beech and canvas, looking along -Y."""
    w = .285; sh = .47; c = '#7d66c4'
    for s in (-1, 1):
        x = s * w
        m.box(.032, .46, .028, x, .0, .0, 'birch', '#e2c08a', .005, 1)
        m.box(.030, .46, .028, x, 0, sh - .030, 'birch', '#e2c08a', .005, 1); m.box(.028, .032, .22, x, -.185, sh - .01, 'birch', '#e2c08a', .005, 1); m.box(.028, .032, .47, x, .185, sh - .01, 'birch', '#e2c08a', .005, 1); m.box(.052, .47, .022, x, -.010, sh + .195, 'birch', '#e2c08a', .008, 2)
        for y in (-.205, .205):
            m.box(.05, .03, .006, x, y, 0, 'rubber', '#15171d', .002, skip='-z')
    for y in (-.155, .155):
        for s in (-1, 1):
            yy = y + s * .014; m.tube([(-s * (w - .010), yy, .026), (s * (w - .010), yy, sh - .016)], .0135, 'birch', '#e2c08a', 4, caps=True)
        m.cyl(.008, .050, 0, y - .025, sh / 2 + .004, 'y', 'chrome', '#d9b46a', .002, 12, bottom=True)
        for s in (-1, 1):
            m.cyl(.008, .004, s * (w - .012), y - .034, .040, '-y', 'chrome', '#d9b46a', .001, 10)
    m.bar((-w * .55, -.17, .145), (w * .55, -.17, .145), .010, 'birch', '#e2c08a', 8)

    def cloth(y0, y1, sag, flip):
        o = -.0035 if flip else 0; return lambda u, v: ((u * 2 - 1) * w, y0 + (y1 - y0) * v, sh + .002 - sag * (1 - (u * 2 - 1) ** 2) + o)
    m.surf(cloth(-.225, .215, .030, False), 12, 8, 'fabric', c, (3, 2)); m.surf(cloth(-.225, .215, .030, True), 12, 8, 'fabric', c, (3, 2), flip=True); m.tube([((u / 12 * 2 - 1) * w, -.225, sh - .030 * (1 - (u / 12 * 2 - 1) ** 2)) for u in range(13)], .004, 'fabric', '#5b4a9a', 6)
    for s in (-1, 1):
        m.tube([(s * w, -.225, sh), (s * w, .215, sh)], .009, 'fabric', c, 8)
        m.tube([(s * w, .185, sh + .29), (s * w, .185, sh + .445)], .021, 'fabric', c, 12); m.ball(.0150, s * w, .185, sh + .462, 'birch', '#e2c08a', 12)
    for fl, o in ((False, 0), (True, .004)):
        m.surf(lambda u, v, o=o: ((u * 2 - 1) * w, .170 + o + .034 * (1 - (u * 2 - 1) ** 2), sh + .29 + v * .155), 14, 4, 'fabric', c, (3, 1), flip=fl)
    # stitched star on the back, side pocket with a script
    with m.at(0, .2085, sh + .368):
        m.prism([(math.sin(i * math.pi / 5) * (.045 if i % 2 == 0 else .019), math.cos(i * math.pi / 5) * (.045 if i % 2 == 0 else .019)) for i in range(10)], .0025, 0, 0, 0, 'fabric', '#f4f0e6', 0, 'y', bottom=False)
    m.box(.012, .24, .19, w + .022, .01, sh - .03, 'fabric', '#5b4a9a', .004); m.box(.004, .20, .25, w + .020, .01, sh - .02, 'paper', '#fbfaf5', .0005); m.place('place_seat1', 0, .02, 0)


def _flightcase(m, W, D, H, c='#1f2330', wheels=False, seam=.68, label=TEAL, latches=2):
    """Flight case standing on z = 0: laminate panels, aluminium edges, ball corners, butterfly latches, handles."""
    z0 = .115 if wheels else 0
    if wheels:
        for x in (-W / 2 + .07, W / 2 - .07):
            for y in (-D / 2 + .07, D / 2 - .07):
                m.cyl(.045, .030, x - .015, y, .045, 'x', 'rubber', '#15171d', .006, 20, bottom=True); m.cyl(.020, .034, x - .017, y, .045, 'x', 'satin', '#2f6fc4', .002, 14, bottom=True); m.box(.085, .095, .010, x, y, .105, 'metal', STEEL, .002)
                for q in (-.022, .022):
                    m.box(.005, .055, .065, x + q, y, .043, 'metal', STEEL, .001)
    with m.at(0, 0, z0):
        m.box(W - .010, D - .010, H - .010, 0, 0, .005, 'dark', c, .003); e = .024
        for x in (-1, 1):
            for y in (-1, 1):
                m.box(e, e, H - .02, x * (W / 2 - e / 2), y * (D / 2 - e / 2), .010, 'metal', STEEL, .004, 1)
                for z in (.020, H - .020):
                    m.ball(.0295, x * (W / 2 - .0285), y * (D / 2 - .0285), min(max(z, .0295), H - .0295), 'chrome', CHROME, 12, 6)
            for z in (0, H - e):
                m.box(e, D - .04, e, x * (W / 2 - e / 2), 0, z, 'metal', STEEL, .004, 1)
        for y in (-1, 1):
            for z in (0, H - e):
                m.box(W - .04, e, e, 0, y * (D / 2 - e / 2), z, 'metal', STEEL, .004, 1)
        s = H * seam
        for y in (-1, 1):
            m.box(W - .05, .004, .034, 0, y * (D / 2 - .003), s - .017, 'metal', STEEL, .001); m.box(W - .05, .0015, .003, 0, y * (D / 2 - .0006), s - .0015, 'dark', '#05060a', 0)
        for x in (-1, 1):
            m.box(.004, D - .05, .034, x * (W / 2 - .003), 0, s - .017, 'metal', STEEL, .001); m.box(.0015, D - .05, .003, x * (W / 2 - .0006), 0, s - .0015, 'dark', '#05060a', 0)
        for i in range(latches):
            x = (i - (latches - 1) / 2) * W * .58
            with m.face(x, -D / 2 + .004, s, '-y'):
                m.box(.110, .100, .002, 0, 0, 0, 'metal', '#aab0bc', .001); m.box(.060, .066, .003, 0, 0, .0015, 'dark', '#3a3f4f', .002); m.lathe([(.022, 0), (.022, .004, 1), (.018, .006), (0, .006)], 0, 0, .0015, 'z', 'chrome', CHROME, 18); m.box(.040, .007, .005, 0, 0, .0050, 'chrome', '#e0e3ea', .002, rot=(0, 0, 20 - i * 35))
                for a, b in ((-.046, -.041), (.046, -.041), (-.046, .041), (.046, .041)):
                    m.cyl(.0042, .002, a, b, .002, 'z', 'chrome', '#e0e3ea', .0006, 8)
        for q in (-1, 1):
            with m.face(q * (W / 2 - .004), 0, H * .38, 'x' if q > 0 else '-x'):
                m.box(.160, .100, .002, 0, 0, 0, 'metal', '#aab0bc', .001); m.box(.125, .066, .002, 0, 0, .0012, 'dark', '#15171f', .001); m.tube([(-.048, .018, .002), (-.048, .018, .0035), (.048, .018, .0035), (.048, .018, .002)], .0026, 'chrome', CHROME, 6); m.box(.080, .018, .004, 0, .006, .0012, 'rubber', '#15171d', .002)
        # label of tape with dashes
        m.box(.17, .001, .060, -W * .20, -D / 2 + .0045, H * .20, 'paper', '#fbfaf5', 0); m.box(.014, .0015, .060, -W * .20 - .078, -D / 2 + .0045, H * .20, 'satin', label, 0)
        for i, w in enumerate((.10, .075)):
            m.quad(w, .009, -W * .20 + .005 - (.10 - w) / 2, -D / 2 + .0036, H * .20 + .040 - i * .019, '-y', 'satin', c='#2b3350')
    return z0 + H


def make_flightcases(m):
    z = _flightcase(m, .94, .66, .50, wheels=True, label=VIOLET)
    with m.at(-.03, .02, z, rz=3):
        h = _flightcase(m, .78, .54, .32, '#2f4a8a', seam=.62, label=AMBER)
    with m.at(-.16, .03, z + h, rz=-6):
        k = _flightcase(m, .44, .36, .22, '#1f2330', seam=.55, label=CORAL, latches=1)
       
    # cables and a roll of tape on the steps
    with m.at(.20, .02, z + h):
        m.coil(0, 0, 0, .080, .0060, 5, '#e3b43a'); m.lathe([(.034, 0), (.052, 0), (.052, .046, 1), (.034, .046), (.034, 0)], .10, -.155, 0, mat='satin', c='#dfe2e8', n=24)
    m.look.art = None


def _bag(m, x, y, z, w=.38, d=.24, h=.24, c='#2b3350', rz=0):
    """Soft camera bag with pockets, zips and a shoulder strap."""
    with m.at(x, y, z, rz=rz):
        m.box(w, d, h, 0, 0, 0, 'fabric', c, .045, 2, puff=.012, div=3); m.box(w * .62, .050, h * .58, 0, -d / 2 - .012, h * .08, 'fabric', c, .020, 2); m.tube([(-w / 2 + .03, -d / 2 - .002, h * .82), (-w / 2 + .05, d / 2 - .01, h * .84), (w / 2 - .05, d / 2 - .01, h * .84), (w / 2 - .03, -d / 2 - .002, h * .82), (-w / 2 + .03, -d / 2 - .002, h * .82)], .004, 'rubber', '#15171d', 5); m.tube([(-w * .26, -d / 2 - .039, h * .58), (w * .26, -d / 2 - .039, h * .58)], .0035, 'satin', VIOLET, 5)
        m.tube([(-w * .42, 0, h - .01), (-w * .32, -.02, h + .055), (0, -.04, h + .050), (w * .32, -.02, h + .060), (w * .42, 0, h - .01)], .011, 'fabric', '#15171d', 7, 4, flat=2.0); m.box(.07, .006, .035, 0, -d / 2 - .038, h * .28, 'satin', AMBER, .003)


def _smallcam(m, x, y, z, rz, uv, c='#2a2e3b'):
    with m.at(x, y, z, rz=rz):
        _body(m, 0, c, .26, .105, .145); _lens(m, -.142, .078, .040, .13); _finder(m, .075, .055, .185, uv, .55)


def make_camkit(m):
    a, b, _ = _cam_screen(m); W, D = 1.88, .56; yb = .16; zs = (.10, .74, 1.34); H = 1.86; fr = '#3a3f4f'
    for x in (-W / 2 + .02, 0, W / 2 - .02):
        for y in (yb - D / 2 + .02, yb + D / 2 - .02):
            m.box(.040, .040, H - .012, x, y, .012, 'dark', fr, .005, 1); m.cyl(.026, .014, x, y, 0, mat='rubber', c='#15171d', n=12, bottom=True)
            for i in range(18):
                if y < yb:
                    m.cyl(.0055, .001, x, y - .020, .14 + i * .095, '-y', 'dark', '#05060a', 0, 6)
    for z in zs + (H - .03,):
        m.box(W - .02, D - .01, .024, 0, yb, z - .024, 'birch', '#ffffff', .003); m.box(W, .014, .038, 0, yb - D / 2 + .004, z - .032, 'metal', '#9aa0ac', .003); m.box(W, .014, .038, 0, yb + D / 2 - .004, z - .032, 'metal', '#9aa0ac', .003)
    m.box(W - .06, .008, H - .22, 0, yb + D / 2 - .014, .12, 'dark', '#2f3a5c', .002)
    f = yb - .03
    # middle shelf: cameras; top of the shelf: charger and lights
    for x, rz, cc in ((-.70, 20, '#2a2e3b'), (-.27, 14, '#2a2e3b'), (.27, 24, '#dfe3ea')):
        _smallcam(m, x, f + .03, zs[1], rz, a if x < 0 else b, cc)
    for i in range(3):
        m.lathe([(.040, 0), (.043, .004), (.043, .090, 1), (.040, .094), (0, .094)], .62 + (i % 2) * .11, f - .08 + i * .10, zs[1], mat='dark', c='#1c1f29', n=22); m.ring(.0432, .002, .62 + (i % 2) * .11, f - .08 + i * .10, zs[1] + .070, mat='satin', c=(CORAL, TEAL, AMBER)[i], n=22, m=5)
    # charger with eight batteries and lights
    with m.at(-.47, f, zs[2]):
        m.box(.74, .26, .050, 0, 0, 0, 'dark', '#1b1e28', .008, 1)
        for i in range(6):
            x = -.30 + i * .12; m.box(.100, .17, .006, x, .02, .048, 'dark', '#0c0d12', .002)
            if i != 4:
                m.box(.088, .062, .135, x, .03, .052, 'dark', '#2a2e3b', .010, 1); m.box(.060, .002, .040, x, -.0015, .115, 'satin', (TEAL, TEAL, VIOLET, TEAL, TEAL, AMBER)[i], .001)
                for k in range(4):
                    m.led(x - .024 + k * .016, -.0015, .090, '-y', .005, 'green' if k < (4, 4, 3, 4, 0, 2)[i] else 'off', True)
            m.led(x, -.131, .026, '-y', .008, ('green', 'green', 'amber', 'green', 'off', 'red')[i])
        m.cable([(.37, .06, .03), (.42, .10, .02), (.44, .18, .01)], .004)
    _smallcam(m, .17, f + .02, zs[2], -16, b, '#2a2e3b'); _bag(m, .64, f, zs[2], .42, .30, .24, '#7a3f58', -6)
    # below: bags, folded tripods lying and standing, a box with cables
    _bag(m, -.68, f, zs[0], .40, .30, .28, '#2b3a66', 5); _bag(m, -.26, f - .01, zs[0], .34, .28, .25, '#3f6a5a', -4); m.box(.40, .34, .20, .24, f, zs[0], 'plastic', '#7d66c4', .012, 1); m.box(.36, .30, .010, .24, f, zs[0] + .193, 'dark', '#1b1e28', .002); m.coil(.18, f - .04, zs[0] + .20, .070, .006, 4, '#e3b43a'); m.coil(.32, f + .05, zs[0] + .20, .065, .005, 4, BLUE)
    for i in range(3):
        # folded tripods lying on top of each other
        zz = zs[0] + .055 + i * .115
        for k in range(3):
            t = math.radians(90 + k * 120); m.bar((.52, f + math.cos(t) * .026, zz + math.sin(t) * .026), (.90, f + math.cos(t) * .026, zz + math.sin(t) * .026), .0125, 'metal', ('#3a3f4f', STEEL, '#3a3f4f')[i], 8)
        m.cyl(.045, .05, .50, f, zz, 'x', 'dark', BLACK, .006, 20, bottom=True); m.box(.03, .10, .022, .70, f, zz + .034, 'fabric', (CORAL, TEAL, AMBER)[i], .006)
    # on the very top: two cases and a row of wireless boxes
    with m.at(-.50, yb + .01, H - .030, rz=2):
        _flightcase(m, .56, .40, .20, '#1f2330', label=TEAL, seam=.6)
    with m.at(.34, yb, H - .030, rz=-5):
        _flightcase(m, .46, .36, .17, '#4a3f78', label=AMBER, seam=.6, latches=1)
    for z, cc in ((zs[1], TEAL), (zs[2], VIOLET), (zs[0], AMBER)):
        for x in (-.47, .47):
            m.box(.12, .002, .022, x, yb - D / 2 - .0035, z - .024, 'paper', '#fbfaf5', 0); m.quad(.06, .007, x + .012, yb - D / 2 - .0050, z - .013, '-y', 'satin', c='#2b3350'); m.quad(.014, .018, x - .048, yb - D / 2 - .0050, z - .013, '-y', 'satin', c=cc)


def make_makeup(m):
    T = .76; yb = .24; m.look.glow = '#ffe6bd'; m.look.glow_k = 2.0; w = '#f1ece6'
    # table with drawers on slim brass legs
    m.prism(rounded(1.84, .46, .035, 5, 0, yb), .034, 0, 0, T - .034, 'satin', w, .006); m.box(1.72, .40, .15, 0, yb, T - .184, 'satin', w, .006)
    for i in range(3):
        x = (i - 1) * .570; m.box(.540, .014, .124, x, yb - .204, T - .172, 'satin', '#e3d3cf', .005, 1); m.lathe([(.006, 0), (.006, .012), (.014, .016), (.014, .022, 1), (.010, .026), (0, .027)], x, yb - .210, T - .108, '-y', 'chrome', '#d9b46a', 16)
    for x in (-.84, .84):
        for y in (yb - .17, yb + .17):
            m.tube([(x, y, T - .18), (x * 1.025, y * 1.03, .008)], [.016, .010], 'chrome', '#d9b46a', 12); m.cyl(.0125, .010, x * 1.025, y * 1.03, 0, mat='rubber', c='#15171d', n=10, bottom=True)
    # mirror in a deep frame with bulbs all round
    zm = T + .03; MW, MH = 1.50, .86; y = yb + .17; m.box(MW, .050, MH, 0, y, zm, 'satin', '#faf7f2', .012, 2); m.quad(MW - .24, MH - .22, 0, y - .0260, zm + MH / 2, '-y', 'chrome', c='#c9dbe4')
    for a, b, x, z in ((MW - .22, .010, 0, zm + .105), (MW - .22, .010, 0, zm + MH - .115)):
        m.box(a, .012, b, x, y - .026, z, 'chrome', '#d9b46a', .002)
    for x in (-1, 1):
        m.box(.010, .012, MH - .20, x * (MW / 2 - .116), y - .026, zm + .10, 'chrome', '#d9b46a', .002)
    pts = [(-MW / 2 + .060 + i * (MW - .12) / 8, zm + MH - .056) for i in range(9)] + [(s * (MW / 2 - .060), zm + .085 + i * .165) for s in (-1, 1) for i in range(4)]
    for x, z in pts:
        m.lathe([(.024, 0), (.024, .006, 1), (.018, .012), (.014, .016)], x, y - .025, z, '-y', 'chrome', '#d9b46a', 14); m.ball(.0285, x, y - .060, z, 'Glow', n=12)
    for x in (-.5, .5):
        m.box(.05, .04, .05, x, y, T, 'chrome', '#d9b46a', .004)
    # brushes, pots, palettes, hair dryer, wig stand
    r = random.Random(3)
    for x, cc in ((-.62, '#e2a8a0'), (-.52, '#3fa79b')):
        m.lathe([(0, 0), (.034, 0), (.037, .004), (.037, .095, 1), (.034, .096), (.033, .008)], x, yb - .02, T, mat='gloss', c=cc, n=22)
        for i in range(7):
            a = i * .9; dx, dy = math.cos(a) * .020, math.sin(a) * .020; h = .16 + r.random() * .05; m.bar((x + dx * .6, yb - .02 + dy * .6, T + .01), (x + dx * 1.7, yb - .02 + dy * 1.7, T + h), .0035, 'satin', (BLACK, '#d9b46a', '#c9553f')[i % 3], 6); m.ball(.0095, x + dx * 1.78, yb - .02 + dy * 1.78, T + h + .012, 'fabric', ('#5a3a2a', '#f0d8c8', '#2a2420')[i % 3], 8, 5, (1, 1, 1.7))
    for k, (x, yy, rz) in enumerate(((-.32, yb - .08, 8), (.50, yb - .10, -10))):
        with m.at(x, yy, T, rz=rz):
            m.box(.19, .125, .012, 0, 0, 0, 'dark', BLACK, .004, 1); m.box(.19, .010, .115, 0, .062, .008, 'dark', BLACK, .003, rot=(-14, 0, 0)); m.quad(.165, .092, 0, .0545, .066, (0, -.970, .242), 'chrome', c='#c9dbe4')
            for i in range(5):
                for j in range(3):
                    m.cyl(.0135, .002, -.072 + i * .036, -.038 + j * .036, .012, mat='matte', c=('#e8c0a0', '#d99a7a', '#b8705a', '#c9553f', '#8a4a5a', '#f0d8c8', '#a8714a', '#6a4434', '#e2725b')[(i + j * 3 + k) % 9], b=.0005, n=12)
    for i in range(6):
        x = .18 + (i % 3) * .060; yy = yb + .02 + (i // 3) * .065; cc = ('#f4e4dc', '#e2a8a0', '#fbfaf5', '#3fa79b', '#f0d8c8', '#7d66c4')[i]; h = (.045, .03, .07, .05, .035, .06)[i]; m.cyl(.021, h, x, yy, T, mat='gloss', c=cc, n=18); m.cyl(.0215, .012, x, yy, T + h, mat='chrome', c='#d9b46a', n=18, b=.003)
    with m.at(.76, yb - .05, T, rz=-35):
        m.lathe([(.020, 0), (.031, .010), (.034, .060), (.032, .105, 1), (.026, .11), (.024, .15), (.021, .15), (.019, .11)], 0, .05, .045, '-y', 'satin', '#c9553f', 22, sharp=50); m.tube([(0, .01, .040), (.015, .02, .012), (.10, .05, .013)], [.015, .015, .012], 'satin', '#c9553f', 10); m.cable([(.10, .05, .013), (.14, .08, .006), (.12, .14, .005), (.05, .16, .005), (.0, .13, .005)], .003)
    with m.at(-.80, yb - .01, T):
        m.lathe([(0, 0), (.060, 0), (.062, .008, 1), (.02, .016), (.011, .03), (.011, .14)], mat='oak', c='#ffffff', n=22); m.ball(.070, 0, 0, .215, 'matte', '#f0e2d0', 18, 9, (.92, 1.05, 1.2)); m.ball(.080, 0, .012, .235, 'fabric', '#7a3f22', 20, 8, (.97, 1.05, 1.12), part=(.42, 1)); m.ball(.070, 0, .040, .190, 'fabric', '#7a3f22', 16, 8, (1, .8, 1.35))
    m.box(.30, .22, .006, 0, yb - .09, T, 'fabric', '#fbfaf5', .002); m.mug(.02, yb + .07, T, '#f4f5fb', 30)
    # stool with a round padded seat
    sy = -.235; m.lathe([(0, 0), (.20, 0), (.205, .006, 1), (.19, .014), (.05, .026), (.030, .045)], 0, sy, 0, mat='chrome', c=CHROME, n=34, sharp=50); m.cyl(.022, .38, 0, sy, .03, mat='chrome', c=CHROME, n=16); m.lathe([(0, -.075), (.15, -.073), (.19, -.060), (.205, -.030), (.195, -.004), (.15, .010), (0, .016)], 0, sy, .485, mat='leather', c='#c98a84', n=34, sharp=70); m.ring(.203, .004, 0, sy, .452, mat='leather', c='#8a5a56', n=34, m=6); m.ring(.13, .008, 0, sy, .20, mat='chrome', c='#d9b46a', n=28, m=7)
    for i in range(3):
        a = math.radians(i * 120 + 30); m.bar((0, sy, .20), (math.cos(a) * .13, sy + math.sin(a) * .13, .20), .005, 'chrome', '#d9b46a', 6)
    m.place('place_seat', 0, sy, 0, 180)


def make_handcam(m):
    """Shoulder camera; the origin is the hand grip below the lens, where the right hand holds it. The lens looks at -Y."""
    a, b, _ = _cam_screen(m); oy, oz = .16, -.055
    with m.at(.085, oy, oz):
        _body(m, 0, '#2a2e3b', .34, .115, .175); e = _lens(m, -.182, .092, .046, .175); _tally(m, 0, -.187, .158, .05)
        # matte box, shoulder pad, finder on an arm, microphone, wireless box and a cable
        for z0 in (-.056, .056):
            m.box(.160, .070, .004, 0, e - .030, .090 + z0, 'dark', BLACK, .001)
        for q in (-1, 1):
            m.box(.004, .070, .112, q * .078, e - .030, .036, 'dark', BLACK, .001)
        m.surf(lambda u, v: ((v - .5) * .11, .01 + (u - .5) * .22, -.004 - .035 * math.cos((u - .5) * math.pi) * 0 - .030 * abs(u * 2 - 1) ** 2 - .004), 10, 3, 'rubber', '#15171d'); m.surf(lambda u, v: ((v - .5) * .11, .01 + (u - .5) * .22, -.022 - .034 * abs(u * 2 - 1) ** 2), 10, 3, 'rubber', '#15171d', flip=True)
        for q in (-1, 1):
            m.surf(lambda u, v, q=q: (q * .055, .01 + (u - .5) * .22, (-.008 - .030 * abs(u * 2 - 1) ** 2) * (1 - v) + (-.022 - .034 * abs(u * 2 - 1) ** 2) * v), 10, 1, 'rubber', '#15171d', flip=q > 0)
        m.bar((.02, -.10, .235), (.125, -.115, .225), .007, 'chrome', CHROME, 8); _finder(m, .130, -.060, .205, a, .62)
        m.ring(.020, .004, -.045, -.125, .262, '-y', 'rubber', '#15171d', 18, 6); m.box(.016, .02, .05, -.045, -.125, .205, 'dark', BLACK, .004); m.cyl(.011, .13, -.045, -.06, .262, '-y', 'dark', '#1c1f29', .002, 14, bottom=True); m.lathe([(.018, 0), (.023, .012), (.023, .12), (.014, .138), (0, .142)], -.045, -.155, .262, '-y', 'fabric', '#5b6170', 18, sharp=70)
        m.box(.070, .050, .090, 0, .230, .130, 'dark', '#1b1e28', .006, 1)
        for q in (-.022, .022):
            m.cyl(.0035, .10, q, .235, .218, mat='rubber', c='#15171d', n=8)
        m.led(.022, .2555, .200, 'y', .004, 'green'); m.cable([(-.045, .07, .262), (-.07, .10, .22), (-.066, .12, .12)], .003)
    # the grip with strap, at the origin
    m.tube([(0, .050, 0), (0, .02, .002), (0, -.02, .002), (0, -.050, 0)], [.018, .022, .022, .018], 'rubber', '#1c1f29', 12); m.tube([(.0, .052, .006), (-.030, .035, .004), (-.036, 0, .002), (-.030, -.035, .004), (0, -.052, .006)], .006, 'leather', '#3a3f4f', 7, 4, flat=3.0); m.led(0, -.030, .0225, 'z', .004, 'red')
