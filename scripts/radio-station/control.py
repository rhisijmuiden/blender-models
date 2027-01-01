"""The television control room and editing: control desk and what stands on it, monitor wall, editing desk, video rack and rack units."""
import colorsys, math, random
import tex
from kit import rounded, region
from studio import Panel, _meters, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from newsroom import broadcast, weather, worldmap, charts, cans, deskphone
from furniture import keyboard, mouse
from tech import U, KW, KH, _kit, _handles, _save
from server import tray, holes, _power, _spectrum
from tvstudio import skyline, tumbler
from desks import _curve

BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'; CHROME = '#c6cbd6'; WHITE = '#f4f5fb'; INK = '#aeb6cc'
CLIPS = (TEAL, BLUE, VIOLET, AMBER, PINK, GREEN, CORAL)


# pictures -----------------------------------------------------------------------------------------------------------------
def bars(c, x, y, w, h):
    for i, q in enumerate(('#e8eaf0', '#e5d94a', '#45c8d6', '#4fbf5b', '#c04fb8', '#d8423c', '#3a55c8')):
        c.rect(x + i * w / 7, y, w / 7 + 1, h * .74, q)
    for i in range(12):
        v = int(255 * i / 11); c.rect(x + i * w / 12, y + h * .74, w / 12 + 1, h * .26, '#%02x%02x%02x' % (v, v, v))


def scope(c, x, y, w, h, seed=0):
    """Waveform and colour circle, as an engineer looks at a picture."""
    c.rect(x, y, w, h, '#05080f'); r = random.Random(seed); a = w * .60
    for i in range(6):
        c.line(x + w * .03, y + h * (.1 + i * .16), x + a, y + h * (.1 + i * .16), 1.2, '#3a4a5c')
    for i in range(150):
        t = i / 150; v = .30 + .18 * math.sin(t * 9 + seed) + .1 * math.sin(t * 31); xx = x + w * .03 + t * (a - w * .03)
        for j in range(3):
            c.rect(xx, y + h * (.9 - .8 * (v + (r.random() - .3) * .35)), 1.8, h * .04, GREEN, 0, .6)
    cx, cy, q = x + w * .80, y + h * .5, h * .38; c.ring(cx, cy, q, 2, '#3a4a5c'); c.line(cx - q, cy, cx + q, cy, 1, '#3a4a5c'); c.line(cx, cy - q, cx, cy + q, 1, '#3a4a5c')
    for i in range(70):
        t = r.random() * 6.28; l = r.random() ** 1.6 * q * .8; c.circ(cx + math.cos(t) * l * 1.1 * math.cos(1) - math.sin(t) * l * .4, cy + math.sin(t) * l * .5 + math.cos(t) * l * .5, 1.8, TEAL, .7)


def match(c, x, y, w, h):
    """A football field from the stand."""
    c.rect(x, y, w, h, '#3f8f4a')
    for i in range(0, 8, 2):
        c.rect(x + i * w / 8, y + h * .2, w / 8, h * .8, '#4aa056')
    c.rect(x, y, w, h * .2, '#2a3350'); r = random.Random(2)
    for i in range(110):
        c.circ(x + r.random() * w, y + h * (.03 + r.random() * .13), h * .014, CLIPS[i % 7], .8)
    for a in ((.05, .28, .95, .28), (.5, .2, .5, 1), (.05, .28, .0, 1), (.95, .28, 1, 1)):
        c.line(x + a[0] * w, y + a[1] * h, x + a[2] * w, y + a[3] * h, max(1.5, h * .010), WHITE, .9)
    c.ring(x + w * .5, y + h * .62, h * .16, h * .010, WHITE, .9)
    for i in range(12):
        a, b = x + w * (.1 + r.random() * .8), y + h * (.38 + r.random() * .5); q = (CORAL, WHITE)[i % 2]; c.circ(a, b - h * .055, h * .018, '#d8a47c'); c.rect(a - h * .017, b - h * .04, h * .034, h * .05, q); c.rect(a - h * .012, b, h * .024, h * .035, '#1b2436')
    c.circ(x + w * .55, y + h * .66, h * .014, '#ffffff')


def feed(c, x, y, w, h, kind):
    """One source of the control room."""
    (lambda: broadcast(c, x, y, w, h, 0), lambda: broadcast(c, x, y, w, h, 1), lambda: weather(c, x, y, w, h), lambda: match(c, x, y, w, h), lambda: skyline(c, x, y, w, h), lambda: scope(c, x, y, w, h, 3), lambda: worldmap(c, x, y, w, h), lambda: bars(c, x, y, w, h), lambda: charts(c, x, y, w, h))[kind]()


def label(c, x, y, w, h, col, seed):
    """Name strip at the foot of a source."""
    c.rect(x, y + h * .88, w, h * .12, '#05060a'); c.rect(x + w * .36, y + h * .895, w * .28, h * .09, col, 3); c.label(x + w * .40, y + h * .915, w * .20, h * .05, '#0b0d16', .95, seed)


def timeline(c, x, y, w, h, seed=0):
    """Editing program: tracks with coloured clips, sound waves and a red play line."""
    c.rect(x, y, w, h, '#151927'); c.rect(x, y, w, h * .09, '#22283c'); c.label(x + w * .02, y + h * .03, w * .25, h * .035, '#8f97b5', .9, seed); r = random.Random(seed)
    for i in range(24):
        c.rect(x + w * (.11 + i * .037), y + h * .10, 1.5, h * (.045 if i % 4 else .07), '#56618a')
    for t in range(7):
        yy = y + h * (.19 + t * .112); hh = h * .098; c.rect(x, yy, w * .10, hh, '#22283c'); c.label(x + w * .015, yy + hh * .35, w * .05, hh * .28, INK, .9, t); c.circ(x + w * .085, yy + hh * .5, hh * .13, (GREEN, '#3a4260')[t % 3 == 2]); c.rect(x + w * .105, yy, w * .895, hh, '#1b2030'); p = .11 + r.random() * .05
        while p < .95:
            l = min(.99 - p, .05 + r.random() * (.20 if t != 1 else .09)); q = (VIOLET, AMBER, TEAL, BLUE, GREEN, GREEN, PINK)[t]
            if r.random() > (.45 if t < 2 else .10):
                c.rect(x + w * p, yy + 2, w * l - 3, hh - 4, q, 4, .85 if t < 4 else .35); c.rect(x + w * p, yy + 2, w * l - 3, hh * .22, q, 3)
                if t >= 4:
                    for k in range(int(l * w / 4)):
                        a = hh * .32 * abs(math.sin(k * .7 + t) * math.sin(k * .13 + seed)) + 1; c.rect(x + w * p + 3 + k * 4, yy + hh * .62 - a, 2.2, a * 2, q)
            p += l
    c.rect(x + w * .47, y + h * .09, 3, h * .91, CORAL); c.rect(x + w * .47 - 7, y + h * .09, 17, h * .03, CORAL, 3)


def bins(c, x, y, w, h):
    """Editing program: clips to choose from and the two pictures."""
    c.rect(x, y, w, h, '#151927'); c.rect(x, y, w, h * .07, '#22283c')
    for i in range(3):
        for j in range(4):
            a, b = x + w * (.015 + i * .125), y + h * (.10 + j * .225); feed(c, a, b, w * .115, h * .15, (i * 4 + j) % 9); c.label(a, b + h * .165, w * .08, h * .025, '#8f97b5', .9, i + j * 3)
    feed(c, x + w * .40, y + h * .10, w * .58, h * .58, 4); c.rect(x + w * .40, y + h * .71, w * .58, h * .02, '#2a3150'); c.rect(x + w * .40, y + h * .71, w * .27, h * .02, TEAL)
    for i in range(7):
        c.circ(x + w * (.54 + i * .05), y + h * .80, h * .030, (CORAL if i == 3 else '#3a4260')); c.circ(x + w * (.54 + i * .05), y + h * .80, h * .011, WHITE)
    for i in range(3):
        c.label(x + w * .42, y + h * (.88 + i * .035), w * (.5 - i * .1), h * .018, '#8f97b5', .8, i + 8)


def grade(c, x, y, w, h):
    """Colour correction: three wheels, a curve and sliders."""
    c.rect(x, y, w, h, '#151927'); feed(c, x + w * .02, y + h * .04, w * .46, h * .46, 0); scope(c, x + w * .50, y + h * .04, w * .48, h * .46, 5)
    for i in range(3):
        cx, cy, r = x + w * (.12 + i * .20), y + h * .72, h * .13
        for k in range(36):
            q = colorsys.hls_to_rgb(k / 36, .58, .75); c.ring(cx, cy, r, h * .022, '#%02x%02x%02x' % tuple(int(v * 255) for v in q), 1, k * 10, k * 10 + 11)
        c.circ(cx + r * (.2 - i * .15), cy - r * .2 * (i - 1), h * .014, WHITE); c.rect(cx - r, cy + r * 1.25, r * 2, h * .014, '#3a4260', 3); c.rect(cx - r, cy + r * 1.25, r * (1 + .2 * i), h * .014, CLIPS[i], 3)
    for i in range(9):
        c.rect(x + w * .68, y + h * (.57 + i * .045), w * .30, h * .012, '#3a4260', 3); c.circ(x + w * (.72 + .24 * ((i * 5) % 7) / 7), y + h * (.576 + i * .045), h * .014, CLIPS[i % 7])


# on the control desk --------------------------------------------------------------------------------------------------------
def _slab(m, W, D, h0, h1, c, r=.006):
    """Sloping case; returns slope in degrees and the length of its top."""
    mat = 'dark' if c[1] in '0123' else 'plastic'; m.prism([(-D / 2, .008), (-D / 2, h0), (D / 2, h1), (D / 2, .008)], W, -W / 2, 0, 0, mat, c, r, 'x', sharp=20)
    for x in (-W / 2 + .03, W / 2 - .03):
        for y in (-D / 2 + .03, D / 2 - .03):
            m.cyl(.011, .009, x, y, 0, mat='rubber', c='#15171d', n=12, bottom=True)
    return math.degrees(math.atan2(h1 - h0, D)), math.hypot(D, h1 - h0)


def _tbar(m, x, y, w=.060, L=.12, c=CORAL, t=.35):
    """Lever in a slot that fades from one picture to the next."""
    for q in (-.020, .020):
        m.box(.006, L, .0025, x + q, y, 0, 'dark', '#05060a', .0005, skip='-z')
    yy = y + (t - .5) * L * .8
    for q in (-.020, .020):
        m.tube([(x + q, yy, 0), (x + q, yy - .002, .038)], .0036, 'chrome', CHROME, 8)
    m.cyl(.0105, w, x - w / 2, yy - .002, .044, 'x', 'dark', BLACK, .004, 18, bottom=True); m.cyl(.0110, w * .36, x - w * .18, yy - .002, .044, 'x', 'satin', c, .001, 18, bottom=True)


def make_vmixer_1(m):
    W, D = .48, .27; c = tex.Canvas(1024, 640, '#20232e'); s = tex.Canvas(512, 144, '#05060a'); feed(s, 0, 0, 256, 144, 0); feed(s, 256, 0, 256, 144, 4); a, L = _slab(m, W, D, .030, .072, '#22252f')
    for q in (-1, 1):
        m.prism([(-D / 2 - .004, .006), (-D / 2 - .004, .034), (D / 2 + .002, .077), (D / 2 + .002, .006)], .010, q * (W / 2 + .004) - .005, 0, 0, 'satin', VIOLET, .002, 'x', sharp=20)
    with m.at(0, 0, .051, rx=a):
        p = Panel(m, c, 4, 4, W - .008, L - .008, 2120); m.quad(W - .008, L - .008, 0, 0, .0006, 'z', 'art', p.uv())
        with m.at(z=.0006):
            p.print_rect(-.062, -.028, .318, .176, '#171a23', .004); p.print_rect(.168, 0, .116, .245, '#171a23', .004)
            for j, (y, lit, on) in enumerate(((.026, 'red', 2), (-.022, 'green', 4))):
                p.caption(-.190, y + .0215, .05, seed=j + 2, h=.004)
                for i in range(8):
                    x = -.197 + i * .0385; p.button(x, y, .031, .029, '#c9ced8' if i < 6 else '#8d94a4', lit if i == on else None, .007); p.caption(x, y - .0195, .016, seed=i + j * 9, h=.0028)
            for i in range(8):
                x = -.197 + i * .0385; p.button(x, -.074, .026, .014, '#565c6c', {1: 'amber', 5: 'teal', 6: 'blue'}.get(i), .005); p.caption(x, -.0860, .016, seed=i + 30, h=.0026)
                p.knob(x, -.101, .0075, .012, '#3a4052', CLIPS[i % 7], i * 37 - 120)
            _tbar(m, .168, -.050); m.box(.100, .034, .004, .168, .070, 0, 'dark', BLACK, .002, skip='-z')
            for i in range(2):
                p.button(.146 + i * .044, .020, .036, .020, '#c9ced8', (None, 'amber')[i], .008)
            for i in range(4):
                m.box(.018, .018, .004, .1335 + i * .023, .070, .004, 'Led', b=.0015, led=('teal', 'blue', 'amber', 'white')[i], skip='-z')
            p.print_rect(-.062, .092, .318, .046, '#0c0d13', .003)
            for i in range(2):
                m.box(.086, .050, .003, -.170 + i * .096, .0915, 0, 'dark', BLACK, .002, skip='-z'); m.quad(.080, .045, -.170 + i * .096, .0915, .0034, 'z', 'Screen', region(i * 256, 0, 256, 144, 512, 144))
            for i in range(5):
                p.knob(-.020 + i * .022, .091, .0065, .011, '#2a2e3b', WHITE, i * 50 - 90)
    for i in range(8):
        m.plug(-.19 + i * .034, D / 2, .050, 'y', 'bnc')
    for i in range(3):
        m.plug(.10 + i * .028, D / 2, .050, 'y', 'rj45')
    m.plug(.20, D / 2, .046, 'y', 'iec'); m.look.screen = tex.save('vmixer_1_screen', s.a, 90); m.look.art = tex.save('vmixer_1', c.a, 92)


def make_vmixer_2(m):
    W, D = .90, .44; c = tex.Canvas(1792, 900, '#1b1e28'); s = tex.Canvas(768, 216, '#05060a'); feed(s, 0, 0, 384, 216, 0); s.rect(384, 0, 384, 216, '#0e1424')
    for i in range(4):
        for j in range(2):
            s.rect(396 + i * 93, 12 + j * 100, 84, 90, CLIPS[(i + j * 3) % 7], 10, .9 if (i + j) % 3 == 0 else .35); s.label(408 + i * 93, 50 + j * 100, 58, 14, WHITE, .95, i + j * 4)
    a, L = _slab(m, W, D, .030, .088, '#1b1e28')
    for q in (-1, 1):
        m.prism([(-D / 2 - .008, .005), (-D / 2 - .008, .036), (D / 2 - .004, .098), (D / 2 + .004, .090), (D / 2 + .004, .005)], .016, q * (W / 2 + .004) - .008, 0, 0, 'metal', '#9aa0ac', .003, 'x', sharp=20)
    m.box(W - .02, .012, .012, 0, -D / 2 - .003, .010, 'satin', VIOLET, .004)
    with m.at(0, 0, .059, rx=a):
        p = Panel(m, c, 4, 4, W - .012, L - .006, 2000); m.quad(W - .012, L - .006, 0, 0, .0006, 'z', 'art', p.uv()); R = random.Random(8)
        with m.at(z=.0006):
            # three banks with two rows of sources each
            for b in range(3):
                y0 = -.155 + b * .092; p.print_rect(-.130, y0 + .019, .610, .084, '#12141c', .004); p.print_rect(-.431 + .004, y0 + .019, .006, .078, CLIPS[b], .001)
                for r in range(2):
                    for i in range(16):
                        x = -.410 + i * .0345; y = y0 + r * .036; lit = None
                        if i == (3, 6, 9)[b] and r:
                            lit = 'red'
                        elif i == (5, 2, 11)[b] and not r:
                            lit = 'green'
                        elif i > 12 and R.random() > .4:
                            lit = ('amber', 'blue', 'teal', 'white')[R.randrange(4)]
                        p.button(x, y, .0275, .0255, '#aab0bf' if i < 13 else '#565c6c', lit, .007)
                    p.caption(.151, y0 + r * .036, .018, seed=b * 2 + r, h=.003)
                for i in range(16):
                    p.caption(-.410 + i * .0345, y0 + .0565, .014, CLIPS[i // 3 % 7], seed=i + b * 17, h=.0028)
                # transition part: lever and large buttons
                p.print_rect(.255, y0 + .019, .140, .084, '#262a37', .004); _tbar(m, .220, y0 + .019, .056, .066, (CORAL, TEAL, AMBER)[b], (.1, .9, .15)[b])
                for i in range(2):
                    for j in range(2):
                        p.button(.270 + i * .030, y0 + .002 + j * .034, .025, .024, '#c9ced8', {(0, 0): 'amber', (1, 1): 'red'}.get(((i + b) % 2, j)), .007)
            # top: two displays with soft buttons and knobs; right: joystick and number keys
            for i in range(2):
                x = -.325 + i * .215; m.box(.196, .116, .006, x, .156, 0, 'dark', BLACK, .003, skip='-z'); m.quad(.184, .1035, x, .156, .0065, 'z', 'Screen', region(i * 384, 0, 384, 216, 768, 216))
            for i in range(6):
                p.knob(.020 + (i % 3) * .034, .176 - (i // 3) * .038, .0095, .015, '#3a4052', CLIPS[i], i * 45 - 110)
            p.print_rect(.380, -.050, .095, .30, '#12141c', .004)
            for i in range(12):
                p.button(.353 + (i % 3) * .027, -.085 - (i // 3) * .026, .022, .020, '#c9ced8', 'amber' if i == 4 else None, .006)
            m.lathe([(.034, 0), (.034, .004, 1), (.028, .007), (.016, .010)], .380, .020, 0, mat='dark', c='#2a2e3b', n=28); m.ball(.017, .380, .020, .004, 'rubber', '#15171d', 16); m.tube([(.380, .020, .015), (.383, .018, .050)], .0055, 'chrome', CHROME, 10); m.lathe([(.007, 0), (.014, .008), (.015, .020, 1), (.011, .027), (0, .028)], .383, .018, .046, mat='dark', c='#1c1f29', n=18); m.ring(.0345, .0014, .380, .020, .002, mat='Led', n=28, m=5, led='teal')
            p.print_rect(.255, .156, .245, .108, '#12141c', .004)
            for i in range(7):
                for j in range(3):
                    p.button(.158 + i * .032, .190 - j * .033, .026, .024, '#565c6c', ('teal', None, 'blue', None, 'amber', None, 'white', 'red', None)[(i * 2 + j * 5) % 9], .006)
    for i in range(14):
        m.plug(-.40 + i * .034, D / 2, .062, 'y', 'bnc')
    for i in range(4):
        m.plug(.12 + i * .03, D / 2, .062, 'y', 'rj45')
    for i in range(2):
        m.plug(.30 + i * .07, D / 2, .055, 'y', 'iec')
    m.look.screen = tex.save('vmixer_2_screen', s.a, 90); m.look.art = tex.save('vmixer_2', c.a, 92)


def make_intercom(m):
    W, D = .25, .22; c = tex.Canvas(768, 720, '#262a37'); a, L = _slab(m, W, D, .034, .082, '#262a37')
    with m.at(0, 0, .058, rx=a):
        p = Panel(m, c, 4, 4, W - .006, L - .006, 3000); m.quad(W - .006, L - .006, 0, 0, .0006, 'z', 'art', p.uv())
        with m.at(z=.0006):
            p.print_rect(-.020, -.030, .196, .140, '#171a23', .005)
            for i in range(4):
                for j in range(3):
                    x, y = -.095 + i * .050, .018 - j * .045; cc = CLIPS[(i + j * 4) % 7]; p.print_rect(x, y + .0165, .038, .009, '#05060a', .001); p.caption(x, y + .0165, .026, cc, .0042, i + j * 4, .95); p.button(x, y - .004, .038, .024, '#c9ced8', {1: 'red', 4: 'green', 10: 'amber'}.get(i + j * 4), .007)
            p.knob(.103, -.030, .0125, .018, '#15171d', TEAL, 40); p.knob(.103, -.075, .0095, .014, '#15171d', AMBER, -30)
            # loudspeaker behind holes
            p.print_rect(-.052, .077, .130, .050, '#171a23', .005); x, y = p.xy(-.113, .100); holes(c, x, y, .122 * 3000, .046 * 3000, 15, 4.5, '#020306')
            m.lathe([(.017, 0), (.017, .010, 1), (.012, .016), (.008, .017)], .075, .078, 0, mat='dark', c='#15171d', n=22)
    # bent microphone, its ring lights when somebody talks
    z = .088; P = [(.075, .070, z - .012), (.075, .074, z + .07), (.073, .062, z + .145), (.066, .020, z + .190), (.062, -.012, z + .188)]; m.tube(P, .0042, 'dark', '#2a2e3b', 9, 6); m.ring(.0095, .0022, .062, -.014, z + .1875, '-y', 'OnAir', n=18, m=6); m.lathe([(.008, 0), (.0125, .005), (.0135, .026), (.009, .038), (0, .041)], .062, -.014, z + .1875, '-y', 'rubber', '#262932', 20, sharp=70)
    for i in range(3):
        m.plug(-.06 + i * .04, D / 2, .050, 'y', ('xlr', 'rj45', 'jack')[i])
    m.look.art = tex.save('intercom', c.a, 92)


def make_captions(m):
    """Keyboard for titles with a small screen that shows the title over the picture."""
    W, D = .44, .20; s = tex.Canvas(768, 432); feed(s, 0, 0, 768, 432, 4); s.rect(60, 290, 560, 58, VIOLET, 6); s.rect(60, 352, 420, 40, WHITE, 6); s.label(84, 308, 420, 24, '#ffffff', .98, 3); s.label(84, 364, 300, 16, '#2b3350', .95, 5); s.frame(38, 22, 692, 388, 2, WHITE, 0, .5)
    with m.at(0, -.07, 0):
        a, L = _slab(m, W, D, .016, .034, '#2a2e3b', .004); r = random.Random(5)
        with m.at(0, 0, .0252, rx=a):
            for j in range(5):
                for i in range(15):
                    x = -.190 + i * .0222 + (j % 2) * .003; y = .070 - j * .0222 - (.005 if j else 0)
                    if j == 4 and 3 <= i <= 8:
                        if i == 3:
                            m.box(.130, .0185, .007, x + .0555, y, 0, 'plastic', '#dfe3ea', .002, skip='-z')
                        continue
                    if j == 0 and i % 3 == 1:
                        m.box(.0185, .0165, .007, x, y, 0, 'Led', b=.002, led=('teal', 'amber', 'blue', 'red', 'green')[i // 3], skip='-z')
                    else:
                        cc = (VIOLET if j == 0 else '#8d94a4' if i in (0, 13, 14) or j == 4 else '#dfe3ea'); m.box(.0185, .0185 if j else .0165, .007, x, y, 0, 'plastic', cc, .002, skip='-z')
            # wide key that puts the title on the air, and a dial
            m.box(.050, .040, .009, .175, -.046, 0, 'OnAir', b=.003, skip='-z'); m.lathe([(.022, 0), (.022, .010, 1), (.018, .014), (0, .014)], .175, .040, 0, mat='metal', c=STEEL, n=28); m.cyl(.005, .001, .175, .052, .014, mat='dark', c=BLACK, n=10, b=0); m.ring(.0235, .0013, .175, .040, .001, mat='Led', n=28, m=5, led='teal')
    m.box(.17, .11, .010, 0, .115, 0, 'dark', BLACK, .004, 1); m.tube([(0, .135, .008), (0, .142, .09), (0, .118, .165)], .010, 'metal', '#8d94a4', 10)
    with m.at(0, .092, .165):
        m.monitor(.34, .202, (0, 0, 1, 1), 14)
    m.cable([(.10, .030, .012), (.13, .07, .007), (.08, .14, .010), (.02, .150, .08)], .0026); m.look.screen = tex.save('captions_screen', s.a, 90)


def make_lightdesk(m):
    W, D = .58, .36; c = tex.Canvas(1280, 860, '#23262f'); s = tex.Canvas(640, 200, '#070b14'); a, L = _slab(m, W, D, .028, .080, '#23262f')
    for i in range(10):
        q = 32 + i * 64; cc = (CORAL, AMBER, '#ffe27a', GREEN, TEAL, BLUE, VIOLET, PINK, WHITE, AMBER)[i]; v = (.9, .7, .4, .8, .3, .95, .6, .2, .75, .5)[i]; s.circ(q, 52, 24, cc, .25 + .75 * v); s.ring(q, 52, 27, 4, cc); s.rect(q - 9, 92, 18, 76, '#1b2236', 5); s.rect(q - 9, 92 + 76 * (1 - v), 18, 76 * v, cc, 5); s.label(q - 18, 180, 36, 9, '#8f97b5', .9, i)
    for q in (-1, 1):
        m.prism([(-D / 2 - .004, .005), (-D / 2 - .004, .034), (D / 2 - .004, .089), (D / 2 + .002, .084), (D / 2 + .002, .005)], .013, q * (W / 2 + .004) - .0065, 0, 0, 'walnut', '#ffffff', .003, 'x', sharp=20)
    with m.at(0, 0, .054, rx=a):
        p = Panel(m, c, 4, 4, W - .010, L - .006, 2200); m.quad(W - .010, L - .006, 0, 0, .0006, 'z', 'art', p.uv())
        with m.at(z=.0006):
            p.print_rect(-.060, -.073, .430, .200, '#171a23', .005)
            for i in range(12):
                x = -.252 + i * .0350; cc = (CORAL, AMBER, '#ffe27a', GREEN, TEAL, BLUE)[i % 6]; p.fader(x, -.060, .125, (.9, .7, .4, .8, .3, .95, .6, .2, .75, .5, .1, .65)[i], '#e8eaf0', .0135, cc); p.button(x, -.148, .018, .013, '#565c6c', ('amber', None, 'teal', None, 'green', None)[(i * 5) % 6], .004); p.caption(x, .018, .016, cc, .0036, i)
            p.print_rect(.220, -.073, .108, .200, '#2c303d', .005)
            for i in range(2):
                p.fader(.198 + i * .044, -.060, .125, (.85, .6)[i], (CORAL, TEAL)[i], .020, '#ffffff'); p.button(.198 + i * .044, -.148, .030, .015, '#c9ced8', ('red', None)[i], .006)
            m.box(.330, .112, .005, -.108, .104, 0, 'dark', BLACK, .003, skip='-z'); m.quad(.316, .099, -.108, .104, .0055, 'z', 'Screen')
            for i in range(4):
                x = .095 + i * .050; p.knob(x, .135, .0125, .018, '#15171d', (CORAL, GREEN, BLUE, WHITE)[i], i * 60 - 90); m.ring(.0165, .0012, x, .135, .0005, mat='Led', n=24, m=5, led=('red', 'green', 'blue', 'white')[i]); p.button(x, .088, .030, .018, '#565c6c', ('teal', None, 'amber', None)[i], .005); p.button(x, .060, .030, .018, '#565c6c', (None, 'blue', None, None)[i], .005)
    # lamp on a bent neck
    m.tube([(.27, .165, .080), (.268, .168, .17), (.24, .135, .225), (.20, .080, .232)], .0035, 'dark', '#2a2e3b', 8, 5); m.box(.022, .050, .012, .190, .066, .226, 'dark', BLACK, .004, rot=(8, 0, -36)); m.quad(.016, .040, .190, .066, .2235, '-z', 'Glow')
    for i in range(5):
        m.plug(-.20 + i * .05, D / 2, .055, 'y', 'xlr')
    m.plug(.16, D / 2, .050, 'y', 'iec'); m.look.glow = '#ffe2b0'; m.look.screen = tex.save('lightdesk_screen', s.a, 90); m.look.art = tex.save('lightdesk', c.a, 92)


# furniture of the control room ------------------------------------------------------------------------------------------------
def make_videodesk(m):
    """Long desk; the crew sits at the front (-Y) and looks over it to the monitor wall behind (+Y)."""
    T = .74; s = tex.Canvas(1536, 300, '#0e1424')
    for i in range(3):
        feed(s, i * 384, 0, 384, 216, (5, 8, 6)[i])
    s.rect(1152, 0, 384, 216, '#0e1424')
    for i in range(6):
        s.rect(1162, 10 + i * 34, 364, 28, '#1d4a52' if i == 1 else '#16203a', 5); s.rect(1162, 10 + i * 34, 7, 28, CLIPS[i], 2); s.label(1180, 18 + i * 34, 170 + (i * 37) % 90, 11, WHITE, .95, i); s.label(1460, 18 + i * 34, 50, 10, '#8f97b5', .9, i + 9)
    for i in range(4):
        s.rect(i * 384, 220, 384, 80, '#05060a'); _clock_digits(s, i * 384 + 60, 232, 56, ('104259', '000317', '001205', '235940')[i], (CORAL, AMBER, TEAL, GREEN)[i])
    F = [(-1.46, .02), (-1.10, .10), (-.55, .14), (0, .15), (.55, .14), (1.10, .10), (1.46, .02)]
    f = _curve(F, 5); top = f + [(1.46, .94), (-1.46, .94)]
    m.prism(top, .034, 0, 0, T - .034, 'walnut', '#ffffff', .004); m.prism([(x * .985, max(y + .05, .0) if y < .5 else .60) for x, y in top], .0016, 0, 0, T - .0006, 'matte', '#2c3040', .0003, bottom=False)
    m.sweep([(-.012, -.030), (.014, -.026), (.018, -.016), (.014, -.004), (-.012, .0)], [(x, y, T) for x, y in f], 'rubber', '#1a1c24')
    # cabinets, cheeks and a closed front at the back with lit gap
    for x in (-1.43, 0, 1.43):
        m.box(.045, .74, T - .034, x, .53, 0, 'satin', '#3a4058', .006, 1); m.box(.050, .70, .03, x, .53, 0, 'dark', BLACK, .003)
    m.box(2.84, .025, .52, 0, .88, .14, 'satin', '#3a4058', .004); m.box(2.80, .008, .012, 0, .896, .680, 'Led', b=.002, led='blue')
    for i in range(7):
        m.box(.004, .004, .50, -1.2 + i * .4, .893, .15, 'dark', BLACK, 0)
    for q in (-1, 1):
        x = q * 1.17; m.box(.44, .46, .60, x, .62, .06, 'satin', '#4a516b', .006, 1)
        if q < 0:
            for i in range(3):
                m.box(.415, .014, .185, x, .386, .070 + i * .195, 'satin', '#5a6280', .005, 1); m.box(.14, .014, .012, x, .378, .215 + i * .195, 'metal', STEEL, .003)
        else:
            m.box(.40, .010, .56, x, .386, .08, 'dark', BLACK, .003); m.vents(.34, .30, x, .380, .42, 14, '-y')
            for i in range(4):
                m.led(x - .13 + i * .022, .380, .18, '-y', .004, ('green', 'green', 'blue', 'amber')[i])
    # cable tray with cables
    m.box(1.7, .16, .005, 0, .72, .52, 'galv', '#aab0bc', .001)
    for i, cc in enumerate((BLACK, VIOLET, '#e3b43a', BLUE, BLACK)):
        m.cable([(-.84, .66 + i * .028, .530), (-.3, .72 - i * .012, .534), (.3, .67 + i * .024, .532), (.84, .74 - i * .020, .530)], .006, cc, 6)
    # bridge with four low screens, clocks, speakers
    zb = T + .125; m.box(2.86, .30, .024, 0, .785, zb, 'walnut', '#ffffff', .004); m.box(2.80, .012, .101, 0, .660, T + .012, 'dark', '#1b1e28', .003); m.box(2.78, .006, .008, 0, .641, zb - .010, 'Glow', b=0)
    for x in (-1.41, -.47, .47, 1.41):
        m.box(.022, .27, .125, x, .79, T, 'satin', '#3a4058', .003)
    for i in range(4):
        x = (-.99, -.345, .345, .99)[i]; m.box(.28, .006, .060, x, .6525, T + .034, 'glossdark', '#05060a', .002); m.quad(.264, .050, x, .6485, T + .064, '-y', 'Screen', region(i * 384, 222, 384, 76, 1536, 300))
        with m.at(x, .800, zb + .024):
            m.box(.17, .12, .008, 0, 0, 0, 'dark', BLACK, .003, 1); m.box(.035, .020, .05, 0, .020, .006, 'dark', BLACK, .004)
            with m.at(0, -.010, .160, rz=-x * 11):
                m.monitor(.43, .250, region(i * 384, 0, 384, 216, 1536, 300), 10)
        for k in range(5):
            m.plug(x - .25 + k * .022, .654, T + .062, '-y', 'jack') if x < 1 else None
    for x in (-1.345, 1.345):
        with m.at(x, .790, zb + .024, rz=-x * 14):
            m.box(.15, .15, .24, 0, 0, 0, 'satin', '#e9ecf2', .012, 2); m.ring(.050, .006, 0, -.076, .085, '-y', 'rubber', '#15171d', 28, 6); m.lathe([(.046, .0), (.026, -.016), (.014, -.012), (0, -.004)], 0, -.0765, .085, '-y', 'dark', '#3a3f4f', 26); m.lathe([(.026, .001), (.016, -.006), (.011, .002), (0, .006)], 0, -.0765, .175, '-y', 'dark', '#15171d', 20); m.led(.05, -.076, .225, '-y', .003, 'teal')
    # things the crew leaves between the equipment: the slots themselves stay free
    with m.at(1.335, .44, T):
        deskphone(m, 0, 0, 0, -8, region(0, 222, 384, 76, 1536, 300))
    m.mug(1.34, .20, T, '#a98bff', 200)
    tumbler(m, -.105, .18, T, .8); cans(m, 0, .80, zb + .024, 20, VIOLET)
    for x, cc, rz in ((-.62, VIOLET, 176), (.62, '#3fb6a8', 185)):
        with m.at(x, -.42, 0, rz=rz):
            m.chair(cc, lift=.49)
    m.place('place_seat1', -.62, -.42, 0, 180); m.place('place_seat2', .62, -.42, 0, 180)
    for k, x in (('intercom', -1.26), ('vmixer', -.62), ('captions', .17), ('lightdesk', .83)):
        m.place('slot_' + k, x, .375 if k != 'captions' else .40, T + .001, 0)
    m.look.screen = tex.save('videodesk_screen', s.a, 90)


SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}


def _clock_digits(c, x, y, h, text, col):
    """Six digits of bars, as on a studio clock."""
    w = h * .55; t = h * .13; off = '#16131c'
    for i, ch in enumerate(text):
        X = x + i * w * 1.28 + (i // 2) * w * .45
        for k, (a, b, p, q) in dict(a=(0, 0, w, t), g=(0, (h - t) / 2, w, t), d=(0, h - t, w, t), f=(0, 0, t, h / 2), b=(w - t, 0, t, h / 2), e=(0, h / 2, t, h / 2), c=(w - t, h / 2, t, h / 2)).items():
            c.rect(X + a + 1, y + b + 1, p - 2, q - 2, col if k in SEG[ch] else off, t * .4)
        if i in (1, 3):
            for q in (.30, .66):
                c.rect(X + w * 1.22, y + h * q, t, t, col, 2)


def make_monitorwall(m):
    """Free standing wall of monitors: programme and preview above, twelve sources below."""
    s = tex.Canvas(1536, 1160, '#05060a'); feed(s, 0, 0, 768, 432, 0); feed(s, 768, 0, 768, 432, 3); kinds = (1, 4, 2, 6, 3, 8, 0, 5, 7, 4, 1, 2)
    for i, k in enumerate(kinds):
        x, y = (i % 4) * 384, 436 + (i // 4) * 216; feed(s, x, y, 384, 216, k); label(s, x, y, 384, 216, (CORAL if i == 0 else GREEN if i == 4 else '#8f97b5'), i)
    s.rect(0, 1084, 768, 76, '#08060a'); _clock_digits(s, 130, 1092, 60, '200459', CORAL); s.rect(768, 1084, 768, 76, '#0b1424'); _meters(s, 780, 1090, 740, 62, 16, 2)
    R = lambda x, y, w, h: region(x, y, w, h, 1536, 1160); yb = .20
    # frame: four posts on feet, cross tubes, diagonal braces, ballast
    for x in (-1.36, -.455, .455, 1.36):
        m.box(.050, .050, 2.20, x, yb, .03, 'dark', '#2a2e3b', .005, 1); m.box(.070, .90, .030, x, .0, 0, 'dark', '#2a2e3b', .006, 1); m.bar((x, yb + .24, .03), (x, yb + .02, .75), .016, 'dark', '#2a2e3b', 10)
        for y in (-.42, .42):
            m.cyl(.026, .010, x, y, 0, mat='rubber', c='#0c0d12', n=14, bottom=True)
    for z in (.42, .90, 1.28, 2.18):
        m.box(2.78, .035, .040, 0, yb - .035, z, 'metal', '#5b6170', .004)
    for x in (-.91, .91):
        m.box(.62, .22, .09, x, yb + .10, .030, 'dark', BLACK, .010, 1)
    fy = yb - .085
    # two large pictures with a live lamp above
    for q in (-1, 1):
        with m.at(q * .705, fy, 1.800):
            m.monitor(1.36, .785, R(0 if q < 0 else 768, 0, 768, 432), 0, bezel=.010, t=.045)
        m.box(1.30, .030, .022, q * .705, fy, 2.200, 'dark', BLACK, .004)
        if q < 0:
            m.box(1.24, .010, .014, q * .705, fy - .016, 2.204, 'OnAir', b=.003)
        else:
            m.box(1.24, .010, .014, q * .705, fy - .016, 2.204, 'Led', b=.003, led='green')
    # twelve sources in two rows, slightly tilted upwards
    for i in range(12):
        x = -1.160 + (i % 6) * .464
        with m.at(x, fy - .010, 1.240 - (i // 6) * .282):
            m.monitor(.455, .268, R((i % 4) * 384, 436 + (i // 4) * 216, 384, 216), 0 if i < 6 else 4, bezel=.006)
    # clock and level meter on a strip under them
    m.box(2.78, .050, .150, 0, fy + .010, .645, 'dark', '#1b1e28', .006, 1); m.box(.70, .010, .110, -.52, fy - .018, .665, 'glossdark', '#05060a', .003); m.quad(.68, .068, -.52, fy - .0238, .720, '-y', 'Screen', R(0, 1084, 768, 76)); m.box(.70, .010, .110, .52, fy - .018, .665, 'glossdark', '#05060a', .003); m.quad(.68, .068, .52, fy - .0238, .720, '-y', 'Screen', R(768, 1084, 768, 76))
    for q in (-1, 1):
        x = q * 1.14; m.ring(.045, .004, x, fy - .016, .720, '-y', 'satin', VIOLET, 28, 6); m.lathe([(.044, 0), (.022, -.010), (0, -.006)], x, fy - .0165, .720, '-y', 'dark', '#15171d', 26)
        for k in range(3):
            m.led(x - q * .10, fy - .016, .70 + k * .02, '-y', .004, ('green', 'teal', 'off')[k])
    m.box(.020, .006, .150, 0, fy - .016, .645, 'satin', VIOLET, 0)
    # shelf with converters and cables that come together behind
    m.box(2.70, .30, .022, 0, yb - .06, .400, 'dark', '#2a2e3b', .004); r = random.Random(3)
    for i in range(7):
        x = -1.15 + i * .38; m.box(.25, .17, .055, x, yb - .08, .422, ('metal', 'dark')[i % 2], (STEEL, GRAPH)[i % 2], .004)
        for k in range(4):
            m.led(x - .09 + k * .016, yb - .166, .452, '-y', .0035, ('green', 'blue', 'amber', 'green')[(k + i) % 4])
        m.box(.05, .002, .018, x + .07, yb - .1665, .440, 'satin', CLIPS[i], 0)
        m.cable([(x, yb, .45), (x + .03, yb + .06, .60), (x * .9, yb + .07, .95), (x * .8, yb + .075, 1.25), (x * .8, yb + .02, 1.5)], .006, (BLACK, VIOLET, BLUE)[i % 3], 6)
    m.cable([(-1.3, yb + .07, .50), (-.5, yb + .09, .36), (.4, yb + .085, .38), (1.3, yb + .07, .48)], .012, BLACK, 8); m.cable([(1.3, yb + .07, .48), (1.33, yb + .10, .24), (1.31, yb + .15, .07), (1.24, yb + .21, .018), (1.10, yb + .26, .013)], .010, BLACK, 8)
    m.look.screen = tex.save('monitorwall_screen', s.a, 90)


def make_editdesk(m):
    T = .745; s = tex.Canvas(1536, 870, '#05060a'); timeline(s, 0, 0, 768, 432, 3); bins(s, 768, 0, 768, 432); grade(s, 0, 436, 768, 432); s.rect(768, 436, 768, 432, '#0b1424'); _meters(s, 790, 460, 720, 380, 8, 4)
    R = lambda x, y, w=768, h=432: region(x, y, w, h, 1536, 870); yc = .46
    # top with a cut-out for the editor, sit-stand legs
    P = [(-.94, .10), (-.58, .04)] + [(-.58 + .145 * i, .04 + .10 * math.sin(i / 8 * math.pi)) for i in range(1, 8)] + [(.58, .04), (.94, .10), (.94, .90), (-.94, .90)]
    m.prism(P, .030, 0, 0, T - .030, 'oak', '#ffffff', .005); m.box(1.20, .30, .0018, 0, .30, T - .0004, 'leather', '#33384a', .0006, skip='-z')
    for q in (-1, 1):
        x = q * .68; m.box(.085, .74, .035, x, .47, .012, 'satin', '#e9ecf2', .008, 1); m.box(.085, .060, .36, x, .52, .045, 'satin', '#e9ecf2', .004); m.box(.066, .044, .34, x, .52, .38, 'metal', STEEL, .003); m.box(.08, .60, .030, x, .48, T - .060, 'satin', '#e9ecf2', .004)
        for y in (.13, .81):
            m.cyl(.022, .012, x, y, 0, mat='rubber', c='#15171d', n=12, bottom=True)
    m.box(1.30, .05, .030, 0, .52, T - .062, 'satin', '#e9ecf2', .004); m.box(1.10, .14, .005, 0, .70, T - .14, 'galv', '#aab0bc', .001)
    for i, cc in enumerate((BLACK, BLUE, VIOLET)):
        m.cable([(-.5, .66 + i * .03, T - .130), (0, .72 - i * .02, T - .128), (.5, .67 + i * .03, T - .130), (.66, .60, .40), (.68, .58, .06), (.80, .70, .012)], .005, cc, 6, 3)
    m.box(.09, .035, .020, -.44, .085, T - .050, 'dark', BLACK, .003); m.led(-.42, .066, T - .040, '-y', .003, 'teal')
    # shelf on top with three screens and two speakers
    zs = T + .11; m.box(1.80, .26, .022, 0, .76, zs, 'oak', '#ffffff', .004)
    for x in (-.86, -.30, .30, .86):
        m.box(.020, .24, .11, x, .76, T, 'satin', '#e9ecf2', .003)
    m.box(.40, .20, .045, -.58, .75, T, 'metal', STEEL, .006, 1); m.led(-.44, .649, T + .022, '-y', .003, 'white'); m.box(.18, .22, .07, .46, .74, T, 'dark', GRAPH, .006, 1); m.box(.18, .22, .07, .68, .74, T, 'dark', GRAPH, .006, 1)
    for x in (.46, .68):
        m.led(x - .06, .6295, T + .035, '-y', .004, 'blue'); m.box(.06, .002, .020, x + .03, .6295, T + .025, 'satin', VIOLET, 0)
    for i, (x, y, rz, w, h) in enumerate(((-.575, .690, 20, .56, .325), (0, .745, 0, .60, .348), (.575, .690, -20, .56, .325))):
        m.tube([(x, .80, zs + .02), (x, .80, zs + .20), (x, y + .01, zs + .22)], .014, 'metal', STEEL, 10); m.box(.20, .15, .010, x, .79, zs + .022, 'metal', STEEL, .004, 1)
        with m.at(x, y, zs + .225, rz=rz):
            m.monitor(w, h, (R(768, 0), R(0, 0), R(0, 436))[i], 4)
    with m.at(.0, .735, zs + .400):
        m.box(.50, .030, .014, 0, 0, 0, 'dark', BLACK, .004); m.quad(.48, .016, 0, 0, -.0006, '-z', 'Glow')
    for q in (-1, 1):
        with m.at(q * .845, .52, T, rz=-q * 24):
            m.lathe([(.055, 0), (.055, .006, 1), (.03, .012), (.014, .02)], mat='dark', c=BLACK, n=24); m.cyl(.010, .05, z=.012, mat='metal', c=STEEL, n=12); m.box(.145, .17, .235, 0, 0, .055, 'walnut', '#ffffff', .008, 1); m.box(.135, .006, .225, 0, -.0865, .060, 'dark', '#1b1e28', .004)
            m.ring(.046, .006, 0, -.091, .125, '-y', 'rubber', '#0c0d12', 28, 6); m.lathe([(.043, 0), (.024, -.012), (.013, -.010), (0, -.003)], 0, -.0915, .125, '-y', 'satin', '#e3b43a', 26); m.lathe([(.022, .001), (.013, -.005), (.009, .002), (0, .004)], 0, -.0905, .225, '-y', 'dark', '#3a3f4f', 20); m.led(.05, -.0900, .075, '-y', .003, 'teal')
    # keyboard with coloured keys, jog wheel, tablet with a pen
    keyboard(m, -.10, .255, T + .0015, 0, '#2a2e3b', '#3a4052'); r = random.Random(4)
    for i in range(16):
        m.box(.0145, .0145, .0012, -.290 + (i * 5 % 17) * .0228, .222 + (i % 4) * .0222, T + .0195, 'satin', CLIPS[i % 7], 0)
    with m.at(.270, .250, T + .0015, rz=-7):
        m.prism(rounded(.20, .17, .02, 5), .022, mat='dark', c='#1b1e28', b=.005); m.lathe([(.052, 0), (.052, .014, 1), (.046, .020), (.020, .018), (0, .018)], .0, -.018, .022, mat='metal', c=STEEL, n=40); m.ring(.0545, .0016, .0, -.018, .0225, mat='Led', n=40, m=5, led='teal'); m.lathe([(.011, .0), (.010, -.003), (0, -.004)], .026, -.018, .0425, mat='dark', c='#5b6170', n=14); m.ring(.0525, .0012, 0, -.018, .030, mat='rubber', c='#3a3f4f', n=40, m=5)
        for i in range(6):
            m.box(.022, .016, .006, -.070 + i * .028, .058, .021, 'Led' if i in (1, 4) else 'plastic', '#c9ced8', .002, led=('teal', 'red')[i == 4], skip='-z')
        for i in range(4):
            m.box(.018, .018, .006, (-.078, .078)[i % 2], .020 - (i // 2) * .045, .021, 'plastic', (VIOLET, AMBER, '#c9ced8', '#c9ced8')[i], .002, skip='-z')
    mouse(m, .435, .250, T, -8, '#2a2e3b'); m.mug(-.60, .30, T, TEAL, 150); cans(m, -.66, .46, T, 30, AMBER); m.paper(.21, .297, .68, .28, T + .001, -14, seed=7, lines=11)
    for i, cc in enumerate(('#ffe27a', '#ff9fc9', '#9fe6de')):
        m.note(-.79 + i * .07, .20 + i * .012, T + .001, 'z', cc, .052, 8 - i * 9)
    for i in range(4):
        m.box(.075, .048, .013, -.44 + (i % 2) * .004, .40, T + .002 + i * .0135, 'dark', (GRAPH, VIOLET, GRAPH, TEAL)[i], .003, rot=(0, 0, i * 5 - 6))
    with m.at(0, -.36, 0, rz=178):
        m.chair(VIOLET, lift=.48)
    m.place('place_seat', 0, -.36, 0, 180); m.look.screen = tex.save('editdesk_screen', s.a, 90)


# the video rack and what goes in ------------------------------------------------------------------------------------------------
def make_videorack(m):
    """Light grey rack on castors with a violet strip, its own small monitor, a coax patch field and a glass side: not the black audio rack."""
    W, D, H = .66, .82, 2.02; f = -D / 2; fr = -.355; z0 = .11; g = '#dfe3ea'; s = tex.Canvas(768, 432); feed(s, 0, 0, 384, 216, 0); feed(s, 384, 0, 384, 216, 5); feed(s, 0, 216, 384, 216, 4); feed(s, 384, 216, 384, 216, 7); s.rect(382, 0, 4, 432, '#05060a'); s.rect(0, 214, 768, 4, '#05060a')
    for x in (-W / 2 + .03, W / 2 - .03):
        for y in (f + .03, D / 2 - .03):
            m.box(.060, .060, H - .15, x, y, .075, 'satin', g, .014, 2); m.cyl(.030, .024, x - .012, y, .030, 'x', 'rubber', '#15171d', .005, 18, bottom=True); m.box(.05, .05, .018, x, y, .060, 'metal', '#8d94a4', .003)
    m.box(W, D, .045, 0, 0, .065, 'satin', g, .010, 1); m.box(W, D, .060, 0, 0, H - .085, 'satin', g, .014, 2)
    for i in range(2):
        m.fan(.075, 0, -.15 + i * .28, H - .0255, 'z', 9, '#3a3f4f', guard_c='#8d94a4')
    # violet light strips down both front posts, dark inner walls, glass sides
    for q in (-1, 1):
        m.box(.010, .004, H - .36, q * (W / 2 - .030), f - .0005, .20, 'Led', b=.0015, led='blue'); m.box(.004, D - .13, H - .22, q * (W / 2 - .016), 0, .11, 'dark', '#2b2440', 0)
        m.quad(D - .13, H - .24, q * (W / 2 - .004), 0, H / 2 - .02, 'x' if q > 0 else '-x', 'Glass')
        for z in (.55, 1.10, 1.65):
            m.box(.014, D - .12, .022, q * (W / 2 - .010), 0, z, 'satin', g, .003)
        for y, k in ((fr, '-y'), (D / 2 - .08, 'y')):
            m.box(.030, .0025, 40 * U, q * .2515, y, z0, 'metal', STEEL, .0006); m.box(.0025, .05, 40 * U, q * .2665, y + (.025 if k == '-y' else -.025), z0, 'metal', STEEL, 0)
            if k == '-y':
                for i in range(80):
                    m.quad(.0085, .0085, q * .2385, y - .0014, z0 + (i + .5) * U / 2, '-y', 'dark', c='#05060a')
        for i in range(0, 32, 4):
            for u in (.6, 2.4):
                zz = z0 + 40 * U - (i + u) * U; m.box(.012, .004, .012, q * .2385, fr - .0016, zz - .006, 'metal', '#d8c48a', .0015)
        # combs that hold coax cables in violet, yellow and blue
        for i in range(10):
            m.box(.030, .034, .005, q * .283, fr - .012, .24 + i * .17, 'plastic', VIOLET, .001)
        for i, cc in enumerate((VIOLET, '#e3b43a', BLUE, WHITE)):
            m.cable([(q * (.273 + .006 * i), fr - .020 - .006 * (i % 2), z) for z in (1.80, 1.5, 1.2, .9, .6, .42)] + [(q * .255, fr - .03, .34 - i * .01)], .0036, cc, 6, 2)
    for i in range(8):
        m.place('slot_%d' % (i + 1), 0, fr + .2 - .0025, z0 + 40 * U - (4 * i + 3) * U); zz = z0 + 40 * U - (4 * i + 4) * U
        m.box(.482, .0025, U - .001, 0, fr - .0025, zz, 'satin', '#8f95a8', .0008); m.box(.055, .002, .014, -.17, fr - .0045, zz + .015, 'satin', CLIPS[i % 7], 0); m.quad(.10, .006, -.07, fr - .0050, zz + .022, '-y', 'dark', c='#3a4052')
        for q in (-1, 1):
            m.screw(q * .232, fr - .0038, zz + U / 2)
    # below: monitor with four pictures, patch field for coax with short cables, power strip
    zz = z0; m.box(.482, .010, U - .002, 0, fr - .005, zz, 'dark', GRAPH, .002)
    for i in range(8):
        m.led(-.19 + i * .03, fr - .010, zz + .022, '-y', .0035, 'green' if i != 5 else 'amber')
    m.box(.06, .006, .016, .18, fr - .010, zz + .014, 'Led', b=.002, led='teal')
    zz += U; m.box(.482, .012, 4 * U - .002, 0, fr - .006, zz, 'dark', '#1b1e28', .003); m.box(.270, .010, .160, -.090, fr - .015, zz + .009, 'glossdark', '#05060a', .003); m.quad(.256, .144, -.090, fr - .0206, zz + .089, '-y', 'Screen')
    for i in range(3):
        m.knob(.100 + i * .045, fr - .012, zz + .135, '-y', .010, .014, '#3a4052', CLIPS[i], 16, i * 50 - 60)
    for i in range(8):
        m.box(.026, .006, .020, .088 + (i % 4) * .032, fr - .014, zz + .030 + (i // 4) * .036, 'Led' if i in (0, 5) else 'plastic', '#aab0bf', .002, led=('red', 'green')[i == 5])
    zz += 4 * U; m.box(.482, .010, 3 * U - .002, 0, fr - .005, zz, 'satin', '#8f95a8', .002)
    for j in range(3):
        for i in range(16):
            m.plug(-.195 + i * .026, fr - .010, zz + .026 + j * .038, '-y', 'bnc')
    for a, b, j, k, cc in ((1, 4, 2, 0, VIOLET), (3, 6, 1, 1, '#e3b43a'), (7, 9, 2, 0, BLUE), (10, 13, 1, 2, WHITE), (12, 15, 0, 1, VIOLET)):
        x0, x1 = -.195 + a * .026, -.195 + b * .026; y = fr - .018; A, B = zz + .026 + j * .038, zz + .026 + k * .038
        for x, z in ((x0, A), (x1, B)):
            m.cyl(.0072, .016, x, y, z, '-y', 'chrome', CHROME, .001, 10)
        m.cable([(x0, y - .015, A), (x0 + .004, y - .030, A - .02), ((x0 + x1) / 2, y - .034, min(A, B) - .05), (x1 - .004, y - .030, B - .02), (x1, y - .015, B)], .0030, cc)
    m.look.screen = tex.save('videorack_screen', s.a, 90)


def make_kit_router(m):
    """Video router: a field of lit source buttons in two rows with a display between them."""
    c, p, f = _kit(m, '#1e2230', '#3a4058'); _handles(m, f, VIOLET); s = tex.Canvas(640, 96, '#070b14'); r = random.Random(7)
    for i in range(16):
        s.rect(6 + i * 39.5, 6, 35, 36, CLIPS[i % 7], 5, .9 if i in (2, 6, 11) else .28); s.label(11 + i * 39.5, 20, 25, 8, WHITE, .95, i); s.label(8 + i * 39.5, 58, 30, 8, '#8f97b5', .9, i + 20); s.rect(8 + i * 39.5, 76, 30, 8, GREEN if i % 5 else AMBER, 3)
    with m.face(0, f, KH / 2):
        p.print_rect(0, 0, .400, .118, '#12141d', .004); m.box(.392, .034, .004, 0, .0005, 0, 'dark', BLACK, .002, skip='-z'); m.quad(.384, .029, 0, .0005, .0045, 'z', 'Screen')
        for j, y in enumerate((.042, .0265, -.0265, -.042)):
            for i in range(20):
                lit = {0: ('blue', 2), 1: ('green', 6), 2: ('red', 11), 3: ('amber', 15)}[j]; p.button(-.1855 + i * .01953, y, .0150, .0115, '#c9ced8' if j in (0, 3) else '#8d94a4', lit[0] if i == lit[1] or (j + i * 3) % 23 == 0 else ('teal' if i > 17 else None), .005)
        p.caption(-.168, .0545, .05, VIOLET, .004, 3); _power(m, .1985, -.0555, .0035)
    for i in range(16):
        m.plug(-.03 + (i % 8) * .026, f + .384, .030 + (i // 8) * .030, 'y', 'bnc')
    _save(m, c, s)


def make_kit_encoder(m):
    """Channel encoder: packs the television channel for cable and internet; spectrum display, programme picture and jog wheel."""
    c, p, f = _kit(m, '#cfd4e0', '#8d94a4'); _handles(m, f, '#5b6170'); ink = '#3a4052'; s = tex.Canvas(768, 256, '#070b14'); feed(s, 0, 0, 455, 256, 0); s.rect(455, 0, 313, 256, '#0b1020'); _spectrum(s, 465, 8, 293, 120, 1, 2)
    for i in range(4):
        s.rect(467, 142 + i * 28, 290, 18, '#1b2236', 6); s.rect(467, 142 + i * 28, (230, 180, 265, 120)[i], 18, CLIPS[i], 6)
    with m.face(0, f, KH / 2):
        m.box(.216, .084, .005, -.085, .012, 0, 'dark', BLACK, .003, skip='-z'); m.quad(.204, .068, -.085, .012, .0055, 'z', 'Screen')
        for i in range(6):
            p.button(-.170 + i * .034, -.045, .026, .014, '#f0f1f5', ('teal', None, 'green', None, None, 'amber')[i], .005); p.caption(-.170 + i * .034, -.0575, .016, ink, .0026, i)
        p.print_frame(.082, .012, .070, .086, ink, .0008, .004, .5); m.lathe([(.024, 0), (.024, .012, 1), (.020, .016), (0, .0155)], .082, .018, 0, mat='metal', c=STEEL, n=34); m.ring(.0262, .0016, .082, .018, .0005, mat='Led', n=34, m=5, led='teal'); m.cyl(.004, .001, .094, .024, .0158, mat='dark', c=GRAPH, n=10, b=0)
        for i in range(3):
            p.button(.060 + i * .022, -.022, .016, .010, '#f0f1f5', ('green', None, None)[i], .004)
        for j in range(2):
            x = .146 + j * .036; p.print_rect(x, .005, .030, .100, '#2c3142', .003)
            for i in range(9):
                m.led(x, -.036 + i * .0095, .0005, 'z', .0034, ('red' if i == 8 else 'amber' if i > 6 else 'green') if i < (7, 5)[j] else 'off', True)
        m.box(.070, .012, .003, .164, -.0565, 0, 'OnAir', b=.002, skip='-z'); p.caption(-.150, .0625, .06, VIOLET, .004, 5)
    for i in range(6):
        m.plug(.02 + i * .026, f + .384, .035, 'y', 'bnc')
    _save(m, c, s)


def make_kit_vplayout(m):
    """Automatic playout: shows the running clip, the list that follows and large transport keys."""
    c, p, f = _kit(m, '#2b2547', '#3a3360'); _handles(m, f, '#8d94a4'); s = tex.Canvas(900, 256, '#0e0c1a'); feed(s, 0, 0, 380, 214, 2); s.rect(0, 214, 380, 42, '#05060a'); s.rect(10, 228, 360, 14, '#2a2e4a', 6); s.rect(10, 228, 210, 14, CORAL, 6)
    for i in range(7):
        s.rect(392, 6 + i * 35.5, 500, 30, '#4a2f86' if i == 0 else '#1b1830', 5); s.rect(392, 6 + i * 35.5, 8, 30, CLIPS[i], 2); s.label(412, 14 + i * 35.5, 190 + (i * 71) % 130, 13, WHITE, .95, i); s.label(820, 15 + i * 35.5, 60, 11, '#a9a3c9', .9, i + 9)
    with m.face(0, f, KH / 2):
        m.box(.300, .092, .005, -.045, .014, 0, 'dark', BLACK, .003, skip='-z'); m.quad(.288, .082, -.045, .014, .0055, 'z', 'Screen')
        for i, (w, l) in enumerate(((.030, None), (.030, None), (.046, 'green'), (.046, 'red'), (.030, None), (.030, 'amber'))):
            x = (-.178, -.144, -.102, -.052, -.010, .024)[i]; p.button(x, -.049, w, .020, '#c9c4e0', l, .007)
        for j in range(2):
            for i in range(4):
                tray(m, .137 + j * .047, .045 - i * .0245, .046, .0235, '#3a3360', 'green', ('blue', 'off')[(i + j) % 3 == 0], VIOLET)
        m.led(.080, -.049, 0, 'z', .004, 'green'); p.caption(.095, -.0585, .03, seed=4, h=.003); _power(m, .1985, -.055, .0035); p.caption(-.168, .0635, .05, VIOLET, .0035, 8)
    _save(m, c, s)


def make_kit_archive(m):
    """Archive storage: 28 standing drive bays and a display that shows how full it is."""
    c, p, f = _kit(m, '#3a4152', '#5b6378'); _handles(m, f, STEEL); s = tex.Canvas(200, 400, '#070d16'); s.ring(100, 86, 62, 20, '#16304a', 1, 0, 360); s.ring(100, 86, 62, 20, AMBER, 1, 0, 262); s.label(72, 78, 56, 16, WHITE, .95, 2)
    for i in range(8):
        s.rect(16, 176 + i * 27, 168, 16, '#16304a', 6); s.rect(16, 176 + i * 27, 168 * (.95, .88, .9, .75, .6, .82, .3, .1)[i], 16, AMBER if i < 6 else TEAL, 6)
    with m.face(0, f, KH / 2):
        p.print_rect(-.030, 0, .344, .122, '#14171f', .003)
        for j in range(2):
            for i in range(14):
                k = i + j * 14; tray(m, -.1895 + i * .0245, .0305 - j * .061, .0240, .058, '#aab0bf' if k != 20 else '#2a2e3b', 'green' if k not in (9, 20) else ('amber' if k == 9 else 'off'), ('blue', 'off', 'blue', 'blue')[(k * 7) % 4], AMBER, True)
        m.box(.050, .100, .005, .1765, .008, 0, 'dark', BLACK, .003, skip='-z'); m.quad(.0455, .091, .1765, .008, .0055, 'z', 'Screen'); _power(m, .164, -.053, .0045, 'teal')
        for i in range(2):
            m.led(.180 + i * .010, -.053, 0, 'z', .0028, ('green', 'blue')[i])
    _save(m, c, s)
