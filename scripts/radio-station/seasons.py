"""The year and the people: things outside the door per season, the Golden Wave award, medals, and a small object for every moment in the team."""
import math
import random
import tex
from kit import rounded
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN
from tech import BLACK, GRAPH, STEEL

WHITE = '#f1f3f7'; RED = '#d8323a'; GOLD = '#e2b04a'; SNOW = '#eef3fa'; WOOD = '#9a6a42'; ORANGE = '#f08a24'


def sheet(m, pts, t, mat, c, x=0, y=0, z=0, axis='-y', b=.002):
    m.prism(pts, t, x, y, z, mat, c, b, axis=axis)


def star(r, k=.45, n=5):
    return [((r if i % 2 == 0 else r * k) * math.sin(math.pi * i / n), (r if i % 2 == 0 else r * k) * math.cos(math.pi * i / n)) for i in range(2 * n)][::-1]


# --- outside, through the year ------------------------------------------------------------------------------------

def make_season_snowman(m):
    """Snowman with headphones, a scarf and a microphone of a carrot too many."""
    m.lathe([(0, .0), (.62, .0), (.50, .035), (.30, .06), (0, .07)], mat='matte', c=SNOW, n=30)
    m.ball(.40, 0, 0, .36, 'matte', SNOW, n=34, sq=(1, 1, .9)); m.ball(.29, 0, 0, .88, 'matte', SNOW, n=30, sq=(1, 1, .93)); m.ball(.205, 0, 0, 1.28, 'matte', SNOW, n=28)
    for s in (-1, 1):
        m.ball(.024, s * .07, -.185, 1.335, 'glossdark', BLACK, n=12)
        m.tube([(s * .24, -.02, .95), (s * .42, -.05, 1.08), (s * .58, -.10, 1.10)], .014, 'matte', '#6b4a30', 8, 2); m.tube([(s * .50, -.07, 1.095), (s * .56, -.03, 1.19)], .009, 'matte', '#6b4a30', 7); m.tube([(s * .52, -.08, 1.10), (s * .60, -.17, 1.06)], .008, 'matte', '#6b4a30', 7)
        # headphones
        m.cyl(.072, .05, s * .195 - (.05 if s < 0 else 0), 0, 1.29, 'x', 'dark', GRAPH, n=26, b=.01); m.cyl(.05, .012, s * .25 - (.012 if s < 0 else 0), 0, 1.29, 'x', 'satin', TEAL, n=24, b=.003)
    m.tube([(math.sin(math.radians(a)) * .232, 0, 1.30 + math.cos(math.radians(a)) * .225) for a in range(-84, 85, 12)], .018, 'satin', TEAL, 10, 1)
    m.cyl(.030, .17, 0, -.19, 1.275, '-y', 'matte', '#ee7d2b', n=16, r2=.004, b=.002)
    for k in range(-3, 4):
        m.ball(.014, k * .032, -.178 - .006 * (3 - abs(k)), 1.185 + abs(k) ** 1.6 * .006, 'glossdark', BLACK, n=10)
    for z in (.78, .90, 1.01):
        m.ball(.020, 0, -.288 + abs(z - .89) * .25, z, 'glossdark', BLACK, n=12)
    m.ring(.165, .045, 0, 0, 1.115, 'z', 'fabric', CORAL, 30, 10); m.box(.10, .035, .34, .09, -.300, .76, 'fabric', CORAL, .012, rot=(4, 6, 0))
    for z in (.84, .92, 1.0):
        m.box(.102, .038, .026, .09 - (z - .92) * .1, -.301 - (.93 - z) * .07, z - .04, 'fabric', WHITE, .008, rot=(4, 6, 0))


def make_season_tree(m):
    """Christmas tree in a crate, with lights, balls and a star."""
    m.box(.52, .52, .36, 0, 0, 0, 'worn', '#b98a5a', .01)
    for z in (.05, .19):
        for s in (-1, 1):
            m.box(.56, .02, .10, 0, s * .27, z, 'oak', '#b0794a', .004); m.box(.02, .56, .10, s * .27, 0, z, 'oak', '#b0794a', .004)
    m.cyl(.24, .03, 0, 0, .35, mat='soil', c='#6b4b34', n=18); m.cyl(.05, .5, 0, 0, .34, mat='matte', c='#6b4a30', n=12)
    r = random.Random(4); tones = ('#2f6b41', '#35784a', '#2a613b')
    for k in range(7):
        z = .55 + k * .235; R = .70 * (1 - k / 7.6); n = 15 - k
        for i in range(n):
            a = 2 * math.pi * (i + .5 * (k % 2)) / n + r.uniform(-.05, .05); q = R * r.uniform(.92, 1.06)
            with m.at(0, 0, z, rz=math.degrees(a)):
                m.bar((.02, 0, .20), (q, 0, 0), .085 * (1 - k / 11), 'matte', tones[(i + k) % 3], 7, .010)
    m.bar((0, 0, 2.0), (0, 0, 2.42), .09, 'matte', tones[1], 9, .012)
    for i in range(46):
        t = i / 45; a = t * 2 * math.pi * 5.3; z = .62 + t * 1.62; R = .66 * (1 - (z - .5) / 1.98) + .045
        if i % 3 == 0:
            m.ball(.038, math.cos(a) * R, math.sin(a) * R, z, 'chrome' if i % 2 else 'satin', (CORAL, GOLD, TEAL)[i // 3 % 3], n=14)
        else:
            m.ball(.017, math.cos(a) * R, math.sin(a) * R, z, 'Led', '#ffffff', n=8, led='amber')
    sheet(m, star(.13), .03, 'chrome', GOLD, 0, .015, 2.47, b=.004)


def make_season_leaves(m):
    """Heap of autumn leaves with a rake in it."""
    r = random.Random(9); tones = ('#c9862a', '#b8502a', '#d9a63a', '#8f3a22', '#a8692c')
    m.lathe([(0, .0), (.50, .0), (.42, .07), (.27, .16), (.11, .215), (0, .22)], mat='matte', c='#a8652c', n=22)
    leaf = [(0, .06), (.022, .03), (.045, .025), (.028, -.005), (.03, -.035), (0, -.03), (-.03, -.035), (-.028, -.005), (-.045, .025), (-.022, .03)][::-1]
    for i in range(230):
        q = .78 * math.sqrt(r.random()); a = r.uniform(0, 360); z = (.245 - .43 * q + .035 * r.random()) if q < .52 else .004 + .004 * r.random()
        with m.at(math.cos(math.radians(a)) * q, math.sin(math.radians(a)) * q, z, rx=r.uniform(-28, 28) * (q < .5), ry=r.uniform(-28, 28) * (q < .5), rz=r.uniform(0, 360), s=r.uniform(.9, 1.5)):
            m.prism(leaf, .002, 0, 0, 0, 'matte', tones[r.randrange(5)], 0)
    with m.at(.20, .06, .17, ry=24, rx=-8):
        m.cyl(.014, 1.25, 0, 0, .10, mat='oak', c='#c79a68', n=12); m.cyl(.018, .09, 0, 0, .04, mat='metal', c='#6a7078', n=12)
        for k in range(-5, 6):
            m.tube([(0, 0, .07), (k * .024, 0, -.06), (k * .030, -.035, -.10)], .0035, 'satin', GREEN, 6, 1)


def make_season_tulips(m):
    """Wooden wheelbarrow-sized trough full of tulips."""
    m.box(1.0, .40, .30, 0, 0, .05, 'worn', '#a9794b', .012)
    for s in (-1, 1):
        m.box(.05, .44, .36, s * .49, 0, 0, 'oak', '#8f6238', .008)
        for z in (.08, .22):
            m.box(1.0, .02, .11, 0, s * .205, z, 'oak', '#b98853', .005)
    m.box(.92, .34, .02, 0, 0, .34, 'soil', '#6b4b34', .004); r = random.Random(3)
    for i in range(9):
        for j in range(3):
            x = -.40 + i * .10 + r.uniform(-.02, .02); y = -.11 + j * .11 + r.uniform(-.02, .02); h = .24 + r.uniform(0, .10); lx, ly = r.uniform(-.03, .03), r.uniform(-.03, .03); c = (CORAL, AMBER, PINK, WHITE, '#9a6ad6')[(i // 2 + j) % 5]
            m.tube([(x, y, .35), (x + lx * .4, y + ly * .4, .35 + h * .5), (x + lx, y + ly, .35 + h)], .006, 'matte', '#5f9a4a', 6, 1)
            with m.at(x + lx, y + ly, .35 + h):
                m.lathe([(.004, 0), (.026, .012), (.033, .034), (.027, .062), (.020, .074), (.012, .060), (0, .05)], mat='satin', c=c, n=9)
            for s in (-1, 1):
                with m.at(x, y, .35, rz=r.uniform(0, 360), ry=s * 16):
                    m.prism([(0, .17), (-.016, .06), (-.008, 0), (.008, 0), (.016, .06)], .003, 0, 0, 0, 'matte', '#4f8a3e', 0, axis='-y')


def make_season_deckchair(m):
    """Deckchair under a parasol, a paddling pool with a duck, and a portable radio."""
    with m.at(0, -.33, 0):
        # parasol
        m.cyl(.20, .05, -.30, .42, 0, mat='stone', c='#c9c6bf', n=24, b=.01); m.cyl(.020, 2.06, -.30, .42, .05, mat='oak', c='#e0c49a', n=12)
        for i in range(8):
            a, b = math.radians(i * 45), math.radians(i * 45 + 45); p = [(-.30 + math.cos(q) * .95, .42 + math.sin(q) * .95, 1.80) for q in (a, b)]; top = (-.30, .42, 2.12)
            mid = [tuple(top[k] * .45 + e[k] * .55 + (.035 if k == 2 else 0) for k in range(3)) for e in p]
            n = [(math.cos((a + b) / 2) * .3, math.sin((a + b) / 2) * .3, .95)] * 4; c = (CORAL, WHITE)[i % 2]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            for quad in ([top, mid[0], mid[1], top], [mid[0], p[0], p[1], mid[1]]):
                low = [(x, y, z - .012) for x, y, z in quad]; dn = [(-x, -y, -z) for x, y, z in n]
                m.add(quad[:3] if quad[0] == quad[3] else quad, n[:3] if quad[0] == quad[3] else n, uv[:3] if quad[0] == quad[3] else uv, [(0, 1, 2)] if quad[0] == quad[3] else [(0, 1, 2, 3)], 'fabric', c)
                m.add(low[:3] if quad[0] == quad[3] else low, dn[:3] if quad[0] == quad[3] else dn, uv[:3] if quad[0] == quad[3] else uv, [(2, 1, 0)] if quad[0] == quad[3] else [(3, 2, 1, 0)], 'fabric', c)
            m.bar(top, p[0], .006, 'metal', '#d5d8dd', 6)
        m.ball(.03, -.30, .42, 2.14, 'satin', CORAL, n=12)
        # deckchair
        with m.at(-.15, -.05, 0):
            for s in (-1, 1):
                m.bar((s * .27, -.46, .03), (s * .27, .44, .86), .017, 'oak', '#c79a68', 8); m.bar((s * .24, .36, .03), (s * .24, -.38, .44), .017, 'oak', '#c79a68', 8); m.bar((s * .27, .12, .56), (s * .25, .38, .05), .012, 'oak', '#c79a68', 8)
            for y, z in ((-.46, .03), (.44, .86), (.36, .03), (-.38, .44)):
                m.bar((-.28, y, z), (.28, y, z), .016, 'oak', '#c79a68', 8)
            path = [(-.38, .45), (-.22, .30), (-.02, .25), (.18, .42), (.44, .87)]
            for (y0, z0), (y1, z1) in zip(path, path[1:]):
                L = math.hypot(y1 - y0, z1 - z0); ang = math.degrees(math.atan2(z1 - z0, y1 - y0))
                for k in range(5):
                    with m.at((k - 2) * .094, (y0 + y1) / 2, (z0 + z1) / 2, rx=ang):
                        m.box(.094, L + .006, .010, 0, 0, -.005, 'fabric', (TEAL, WHITE)[k % 2], .002)
        # paddling pool
        with m.at(.78, -.22, 0):
            for z, c in ((.05, BLUE), (.14, AMBER), (.23, BLUE)):
                m.ring(.44, .052, 0, 0, z, 'z', 'gloss', c, 40, 12)
            m.cyl(.43, .008, 0, 0, .19, mat='gloss', c='#7fd0e6', n=36, b=.001)
            m.ball(.060, .08, -.06, .215, 'satin', '#ffc93a', n=16, sq=(1.15, .9, .75)); m.ball(.036, .035, -.065, .275, 'satin', '#ffc93a', n=14); m.cyl(.014, .028, .006, -.066, .270, '-x', 'satin', ORANGE, n=10, r2=.006, b=.001)
        # portable radio
        with m.at(-.72, -.28, 0, rz=18):
            m.box(.30, .10, .18, 0, 0, 0, 'satin', CORAL, .016); m.cyl(.055, .008, -.07, -.05, .09, '-y', 'dark', GRAPH, n=24); m.box(.10, .006, .05, .07, -.052, .10, 'Glow'); m.cyl(.016, .012, .04, -.05, .045, '-y', 'chrome', '#d9dbde', n=14); m.cyl(.016, .012, .10, -.05, .045, '-y', 'chrome', '#d9dbde', n=14)
            m.tube([(-.13, 0, .17), (-.13, 0, .23), (.13, 0, .23), (.13, 0, .17)], .008, 'chrome', '#d9dbde', 8, 1); m.bar((.12, .03, .17), (.24, .05, .46), .003, 'chrome', '#d9dbde', 6)


def make_season_umbrella(m):
    """Open umbrella on its side in a puddle, with boots and a few leaves."""
    with m.at(0, -.067, 0):
        m.prism([(math.cos(i * math.pi / 15) * (.42 + .05 * math.sin(i * 1.7)), -.04 + math.sin(i * math.pi / 15) * (.24 + .03 * math.cos(i * 2.3))) for i in range(30)], .004, 0, 0, 0, 'gloss', '#5f86a8', .001)
        with m.at(-.06, .10, .30, rx=62, ry=-16):
            for i in range(8):
                a, b = math.radians(i * 45), math.radians(i * 45 + 45); pts = []
                for q in (a, b):
                    pts.append([(math.cos(q) * R, math.sin(q) * R, z) for R, z in ((.0, .20), (.15, .175), (.28, .10), (.345, 0))])
                n = (math.cos((a + b) / 2) * .55, math.sin((a + b) / 2) * .55, .63); dn = tuple(-v for v in n); c = (TEAL, '#2f9d96')[i % 2]
                for k in range(3):
                    q = [pts[0][k], pts[0][k + 1], pts[1][k + 1], pts[1][k]]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
                    if k == 0:
                        q, uv = q[:3], uv[:3]
                    m.add(q, [n] * len(q), uv, [tuple(range(len(q)))], 'satin', c); m.add([(x, y, z - .004) for x, y, z in q], [dn] * len(q), uv, [tuple(range(len(q)))[::-1]], 'satin', '#237a75')
            m.cyl(.006, .50, 0, 0, -.28, mat='chrome', c='#d9dbde', n=10); m.cyl(.008, .05, 0, 0, .19, mat='dark', c=BLACK, n=10)
            m.tube([(0, 0, -.25), (0, 0, -.33), (.03, 0, -.37), (.06, 0, -.34)], .014, 'walnut', '#ffffff', 10, 2)
        for x, rz in ((.24, -14), (.36, 10)):
            with m.at(x, -.13, 0, rz=rz):
                m.prism(rounded(.085, .20, .040, 6), .05, 0, 0, 0, 'gloss', AMBER, .014); m.cyl(.040, .19, 0, .050, .03, mat='gloss', c=AMBER, n=20, r2=.046); m.cyl(.040, .004, 0, .050, .219, mat='dark', c=BLACK, n=18); m.prism(rounded(.090, .205, .042, 6), .014, 0, 0, 0, 'rubber', '#8a5a1a', .003)
        for x, y, c in ((-.30, -.16, '#c9862a'), (-.12, -.22, '#b8502a'), (.08, -.24, '#d9a63a')):
            with m.at(x, y, .008, rz=x * 400):
                m.prism([(0, .05), (-.035, .01), (-.02, -.04), (.02, -.04), (.035, .01)], .003, 0, 0, 0, 'matte', c, .0005)


# --- the Golden Wave and the medals --------------------------------------------------------------------------------

def make_award_wave(m):
    """The Golden Wave: a breaking wave with radio rings, on a dark foot."""
    m.prism(rounded(.170, .110, .020, 6), .034, 0, 0, 0, 'walnut', '#ffffff', .005); m.prism(rounded(.150, .092, .016, 6), .012, 0, 0, .034, 'satin', '#26304c', .003); m.box(.080, .003, .018, 0, -.0555, .008, 'chrome', GOLD, .001)
    def curl(r0, r1, w, x0):
        # a hook that gets thinner: up at the back and over to the front
        out, inn = [], []
        for i in range(25):
            t = i / 24; a = math.radians(200 - 285 * t); R = r0 + (r1 - r0) * t; k = w * (1 - t) ** .7 + .0015
            out.append((x0 + math.cos(a) * R, .128 + math.sin(a) * R)); inn.append((x0 + math.cos(a) * (R - k), .128 + math.sin(a) * (R - k)))
        return out, inn
    out, inn = curl(.078, .040, .036, 0)
    body = [(.070, .046), (.030, .060), (-.004, .078)] + inn[1:] + out[::-1] + [(-.078, .046)]
    m.prism(body, .034, 0, .017, 0, 'satin', '#f2b838', .003, axis='-y')
    for a, q, k in ((-85, .036, .0085), (-62, .043, .0065), (-112, .031, .006)):
        m.ball(k, math.cos(math.radians(a)) * q, 0, .128 + math.sin(math.radians(a)) * q, 'satin', WHITE, n=14)
    back = [(x * .86 - .010, .046 + (z - .046) * .84) for x, z in body]; m.prism(back, .012, 0, .034, 0, 'satin', '#d8932a', .002, axis='-y')
    for k, r in enumerate((.014, .024)):
        m.ring(r, .0022, .004, 0, .124, 'y', 'satin', (TEAL, '#8fe9df')[k], 30, 8)
    m.ball(.008, .004, 0, .124, 'satin', CORAL, n=16)


def _medal(m, c, dark, n):
    m.prism(rounded(.16, .10, .016, 5), .014, 0, 0, 0, 'walnut', '#ffffff', .003)
    with m.at(0, .006, .014):
        for s in (-1, 1):
            with m.at(s * .020, .008, .145, ry=s * 15):
                m.box(.034, .004, .105, 0, 0, 0, 'fabric', (TEAL, CORAL, BLUE)[n - 1], .001); m.box(.010, .005, .105, 0, 0, 0, 'fabric', WHITE, .001)
        m.cyl(.072, .012, 0, .006, .086, '-y', 'satin', c, n=56, b=.003); m.ring(.060, .0022, 0, -.0065, .086, 'y', 'satin', dark, 48, 8)
        for k in range(20):
            a = k * math.pi / 10; m.ball(.0022, math.cos(a) * .066, -.0062, .086 + math.sin(a) * .066, 'satin', dark, n=6)
        # a small antenna with waves
        m.bar((-.016, -.0070, .056), (0, -.0070, .096), .0026, 'satin', dark, 8); m.bar((.016, -.0070, .056), (0, -.0070, .096), .0026, 'satin', dark, 8); m.bar((-.008, -.0070, .074), (.008, -.0070, .074), .002, 'satin', dark, 8); m.ball(.0055, 0, -.0075, .100, 'satin', CORAL, n=12)
        for s in (-1, 1):
            for r in (.016, .027):
                m.tube([(s * math.cos(math.radians(a)) * r, -.0068, .100 + math.sin(math.radians(a)) * r) for a in range(-40, 41, 16)], .0021, 'satin', dark, 7, 1)
    for k in range(n):
        sheet(m, star(.010), .003, 'satin', c, (k - (n - 1) / 2) * .028, -.046, .014 + .011)


def make_medal_1(m):
    """Bronze medal on a stand, with one star."""
    _medal(m, '#c07a45', '#7d4a26', 1)


def make_medal_2(m):
    """Silver medal on a stand, with two stars."""
    _medal(m, '#cfd5dd', '#7d8794', 2)


def make_medal_3(m):
    """Gold medal on a stand, with three stars."""
    _medal(m, '#eab948', '#a8741c', 3)


# --- people with a story ---------------------------------------------------------------------------------------------

def _mug(m, c, x=0, y=0, z=0, rz=0, full=True):
    with m.at(x, y, z, rz=rz):
        m.lathe([(0, 0), (.036, 0), (.040, .004), (.041, .090), (.039, .092), (.037, .088), (.036, .012), (0, .010)], mat='gloss', c=c, n=28); m.tube([(.039, 0, .074), (.062, 0, .070), (.066, 0, .046), (.058, 0, .024), (.039, 0, .018)], .0055, 'gloss', c, 8, 2)
        if full:
            m.cyl(.036, .002, 0, 0, .076, mat='gloss', c='#4a2c1a', n=24, b=0)


def make_life_jubilee(m):
    """Cake with two layers, a candle and a small record on top."""
    m.lathe([(0, 0), (.06, 0), (.05, .012), (.016, .02), (.016, .05), (.16, .058), (.165, .066), (0, .066)], mat='gloss', c=WHITE, n=40)
    m.cyl(.130, .070, 0, 0, .066, mat='matte', c='#f6d9c4', n=44, b=.008); m.cyl(.132, .022, 0, 0, .122, mat='satin', c=PINK, n=44, b=.008)
    for i in range(14):
        a = i * 2 * math.pi / 14; m.ball(.011, math.cos(a) * .131, math.sin(a) * .131, .116 - .010 * (i % 3), 'satin', PINK, n=10, sq=(1, 1, 1.7)); m.ball(.012, math.cos(a) * .137, math.sin(a) * .137, .074, 'satin', WHITE, n=10)
    m.cyl(.082, .056, 0, 0, .144, mat='matte', c='#f6d9c4', n=36, b=.007); m.cyl(.084, .018, 0, 0, .186, mat='satin', c=WHITE, n=36, b=.007)
    with m.at(0, .018, .202):
        m.cyl(.044, .004, 0, 0, .046, '-y', 'glossdark', '#20232e', n=40, b=.001); m.cyl(.016, .006, 0, .001, .046, '-y', 'satin', TEAL, n=24)
    for x, c in ((-.055, CORAL), (.055, TEAL), (0, AMBER)):
        y = -.040 if x else -.058; m.cyl(.005, .052, x, y, .202, mat='satin', c=c, n=12); m.ball(.006, x, y, .264, 'Led', '#ffffff', n=10, sq=(1, 1, 1.8), led='amber')
    for i in range(18):
        a = i * 2.4; q = .10 + .012 * (i % 3); m.cyl(.0025, .010, math.cos(a) * q, math.sin(a) * q, .145, mat='satin', c=(TEAL, AMBER, BLUE, WHITE)[i % 4], n=6)


def make_life_quarrel(m):
    """Broken mug in two halves with a crack, and spilled coffee."""
    m.prism([(math.cos(i * math.pi / 14) * (.120 + .018 * math.sin(i * 2.1)), -.02 + math.sin(i * math.pi / 14) * (.072 + .012 * math.cos(i * 1.7))) for i in range(28)], .002, 0, 0, 0, 'gloss', '#5b3822', .0008)
    crack = [(0, .092), (.008, .074), (-.007, .058), (.007, .040), (-.005, .022), (.003, 0)]
    for s, c, tilt in ((-1, CORAL, -14), (1, TEAL, 16)):
        with m.at(s * .026, .01, .0125, ry=tilt):
            for i in range(14):
                a0, a1 = (math.radians(90 + -s * (i + d) * 180 / 14) for d in (0, 1))
                P = [(math.cos(a) * .042, math.sin(a) * .042) for a in (a0, a1)]; Q = [(math.cos(a) * .037, math.sin(a) * .037) for a in (a0, a1)]
                n0 = [(math.cos(a), math.sin(a), 0) for a in (a0, a1, a1, a0)]; ring = [(*P[0], 0), (*P[1], 0), (*P[1], .092), (*P[0], .092)]; inn = [(*Q[0], .005), (*Q[1], .005), (*Q[1], .092), (*Q[0], .092)]
                f = (0, 1, 2, 3) if s < 0 else (3, 2, 1, 0); g = f[::-1]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
                m.add(ring, n0, uv, [f], 'gloss', c); m.add(inn, [(-x, -y, 0) for x, y, _ in n0], uv, [g], 'gloss', WHITE); top = [(*P[0], .092), (*P[1], .092), (*Q[1], .092), (*Q[0], .092)]; m.add(top, [(0, 0, 1)] * 4, uv, [f], 'gloss', WHITE)
            for y in (-.0395, .0395):
                m.tube([(x * .5, y, z + .001) for x, z in crack], .0026, 'gloss', WHITE, 6)
            m.cyl(.039, .004, 0, 0, 0, mat='gloss', c=c, n=24, b=0, arc=360)
    m.tube([(.064, .01, .082), (.088, .01, .074), (.090, .01, .050), (.078, .01, .030), (.058, .01, .028)], .0055, 'gloss', TEAL, 8, 2)
    for x, y, r in ((-.010, -.070, 20), (.036, -.078, 70), (-.060, -.062, 130)):
        with m.at(x, y, .004, rz=r):
            m.prism([(0, .013), (-.010, -.006), (.012, -.004)], .005, 0, 0, 0, 'gloss', (CORAL, TEAL, CORAL)[(r // 60)], .0008)
    for x, c in ((-.085, CORAL), (.085, TEAL)):
        for k in range(2):
            m.tube([(x + k * .014 * (1 if x > 0 else -1), .02, .120 + k * .010), (x + .012 + k * .014, .02, .135 + k * .01), (x - .004 + k * .014, .02, .140 + k * .01), (x + .010 + k * .014, .02, .158 + k * .01)], .0028, 'satin', c, 7)


def make_life_intern(m):
    """Backpack with headphones over it and a school notebook."""
    m.prism(rounded(.26, .13, .05, 7), .30, 0, .01, 0, 'fabric', BLUE, .030); m.prism(rounded(.21, .055, .024, 6), .145, 0, -.072, .025, 'fabric', '#3d7fce', .016); m.tube([(-.075, -.102, .140), (.075, -.102, .140)], .003, 'chrome', '#d9dbde', 6)
    m.tube([(math.sin(math.radians(a)) * .118, -.040, .165 + math.cos(math.radians(a)) * .105) for a in range(-76, 77, 14)], .0032, 'chrome', '#d9dbde', 6, 1); m.tube([(-.035, .02, .292), (-.035, .02, .335), (.035, .02, .335), (.035, .02, .292)], .008, 'fabric', '#2f5f9c', 8, 2)
    for s in (-1, 1):
        m.tube([(s * .070, .075, .27), (s * .095, .115, .20), (s * .090, .100, .06), (s * .075, .070, .03)], .011, 'fabric', '#2f5f9c', 8, 2)
    with m.at(0, -.075, .205, rx=-6):
        for s in (-1, 1):
            m.cyl(.034, .024, s * .072, .014, 0, '-y', 'dark', GRAPH, n=26, b=.005); m.cyl(.022, .004, s * .072, -.010, 0, '-y', 'satin', CORAL, n=22)
        m.tube([(math.sin(math.radians(a)) * .074, .004, .010 + math.cos(math.radians(a)) * .088) for a in range(-84, 85, 12)], .0065, 'satin', CORAL, 8, 1)
    with m.at(.165, -.065, 0, rz=-18, rx=-9):
        m.box(.115, .014, .160, 0, 0, 0, 'satin', AMBER, .003); m.box(.108, .010, .154, .004, .002, .003, 'paper', WHITE, .001); m.box(.064, .002, .030, 0, -.008, .096, 'paper', WHITE, .0005)
        for k in range(8):
            m.ring(.006, .0012, -.056, 0, .018 + k * .018, 'z', 'chrome', '#d9dbde', 12, 5)
    m.ball(.014, .065, -.105, .080, 'satin', AMBER, n=14, sq=(1, .5, 1)); m.cyl(.013, .004, -.060, -.102, .075, '-y', 'satin', TEAL, n=18)


def make_life_star(m):
    """Gold microphone with a star, sunglasses leaning against it, on a red carpet."""
    m.box(.30, .17, .008, 0, 0, 0, 'fabric', RED, .003)
    for s in (-1, 1):
        m.box(.006, .17, .009, s * .140, 0, 0, 'satin', GOLD, .001)
    m.lathe([(0, .008), (.046, .008), (.046, .016), (.014, .024), (.009, .034), (.009, .050), (0, .050)], mat='chrome', c=GOLD, n=32)
    with m.at(0, .012, .048, ry=9):
        m.lathe([(0, 0), (.013, 0), (.021, .105), (.026, .112), (.026, .124), (0, .124)], mat='satin', c='#26304c', n=30); m.ball(.039, 0, 0, .155, 'chrome', GOLD, n=34)
        for a in range(0, 180, 30):
            m.tube([(math.cos(math.radians(a)) * math.sin(math.radians(t)) * .0395, math.sin(math.radians(a)) * math.sin(math.radians(t)) * .0395, .155 + math.cos(math.radians(t)) * .0395) for t in range(0, 361, 20)], .0011, 'chrome', '#b9822e', 5)
        m.ring(.0395, .0028, 0, 0, .155, 'z', 'chrome', '#b9822e', 40, 7); sheet(m, star(.014), .003, 'chrome', GOLD, 0, -.020, .078)
    with m.at(.006, -.052, .010, rx=-12):
        for s in (-1, 1):
            sheet(m, star(.040, .62), .005, 'satin', PINK, s * .043, 0, .034, b=.0015); sheet(m, star(.030, .62), .0035, 'glossdark', '#2a2440', s * .043, -.0035, .034, b=.001); m.bar((s * .080, .002, .046), (s * .084, .085, .020), .0025, 'satin', PINK, 8)
        m.bar((-.014, 0, .038), (.014, 0, .038), .003, 'satin', PINK, 8)
    for x, z, r in ((-.105, .150, .014), (.112, .175, .018), (-.090, .215, .009)):
        sheet(m, star(r), .004, 'chrome', GOLD, x, .01, z); m.bar((x, .010, z - r * .7), (x * .7, .010, .010), .0008, 'chrome', '#d9dbde', 5)


def make_life_parent(m):
    """Pram with a mobile of music notes."""
    W = .075
    for s in (-1, 1):
        for x in (-.115, .115):
            m.ring(.058, .007, x, s * W, .065, 'y', 'rubber', BLACK, 32, 8); m.cyl(.012, .010, x, s * W + .005, .065, '-y', 'chrome', '#d9dbde', n=14)
            for k in range(6):
                a = k * math.pi / 3; m.bar((x, s * W, .065), (x + math.cos(a) * .054, s * W, .065 + math.sin(a) * .054), .0016, 'chrome', '#d9dbde', 5)
        m.bar((-.115, s * W * .9, .065), (.085, s * W * .7, .165), .005, 'chrome', '#d9dbde', 8); m.bar((.115, s * W * .9, .065), (-.085, s * W * .7, .165), .005, 'chrome', '#d9dbde', 8)
        m.bar((.115, s * .060, .20), (.225, s * .060, .315), .005, 'chrome', '#d9dbde', 8)
    m.bar((.225, -.066, .315), (.225, .066, .315), .010, 'rubber', GRAPH, 12)
    sheet(m, [(-.165, .255), (-.150, .190), (-.100, .160), (.100, .160), (.150, .195), (.160, .255)], .150, 'fabric', TEAL, 0, .075, 0, b=.016); m.box(.315, .156, .014, 0, 0, .248, 'satin', WHITE, .005); m.box(.17, .135, .030, .062, 0, .256, 'fabric', '#f7d9e3', .012, puff=.006)
    hood = [(-.160, .262)] + [(-.030 + math.cos(math.radians(a)) * .132, .262 + math.sin(math.radians(a)) * .132) for a in range(172, 70, -12)] + [(-.020, .262)]
    sheet(m, hood[::-1], .156, 'fabric', '#2f9d96', 0, .078, 0, b=.012)
    for a in (160, 125, 92):
        q = math.radians(a); m.bar((-.030, -.080, .262), (-.030 + math.cos(q) * .134, -.080, .262 + math.sin(q) * .134), .0024, 'satin', WHITE, 6)
    for x, z, c in ((.040, .330, CORAL), (.085, .318, AMBER)):
        m.bar((-.012, 0, .385), (x, 0, .385), .0016, 'chrome', '#d9dbde', 6); m.bar((x, 0, .385), (x, 0, z + .03), .0008, 'matte', WHITE, 5); m.ball(.0085, x - .006, 0, z, 'satin', c, n=12, sq=(1.25, 1, .9)); m.bar((x + .002, 0, z), (x + .002, 0, z + .034), .0018, 'satin', c, 6); m.bar((x + .002, 0, z + .034), (x + .014, 0, z + .024), .0022, 'satin', c, 6)


def make_life_tired(m):
    """Pillow with an eye mask, beside a stack of empty coffee mugs."""
    with m.at(-.03, .03, 0, rx=0, rz=8):
        m.box(.28, .19, .060, 0, 0, .006, 'fabric', '#c9d4ee', .026, puff=.022, div=6)
        with m.at(-.010, -.030, .096, rx=22):
            sheet(m, rounded(.125, .050, .022, 6), .006, 'satin', '#39407a', 0, 0, .0, axis='z', b=.002)
            for s in (-1, 1):
                m.tube([(s * .030 + math.cos(math.radians(a)) * .016, math.sin(math.radians(a)) * .010 + .002, .008) for a in range(200, 341, 20)], .0018, 'satin', WHITE, 6, 1)
    _mug(m, CORAL, .135, -.075, 0, -40); _mug(m, AMBER, .060, -.110, 0, -70)
    with m.at(.133, -.072, .090, ry=6):
        _mug(m, WHITE, 0, 0, 0, 20, False)
    for x, z, k in ((-.10, .170, .030), (-.065, .215, .022), (-.040, .250, .016)):
        m.bar((x - k / 2, .03, z + k / 2), (x + k / 2, .03, z + k / 2), k * .11, 'satin', TEAL, 7); m.bar((x + k / 2, .03, z + k / 2), (x - k / 2, .03, z - k / 2), k * .11, 'satin', TEAL, 7); m.bar((x - k / 2, .03, z - k / 2), (x + k / 2, .03, z - k / 2), k * .11, 'satin', TEAL, 7)


def make_life_blunder(m):
    """Live lamp still on, with a microphone and a speech balloon full of signs."""
    m.box(.19, .050, .070, -.01, .03, .012, 'dark', GRAPH, .008); m.box(.165, .004, .046, -.01, .004, .024, 'OnAir', '#ffffff', .002); m.box(.23, .10, .012, -.01, .02, 0, 'walnut', '#ffffff', .004)
    for k, h in enumerate((.010, .022, .030, .016, .026, .012)):
        m.box(.006, .003, h, -.055 + k * .018, .0015, .047 - h / 2, 'satin', WHITE, .001)
    with m.at(.125, -.020, 0, rz=-20):
        m.cyl(.034, .010, 0, 0, 0, mat='dark', c=GRAPH, n=28, b=.003); m.tube([(0, 0, .008), (0, 0, .070), (-.010, -.008, .095)], .004, 'chrome', '#9aa0ac', 8, 1)
        with m.at(-.012, -.010, .090, ry=-24):
            m.cyl(.016, .040, 0, 0, 0, mat='satin', c=STEEL, n=22); m.ball(.022, 0, 0, .052, 'fabric', CORAL, n=20)
    balloon = [(.085 * math.cos(math.radians(a)), .045 * math.sin(math.radians(a))) for a in range(-70, 231, 12)] + [(.018, -.072)]
    with m.at(-.010, .030, .185):
        sheet(m, balloon, .012, 'satin', WHITE, 0, 0, 0, b=.003)
        sheet(m, star(.018, .5, 6), .004, 'satin', CORAL, -.046, -.011, 0); m.ring(.010, .0028, -.010, -.014, 0, 'y', 'satin', BLUE, 20, 7); m.tube([(-.010, -.014, 0), (.002, -.014, .008)], .0022, 'satin', BLUE, 6)
        sheet(m, [(.018, -.016), (.030, -.016), (.040, .004), (.032, .004), (.038, .018), (.018, -.002), (.026, -.002)], .004, 'satin', AMBER, 0, -.011, 0, b=.0008)
        m.bar((.056, -.014, -.002), (.056, -.014, .018), .0032, 'satin', CORAL, 8); m.ball(.0036, .056, -.014, -.013, 'satin', CORAL, n=10)


def make_life_farewell(m):
    """Moving box with a plant, a photo and a record in it."""
    c = '#c99c66'; m.box(.26, .19, .006, 0, 0, 0, 'paper', c, .001)
    for s in (-1, 1):
        m.box(.26, .006, .150, 0, s * .092, 0, 'paper', c, .0015); m.box(.006, .19, .150, s * .127, 0, 0, 'paper', c, .0015)
        with m.at(s * .130, 0, .150, ry=s * 118):
            m.box(.006, .185, .070, 0, 0, 0, 'paper', '#d8ad78', .0015)
    with m.at(0, -.095, .150, rx=128):
        m.box(.255, .006, .075, 0, 0, 0, 'paper', '#d8ad78', .0015)
    m.box(.060, .002, .020, 0, -.0955, .095, 'matte', '#6b4a30', .001); m.box(.244, .174, .004, 0, 0, .100, 'paper', '#a67c4a', 0)
    sheet(m, [(-.016, .050), (-.016, .034), (0, .018), (.016, .034), (.016, .050), (.008, .057), (0, .050), (-.008, .057)], .002, 'satin', CORAL, .075, -.0945, 0, b=.0004)
    with m.at(-.065, .020, .100):
        m.lathe([(0, 0), (.026, 0), (.036, .060), (.038, .062), (.038, .070), (.033, .070), (.031, .060), (0, .058)], mat='satin', c=TEAL, n=26); r = random.Random(5)
        for i in range(13):
            a = i * 137.5; e = 24 + (i % 4) * 16
            with m.at(0, 0, .058, rz=a, ry=e):
                m.prism([(0, .120 - .010 * (i % 3)), (-.014, .070), (-.008, .012), (.008, .012), (.014, .070)], .0016, 0, 0, 0, 'matte', ('#4f9a4a', '#3f8541', '#66ad58')[i % 3], 0, axis='-y')
    with m.at(.040, .045, .100, rx=-10, rz=-8):
        m.box(.088, .008, .110, 0, 0, 0, 'walnut', '#ffffff', .002); m.box(.070, .002, .090, 0, -.0045, .010, 'paper', '#9fd3e8', .0005); m.ball(.013, 0, -.006, .060, 'satin', '#f0c9a8', n=14, sq=(1, .25, 1)); m.ball(.021, 0, -.006, .026, 'satin', PINK, n=14, sq=(1, .2, .8))
    with m.at(.082, .000, .135, ry=14):
        m.cyl(.066, .003, 0, 0, .030, '-y', 'glossdark', '#20232e', n=44, b=.0008); m.cyl(.022, .005, 0, .001, .030, '-y', 'satin', AMBER, n=26); m.ring(.046, .0006, 0, -.0032, .030, 'y', 'dark', '#4a4f5e', 40, 5)


def make_life_idea(m):
    """Lit bulb on a pile of notes, with a pencil."""
    for k, (c, r) in enumerate((('#ffe08a', 4), ('#a9e8df', -7), ('#ffc2d8', 10))):
        m.prism([(x * math.cos(math.radians(r)) - y * math.sin(math.radians(r)), x * math.sin(math.radians(r)) + y * math.cos(math.radians(r))) for x, y in rounded(.15, .15, .004, 3)], .012, 0, 0, k * .012, 'paper', c, .001)
    with m.at(0, .010, .036):
        m.lathe([(0, 0), (.014, 0), (.019, .008), (.019, .034), (.022, .038), (0, .040)], mat='chrome', c='#c9ced6', n=24)
        for z in (.013, .021, .029):
            m.ring(.019, .0018, 0, 0, z, 'z', 'chrome', '#8f96a2', 26, 6)
        m.lathe([(.020, .038), (.024, .056), (.042, .082), (.052, .108), (.050, .134), (.036, .156), (.016, .166), (0, .168)], mat='Glass', c='#ffffff', n=34); m.lathe([(0, .060), (.012, .066), (.027, .094), (.032, .112), (.028, .132), (.014, .146), (0, .148)], mat='Led', c='#ffffff', n=24, led='amber')
    for a in range(20, 161, 28):
        q = math.radians(a); m.bar((math.cos(q) * .074, .010, .146 + math.sin(q) * .074), (math.cos(q) * .096, .010, .146 + math.sin(q) * .096), .0032, 'satin', AMBER, 8)
    with m.at(.066, -.052, .041, rz=24):
        m.cyl(.0055, .105, -.06, 0, 0, 'x', 'satin', CORAL, n=6, b=0); m.cyl(.0055, .016, .045, 0, 0, 'x', 'matte', '#e8c79a', n=6, r2=.0012, b=0); m.cyl(.0058, .012, -.072, 0, 0, 'x', 'satin', PINK, n=10)


def make_season_year(m):
    """Calendar with rings, a small sun and a snow crystal beside it."""
    m.box(.22, .030, .190, 0, .01, 0, 'satin', '#26304c', .008)
    m.box(.205, .004, .165, 0, -.007, .006, 'paper', WHITE, .002); m.box(.205, .005, .040, 0, -.0075, .131, 'satin', CORAL, .002)
    for k in range(7):
        m.ring(.010, .0022, -.084 + k * .028, -.002, .186, 'x', 'chrome', '#d9dbde', 18, 6)
    for i in range(4):
        for j in range(3):
            m.box(.034, .002, .026, -.066 + i * .044, -.0095, .018 + (2 - j) * .036, 'satin', (BLUE, GREEN, AMBER, CORAL)[(j * 4 + i) // 3], .002)
    m.ball(.026, .135, -.030, .030, 'satin', AMBER, n=20)
    for a in range(0, 360, 45):
        q = math.radians(a); m.bar((.135 + math.cos(q) * .031, -.030, .030 + math.sin(q) * .031 + .012), (.135 + math.cos(q) * .042, -.030, .030 + math.sin(q) * .042 + .012), .003, 'satin', AMBER, 6) if math.sin(q) > -.3 else None
    for a in range(0, 180, 60):
        q = math.radians(a + 30); m.bar((-.140 - math.cos(q) * .036, -.030, .042 - math.sin(q) * .036), (-.140 + math.cos(q) * .036, -.030, .042 + math.sin(q) * .036), .003, 'satin', '#bfe3f5', 6)
    for a in range(0, 360, 60):
        q = math.radians(a + 30); e = (-.140 + math.cos(q) * .024, -.030, .042 + math.sin(q) * .024)
        for d in (-50, 50):
            p = math.radians(a + 30 + d); m.bar(e, (e[0] + math.cos(p) * .012, -.030, e[2] + math.sin(p) * .012), .0022, 'satin', '#bfe3f5', 5)
