"""For a larger building: flex desks, a long meeting table, a coffee bar, lockers and a television on the wall."""
import math
import tex
from kit import rounded, region
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from newsroom import tub, charts, notebook, cans, editor, wires, desklamp
from office import laptop, glass, BLACK, GRAPH
from furniture import _cup_stack, _handle

LAPTOPS = [region(0, 0, 512, 320, 1024, 1024), region(512, 0, 512, 320, 1024, 1024), region(0, 320, 512, 320, 1024, 1024), region(512, 320, 512, 320, 1024, 1024)]


def _screens():
    """Four different laptops and a wide picture for the large screens."""
    s = tex.Canvas(1024, 1024, '#101a30'); charts(s, 0, 0, 512, 320); editor(s, 512, 0, 512, 320, 3); wires(s, 0, 320, 512, 320, 5); s.rect(512, 320, 512, 320, '#eef1f7'); s.rect(512, 320, 512, 30, '#26304c'); s.wave(528, 380, 480, 90, '#2f9d92', 5, 6, 4); s.wave(528, 490, 480, 90, '#e2647a', 9, 6, 4); s.label(528, 600, 220, 16, '#7884a8', .9, 4)
    charts(s, 0, 640, 1024, 384); return s


def _rug(m, w, d, c, edge):
    m.prism(rounded(w, d, .08, 5), .008, 0, 0, 0, 'fabric', edge, .003); m.prism(rounded(w - .12, d - .12, .06, 5), .003, 0, 0, .008, 'fabric', c, .001)


def make_flexdesk(m):
    T = .74; L, D = 2.72, 1.36; s = _screens()
    for x in (-L / 2, 0):  # two tops with rounded corners on a white steel frame
        m.prism(rounded(L / 2 - .006, D, .03, 4, x + L / 4, 0), .026, 0, 0, T - .026, 'birch', '#ffffff', .004)
    for x in (-L / 2 + .16, 0, L / 2 - .16):
        for y in (-1, 1):
            m.bar((x, y * (D / 2 - .05), .012), (x, y * (D / 2 - .17), T - .05), .019, 'metal', '#eceef3', 12); m.cyl(.022, .012, x, y * (D / 2 - .05), 0, mat='rubber', c='#101218', n=12, bottom=True)
        m.box(.040, D - .26, .034, x, 0, T - .062, 'metal', '#eceef3', .004)
    m.box(L - .32, .045, .030, 0, 0, T - .060, 'metal', '#eceef3', .004); m.box(L - .5, .16, .050, 0, 0, T - .125, 'dark', GRAPH, .006)
    # soft screen between both sides, with pockets of colour
    for k, c in enumerate((('#3f7f86'), ('#d9803a'))):
        x = (k - .5) * 1.26; m.box(1.20, .032, .32, x, 0, T + .030, 'fabric', c, .012, 2)
        for q in (-.5, .5):
            m.box(.030, .060, .034, x + q, 0, T, 'metal', '#aab0bc', .003)
    for x, y, c in ((-.98, -.018, '#ffe27a'), (-.90, -.018, '#ffb3c6'), (.40, .018, '#aee6d8'), (.95, -.018, '#ffe27a')):
        m.quad(.062, .062, x, y * 1.0, T + .25, '-y' if y < 0 else 'y', 'paper', c=c)
    # power posts
    for x in (-.02, ):
        m.box(.10, .30, .050, x, 0, T, 'dark', GRAPH, .010, 1)
        for y in (-.09, .09):
            m.plug(x, y, T + .0505, 'z', 'rj45'); m.led(x + .034, y, T + .0505, 'z', .003, 'green')
    # four places: laptop, chair and something personal
    seats = ((-.68, -1, '#3f7f86'), (.66, -1, '#e9b04a'), (-.66, 1, '#e9b04a'), (.68, 1, '#3f7f86'))
    for i, (x, y, c) in enumerate(seats):
        turn = 0 if y < 0 else 180; out = (3, -5, 178, 184)[i]
        laptop(m, x, y * .36, T, out, LAPTOPS[i], ('#c3c8d2', '#3a4052', '#c3c8d2', '#d8b9a0')[i])
        m.cable([(x + .17, y * .30, T + .006), (x * .55, y * .24, T + .006), (x * .12, y * .12, T + .03)], .0028)
        with m.at(x, y * .66, 0, rz=180 + turn + (6, -8, 5, -4)[i]):
            m.chair(c, '#1b1e28', .46, arms=False)
        m.place('place_seat%d' % (i + 1), x, y * .66, 0, 180 if y < 0 else 0)
    # a second screen on one side of each half
    for x, y, uv, r in ((-.24, -.20, LAPTOPS[1], 0), (.24, .20, LAPTOPS[0], 180)):
        with m.at(x - (.05 if y < 0 else -.05), y, T, rz=r):
            m.cyl(.085, .010, mat='metal', c='#aab0bc', n=28); m.cyl(.012, .22, z=.01, mat='metal', c='#aab0bc', n=12)
            with m.at(0, -.02, .28):
                m.monitor(.50, .29, uv, 4, '#1a1c26')
    m.mug(-1.05, -.34, T, '#f4f5fb', 30); m.mug(1.06, .30, T, '#ffb057', 200); glass(m, 1.03, -.36, T, 1, .6); notebook(m, -1.08, .34, T, 172, CORAL, True, 2); notebook(m, 1.06, -.52, T, 8, TEAL, True, 5); cans(m, -.34, .44, T, 30, AMBER); desklamp(m, 1.26, .0, T, 30, '#3f7f86')
    with m.at(-1.24, 0, T):  # little plant
        m.lathe([(0, 0), (.045, 0), (.058, .085, 1), (.050, .086), (.046, .070), (0, .070)], mat='satin', c='#f4efe4', n=20)
        for i in range(11):
            a = i * 2.4; r = .035 + .012 * (i % 4); m.tube([(0, 0, .07), (math.cos(a) * r, math.sin(a) * r, .15 + .012 * (i % 3)), (math.cos(a) * r * 2.3, math.sin(a) * r * 2.3, .17 + .02 * (i % 4))], [.004, .013, .002], 'leaf', '#4f8f4a', 6, 3, flat=.35)
    m.look.screen = tex.save('flexdesk_screen', s.a, 92)


def make_boardtable(m):
    T = .745; L, D = 3.90, 1.26; s = _screens(); n = 22
    E = [(-L / 2 + L * i / n, -(D / 2 - .11 + .11 * math.sin(math.pi * i / n))) for i in range(n + 1)]; m.prism(E + [(x, -y) for x, y in E[::-1]], .040, 0, 0, T - .040, 'walnut', '#ffffff', .008, b2=.022, sharp=40)
    for x in (-1.25, 1.25):  # two round feet
        m.lathe([(0, 0), (.40, 0), (.41, .012), (.40, .024, 1), (.16, .055), (.115, .14), (.105, .40), (.14, T - .09), (.30, T - .042), (0, T - .042)], x, 0, 0, mat='dark', c=GRAPH, n=36, sharp=50)
    m.box(2.0, .10, .060, 0, 0, T - .115, 'dark', GRAPH, .008)
    m.box(1.76, .135, .004, 0, 0, T - .001, 'metal', '#d9b46a', .002); m.box(1.73, .110, .002, 0, 0, T + .002, 'dark', BLACK, .001)
    for k in (-.62, 0, .62):
        for i in range(2):
            m.plug(k + i * .034, .016, T + .0042, 'z', 'rj45'); m.plug(k + i * .034, -.024, T + .0042, 'z', 'jack')
    cols = ('#3f7f86', '#2f4858', '#d9803a'); k = 0
    for x in (-1.35, -.45, .45, 1.35):
        for y in (-1, 1):
            k += 1
            with m.at(x, y * .93, 0, rz=(180 if y < 0 else 0) + (4, -5, 3, -3, 5, -4, 2, -6)[k - 1]):
                tub(m, cols[k % 3])
            m.place('place_seat%d' % k, x, y * .93, 0, 180 if y < 0 else 0)
    for x in (-1, 1):
        k += 1
        with m.at(x * 2.20, 0, 0, rz=90 if x < 0 else -90):
            tub(m, '#8a4f3a')
        m.place('place_seat%d' % k, x * 2.20, 0, 0, 90 if x < 0 else -90)
    for i, (x, y, r) in enumerate(((-1.35, -.32, 4), (.45, -.33, -5), (-.45, .33, 183), (1.35, .31, 176))):
        laptop(m, x, y, T, r, LAPTOPS[i], ('#3a4052', '#c3c8d2', '#c3c8d2', '#d8b9a0')[i])
    for x in (-.95, .95):  # water on a tray
        with m.at(x, .0, T + .004):
            m.cyl(.13, .010, mat='oak', c='#ffffff', n=32); m.lathe([(0, .010), (.040, .010), (.042, .16), (.018, .215), (.020, .25, 1), (.016, .25), (.014, .215)], -.03, .02, 0, mat='Glass', n=20); m.lathe([(0, .012), (.037, .012), (.038, .12), (0, .12)], -.03, .02, 0, mat='satin', c='#b4dbe6', n=18)
            glass(m, .060, .045, .010, .9, .5); glass(m, .050, -.055, .010, .9, .7)
    with m.at(0, 0, T + .006, rz=30):  # telephone with three arms
        for q in range(3):
            t = math.radians(90 + q * 120); m.prism([(math.cos(t + a) * r, math.sin(t + a) * r) for a, r in ((-.9, .05), (-.16, .13), (0, .136), (.16, .13), (.9, .05))], .024, 0, 0, 0, 'dark', '#2a2e3b', .006, bottom=False); m.led(math.cos(t) * .114, math.sin(t) * .114, .024, 'z', .004, 'green')
        m.cyl(.055, .032, mat='dark', c='#1b1e28', n=28, b=.006); m.ring(.049, .0022, z=.0325, mat='Led', n=30, m=5, led='teal')
    for i, (x, y, r, c) in enumerate(((-.45, -.36, 6, CORAL), (1.35, -.34, -4, AMBER), (-1.35, .35, 178, TEAL), (.45, .36, 186, VIOLET))):
        notebook(m, x, y, T, r, c, True, i); m.paper(.21, .297, x + (.24 if y < 0 else -.24), y, T, r + 3, seed=i + 1)
    for x, y, c in ((-1.02, -.38, '#f4f5fb'), (.80, .40, '#ffb057'), (1.72, -.20, '#3fb6a8'), (-1.70, .18, '#f4f5fb')):
        m.mug(x, y, T, c, int(x * 100) % 360)
    m.look.screen = tex.save('boardtable_screen', s.a, 92); m.look.glow = TEAL


def make_coffeebar(m):
    W, D, T = 1.92, .66, .95; yb = .13; f = yb - D / 2; s = tex.Canvas(1024, 512, '#1c2321'); brass = '#d9b46a'
    # blackboard with the menu of the day in chalk
    for i in range(5):
        s.label(70, 120 + i * 66, 300 - (i * 53) % 110, 24, '#eef2e8', .85, i); s.label(430, 120 + i * 66, 70, 24, '#ffd27a', .9, i + 7)
    s.rect(640, 372, 260, 12, '#eef2e8', 6); s.rect(690, 240, 140, 110, '#eef2e8', 30); s.rect(702, 252, 116, 86, '#1c2321', 24); s.ring(846, 282, 32, 10, '#eef2e8', a0=-90, a1=90)
    for i in range(3):
        s.wave(716 + i * 36, 140, 20, 70, '#eef2e8', i + 2, 5, 3)
    s.label(70, 48, 420, 34, '#3fe0d0', .95, 3)
    m.box(W - .06, D - .08, .09, 0, yb + .02, 0, 'dark', BLACK, .002); m.box(W, D - .03, T - .125, 0, yb + .015, .09, 'plastic', '#26403c', .004)
    for i in range(24):  # slats along the front
        m.box(.046, .020, T - .17, -W / 2 + .040 + i * .0800, f - .002, .11, 'oak', '#ffffff', .006, 1)
    m.box(W - .02, .012, .020, 0, f - .010, .100, 'metal', brass, .003); m.prism(rounded(W + .03, D + .05, .02, 3, 0, yb - .01), .034, 0, 0, T - .034, 'walnut', '#ffffff', .006); m.box(W - .1, .008, .010, 0, f - .016, T - .050, 'Glow', b=.002)
    # large machine with two groups, on feet
    with m.at(-.42, yb + .03, T):
        for x in (-.32, .32):
            for y in (-.15, .17):
                m.cyl(.018, .035, x, y, 0, mat='chrome', c='#c6cbd6', n=14, bottom=True)
        m.box(.76, .46, .070, 0, .01, .035, 'metal', '#c3c8d2', .010, 2); m.box(.66, .20, .010, 0, -.115, .105, 'metal', '#8d94a4', .002)
        for i in range(26):
            m.box(.010, .185, .004, -.312 + i * .025, -.115, .115, 'dark', '#0c0d12', .001)
        m.box(.74, .20, .26, 0, .135, .100, 'metal', '#aab0bc', .010); m.box(.78, .46, .170, 0, .01, .345, 'plastic', '#c4473d', .035, 4); m.box(.782, .012, .020, 0, -.222, .400, 'chrome', brass, .004)
        for x in (-.19, .19):
            m.cyl(.050, .070, x, -.120, .290, mat='chrome', c='#d8dbe2', n=24, b=.008); m.cyl(.046, .030, x, -.120, .262, mat='chrome', c='#aab0bc', n=24, b=.004); m.bar((x, -.160, .275), (x + .03, -.300, .262), .0135, 'walnut', '#ffffff', 12, .017)
            for q in (-.012, .012):
                m.cyl(.0065, .022, x + q, -.120, .262, '-z', 'chrome', '#c6cbd6', .002, 10)
            m.lathe([(.022, 0), (.034, .062, 1), (.0325, .063), (.0305, .050)], x, -.120, .119, mat='gloss', c='#f4f5fb', n=20, sharp=40); m.lathe([(.031, .052), (0, .052)], x, -.120, .119, mat='satin', c='#7a4a28', n=16)
            m.cyl(.030, .012, x, -.224, .455, '-y', 'chrome', '#c6cbd6', .003, 24); m.cyl(.024, .003, x, -.236, .455, '-y', 'gloss', '#f8f6ee', .001, 24); m.bar((x, -.240, .455), (x + .012, -.240, .470), .0016, 'dark', '#c4473d', 6)
        for x in (-.345, .345):
            m.tube([(x, -.17, .36), (x * 1.06, -.21, .30), (x * 1.06, -.22, .15)], .0055, 'chrome', '#d8dbe2', 8, 3); m.knob(x, -.222, .400, '-y', .020, .022, '#22242c', '#c6cbd6')
        for i in range(4):
            m.led(-.045 + i * .030, -.2225, .455, '-y', .006, ('green', 'teal', 'amber', 'white')[i])
        m.sweep([(0, 0), (.006, 0), (.006, .006), (0, .006)], [(-.36, -.19, .560), (.36, -.19, .560), (.36, .20, .560), (-.36, .20, .560)], 'chrome', brass, closed=True)
        for i in range(7):
            _cup_stack(m, -.29 + i * .096, -.10, .516, 3, ('#f4f5fb', '#f4f5fb', '#3fb6a8')[i % 3]); _cup_stack(m, -.27 + i * .090, .05, .516, 2, '#f4f5fb')
    # grinder, jars, tray with cakes under glass, till
    with m.at(.13, yb + .06, T):
        m.box(.17, .25, .030, 0, 0, 0, 'dark', GRAPH, .008, 1); m.box(.13, .14, .30, 0, .04, .03, 'plastic', '#26292f', .020, 3); m.cyl(.020, .060, 0, -.050, .235, mat='chrome', c='#c6cbd6', n=14); m.lathe([(.045, 0), (.088, .11), (.090, .20, 1), (.086, .20), (.084, .11), (.041, .004)], 0, .035, .330, mat='Glass', n=28); m.lathe([(0, .004), (.040, .004), (.080, .105), (.082, .15), (0, .165)], 0, .035, .330, mat='soil', c='#5a3320', n=24); m.cyl(.092, .018, 0, .035, .530, mat='dark', c=BLACK, n=28, b=.005)
    for i, (x, c, h) in enumerate(((.34, '#5a3320', .13), (.45, '#e9d9b8', .11), (.56, '#8a4f2c', .15))):
        m.cyl(.043, h, x, yb + .20, T + .003, mat='satin', c=c, n=20); m.cyl(.048, h + .03, x, yb + .20, T, mat='Glass', n=22, b=.006); m.cyl(.050, .020, x, yb + .20, T + h + .03, mat='birch', c='#d9b07a', n=22, b=.004)
    with m.at(.52, yb - .07, T):
        m.cyl(.045, .060, mat='walnut', c='#ffffff', n=20, b=.006); m.cyl(.150, .014, z=.060, mat='walnut', c='#ffffff', n=36, b=.004)
        for i in range(6):
            a = i * math.pi / 3; m.lathe([(0, 0), (.022, 0), (.032, .026), (.036, .034), (.026, .052), (0, .060)], math.cos(a) * .090, math.sin(a) * .090, .074, mat='fabric', c=('#8a5430', '#d99a4a', '#5a3320')[i % 3], n=14)
        m.lathe([(0, 0), (.030, 0), (.038, .030), (.028, .052), (0, .060)], 0, 0, .074, mat='fabric', c='#e9b04a', n=14); m.lathe([(.142, 0), (.142, .070), (.120, .125), (.060, .160), (0, .168)], 0, 0, .074, mat='Glass', n=32); m.ball(.014, 0, 0, .250, 'chrome', brass, 14)
    m.box(.16, .14, .012, .82, yb - .04, T, 'dark', GRAPH, .004)
    with m.at(.82, yb - .05, T + .012, rx=-28):
        m.box(.20, .014, .145, 0, 0, .012, 'dark', BLACK, .005); m.quad(.182, .124, 0, -.0076, .086, '-y', 'Screen')
    # the board stands on two posts at the back, with a lamp rail
    for x in (-.86, .86):
        m.cyl(.014, 1.22, x, yb + D / 2 - .03, T, mat='metal', c=BLACK, n=12)
    m.box(1.36, .030, .56, .0, yb + D / 2 - .03, T + .64, 'oak', '#ffffff', .006); m.quad(1.29, .49, 0, yb + D / 2 - .0458, T + .92, '-y', 'art'); m.box(1.76, .022, .022, 0, yb + D / 2 - .03, T + 1.20, 'metal', BLACK, .003)
    for x in (-.5, 0, .5):
        m.tube([(x, yb + D / 2 - .03, T + 1.21), (x, yb + .16, T + 1.25), (x, yb + .13, T + 1.22)], .006, 'metal', BLACK, 8, 3); m.lathe([(.014, .05), (.022, .045), (.052, 0, 1), (.049, 0), (.018, .038)], x, yb + .13, T + 1.165, mat='metal', c=brass, n=22); m.ball(.020, x, yb + .13, T + 1.172, 'Glow', n=12)
    m.look.art = tex.save('coffeebar_board', s.a, 92); m.look.glow = '#ffd9a0'


def make_walltv(m):
    """Hangs on the wall behind it: the back is at y = +.43."""
    Y = .43; z = 1.06; s = _screens()
    m.box(.52, .018, .34, 0, Y - .009, z - .17, 'dark', '#3a3f4f', .003)
    for x in (-.17, .17):
        m.box(.040, .030, .46, x, Y - .032, z - .23, 'dark', GRAPH, .003)
    with m.at(0, Y - .060, z):
        m.monitor(1.52, .872, region(0, 640, 1024, 384, 1024, 1024), 3, '#14161e', .009, .030)
    m.box(.74, .070, .062, 0, Y - .045, z - .560, 'dark', '#1b1e28', .014, 2); m.vents(.68, .040, 0, Y - .0805, z - .529, 24, '-y', vertical=True, rib='#3a4052'); m.led(.345, -.0005 + Y - .0802, z - .529, '-y', .003, 'teal')
    m.box(.16, .012, .016, 0, Y - .058, z - .452, 'dark', BLACK, .003); m.led(.062, Y - .0645, z - .444, '-y', .0025, 'red')
    m.look.screen = tex.save('walltv_screen', s.a, 92)


def make_lockers(m):
    W, D, H = .92, .48, 1.72; yb = .20; f = yb - D / 2; cols = ('#3f7f86', '#e9b04a', '#eceef3', '#d9803a', '#eceef3', '#3f7f86', '#eceef3', '#2f4858', '#e9b04a', '#3f7f86', '#d9803a', '#eceef3')
    m.box(W - .05, D - .06, .08, 0, yb + .01, 0, 'dark', BLACK, .002); m.box(W, D - .02, H - .08, 0, yb + .01, .08, 'plastic', '#d3d7e0', .004); m.prism(rounded(W + .02, D + .02, .012, 3, 0, yb), .026, 0, 0, H, 'oak', '#ffffff', .004)
    for r in range(4):
        for c in range(3):
            x = (c - 1) * .303; z = .095 + r * .404; i = r * 3 + c; open_ = i == 7
            if open_:  # one stands open, with a bag in it
                m.box(.286, .012, .386, x, f - .001, z, 'dark', BLACK, .001); m.box(.20, .05, .20, x, f - .020, z + .015, 'fabric', '#8a4f3a', .030, 3)
                with m.at(x - .143, f - .010, z, rz=-104):
                    m.box(.286, .016, .386, .143, 0, 0, 'plastic', cols[i], .005, 1)
                continue
            m.box(.290, .018, .392, x, f - .002, z, 'plastic', cols[i], .006, 1); m.box(.040, .008, .072, x + .100, f - .014, z + .165, 'dark', GRAPH, .004, 1)
            for k in range(6):
                m.cyl(.0045, .003, x + .0925 + (k % 2) * .015, f - .0180, z + .184 + (k // 2) * .014, '-y', 'plastic', '#c3c8d2', .001, 8)
            m.led(x + .100, f - .0182, z + .228, '-y', .003, 'green' if i % 3 else 'red'); m.vents(.10, .030, x, f - .0114, z + .345, 3, '-y')
            m.box(.050, .003, .026, x - .100, f - .0125, z + .335, 'metal', '#f4f5fb', .001)
            if i in (1, 5, 9):
                m.quad(.07, .07, x - .04, f - .0116, z + .21, '-y', 'paper', c=('#ffe27a', '#ffb3c6', '#aee6d8')[i % 3], spin=6)
    z = H + .026; m.box(.34, .26, .17, -.24, yb, z, 'plastic', '#c9a26b', .004); m.box(.345, .05, .002, -.24, yb, z + .170, 'paper', '#e9dcc0', 0)
    with m.at(.22, yb, z):  # plant that hangs over the edge
        m.lathe([(0, 0), (.060, 0), (.078, .11, 1), (.070, .112), (.064, .095), (0, .095)], mat='satin', c='#f4efe4', n=22)
        for i in range(16):
            a = i * 2.4; r = .10 + .03 * (i % 3); dz = .17 - .05 * (i % 4); m.tube([(0, 0, .09), (math.cos(a) * r * .5, math.sin(a) * r * .5, .19), (math.cos(a) * r, math.sin(a) * r, dz)], [.005, .020, .003], 'leaf', ('#4f8f4a', '#63a558')[i % 2], 6, 3, flat=.3)
