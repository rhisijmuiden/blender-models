"""What stands on a radio desk: mixing desks, microphones, screens, speaker, phone box, camera and turntables."""
import math
import tex
from kit import region

INK = '#aeb6cc'; TEAL = '#3fe0d0'; CORAL = '#ff5a5f'; AMBER = '#ffb057'; BLUE = '#4da3ff'; PINK = '#ff6fb5'; GREEN = '#7ee08a'; VIOLET = '#a98bff'


class Panel:
    """A flat front with print: places the parts and draws their scales in the same go. x right, y up, origin in the middle."""

    def __init__(self, m, canvas, px, py, w, h, ppm):
        self.m, self.c, self.px, self.py, self.w, self.h, self.k = m, canvas, px, py, w, h, ppm

    def xy(self, x, y):
        return self.px + (x + self.w / 2) * self.k, self.py + (self.h / 2 - y) * self.k

    def uv(self):
        return region(self.px, self.py, self.w * self.k, self.h * self.k, self.c.w, self.c.h)

    def print_rect(self, x, y, w, h, c, r=0, a=1.0):
        X, Y = self.xy(x - w / 2, y + h / 2); self.c.rect(X, Y, w * self.k, h * self.k, c, r * self.k, a)

    def print_frame(self, x, y, w, h, c, t=.0007, r=.002, a=.6):
        X, Y = self.xy(x - w / 2, y + h / 2); self.c.frame(X, Y, w * self.k, h * self.k, t * self.k, c, r * self.k, a)

    def caption(self, x, y, w, c=INK, h=.0026, seed=0, a=.8):
        X, Y = self.xy(x - w / 2, y + h / 2); self.c.label(X, Y, w * self.k, h * self.k, c, a, seed)

    def knob(self, x, y, r=.006, h=.011, c='#22242c', cap=None, turn=0, n=12, marks=11, ink=INK):
        X, Y = self.xy(x, y); self.c.ticks(X, Y, r * 1.35 * self.k, r * 1.75 * self.k, marks, .0005 * self.k, ink); self.m.knob(x, y, 0, 'z', r, h, c, cap, n, turn)

    def fader(self, x, y, L, pos, cap='#e8eaf0', w=.011, stripe='#1a1d2c', ink=INK):
        """Fader with scale; pos 0..1."""
        X, Y = self.xy(x, y); k = self.k
        self.c.rect(X - .0013 * k, Y - L / 2 * k, .0026 * k, L * k, '#020306', .0013 * k)
        for i in range(11):
            q = Y + (i / 10 - .5) * L * .86 * k; z = (.0035 if i % 5 else .005) * k
            self.c.line(X - z - .0025 * k, q, X - .0035 * k, q, .0005 * k, ink, .8); self.c.line(X + .0035 * k, q, X + z + .0025 * k, q, .0005 * k, ink, .8)
        yy = y + (pos - .5) * L * .86; dark = cap[1] in '012'
        self.m.box(w * .45, .004, .006, x, yy, -.001, 'dark', '#0a0b10', 0, skip='-z')
        self.m.box(w, .023, .009, x, yy, .0045, 'dark' if dark else 'plastic', cap, .002, skip='-z')
        self.m.quad(w * .96, .0016, x, yy, .0137, 'z', 'satin', c=stripe)
        for s in (-1, 1):
            self.m.box(w * .8, .0012, .0008, x, yy + s * .0055, .0133, 'dark', '#3a3f4f', 0, skip='-z')

    def button(self, x, y, w=.010, h=.007, c='#3a3f50', lit=None, z=.003):
        if lit:
            self.m.box(w + .0015, h + .0015, z * .6, x, y, 0, 'dark', '#0c0d13', .0005, skip='-z'); self.m.box(w, h, z, x, y, .0002, 'Led', b=.0008, led=lit, skip='-z')
        else:
            self.m.box(w, h, z, x, y, 0, 'dark' if c[1] in '0123' else 'plastic', c, .0008, skip='-z')


def _vu(c, x, y, w, h):
    """Face of a needle meter."""
    c.rect(x, y, w, h, '#f6ecd0'); cx, cy, r = x + w / 2, y + h * 1.05, h * .78
    c.ring(cx, cy, r, 2.2, '#2a2620', a0=318, a1=378); c.ring(cx, cy, r + 2, 6, '#d8423c', a0=18, a1=43)
    for i in range(13):
        t = math.radians(-43 + 86 * i / 12); s, k = math.sin(t), math.cos(t); q = .10 if i % 3 == 0 else .05
        c.line(cx + s * r, cy - k * r, cx + s * r * (1 + q), cy - k * r * (1 + q), 1.8, '#2a2620' if i < 9 else '#d8423c')
    c.label(cx - w * .08, y + h * .62, w * .16, h * .07, '#2a2620', .8, 4)


def make_mixer_1(m):
    c = tex.Canvas(1024, 1024, '#c9ced8'); W = .42; ppm = 2380; rnd = m.rnd
    # shell: one side profile stretched between two walnut cheeks
    side = [(-.215, .006), (-.215, .036), (.105, .078), (.175, .140), (.205, .142), (.215, .125), (.215, .006)]
    m.prism([(y, z) for y, z in side], W, -W / 2, 0, 0, 'plastic', '#565c6c', .002, 'x', sharp=20)
    for s in (-1, 1):
        ck = [(-.225, 0), (-.225, .044), (.10, .088), (.168, .150), (.212, .152), (.225, .132), (.225, 0)]
        m.prism(ck, .020, (W / 2 - .001) if s > 0 else (-W / 2 - .019), 0, 0, 'walnut', '#ffffff', .0035, 'x', sharp=20)
        for y in (-.17, 0, .17):
            m.screw(s * (W / 2 + .019), y, .025, 'x' if s > 0 else '-x', .005, '#d8c08a')
    slope = math.degrees(math.atan2(.042, .32)); L = math.hypot(.32, .042)
    with m.at(0, -.215, .0362, rx=slope), m.at(0, L / 2, 0):
        p = Panel(m, c, 8, 8, W - .004, L - .004, ppm); m.quad(W - .004, L - .004, 0, 0, .0005, 'z', 'art', p.uv())
        cap = ['#d8423c', '#4da3ff', '#4da3ff', '#7ee08a', '#ffb057', '#f4f5fb']
        with m.at(z=.0005):
            p.print_rect(0, 0, W - .004, L - .004, '#cbd0da')
            for i in range(8):
                x = -.182 + i * .0385
                p.print_rect(x, .0, .0355, .306, '#bcc2cf' if i < 6 else '#aec6da', .002)
                for j, (yy, cc) in enumerate(zip((.139, .116, .096, .076, .053, .033), cap)):
                    p.knob(x, yy, .0066, .011, '#23262f', cc, rnd.uniform(-120, 120), ink='#3a4052'); p.caption(x, yy - .0108, .012, '#3a4052', .0018, i * 7 + j)
                p.button(x - .007, .014, .009, .007, '#f0f1f5', 'amber' if i in (1, 4) else None); p.button(x + .007, .014, .009, .007, '#f0f1f5', 'green' if i in (0, 2, 5) else None)
                p.fader(x, -.056, .098, (.72, .55, .8, .2, .66, .1, .74, .62)[i], ('#f4f5fb', '#f4f5fb', '#f4f5fb', '#f4f5fb', '#f4f5fb', '#f4f5fb', BLUE, BLUE)[i], .0125, ink='#3a4052')
                p.print_rect(x, -.125, .030, .012, '#fbfaf5', .001); p.caption(x, -.125, .020, '#2b3350', .004, i + 40)
                p.button(x, -.143, .018, .010, '#f4f5fb', ('red', None, 'red', None, None, None, 'red', None)[i])
            x0 = .157
            p.print_rect(x0, 0, .088, .306, '#3a4052', .002)
            for a, (yy, r) in enumerate(((.13, .010), (.095, .010))):
                for s in (-1, 1):
                    p.knob(x0 + s * .021, yy, r, .015, '#15171f', TEAL if s > 0 else '#f4f5fb', s * 40 + a * 30); p.caption(x0 + s * .021, yy - .0165, .016, seed=a * 3 + s + 5)
            for a in range(3):
                for b in range(3):
                    p.button(x0 - .024 + a * .024, .062 - b * .016, .016, .010, '#565c6c', {(0, 0): 'teal', (1, 1): 'amber', (2, 2): 'green'}.get((a, b)))
            for s in (-1, 1):
                p.fader(x0 + s * .018, -.056, .098, .78, CORAL, .014, '#ffffff')
            p.button(x0, -.143, .055, .013, '#f4f5fb', 'red')
    # meter bridge with two needle meters and a row of leds
    a = math.degrees(math.atan2(.062, .07)); H = math.hypot(.062, .07)
    with m.at(0, .105, .0785, rx=a), m.at(0, H / 2, 0):
        q = Panel(m, c, 8, 800, W - .004, H - .004, 2380); m.quad(W - .004, H - .004, 0, 0, .0005, 'z', 'art', q.uv()); q.print_rect(0, 0, W, H, '#3a4052')
        for s in (-1, 1):
            x = s * .052 + .08; _vu(c, *q.xy(x - .043, .032), .086 * 2380, .060 * 2380)
            for w, h, xx, yy in ((.096, .005, x, .0345), (.096, .005, x, -.0305), (.005, .07, x - .0455, .002), (.005, .07, x + .0455, .002)):
                m.box(w, h, .008, xx, yy, 0, 'dark', '#12141b', .0015)
            m.box(.0007, .046, .0006, x - .006 * s, .0, .004, 'dark', '#15130f', 0, rot=(0, 0, 14 * s)); m.cyl(.006, .006, x, -.026, 0, 'z', 'dark', '#12141b', n=12); m.quad(.086, .06, x, .002, .0072, 'z', 'Glass')
        for i in range(8):
            x = -.182 + i * .0285
            q.caption(x, -.032, .014, seed=i + 60)
            for j in range(6):
                m.led(x, -.022 + j * .0095, .0005, 'z', .0024, ('red' if j == 5 else 'amber' if j == 4 else 'green') if j <= (4, 3, 5, 1, 4, 0, 3, 2)[i] else ('offred' if j == 5 else 'off'), n=8)
    for i in range(8):
        m.plug(-.17 + i * .042, .2155, .095, 'y', 'xlr'); m.plug(-.17 + i * .042, .2155, .060, 'y', 'jack')
    m.plug(.175, .2155, .07, 'y', 'iec')
    for x in (-.17, .17):
        for y in (-.18, .18):
            m.cyl(.012, .007, x, y, 0, 'z', 'rubber', '#15171d', n=12, bottom=True)
    m.look.art = tex.save('mixer_1', c.a, 92)


def _mini(c, x, y, w, h, col, seed, level):
    """Small channel display: a coloured bar, a curve and a level."""
    c.rect(x, y, w, h, '#060a14', 4); c.rect(x + 4, y + 4, w - 8, h * .22, col, 3); c.label(x + 9, y + 8, w * .6, h * .1, '#06121a', .9, seed)
    c.wave(x + 6, y + h * .33, w - 30, h * .34, col, seed, 4, 2.4); c.rect(x + 6, y + h * .76, w - 30, h * .09, '#26304c', 3); c.rect(x + 6, y + h * .76, (w - 30) * level, h * .09, col, 3)
    for i in range(10):
        c.rect(x + w - 18, y + h * .92 - i * h * .065, 11, h * .045, (GREEN if i < 7 else AMBER if i < 9 else CORAL) if i / 10 < level else '#1b2236')


def _eq(c, x, y, w, h, seed=0):
    """Equaliser curve with coloured handles."""
    c.rect(x, y, w, h, '#0a1020', 6)
    for i in range(1, 8):
        c.line(x + w * i / 8, y + 4, x + w * i / 8, y + h - 4, 1, '#26304c')
    for i in range(1, 4):
        c.line(x + 4, y + h * i / 4, x + w - 4, y + h * i / 4, 1, '#26304c')
    P = [(x + 6 + (w - 12) * i / 60, y + h * (.5 - .24 * math.sin(i * .11 + seed) * math.exp(-((i - 20) / 16) ** 2) - .2 * math.exp(-((i - 44) / 7) ** 2) + .32 * max(0, (4 - i) / 4))) for i in range(61)]
    for a, b in zip(P, P[1:]):
        c.line(a[0], a[1], a[0], y + h - 5, (w - 12) / 60 + 1, TEAL, .10); c.line(*a, *b, 3, TEAL)
    for i, k in ((8, CORAL), (20, AMBER), (44, BLUE), (55, VIOLET)):
        c.circ(*P[i], 8, k); c.circ(*P[i], 3.5, '#ffffff')


def _meters(c, x, y, w, h, n, seed=0):
    c.rect(x, y, w, h, '#0a1020', 6); s = (w - 16) / n
    for i in range(n):
        v = .35 + .55 * abs(math.sin(i * 1.9 + seed))
        for j in range(22):
            k = j / 22; c.rect(x + 8 + i * s + s * .15, y + h - 10 - (j + 1) * (h - 20) / 22, s * .7, (h - 20) / 22 * .72, (GREEN if k < .65 else AMBER if k < .85 else CORAL) if k < v else '#182038')


def _clock(c, x, y, r):
    """Studio clock: sixty dots, the past seconds lit."""
    c.circ(x, y, r, '#0a0f1e')
    for i in range(60):
        t = math.radians(i * 6); c.circ(x + math.sin(t) * r * .84, y - math.cos(t) * r * .84, r * (.045 if i % 5 else .07), CORAL if i < 41 else '#3a2230')
    for t, l, k in ((305, .45, 5), (130, .66, 4)):
        c.line(x, y, x + math.sin(math.radians(t)) * r * l, y - math.cos(math.radians(t)) * r * l, k * r / 90, '#f4f5fb')
    c.circ(x, y, r * .07, CORAL)


def make_mixer_2(m):
    c = tex.Canvas(1024, 640, '#1b1e29'); s = tex.Canvas(1024, 512, '#05070d'); W, D = .92, .40; ppm = 1100; cols = [PINK, PINK, PINK, TEAL, TEAL, TEAL, BLUE, BLUE, AMBER, AMBER, VIOLET, GREEN]
    # aluminium frame, dark body, leather hand rest
    m.prism([(-.235, .010), (-.235, .040), (-.20, .050), (.165, .082), (.165, .010)], W - .02, -W / 2 + .01, 0, 0, 'dark', '#171a24', .002, 'x', sharp=20)
    for q in (-1, 1):
        m.prism([(-.245, 0), (-.245, .046), (-.205, .060), (.16, .094), (.215, .205), (.235, .205), (.245, .19), (.245, 0)], .014, W / 2 - .014 if q > 0 else -W / 2, 0, 0, 'metal', '#c9ced8', .0025, 'x', sharp=20)
    m.box(W - .03, .05, .022, 0, -.222, .038, 'leather', '#15171f', .010, 2, rot=(5, 0, 0))
    a = math.degrees(math.atan2(.032, .365)); rnd = m.rnd
    with m.at(0, -.0175, .0665, rx=a):
        w = W - .032; p = Panel(m, c, 4, 4, w, .352, ppm); m.quad(w, .352, 0, 0, .001, 'z', 'art', p.uv())
        with m.at(z=.001):
            def strip(x, i):
                p.print_rect(x, 0, .0485, .344, '#222633', .003); p.print_rect(x, .1655, .0485, .004, cols[i])
                m.box(.042, .036, .003, x, .139, 0, 'dark', '#07080d', .001, skip='-z')
                sx, sy = 8 + (i % 12) * 84, 8; _mini(s, sx, sy, 80, 92, cols[i], i, .3 + .6 * abs(math.sin(i * 2.1))); m.quad(.038, .032, x, .139, .0034, 'z', 'Screen', region(sx, sy, 80, 92, 1024, 512))
                m.cyl(.0125, .003, x, .099, 0, 'z', 'Led', led=('teal', 'amber', 'blue')[i % 3], n=18); p.knob(x, .099, .0098, .016, '#3a3f4f', None, rnd.uniform(-120, 120), 18, ink='#8f97b5')
                for j, (dx, dy, lit) in enumerate(((-.012, .072, 'amber' if i % 4 == 0 else None), (.012, .072, 'blue' if i % 3 == 1 else None), (-.012, .056, None), (.012, .056, 'teal' if i in (2, 7) else None))):
                    p.button(x + dx, dy, .019, .011, '#4a5064', lit)
                p.fader(x, -.032, .118, (.74, .7, .12, .66, .78, .5, .12, .3, .7, .12, .55, .8)[i], '#c9ced8' if i % 6 else CORAL, .016, '#0a0b10' if i % 6 else '#ffffff', '#8f97b5')
                p.button(x, -.113, .034, .016, '#3a3f50', 'green' if i in (0, 1, 3, 4, 8, 11) else 'offred', .004); p.button(x, -.136, .034, .014, '#3a3f50', 'red' if i in (0, 3) else None, .004); p.caption(x, -.151, .02, seed=i)
            for i in range(6):
                strip(-.412 + i * .0505, i); strip(.412 - (5 - i) * .0505, 6 + i)
            p.print_rect(0, 0, .196, .344, '#1f2330', .003)
            for i in range(4):
                for j in range(3):
                    p.button(-.069 + i * .046, .148 - j * .020, .038, .015, '#4a5064', {(0, 0): 'red', (1, 0): 'teal', (2, 1): 'amber', (3, 2): 'blue', (0, 2): 'white'}.get((i, j)), .004)
            for i in range(2):
                x = -.045 + i * .09; m.cyl(.027, .003, x, .060, 0, 'z', 'Led', led='teal', n=28); p.knob(x, .060, .022, .022, '#c9ced8', '#3a3f4f', -40 + i * 90, 28, ink='#aeb6cc')
            for i in range(4):
                p.knob(-.066 + i * .044, .012, .0085, .014, '#15171f', (TEAL, AMBER, BLUE, PINK)[i], -60 + i * 50); p.caption(-.066 + i * .044, -.004, .02, seed=i + 20)
            for i in range(3):
                for j in range(4):
                    p.button(-.056 + i * .030, -.028 - j * .024, .024, .018, '#4a5064', ('teal', 'teal', 'amber', 'blue', None, 'red', 'green', None, None, 'white', None, None)[i + j * 3], .004)
            p.fader(.056, -.064, .088, .7, CORAL, .016, '#ffffff'); p.button(0, -.138, .16, .020, '#3a3f50', 'red', .004)
    # angled bridge: three displays
    m.prism([(.160, .010), (.160, .090), (.205, .190), (.232, .190), (.240, .175), (.240, .010)], W - .026, -W / 2 + .013, 0, 0, 'dark', '#12141c', .003, 'x', sharp=20)
    b = math.degrees(math.atan2(.1, .045)); _meters(s, 8, 120, 330, 110, 24, 1); _eq(s, 350, 120, 330, 110, .4); _clock(s, 750, 175, 52); s.wave(815, 130, 196, 90, TEAL, 5, 4, 2.6, .6, '#2c6f74')
    with m.at(0, .1825, .140, rx=b):
        for i, x in enumerate((-.300, 0, .300)):
            m.box(.286, .096, .003, x, 0, .0005, 'glossdark', '#05060a', .0012, skip='-z'); m.quad(.276, .086, x, 0, .0037, 'z', 'Screen', region((8, 350, 686)[i], 120, 330, 110, 1024, 512))
    m.vents(.5, .05, 0, .2405, .10, 22, 'y', vertical=True)
    for i in range(6):
        m.plug(-.40 + i * .024, .2405, .05, 'y', 'rj45')
    m.plug(.36, .2405, .06, 'y', 'iec')
    for x in (-.40, .40):
        for y in (-.2, .2):
            m.cyl(.014, .011, x, y, 0, 'z', 'rubber', '#15171d', n=12, bottom=True)
    m.look.art = tex.save('mixer_2', c.a, 92); m.look.screen = tex.save('mixer_2_screen', s.a, 92)


def make_mixer_3(m):
    c = tex.Canvas(1024, 768, '#1b1e29'); s = tex.Canvas(1024, 1024, '#070b16'); rnd = m.rnd
    # two touch screens on a wedge
    for k in range(2):
        y0 = k * 512; s.grad(0, y0, 1024, 512, '#0e1526', '#080c18')
        if k == 0:
            s.rect(0, y0, 1024, 44, '#151d33')
            for i in range(8):
                s.rect(12 + i * 92, y0 + 9, 84, 26, (TEAL if i == 1 else '#26304c'), 8)
            _clock(s, 984, y0 + 22, 20)
            for i in range(10):
                x = 14 + i * 100; q = (PINK, PINK, TEAL, TEAL, BLUE, BLUE, AMBER, AMBER, VIOLET, GREEN)[i]
                s.rect(x, y0 + 58, 92, 440, '#121a2e', 10); s.rect(x, y0 + 58, 92, 30, q, 10); s.label(x + 12, y0 + 68, 56, 10, '#06121a', .9, i)
                s.ring(x + 46, y0 + 132, 25, 7, '#26304c', a0=225, a1=495); s.ring(x + 46, y0 + 132, 25, 7, q, a0=225, a1=225 + 60 + (i * 67) % 190); s.circ(x + 46, y0 + 132, 12, '#26304c')
                _eq(s, x + 6, y0 + 174, 80, 56, i); v = .35 + .5 * abs(math.sin(i * 2.3))
                s.rect(x + 26, y0 + 246, 8, 190, '#050810', 4); yy = y0 + 246 + 190 * (1 - v); s.rect(x + 12, yy - 12, 36, 24, '#f4f5fb', 6); s.rect(x + 12, yy - 1.5, 36, 3, '#1a1d2c')
                for j in range(26):
                    z = j / 26; s.rect(x + 62, y0 + 430 - j * 7.2, 18, 5, (GREEN if z < .65 else AMBER if z < .85 else CORAL) if z < v else '#1b2540')
                s.rect(x + 8, y0 + 450, 76, 36, CORAL if i in (0, 2) else '#26304c', 8); s.circ(x + 46, y0 + 468, 7, '#ffffff' if i in (0, 2) else '#56618a')
        else:
            s.rect(14, y0 + 14, 620, 150, '#121a2e', 10)
            for i in range(3):
                s.wave(28, y0 + 24 + i * 46, 592, 38, (TEAL, PINK, AMBER)[i], i + 3, 5, 3, .55, '#33405f')
            s.rect(28 + 592 * .55, y0 + 18, 4, 142, CORAL); _eq(s, 14, y0 + 178, 400, 200, .8); _meters(s, 428, y0 + 178, 206, 200, 12, 2); _clock(s, 830, y0 + 140, 122)
            for i in range(5):
                for j in range(3):
                    q = (TEAL, '#26304c', AMBER, '#26304c', PINK, BLUE, '#26304c', VIOLET)[(i * 3 + j * 5) % 8]; s.rect(14 + i * 125, y0 + 392 + j * 38, 117, 32, q, 8); s.label(26 + i * 125, y0 + 404 + j * 38, 64, 9, '#0a1220' if q != '#26304c' else '#7884a8', .9, i + j * 5)
            for i in range(6):
                y = y0 + 280 + i * 37; s.rect(650, y, 360, 32, '#1a2440' if i else '#1d4a52', 8); s.rect(656, y + 6, 8, 20, (TEAL, PINK, AMBER, BLUE, PINK, VIOLET)[i], 3); s.label(674, y + 11, 150 + (i * 53) % 90, 10, '#c9d2ea', .9, i + 9); s.rect(930, y + 12, 66, 8, '#56618a', 4)
    m.prism([(-.255, .008), (-.255, .030), (.10, .060), (.235, .060), (.235, .008)], 1.06, -.53, 0, 0, 'dark', '#171a24', .003, 'x', sharp=20)
    for q in (-1, 1):
        m.prism([(-.262, 0), (-.262, .036), (.06, .070), (.215, .070), (.245, .055), (.245, 0)], .012, .53 if q > 0 else -.542, 0, 0, 'metal', '#c9ced8', .0025, 'x', sharp=20)
    for q, k in ((-1, 0), (1, 1)):
        with m.at(q * .2035, .09, .165, rz=-q * 5), m.at(rx=38):
            m.box(.408, .262, .014, 0, 0, -.014, 'glossdark', '#07080c', .004, 1); m.quad(.392, .2255, 0, .004, .0006, 'z', 'Screen', region(0, k * 512, 1024, 512, 1024, 1024)); m.box(.34, .2, .02, 0, 0, -.034, 'metal', '#8d94a4', .006)
            m.led(.19, -.122, .0, 'z', .002, 'white')
        m.prism([(.0, 0), (.16, 0), (.16, .085), (.13, .085)], .05, q * .2035 - .025, .05, .055, 'metal', '#8d94a4', .003, 'x', sharp=20)
    a = math.degrees(math.atan2(.030, .355))
    with m.at(0, -.0775, .0452, rx=a):
        for q in (-1, 1):
            # fader wing
            x0 = q * .3925; p = Panel(m, c, 4 if q < 0 else 514, 4, .262, .345, 1900); m.quad(.262, .345, x0, 0, .001, 'z', 'art', p.uv())
            with m.at(x0, 0, .001):
                for i in range(6):
                    x = -.1085 + i * .0434; col = (PINK, PINK, TEAL, BLUE, AMBER, GREEN)[i if q < 0 else 5 - i]; p.print_rect(x, 0, .0415, .337, '#222633', .003)
                    m.cyl(.0135, .003, x, .145, 0, 'z', 'Led', led=('teal', 'amber')[i % 2], n=18); p.knob(x, .145, .0105, .018, '#c9ced8', '#3a3f4f', rnd.uniform(-120, 120), 18)
                    m.box(.034, .018, .002, x, .113, 0, 'dark', '#05060a', .0008, skip='-z'); p.caption(x, .096, .02, col, seed=i)
                    for j in range(3):
                        p.button(x, .080 - j * .0165, .030, .012, '#4a5064', {0: 'teal' if i % 3 == 0 else None, 1: 'amber' if i % 4 == 1 else None, 2: 'blue' if i == 4 else None}[j], .004)
                    p.fader(x, -.050, .135, (.76, .12, .68, .8, .4, .7)[i], col, .016, '#ffffff', '#8f97b5'); p.button(x, -.140, .032, .017, '#3a3f50', 'green' if i in (0, 2, 3) else 'offred', .005)
        p = Panel(m, c, 4, 672, .50, .050, 1900); m.quad(.50, .10, 0, -.118, .001, 'z', 'art', p.uv())
        with m.at(0, -.118, .001):
            for i in range(9):
                m.box(.042, .030, .006, -.2 + i * .05, .018, 0, 'Led', b=.002, led=('red', 'teal', 'off', 'amber', 'white', 'off', 'blue', 'off', 'green')[i], skip='-z')
            for i in range(5):
                m.knob(-.16 + i * .08, -.022, 0, 'z', .012, .018, '#15171f', (TEAL, AMBER, '#f4f5fb', BLUE, PINK)[i], 18, -70 + i * 35)
    m.box(1.05, .004, .006, 0, -.2565, .012, 'Glow', b=.001); m.vents(.7, .03, 0, .2352, .035, 30, 'y', vertical=True)
    for x in (-.48, .48):
        for y in (-.2, .2):
            m.cyl(.014, .009, x, y, 0, 'z', 'rubber', '#15171d', n=12, bottom=True)
    m.look.art = tex.save('mixer_3', c.a, 92); m.look.screen = tex.save('mixer_3_screen', s.a, 92)


def _capsule(m, body, live):
    """Broadcast microphone lying along Y, mouth side at -Y, middle of the yoke at the origin."""
    m.lathe([(0, 0), (.016, 0, 1), (.019, .003), (.0265, .014), (.0265, .060, 1), (.0285, .062), (.0285, .070, 1), (.0265, .072), (.0265, .120)], 0, .085, 0, '-y', 'dark' if body[1] in '012' else 'metal', body, 28)
    for i in range(5):
        m.ring(.0266, .0012, 0, .085 - .022 - i * .006, 0, '-y', 'dark', '#0c0d12', 28, 5)
    # grille: fine rings over a dark core, then the foam windscreen
    m.cyl(.0235, .03, 0, -.035, 0, '-y', 'dark', '#050609', .001, 24)
    for i in range(7):
        m.ring(.0262, .0012, 0, -.037 - i * .0040, 0, '-y', 'chrome', '#7d8494', 28, 5)
    for k in range(10):
        t = math.radians(k * 36); m.bar((math.cos(t) * .0262, -.034, math.sin(t) * .0262), (math.cos(t) * .0262, -.063, math.sin(t) * .0262), .0012, 'chrome', '#7d8494', 4)
    m.lathe([(.027, 0), (.033, .002), (.0355, .012), (.0355, .040), (.032, .056), (.022, .066), (.008, .070), (0, .070)], 0, -.060, 0, '-y', 'rubber', '#1a1c23', 28, sharp=70)
    if live:
        m.ring(.031, .0042, 0, -.030, 0, '-y', 'OnAir', n=36, m=8)
    m.cyl(.006, .016, 0, .085, 0, 'y', 'chrome', '#c6cbd6', n=12)


def make_mic_1(m):
    # heavy base, stem, clip, microphone that looks slightly up, and a round pop filter on a thin neck
    m.lathe([(0, 0), (.070, 0), (.074, .003, 1), (.074, .010, 1), (.070, .014), (.030, .020), (.013, .024), (.013, .030)], mat='dark', c='#1c1f29', n=36)
    m.ring(.0735, .0016, z=.007, mat='chrome', c='#c6cbd6', n=36, m=6); m.cyl(.0065, .27, z=.028, mat='chrome', c='#c6cbd6', n=14); m.lathe([(.0065, 0), (.011, .002), (.011, .026), (.0065, .028)], z=.17, mat='dark', c='#14161e', n=14)
    m.knob(.010, 0, .183, 'x', .008, .014, '#14161e', None, 10)
    with m.at(0, .004, .345, rx=-14):
        # shock mount: two rings with elastic cords
        for y in (-.006, .050):
            m.ring(.043, .0028, 0, y, 0, '-y', 'dark', '#1c1f29', 32, 7)
            for k in range(8):
                t, u = math.radians(k * 45), math.radians(k * 45 + 22); m.bar((math.cos(t) * .042, y, math.sin(t) * .042), (math.cos(u) * .0268, y, math.sin(u) * .0268), .0011, 'rubber', '#d8423c', 5)
        for k in range(3):
            t = math.radians(30 + k * 120); m.bar((math.cos(t) * .043, -.006, math.sin(t) * .043), (math.cos(t) * .043, .050, math.sin(t) * .043), .0024, 'dark', '#1c1f29', 7)
        m.bar((0, .011, -.042), (0, .011, -.064), .009, 'dark', '#1c1f29', 12); _capsule(m, '#a9b0bd', False)
    m.tube([(0, 0, .20), (.045, -.012, .205), (.078, -.07, .245), (.060, -.135, .278), (.022, -.166, .296), (0, -.168, .303)], .003, 'dark', '#1c1f29', 8, 6)
    with m.at(0, -.152, .362, rx=-14):
        m.ring(.062, .0036, 0, 0, 0, '-y', 'dark', '#1c1f29', 40, 7)
        m.lathe([(.061, 0), (0, .004)], 0, 0, 0, '-y', 'paper', '#2c303c', 36)
        for k in range(1, 6):
            m.ring(.0105 * k, .0006, 0, -.0035, 0, '-y', 'dark', '#3a3f4f', 30, 4)
    m.cable([(0, .105, .318), (0, .14, .27), (.012, .10, .12), (.008, .072, .012), (.03, .10, .0045), (.04, .13, .0045)], .0032)


def _boom(m, body, arm, live):
    m.box(.062, .075, .012, 0, 0, 0, 'dark', '#14161e', .004, 1); m.cyl(.021, .05, z=.010, mat='metal', c=arm, n=24, b=.003); m.ring(.0212, .0016, z=.045, mat='chrome', c='#c6cbd6', n=24, m=6)
    A, B, C = (0, 0, .075), (0, .17, .405), (0, -.335, .535)
    def joint(p, r=.021):
        m.cyl(r, .046, -.023, p[1], p[2], 'x', 'dark', '#1c1f29', .003, 22, bottom=True); m.cyl(r * .5, .056, -.028, p[1], p[2], 'x', 'chrome', '#c6cbd6', .002, 14, bottom=True)
    def arms(p, q):
        import mathutils
        a, b = mathutils.Vector(p), mathutils.Vector(q); d = (b - a).normalized(); u = mathutils.Vector((1, 0, 0)).cross(d).normalized()
        for s in (-1, 1):
            o = mathutils.Vector((s * .0135, 0, 0)); m.tube([a + o + u * .008, b + o + u * .008], .0055, 'metal', arm, 10)
            # spring along the arm
            g0, g1 = a + o + d * .05 - u * .010, a + o + d * ((b - a).length * .62) - u * .010; n = 17; P = []
            for i in range(n * 7 + 1):
                t = i / 7 * 2 * math.pi; P.append(g0.lerp(g1, i / (n * 7)) + (u * math.cos(t) + mathutils.Vector((math.sin(t), 0, 0))) * .0048)
            m.tube(P, .0011, 'chrome', '#b4bac6', 4, caps=False); m.bar(a + o - u * .004 + d * .01, g0, .0014, 'chrome', '#b4bac6', 5); m.bar(g1, b + o - u * .004 - d * .012, .0014, 'chrome', '#b4bac6', 5)
        for k in (.2, .8):
            e = a.lerp(b, k) + u * .008; m.box(.038, .012, .013, e.x, e.y, e.z - .0065, 'dark', '#1c1f29', .003)
        return u
    m.cyl(.011, .03, z=.055, mat='chrome', c='#c6cbd6', n=14); joint(A); u = arms(A, B); joint(B); v = arms(B, C); joint(C, .016)
    for p, r in ((B, '#3fe0d0' if not live else '#ff5a5f'),):
        m.cyl(.0085, .0585, -.02925, p[1], p[2], 'x', 'satin', r, .002, 14, bottom=True)
    # cable clipped to the arms, yoke and microphone
    m.cable([(0, .02, .03), (.0, .035, .075), (0, .11, .235), (0, .185, .375), (0, .17, .43), (0, .10, .445), (0, -.10, .497), (0, -.27, .538), (0, -.30, .525), (0, -.228, .452), (0, -.262, .427)], .0030)
    for t in (.3, .7):
        m.ring(.006, .0018, 0, .17 - .505 * t, .405 + .13 * t + .012, (0, -.97, .25), 'rubber', '#d8423c' if t < .5 else '#15171f', 12, 5)
    with m.at(0, -.365, .440):
        m.bar((0, .03, .095), (0, .012, .050), .007, 'chrome', '#c6cbd6', 12); m.tube([(-.038, .012, 0), (-.038, .012, .026), (-.030, .012, .046), (0, .012, .053), (.030, .012, .046), (.038, .012, .026), (.038, .012, 0)], .0038, 'dark', '#1c1f29', 8, 3)
        for q in (-1, 1):
            m.cyl(.009, .010, q * .030, .012, 0, 'x' if q > 0 else '-x', 'dark', '#1c1f29', .002, 14)
        with m.at(rx=-8):
            _capsule(m, body, live)
            if live:
                m.box(.020, .03, .006, 0, .035, .0255, 'dark', '#14161e', .002); m.led(0, .035, .0315, 'z', .004, 'red')


def make_mic_2(m):
    _boom(m, '#1b1e28', '#7d8494', False)


def make_mic_3(m):
    _boom(m, '#e8eaf0', '#e8eaf0', True)


def playout(c, x, y, w, h, kind):
    """Playout picture without words. kind 0 = running order with cart wall, 1 = waveforms and levels."""
    u = w / 1024; X = lambda a: x + a * u; Y = lambda a: y + a * u; R = lambda a, b, p, q, k, r=6, al=1.0: c.rect(X(a), Y(b), p * u, q * u, k, r * u, al); L = lambda a, b, p, q, k, sd: c.label(X(a), Y(b), p * u, q * u, k, .9, sd)
    c.grad(x, y, w, h, '#101728', '#0a0f1c'); cols = [TEAL, PINK, AMBER, TEAL, BLUE, PINK, TEAL, VIOLET, AMBER, TEAL]
    if kind == 0:
        R(0, 0, 1024, 54, '#18213a', 0); R(14, 11, 32, 32, CORAL, 16); L(60, 20, 170, 14, '#c9d2ea', 2); L(760, 20, 120, 14, '#8f97b5', 3); _clock(c, X(984), Y(27), 21 * u)
        R(14, 68, 560, 92, '#1d4a52', 10); R(14, 68, 350, 92, '#2a7f84', 10); R(26, 80, 68, 68, PINK, 8); c.circ(X(60), Y(114), 20 * u, '#121a2e'); c.circ(X(60), Y(114), 6 * u, AMBER); L(110, 88, 260, 18, '#ffffff', 4); L(110, 122, 170, 12, '#a9e6e2', 5)
        for i in range(9):
            yy = 172 + i * 44; R(14, yy, 560, 38, '#16203a' if i % 2 else '#1a2543', 8); R(22, yy + 7, 9, 24, cols[i + 1], 3); R(42, yy + 7, 24, 24, cols[i + 1], 5, .35); L(80, yy + 13, 150 + (i * 71) % 180, 12, '#c9d2ea', i + 10); R(500, yy + 14, 56, 9, '#56618a', 4); R(420, yy + 14, 20 + (i * 37) % 50, 9, '#33405f', 4)
        for i in range(4):
            for j in range(5):
                q = [TEAL, '#26304c', AMBER, PINK, '#26304c', BLUE, VIOLET, '#26304c', GREEN][(i * 2 + j * 3) % 9]; R(592 + i * 106, 68 + j * 76, 98, 68, q, 10, 1); L(604 + i * 106, 84 + j * 76, 50, 11, '#0a1220' if q != '#26304c' else '#7884a8', i + j * 4); R(604 + i * 106, 118 + j * 76, 74, 6, '#0a1220', 3, .4)
        R(592, 452, 418, 110, '#121a2e', 10); c.wave(X(604), Y(462), 394 * u, 90 * u, TEAL, 8, 5 * u, 3 * u, .4, '#33405f'); R(604 + 158, 456, 4, 102, CORAL, 1)
    else:
        R(0, 0, 1024, 54, '#18213a', 0)
        for i in range(6):
            R(14 + i * 112, 10, 102, 34, TEAL if i == 0 else '#26304c', 8); L(28 + i * 112, 22, 56, 10, '#0a1220' if i == 0 else '#8f97b5', i)
        for i in range(4):
            yy = 68 + i * 98; q = (TEAL, PINK, AMBER, VIOLET)[i]; R(14, yy, 790, 90, '#121a2e', 10); R(14, yy, 10, 90, q, 4); d = (0, 130, 60, 330)[i]; l = (420, 380, 520, 440)[i]; R(36 + d, yy + 8, l, 74, q, 8, .18); c.wave(X(42 + d), Y(yy + 14), (l - 12) * u, 62 * u, q, i + 2, 5 * u, 3 * u)
        R(430, 62, 4, 396, CORAL, 1); c.circ(X(432), Y(62), 8 * u, CORAL); _meters(c, X(818), Y(68), 192 * u, 390 * u, 6, .6); _eq(c, X(14), Y(470), 330 * u, 94 * u, .3)
        for i in range(8):
            R(358 + i * 82, 474, 74, 86, (CORAL, '#26304c', TEAL, '#26304c', AMBER, '#26304c', '#26304c', BLUE)[i], 12); c.circ(X(395 + i * 82), Y(517), 15 * u, '#0a1220', .55)


def make_screens(m):
    s = tex.Canvas(1024, 1152); playout(s, 0, 0, 1024, 576, 0); playout(s, 0, 576, 1024, 576, 1)
    m.box(.085, .095, .014, 0, 0, 0, 'dark', '#14161e', .004, 1); m.cyl(.026, .03, z=.012, mat='metal', c='#aab0bc', n=24, b=.004); m.cyl(.0165, .425, z=.03, mat='metal', c='#c6cbd6', n=20); m.cyl(.0168, .012, z=.454, mat='dark', c='#14161e', n=20, b=.005)
    for q, k in ((-1, 0), (1, 1)):
        z = .365; m.cyl(.027, .05, z=z - .05 + (k * .052), mat='dark', c='#1c1f29', n=22, b=.004); zz = z - .025 + k * .052
        m.tube([(q * .02, 0, zz), (q * .15, .045, zz)], .0135, 'metal', '#aab0bc', 12, flat=.75); m.cyl(.021, .05, q * .15, .045, zz - .025, mat='dark', c='#1c1f29', n=18, b=.003)
        m.tube([(q * .15, .045, zz), (q * .305, -.002, .365)], .0125, 'metal', '#aab0bc', 12, flat=.75); m.cyl(.018, .048, q * .305, -.004, .341, mat='dark', c='#1c1f29', n=18, b=.003)
        m.knob(q * .0265, 0, zz, 'x' if q > 0 else '-x', .010, .016, '#14161e', None, 10)
        with m.at(q * .309, -.050, .365, rz=q * 10):
            m.box(.10, .012, .10, 0, .030, -.05, 'dark', '#14161e', .003)
            m.monitor(.565, .332, region(0, k * 576, 1024, 576, 1024, 1152), 4)
        m.cable([(q * .30, .012, .31), (q * .24, .04, .265), (q * .15, .065, .305), (q * .06, .045, .30), (q * .012, .030, .22), (q * .010, .028, .03)], .0035); m.ring(.021, .0022, 0, 0, .13 + k * .1, 'z', 'rubber', '#3fe0d0' if k else '#d8423c', 18, 5)
    m.look.screen = tex.save('screens_screen', s.a, 92)


def make_speaker(m):
    W, D, H = .19, .215, .305; k = '#1a1c25'
    for z in (.0, ):
        m.box(.17, .19, .018, 0, 0, z, 'rubber', '#22252e', .006)
    with m.at(0, 0, .018):
        m.box(W, D, H, 0, .004, 0, 'dark', k, .010, 2); y = -D / 2 + .004; m.box(W - .018, .006, H - .018, 0, y - .001, .009, 'dark', '#232733', .006, 1); f = y - .0045
        # woofer: frame, rubber surround, cone, dust cap
        o = (0, f, .112); m.lathe([(.079, 0), (.079, .012, 1), (.076, .0145), (.068, .0145), (.067, .010)], *o, '-y', 'dark', '#101218', 40)
        m.lathe([(.067, .010), (.064, .0175), (.059, .0185), (.055, .013), (.053, .011)], *o, '-y', 'rubber', '#0d0e13', 40, sharp=70); m.lathe([(.053, .011), (.040, .006), (.026, .001)], *o, '-y', 'satin', '#c9a13b', 40, sharp=60); m.lathe([(.027, .001), (.022, .008), (.011, .0115), (0, .0125)], *o, '-y', 'satin', '#20232e', 28, sharp=60)
        for i in range(6):
            t = math.radians(30 + 60 * i); m.screw(math.cos(t) * .0725, f - .0145, .112 + math.sin(t) * .0725, '-y', .0032)
        # tweeter in a waveguide
        t = (0, f, .236); m.lathe([(.050, 0), (.050, .008, 1), (.048, .010), (.034, .005), (.021, .001), (.017, .0008)], *t, '-y', 'dark', '#101218', 36, sharp=60); m.lathe([(.017, .0008), (.014, .0065), (.008, .0105), (0, .0115)], *t, '-y', 'satin', '#2f3444', 24, sharp=70); m.bar((-.042, f - .011, .236), (.042, f - .011, .236), .0011, 'chrome', '#8d94a4', 5)
        m.box(.10, .004, .010, 0, f + .002, .018, 'dark', '#030408', .0015); m.led(.078, f, .018, '-y', .0028, 'teal'); m.box(.026, .0012, .006, -.072, f, .016, 'metal', '#c6cbd6', .0005)
        b = D / 2 + .004; m.box(.15, .006, .20, 0, b, .04, 'metal', '#5b6170', .002)
        for i in range(8):
            m.box(.005, .016, .12, -.049 + i * .014, b + .009, .10, 'metal', '#3a3f4f', .001)
        m.plug(-.045, b + .003, .065, 'y', 'xlr'); m.knob(0, b + .003, .065, 'y', .009, .012); m.plug(.045, b + .003, .062, 'y', 'iec')


def make_phone(m):
    s = tex.Canvas(512, 256, '#0b1424'); s.rect(0, 0, 512, 44, '#18213a'); s.circ(24, 22, 11, CORAL); s.label(46, 15, 130, 13, '#c9d2ea', .9, 2)
    for i in range(3):
        s.rect(12, 56 + i * 64, 300, 56, '#1d4a52' if i == 0 else '#16203a', 10); s.circ(42, 84 + i * 64, 18, (GREEN, AMBER, BLUE)[i]); s.label(74, 76 + i * 64, 150 + 30 * i, 15, '#f4f5fb', .9, i + 3)
    s.wave(326, 64, 174, 90, TEAL, 4, 6, 4, .6, '#33405f'); _meters(s, 326, 168, 174, 76, 10, 1)
    with m.at(rx=0):
        m.prism([(-.115, .006), (-.115, .022), (.03, .050), (.095, .082), (.118, .080), (.118, .006)], .28, -.14, 0, 0, 'dark', '#1c1f29', .004, 'x', sharp=20)
        a = math.degrees(math.atan2(.028, .145))
        with m.at(0, -.0425, .0362, rx=a):
            with m.at(.052, 0, 0):
                m.box(.165, .138, .001, 0, 0, 0, 'plastic', '#3a3f50', .0004)
                for i in range(6):
                    x = -.0625 + i * .025; m.box(.021, .034, .007, x, .040, .001, 'dark', '#0c0d13', .002, skip='-z'); m.box(.018, .030, .008, x, .040, .002, 'Led', b=.003, s=1, led=('green', 'red', 'amber', 'blue', 'off', 'off')[i]); m.quad(.018, .005, x, .017, .0016, 'z', 'paper', c='#f4f5fb')
                for i in range(4):
                    for j in range(3):
                        m.box(.014, .010, .005, -.060 + j * .020, .002 - i * .016, .001, 'plastic', '#e8eaf0', .0018, skip='-z')
                m.knob(.030, -.006, .001, 'z', .014, .015, '#c9ced8', '#3a3f4f', 22, 40)
                for i in range(2):
                    m.box(.022, .012, .006, .016 + i * .030, -.045, .001, 'Led', b=.0025, s=1, led=('teal', 'red')[i])
        with m.at(.052, .0625, .0663, rx=math.degrees(math.atan2(.032, .065))):
            m.box(.15, .060, .003, 0, 0, 0, 'glossdark', '#05060a', .001); m.quad(.142, .052, 0, 0, .0034, 'z', 'Screen', (0, 0, 1, 1))
        # handset in its cradle
        with m.at(-.088, -.006, .047, rx=10):
            for y in (-.078, .082):
                m.box(.050, .030, .016, 0, y * .93, -.016, 'dark', '#2a2e3b', .005)
            m.tube([(0, -.100, .010), (0, -.075, .020), (0, -.03, .031), (0, .03, .031), (0, .075, .020), (0, .100, .010)], [.017, .018, .013, .013, .018, .017], 'dark', '#101218', 14, 4, flat=1.35)
            for y in (-.084, .086):
                m.lathe([(.022, -.002), (.0245, .002), (.022, .016, 1), (.015, .022), (0, .022)], 0, y, .001, 'z', 'dark', '#101218', 18)
        P = [(-.09, -.118, .030)]
        for i in range(16 * 7 + 1):
            t = i / 7 * 2 * math.pi; k = i / (16 * 7); P.append((-.098 - .006 * math.cos(t) + .0 * k, -.112 + .006 * math.sin(t) * .3 + k * .20, .018 + .006 * math.sin(t) - .009 * min(1, k * 4)))
        P = [(-.149 + (p[0] + .098) * 1.0, p[1], max(.007, p[2])) for p in P[1:]]; m.tube([(-.10, -.10, .05), (-.135, -.112, .035)] + P, .0016, 'rubber', '#15171f', 5)
        m.plug(.05, .118, .045, 'y', 'rj45'); m.plug(.08, .118, .045, 'y', 'rj45'); m.plug(0, .118, .045, 'y', 'xlr')
    for x in (-.115, .115):
        for y in (-.09, .095):
            m.cyl(.010, .008, x, y, 0, 'z', 'rubber', '#15171d', n=10, bottom=True)
    m.look.screen = tex.save('phone_screen', s.a, 92)


def make_camera(m):
    m.lathe([(0, 0), (.072, 0), (.075, .003, 1), (.075, .010, 1), (.071, .013), (.022, .018), (.018, .030)], mat='dark', c='#1c1f29', n=36); m.cyl(.011, .28, z=.02, mat='metal', c='#c6cbd6', n=16); m.lathe([(.011, 0), (.016, .003), (.016, .032), (.011, .035)], z=.27, mat='dark', c='#14161e', n=16); m.cyl(.0085, .19, z=.29, mat='metal', c='#aab0bc', n=16); m.knob(.015, 0, .286, 'x', .008, .014, '#14161e', None, 10)
    m.cable([(.03, .066, .012), (.02, .035, .04), (.014, .012, .14), (-.012, .012, .30), (.0, .020, .44), (.0, .045, .495)], .003)
    with m.at(z=.478):
        w = '#f1f2f6'; m.lathe([(0, 0), (.046, 0), (.052, .004), (.055, .020), (.053, .034, 1), (.050, .037), (0, .037)], mat='plastic', c=w, n=40); m.ring(.0525, .0014, z=.0355, mat='dark', c='#14161e', n=40, m=6); m.led(0, -.0545, .018, '-y', .0026, 'green')
        for q in (-1, 1):
            m.prism([(-.026, 0), (.026, 0), (.030, .045), (.022, .078), (0, .088), (-.022, .078), (-.030, .045)], .014, q * .050 - .007, 0, .036, 'plastic', w, .004, 'x', sharp=40); m.cyl(.015, .002, q * .057, 0, .096, 'x' if q > 0 else '-x', 'dark', '#2a2e3b', .0008, 20)
        with m.at(0, 0, .096, rx=-6):
            m.box(.084, .088, .080, 0, .004, -.040, 'plastic', w, .022, 3); m.cyl(.036, .016, 0, -.036, 0, '-y', 'dark', '#14161e', .004, 32); m.lathe([(.032, .014), (.032, .034, 1), (.030, .036), (.026, .036), (.022, .022), (.019, .018)], 0, -.034, 0, '-y', 'dark', '#0c0d12', 32); m.lathe([(.0195, .018), (.014, .022), (.007, .0245), (0, .025)], 0, -.034, 0, '-y', 'glossdark', '#1c2b5a', 24, sharp=80); m.ring(.0305, .0011, 0, -.066, 0, '-y', 'chrome', '#8d94a4', 32, 5)
            m.box(.020, .006, .008, 0, -.041, .032, 'OnAir', b=.002); m.vents(.05, .03, 0, .0485, 0, 6, 'y', rib='#c9ced8')


def make_turntables(m):
    c = tex.Canvas(1024, 512, '#0c0d12'); import random
    for k, q in enumerate((PINK, TEAL)):
        x, y = 256 + k * 512, 256; c.circ(x, y, 254, '#08090d'); r = random.Random(k)
        for i in range(74):
            R = 104 + i * 2.0; c.ring(x, y, R, 1.0, '#2c303d' if i % 3 else '#15171f', .75 if i % 14 else 0)
        for R in (132, 168, 199, 226):
            c.ring(x, y, R, 3.4, '#050609')
        for a in (35, 215):
            for d in range(9):
                c.ring(x, y, 176, 146, '#aab4cc', .018 + .004 * (4 - abs(d - 4)), a - 18 + d * 2, a + 18 - d * 2)
        c.circ(x, y, 92, q); c.ring(x, y, 84, 3, '#ffffff', .7); c.rect(x - 60, y - 54, 120, 9, '#ffffff', 4, .9); c.rect(x - 40, y - 36, 80, 6, '#14182b', 3, .8); c.rect(x - 76, y + 30, 50, 5, '#14182b', 2, .7); c.rect(x - 76, y + 42, 36, 5, '#14182b', 2, .7); c.rect(x + 28, y + 30, 44, 5, '#14182b', 2, .7); c.circ(x, y, 8, '#e8eaf0')
    for k, s in enumerate((-1, 1)):
        with m.at(s * .242, 0, 0):
            m.box(.45, .350, .020, 0, 0, .018, 'rubber', '#1a1c24', .005); m.box(.452, .352, .034, 0, 0, .036, 'metal', '#c3c8d2', .006, 1)
            for x in (-.19, .19):
                for y in (-.14, .14):
                    m.lathe([(0, 0), (.022, 0), (.024, .004), (.024, .014), (.019, .019)], x, y, 0, 'z', 'rubber', '#101218', 18)
            z = .070; cx = -.048; m.lathe([(.172, 0), (.172, .002), (.168, .002)], cx, 0, z - .0005, 'z', 'dark', '#14161e', 48)
            with m.node('platter_' + 'lr'[k], cx, 0, z):
                m.lathe([(.160, 0), (.163, .003), (.163, .017, 1), (.161, .019), (0, .019)], cx, 0, z, 'z', 'metal', '#aeb4c0', 60)
                for i in range(60):
                    t = math.radians(i * 6); m.cyl(.0018, .0012, cx + math.cos(t) * .1628, math.sin(t) * .1628, z + .010, (math.cos(t), math.sin(t), 0), 'chrome', '#f4f6fa', 0, 5)
                m.cyl(.153, .003, cx, 0, z + .019, 'z', 'fabric', '#3a3f50', .001, 48); m.lathe([(.149, 0), (.150, .0012, 1), (.1485, .0022)], cx, 0, z + .022, 'z', 'glossdark', '#08090d', 60); R = .1485; n = 60
                P = [(cx + math.cos(math.radians(i * 6)) * R, math.sin(math.radians(i * 6)) * R, z + .0242) for i in range(n)]; U = [((256 + k * 512 + math.cos(math.radians(i * 6)) * 253) / 1024, .5 + math.sin(math.radians(i * 6)) * 253 / 512) for i in range(n)]
                m.add(P, [(0, 0, 1)] * n, U, [tuple(range(n))], 'art', '#ffffff'); m.cyl(.0035, .010, cx, 0, z + .024, 'z', 'chrome', '#d8dbe2', .0015, 10)
            # tonearm: base, weight, curved tube, head
            ax, ay = .165, .098; m.lathe([(.040, 0), (.040, .004, 1), (.038, .006), (.024, .008), (.022, .024, 1), (.020, .026), (0, .026)], ax, ay, z, 'z', 'metal', '#8d94a4', 32); m.ring(.0385, .0011, ax, ay, z + .006, mat='chrome', c='#e8eaf0', n=32, m=5); zz = z + .036; m.cyl(.011, .016, ax, ay, z + .024, 'z', 'dark', '#2a2e3b', .002, 16)
            m.tube([(ax + .004, ay + .052, zz), (ax, ay, zz), (ax - .004, ay - .060, zz), (ax - .012, ay - .125, zz - .001), (ax - .046, ay - .180, zz - .004), (ax - .057, ay - .200, zz - .006)], .0042, 'chrome', '#dfe2e8', 10, 5); m.cyl(.017, .030, ax + .0025, ay + .030, zz, 'y', 'metal', '#aeb4c0', .003, 22, bottom=True); m.cyl(.0172, .006, ax + .0025, ay + .030, zz, 'y', 'dark', '#14161e', .001, 22)
            with m.at(ax - .066, ay - .217, zz - .008, rz=-28):
                m.box(.017, .038, .005, 0, 0, 0, 'dark', '#14161e', .0015); m.box(.011, .018, .010, 0, -.006, -.009, 'satin', CORAL, .0015); m.tube([(.009, -.008, .003), (.020, -.014, .004), (.026, -.014, .008)], .0013, 'chrome', '#c6cbd6', 5)
            m.box(.010, .012, .030, ax + .022, ay - .055, z, 'dark', '#14161e', .002)
            # start button, pitch fader, lamp
            m.box(.040, .028, .005, -.196, -.148, z, 'dark', '#2a2e3b', .0015); m.led(-.196, -.148, z + .005, 'z', .004, 'green'); m.cyl(.011, .024, -.196, -.105, z, 'z', 'dark', '#2a2e3b', .003, 18); m.led(-.192, -.108, z + .024, 'z', .004, 'red'); m.box(.026, .125, .0012, .196, -.088, z, 'dark', '#14161e', .0005); m.box(.003, .100, .001, .196, -.088, z + .001, 'dark', '#030408', 0); m.box(.021, .012, .009, .196, -.076, z + .0015, 'plastic', '#e8eaf0', .002); m.led(.176, -.088, z, 'z', .0025, 'teal')
            for i in range(9):
                m.quad(.005, .0009, .212, -.088 + (i - 4) * .0115, z + .0006, 'z', 'dark', c='#3a3f4f')
            m.cyl(.006, .012, -.13, .160, z, 'z', 'chrome', '#c6cbd6', .002, 12); m.cable([(.10, .176, .040), (.11, .190, .020), (.14, .198, .006), (.18, .200, .005)], .003)
    m.look.art = tex.save('turntables', c.a, 92)
