"""What belongs to making and keeping software: the developers' desk, the shelf of the shop, a case for backups away from the station and a clever thermostat."""
import math
import random
import tex
from kit import rounded, region
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from newsroom import notebook, cans, desklamp
from furniture import keyboard, mouse
from office import BLACK, GRAPH

LIME = '#c6e36b'; WHITE = '#eceef3'; STEEL = '#aab0bc'
INKS = ('#ff7eb6', '#7fd0ff', '#c6e36b', '#ffc46b', '#b79cff', '#dfe6f5')


def code(s, x, y, w, h, seed=0, side=True):
    """An editor full of code: bars for words, no readable text."""
    r = random.Random(seed); s.rect(x, y, w, h, '#0e1322'); s.rect(x, y, w, 26, '#1a2136')
    for i in range(3):
        s.rect(x + 8 + i * 118, y + 5, 108, 21, '#0e1322' if i == 0 else '#222b45', 4); s.label(x + 18 + i * 118, y + 12, 70, 8, INKS[i], .9, seed + i)
    x0 = x + 8
    if side:
        s.rect(x, y + 26, 92, h - 26, '#131a2c'); x0 = x + 100
        for i in range(int((h - 50) / 18)):
            s.rect(x + 10 + (i % 3) * 8, y + 38 + i * 18, 8, 8, INKS[(i * 5 + seed) % 6], 2); s.label(x + 24 + (i % 3) * 8, y + 39 + i * 18, 44, 7, '#8f9bbd', .8, seed + i)
    ind = 0
    for i in range(int((h - 44) / 15)):
        Y = y + 36 + i * 15; s.rect(x0, Y, 8, 7, '#3a4567', 2); ind = max(0, min(4, ind + r.choice((-1, 0, 0, 1)))); X = x0 + 20 + ind * 18
        if r.random() < .12:
            continue
        for _ in range(r.randint(1, 5)):
            q = r.choice((18, 28, 40, 56, 74)); q = min(q, x + w - 12 - X)
            if q < 10:
                break
            s.rect(X, Y, q, 7, r.choice(INKS), 3, .92); X += q + 8


def console(s, x, y, w, h, seed=0):
    r = random.Random(seed); s.rect(x, y, w, h, '#070b12')
    for i in range(int((h - 12) / 14)):
        ok = r.random() < .8; s.circ(x + 12, y + 14 + i * 14, 3.5, GREEN if ok else CORAL); s.rect(x + 22, y + 11 + i * 14, r.randint(50, max(60, int(w * .7))), 6, '#9fb3a8' if ok else '#ffb3a8', 3)


def playoutapp(s, x, y, w, h):
    """The program that is being made: a playlist, a clock and two sounds."""
    s.rect(x, y, w, h, '#101a30'); s.rect(x, y, w, 30, '#6b4fc0'); s.label(x + 14, y + 11, 120, 10, '#f4f5fb', .95, 3); s.circ(x + w - 18, y + 15, 7, GREEN)
    for i, c in enumerate((TEAL, PINK)):
        s.rect(x + 12, y + 42 + i * 74, w * .62, 66, '#0a1222', 8); s.wave(x + 20, y + 50 + i * 74, w * .60, 50, c, 5 + i, 5, 3, .55 if i == 0 else .0)
    for i in range(7):
        s.rect(x + 12, y + 196 + i * 20, w * .62, 15, '#1a2744' if i else '#2c5a58', 4); s.label(x + 22, y + 200 + i * 20, 110 + (i * 37) % 60, 7, '#dfe6f5', .85, i + 9)
    s.rect(x + w * .68, y + 42, w * .29, 104, '#0a1222', 8); s.ring(x + w * .825, y + 94, 38, 6, LIME, 1, -90, 150)
    for i in range(6):
        s.rect(x + w * .68 + (i % 2) * w * .15, y + 160 + (i // 2) * 56, w * .135, 46, (CORAL, AMBER, TEAL, BLUE, VIOLET, GREEN)[i], 8)


def make_devdesk(m):
    T = .74; s = tex.Canvas(1536, 1024, '#0e1322'); c = tex.Canvas(1024, 640, '#f7f8fb')
    code(s, 0, 0, 768, 340, 4); code(s, 768, 0, 768, 340, 11); playoutapp(s, 0, 350, 512, 340); console(s, 520, 350, 300, 480, 3); code(s, 830, 350, 512, 340, 20, False); uv = lambda x, y, w, h: region(x, y, w, h, 1536, 1024)
    # the board: columns with cards and a scribbled plan
    for i, q in enumerate((CORAL, AMBER, GREEN)):
        s0 = 20 + i * 225; c.rect(s0, 22, 205, 30, q, 6); c.label(s0 + 14, 32, 110, 10, '#ffffff', .95, i)
        for k in range((5, 3, 6)[i]):
            c.rect(s0 + (k % 2) * 104, 70 + (k // 2) * 108, 94, 92, ('#ffe27a', '#9fe6de', '#ff9fc9', '#c6e36b')[(k + i) % 4], 4)
            for j in range(3):
                c.label(s0 + 10 + (k % 2) * 104, 86 + (k // 2) * 108 + j * 18, 70 - j * 12, 7, '#3a4052', .8, k * 3 + j)
        c.line(s0 + 214, 20, s0 + 214, 560, 2, '#b9c0d0')
    for (x, y, w, h, q) in ((720, 60, 110, 60, BLUE), (880, 60, 110, 60, VIOLET), (800, 190, 110, 60, TEAL), (720, 330, 110, 60, CORAL), (880, 330, 110, 60, GREEN)):
        c.frame(x, y, w, h, 4, q, 10); c.label(x + 18, y + 26, 70, 9, q, .9, x % 7)
    for a in ((775, 120, 840, 190), (935, 120, 870, 190), (840, 250, 775, 330), (870, 250, 935, 330)):
        c.line(*a, 4, '#3a4052')
    c.wave(720, 440, 280, 110, CORAL, 4, 7, 4)
    bd = region(0, 0, 1024, 600, 1024, 640)
    # one long top with a cut-out for cables, on a height-adjustable frame
    m.prism(rounded(1.90, .78, .045, 5, 0, .04), .028, 0, 0, T - .028, 'birch', '#ffffff', .004); m.box(.34, .07, .004, 0, .37, T - .0005, 'rubber', '#15171f', .001)
    for x in (-.74, .74):
        m.box(.075, .66, .030, x, .04, .008, 'metal', WHITE, .006); m.box(.080, .060, .40, x, .04, .036, 'metal', WHITE, .004); m.box(.060, .044, .30, x, .04, .41, 'metal', STEEL, .003); m.box(.06, .60, .030, x, .04, T - .060, 'metal', WHITE, .004)
        for y in (-.26, .34):
            m.cyl(.020, .010, x, y, 0, mat='rubber', c='#0c0d12', n=12, bottom=True)
    m.box(1.44, .05, .030, 0, .04, T - .060, 'metal', WHITE, .004); m.box(.085, .018, .020, .58, -.342, T - .048, 'dark', BLACK, .003); m.led(.60, -.3515, T - .038, '-y', .003, 'green')
    # cable tray
    m.box(1.10, .16, .004, 0, .28, T - .16, 'galv', STEEL, .001)
    for y in (.20, .36):
        m.box(1.10, .004, .055, 0, y, T - .16, 'galv', STEEL, .001)
    for i, q in enumerate(('#15171f', BLUE, LIME, '#15171f')):
        m.cable([(-.5, .24 + i * .025, T - .145), (-.1, .32 - i * .02, T - .143), (.3, .24 + i * .025, T - .143), (.52, .30, T - .145), (.60 + i * .012, .33, .36), (.60 + i * .02, .36, .012)], .0045, q, 6, 3)
    # two towers under the desk, with a glass side and lit fans
    for k, (x, q) in enumerate(((-.50, 'teal'), (.40, 'blue'))):
        with m.at(x, .14, 0):
            m.box(.20, .40, .42, 0, 0, .020, 'dark', '#1b1e28', .006, 1); m.box(.004, .36, .36, -.101, 0, .050, 'glossdark', '#05060a', .001)
            for z in (.13, .30):
                m.cyl(.066, .006, 0, -.199, z, '-y', 'glossdark', '#07090f', n=32); m.ring(.058, .0045, 0, -.2055, z, '-y', 'Led', n=36, m=6, led=q)
                for a in range(7):
                    m.bar((0, -.206, z), (math.cos(a * .9) * .050, -.206, z + math.sin(a * .9) * .050), .0035, 'satin', '#3a4052', 6)
                m.cyl(.013, .004, 0, -.205, z, '-y', 'satin', '#3a4052', n=16)
            for px in (-.07, .07):
                for py in (-.15, .15):
                    m.cyl(.014, .020, px, py, 0, mat='rubber', c='#101218', n=12, bottom=True)
            m.led(.075, -.2005, .405, '-y', .004, 'white' if k else 'green')
    # whiteboard behind the desk, on its own feet
    for x in (-.86, .86):
        m.box(.040, .30, .024, x, .74, .006, 'dark', GRAPH, .004); m.box(.030, .024, 1.74, x, .74, .028, 'dark', GRAPH, .003)
    m.box(1.70, .022, .80, 0, .735, .96, 'plastic', '#f4f5f8', .004); m.quad(1.64, .74, 0, .7232, 1.36, '-y', 'art', bd)
    for z in (.955, 1.745):
        m.box(1.72, .030, .018, 0, .735, z, 'metal', STEEL, .003)
    m.box(.50, .060, .008, .45, .700, .955, 'metal', STEEL, .002)
    for i, q in enumerate((CORAL, BLUE, GREEN, BLACK)):
        m.cyl(.0085, .115, .28 + i * .010 + i * .020, .700, .9725, 'x' if i == 9 else '-y', 'satin', q, .002, 10) if i == 9 else m.tube([(.24 + i * .12, .690, .972), (.34 + i * .12, .694, .972)], .0085, 'satin', q, 9)
    m.box(.11, .045, .028, .40 + .29, .702, .9635, 'satin', '#3a4052', .006)
    # a place for each of the two: a wide screen and an upright one, or two screens
    seats = ((-.47, 0), (.47, 1))
    for x, k in seats:
        with m.at(x, .18, T):
            m.box(.24, .17, .010, 0, .04, 0, 'metal', STEEL, .004); m.cyl(.015, .24, 0, .07, .010, mat='metal', c=STEEL, n=14)
            with m.at(-.075 if k == 0 else .07, .035, .285, rz=5 if k == 0 else -5):
                m.monitor(.60, .30, uv(0 if k == 0 else 768, 0, 768, 340), 3, '#1a1c26')
        if k == 0:  # upright console at the far left
            with m.at(-.855 + .02, .12, T, rz=34):
                m.cyl(.070, .010, 0, .03, 0, mat='metal', c=STEEL, n=24); m.cyl(.011, .20, 0, .05, .010, mat='metal', c=STEEL, n=12)
                with m.at(0, .02, .32):
                    m.monitor(.235, .375, uv(520, 350, 300, 480), 3, '#1a1c26')
        else:
            with m.at(.835, .10, T, rz=-36):
                m.cyl(.070, .010, 0, .03, 0, mat='metal', c=STEEL, n=24); m.cyl(.011, .20, 0, .05, .010, mat='metal', c=STEEL, n=12)
                with m.at(0, .02, .29):
                    m.monitor(.36, .24, uv(0, 350, 512, 340), 3, '#1a1c26')
        m.box(.70, .30, .0025, x, -.17, T - .0006, 'fabric', ('#26304c', '#3a2c52')[k], .001); keyboard(m, x - .05, -.19, T + .0015, 1 - 2 * k, ('#2a2e3b', '#f4f5fb')[k], ('#3a4052', '#dfe2e8')[k]); mouse(m, x + .25, -.19, T + .0015, -6, ('#2a2e3b', '#f4f5fb')[k])
        # lit edge behind the screens
        with m.at(x, -.68, 0, rz=180 + (7, -6)[k]):
            m.chair((LIME, '#7d6bd8')[k], '#1b1e28', .47)
        m.place('place_seat%d' % (k + 1), x, -.68, 0, 180)
    # the rubber duck that listens to every problem
    with m.at(-.02, -.05, T, rz=-25):
        m.ball(.030, 0, 0, .026, 'gloss', '#ffd23f', 18, sq=(1, 1.25, .85)); m.ball(.019, 0, -.022, .060, 'gloss', '#ffd23f', 16); m.ball(.009, 0, -.041, .057, 'gloss', '#ff8a2a', 12, sq=(1.2, 1, .5)); m.ball(.012, 0, .036, .040, 'gloss', '#ffd23f', 12, sq=(.8, 1, .8))
        for q in (-1, 1):
            m.ball(.0034, q * .009, -.0375, .066, 'glossdark', '#101218', 8)
    m.mug(-.06, .16, T, LIME, 140); m.mug(.90, -.20, T, '#7d6bd8', 20); notebook(m, .02, -.24, T, 12, TEAL, True, 4); cans(m, -.87, -.17, T, 30, LIME)
    for i, q in enumerate((CORAL, '#3a7fd0')):
        m.cyl(.027, .115, .05 + i * .065, .28 - i * .03, T, mat='metal', c=q, n=22, b=.006); m.cyl(.021, .002, .05 + i * .065, .28 - i * .03, T + .115, mat='metal', c='#d6dae2', n=18, b=.001)
    m.look.screen = tex.save('devdesk_screen', s.a, 92); m.look.art = tex.save('devdesk', c.a, 92)


def make_soft_shop(m):
    """Three boxes of software on a small stand: radio, television and an app."""
    c = tex.Canvas(1024, 512, '#ffffff')
    for i, (a, b) in enumerate((('#ff6fb5', '#7a3fb0'), ('#8f6bff', '#2b3f9a'), ('#45d6c6', '#1f6f8a'))):
        x = i * 340; c.grad(x, 0, 330, 512, a, b); c.label(x + 30, 400, 200, 26, '#ffffff', .95, i); c.label(x + 30, 440, 140, 14, '#ffffff', .7, i + 4); c.rect(x + 250, 24, 56, 30, '#ffffff', 8, .9); c.label(x + 260, 35, 34, 8, a, 1, i)
    for i in range(3):
        c.ring(165, 210, 46 + i * 34, 12, '#ffffff', 1 - i * .22, -60, 60); c.ring(165, 210, 46 + i * 34, 12, '#ffffff', 1 - i * .22, 120, 240)
    c.circ(165, 210, 24, '#ffffff'); c.frame(340 + 65, 130, 200, 130, 14, '#ffffff', 18); c.line(505 - 40, 290, 505 + 40, 290, 12, '#ffffff'); c.circ(505, 195, 26, '#ffffff', .9); c.frame(680 + 105, 95, 120, 215, 13, '#ffffff', 22); c.circ(845, 285, 9, '#ffffff')
    for i in range(3):
        c.rect(810, 130 + i * 42, 70, 24, '#ffffff', 6, .9 - i * .2)
    m.prism(rounded(.62, .34, .05, 6), .022, 0, 0, 0, 'birch', '#ffffff', .005); m.prism(rounded(.26, .20, .03, 5, 0, .05), .070, 0, 0, .022, 'plastic', '#26304c', .006)
    for i, (x, y, z, r) in enumerate(((-.175, -.045, .022, 14), (0, .05, .092, 0), (.175, -.045, .022, -14))):
        with m.at(x, y, z, rz=r):
            m.box(.155, .050, .215, 0, 0, 0, 'satin', ('#7a3fb0', '#2b3f9a', '#1f6f8a')[i], .002); m.quad(.151, .211, 0, -.0258, .1075, '-y', 'art', region(i * 340, 0, 330, 512, 1024, 512))
    m.look.art = tex.save('soft_shop', c.a, 92)


def make_tool_offsite(m):
    """Yellow case with a padlock: disks in foam, ready to go to another building."""
    Y = '#f2b632'; m.prism(rounded(.40, .28, .035, 6), .105, 0, 0, .006, 'plastic', Y, .008)
    for x in (-.13, 0, .13):
        m.box(.030, .288, .080, x, 0, .018, 'plastic', '#d99a1c', .006, 1)
    m.prism(rounded(.372, .252, .026, 6), .004, 0, 0, .1105, 'fabric', '#23262f', .001)
    for i in range(3):
        x = -.115 + i * .115; m.box(.088, .150, .020, x, -.015, .1135, 'metal', '#c3c8d2', .004); m.box(.070, .090, .001, x, -.030, .1335, 'satin', (TEAL, CORAL, BLUE)[i], .0003); m.box(.050, .012, .0012, x, -.055, .1337, 'satin', '#ffffff', .0003); m.led(x + .028, .045, .1335, 'z', .0035, 'green')
    # lid, open to the back
    with m.at(0, .140, .116, rx=75):
        with m.at(0, .140, 0):
            m.prism(rounded(.40, .28, .035, 6), .050, 0, 0, -.050, 'plastic', Y, .008); m.prism(rounded(.366, .246, .026, 6), .003, 0, 0, .0005, 'fabric', '#2c303b', .001)
            for i in range(6):
                m.box(.34, .012, .006, 0, -.095 + i * .038, .003, 'fabric', '#3a3f4d', .003)
    for x in (-.12, .12):
        m.box(.040, .014, .050, x, -.146, .055, 'dark', BLACK, .004); m.box(.030, .010, .016, x, -.155, .084, 'metal', STEEL, .002)
    m.tube([(-.055, -.145, .060), (-.050, -.178, .060), (.050, -.178, .060), (.055, -.145, .060)], .0085, 'rubber', BLACK, 10, 4)
    with m.at(.165, -.185, .0, rz=18):
        m.box(.052, .024, .044, 0, 0, 0, 'metal', '#d8a63a', .005, 1); m.ring(.017, .0042, 0, 0, .044, '-y', 'metal', '#d6dae2', 24, 8, arc=180, start=0); m.cyl(.006, .002, 0, -.012, .022, '-y', 'dark', BLACK, n=12)


def make_tool_smartcooling(m):
    """Round thermostat with a lit ring on a small stand, and two sensors without wires."""
    s = tex.Canvas(512, 512, '#05070d'); s.ring(256, 256, 214, 20, '#1b2640', 1); s.ring(256, 256, 214, 20, '#45d6c6', 1, -215, 20)
    for d, x in (('2', 150), ('1', 272)):
        seg = {'2': 'abged', '1': 'bc'}[d]; P = {'a': (0, 0, 84, 16), 'b': (68, 0, 16, 82), 'c': (68, 78, 16, 82), 'd': (0, 144, 84, 16), 'e': (0, 78, 16, 82), 'g': (0, 72, 84, 16)}
        for k in seg:
            a = P[k]; s.rect(x + a[0], 170 + a[1], a[2], a[3], '#f4f5fb', 7)
    s.ring(386, 186, 13, 6, '#f4f5fb'); s.wave(150, 360, 210, 46, '#45d6c6', 3, 7, 4)
    m.prism(rounded(.16, .10, .03, 6), .012, 0, .02, 0, 'plastic', WHITE, .004)
    with m.at(0, .01, .088, rx=-14):
        m.cyl(.078, .024, 0, .020, 0, '-y', 'plastic', WHITE, .006, 56); m.cyl(.073, .010, 0, -.003, 0, '-y', 'metal', '#c3c8d2', .003, 56); m.cyl(.066, .003, 0, -.0125, 0, '-y', 'glossdark', '#05070d', .001, 56)
        m.quad(.092, .092, 0, -.0162, 0, '-y', 'Screen'); m.ring(.0695, .0030, 0, -.0135, 0, '-y', 'Led', n=64, m=6, led='teal')
    m.box(.030, .020, .030, 0, .040, .010, 'plastic', WHITE, .004)
    for x, y, r in ((-.135, -.01, 12), (.135, .0, -14)):
        with m.at(x, y, 0, rz=r):
            m.prism(rounded(.048, .030, .010, 5), .070, 0, 0, 0, 'plastic', WHITE, .005); m.vents(.026, .022, 0, -.0152, .022, 5); m.led(0, -.0152, .054, '-y', .0032, 'teal')
    m.look.screen = tex.save('tool_smartcooling_screen', s.a, 94)
