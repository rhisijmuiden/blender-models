"""For offices and events: meeting table, printer, water cooler, award cabinet and the show trailer."""
import math
import tex
from mathutils import Vector
from kit import rounded, region
from studio import Panel, playout, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from newsroom import tub, charts, notebook, cans, _arm_mic, _monitors

BLACK = '#14161e'; GRAPH = '#22252f'; STEEL = '#c3c8d2'; GOLD = '#e0b04a'; SILVER = '#dfe2e8'; COPPER = '#d08a58'


def glass(m, x, y, z, k=1.0, fill=.6):
    """Drinking glass with water."""
    with m.at(x, y, z, s=k):
        m.lathe([(.026, 0), (.031, .105, 1), (.0295, .106), (.0255, .008), (0, .008)], mat='Glass', n=16); m.lathe([(0, .006), (.0254, .006), (.0254 + .004 * fill, .006 + .095 * fill), (0, .006 + .095 * fill)], mat='satin', c='#b4dbe6', n=14)


def laptop(m, x, y, z, rz, uv, c='#c3c8d2'):
    """Open laptop; the screen looks along -Y."""
    with m.at(x, y, z, rz=rz):
        m.box(.33, .23, .014, 0, 0, .002, 'metal', c, .004, 1); m.box(.285, .098, .001, 0, .038, .0158, 'dark', '#15171f', 0); m.box(.105, .062, .0008, 0, -.066, .0158, 'metal', '#9aa0ac', 0)
        for r in range(5):
            n = (13, 13, 12, 11, 5)[r]
            for i in range(n):
                w = .0185 if r < 4 else (.030, .030, .110, .030, .030)[i]; X = (i - (n - 1) / 2) * .0212 if r < 4 else (-.115, -.080, 0, .080, .115)[i]; m.quad(w, .0150, X, .077 - r * .0192, .0172, 'z', 'dark', c='#3a4052')
        with m.at(0, .115, .014, rx=-16):
            m.box(.33, .007, .215, 0, 0, 0, 'metal', c, .003); m.quad(.312, .195, 0, -.0038, .110, '-y', 'Screen', uv)
        m.cyl(.006, .28, -.14, .116, .012, 'x', 'dark', GRAPH, .001, 10, bottom=True)


def make_meeting(m):
    T = .745; cx = -.24; L = 2.34; s = tex.Canvas(1024, 1024, '#101a30'); m.look.glow = TEAL
    charts(s, 0, 0, 1024, 576); s.rect(0, 584, 512, 320, '#eef1f7'); s.rect(0, 584, 512, 34, '#26304c'); s.label(16, 595, 150, 13, '#f4f5fb', .9, 3)
    for i in range(3):
        s.rect(16 + i * 164, 634, 152, 110, '#ffffff', 8); s.ring(92 + i * 164, 689, 36, 15, '#dbe1ee', a0=0, a1=360); s.ring(92 + i * 164, 689, 36, 15, (TEAL, CORAL, AMBER)[i], a0=0, a1=(250, 160, 310)[i])
    s.wave(16, 760, 480, 60, '#2f9d92', 3, 6, 4); s.label(16, 840, 440, 16, '#7884a8', .9, 7); s.label(16, 868, 330, 16, '#7884a8', .9, 8); s.rect(520, 584, 300, 200, '#0b1424', 14); s.label(540, 606, 150, 22, TEAL, .9, 4); s.ring(740, 684, 50, 14, GREEN, a0=0, a1=280)
    for i in range(3):
        s.rect(540, 650 + i * 38, 130, 24, '#1d3a5a', 8)
    # top: boat shape in oak with a dark cable box down the middle, on two slab legs
    n = 14; E = [(cx - L / 2 + L * i / n, -(.385 + .065 * math.sin(math.pi * i / n))) for i in range(n + 1)]; out = E + [(x, -y) for x, y in E[::-1]]
    m.prism(out, .034, 0, 0, T - .034, 'oak', '#ffffff', .006, b2=.018, sharp=40)
    for x in (cx - .72, cx + .72):
        m.prism([(-.27, .03), (.27, .03), (.20, T - .07), (-.20, T - .07)], .050, x - .025, 0, 0, 'walnut', '#ffffff', .005, 'x', sharp=20); m.box(.070, .62, .030, x, 0, 0, 'dark', GRAPH, .008, 1); m.box(.16, .46, .036, x, 0, T - .070, 'dark', GRAPH, .005)
    m.box(1.44, .060, .090, cx, 0, T - .125, 'dark', GRAPH, .006); m.cable([(cx + .1, .03, T - .05), (cx + .15, .06, .5), (cx + .4, .08, .2), (cx + .70, .10, .05), (cx + 1.0, .10, .008), (cx + 1.45, .04, .008)], .007)
    m.box(.52, .125, .0035, cx, 0, T - .001, 'metal', '#9aa0ac', .0015); m.box(.50, .105, .0015, cx, 0, T + .002, 'dark', BLACK, .0005)
    for i in range(3):
        x = cx - .17 + i * .075; m.cyl(.021, .002, x, 0, T + .003, mat='dark', c='#2a2e3b', n=18); m.cyl(.016, .0006, x, 0, T + .005, mat='dark', c='#05060a', b=0, n=16)
    for i in range(3):
        m.plug(cx + .06 + i * .030, .018, T + .0034, 'z', 'rj45'); m.plug(cx + .06 + i * .030, -.022, T + .0034, 'z', 'jack')
    m.led(cx + .19, 0, T + .0034, 'z', .005, 'green')
    # chairs
    cols = ('#3f7f86', '#3f7f86', '#d9803a', '#3f7f86', '#d9803a', '#3f7f86')
    for i in range(6):
        x = cx + (i % 3 - 1) * .74; y = -.685 if i < 3 else .685; rz = (180 if y < 0 else 0) + (5, -4, 3, -3, 4, -6)[i]
        with m.at(x, y, 0, rz=rz):
            tub(m, cols[i], wood=False)
        m.place('place_seat%d' % (i + 1), x, y, 0, 180 if y < 0 else 0)
    # on the table: laptop, jug and glasses on a tray, conference phone, papers, notebooks, tablet
    z = T; laptop(m, cx - .74, -.22, z, 4, region(0, 584, 512, 320, 1024, 1024))
    with m.at(cx + .46, 0, z):
        m.lathe([(0, 0), (.145, 0), (.150, .004), (.153, .014, 1), (.150, .015), (.145, .006), (0, .006)], mat='walnut', c='#ffffff', n=36)
        m.lathe([(0, .010), (.048, .010), (.052, .020), (.052, .130), (.046, .135), (0, .135)], -.045, .02, 0, mat='satin', c='#b4dbe6', n=24)
        m.lathe([(0, .007), (.052, .007), (.056, .014), (.056, .17), (.048, .205), (.052, .235, 1), (.050, .236), (.046, .205)], -.045, .02, 0, mat='Glass', n=26); m.tube([(-.098, .02, .19), (-.140, .02, .18), (-.145, .02, .11), (-.100, .02, .06)], .0055, 'Glass', n=8, soft=3)
        for k in range(3):
            m.ball(.014, -.045 + math.cos(k * 2.1) * .028, .02 + math.sin(k * 2.1) * .028, .128, 'satin', ('#ffe27a', '#8fcf7a', '#ffe27a')[k], 9, 5, (1, 1, .4))
        glass(m, .065, .065, .006, .9, .5); glass(m, .080, -.030, .006, .9, .3); glass(m, .010, -.085, .006, .9, .7)
    glass(m, cx - .46, .20, z, 1, .5); glass(m, cx + .98, -.14, z, 1, .6)
    with m.at(cx - .42, .0, z, rz=30):
        for k in range(3):
            t = math.radians(90 + k * 120); m.prism([(math.cos(t + q) * r, math.sin(t + q) * r) for q, r in ((-.9, .045), (-.16, .118), (0, .124), (.16, .118), (.9, .045))], .022, 0, 0, .004, 'dark', '#2a2e3b', .006, bottom=False)
            m.led(math.cos(t) * .104, math.sin(t) * .104, .026, 'z', .004, 'green')
        m.cyl(.052, .030, mat='dark', c='#1b1e28', n=28, b=.006); m.ring(.046, .0022, z=.0305, mat='Led', n=30, m=5, led='teal'); m.quad(.036, .022, 0, .012, .0304, 'z', 'Screen', region(520, 584, 300, 200, 1024, 1024))
        for i in range(6):
            m.cyl(.0045, .002, -.016 + (i % 3) * .016, -.012 - (i // 3) * .013, .0300, mat='plastic', c='#e8eaf0', n=8)
    with m.at(cx + .05, .25, z, rz=186):
        m.box(.25, .18, .008, 0, 0, 0, 'glossdark', '#0c0d12', .003, 1); m.quad(.232, .162, 0, 0, .0083, 'z', 'Screen', region(0, 0, 1024, 576, 1024, 1024))
    for i, (x, y, r) in enumerate(((cx + .02, -.27, 3), (cx + .74, .24, 176), (cx - .70, .26, 184))):
        m.paper(.21, .297, x, y, z, r, seed=i + 2) if i != 1 else notebook(m, x, y, z, r, AMBER, True, 4)
    m.tube([(cx + .09, -.35, z + .006), (cx + .15, -.22, z + .006)], .0042, 'satin', CORAL, 8); m.paper(.21, .297, cx + .035, -.262, z + .0016, 9, seed=7); notebook(m, cx + .77, -.25, z, -7, CORAL, True, 1)
    m.mug(cx - .99, -.10, z, '#f4f5fb', 140); m.mug(cx - .22, .27, z, '#ffb057', 20); m.mug(cx + .28, -.25, z, '#3fb6a8', 200)
    # screen on a wheeled stand at the end, turned to the table
    with m.at(1.36, 0, 0, rz=-90):
        m.box(.72, .060, .040, 0, .04, .070, 'dark', GRAPH, .010, 1)
        for x in (-.33, .33):
            m.box(.050, .24, .036, x, .02, .072, 'dark', GRAPH, .010, 1)
            for y in (-.075, .105):
                m.cyl(.030, .022, x - .011, y, .030, 'x', 'rubber', '#101218', .005, 16, bottom=True); m.box(.034, .045, .012, x, y, .060, 'metal', '#8d94a4', .003)
        for x in (-.10, .10):
            m.cyl(.020, 1.42, x, .05, .10, mat='metal', c='#aab0bc', n=16)
        m.box(.34, .14, .016, 0, .0, .74, 'oak', '#ffffff', .003); m.box(.25, .09, .038, -.01, 0, .756, 'dark', BLACK, .005); m.led(.09, -.0455, .776, '-y', .003, 'teal'); m.box(.34, .030, .34, 0, .035, 1.20, 'dark', '#3a3f4f', .004)
        with m.at(0, -.010, 1.37):
            m.monitor(1.14, .655, region(0, 0, 1024, 576, 1024, 1024), 0, '#1a1c26', .008, .034)
        m.box(.13, .030, .030, 0, .0, 1.702, 'dark', BLACK, .008, 1); m.cyl(.010, .004, 0, -.015, 1.717, '-y', 'glossdark', '#1c2b5a', .001, 16); m.led(.045, -.0152, 1.717, '-y', .003, 'green')
        m.cable([(.03, .06, 1.2), (.05, .085, 1.0), (.02, .09, .8), (.0, .085, .4), (.02, .08, .11)], .005); m.box(.90, .012, .010, 0, .030, 1.036, 'Glow', b=.002)
    m.look.screen = tex.save('meeting_screen', s.a, 92)


def make_printer(m):
    W, D = .60, .62; yb = .10; f = yb - D / 2; w = '#cdd1da'; dk = '#3a4052'; s = tex.Canvas(512, 320, '#eef1f7')
    s.rect(0, 0, 512, 46, '#26304c'); s.circ(28, 23, 12, TEAL); s.label(54, 15, 180, 16, '#f4f5fb', .9, 2); s.rect(440, 14, 54, 18, GREEN, 8)
    for i in range(6):
        x, y = 16 + (i % 3) * 112, 62 + (i // 3) * 124; q = (TEAL, BLUE, AMBER, VIOLET, CORAL, '#8f97b5')[i]; s.rect(x, y, 100, 112, '#ffffff', 12); s.rect(x + 26, y + 18, 48, 52, q, 8); s.rect(x + 36, y + 30, 28, 5, '#ffffff', 2); s.rect(x + 36, y + 42, 28, 5, '#ffffff', 2); s.label(x + 20, y + 86, 62, 11, '#56618a', .9, i)
    s.rect(360, 62, 136, 236, '#ffffff', 12); s.ring(428, 130, 42, 14, '#dbe1ee', a0=0, a1=360); s.ring(428, 130, 42, 14, TEAL, a0=0, a1=250)
    for i, q in enumerate(('#15171f', '#2fb4d0', '#e0559a', '#f2c832')):
        s.rect(378 + i * 27, 198, 20, 84, '#dbe1ee', 4); s.rect(378 + i * 27, 198 + (20, 44, 30, 12)[i], 20, 84 - (20, 44, 30, 12)[i], q, 4)
    X = -.06
    with m.at(X, 0, 0):
        m.box(W - .04, D - .04, .05, 0, yb, .050, 'dark', GRAPH, .006)
        for x in (-.24, .24):
            for y in (-.24, .24):
                m.cyl(.027, .022, x - .011, yb + y, .027, 'x', 'rubber', '#101218', .005, 16, bottom=True); m.box(.034, .05, .012, x, yb + y, .050, 'metal', '#8d94a4', .003)
        # four paper drawers with level windows
        m.box(W, D - .02, .53, 0, yb + .01, .10, 'plastic', w, .010, 2)
        for k in range(4):
            z = .112 + k * .129; m.box(W - .015, .024, .122, 0, f + .004, z, 'plastic', '#eceef3' if k < 3 else '#d3d7e0', .006, 1); m.box(.24, .010, .030, 0, f - .006, z + .070, 'dark', dk, .008, 1); m.box(.030, .004, .052, .235, f - .0085, z + .040, 'dark', BLACK, .002); m.quad(.020, .040 * (.9, .5, .75, .3)[k], .235, f - .0112, z + .046 + .040 * (.9, .5, .75, .3)[k] / 2, '-y', 'paper', c='#fbfaf5'); m.quad(.040, .018, -.235, f - .0084, z + .062, '-y', 'satin', c=(TEAL, AMBER, BLUE, '#f4f5fb')[k])
        # print works with a door, then the open space where the paper comes out
        m.box(W, D, .20, 0, yb, .635, 'plastic', w, .012, 2); m.box(W - .05, .010, .150, 0, f - .002, .655, 'plastic', '#eceef3', .005, 1); m.box(.16, .006, .012, 0, f - .008, .786, 'dark', dk, .003); m.vents(.10, .10, .22, f - .0075, .73, 7, '-y', rib='#c3c8d2')
        m.box(.20, D, .150, .20, yb, .83, 'plastic', w, .010, 1); m.box(.05, D, .150, -.275, yb, .83, 'plastic', w, .010, 1); m.box(W - .02, .10, .150, 0, yb + D / 2 - .06, .83, 'dark', GRAPH, .004)
        m.prism([(f + .01, .836), (f + .01, .846), (yb + .20, .875), (yb + .20, .836)], .345, -.248, 0, 0, 'dark', dk, .003, 'x', sharp=20)
        with m.at(-.075, yb - .085, .8575, rx=4.0):
            for k in range(4):
                m.box(.21, .297, .0022, .006 * (k % 2), -.008 * (k % 3), k * .0024, 'paper', '#fbfaf5' if k < 3 else '#ffffff', 0, rot=(0, 0, (1, -2, 2, 0)[k]))
            m.quad(.150, .020, 0, .105, .0098, 'z', 'paper', c='#26304c')
            for i in range(7):
                m.quad(.155 - (i * 37) % 50 * .001, .007, -.005, .070 - i * .018, .0098, 'z', 'paper', c='#8f97b5')
            m.quad(.070, .050, -.040, -.095, .0098, 'z', 'paper', c=TEAL); m.quad(.070, .050, .045, -.095, .0098, 'z', 'paper', c=AMBER)
        m.box(.30, .010, .006, -.075, yb + D / 2 - .112, .965, 'Led', b=.001, led='white')
        # scanner and document feeder with a stack of originals
        m.box(W, D, .070, 0, yb, .980, 'plastic', w, .010, 2); m.box(W - .02, D - .05, .018, 0, yb + .02, 1.050, 'dark', dk, .004); m.box(W - .01, D - .06, .055, 0, yb + .025, 1.066, 'plastic', w, .016, 2); m.box(.20, D - .08, .085, -.19, yb + .025, 1.072, 'plastic', '#eceef3', .022, 3); m.box(.006, .30, .016, -.088, yb + .02, 1.126, 'dark', BLACK, .002)
        with m.at(.085, yb + .02, 1.125, ry=-9):
            m.box(.33, .32, .010, 0, 0, 0, 'dark', dk, .004)
            for k in range(3):
                m.box(.29, .21, .0025, -.012 + k * .006, .003 * k, .010 + k * .0026, 'paper', '#fbfaf5', 0, rot=(0, 0, k - 1))
            for y in (-.118, .118):
                m.box(.10, .008, .022, -.03, y, .010, 'plastic', w, .003)
        # touch panel on the front edge, card reader, big start key
        with m.at(.13, f - .030, .985, rx=34):
            m.box(.300, .145, .020, 0, .020, 0, 'dark', GRAPH, .008, 1); m.quad(.176, .110, -.048, .022, .0204, 'z', 'Screen')
            for i in range(3):
                for j in range(3):
                    m.box(.015, .011, .004, .064 + i * .020, .058 - j * .018, .0195, 'plastic', '#e8eaf0', .0015, skip='-z')
            m.cyl(.013, .005, .075, -.022, .0195, 'z', 'Led', n=20, led='green'); m.cyl(.008, .004, .110, -.022, .0195, 'z', 'Led', n=14, led='red')
        m.box(.075, .050, .010, -.20, f + .03, 1.048, 'dark', BLACK, .003, 1); m.ring(.012, .0015, -.20, f + .03, 1.0585, 'z', 'Led', n=18, m=5, led='teal')
        # hand feed on the right, cable and air slots at the back
        with m.at(W / 2 - .002, yb - .03, .70, ry=-24):
            m.box(.20, .30, .010, .100, 0, 0, 'plastic', w, .004); m.box(.15, .21, .004, .085, 0, .010, 'paper', '#fbfaf5', 0)
            for y in (-.110, .110):
                m.box(.05, .008, .016, .06, y, .010, 'dark', dk, .002)
        b = yb + D / 2; m.vents(.30, .22, -.05, b, .45, 10, 'y', rib='#c3c8d2'); m.plug(.18, b, .22, 'y', 'iec'); m.plug(.18, b, .30, 'y', 'rj45'); m.cable([(.18, b + .004, .22), (.18, b + .035, .18), (.17, b + .030, .03), (.10, b + .03, .008), (-.1, b + .05, .008)], .0045)
        m.box(.13, .0012, .040, -.19, f - .0076, .745, 'satin', '#c9ced8', .0005); m.note(-.255, f - .0005, .935, '-y', '#ffe27a', .05, -5)
    # packs of paper beside it
    for k in range(3):
        with m.at(-.425 + .0, -.10 + .01 * k, .0 + k * .056, rz=(0, 3, -4)[k]):
            m.box(.118, .290, .054, 0, 0, 0, 'satin', ('#3fa79b', '#4d7fc0', '#e0913c')[k], .004); m.box(.119, .13, .0545, 0, 0, 0, 'paper', '#f4f5fb', .0035); m.quad(.05, .020, 0, .02, .0549, 'z', 'satin', c='#26304c')
    m.look.screen = tex.save('printer_screen', s.a, 92)


def _bottle(m, x, y, z, rx=0, ry=0, water=.9):
    """Big water bottle, neck towards local -Z; the middle of its neck ring at the origin."""
    with m.at(x, y, z, rx=rx, ry=ry):
        p = [(.027, 0), (.027, .030), (.040, .050), (.100, .085), (.134, .120), (.137, .150), (.130, .165), (.137, .180), (.137, .225), (.130, .240), (.137, .255), (.137, .330), (.130, .345), (.137, .360), (.137, .395), (.118, .418), (0, .420)]
        m.lathe(p, mat='Glass', n=32, sharp=60); q = [r * .955 for r, h in p[:-2] if h < .42 * water]; m.lathe([(q[-1], .42 * water), (0, .42 * water)], mat='satin', c='#cfeaf5', n=28)
        for h in (.168, .243, .348):
            m.ring(.1305, .0025, 0, 0, h, mat='Glass', n=30, m=5)


def make_watercooler(m):
    W, D, H = .33, .34, .98; x0, yb = -.20, .22; f = yb - D / 2; w = '#e6e9ef'; m.look.glass = ('#5fb4e0', .34)
    with m.at(x0, 0, 0):
        m.box(W - .03, D - .03, .03, 0, yb, 0, 'dark', GRAPH, .004); m.box(W, D, H - .03, 0, yb, .03, 'plastic', w, .030, 3)
        # recess with two taps, drip tray, buttons and lights
        m.box(W - .06, .012, .30, 0, f - .002, .60, 'dark', '#1b1e28', .012, 1); m.box(W - .11, .006, .24, 0, f - .009, .63, 'dark', '#2f3547', .008, 1); m.box(W - .07, .105, .022, 0, f - .050, .596, 'dark', GRAPH, .008, 1)
        for i in range(8):
            m.box(.010, .080, .004, -.0875 + i * .025, f - .052, .617, 'metal', STEEL, .001)
        for s_, c in ((-1, '#2f7fd0'), (1, '#d8453f')):
            x = s_ * .062; m.box(.048, .060, .040, x, f - .035, .800, 'plastic', w, .010, 2); m.cyl(.011, .034, x, f - .048, .802, '-z', 'plastic', '#c9ced8', .002, 14); m.box(.036, .012, .060, x, f - .070, .788, 'satin', c, .005, 1, rot=(-14, 0, 0)); m.led(x, f - .0655, .858, '-y', .004, 'blue' if s_ < 0 else 'red')
        m.box(W - .05, .010, .085, 0, f - .002, .905, 'dark', '#2f3547', .008, 1); m.box(.090, .003, .030, 0, f - .0085, .932, 'glossdark', '#05060a', .002)
        for i in range(7):
            m.led(-.030 + i * .010, f - .0115, .947, '-y', .0032, 'teal' if i < 5 else 'off', True)
        for q, c in ((-.085, 'blue'), (.085, 'green')):
            m.cyl(.011, .004, q, f - .007, .947, '-y', 'chrome', '#c6cbd6', .001, 16); m.cyl(.0065, .002, q, f - .011, .947, '-y', 'Led', n=12, led=c)
        m.box(W - .05, .012, .46, 0, f - .002, .085, 'plastic', '#d3d7e0', .010, 1); m.box(.012, .014, .12, .115, f - .012, .30, 'dark', GRAPH, .004, 1)
        # drop sign on the door
        m.prism([(math.sin(a) * .045 * (1 if abs(a) > 1.2 else .72), -.015 - math.cos(a) * .045) for a in [k * .35 for k in range(-7, 8)]] + [(0, .078)], .002, 0, f - .008, .33, 'satin', '#4da3ff', .0006, '-y', bottom=False); m.ring(.026, .003, 0, f - .010, .313, '-y', 'satin', '#ffffff', 12, 5, arc=70, start=190)
        # collar and bottle
        m.lathe([(.150, 0), (.150, .012), (.135, .030, 1), (.125, .032), (.060, .020), (.0, .020)], 0, yb, H - .002, mat='plastic', c=w, n=36, sharp=40); _bottle(m, 0, yb, H + .020, water=.62)
        for i, (a, h) in enumerate(((.4, .10), (1.9, .15), (3.1, .12), (4.4, .20), (5.3, .07))):
            m.ball(.006 + .002 * (i % 3), math.cos(a) * .137, yb + math.sin(a) * .137, H + .02 + .12 + h * .5, 'satin', '#dff4fb', 7, 4)
        # cups in a tube on the right side
        m.cyl(.042, .30, W / 2 + .045, yb - .05, .56, mat='Glass', n=22, b=0); m.ring(.0425, .004, W / 2 + .045, yb - .05, .56, mat='plastic', c=w, n=24, m=6); m.cyl(.044, .014, W / 2 + .045, yb - .05, .855, mat='plastic', c=w, n=24, b=.005)
        for z in (.60, .80):
            m.box(.020, .05, .020, W / 2 + .004, yb - .05, z, 'plastic', w, .003)
        for i in range(14):
            m.lathe([(.026, 0), (.036, .055, 1), (.035, .056)], W / 2 + .045, yb - .05, .528 + i * .0155, mat='paper', c='#ffffff' if i % 2 else '#dbe9f4', n=16)
        b = yb + D / 2; m.vents(.22, .34, 0, b, .30, 12, 'y', rib='#c3c8d2')
        for i in range(8):
            m.bar((-.13, b + .016, .58 + i * .035), (.13, b + .016, .58 + i * .035), .0028, 'dark', GRAPH, 5)
        m.cable([(.10, b, .10), (.10, b + .03, .08), (.08, b + .03, .012), (.25, b + .02, .007)], .0045)
    # rack with two spare bottles, a bin with used cups
    for y in (-.02, .42):
        for x in (.14, .46):
            m.bar((x, y, .0), (x, y, .74), .009, 'chrome', '#9aa0ac', 8)
        for z in (.09, .44, .72):
            m.bar((.14, y, z), (.46, y, z), .006, 'chrome', '#9aa0ac', 7)
    for x in (.14, .46):
        for z in (.09, .44, .72):
            m.bar((x, -.02, z), (x, .42, z), .006, 'chrome', '#9aa0ac', 7)
    for z in (.09, .44):
        for x in (.235, .365):
            m.bar((x, -.02, z + .002), (x, .42, z + .002), .006, 'chrome', '#9aa0ac', 7)
        _bottle(m, .30, -.040, z + .145, rx=-90, water=1); m.cyl(.031, .030, .30, -.050, z + .145, 'y', 'satin', '#2f7fd0', .006, 20, bottom=True)
    with m.at(-.08, -.28, 0):
        m.lathe([(0, 0), (.085, 0), (.090, .004), (.108, .27, 1), (.105, .272), (.088, .012), (0, .012)], mat='satin', c='#3fa79b', n=32, sharp=40); m.ring(.1075, .0045, z=.270, mat='satin', c='#2f8d84', n=32, m=6)
        for i in range(7):
            a = i * 2.3; r = .045 if i else 0
            with m.at(math.cos(a) * r, math.sin(a) * r, .185 + .012 * (i % 3), rx=40 * math.cos(i * 1.7), ry=50 * math.sin(i * 2.1)):
                m.lathe([(0, 0), (.024, 0), (.034, .055, 1), (.033, .055), (.023, .002)], mat='paper', c='#ffffff' if i % 3 else '#dbe9f4', n=12)


def _plinth(m, x, y, z, w=.085, h=.032, c='#1b1e28', d=None):
    m.box(w, d or w, h, x, y, z, 'walnut' if c == 'w' else 'glossdark', '#ffffff' if c == 'w' else c, .003); m.box(w * .62, .002, h * .46, x, y - (d or w) / 2 - .0006, z + h * .27, 'chrome', GOLD, .0005)
    for i in range(2):
        m.quad(w * (.44 - .16 * i), h * .07, x, y - (d or w) / 2 - .0020, z + h * (.58 - .18 * i), '-y', 'dark', c='#4a3510')


def _cup(m, x, y, z, k=1, c=GOLD):
    with m.at(x, y, z, s=k):
        m.lathe([(0, 0), (.032, 0), (.034, .005), (.016, .016), (.009, .030), (.012, .046), (.008, .056), (.022, .070), (.046, .100), (.054, .150, 1), (.056, .158), (.053, .160), (.050, .150), (.040, .105), (0, .085)], mat='chrome', c=c, n=28, sharp=50)
        for s in (-1, 1):
            m.tube([(s * .050, 0, .146), (s * .078, 0, .150), (s * .084, 0, .122), (s * .064, 0, .096), (s * .040, 0, .092)], .0045, 'chrome', c, 7, 4)


def _star(r0, r1, n=5):
    return [(math.sin(i * math.pi / n) * (r0 if i % 2 == 0 else r1), math.cos(i * math.pi / n) * (r0 if i % 2 == 0 else r1)) for i in range(2 * n)]


def make_trophies(m):
    W, D, H = .94, .40, 1.82; yb = .28; f = yb - D / 2; zb = .46; m.look.glow = '#ffe2b0'; c = tex.Canvas(512, 512, '#14161e')
    # certificate without words
    c.rect(264, 8, 240, 240, '#f6f0de'); c.frame(274, 18, 220, 220, 4, '#b98a3a'); c.label(310, 44, 150, 20, '#26304c', .95, 4)
    for i in range(4):
        c.label(304, 88 + i * 20, 160, 9, '#7a7464', .9, i + 5)
    c.circ(384, 200, 22, GOLD); c.circ(384, 200, 14, '#fff0c0')
    # base cabinet with two doors, legs
    for x in (-.42, .42):
        for y in (-.15, .15):
            m.cyl(.016, .07, x, yb + y, 0, mat='chrome', c='#d9b46a', n=14, bottom=True)
    m.box(W, D, zb - .07, 0, yb, .07, 'walnut', '#ffffff', .005)
    for s in (-1, 1):
        m.box(W / 2 - .014, .014, zb - .10, s * W / 4, f - .004, .085, 'walnut', '#f0e4d8', .004); m.cyl(.010, .018, s * .035, f - .010, .30, '-y', 'chrome', '#d9b46a', .004, 14)
        for i in range(8):
            m.box(.010, .008, zb - .13, s * (W / 4) + (i - 3.5) * .050, f - .014, .100, 'walnut', '#c9b8a8', .003)
    # glass part: thin posts, lit back, glass shelves
    hh = H - zb; m.box(W, .016, hh - .04, 0, yb + D / 2 - .010, zb, 'dark', '#1d2230', .002); m.box(W, D, .045, 0, yb, H - .045, 'walnut', '#ffffff', .005); m.box(W - .05, D - .05, .006, 0, yb, zb - .002, 'fabric', '#2b3a52', .001)
    for x in (-1, 1):
        for y in (-1, 1):
            m.box(.018, .018, hh - .04, x * (W / 2 - .010), yb + y * (D / 2 - .010), zb, 'dark', BLACK, .003)
        m.quad(D - .04, hh - .05, x * (W / 2 - .008), yb, zb + hh / 2 - .02, 'x' if x > 0 else '-x', 'Glass'); m.box(.006, .006, hh - .07, x * (W / 2 - .028), yb + D / 2 - .024, zb + .012, 'Glow', b=.001)
    m.quad(W - .04, hh - .05, 0, f + .008, zb + hh / 2 - .02, '-y', 'Glass'); m.box(.004, .006, hh - .05, 0, f + .008, zb, 'chrome', '#8d94a4', 0); m.box(W - .06, .020, .008, 0, f + .05, H - .053, 'Glow', b=.001)
    for s in (-1, 1):
        m.cyl(.008, .012, s * .030, f + .008, 1.10, '-y', 'chrome', '#d9b46a', .003, 14)
    sh = (zb + .004, .905, 1.335)
    for z in sh[1:]:
        m.box(W - .045, D - .05, .008, 0, yb, z - .008, 'Glass', b=0); m.box(W - .05, .006, .005, 0, f + .030, z - .0065, 'Glow', b=.001)
        for x in (-1, 1):
            for y in (-.13, .13):
                m.cyl(.006, .018, x * (W / 2 - .020), yb + y, z - .018, '-x' if x > 0 else 'x', 'chrome', '#c6cbd6', .001, 10)
    Y = yb - .035
    # top shelf: golden microphone, star, sound wave
    z = sh[2]; _plinth(m, 0, Y, z, .125, .045, 'w'); z1 = z + .045
    with m.at(0, Y, z1):
        m.lathe([(.040, 0), (.030, .010), (.011, .022), (.010, .11), (.016, .125)], mat='chrome', c=GOLD, n=22, sharp=50); m.ring(.046, .0045, 0, 0, .215, '-y', 'chrome', GOLD, 26, 7, arc=180, start=180); m.cyl(.008, .05, z=.122, mat='chrome', c=GOLD, n=12)
        with m.at(0, 0, .215, rx=-12):
            m.lathe([(0, -.060), (.022, -.058), (.032, -.045), (.034, -.005, 1)], mat='chrome', c=GOLD, n=24, sharp=60); m.ring(.0345, .004, mat='chrome', c='#fff0c0', n=26, m=6); m.lathe([(.032, .0), (.033, .030), (.028, .058), (.014, .074), (0, .078)], mat='chrome', c='#c99a3a', n=24, sharp=70)
            for i in range(5):
                m.ring((.0335, .0340, .0325, .0285, .020)[i], .0016, z=.012 + i * .0135, mat='chrome', c='#fff0c0', n=24, m=4)
            for i in range(8):
                t = math.radians(i * 45); m.tube([(math.cos(t) * .0345, math.sin(t) * .0345, .004), (math.cos(t) * .0345, math.sin(t) * .0345, .030), (math.cos(t) * .029, math.sin(t) * .029, .058), (math.cos(t) * .013, math.sin(t) * .013, .076)], .0014, 'chrome', '#fff0c0', 4, 2)
    _plinth(m, -.29, Y, z, .095, .034); m.lathe([(.022, 0), (.010, .03), (.008, .10), (.014, .12)], -.29, Y, z + .034, mat='chrome', c=SILVER, n=18, sharp=50); m.prism(_star(.062, .027), .020, -.29, Y + .010, z + .212, 'chrome', SILVER, .005, '-y', sharp=10)
    _plinth(m, .29, Y, z, .150, .034, d=.075)
    for i in range(9):
        h = (.04, .08, .13, .19, .15, .21, .12, .07, .035)[i]; m.box(.009, .022, h, .29 + (i - 4) * .0145, Y, z + .034 + .105 - h / 2, 'chrome', (GOLD, COPPER)[i % 2], .003)
    m.bar((.222, Y, z + .139), (.358, Y, z + .139), .003, 'chrome', GOLD, 6)
    # middle shelf: gold record in a frame, cups
    z = sh[1]
    with m.at(0, Y + .06, z, rx=-9):
        m.box(.30, .018, .30, 0, 0, 0, 'glossdark', '#15171f', .004, 1); m.box(.272, .002, .272, 0, -.0095, .014, 'fabric', '#2b3a52', 0); m.lathe([(.108, 0), (0, .0008)], 0, -.0112, .158, '-y', 'chrome', GOLD, 40)
        for k in range(8):
            m.ring(.052 + k * .0068, .0009, 0, -.0118, .158, '-y', 'chrome', '#b98a30', 40, 4)
        m.cyl(.038, .0012, 0, -.0118, .158, '-y', 'satin', CORAL, .0003, 30); m.cyl(.005, .0008, 0, -.0130, .158, '-y', 'dark', BLACK, 0, 12); m.box(.10, .002, .022, 0, -.0108, .018, 'chrome', GOLD, .0005)
    _plinth(m, -.30, Y, z, .105, .040, 'w'); _cup(m, -.30, Y, z + .040, 1.30, GOLD); _plinth(m, .27, Y - .03, z, .080, .030); _cup(m, .27, Y - .03, z + .030, .95, SILVER); _plinth(m, .38, Y + .05, z, .070, .026); _cup(m, .38, Y + .05, z + .026, .80, COPPER)
    # lowest: glass obelisk, globe with rings, certificate, medal on a cushion
    z = sh[0]; _plinth(m, -.32, Y, z, .100, .030); m.prism([(-.036, 0), (.036, 0), (.030, .20), (.0, .235), (-.030, .17)], .036, -.32, Y + .018, z + .030, 'Glass', b=.003, axis='-y'); m.prism([(-.020, 0), (.020, 0), (.012, .11), (-.012, .09)], .006, -.32, Y + .003, z + .036, 'satin', TEAL, .001, '-y')
    _plinth(m, .31, Y, z, .110, .036, 'w'); m.lathe([(.030, 0), (.012, .014), (.008, .05)], .31, Y, z + .036, mat='chrome', c='#d9b46a', n=18, sharp=50); m.ball(.052, .31, Y, z + .140, 'glossdark', '#1f4f7a', 24, 14)
    for a, q in ((0, 0), (60, 0), (-60, 0)):
        with m.at(.31, Y, z + .140, rx=90 + a * .4, ry=a * .5):
            m.ring(.062, .0028, mat='chrome', c=GOLD, n=32, m=6)
    with m.at(0, Y + .08, z, rx=-12):
        m.box(.25, .014, .25, 0, 0, 0, 'walnut', '#ffffff', .004); m.quad(.215, .215, 0, -.0076, .125, '-y', 'art', region(264, 8, 240, 240, 512, 512))
    m.pillow(.15, .11, .045, -.06, Y - .075, z + .022, c='#8a2f4a'); m.cyl(.026, .005, -.06, Y - .080, z + .043, mat='chrome', c=GOLD, n=26, b=.0015); m.prism(_star(.016, .007), .0025, -.06, Y - .080, z + .048, 'chrome', '#fff0c0', .0006, bottom=False)
    for s in (-1, 1):
        m.surf(lambda u, v, s=s: (-.06 + s * (.006 + .030 * u) + (v - .5) * .018, Y - .056 + .055 * u, z + .046 - .020 * u * u), 5, 1, 'paper', (CORAL, '#f4f5fb')[s > 0], flip=False)
    # on top: an old award and a low plant
    m.box(.16, .12, .012, -.26, yb, H, 'walnut', '#ffffff', .003); _cup(m, -.26, yb, H + .012, 1.15, COPPER)
    from desks import succulent
    succulent(m, .28, yb, H, 1.1); m.look.art = tex.save('trophies', c.a, 92)


def _smooth(p):
    p = max(0, min(1, p)); return p * p * (3 - 2 * p)


def make_mobilestudio(m):
    """Show trailer: hitch at -X, the hatch opens to the front (-Y)."""
    X0, X1, Y0, Y1 = -1.85, 2.48, -.62, 1.16; ZF, ZT = .50, 2.50; zs = .36; HX0, HX1, HZ0, HZ1 = -1.34, .78, 1.36, 2.30; w = '#eef0f4'; L = X1 - X0; cx = (X0 + X1) / 2; cy = (Y0 + Y1) / 2; m.look.glow = '#ffe2b0'; m.look.glass = ('#dceff2', .16)
    s = tex.Canvas(1024, 1152); playout(s, 0, 0, 1024, 576, 0); playout(s, 0, 576, 1024, 576, 1); c = tex.Canvas(1024, 512, '#1b1e29')
    # chassis, drawbar with coupling, nose wheel, battery box
    for y in (Y0 + .22, Y1 - .22):
        m.box(L - .1, .060, .10, cx, y, .36, 'galv', '#aab0bc', .004); m.bar((X0 + .05, y, .40), (-2.50, .27 + (y - .27) * .10, .42), .032, 'galv', '#aab0bc', 10)
    m.bar((-2.56, .27, .42), (-2.30, .27, .42), .034, 'galv', '#aab0bc', 12); m.box(.13, .085, .070, -2.60, .27, .405, 'dark', GRAPH, .020, 2); m.tube([(-2.56, .27, .46), (-2.62, .27, .50), (-2.72, .27, .505)], .013, 'satin', CORAL, 8, 3)
    with m.at(-2.34, .36, 0):
        m.cyl(.025, .52, z=.17, mat='chrome', c='#c6cbd6', n=14); m.cyl(.032, .24, z=.34, mat='galv', c='#aab0bc', n=14); m.cyl(.085, .050, 0, -.025, .085, 'y', 'rubber', '#15171f', .014, 24, bottom=True); m.cyl(.040, .054, 0, -.027, .085, 'y', 'metal', STEEL, .004, 16, bottom=True); m.box(.10, .012, .12, 0, .032, .08, 'metal', '#8d94a4', .003); m.tube([(0, 0, .69), (0, 0, .72), (.09, 0, .72), (.09, 0, .76)], .008, 'chrome', '#c6cbd6', 8); m.cyl(.013, .05, .09, 0, .75, mat='rubber', c='#15171f', n=10)
    m.box(.28, .36, .22, -2.06, .16, .42, 'dark', GRAPH, .020, 2); m.box(.06, .012, .05, -2.06, -.022, .56, 'chrome', '#c6cbd6', .003)
    # tandem wheels in an arch
    for y, a in ((Y0 + .025, '-y'), (Y1 - .025, 'y')):
        for x in (.10, .84):
            with m.face(x, y, .33, a):
                m.lathe([(.16, -.19), (.29, -.19), (.325, -.17), (.33, -.14), (.33, -.05), (.325, -.02), (.29, 0), (.215, .0), (.205, -.008)], mat='rubber', c='#15171f', n=26, sharp=50); m.lathe([(.208, -.010), (.198, -.018), (.185, -.070), (.10, -.045), (.075, -.018), (.060, -.012), (0, -.012)], mat='metal', c=STEEL, n=24, sharp=40)
                for i in range(10):
                    t = math.radians(i * 36); m.cyl(.020, .002, math.cos(t) * .145, math.sin(t) * .145, -.062, 'z', 'dark', '#15171f', 0, 8)
                for i in range(5):
                    t = math.radians(i * 72 + 10); m.cyl(.009, .012, math.cos(t) * .045, math.sin(t) * .045, -.014, 'z', 'chrome', '#dfe2e8', 0, 6)
        m.box(1.50, .22, .34, .47, y + (.13 if a == '-y' else -.13), .40, 'dark', '#0c0d12', .004, skip='-z ' + a)
    # lower side with the arch cut out, the same at the back
    def arch(z1):
        P = [(X0 + .03, zs), (-.29, zs), (-.29, .60)]; P += [(-.29 + .16 * (1 - math.cos(t)), .60 + .16 * math.sin(t)) for t in [i * math.pi / 12 for i in range(1, 7)]]; P += [(1.23 - .16 * (1 - math.cos(t)), .60 + .16 * math.sin(t)) for t in [i * math.pi / 12 for i in range(6, 0, -1)]]; return P + [(1.23, .60), (1.23, zs), (X1 - .03, zs), (X1 - .03, z1), (X0 + .03, z1)]
    m.prism(arch(HZ0), .040, 0, Y0 + .040, 0, 'plastic', w, .003, '-y', sharp=30); A = [(-.29 + .0, zs)] + arch(1)[2:-4] + [(1.23, zs)]; m.tube([(x, Y0 - .004, z) for x, z in A], .012, 'dark', GRAPH, 8, caps=True); m.tube([(x, Y1 + .004, z) for x, z in A], .012, 'dark', GRAPH, 8, caps=True)
    m.prism([(-x, z) for x, z in arch(ZT - .03)], .040, 0, Y1 - .040, 0, 'plastic', w, .003, 'y', sharp=30)
    for a, b, z0, z1 in ((X0 + .03, HX0, HZ0, ZT - .03), (HX1, X1 - .03, HZ0, ZT - .03), (HX0, HX1, HZ1, ZT - .03)):
        m.box(b - a, .040, z1 - z0, (a + b) / 2, Y0 + .020, z0, 'plastic', w, 0)
    for x, sgn in ((X0, 1), (X1, -1)):
        m.box(.040, Y1 - Y0 - .06, ZT - zs - .03, x + sgn * .020, cy, zs, 'plastic', w, 0)
        for y in (Y0, Y1):
            m.box(.060, .060, ZT - zs - .02, x + sgn * .026, y + (.026 if y < 0 else -.026), zs - .005, 'metal', STEEL, .022, 1)
    m.box(L - .06, Y1 - Y0 - .46, .040, cx, cy, ZF - .040, 'matte', '#56617a', .002)
    for y in (Y0 + .14, Y1 - .14):
        m.box(1.50, .20, .040, X0 + .80, y, ZF - .040, 'matte', '#56617a', .002); m.box(1.20, .20, .040, X1 - .63, y, ZF - .040, 'matte', '#56617a', .002)
    m.box(L + .02, Y1 - Y0 + .02, .075, cx, cy, ZT - .055, 'plastic', w, .034, 3)
    for z in (zs - .012,):
        m.box(1.50, .050, .030, X0 + .80, Y0 + .02, z, 'metal', STEEL, .006); m.box(1.20, .050, .030, X1 - .63, Y0 + .02, z, 'metal', STEEL, .006); m.box(1.50, .050, .030, X0 + .80, Y1 - .02, z, 'metal', STEEL, .006); m.box(1.20, .050, .030, X1 - .63, Y1 - .02, z, 'metal', STEEL, .006)
    # swinging stripes all round: turquoise, coral, and a thin amber line
    def band(x):
        t = (x - X0) / L; return .88 + .13 * math.sin(t * 5.2 - .6) + .10 * _smooth((t - .55) / .45)
    for off, h, q in ((0, .135, '#2fc4b6'), (.155, .085, CORAL), (.258, .022, AMBER)):
        for y, flip in ((Y0 - .0015, False), (Y1 + .0015, True)):
            m.surf(lambda u, v, y=y, off=off, h=h: (X0 + .055 + (L - .11) * u, y, band(X0 + L * u) + off * (.75 + .25 * u) + h * v * (.6 + .4 * math.sin(u * math.pi))), 40, 1, 'satin', q, flip=flip)
        for x, flip in ((X0 - .0015, True), (X1 + .0015, False)):
            m.surf(lambda u, v, x=x, off=off, h=h: (x, Y0 + .055 + (Y1 - Y0 - .11) * u, band(x) + off * (.75 if x < 0 else 1) + h * v * .6), 2, 1, 'satin', q, flip=flip)
    # blank plate for the name of the station, front and back
    nx = (HX1 + .46 + X1 - .07) / 2; nw = X1 - .07 - (HX1 + .46)
    for x, y, a, ww, rz in ((nx, Y0 - .001, '-y', nw, 0), (.0, Y1 + .001, 'y', 2.60, 180)):
        with m.face(x, y, 1.84, a):
            m.prism(rounded(ww + .03, .83, .050, 5), .006, 0, 0, 0, 'metal', STEEL, .002, bottom=False); m.prism(rounded(ww, .80, .038, 5), .009, 0, 0, 0, 'satin', '#fbfbfd', .002, bottom=False)
        m.place('slot_name' if rz == 0 else 'slot_name_back', x, y + (-.010 if rz == 0 else .010), 1.84, rz)
    # opening: frame, counter on brackets, hatch lifted on gas struts with a row of bulbs
    for z in (HZ0 - .01, HZ1 - .02):
        m.box(HX1 - HX0 + .05, .060, .030, (HX0 + HX1) / 2, Y0 + .012, z, 'dark', GRAPH, .005)
    for x in (HX0, HX1):
        m.box(.030, .060, HZ1 - HZ0, x, Y0 + .012, HZ0, 'dark', GRAPH, .005)
    hx = (HX0 + HX1) / 2; hw = HX1 - HX0; m.box(hw + .10, .36, .036, hx, Y0 - .14, HZ0 - .006, 'walnut', '#ffffff', .008, 1); m.box(hw + .09, .010, .014, hx, Y0 - .310, HZ0 - .022, 'Glow', b=.002)
    for x in (HX0 + .2, hx, HX1 - .2):
        m.prism([(Y0, HZ0 - .24), (Y0, HZ0 - .01), (Y0 - .24, HZ0 - .01), (Y0 - .24, HZ0 - .03), (Y0 - .03, HZ0 - .24)], .022, x - .011, 0, 0, 'dark', GRAPH, .003, 'x', sharp=20)
    tilt = 20; K = .545
    with m.at(hx, Y0 - .004, HZ1 + .03, rx=-tilt):
        m.box(hw + .04, K, .034, 0, -K / 2, 0, 'plastic', w, .010, 1); m.box(hw - .06, K - .07, .004, 0, -K / 2, -.004, 'satin', '#2fc4b6', .001); m.box(hw + .05, .030, .046, 0, -K + .012, -.006, 'metal', STEEL, .006)
        for i in range(4):
            m.box(hw - .06, .012, .003, 0, -.10 - i * .11, -.006, 'satin', '#27a99d', 0)
        for i in range(11):
            x = -hw / 2 + .08 + i * (hw - .16) / 10; m.cyl(.011, .020, x, -K + .05, -.006, '-z', 'dark', BLACK, .002, 10); m.ball(.021, x, -K + .05, -.040, 'Glow', n=9)
        for i in range(6):
            m.cyl(.011, .10, -hw / 2 + .2 + i * (hw - .4) / 5 - .05, .0, .012, 'x', 'chrome', '#c6cbd6', .002, 10, bottom=True)
    t = math.radians(tilt)
    for x in (HX0 + .035, HX1 - .035):
        a = Vector((x, Y0 - .012, HZ0 + .42)); b = Vector((x, Y0 - .004 - math.cos(t) * K * .78, HZ1 + .02 + math.sin(t) * K * .78)); k = a.lerp(b, .58); m.bar(a, k, .012, 'dark', GRAPH, 10); m.bar(k, b, .0065, 'chrome', '#dfe2e8', 8)
    # inside: padded walls, shelf with records, screens, radio desk right behind the counter
    yi = Y1 - .045; 
    for i in range(9):
        for j in range(3):
            m.box(.405, .030, .405, -1.58 + i * .42, yi - .015, ZF + .62 + j * .42, 'fabric', ('#2f3b58', '#3a4a6c', '#3f7f86')[(i * 2 + j) % 3], .012, skip='y')
    m.box(L - .09, .020, .60, cx, yi - .010, ZF, 'walnut', '#ffffff', 0, skip='y'); m.box(L - .2, .030, .016, cx, yi - .05, ZT - .085, 'Glow', b=.002)
    for x, a in ((X0 + .041, 'x'), (X1 - .041, '-x')):
        m.quad(Y1 - Y0 - .1, ZT - ZF - .1, x, cy, (ZF + ZT) / 2, a, 'fabric', c='#2f3b58')
    m.quad(.48, ZT - HZ0, X0 + .28, Y0 + .0415, (HZ0 + ZT) / 2, 'y', 'fabric', c='#2f3b58'); m.quad(L - .1, Y1 - Y0 - .1, cx, cy, ZT - .060, '-z', 'matte', c='#e6e9ef'); m.box(1.70, .10, .030, hx, .30, ZT - .095, 'Glow', b=.006)
    zd = ZF + .80; yd = -.28; m.box(1.96, .50, .034, hx, yd, zd - .034, 'walnut', '#ffffff', .006)
    for x in (-.92, .92):
        m.box(.040, .44, .76, hx + x, yd, ZF, 'dark', GRAPH, .004)
    m.box(1.80, .020, .50, hx, Y0 + .07, ZF + .22, 'dark', '#2a2e3b', .002)
    with m.at(hx, yd + .03, zd, rz=180):
        m.prism([(-.19, 0), (-.19, .022), (.15, .070), (.19, .070), (.19, 0)], .74, -.37, 0, 0, 'dark', '#171a24', .003, 'x', sharp=20)
        for q in (-1, 1):
            m.prism([(-.195, 0), (-.195, .028), (.15, .078), (.195, .078), (.195, 0)], .012, .37 if q > 0 else -.382, 0, 0, 'metal', STEEL, .002, 'x', sharp=20)
        with m.at(0, -.02, .0462, rx=math.degrees(math.atan2(.048, .34))):
            p = Panel(m, c, 4, 4, .73, .33, 1380); m.quad(.73, .33, 0, 0, .0006, 'z', 'art', p.uv())
            with m.at(z=.0008):
                cols = (PINK, PINK, TEAL, TEAL, BLUE, AMBER, AMBER, VIOLET, GREEN, CORAL)
                for i in range(10):
                    x = -.33 + i * .052; p.print_rect(x, 0, .049, .32, '#262b38', .003); p.print_rect(x, .155, .049, .005, cols[i]); m.cyl(.0125, .003, x, .120, 0, 'z', 'Led', n=14, led=('teal', 'amber', 'blue')[i % 3]); p.knob(x, .120, .0098, .015, '#3a3f4f', None, i * 37 - 120, 12); p.knob(x, .082, .0075, .012, '#15171f', cols[i], 60 - i * 23, 10)
                    p.fader(x, -.015, .115, (.74, .2, .66, .8, .12, .5, .72, .3, .6, .7)[i], cols[i] if i % 2 else '#c9ced8', .016, '#ffffff'); p.button(x, -.100, .034, .016, '#3a3f50', 'green' if i in (0, 2, 3, 6, 9) else 'offred', .004); p.button(x, -.130, .034, .014, '#3a3f50', 'red' if i == 0 else None, .004)
                for i in range(3):
                    for j in range(5):
                        p.button(.215 + i * .048, .135 - j * .030, .040, .023, '#4a5064', ('teal', None, 'amber', 'blue', None, 'red', 'green', None)[(i * 3 + j * 2) % 8], .005)
                p.fader(.225, -.085, .10, .7, CORAL, .018, '#ffffff'); m.knob(.295, -.085, 0, 'z', .024, .022, STEEL, '#3a3f4f', 24, 40)
    for x, rz, q in ((-.63, 168, TEAL), (.63, 192, CORAL)):
        with m.at(hx + x, yd + .02, zd, rz=rz):
            _arm_mic(m, q)
    with m.at(hx + .0, yd - .14, zd, rz=180):
        _monitors(m, (region(0, 0, 1024, 576, 1024, 1152), region(0, 576, 1024, 576, 1024, 1152)), .36, .215, .20)
    cans(m, hx + .46, yd + .08, zd, 170, CORAL); m.mug(hx + .80, yd - .10, zd, '#f4f5fb', 40); m.mug(hx - .82, yd - .12, zd, '#3fb6a8', 140)
    with m.at(hx, .36, ZF, rz=6):
        tub(m, '#3fa79b')
    m.place('place_host', hx, .36, ZF, 0)
    # wall screen that shows to the outside, shelf with equipment beside it
    with m.at(hx + .46, yi - .07, 2.02):
        m.monitor(.92, .52, region(0, 576, 1024, 576, 1024, 1152), 0)
    m.box(.62, .20, .022, hx - .58, yi - .13, 1.80, 'walnut', '#ffffff', .003)
    for i in range(18):
        m.box(.010, .16, .175 - .006 * (i % 3), hx - .86 + i * .0128, yi - .12, 1.822, 'satin', (CORAL, '#f4f5fb', TEAL, '#2b3148', AMBER, BLUE, PINK, '#15171f')[(i * 3) % 8], .001)
    with m.at(hx - .44, yi - .13, 1.822):
        m.box(.20, .10, .125, 0, 0, 0, 'walnut', '#ffffff', .010, 1); m.box(.105, .004, .090, -.036, -.051, .018, 'fabric', '#e8dcc4', .002); m.cyl(.026, .006, .057, -.050, .078, '-y', 'chrome', '#d9b46a', .001, 16); m.cyl(.021, .002, .057, -.056, .078, '-y', 'Glow', b=0, n=14); m.cyl(.008, .012, .057, -.050, .030, '-y', 'chrome', '#d9b46a', .002, 10)
    def onair(x, y, z, k=1):
        with m.at(x, y, z, s=k):
            m.box(.34, .050, .13, 0, .020, -.065, 'satin', GRAPH, .012, 2)
            with m.face(0, -.005, 0, '-y'):
                m.prism(rounded(.305, .098, .016, 5), .010, 0, 0, 0, 'OnAir', b=.004); q = '#3a0a10'; m.prism(rounded(.024, .046, .0119, 6, 0, .012), .0015, 0, 0, .0102, 'satin', q, 0); m.ring(.022, .0024, 0, .008, .0102, 'z', 'satin', q, 18, 5, arc=180, start=180); m.box(.0048, .016, .0015, 0, -.021, .0102, 'satin', q, 0); m.box(.024, .0048, .0015, 0, -.031, .0102, 'satin', q, 0)
                for sg in (-1, 1):
                    for r in (.048, .075, .102):
                        m.ring(r, .0032, 0, 0, .0102, 'z', 'satin', q, 10, 5, arc=46, start=-23 if sg > 0 else 157)
    m.look.onair = '#ff3038'; m.look.onair_k = 1.25; onair(X0 + .255, Y0 - .030, 2.275, 1)
    # loudspeakers on brackets beside the hatch
    for x, rz in ((X0 + .255, -8), (HX1 + .225, 8)):
        m.box(.06, .10, .05, x, Y0 - .04, 1.82, 'dark', GRAPH, .004)
        with m.at(x, Y0 - .215, 1.55, rz=rz):
            m.box(.27, .24, .50, 0, 0, 0, 'dark', '#1b1e28', .018, 2); m.box(.245, .008, .47, 0, -.1205, .015, 'dark', '#2a2e3b', .008, 1)
            for z, r in ((.165, .100), (.375, .058)):
                m.lathe([(r, 0), (r, .008, 1), (r * .93, .011), (r * .86, .006), (r * .5, -.002 + .003), (r * .32, .001)], 0, -.1235, z, '-y', 'dark', '#101218', 22, sharp=50); m.lathe([(r * .33, .001), (r * .22, .008), (0, .012)], 0, -.1235, z, '-y', 'satin', '#3a4052', 18, sharp=70)
                for k in (.55, .92):
                    m.ring(r * k, .0016, 0, -.1235 - .0115, z, '-y', 'chrome', '#5b6170', 20, 3)
            m.led(.10, -.1245, .035, '-y', .005, 'teal'); m.box(.05, .003, .012, -.085, -.1245, .029, 'satin', TEAL, .001); m.tube([(-.05, 0, .50), (-.05, 0, .525), (.05, 0, .525), (.05, 0, .50)], .009, 'dark', GRAPH, 8)
    # end with the door: window, handle, folding steps, rear lights
    with m.face(X1, .32, 0, 'x'):
        m.box(.74, 1.86, .012, 0, ZF + .96, 0, 'plastic', '#f6f7fa', .006, 1, skip='-z'); m.box(.50, .62, .010, 0, 1.94, .010, 'dark', BLACK, .020, 1, skip='-z'); m.quad(.44, .56, 0, 1.94, .0204, 'z', 'satin', c='#2f4a5e'); m.quad(.44, .56, 0, 1.94, .0215, 'z', 'Glass'); m.box(.035, .16, .018, -.30, 1.42, .012, 'dark', GRAPH, .006, 1); m.tube([(-.30, 1.37, .03), (-.30, 1.37, .055), (-.30, 1.47, .055), (-.30, 1.47, .03)], .007, 'chrome', '#c6cbd6', 8)
        for z in (.78, 1.45, 2.15):
            m.box(.030, .09, .022, .372, z, .0, 'dark', GRAPH, .005)
    for k, z in enumerate((.16, .33)):
        m.box(.22 - k * .09 + .02, .52, .024, X1 + .125 - k * .045, .32, z, 'metal', '#8d94a4', .004); m.box(.19 - k * .09, .48, .003, X1 + .125 - k * .045, .32, z + .024, 'rubber', '#15171f', 0)
    for y in (.08, .56):
        m.bar((X1 + .20, y, .008), (X1 + .02, y, .44), .011, 'metal', '#8d94a4', 8)
    for y in (Y0 + .16, Y1 - .16):
        for i, q in enumerate(('red', 'amber', 'white')):
            m.box(.020, .095, .060, X1 + .006, y, .43 + i * .068, 'Led', b=.010, s=1, led=q)
    m.box(.010, .34, .10, X1 + .004, -.33, .44, 'satin', '#ffd24d', .004); m.led(X1 + .004, .32, 2.43, 'x', .016, 'red', n=12)
    for x in (-1.55, -.6, 1.6, 2.2):
        m.box(.050, .010, .022, x, Y0 - .004, .43, 'Led', b=.004, led='amber')
    # corner steadies, roof unit, skylight, rails
    for x in (X0 + .14, X1 - .14):
        for y in (Y0 + .14, Y1 - .14):
            m.cyl(.020, .33, x, y, .045, mat='chrome', c='#c6cbd6', n=10); m.cyl(.028, .18, x, y, .20, mat='galv', c='#aab0bc', n=12); m.cyl(.068, .020, x, y, .030, mat='galv', c='#aab0bc', n=12, bottom=True); m.box(.18, .18, .030, x, y, 0, 'walnut', '#ffffff', .003)
    m.box(.72, .62, .15, 1.55, .34, ZT + .012, 'plastic', '#e6e9ef', .036, 2); m.cyl(.20, .006, 1.55, .34, ZT + .160, mat='dark', c='#0c0d12', n=32); m.fan(.18, 1.55, .34, ZT + .160, 'z', 7, guard_c='#8d94a4'); m.vents(.44, .06, 1.55, .03, ZT + .080, 12, '-y', vertical=True, rib='#c3c8d2')
    m.box(.66, .50, .030, .02, .40, ZT + .014, 'metal', '#8d94a4', .008, 1); m.ball(.30, .02, .40, ZT + .030, 'Glass', n=24, sq=(1, .76, .32), part=(.5, 1))
    # dark solar panel
    m.box(.86, .62, .022, -1.12, .40, ZT + .030, 'metal', STEEL, .003); m.box(.83, .59, .002, -1.12, .40, ZT + .052, 'glossdark', '#142448', 0)
    for i in range(1, 6):
        m.quad(.004, .59, -1.12 - .415 + i * .1383, .40, ZT + .0545, 'z', 'chrome', c='#8d94a4')
    for j in range(1, 4):
        m.quad(.83, .004, -1.12, .40 - .295 + j * .1475, ZT + .0546, 'z', 'chrome', c='#8d94a4')
    # telescopic mast at the hitch end: three tubes, collars, a dipole on top, winding cable
    mx, my = X0 - .085, .92
    for z in (.62, 1.55, 2.30):
        m.box(.10, .11, .045, X0 - .030, my, z, 'galv', '#aab0bc', .004); m.ring(.050, .010, mx, my, z + .022, mat='galv', c='#aab0bc', n=20, m=6)
    m.cyl(.055, .05, mx, my, .40, mat='dark', c=GRAPH, n=20); m.box(.24, .16, .03, X0 + .02, my, .385, 'galv', '#aab0bc', .003)
    for r, a, b in ((.044, .44, 2.42), (.034, 2.42, 2.66), (.025, 2.66, 2.86)):
        m.cyl(r, b - a, mx, my, a, mat='metal', c=STEEL, n=18); m.cyl(r + .009, .035, mx, my, b - .035, mat='dark', c=GRAPH, n=18, b=.004)
    m.ring(.046, .003, mx, my, 2.20, mat='satin', c=CORAL, n=18, m=5)
    m.box(.040, .30, .030, mx, my - .05, 2.855, 'galv', '#aab0bc', .003); m.box(.055, .060, .055, mx, my - .20, 2.842, 'plastic', '#e6e8ee', .010, 1)
    for s_ in (-1, 1):
        m.cyl(.011, .21, mx, my - .20, 2.870 + s_ * .026, 'z' if s_ > 0 else '-z', 'metal', '#dfe2e8', .002, 12); m.cyl(.0135, .022, mx, my - .20, 2.870 + s_ * .225, 'z' if s_ > 0 else '-z', 'satin', CORAL, .005, 12)
        m.cyl(.009, .25, mx, my + .09, 2.870 + s_ * .005, 'z' if s_ > 0 else '-z', 'metal', '#dfe2e8', .002, 10)
    m.cyl(.014, .05, mx, my, 2.88, mat='dark', c=GRAPH, n=12); m.ball(.018, mx, my, 2.945, 'Led', n=10, led='red'); P = [(mx, my - .17, 2.842), (mx, my - .10, 2.80)]
    for i in range(6 * 7 + 1):
        t = i / 7 * 2 * math.pi; r = .052; P.append((mx + math.cos(t) * r, my + math.sin(t) * r, 2.78 - i / 42 * .34))
    m.tube(P + [(X0 - .02, my - .05, 2.40), (X0 - .012, my - .07, 2.28), (X0 + .002, my - .07, 2.25)], .0055, 'rubber', '#15171f', 5, caps=False)
    # power cable on a reel below the drawbar
    m.cable([(-2.06, -.02, .48), (-2.08, -.10, .40), (-2.15, -.16, .08), (-2.22, -.22, .012), (-2.32, -.30, .013)], .010, '#e0862a', 6, 3); m.coil(-2.30, -.46, .002, .13, .010, 4, '#e0862a')
    m.look.screen = tex.save('mobilestudio_screen', s.a, 82); m.look.art = tex.save('mobilestudio', c.a, 92)
