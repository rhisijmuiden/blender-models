"""The newsroom: editorial island, wall of screens, caption machine, podcast table, planning board and interview booth."""
import math
import tex
from kit import rounded, region
from studio import Panel, _meters, playout, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from furniture import keyboard, mouse

BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'; NEWS = '#f08a3c'; INK = '#26304c'
WORLD = ('............XXXXXX..............................', '...XXXX.XXX..XXXXX.......XX....XXXXXXXXXXXX.....', '.XXXXXXXXXXX..XXX......XXX.XXXXXXXXXXXXXXXXXXXX.', '.XXXXXXXXXXX...X......XXXXXXXXXXXXXXXXXXXXXXX...',
         '...XXXXXXXXXX........X.XXXXXXXXXXXXXXXXXXXX.X...', '....XXXXXXXXX.........XXXXXXXXXXXXXXXXXXXX......', '....XXXXXXXX.........XXX.XXXXXXXXXXXXXXXX.X.....', '....XXXXXXX..........X..X..XXXXXXXXXXXXX.X......',
         '.....XXXXX..........XXXXXXX.XXXXXXXXXXX.........', '......XX.X..........XXXXXXXXXXX.XXXXXX..........', '......XXX..........XXXXXXXXXX.X...XX.XX.X.......', '........XX.........XXXXXXXXXXXX....X..X..X......',
         '..........XXXX......XXXXXXXXXX.......X.X.X......', '..........XXXXXX.......XXXXXX.........XX.XX.X...', '..........XXXXXXX......XXXXX............X...XX..', '...........XXXXXX......XXXXX..............XXX...', '...........XXXXX.......XXXX.X...........XXXXXX..',
         '...........XXXX........XXX.X............XXXXXXX.', '...........XXX..........XX..............XXX.XXX.', '..........XXX..............................XX..X', '..........XX...................................X', '..........X.....................................')


# pictures on screens: all drawn here, captions are dashes ------------------------------------------------------------
def worldmap(c, x, y, w, h, col=TEAL, pins=True, bg='#0b1626'):
    c.rect(x, y, w, h, bg); k = min(w / 49, h / 24); ox, oy = x + (w - 48 * k) / 2, y + (h - 22 * k) / 2
    for j, row in enumerate(WORLD):
        for i, q in enumerate(row):
            if q == 'X':
                c.circ(ox + (i + .5) * k, oy + (j + .5) * k, k * .40, col, .75)
    if pins:
        for i, j, q in ((23, 5, CORAL), (8, 6, AMBER), (38, 8, AMBER), (13, 14, CORAL), (42, 16, PINK)):
            X, Y = ox + i * k, oy + j * k; c.ring(X, Y, k * 1.7, k * .3, q, .8); c.circ(X, Y, k * .75, q)
        for a, b in (((8, 6), (23, 5)), ((23, 5), (38, 8)), ((23, 5), (13, 14))):
            P = [(ox + (a[0] + (b[0] - a[0]) * t / 14) * k, oy + (a[1] + (b[1] - a[1]) * t / 14 - 2.6 * math.sin(t / 14 * math.pi)) * k) for t in range(15)]
            for p, q in zip(P, P[1:]):
                c.line(*p, *q, k * .22, '#f4f5fb', .8)


def person(c, x, y, s, skin, hair, top, seed=0):
    """Newsreader without a face, from the waist up; s = height, (x, y) = middle below."""
    c.rect(x - s * .30, y - s * .46, s * .60, s * .60, top, s * .16); c.rect(x - s * .065, y - s * .56, s * .13, s * .16, skin, s * .04); c.circ(x, y - s * .74, s * .205, hair)
    if seed % 2:
        c.rect(x - s * .205, y - s * .76, s * .41, s * .26, hair, s * .08)
    c.rect(x - s * .135, y - s * .86, s * .27, s * .33, skin, s * .13); c.rect(x - s * .15, y - s * .90, s * .30, s * .10, hair, s * .05); c.line(x - s * .07, y - s * .46, x, y - s * .30, s * .035, '#f4f5fb'); c.line(x + s * .07, y - s * .46, x, y - s * .30, s * .035, '#f4f5fb')


def newsbar(c, x, y, w, h, seed=0):
    """Caption bar at the foot of a picture: live block, headline, running line."""
    c.rect(x, y, w, h * .62, '#f4f5fb'); c.rect(x, y, w * .15, h * .62, CORAL); c.label(x + w * .025, y + h * .20, w * .11, h * .22, '#ffffff', .95, seed); c.label(x + w * .18, y + h * .12, w * .62, h * .24, INK, .95, seed + 1); c.label(x + w * .18, y + h * .40, w * .42, h * .13, '#56618a', .9, seed + 2)
    c.rect(x, y + h * .62, w, h * .38, INK); c.label(x + w * .02, y + h * .72, w * .95, h * .18, '#ffd9a8', .95, seed + 3)


def broadcast(c, x, y, w, h, seed=0):
    """News picture: reader at a desk, picture behind, caption bar."""
    c.grad(x, y, w, h, '#1b3c5e', '#0e2138')
    for i in range(7):
        c.rect(x + w * (.02 + i * .14), y, w * .05, h * .8, '#2f6f96', 0, .18)
    c.rect(x + w * .55, y + h * .08, w * .40, h * .46, '#08121e', w * .01)
    if seed % 2:
        worldmap(c, x + w * .56, y + h * .10, w * .38, h * .42, NEWS, False)
    else:
        c.grad(x + w * .56, y + h * .10, w * .38, h * .42, '#f2a45a', '#7a3f58'); c.circ(x + w * .84, y + h * .25, h * .06, '#fff2c8')
        for i in range(9):
            q = (.10, .22, .15, .28, .18, .24, .12, .20, .16)[i]; c.rect(x + w * (.56 + i * .0422), y + h * (.52 - q), w * .039, h * q, '#2c1f3a')
    person(c, x + w * .28, y + h * .78, h * .80, ('#e9b48c', '#a8714a')[seed % 2], ('#3a2414', '#15131a')[seed % 2], ('#2f6fc4', '#c9434a')[seed % 2], seed + 1)
    c.rect(x, y + h * .70, w * .52, h * .12, '#c9d2ea'); c.rect(x, y + h * .70, w * .52, h * .02, '#ffffff'); newsbar(c, x, y + h * .79, w, h * .21, seed)


def weather(c, x, y, w, h):
    c.grad(x, y, w, h, '#3f8fc4', '#7cc4d8'); u = h / 100
    for X, Y, r in ((.30, .50, 24), (.42, .36, 20), (.52, .55, 26), (.38, .68, 18), (.62, .40, 13)):
        c.circ(x + w * X, y + h * Y, r * u, '#7fb86a')
    for X, Y, k in ((.24, .30, 0), (.46, .42, 1), (.60, .66, 2), (.34, .72, 1)):
        X, Y = x + w * X, y + h * Y
        if k == 0:
            c.circ(X, Y, 8 * u, '#ffd24d')
        else:
            if k == 1:
                c.circ(X + 7 * u, Y - 5 * u, 6 * u, '#ffd24d')
            for a, b, r in ((-6, 0, 5), (0, -3, 7), (7, 0, 5)):
                c.circ(X + a * u, Y + b * u, r * u, '#ffffff')
            c.rect(X - 11 * u, Y, 23 * u, 5 * u, '#ffffff', 2 * u)
            if k == 2:
                for a in (-6, 0, 6):
                    c.line(X + a * u, Y + 8 * u, X + (a - 2) * u, Y + 14 * u, 1.6 * u, '#2f6fc4')
    c.rect(x + w * .74, y + h * .08, w * .22, h * .84, '#12304a', 4 * u, .88)
    for i in range(4):
        Y = y + h * (.20 + i * .20); c.circ(x + w * .79, Y, 5 * u, ('#ffd24d', '#f4f5fb', '#7cc4e8', '#ffd24d')[i]); c.label(x + w * .84, Y - 2.5 * u, w * .09, 5 * u, '#f4f5fb', .95, i); c.rect(x + w * .77, Y + 9 * u, w * .16, 1 * u, '#3a5a78')


def editor(c, x, y, w, h, seed=0):
    """Writing program: list of stories on the left, text in the middle, pictures on the right."""
    u = w / 768; R = lambda a, b, p, q, k, r=6, al=1.0: c.rect(x + a * u, y + b * u, p * u, q * u, k, r * u, al); L = lambda a, b, p, q, k, sd: c.label(x + a * u, y + b * u, p * u, q * u, k, .9, sd)
    c.rect(x, y, w, h, '#eef1f7'); R(0, 0, 768, 36, INK, 0); R(12, 9, 18, 18, NEWS, 5); L(42, 12, 150, 12, '#f4f5fb', seed); R(0, 36, 196, 396, '#dbe1ee', 0)
    for i in range(8):
        R(8, 44 + i * 47, 180, 41, '#ffffff' if i != 1 + seed % 3 else '#ffdcb8', 6); R(8, 44 + i * 47, 5, 41, (CORAL, NEWS, TEAL, BLUE, NEWS, VIOLET, TEAL, GREEN)[(i + seed) % 8], 2); L(22, 52 + i * 47, 130, 9, '#3a4468', i + seed * 9); L(22, 68 + i * 47, 90, 7, '#8f97b5', i + 30)
    R(208, 48, 372, 372, '#ffffff', 8); L(226, 62, 300, 20, INK, seed + 3); L(226, 90, 220, 20, INK, seed + 4); R(226, 118, 120, 6, NEWS, 3)
    for i in range(15):
        L(226, 136 + i * 18, 320 - (i * 53 + seed * 31) % 130 * (i % 4 == 3), 7, '#7884a8', i + 50 + seed)
    R(592, 48, 164, 104, '#12304a', 8)
    if seed % 2:
        worldmap(c, x + 596 * u, y + 52 * u, 156 * u, 96 * u, TEAL, False)
    else:
        c.grad(x + 596 * u, y + 52 * u, 156 * u, 96 * u, '#8fd0e8', '#e8dcb8'); c.circ(x + 716 * u, y + 76 * u, 11 * u, '#fff2c8')
        for i in range(6):
            R(600 + i * 25, 148 - (30, 52, 40, 60, 34, 46)[i], 21, (30, 52, 40, 60, 34, 46)[i], ('#56618a', '#3a4468')[i % 2], 0)
    for i in range(4):
        R(592, 162 + i * 66, 164, 58, '#ffffff', 8); R(600, 170 + i * 66, 42, 42, (PINK, BLUE, AMBER, TEAL)[(i + seed) % 4], 6); L(652, 176 + i * 66, 90, 9, '#3a4468', i + 70); L(652, 194 + i * 66, 60, 7, '#8f97b5', i + 80)


def wires(c, x, y, w, h, seed=0):
    """News wires: dark columns of incoming messages with a live map."""
    u = w / 768; R = lambda a, b, p, q, k, r=6, al=1.0: c.rect(x + a * u, y + b * u, p * u, q * u, k, r * u, al); L = lambda a, b, p, q, k, sd: c.label(x + a * u, y + b * u, p * u, q * u, k, .9, sd)
    c.rect(x, y, w, h, '#0e1424'); R(0, 0, 768, 32, '#18213a', 0); R(10, 8, 60, 16, CORAL, 6); L(84, 11, 180, 10, '#c9d2ea', seed)
    for j in range(2):
        for i in range(7):
            k = (i * 3 + j * 5 + seed) % 7; R(10 + j * 190, 42 + i * 55, 180, 49, '#3a1f2c' if k == 0 else '#16203a', 6); c.circ(x + (26 + j * 190) * u, y + (58 + i * 55) * u, 6 * u, (CORAL, TEAL, AMBER, BLUE, TEAL, AMBER, PINK)[k]); L(42 + j * 190, 53 + i * 55, 134, 10, '#f4f5fb', k + i); L(22 + j * 190, 72 + i * 55, 150, 7, '#7884a8', k + i + 20)
    worldmap(c, x + 394 * u, y + 42 * u, 364 * u, 196 * u, '#3f8f9a'); R(394, 248, 364, 90, '#121a2e', 8); c.wave(x + 404 * u, y + 256 * u, 344 * u, 74 * u, (TEAL, PINK)[seed % 2], seed + 4, 5 * u, 3 * u, .45, '#33405f')
    for i in range(4):
        R(394 + i * 93, 348, 85, 76, (INK, TEAL, INK, AMBER)[(i + seed) % 4], 8); L(404 + i * 93, 360, 52, 9, '#0a1220' if (i + seed) % 2 else '#8f97b5', i + 60)


def charts(c, x, y, w, h):
    """Election-like evening: bars, a half ring of seats and a line."""
    u = w / 768; c.rect(x, y, w, h, '#101a30'); c.label(x + 30 * u, y + 22 * u, 300 * u, 22 * u, '#f4f5fb', .95, 5); cols = (TEAL, CORAL, AMBER, BLUE, VIOLET)
    for i in range(5):
        v = (.86, .68, .50, .36, .22)[i]; Y = y + (76 + i * 42) * u; c.rect(x + 30 * u, Y, 28 * u, 28 * u, cols[i], 6 * u); c.rect(x + 70 * u, Y, 290 * u, 28 * u, '#1c2947', 6 * u); c.rect(x + 70 * u, Y, 290 * v * u, 28 * u, cols[i], 6 * u)
    a = 270
    for i, v in enumerate((56, 46, 34, 26, 18)):
        for r in (150, 122, 94):
            c.ring(x + 570 * u, y + 262 * u, r * u, 20 * u, cols[i], a0=a % 360, a1=a % 360 + v - 2)
        a += v
    c.label(x + 520 * u, y + 226 * u, 100 * u, 26 * u, '#f4f5fb', .95, 8)


def _monitors(m, uvs, w=.52, h=.305, z=.40, col='#1a1c26'):
    """Two monitors on one pole, at the origin, facing -Y."""
    m.box(.10, .085, .012, 0, 0, 0, 'dark', BLACK, .003); m.cyl(.015, z + .04, z=.010, mat='metal', c='#aab0bc', n=14)
    for s, uv in zip((-1, 1), uvs):
        m.tube([(0, 0, z), (s * .13, .018, z), (s * w * .52, -.018, z)], .0105, 'metal', '#8d94a4', 8); m.cyl(.016, .036, s * .13, .018, z - .018, mat='dark', c=GRAPH, n=12)
        with m.at(s * w * .515, -.050, z, rz=s * 9):
            m.monitor(w, h, uv, 4, col)
        m.cable([(s * .20, -.012, z - .05), (s * .12, .03, z - .15), (s * .03, .03, z - .10), (s * .012, .016, .06)], .003)


def deskphone(m, x, y, z, rz=0, uv=(0, 0, 1, 1)):
    with m.at(x, y, z, rz=rz):
        m.prism([(-.10, 0), (-.10, .018), (.08, .055), (.08, 0)], .17, -.085, 0, 0, 'dark', GRAPH, .004, 'x', sharp=20)
        with m.at(0, -.01, .0355, rx=11.6):
            m.quad(.07, .035, .035, .058, .0015, 'z', 'Screen', uv)
            for i in range(3):
                for j in range(4):
                    m.box(.014, .011, .004, .010 + i * .020, .022 - j * .018, .0005, 'plastic', '#e8eaf0', .0015, skip='-z')
            for i in range(3):
                m.led(.073, .020 - i * .018, .0005, 'z', .004, ('red', 'green', 'off')[i], True)
        m.tube([(-.052, -.095, .038), (-.052, -.06, .058), (-.052, .03, .078), (-.052, .065, .072)], [.014, .011, .011, .014], 'dark', BLACK, 10, 3, flat=1.3)


def desklamp(m, x, y, z, rz=0, c=NEWS):
    """Jointed lamp; its shade hangs over -Y."""
    with m.at(x, y, z, rz=rz):
        m.lathe([(0, 0), (.066, 0), (.069, .005, 1), (.066, .014), (.015, .019)], mat='satin', c=c, n=24); m.tube([(0, 0, .018), (0, .075, .23)], .005, 'chrome', STEEL, 7); m.tube([(0, .075, .23), (0, -.10, .37)], .005, 'chrome', STEEL, 7); m.ball(.012, 0, .075, .23, 'dark', BLACK, 10)
        with m.at(0, -.115, .358, rx=-24):
            m.lathe([(.064, -.055), (.052, -.014), (.024, .014), (.011, .026), (0, .028)], mat='satin', c=c, n=22, sharp=60); m.lathe([(0, .008), (.023, .008), (.049, -.017), (.061, -.054)], mat='paper', c='#fff6e0', n=22, sharp=60); m.ball(.021, 0, 0, -.027, 'Glow', n=12)


def notebook(m, x, y, z, rz=0, c=CORAL, pen=True, seed=0):
    """Open spiral notebook with lines of writing and a pen."""
    with m.at(x, y, z, rz=rz):
        m.box(.150, .210, .003, 0, 0, 0, 'satin', c, .001); m.box(.142, .202, .006, 0, -.001, .003, 'paper', '#fbfaf5', .001)
        for i in range(10):
            m.ring(.0055, .0010, -.058 + i * .0129, .104, .006, 'x', 'chrome', '#9aa0ac', 9, 4)
        for i in range(7):
            m.quad(.110 - (i * 37 + seed * 13) % 45 * .001, .0032, -.006 - ((i * 37 + seed * 13) % 45) * .0005, .070 - i * .022, .0094, 'z', 'paper', c='#3c5aa8' if i % 3 else '#c9322e')
        if pen:
            m.tube([(.02, -.085, .0135), (.075, .045, .0135)], .0040, 'satin', BLACK, 7); m.tube([(.071, .036, .0135), (.077, .050, .0135)], .0043, 'satin', NEWS, 7)


def newspaper(m, x, y, z, rz, uv, k=1.0):
    with m.at(x, y, z, rz=rz, s=k):
        m.box(.200, .285, .006, 0, 0, 0, 'paper', '#eceae2', .001); m.quad(.196, .281, 0, 0, .0062, 'z', 'art', uv); m.box(.200, .006, .008, 0, -.141, 0, 'paper', '#dcd8cc', .003)


def frontpage(c, x, y, w, h, seed=0):
    """Front page of a paper that does not exist, with dashes for words."""
    c.rect(x, y, w, h, '#f1eee4'); c.label(x + w * .12, y + h * .03, w * .76, h * .075, '#15171f', .95, seed); c.line(x + w * .05, y + h * .125, x + w * .95, y + h * .125, 2, '#15171f'); c.label(x + w * .05, y + h * .15, w * .86, h * .05, INK, .95, seed + 1)
    c.grad(x + w * .05, y + h * .23, w * .55, h * .27, ('#7cc4e8', '#f2b27a')[seed % 2], ('#4f8a5a', '#7a3f58')[seed % 2]); c.circ(x + w * .46, y + h * .30, h * .025, '#fff2c8')
    for i in range(6):
        c.rect(x + w * (.07 + i * .088), y + h * (.50 - (.08, .13, .10, .16, .09, .12)[i]), w * .07, h * (.08, .13, .10, .16, .09, .12)[i], '#2b3148')
    for k in range(3):
        for i in range(24 if k == 2 else 13):
            Y = y + h * (.24 + i * .030) if k == 2 else y + h * (.54 + i * .032); c.label(x + w * (.05 + k * .305), Y, w * .27, h * .016, '#4a4f60', .85, i + k * 30 + seed)
    c.rect(x + w * .05, y + h * .80, w * .26, h * .15, (TEAL, AMBER)[seed % 2], 4)


def reportermic(m, x, y, z, rz=0, c=NEWS):
    """Hand microphone with a coloured cube, lying down."""
    with m.at(x, y, z + .026, rz=rz):
        m.lathe([(0, 0), (.009, 0, 1), (.011, .002), (.0155, .11), (.0165, .118)], 0, .07, 0, '-y', 'dark', '#1c1f29', 14); m.box(.050, .046, .050, 0, -.066, -.025, 'satin', c, .008, 1); m.quad(.020, .006, 0, -.066, .0255, 'z', 'satin', c='#f4f5fb'); m.quad(.012, .006, 0, -.076, .0255, 'z', 'satin', c='#f4f5fb'); m.ball(.0265, 0, -.112, 0, 'rubber', '#23252e', 14)
        m.cable([(0, .072, 0), (0, .10, -.010), (.03, .14, -.022), (.08, .13, -.022)], .0026, n=5)


def make_newsdesk(m):
    T = .74; s = tex.Canvas(1536, 1120, '#0e1424'); c = tex.Canvas(1024, 640, '#f1eee4'); m.look.glow = '#ffe2b0'
    editor(s, 0, 0, 768, 432, 0); wires(s, 768, 0, 768, 432, 0); editor(s, 0, 440, 768, 432, 1); s.rect(768, 440, 768, 432, '#101728'); playout(s, 768, 440, 768, 432, 1); s.rect(0, 880, 256, 128, '#0b1424'); s.label(16, 900, 150, 20, '#f4f5fb', .9, 2); s.label(16, 940, 200, 16, TEAL, .9, 4); worldmap(s, 270, 880, 400, 230, NEWS)
    frontpage(c, 0, 0, 420, 600, 0); frontpage(c, 430, 0, 420, 600, 1); uv = lambda a, b: region(a, b, 768, 432, 1536, 1120); pg = lambda i: region(i * 430, 0, 420, 600, 1024, 640)
    # shared top in two halves with a cable slot between, light linoleum on birch
    for q in (-1, 1):
        m.prism(rounded(1.90, .445, .030, 5, 0, q * .2475), .026, 0, 0, T - .026, 'birch', '#ffffff', .003); m.box(1.86, .405, .0015, 0, q * .2475, T - .0004, 'matte', '#dfe3ea', 0, skip='-z')
    T += .0011; m.box(1.80, .045, .004, 0, 0, T - .022, 'rubber', '#15171f', .001)
    # end frames, rail, cable tray with cables, a drawer unit at each end
    for x in (-.90, .90):
        m.tube([(x, -.43, .012), (x * .985, -.38, T - .05), (x * .985, .38, T - .05), (x, .43, .012)], .019, 'dark', GRAPH, 10, 0)
        for y in (-.43, .43):
            m.cyl(.023, .014, x, y, 0, mat='rubber', c='#0c0d12', n=12, bottom=True)
    for y in (-.20, .20):
        m.box(1.74, .035, .030, 0, y, T - .060, 'dark', GRAPH, .003)
    m.box(1.30, .17, .004, 0, 0, T - .17, 'galv', '#aab0bc', .001); m.box(1.30, .004, .05, 0, -.085, T - .17, 'galv', '#aab0bc', .001); m.box(1.30, .004, .05, 0, .085, T - .17, 'galv', '#aab0bc', .001)
    for i, cc in enumerate(('#15171f', BLUE, NEWS, '#15171f')):
        m.cable([(-.60, -.05 + i * .03, T - .155), (-.2, .04 - i * .025, T - .153), (.25, -.05 + i * .03, T - .153), (.60, .03 - i * .02, T - .155), (.66, 0, .3), (.66, .02 * i, .012)], .005, cc, 6, 3)
    for q in (-1, 1):
        with m.at(q * .665, -q * .22, 0, rz=0 if q > 0 else 180):
            m.box(.36, .40, .52, 0, 0, .045, 'plastic', '#3a4052', .008, 1)
            for z, h, cc in ((.060, .250, NEWS), (.320, .110, '#4a5168'), (.437, .110, '#4a5168')):
                m.box(.335, .014, h, 0, -.204, z, 'plastic', cc, .005, 1); m.box(.10, .014, .012, 0, -.214, z + h - .030, 'metal', STEEL, .003)
            for x in (-.13, .13):
                for y in (-.15, .15):
                    m.cyl(.022, .018, x - .009, y, .023, 'x', 'rubber', '#101218', .004, 12, bottom=True)
    # low felt screen in the middle with a rail for notes
    m.box(1.78, .026, .34, 0, 0, T + .004, 'fabric', NEWS, .010, 2)
    for x in (-.89, .89):
        m.box(.014, .034, .35, x, 0, T, 'metal', STEEL, .003)
    m.box(1.79, .032, .008, 0, 0, T + .342, 'metal', STEEL, .002)
    for side in (0, 1):
        with m.at(rz=180 * side):
            z = T
            with m.at(.02, -.095, z):
                _monitors(m, (uv(0, 440 * side), uv(768, 440 * side)), .50, .292, .385)
            keyboard(m, -.03, -.335, z, 1 - side * 3, '#2a2e3b', '#3a4052') if side else keyboard(m, .03, -.335, z, -1)
            mouse(m, .34, -.335, z, -6, '#2a2e3b' if side else '#f4f5fb'); m.box(.20, .17, .002, .345, -.335, z - .0008, 'rubber', '#3a4052', .0005)
            desklamp(m, -.83, -.10, z, 62 if side else 50, (NEWS, '#3fb6a8')[side]); deskphone(m, .74, -.17, z, -16, region(0, 880, 256, 128, 1536, 1120)); m.mug(-.44, -.19, z, ('#f4f5fb', '#3fb6a8')[side], 120)
            notebook(m, -.44, -.345, z, 9, (CORAL, BLUE)[side], True, side); reportermic(m, .56, -.345, z, (-20, 40)[side], (NEWS, TEAL)[side])
            newspaper(m, -.72, -.325, z, 12 - side * 22, pg(side)); newspaper(m, -.705, -.318, z + .0066, -4 + side * 15, pg(1 - side), .96)
            m.paper(.18, .25, .80, -.345, z, -8, seed=side + 3)
            # notes and a picture against the felt
            for i, cc in enumerate(('#ffe27a', '#9fe6de', '#ff9fc9')):
                m.note(.60 + i * .065, -.0145, z + .285 - .03 * (i % 2), '-y', cc, .050, 6 - i * 6)
            m.quad(.155, .100, -.70, -.0140, z + .25, '-y', 'art', region(20, 138, 232, 162, 1024, 640), spin=-3)
            for q in (-.765, -.64):
                m.cyl(.006, .006, q, -.014, z + .288, '-y', 'satin', CORAL, .002, 10)
            with m.at(.02, -.68, 0, rz=(176, 184)[side]):
                m.chair(('#3c6fb0', '#d9803a')[side])
    m.place('place_seat1', .02, -.68, 0, 180); m.place('place_seat2', -.02, .68, 0, 0)
    m.look.screen = tex.save('newsdesk_screen', s.a, 90); m.look.art = tex.save('newsdesk', c.a, 90)


def _wallclock(m, x, y, z, hour, minute, c, r=.115):
    with m.face(x, y, z, '-y'):
        m.cyl(r, .026, 0, 0, 0, 'z', 'dark', GRAPH, .005, 40); m.lathe([(r * .92, .0264), (0, .0264)], 0, 0, 0, 'z', 'art', n=40, uv='flat'); m.ring(r * .93, r * .060, 0, 0, .028, 'z', 'satin', c, 44, 7)
        for a, l, w in ((hour * 30 + minute / 2, .46, .010), (minute * 6, .70, .007)):
            with m.at(rz=-a):
                m.box(w, r * (l + .12), .003, 0, r * (l - .12) / 2, .029, 'dark', '#15171f', .001)
        with m.at(rz=-200):
            m.box(.0025, r * .88, .002, 0, r * .30, .033, 'satin', CORAL, 0)
        m.cyl(.008, .009, 0, 0, .028, 'z', 'satin', CORAL, .002, 14)


def make_newswall(m):
    s = tex.Canvas(1536, 1312, '#0b1626'); c = tex.Canvas(256, 256, '#f4f5fb'); m.look.glow = '#ff9a3c'; m.look.glow_k = 1.3; V = lambda i, j: region(i * 512, j * 300, 512, 288, 1536, 1312)
    broadcast(s, 0, 0, 512, 288, 0); worldmap(s, 512, 0, 512, 288); weather(s, 1024, 0, 512, 288); charts(s, 0, 300, 512, 288); broadcast(s, 512, 300, 512, 288, 1); wires(s, 1024, 300, 512, 288, 1)
    c.circ(128, 128, 126, '#f4f5fb')
    for i in range(60):
        t = math.radians(i * 6); k = .80 if i % 5 else .70; c.line(128 + math.sin(t) * 112, 128 - math.cos(t) * 112, 128 + math.sin(t) * 126 * k, 128 - math.cos(t) * 126 * k, 2.5 if i % 5 else 7, INK)
    f = -.02
    # frame: two uprights on wheeled feet, three cross rails, shelf with boxes below
    for x in (-.66, .66):
        m.box(.050, .050, 2.06, x, .10, .10, 'dark', GRAPH, .006, 1); m.box(.055, .84, .050, x, 0, .070, 'dark', GRAPH, .010, 1)
        for y in (-.35, .35):
            m.cyl(.030, .024, x - .012, y, .030, 'x', 'rubber', '#101218', .005, 16, bottom=True); m.box(.036, .05, .012, x, y, .060, 'metal', '#8d94a4', .003)
        m.tube([(x, -.25, .11), (x, .08, .50)], .012, 'dark', GRAPH, 8); m.quad(.006, 1.5, x, .0745, 1.10, '-y', 'dark', c='#05060a')
    for z in (.50, 1.02, 1.42, 1.86):
        m.box(1.70 if z > .6 else 1.32, .035, .045, 0, .075, z, 'dark', '#2f3444', .004)
    m.box(1.34, .36, .022, 0, .04, .340, 'birch', '#ffffff', .003); m.box(1.36, .012, .030, 0, -.144, .336, 'metal', STEEL, .002)
    # six displays with arms behind them
    W, H = .622, .356
    for j in range(2):
        for i in range(3):
            x, z = (i - 1) * .634, 1.545 - j * .370
            with m.at(x, f - .03, z):
                m.monitor(W, H, V(i, j), 0, '#1a1c26', .006, .030)
            m.box(.14, .050, .14, x, .035, z - .07, 'dark', '#3a3f4f', .003)
            for q in (-.05, .05):
                m.screw(x + q, .0605, z + .05, 'y', .004)
            m.plug(x + .10, .018, z - .06, 'y', 'iec', '#8d94a4')
            m.cable([(x + .10, .034, z - .06), (x + .10, .075, z - .12), (x + .04, .105, 1.03), (x * .6, .12, .75), (x * .4 + .02, .13, .50), (x * .3, .10, .375)], .0045, ('#15171f', BLUE, '#15171f', NEWS, '#15171f', TEAL)[i + j * 3], 6, 4)
    # ticker: lit strip with dark dashes that run along it
    zt = .895; m.box(1.90, .060, .115, 0, f - .012, zt, 'dark', BLACK, .008, 1); m.box(1.84, .006, .074, 0, f - .0435, zt + .0205, 'Glow', b=.001); x = -.895; i = 0
    while x < .84:
        w = (.10, .055, .13, .035, .085, .15, .06)[i % 7]; gap = .018 if i % 5 else .060; w = min(w, .905 - x); m.box(w, .0012, .026, x + w / 2, f - .0469, zt + .0445, 'glossdark', '#2a1605', 0, skip='y')
        if i % 5 == 4:
            m.cyl(.011, .0012, x + w + .030, f - .0466, zt + .0575, '-y', 'satin', CORAL, 0, 14)
        x += w + gap; i += 1
    for x in (-.94, .94):
        m.box(.016, .064, .121, x, f - .012, zt - .003, 'metal', STEEL, .003)
    # three clocks in a row above, each with a name plate without a name
    m.box(1.46, .030, .290, 0, .062, 1.862, 'dark', '#2b3042', .010, 1)
    for k, (x, hh, mm, cc) in enumerate(((-.47, 10, 9, TEAL), (0, 4, 9, NEWS), (.47, 7, 9, PINK))):
        _wallclock(m, x, .047, 2.015, hh, mm, cc); m.box(.16, .008, .024, x, .043, 1.870, 'metal', STEEL, .002)
        for q, w in ((-.030, .040), (.028, .052)):
            m.quad(w, .007, x + q, .0385, 1.882, '-y', 'dark', c='#14161e')
    # on the shelf: picture mixer, player, power strip, loops of cable; remote control
    m.box(.44, .28, .088, -.36, .05, .363, 'dark', '#1b1e28', .004); m.box(.43, .006, .078, -.36, -.092, .368, 'metal', '#5b6170', .002)
    for i in range(6):
        m.led(-.54 + i * .018, -.095, .425, '-y', .004, ('green', 'green', 'teal', 'amber', 'green', 'off')[i]); m.box(.040, .004, .022, -.535 + i * .050, -.096, .380, 'Led' if i == 2 else 'dark', '#4a5064', .002, led='teal')
    m.knob(-.19, -.095, .408, '-y', .018, .016, BLACK, NEWS, 20, 40); m.box(.30, .24, .055, .10, .05, .363, 'dark', '#2a2e3b', .004); m.vents(.18, .03, .06, -.0702, .391, 5); m.led(.215, -.0705, .390, '-y', .004, 'blue')
    from desks import socket_strip
    socket_strip(m, .47, .0, .363, 90, 4, '#2a2e3b', (0, 1, 3)); m.coil(.33, .06, .363, .055, .0045, 4, BLUE)
    m.cable([(.47, .12, .385), (.50, .26, .36), (.52, .30, .10), (.50, .32, .012), (.38, .38, .008)], .006)
    m.look.screen = tex.save('newswall_screen', s.a, 90); m.look.art = tex.save('newswall', c.a, 92)


def tub(m, c, base='#22252f', seat=.46, wood=False):
    """Low round chair, at the origin, its back towards +Y; the back wraps round the seat."""
    if wood:
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.tube([(sx * .13, sy * .12, seat - .07), (sx * .205, sy * .20, .010)], [.018, .012], 'oak', '#ffffff', 10); m.cyl(.0125, .012, sx * .206, sy * .201, 0, mat='rubber', c='#101218', n=10, bottom=True)
        m.cyl(.17, .020, z=seat - .085, mat='dark', c=base, n=20)
    else:
        for i in range(4):
            a = math.radians(45 + i * 90); m.tube([(0, 0, .050), (math.cos(a) * .15, math.sin(a) * .15, .042), (math.cos(a) * .255, math.sin(a) * .255, .020)], [.022, .018, .012], 'chrome', '#c6cbd6', 8, flat=1.5); m.cyl(.015, .012, math.cos(a) * .252, math.sin(a) * .252, 0, mat='rubber', c='#101218', n=10, bottom=True)
        m.cyl(.020, seat - .12, z=.045, mat='chrome', c='#c6cbd6', n=14); m.cyl(.11, .020, z=seat - .09, mat='dark', c=base, n=18)
    m.lathe([(0, -.072), (.185, -.070), (.215, -.045), (.222, -.015), (.208, .006), (.16, .014), (0, .018)], 0, -.01, seat, mat='fabric', c=c, n=26, sharp=70)

    def f(u, v):
        a = (u * 2 - 1); e = min(1, (1 - abs(a)) * 9) ** .5; t = math.radians(a * 112); hi = .085 + .245 * (.5 + .5 * math.cos(t * 1.25)) ** .8; th = .021 * (.45 + .55 * e); q = v * 2
        if q < .8:
            o, z = 1, q / .8
        elif q > 1.2:
            o, z = -1, (2 - q) / .8
        else:
            o, z = math.cos((q - .8) / .4 * math.pi), 1
        up = th * math.sin(max(0, min(1, (q - .8) / .4)) * math.pi); r = .232 + .035 * z * (.5 + .5 * math.cos(t)) + o * th; return (math.sin(t) * r, .005 + math.cos(t) * r, seat - .055 + z * (hi + .055) + up)
    m.surf(f, 22, 16, 'fabric', c, (5, 3))
    m.tube([tuple(f(i / 22, .5)) for i in range(1, 22)], .0035, 'fabric', '#15171f', 5, caps=False)


def cans(m, x, y, z, rz=0, c=TEAL):
    """Headphones that lie flat on a table."""
    with m.at(x, y, z, rz=rz):
        P = [(math.cos(math.radians(a)) * .078, math.sin(math.radians(a)) * .092, .026) for a in range(-12, 193, 12)]; m.tube(P, .0062, 'leather', '#22252f', 8, flat=1.9)
        for s in (-1, 1):
            with m.at(s * .078, -.030, .030, rz=s * 8):
                ax = 'x' if s > 0 else '-x'; m.lathe([(.031, -.002), (.033, .006), (.030, .020, 1), (.020, .025), (0, .025)], 0, 0, 0, ax, 'dark', '#1c1f29', 20); m.ring(.024, .0085, -s * .004, 0, 0, 'x', 'leather', '#2a2d38', 20, 7); m.cyl(.015, .002, s * .0245, 0, 0, ax, 'satin', c, .0006, 16); m.bar((0, .028, 0), (0, .040, -.002), .004, 'chrome', '#c6cbd6', 6)


def _arm_mic(m, c, turn=0):
    """Podcast microphone on a low arm: clamp at the origin, the capsule about half a metre above, over -Y."""
    m.box(.050, .060, .012, 0, 0, 0, 'dark', BLACK, .003); m.cyl(.015, .050, z=.010, mat='metal', c='#aab0bc', n=14); A, B, C = (0, 0, .070), (0, .085, .265), (0, -.165, .355)
    for p, r in ((A, .015), (B, .017), (C, .012)):
        m.cyl(r, .036, -.018, p[1], p[2], 'x', 'dark', GRAPH, .002, 14, bottom=True); m.cyl(r * .55, .042, -.021, p[1], p[2], 'x', 'satin', c, .001, 10, bottom=True)
    for p, q in ((A, B), (B, C)):
        for s in (-.0095, .0095):
            m.bar((s, p[1], p[2]), (s, q[1], q[2]), .0042, 'metal', '#8d94a4', 7)
    m.cable([(0, .012, .03), (0, .030, .08), (0, .105, .25), (0, .085, .292), (0, -.08, .342), (0, -.150, .372), (0, -.112, .318), (0, -.140, .288)], .0024, n=5, soft=3)
    m.tube([(0, -.165, .350), (0, -.180, .325)], .006, 'chrome', '#c6cbd6', 8); m.ring(.030, .0032, 0, -.185, .290, '-y', 'dark', GRAPH, 20, 6)
    with m.at(0, -.185, .290, rx=-10):
        m.lathe([(0, 0), (.014, 0, 1), (.018, .003), (.0225, .014), (.0225, .075), (.0225, .085)], 0, .060, 0, '-y', 'dark', '#1b1e28', 18); m.ring(.0228, .0026, 0, -.018, 0, '-y', 'satin', c, 20, 6); m.lathe([(.022, 0), (.0285, .004), (.0305, .016), (.0300, .038), (.024, .054), (.010, .061), (0, .061)], 0, -.022, 0, '-y', 'rubber', '#1f2129', 18, sharp=70)
    m.led(0, -.0305, .006, '-y', .003, 'red')


def make_podcast(m):
    T = .73; R = .50; s = tex.Canvas(1024, 448, '#0a0f1e'); c = tex.Canvas(1024, 512, '#1b1e29'); m.look.glow = '#ffd9a0'; cols = (CORAL, TEAL, AMBER, VIOLET)
    for i in range(4):
        s.rect(8, 8 + i * 78, 744, 70, '#121a2e', 10); s.rect(8, 8 + i * 78, 10, 70, cols[i], 4); s.wave(30, 14 + i * 78, 700, 58, cols[i], i + 2, 6, 4, .62, '#26304c')
    s.rect(30 + 700 * .62, 4, 4, 316, '#f4f5fb'); _meters(s, 764, 8, 252, 310, 4, 1.7); s.rect(8, 328, 1008, 112, '#121a2e', 10); s.circ(60, 384, 30, CORAL); s.label(110, 362, 260, 42, '#f4f5fb', .95, 2)
    for i in range(6):
        s.rect(520 + i * 82, 346, 70, 76, (TEAL, '#26304c', AMBER, '#26304c', PINK, '#26304c')[i], 12)
    # rug, table on a turned foot, dark inlay and a round cable well
    m.lathe([(.985, 0), (.985, .006, 1), (.978, .009), (.90, .009)], mat='fabric', c='#2b3a52', n=56); m.lathe([(.90, .009), (.86, .0092)], mat='fabric', c=CORAL, n=56); m.lathe([(.86, .0092), (.82, .0092)], mat='fabric', c='#e8dcc4', n=56); m.lathe([(.82, .0092), (0, .0092)], mat='fabric', c='#34465f', n=56)
    zr = .009; m.lathe([(0, zr), (.30, zr), (.305, zr + .010, 1), (.29, zr + .018), (.10, zr + .034), (.075, zr + .070), (.070, T - .14), (.095, T - .070), (.17, T - .036), (.17, T - .034)], mat='dark', c=GRAPH, n=40, sharp=50)
    m.lathe([(0, T - .036), (R - .035, T - .036), (R - .004, T - .020), (R, T - .012, 1), (R - .004, T - .002), (R - .012, T)], mat='walnut', c='#ffffff', n=64); m.lathe([(R - .012, T), (.36, T)], mat='walnut', c='#ffffff', n=64); m.lathe([(.36, T), (.36, T + .001), (.13, T + .001)], mat='leather', c='#22252f', n=48); m.ring(.36, .0022, z=T, mat='chrome', c='#d9b46a', n=56, m=5)
    m.ring(R - .035, .0042, z=T - .0345, mat='Led', n=64, m=5, led='teal')
    # middle: recorder with four faders and a display, lamp above it
    with m.at(0, 0, T + .001):
        m.cyl(.128, .010, mat='dark', c='#15171f', n=40)
        with m.at(0, 0, .010, rz=-45):
            m.prism([(-.095, 0), (-.095, .020), (.095, .052), (.095, 0)], .20, -.10, 0, 0, 'dark', '#1b1e28', .004, 'x', sharp=20)
            with m.at(0, 0, .0362, rx=math.degrees(math.atan2(.032, .19))):
                p = Panel(m, c, 4, 4, .192, .186, 2400); m.quad(.192, .186, 0, 0, .0004, 'z', 'art', p.uv())
                with m.at(z=.0005):
                    m.box(.176, .068, .002, 0, .050, 0, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.168, .060, 0, .050, .0024, 'z', 'Screen', region(0, 0, 1024, 366, 1024, 448))
                    for i in range(4):
                        x = -.072 + i * .030; p.print_rect(x, -.038, .027, .100, '#262b38', .002); p.knob(x, -.002, .0062, .010, '#15171f', cols[i], -60 + i * 40); p.fader(x, -.042, .050, (.7, .62, .8, .55)[i], cols[i], .012, '#ffffff'); p.button(x, -.079, .020, .010, '#3a3f50', 'red' if i < 2 else 'green', .003)
                    for i in range(2):
                        for j in range(4):
                            p.button(.054 + i * .024, .002 - j * .022, .020, .017, '#3a3f50', ('teal', 'amber', 'blue', None, 'red', None, 'green', 'white')[i * 4 + j], .004)
    with m.at(0, 0, T + .011):
        # lamp stands behind the recorder and lights the whole table
        m.cyl(.010, .36, -.085, -.085, 0, mat='chrome', c='#d9b46a', n=12); m.tube([(-.085, -.085, .355), (-.060, -.060, .395), (0, 0, .405)], .008, 'chrome', '#d9b46a', 10, 4); m.lathe([(.105, .300), (.100, .335), (.070, .385), (.030, .405), (0, .408)], mat='satin', c='#e9e4d8', n=32, sharp=60); m.lathe([(0, .398), (.028, .394), (.066, .376), (.095, .333), (.102, .301)], mat='paper', c='#fff6e0', n=32, sharp=60); m.ball(.034, z=.335, mat='Glow', n=16)
    for i in range(4):
        a = 45 + i * 90; t = math.radians(a)
        with m.at(0, 0, 0, rz=a - 270):
            # the guest of this side sits at local -Y and looks at the middle
            with m.at(.115, -.255, T + .0012, rz=-14):
                _arm_mic(m, cols[i])
            m.cable([(.115, -.215, T + .006), (.09, -.17, T + .004), (.05, -.13, T + .006)], .0028, n=5, soft=3); cans(m, -.155, -.345, T + .001, 24 + i * 9, cols[i])
            if i % 2:
                m.mug(-.02, -.275, T + .001, ('#f4f5fb', '#3fb6a8', '#f4f5fb', '#ffb057')[i], 60)
            else:
                m.lathe([(.024, 0), (.027, .09, 1), (.0255, .091), (.0235, .006), (0, .006)], -.02, -.275, T + .001, mat='Glass', n=16); m.lathe([(0, .004), (.0235, .004), (.0248, .060), (0, .060)], -.02, -.275, T + .001, mat='satin', c='#a9d8e6', n=14)
            m.box(.105, .148, .002, .02, -.395, T + .0002, 'paper', '#fbfaf5', 0, rot=(0, 0, 5 - i * 4))
            with m.at(.02, -.395, T + .0024, rz=5 - i * 4):
                for k in range(6):
                    m.quad(.075 - (k * 31 + i * 17) % 28 * .001, .004, -.004, .050 - k * .018, .0002, 'z', 'paper', c=cols[i] if k == 0 else '#7884a8')
            with m.at(0, -.735, .009, rz=180):
                tub(m, ('#d9574f', '#2f9d92', '#d99a3c', '#7d66c4')[i])
        m.place('place_seat%d' % (i + 1), math.cos(t) * .735, math.sin(t) * .735, .009, a - 90)
    m.look.screen = tex.save('podcast_screen', s.a, 92); m.look.art = tex.save('podcast', c.a, 92)


def make_planboard(m):
    import random
    r = random.Random(8); c = tex.Canvas(1536, 1000, '#f7f8fb'); BW, BH, zb = 1.64, 1.02, .82; cols = (CORAL, '#2fa89c', '#e0902a', '#3c7fd0', '#8a66d0', '#4f9f55')

    def scribble(x, y, w, h, q, t=4, seed=0):
        """A word written by hand: loops that are nobody's letters."""
        g = random.Random(seed); P = [(x, y + h / 2)]; X = x
        while X < x + w:
            X += h * (.22 + .22 * g.random()); P.append((X, y + h * (g.random() * .9 + .05 if len(P) % 2 else .5 + .4 * g.random())))
        for a, b in zip(P, P[1:]):
            c.line(*a, *b, t, q, .9)

    def hand(x0, y0, x1, y1, t, q, seed=0):
        g = random.Random(seed); n = 8; P = [(x0 + (x1 - x0) * i / n + g.uniform(-1.6, 1.6), y0 + (y1 - y0) * i / n + g.uniform(-1.6, 1.6)) for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            c.line(*a, *b, t, q, .9)
    # front: week plan drawn with markers
    scribble(40, 26, 420, 50, INK, 7, 1); hand(40, 92, 470, 90, 5, CORAL, 2); x0, y0, cw, ch = 130, 130, 250, 142
    for i in range(6):
        hand(x0 + i * cw, y0 - 20, x0 + i * cw, y0 + 5 * ch + 30, 4, '#56618a', i + 3)
    for j in range(6):
        hand(30, y0 + 30 + j * ch, x0 + 5 * cw, y0 + 30 + j * ch, 4, '#56618a', j + 20)
    for i in range(5):
        scribble(x0 + i * cw + 40, y0 - 18, 150, 34, INK, 5, i + 40)
    for j in range(5):
        scribble(36, y0 + 78 + j * ch, 70, 34, '#56618a', 4, j + 60)
    for i in range(5):
        for j in range(5):
            k = (i * 7 + j * 5) % 9; X, Y = x0 + i * cw + 16, y0 + 46 + j * ch; q = cols[(i + j * 2) % 6]
            if k < 5:
                c.rect(X, Y, cw - 34, 52 + 44 * (k % 2), q, 12, .28); c.frame(X, Y, cw - 34, 52 + 44 * (k % 2), 4, q, 12, .9); scribble(X + 16, Y + 12, 120 + k * 14, 26, INK, 4, i * 9 + j)
                if k % 2:
                    scribble(X + 16, Y + 54, 150, 22, '#56618a', 3, i * 9 + j + 100)
            elif k == 6:
                scribble(X + 10, Y + 20, 160, 28, q, 5, i + j * 11); hand(X + 6, Y + 58, X + 180, Y + 58, 4, q, i)
            elif k == 7:
                for a in range(5):
                    t = a * 1.2566 * 2 - 1.57; u = (a + 1) * 1.2566 * 2 - 1.57; c.line(X + 60 + math.cos(t) * 34, Y + 46 + math.sin(t) * 34, X + 60 + math.cos(u) * 34, Y + 46 + math.sin(u) * 34, 5, AMBER)
    P = [(690, 560), (740, 640), (850, 668), (930, 640)]
    for a, b in zip(P, P[1:]):
        c.line(*a, *b, 7, CORAL)
    c.line(930, 640, 900, 632, 7, CORAL); c.line(930, 640, 912, 668, 7, CORAL); c.ring(1100, 320, 92, 6, CORAL); c.ring(1104, 322, 98, 4, CORAL, .7)
    # wheeled frame
    for x in (-.87, .87):
        m.box(.046, .030, zb + BH + .02 - .10, x, 0, .10, 'dark', GRAPH, .006, 1); m.box(.050, .66, .042, x, 0, .072, 'dark', GRAPH, .010, 1); m.cyl(.024, .050, x + (.018 if x < 0 else -.068), 0, zb + BH / 2, 'x', 'dark', '#2a2e3b', .004, 18, bottom=True); m.knob(x * 1.026, 0, zb + BH / 2, 'x' if x > 0 else '-x', .026, .030, '#15171f', NEWS, 16)
        for y in (-.29, .29):
            for q in (-.013, .013):
                m.cyl(.034, .014, x + q - .007, y, .034, 'x', 'rubber', '#101218', .005, 18, bottom=True)
            m.box(.030, .05, .020, x, y, .055, 'metal', '#8d94a4', .004); m.box(.020, .034, .008, x, y - .03, .066, 'satin', CORAL, .002)
    m.bar((-.86, 0, .30), (.86, 0, .30), .016, 'dark', GRAPH, 12)
    # board: white steel in an aluminium edge, a tray along the foot
    m.box(BW, .020, BH, 0, 0, zb, 'satin', '#f4f5fb', .001, faces={'-y': ('art', (0, 0, 1, 1))})
    for z in (zb - .012, zb + BH - .012):
        m.box(BW + .03, .034, .026, 0, 0, z, 'metal', STEEL, .004)
    for x in (-BW / 2, BW / 2):
        m.box(.026, .034, BH, x, 0, zb, 'metal', STEEL, .004)
        for z in (zb - .014, zb + BH - .016):
            m.box(.046, .040, .032, x, 0, z, 'dark', BLACK, .006, 1)
    f = -.0105; m.box(1.10, .075, .006, 0, f - .042, zb - .020, 'metal', STEEL, .002); m.box(1.10, .004, .016, 0, f - .078, zb - .020, 'metal', STEEL, .001); zt = zb - .014
    for i, q in enumerate((CORAL, '#2fa89c', '#15171f', '#3c7fd0', '#4f9f55')):
        x = -.44 + i * .105; y = f - .040 + .010 * (i % 2); m.cyl(.0085, .085, x, y, zt + .0085, 'x', 'satin', '#f4f5fb', .001, 12, bottom=True); m.cyl(.0092, .032, x + .085, y, zt + .0085, 'x', 'satin', q, .002, 12, bottom=True); m.cyl(.0090, .006, x - .006, y, zt + .0085, 'x', 'satin', q, .001, 12, bottom=True)
    m.box(.13, .050, .018, .20, f - .042, zt, 'satin', '#2b3a66', .004); m.box(.13, .050, .014, .20, f - .042, zt + .018, 'fabric', '#56618a', .003); m.lathe([(0, 0), (.018, 0), (.018, .11), (.010, .125), (.010, .150, 1), (0, .152)], .36, f - .042, zt, mat='satin', c='#7cc4e8', n=16)
    # notes, magnets, cards and photos; a red thread between three of them
    S = lambda X, Y: ((X / 1536 - .5) * BW, zb + (1 - Y / 1000) * BH)
    for i, (X, Y, q) in enumerate(((1458, 150, '#ffe27a'), (1452, 240, '#ff9fc9'), (1462, 330, '#9fe6de'), (560, 420, '#ffe27a'), (1290, 560, '#ffe27a'), (1000, 760, '#9fe6de'), (270, 690, '#ff9fc9'), (760, 210, '#9fe6de'), (1458, 610, '#ffc59a'), (1454, 700, '#ffe27a'), (520, 830, '#ffc59a'), (1120, 830, '#ff9fc9'))):
        x, z = S(X, Y); m.note(x, f - .0002, z, '-y', q, .076, (5, -6, 3, -4, 7, -3)[i % 6])
    for i, (X, Y) in enumerate(((240, 230), (760, 176), (1120, 500), (640, 690), (1440, 860), (860, 340), (330, 480))):
        x, z = S(X, Y); m.cyl(.0135, .009, x, f, z, '-y', 'satin', cols[i % 6], .003, 16)
    K = [(1330, 410), (1090, 640), (1290, 780)]
    for i, (X, Y) in enumerate(K):
        x, z = S(X, Y); m.quad(.118, .088, x, f - .0010, z, '-y', 'paper', c='#ffffff', spin=(-5, 4, -3)[i])
        with m.face(x, f - .0016, z, '-y'), m.at(rz=(-5, 4, -3)[i]):
            m.quad(.104, .062, 0, .006, 0, 'z', 'paper', c=('#5fa8c8', '#d9a066', '#6f9f6a')[i]); m.quad(.104, .022, 0, -.014, .0003, 'z', 'paper', c=('#3f6f58', '#7a4a3a', '#3c5a48')[i]); m.cyl(.008, .0006, .026, .018, .0003, 'z', 'paper', '#fff2c8', 0, 12)
        m.cyl(.010, .009, x, f, z + .044, '-y', 'satin', CORAL, .002, 14)
    Q = [S(*k) for k in K]
    for a, b in zip(Q, Q[1:]):
        m.bar((a[0], f - .006, a[1] + .044), (b[0], f - .006, b[1] + .044), .0013, 'satin', '#d8322e', 5)
    # back: a mind map in relief, drawn with flat strips
    b = .0107; R = [(0, 1.36, .15, .07, CORAL), (-.50, 1.62, .11, .05, '#2fa89c'), (.52, 1.60, .12, .05, '#3c7fd0'), (-.55, 1.12, .12, .05, '#e0902a'), (.50, 1.08, .11, .05, '#8a66d0')]
    for i, (x, z, w, h, q) in enumerate(R):
        with m.face(x, b, z, 'y'):
            P = [(math.cos(a / 24 * 6.2832) * w, math.sin(a / 24 * 6.2832) * h, 0) for a in range(25)]; m.tube(P, .0028, 'satin', q, 4, caps=False, flat=.3)
            for k in range(2):
                m.quad(w * (1.1 - .4 * k), .008, 0, .012 - k * .026, .0004, 'z', 'satin', c=INK)
        if i:
            m.bar((math.copysign(.14, x), b, 1.36 + (z - 1.36) * .25), (x - math.copysign(w, x), b, z - (z - 1.36) * .12), .0024, 'satin', '#56618a', 4)
    m.look.art = tex.save('planboard', c.a, 90)


def make_phonebooth(m):
    W, D, H = .98, .86, 2.14; c1 = '#2c3344'; felt = '#3f7f86'; m.look.glow = '#ffe6bd'; m.look.glass = ('#dceff2', .07); s = tex.Canvas(256, 384, '#0a0f1e'); s.rect(0, 0, 256, 60, CORAL); s.circ(40, 30, 13, '#ffffff'); s.label(70, 20, 150, 20, '#ffffff', .95, 2); s.wave(14, 80, 228, 110, TEAL, 4, 6, 4); _meters(s, 14, 210, 228, 90, 12, 1); s.rect(14, 316, 228, 52, '#1d4a52', 12); s.label(40, 334, 170, 16, '#f4f5fb', .9, 6)
    with m.at(0, .065, 0):
        # floor with a carpet, three padded walls, ring roof with a glass middle so the inside can be seen from above
        for x in (-.42, .42):
            for y in (-.36, .36):
                m.cyl(.028, .020, x, y, 0, mat='rubber', c='#101218', n=14, bottom=True)
        m.box(W, D, .070, 0, 0, .018, 'dark', BLACK, .008, 1); m.box(W - .14, D - .10, .008, 0, 0, .086, 'fabric', '#56618a', .002); zf = .092
        for x in (-1, 1):
            m.box(.060, D, H - .20, x * (W / 2 - .030), 0, .088, 'plastic', c1, .010, 2)
            for k in range(4):
                m.box(.020, D - .16, .405, x * (W / 2 - .067), .035, .12 + k * .435, 'fabric', felt if k != 1 else '#4a929a', .009, 1)
            for i in range(9):
                m.box(.010, .030, 1.60, x * (W / 2 + .0005), -.32 + i * .080, .25, 'oak', '#ffffff', .003, skip='-x' if x > 0 else 'x')
        m.box(W - .11, .060, H - .20, 0, D / 2 - .030, .088, 'plastic', c1, .010, 2)
        for k in range(4):
            for j in range(2):
                m.box(.405, .020, .405, -.208 + j * .416, D / 2 - .068, .12 + k * .435, 'fabric', ('#4a929a', felt)[(k + j) % 2], .009, 1)
        z = H - .115
        for y in (-1, 1):
            m.box(W, .17, .115, 0, y * (D / 2 - .085), z, 'plastic', c1, .014, 2)
        for x in (-1, 1):
            m.box(.17, D - .33, .115, x * (W / 2 - .085), 0, z, 'plastic', c1, .008, 1)
        m.quad(W - .33, D - .33, 0, 0, H - .030, 'z', 'Glass')
        P = [(x, y, z + .004) for x, y in rounded(W - .36, D - .36, .03, 4)]; m.tube(P + P[:1], .0075, 'Glow', n=6, caps=False)
        for i in range(3):
            m.box(.020, D - .34, .055, -.20 + i * .20, 0, H - .096, 'fabric', felt, .006, 1)
        m.cyl(.055, .012, .34, .34, H - .002, mat='dark', c=BLACK, n=24); m.fan(.045, .34, .34, H + .006, 'z', 7)
        # front: steel frame, glass door that stands ajar, lamp above it
        f = -D / 2 + .030
        for x in (-.405, .405):
            m.box(.050, .050, H - .20, x, f, .088, 'dark', BLACK, .006, 1)
        m.box(.28, .016, .060, 0, -D / 2 - .002, H - .088, 'dark', BLACK, .006, 1); m.box(.010, .006, .020, -.10, -D / 2 - .012, H - .068, 'Led', b=.002, led='green')
        for i in range(3):
            m.quad((.05, .03, .04)[i], .010, -.045 + i * .050, -D / 2 - .0104, H - .058, '-y', 'satin', c='#f4f5fb')
        with m.at(-.376, f - .004, 0, rz=-8):
            L = .745; zz, hh = .100, H - .225
            m.quad(L - .07, hh - .08, L / 2, -.004, zz + hh / 2, '-y', 'Glass'); m.quad(L - .07, hh - .08, L / 2, .004, zz + hh / 2, 'y', 'Glass')
            for x in (.018, L - .018):
                m.box(.036, .030, hh, x, 0, zz, 'dark', GRAPH, .005, 1)
            for q in (zz, zz + hh - .045):
                m.box(L - .07, .030, .045, L / 2, 0, q, 'dark', GRAPH, .005)
            for y in (-1, 1):
                m.tube([(L - .05, y * .010, .82), (L - .05, y * .046, .825), (L - .05, y * .046, 1.215), (L - .05, y * .010, 1.22)], .0095, 'chrome', '#d9b46a', 10, 3)
            for k in range(9):
                m.quad(.030 if k % 2 else .046, .018, .075 + k * .074, -.0058, 1.38, '-y', 'paper', c='#f4f5fb'); m.quad(.030 if k % 2 else .046, .018, .075 + k * .074, .0058, 1.38, 'y', 'paper', c='#f4f5fb')
            for q in (.30, 1.72):
                m.cyl(.010, .09, -.004, .010, q, mat='chrome', c='#c6cbd6', n=12)
        # inside: padded bench with a back, shelf with microphone and headphones, recorder on the wall
        m.box(.66, .34, .34, 0, .195, zf, 'plastic', c1, .008, 1); m.box(.68, .38, .085, 0, .175, zf + .335, 'fabric', NEWS, .034, 3, puff=.012, div=6); m.box(.66, .075, .44, 0, .325, .58, 'fabric', NEWS, .032, 3, puff=.014, div=6, rot=(-5, 0, 0))
        m.box(.17, .50, .026, .325, -.145, .80, 'oak', '#ffffff', .005); m.box(.022, .05, .10, .395, -.30, .70, 'dark', GRAPH, .003); m.box(.022, .05, .10, .395, .0, .70, 'dark', GRAPH, .003)
        with m.at(.335, -.05, .826, rz=-62, s=.92):
            m.cyl(.040, .010, mat='dark', c=BLACK, n=20); m.cyl(.006, .15, z=.008, mat='chrome', c='#c6cbd6', n=10); m.ring(.030, .003, 0, 0, .185, '-y', 'dark', GRAPH, 20, 6)
            with m.at(0, 0, .185, rx=-8):
                m.lathe([(0, 0), (.016, 0, 1), (.0215, .008), (.0215, .07)], 0, .050, 0, '-y', 'dark', '#1b1e28', 18); m.ring(.0222, .0024, 0, -.014, 0, '-y', 'satin', NEWS, 20, 6); m.lathe([(.021, 0), (.029, .006), (.030, .034), (.020, .052), (0, .056)], 0, -.018, 0, '-y', 'rubber', '#1f2129', 18, sharp=70)
            m.cable([(0, .052, .18), (0, .075, .12), (.02, .05, .01), (.06, .03, .004)], .0026, n=5)
        m.mug(.33, -.34, .826, '#3fb6a8', 200, .9); notebook(m, .322, -.215, .826, 84, CORAL, True, 2)
        with m.face(W / 2 - .078, -.15, 1.33, '-x'):
            m.box(.150, .225, .022, 0, 0, 0, 'dark', BLACK, .006, 1, skip='-z'); m.quad(.128, .192, 0, .004, .0224, 'z', 'Screen'); m.led(.060, -.103, .022, 'z', .003, 'red')
        m.tube([(W / 2 - .08, .06, 1.33), (W / 2 - .12, .06, 1.325), (W / 2 - .125, .06, 1.35)], .006, 'chrome', '#c6cbd6', 8)
        with m.at(W / 2 - .115, .06, 1.245, rx=90, rz=90, s=.9):
            cans(m, 0, 0, -.02, 0, NEWS)
        # lamp on a short arm against the other wall
        m.cyl(.035, .012, -W / 2 + .077, .05, 1.52, 'x', 'chrome', '#d9b46a', .003, 20); m.tube([(-W / 2 + .085, .05, 1.52), (-.30, .05, 1.53), (-.27, .05, 1.50)], .006, 'chrome', '#d9b46a', 8, 3); m.lathe([(.072, -.075), (.064, -.03), (.030, .0), (.010, .010), (0, .011)], -.27, .05, 1.49, mat='satin', c=NEWS, n=24, sharp=60); m.ball(.028, -.27, .05, 1.445, 'Glow', n=14)
        m.place('place_seat1', 0, .09, zf); m.look.screen = tex.save('phonebooth_screen', s.a, 92)


def make_ticker(m):
    s = tex.Canvas(1536, 1040, '#0a0f1e'); c = tex.Canvas(1024, 512, '#1b1e29'); m.look.glow = NEWS
    broadcast(s, 0, 0, 1536, 640, 1); newsbar(s, 0, 440, 1536, 200, 3)
    # operator picture: three lines of captions to pick from, colours, next line
    s.rect(0, 648, 768, 392, '#101728')
    for i in range(5):
        s.rect(14, 662 + i * 74, 500, 64, '#1d4a52' if i == 1 else '#18213a', 10); s.rect(14, 662 + i * 74, 12, 64, (CORAL, NEWS, TEAL, BLUE, AMBER)[i], 4); s.label(44, 678 + i * 74, 380, 16, '#f4f5fb', .9, i); s.label(44, 702 + i * 74, 260, 10, '#8f97b5', .9, i + 9)
    for i in range(6):
        s.rect(530 + (i % 2) * 116, 662 + (i // 2) * 84, 106, 74, (CORAL, NEWS, TEAL, BLUE, VIOLET, AMBER)[i], 10)
    s.rect(530, 916, 222, 110, CORAL, 14); s.circ(641, 971, 26, '#ffffff'); _meters(s, 784, 656, 300, 370, 8, 1); broadcast(s, 1100, 656, 430, 242, 0)
    # wheeled stand with a box of electronics
    for x in (-.25, .25):
        m.box(.050, .74, .045, x, .03, .070, 'dark', GRAPH, .010, 1)
        for y in (-.30, .36):
            for q in (-.012, .012):
                m.cyl(.034, .013, x + q - .0065, y, .034, 'x', 'rubber', '#101218', .005, 18, bottom=True)
            m.box(.028, .05, .020, x, y, .055, 'metal', '#8d94a4', .004)
    m.box(.56, .44, .64, 0, .08, .115, 'dark', '#262b38', .012, 2); f = .08 - .22
    m.box(.50, .008, .56, 0, f - .001, .150, 'dark', '#12141c', .003)
    for k, z in enumerate((.165, .262, .359)):
        m.box(.482, .010, .086, 0, f - .008, z, 'dark', ('#2f3547', '#232836', '#2f3547')[k], .002)
        for q in (-.225, .225):
            m.screw(q, f - .013, z + .043, '-y', .004)
    for i in range(6):
        m.box(.052, .006, .056, -.155 + i * .062, f - .015, .180, 'dark', '#1b1e28', .002); m.led(-.155 + i * .062, f - .018, .226, '-y', .003, ('green', 'green', 'blue', 'green', 'amber', 'green')[i])
    m.vents(.30, .050, -.06, f - .013, .305, 20, '-y', vertical=True); m.fan(.030, .165, f - .013, .305, '-y', 7)
    for i in range(14):
        m.led(-.19 + i * .019, f - .013, .418, '-y', .0045, ('green' if i < 9 else 'amber' if i < 11 else 'off'), True)
    m.knob(.125, f - .013, .402, '-y', .013, .014, BLACK, NEWS, 18, 30); m.knob(.175, f - .013, .402, '-y', .013, .014, BLACK, TEAL, 18, -60); m.box(.482, .006, .004, 0, f - .006, .462, 'Glow', b=.001)
    m.box(.482, .010, .20, 0, f - .008, .480, 'dark', '#232836', .002); m.tube([(-.07, f - .013, .59), (-.07, f - .032, .59), (.07, f - .032, .59), (.07, f - .013, .59)], .0055, 'chrome', '#8d94a4', 8)
    for s_ in (-1, 1):
        m.vents(.28, .14, s_ * .28, .08, .30, 8, 'x' if s_ > 0 else '-x'); m.tube([(s_ * .281, -.05, .66), (s_ * .315, -.05, .66), (s_ * .315, .20, .66), (s_ * .281, .20, .66)], .008, 'chrome', '#8d94a4', 8)
    # sloped operating panel: keyboard, coloured caption keys, jog wheel, small touch screen
    m.prism([(-.44, .775), (-.44, .800), (.02, .905), (.10, .905), (.10, .755), (-.10, .755)], .90, -.45, 0, 0, 'dark', '#1b1e28', .004, 'x', sharp=20); a = math.degrees(math.atan2(.105, .46))
    for q in (-1, 1):
        m.prism([(-.455, .768), (-.455, .808), (.02, .917), (.11, .917), (.11, .745), (-.10, .745)], .012, .45 if q > 0 else -.462, 0, 0, 'metal', STEEL, .003, 'x', sharp=20)
    m.box(.88, .030, .016, 0, -.452 + .0, .782, 'leather', '#15171f', .007, 1)
    with m.at(0, -.21, .8525, rx=a):
        p = Panel(m, c, 4, 4, .88, .450, 1100); m.quad(.88, .450, 0, 0, .0006, 'z', 'art', p.uv())
        with m.at(z=.0008):
            p.print_rect(-.175, -.060, .50, .27, '#232734', .006); p.print_rect(.265, 0, .33, .42, '#232734', .006); keyboard(m, -.175, -.105, 0, 0, '#2a2e3b', '#4a5168')
            for i in range(10):
                p.button(-.395 + i * .049, .004, .042, .024, '#3a3f50', ('red', 'amber', 'teal', 'blue', 'white', 'green', None, None, None, 'red')[i], .006); p.caption(-.395 + i * .049, .024, .030, seed=i)
            m.box(.42, .130, .006, -.215, .125, 0, 'glossdark', '#05060a', .002, skip='-z'); m.quad(.205, .104, -.317, .125, .0064, 'z', 'Screen', region(0, 648, 768, 392, 1536, 1040)); m.quad(.185, .104, -.110, .125, .0064, 'z', 'Screen', region(1100, 656, 430, 242, 1536, 1040))
            m.cyl(.056, .004, .265, -.085, 0, 'z', 'metal', '#8d94a4', .0015, 44); m.ring(.0535, .0018, .265, -.085, .004, 'z', 'Led', n=44, m=5, led='teal'); m.lathe([(.046, 0), (.046, .020, 1), (.043, .023), (.030, .023), (.026, .021), (0, .021)], .265, -.085, .004, 'z', 'metal', '#e0e3ea', 40); m.cyl(.009, .001, .292, -.073, .0265, 'z', 'dark', GRAPH, .0003, 14)
            for i in range(3):
                for j in range(3):
                    p.button(.170 + i * .040, .165 - j * .034, .034, .026, '#3a3f50', {(0, 0): 'green', (1, 1): 'amber', (2, 0): 'blue', (2, 2): 'red'}.get((i, j)), .006)
            p.fader(.318, .115, .130, .72, CORAL, .018, '#ffffff'); p.fader(.368, .115, .130, .45, '#c9ced8', .018, '#15171f'); m.box(.10, .030, .012, .265, -.180, 0, 'Led', b=.004, s=1, led='red')
    # wide screen on two posts
    for x in (-.20, .20):
        m.box(.045, .030, .40, x, .165, .74, 'metal', '#8d94a4', .004)
    zc = 1.315; m.box(.52, .020, .10, 0, .160, 1.08, 'dark', GRAPH, .004)
    with m.at(0, .115, zc):
        m.monitor(.94, .410, region(0, 0, 1536, 640, 1536, 1040), 4, '#1a1c26', .007, .034)
    m.box(.30, .030, .012, 0, .110, zc + .206, 'dark', BLACK, .004); m.lathe([(.016, 0), (.016, .020), (.011, .028), (0, .030)], 0, .110, zc + .217, mat='Led', n=18, led='red', sharp=60)
    for i, cc in enumerate(('#15171f', BLUE, NEWS)):
        m.cable([(-.06 + i * .06, .155, 1.22), (-.08 + i * .05, .215, 1.10), (-.05 + i * .04, .235, .92), (-.04 + i * .04, .325, .74), (-.04 + i * .04, .325, .40), (-.03 + i * .04, .300, .30)], .0055, cc, 7, 4)
    m.vents(.34, .30, 0, .300, .52, 10, 'y'); m.cable([(.16, .302, .25), (.16, .34, .20), (.17, .36, .05), (.14, .42, .008), (.02, .45, .008)], .006); m.mug(.40, .06, .906, '#f4f5fb', -30, .9); m.note(-.400, .0915 - .0, zc - .19, '-y', '#ffe27a', .06, 4)
    m.look.screen = tex.save('ticker_screen', s.a, 90); m.look.art = tex.save('ticker', c.a, 92)
