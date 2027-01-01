"""Offices, canteen and reception: desks, seats, kitchen, cupboards, lamp and plant."""
import math
import tex
from mathutils import Vector
from kit import rounded, region
from studio import playout, _eq, _clock, TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET

BLACK = '#14161e'; STEEL = '#c3c8d2'; OFFWHITE = '#e6e4dd'


def keyboard(m, x, y, z, rz=0, c='#dfe2e8', k='#f4f5fb'):
    with m.at(x, y, z, rz=rz):
        m.box(.43, .135, .012, 0, 0, 0, 'plastic', c, .004)
        with m.at(0, 0, .012):
            for r in range(5):
                w = [14, 14, 13, 12, 0][r]
                for i in range(w):
                    m.box(.0155, .0165, .005, -.198 + (i + [0, .25, .6, 1.0][r if r < 4 else 0]) * .0192, .046 - r * .0215, 0, 'plastic', k if (r * 3 + i) % 11 else '#9fb4d8', .0012, skip='-z')
            for a, w in ((-.185, .03), (-.145, .03), (-.055, .12), (.035, .03), (.075, .03)):
                m.box(w, .0165, .005, a, -.040, 0, 'plastic', '#c3c8d2' if w < .1 else k, .0012, skip='-z')
            for i in range(3):
                for r in range(4):
                    m.box(.0155, .0165, .005, .112 + i * .0192 + .030, .046 - r * .0215, 0, 'plastic', k, .0012, skip='-z')


def mouse(m, x, y, z, rz=0, c='#f4f5fb'):
    with m.at(x, y, z, rz=rz):
        m.ball(.030, 0, 0, .004, 'plastic', c, 18, 10, (1, 1.75, .95), part=(.45, 1)); m.box(.004, .016, .006, 0, .028, .024, 'dark', BLACK, .0015)


def leafy(m, x, y, z, s=1.0, n=14, c=('#3c8a4c', '#4f9f55', '#2f7542'), seed=0, cut=True, tall=.62):
    """Stems with big bent leaves, seen well from above."""
    import random
    r = random.Random(seed)
    with m.at(x, y, z, s=s):
        for i in range(n):
            a = i * 2.39996 + r.uniform(-.2, .2); k = i / max(1, n - 1); reach = .30 - .17 * k + r.uniform(-.02, .03); h = tall * (.38 + .62 * k) * r.uniform(.92, 1.06); L = (.34 - .07 * k) * r.uniform(.85, 1.1); W = L * .40
            A = Vector((math.cos(a), math.sin(a), 0)); tip = A * reach + Vector((0, 0, h)); m.tube([(A.x * .02, A.y * .02, 0), tuple(A * reach * .35 + Vector((0, 0, h * .62))), tuple(tip)], [.0075, .0055, .004], 'satin', '#4b8a46', 6, 4, caps=False)
            S = Vector((-A.y, A.x, 0)); tilt = r.uniform(-.25, .25); pitch = .55 - .35 * k

            def f(u, v, tip=tip, A=A, S=S, L=L, W=W, tilt=tilt, pitch=pitch):
                t = (v - .5) * 2; w = W * (math.sin(math.pi * min(1, .06 + u * .94) ** .72) ** .75 if u < .999 else 0) * (1 if abs(t) < .5 or not cut else 1 - .42 * max(0, math.sin(u * 22 + .6)) ** 2)
                d = L * u * (1 - .10 * u); drop = L * (pitch * u - 1.05 * u * u); q = tip + A * d + S * t * w + Vector((0, 0, drop + abs(t) ** 1.5 * w * .30 + t * w * tilt))
                return tuple(q)
            m.surf(f, 14 if cut else 8, 4, 'leaf', c[i % 3])


def pot(m, x, y, z, r, h, c='#e8e2d6', mat='gloss', soil=True, n=36):
    with m.at(x, y, z):
        m.lathe([(0, 0), (r * .70, 0), (r * .76, h * .03), (r * .97, h * .90, 1), (r * 1.0, h * .93), (r * 1.0, h * .99, 1), (r * .97, h), (r * .90, h), (r * .88, h * .84)], mat=mat, c=c, n=n, sharp=36); m.lathe([(r * .89, h * .86), (r * .5, h * .89), (0, h * .90)], mat='soil', c='#4a3525', n=18, sharp=60)


def make_plant(m):
    pot(m, 0, 0, .012, .185, .34, '#dcd6ca', 'stone'); m.lathe([(0, 0), (.165, 0), (.185, .006), (.190, .022, 1), (.186, .024), (.180, .014), (0, .012)], mat='satin', c='#b5683c', n=36, sharp=36)
    for i in range(9):
        a = i * 2.4; m.ball(.016, math.cos(a) * .10, math.sin(a) * .10, .318, 'stone', ('#c9c2b4', '#a8a296', '#e0dace')[i % 3], 8, 5, (1, .8, .6))
    leafy(m, -.035, 0, .305, .88, 17, seed=3, tall=.92); m.bar((.02, .03, .30), (.03, .04, .98), .009, 'birch', '#a88a5c', 8)


def make_lamp(m):
    for i in range(3):
        a = math.radians(90 + i * 120); C, S = math.cos(a), math.sin(a); m.tube([(C * .035, S * .035, 1.20), (C * .255, S * .255, .016)], [.0125, .0155], 'oak', '#ffffff', 14); m.cyl(.0165, .014, C * .2565, S * .2565, .0, mat='rubber', c='#101218', n=14, bottom=True); m.bar((0, 0, .62), (C * .145, S * .145, .62), .004, 'chrome', '#d9b46a', 8)
    m.cyl(.016, .03, z=.605, mat='chrome', c='#d9b46a', n=18); m.cyl(.052, .030, z=1.185, mat='dark', c='#22252f', n=28, b=.006); m.cyl(.010, .15, z=1.21, mat='chrome', c='#d9b46a', n=14); m.cyl(.021, .05, z=1.30, mat='dark', c='#22252f', n=18); m.ball(.036, z=1.395, mat='Glow', n=18, sq=(1, 1, 1.2))
    # pleated shade
    n = 72
    def shade(r0, r1, z0, z1, inside):
        def f(u, v):
            t = u * 2 * math.pi; r = (r0 + (r1 - r0) * v) + .0045 * math.sin(t * n / 2) - (.011 if inside else 0); return (math.cos(t) * r, math.sin(t) * r, z0 + (z1 - z0) * v)
        return f
    m.surf(shade(.225, .150, 1.27, 1.56, False), n * 3, 1, 'Glow'); m.surf(shade(.225, .150, 1.27, 1.56, True), 60, 1, 'paper', '#fff3dc', flip=True)
    m.look.glow = '#ffd9a0'; m.look.glow_k = .85
    for r, z in ((.227, 1.268), (.152, 1.562)):
        m.ring(r, .0055, z=z, mat='satin', c='#b5683c', n=60, m=6)
    for i in range(3):
        a = math.radians(i * 120); m.bar((0, 0, 1.545), (math.cos(a) * .150, math.sin(a) * .150, 1.555), .0026, 'chrome', '#d9b46a', 6)
    m.cyl(.007, .10, z=1.46, mat='chrome', c='#d9b46a', n=10); m.ball(.011, z=1.572, mat='chrome', c='#d9b46a', n=12)
    m.cable([(.03, -.01, 1.29), (.032, -.012, 1.22), (.033, -.014, 1.10)], .0016, '#d9b46a', mat='chrome'); m.ball(.009, .033, -.014, 1.09, 'satin', CORAL, 10)
    m.cable([(0, 0, 1.19), (.005, .01, .9), (.0, .0, .63), (.02, .02, .3), (.032, .032, .09), (.060, .055, .012), (.14, .12, .005), (.22, .30, .005), (.20, .40, .005)], .0035, '#b8322e', 7); m.box(.030, .055, .018, .13, .11, 0, 'satin', BLACK, .006, 1, rot=(0, 0, -30))


def make_desk(m):
    T = .74; yb = .50; s = tex.Canvas(1024, 576, '#eef1f7')
    s.rect(0, 0, 1024, 52, '#26304c'); s.circ(28, 26, 12, TEAL); s.label(54, 18, 190, 15, '#ffffff', .9, 1); s.rect(0, 52, 210, 524, '#dbe1ee')
    for i in range(8):
        s.rect(14, 70 + i * 48, 182, 36, TEAL if i == 1 else '#eef1f7', 8); s.circ(36, 88 + i * 48, 9, (CORAL, '#0a1220', AMBER, BLUE, PINK, GREEN, VIOLET, BLUE)[i]); s.label(56, 82 + i * 48, 90 + i * 17 % 50, 11, '#3a4468', .9, i)
    s.rect(230, 70, 500, 486, '#ffffff', 10); s.label(254, 94, 320, 24, '#26304c', .95, 30)
    for i in range(14):
        s.label(254, 142 + i * 28, 330 + (i * 67) % 120, 11, '#8f97b5', .8, i + 40)
    s.rect(750, 70, 256, 200, '#ffffff', 10)
    for i in range(7):
        s.rect(772 + i * 32, 250 - 30 - (i * 47 % 110), 22, 30 + (i * 47 % 110), (TEAL, BLUE, PINK, AMBER, TEAL, VIOLET, CORAL)[i], 4)
    s.rect(750, 288, 256, 268, '#ffffff', 10); s.ring(878, 404, 66, 30, TEAL, a0=0, a1=210); s.ring(878, 404, 66, 30, PINK, a0=210, a1=300); s.ring(878, 404, 66, 30, AMBER, a0=300, a1=360); s.label(800, 512, 156, 12, '#8f97b5', .9, 9)
    # top with a soft front edge, splayed steel legs
    m.prism(rounded(1.80, .82, .035, 6, 0, yb), .032, 0, 0, T - .032, 'oak', '#ffffff', .004, b2=.014)
    for x in (-.80, .80):
        m.tube([(x * 1.03, yb - .36, .012), (x, yb - .30, T - .045), (x, yb + .30, T - .045), (x * 1.03, yb + .36, .012)], .017, 'dark', '#22252f', 12, 0)
        for y in (-.36, .36):
            m.cyl(.021, .014, x * 1.03, yb + y, 0, mat='rubber', c='#0c0d12', n=14, bottom=True)
    m.box(1.60, .04, .030, 0, yb + .22, T - .064, 'dark', '#22252f', .004); m.box(1.60, .04, .030, 0, yb - .22, T - .064, 'dark', '#22252f', .004)
    # drawers on wheels, computer, cable tray
    with m.at(.58, yb + .0, 0):
        m.box(.40, .54, .52, 0, 0, .045, 'plastic', OFFWHITE, .010, 1)
        for i, (z, h) in enumerate(((.060, .255), (.325, .110), (.442, .110))):
            m.box(.372, .014, h, 0, -.274, z, 'plastic', ('#3fb6a8', OFFWHITE, OFFWHITE)[i], .006, 1); m.box(.10, .016, .012, 0, -.285, z + h - .030, 'metal', STEEL, .004, 1)
        for x in (-.15, .15):
            for y in (-.2, .2):
                m.cyl(.022, .018, x - .009, y, .023, 'x', 'rubber', '#101218', .004, 14, bottom=True)
    with m.at(-.62, yb + .06, 0):
        m.box(.18, .40, .38, 0, 0, .03, 'dark', '#1b1e28', .008, 1); m.vents(.13, .22, 0, -.20, .18, 13); m.led(.0, -.2005, .345, '-y', .006, 'white'); m.box(.05, .004, .006, 0, -.2005, .315, 'dark', '#05060a', 0); m.box(.20, .36, .03, 0, 0, 0, 'dark', '#2a2e3b', .004)
    m.box(1.0, .10, .008, -.05, yb + .28, T - .13, 'metal', '#8d94a4', .002)
    for i, c in enumerate(('#15171f', '#2f6fc4', '#15171f')):
        m.cable([(-.62 + i * .03, yb + .26, .25 + i * .05), (-.55, yb + .31, .45), (-.45, yb + .28 + i * .015, T - .118), (.1, yb + .28 + i * .015, T - .118), (.3, yb + .32, T - .15), (.32, yb + .36, .3), (.30 + i * .03, yb + .36, .012)], .004, c)
    z = T
    with m.at(.02, yb + .17, 0):
        m.lathe([(0, 0), (.115, 0), (.120, .004, 1), (.118, .008), (.025, .012)], 0, .02, z, mat='metal', c=STEEL, n=36); m.box(.045, .018, .24, 0, .035, z + .006, 'metal', STEEL, .004)
        with m.at(0, 0, z + .315):
            m.monitor(.62, .362, (0, 0, 1, 1), 5, '#c3c8d2')
        for i in range(3):
            m.note(-.335 + .0 * i, -.004, z + .25 + i * .0 + .07 * i, '-y', ('#ffe27a', '#ff9fc9', '#9fe6de')[i], .055, 5 - i * 6)
    m.box(.80, .32, .003, .02, yb - .19, z, 'fabric', '#3a4256', .001); keyboard(m, -.06, yb - .17, z + .003, 2); mouse(m, .27, yb - .18, z + .003, -8); m.cable([(.27, yb - .13, z + .012), (.28, yb - .04, z + .004), (.20, yb + .10, z + .004), (.05, yb + .21, z + .004)], .0018)
    # lamp, trays, mug, plant, phone, pens
    with m.at(-.74, yb + .24, z):
        m.lathe([(0, 0), (.070, 0), (.073, .005, 1), (.070, .016), (.015, .020)], mat='satin', c='#ffb057', n=30); m.tube([(0, 0, .02), (-.02, .04, .24)], .005, 'chrome', STEEL, 8); m.tube([(-.02, .04, .24), (.13, -.09, .40)], .005, 'chrome', STEEL, 8); m.ball(.012, -.02, .04, .24, 'dark', BLACK, 12)
        with m.at(.145, -.105, .385, rx=18, ry=-24):
            m.lathe([(.068, -.06), (.055, -.015), (.026, .014), (.012, .026), (0, .028)], mat='satin', c='#ffb057', n=28, sharp=60); m.lathe([(0, .008), (.024, .008), (.052, -.018), (.065, -.059)], mat='paper', c='#fff6e0', n=28, sharp=60); m.ball(.022, 0, 0, -.028, 'Glow', n=14)
    m.look.glow = '#ffe0aa'
    with m.at(.68, yb + .20, z, rz=-4):
        for k in range(3):
            m.box(.255, .33, .004, 0, 0, .006 + k * .062, 'dark', '#2a2e3b', .001)
            for x in (-.126, .126):
                m.box(.004, .33, .030, x, 0, .006 + k * .062, 'dark', '#2a2e3b', .001)
            for x in (-.12, .12):
                for y in (-.15, .15):
                    m.cyl(.004, .062, x, y, .006 + k * .062, mat='chrome', c=STEEL, n=8) if k < 2 else None
            m.box(.21, .297, .006 + .008 * (k % 2), 0, 0, .010 + k * .062, 'paper', '#fbfaf5', .0005); m.quad(.12, .010, -.02, -.1, .0175 + .008 * (k % 2) + k * .062, 'z', 'paper', c='#8f97b5')
    m.mug(-.50, yb - .06, z, '#ff8f6b', 210); m.paper(.21, .297, -.58, yb - .22, z, 9, seed=8); m.tube([(-.56, yb - .28, z + .006), (-.48, yb - .17, z + .006)], .0042, 'satin', BLUE, 8)
    m.lathe([(0, 0), (.036, 0), (.038, .004), (.038, .098, 1), (.035, .100), (.034, .010)], .47, yb + .30, z, mat='satin', c='#2b3a66', n=22)
    for i, c in enumerate((CORAL, TEAL, '#ffc53d', BLACK, '#e8eaf0')):
        a = i * 1.3; m.tube([(.47 + math.cos(a) * .012, yb + .30 + math.sin(a) * .012, z + .01), (.47 + math.cos(a) * .034, yb + .30 + math.sin(a) * .034, z + .155)], .0038, 'satin', c, 6)
    from desks import succulent
    succulent(m, .78, yb - .18, z, .95)
    with m.at(.02, -.24, 0, rz=176):
        m.chair('#3fa79b')
    m.place('place_seat', .02, -.24, 0, 180); m.look.screen = tex.save('desk_screen', s.a, 92)


def make_counter(m):
    # front with a curve: slats, stone ledge, light under it; the inside has a lower desk
    s = tex.Canvas(1024, 576, '#eef1f7'); s.rect(0, 0, 1024, 56, '#1d4a52'); s.label(24, 20, 200, 16, '#ffffff', .9, 3)
    for i in range(7):
        for j in range(5):
            s.rect(24 + i * 104, 84 + j * 94, 96, 86, '#ffffff' if (i * 3 + j * 2) % 5 else (TEAL, PINK, AMBER, BLUE)[(i + j) % 4], 8); s.label(34 + i * 104, 96 + j * 94, 50, 9, '#56618a', .8, i + j * 7)
    s.rect(764, 84, 236, 462, '#ffffff', 10)
    for i in range(8):
        s.circ(794, 116 + i * 54, 15, (PINK, TEAL, AMBER, BLUE, VIOLET, GREEN, CORAL, TEAL)[i]); s.label(822, 110 + i * 54, 100 + i * 23 % 50, 12, '#56618a', .9, i + 20)
    def arc(r, n=28, a=39):
        return [(math.sin(math.radians(-a + 2 * a * i / n)) * r, 1.02 - math.cos(math.radians(-a + 2 * a * i / n)) * r) for i in range(n + 1)]
    p0 = [(x, y, 0) for x, y in arc(1.50)]
    m.sweep([(-.05, .07), (0, .07), (0, 1.03), (-.05, 1.03)], p0, 'dark', '#1f2b36'); m.sweep([(-.07, 0), (-.03, 0), (-.03, .07), (-.07, .07)], p0, 'metal', '#8d94a4')
    n = 74
    for i in range(n):
        a = math.radians(-38.6 + 77.2 * i / (n - 1)); r = 1.512; m.box(.016, .024, .90, math.sin(a) * r, 1.02 - math.cos(a) * r, .085, 'oak', '#ffffff', .003, skip='y', rot=(0, 0, math.degrees(a)))
    for z in (.45,):
        m.sweep([(.018, z), (.030, z), (.030, z + .012), (.018, z + .012)], p0, 'chrome', '#d9b46a')
    m.sweep([(-.02, 1.012), (.016, 1.012), (.016, 1.026), (-.02, 1.026)], p0, 'Glow'); m.sweep([(-.20, 1.03), (.030, 1.03), (.036, 1.036), (.036, 1.064), (.030, 1.070), (-.20, 1.070)], p0, 'stone', '#f4f1ea', sharp=20)
    # inner desk
    i0 = arc(1.44); i1 = arc(.98, 28, 36)[::-1]; T = .76; m.prism(i0 + i1, .030, 0, 0, T - .030, 'oak', '#ffffff', .004)
    for s_ in (-1, 1):
        x = s_ * .74; m.box(.26, .42, T - .085, x * .96, .18, .05, 'plastic', OFFWHITE, .008, 1, rot=(0, 0, s_ * 24))
        with m.at(x * .96, .18, 0, rz=s_ * 24):
            m.box(.25, .40, .05, 0, 0, 0, 'dark', BLACK, .003)
            for k in range(3):
                m.box(.235, .012, .195, 0, .214, .075 + k * .202, 'plastic', '#f4f2ec', .004, 1); m.box(.08, .014, .010, 0, .224, .235 + k * .202, 'metal', STEEL, .003)
    z = T; y = -.12
    with m.at(.20, -.20, 0, rz=186):
        m.box(.18, .14, .008, 0, 0, z, 'metal', STEEL, .003); m.box(.04, .016, .16, 0, .025, z, 'metal', STEEL, .003)
        with m.at(0, 0, z + .225):
            m.monitor(.50, .295, (0, 0, 1, 1), 6, '#c3c8d2')
    keyboard(m, .17, .0, z, 184); mouse(m, -.11, .01, z, 180); m.paper(.21, .297, -.34, .02, z, 168, seed=2); m.tube([(-.38, .0, z + .006), (-.30, .10, z + .006)], .004, 'satin', CORAL, 8); m.mug(.56, .02, z, '#3fb6a8', 30)
    with m.at(-.60, .0, z, rz=205):
        m.prism([(-.10, 0), (-.10, .018), (.08, .055), (.08, 0)], .17, -.085, 0, 0, 'dark', '#22252f', .004, 'x', sharp=20)
        with m.at(0, -.01, .0355, rx=11.6):
            m.quad(.07, .035, .035, .058, .0015, 'z', 'Screen', region(24, 84, 300, 180, 1024, 576))
            for i in range(3):
                for j in range(4):
                    m.box(.014, .011, .004, .010 + i * .020, .022 - j * .018, .0005, 'plastic', '#e8eaf0', .0015, skip='-z')
        m.tube([(-.052, -.095, .038), (-.052, -.06, .058), (-.052, .03, .078), (-.052, .065, .072)], [.014, .011, .011, .014], 'dark', BLACK, 12, 4, flat=1.3)
    # on the ledge: lamp, bell, flyers, flowers
    def ledge(a, r=1.41):
        t = math.radians(a); return math.sin(t) * r, 1.02 - math.cos(t) * r
    L = 1.070; x, y = ledge(-30)
    with m.at(x, y, L):
        m.lathe([(0, 0), (.060, 0), (.063, .005, 1), (.060, .012), (.012, .018)], mat='chrome', c='#d9b46a', n=30); m.cyl(.0075, .20, z=.012, mat='chrome', c='#d9b46a', n=12); m.lathe([(.098, .165), (.094, .20), (.072, .245), (.040, .268), (0, .274)], mat='satin', c='#1f5f68', n=34, sharp=60); m.lathe([(0, .262), (.038, .256), (.069, .234), (.095, .166)], mat='paper', c='#fff6e0', n=34, sharp=60); m.ball(.030, z=.205, mat='Glow', n=16)
    x, y = ledge(-12); m.lathe([(0, 0), (.040, 0), (.040, .006), (.034, .010), (.036, .014), (.033, .032), (.020, .044), (.005, .048), (.005, .056, 1), (0, .058)], x, y, L, mat='chrome', c='#e0c07a', n=28, sharp=50)
    x, y = ledge(12)
    with m.at(x, y, L, rz=12):
        for k in range(3):
            m.box(.105, .006, .15 - k * .02, 0, .034 - k * .026, .008, 'Glass', b=0); m.box(.098, .010, .17 - k * .02, 0, .042 - k * .026, .006, 'paper', (PINK, TEAL, AMBER)[k], .0005); m.quad(.07, .012, 0, .0365 - k * .026, .145 - k * .02, '-y', 'paper', c='#ffffff')
        m.box(.112, .095, .006, 0, .012, 0, 'glossdark', '#22252f', .001)
    x, y = ledge(30); m.lathe([(0, 0), (.030, 0), (.044, .03), (.048, .07), (.034, .12), (.026, .14), (.032, .155, 1), (.029, .156), (.022, .138)], x, y, L, mat='gloss', c='#eceef4', n=28, sharp=50)
    for i in range(11):
        a = i * 2.4; r = .035 + .065 * ((i * 5) % 7) / 7; h = .25 + .10 * ((i * 3) % 5) / 5; p = (x + math.cos(a) * r, y + math.sin(a) * r, L + h); m.tube([(x, y, L + .12), (x + math.cos(a) * r * .4, y + math.sin(a) * r * .4, L + h * .7), p], .0022, 'satin', '#4b8a46', 5, 3, caps=False)
        for q in range(6):
            b = q * math.pi / 3; m.ball(.011, p[0] + math.cos(b) * .013, p[1] + math.sin(b) * .013, p[2] + .002, 'satin', (PINK, '#ffd24d', '#ffffff', CORAL)[i % 4], 7, 4, (1, 1, .55))
        m.ball(.009, *p, 'satin', '#ffc53d', 8, 4)
    for i in range(6):
        a = i * 1.05 + .4
        m.surf(lambda u, v, a=a: (x + math.cos(a) * (.02 + .11 * u) - math.sin(a) * (v - .5) * .04 * math.sin(math.pi * min(.999, u + .05)), y + math.sin(a) * (.02 + .11 * u) + math.cos(a) * (v - .5) * .04 * math.sin(math.pi * min(.999, u + .05)), L + .14 + .11 * u - .09 * u * u), 5, 2, 'leaf', '#4f9f55')
    m.look.glow = '#ffdca8'; m.look.screen = tex.save('counter_screen', s.a, 92)
    with m.at(0, .58, 0, rz=8):
        m.chair('#e0913c', arms=False)
    m.place('place_seat', 0, .58, 0, 0)


def _leg(m, x, y, h, c='#ffffff', mat='oak', r=.021, lean=.02):
    sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1); m.tube([(x, y, h), (x + sx * lean, y + sy * lean, .008)], [r, r * .62], mat, c, 14); m.cyl(r * .66, .010, x + sx * lean, y + sy * lean, 0, mat='rubber', c='#101218', n=12, bottom=True)


def _piping(m, w, d, x, y, z, c, r=.0055, rr=.05, rx=0):
    with m.at(x, y, z, rx=rx):
        P = [(a, b, 0) for a, b in rounded(w, d, rr, 5)]; m.tube(P + P[:2], r, 'fabric', c, 6, caps=False)


def make_sofa(m):
    c, d = '#2f8d84', '#257269'
    for x in (-.82, .82):
        for y in (-.34, .34):
            _leg(m, x, y, .15)
    m.box(1.84, .84, .17, 0, 0, .125, 'fabric', d, .045, 3); m.box(1.84, .24, .58, 0, .30, .22, 'fabric', c, .085, 4, puff=.012, div=6, rot=(-6, 0, 0))
    for s in (-1, 1):
        m.box(.21, .84, .42, s * .825, -.017, .17, 'fabric', c, .085, 4, puff=.012, div=5); m.tube([(s * .825 + q[0], -.436, .375 + q[1]) for q in rounded(.155, .375, .075, 6)] + [(s * .825 + .0775, -.436, .375 + .1125)], .0045, 'fabric', d, 6, caps=False)
    for s in (-1, 1):
        m.box(.715, .66, .165, s * .360, -.085, .285, 'fabric', c, .050, 4, puff=.022, div=8); _piping(m, .705, .65, s * .360, -.085, .418, d, rr=.055); _piping(m, .705, .65, s * .360, -.085, .318, d, rr=.055); m.box(.70, .19, .42, s * .358, .185, .440, 'fabric', c, .070, 4, puff=.030, div=8, rot=(-14, 0, 0))
        for q in (-.14, .14):
            m.cyl(.014, .006, s * .358 + q, .076, .665, (0, -1, .24), 'fabric', d, .002, 12)
    m.pillow(.42, .42, .15, -.56, .045, .665, (68, 0, 14), c='#ffb057'); m.pillow(.38, .38, .14, .58, .03, .645, (66, 0, -18), c='#f2e7d5'); m.pillow(.30, .30, .12, .36, -.055, .60, (62, 0, 8), c='#c9527a')
    # blanket over the arm rest: drapes down on both sides, with fringe
    def bl(u, v):
        t = (u - .5) * 2; a = abs(t); w = .125
        if a < .42:
            x, z = t / .42 * w * .8, .606 - .018 * (a / .42) ** 2
        else:
            q = (a - .42) / .58; x, z = math.copysign(w * (.8 + .22 * min(1, q * 5)), t), .588 - q * (.33 if t > 0 else .12)
        return (.825 + x + .004 * math.sin(v * 26) * a, -.30 + v * .34 + .006 * math.sin(u * 15), z + .005 * math.sin(v * 21 + u * 5))
    m.surf(bl, 26, 16, 'fabric', '#e8dcc4', (3, 2.4))
    for i in range(18):
        y = -.295 + i * .0193; m.tube([(.955, y, .262), (.957, y + .002, .225)], .0026, 'fabric', '#d8c8a8', 4, caps=False)
    for i in range(1, 4):
        v = i / 4; P = [bl(u / 24, v) for u in range(25)]; m.tube([(p[0] + (.0015 if p[0] > .825 else -.0015), p[1], p[2] + .0015) for p in P], .0035, 'fabric', '#c96a4a', 4, caps=False)
    m.place('place_seat1', -.36, -.10, 0); m.place('place_seat2', .36, -.10, 0)


def shell_chair(m, c, seat=.455):
    """Canteen chair: one bent shell on four oak legs, looking along -Y."""
    def f(u, v, off=0):
        a = (u - .5) * 2; t = v
        if t < .5:
            q = t / .5; y, z = -.20 + .36 * q, seat - .018 * math.sin(q * math.pi) + .012 * (1 - q) ** 3 * -1
        else:
            q = (t - .5) / .5; s = math.sin(min(1, q * 2.4) * math.pi / 2); y, z = .16 + .060 * s + .055 * q, seat + .40 * q ** 1.15 + .004
        w = .215 + .012 * math.sin(t * math.pi) - .03 * max(0, .12 - t) / .12; w *= 1 - .16 * max(0, (t - .6) / .4) ** 2
        curl = .030 * abs(a) ** 3; top = max(0, (t - .55) / .45) ** 1.5; front = max(0, 1 - t / .2) ** 2; return (a * w, y - (curl * 1.6 if t > .55 else 0) + off * (1 if t > .55 else .0) + .035 * a ** 4 * front, z + (curl if t <= .55 else curl * .4) - off * (1 if t <= .55 else 0) - .11 * (1 - math.sqrt(1 - .97 * a * a)) * top - .018 * front)
    m.surf(lambda u, v: f(u, v), 14, 26, 'satin', c); m.surf(lambda u, v: f(u, v, .009), 14, 26, 'satin', c, flip=True)
    for x in (-.15, .15):
        for y in (-.13, .13):
            _leg(m, x, y, seat - .027, r=.017, lean=.045)
    for y in (-.13, .13):
        m.bar((-.155, y, seat - .035), (.155, y, seat - .035), .008, 'dark', '#22252f', 8)
    m.bar((0, -.13, seat - .035), (0, .13, seat - .035), .008, 'dark', '#22252f', 8)


def make_table(m):
    T = .745; m.prism(rounded(1.50, .84, .12, 9), .030, 0, 0, T - .030, 'oak', '#ffffff', .005, b2=.016); m.box(1.20, .56, .055, 0, 0, T - .084, 'oak', '#e8dcc8', .004)
    for x in (-.60, .60):
        for y in (-.28, .28):
            _leg(m, x, y, T - .03, r=.028, lean=.055)
    for i, (x, y, rz, c) in enumerate(((-.36, -.66, 184, '#e0913c'), (.38, -.68, 176, '#3c8fc0'), (-.38, .67, 3, '#3c8fc0'), (.36, .65, -5, '#e5e2da'))):
        with m.at(x, y, 0, rz=rz):
            shell_chair(m, c)
        m.place('place_seat%d' % (i + 1), x, y, 0, 180 if y < 0 else 0)
    z = T; m.mug(-.42, -.20, z, '#f4f5fb', 40); m.mug(.30, .22, z, '#ffb057', 200); m.mug(.52, -.16, z, '#3fb6a8', 130)
    m.lathe([(0, .002), (.05, 0), (.06, .004), (.11, .034), (.135, .066, 1), (.131, .068), (.105, .038), (.055, .010), (0, .008)], .0, .02, z, mat='gloss', c='#2b5f7a', n=36, sharp=50)
    for i, (x, y, h, r, c) in enumerate(((-.045, .03, .050, .037, '#d8402f'), (.040, .055, .050, .036, '#8fb83a'), (.03, -.03, .050, .037, '#e88a2a'), (-.035, -.045, .050, .034, '#d8402f'), (0, .01, .088, .035, '#e88a2a'))):
        m.ball(r, x, y + .02, z + h, 'satin', c, 16, 9, (1, 1, .92)); m.cyl(.0015, .012, x, y + .02, z + h + r * .86, mat='satin', c='#5a3c22', n=5)
    for i in range(3):
        m.tube([(-.10 + i * .012, -.02 + i * .018, z + .075), (-.06, .07 + i * .016, z + .112 - i * .004), (.03, .115 + i * .010, z + .105 - i * .006)], [.006, .0155, .007], 'satin', '#f2c832', 8, 5)
    m.paper(.21, .297, -.13, -.25, z, 24, '#f6f2e6', 9, 6); m.box(.16, .165, .002, .22, -.20, z, 'paper', '#9fd8d2', 0, rot=(0, 0, 12)); m.lathe([(0, 0), (.07, .0), (.088, .012, 1), (.086, .014), (.066, .005), (0, .004)], .22, -.20, z + .002, mat='gloss', c='#f4f5fb', n=30); m.cyl(.030, .030, .225, -.195, z + .006, mat='matte', c='#b9783c', r2=.036, n=18, b=.004); m.ball(.036, .225, -.195, z + .036, 'matte', '#5a3320', 16, 8, (1, 1, .55), part=(.45, 1))


def _cup_stack(m, x, y, z, n, c='#f4f5fb'):
    for i in range(n):
        m.lathe([(.022, i * .014), (.034, .062 + i * .014, 1), (.0325, .063 + i * .014), (.0225, .008 + i * .014), (0, .008 + i * .014)], x, y, z, mat='gloss', c=c, n=18, sharp=40)


def _handle(m, x, y, z, L=.12, axis='x', c='#3a3f4f'):
    a, b = ((x - L / 2, y, z), (x + L / 2, y, z)) if axis == 'x' else ((x, y, z - L / 2), (x, y, z + L / 2)); m.tube([a, (a[0], y - .022, a[2]), (b[0], y - .022, b[2]), b], .0055, 'dark' if c[1] in '0123' else 'chrome', c, 8)


def make_coffee(m):
    W, D, T = .92, .62, .90; yb = .14; f = yb - D / 2; s = tex.Canvas(512, 320, '#0e1526')
    for i in range(6):
        x, y = 20 + (i % 3) * 162, 16 + (i // 3) * 150; s.rect(x, y, 148, 136, TEAL if i == 1 else '#1d2845', 16); q = '#0a1220' if i == 1 else '#f4f5fb'; s.rect(x + 46, y + 40, 50, 46, q, 10); s.ring(x + 100, y + 60, 14, 6, q); s.rect(x + 50, y + 44 + i * 5, 42, 38 - i * 5, '#8a5a3a', 6); s.rect(x + 34, y + 104, 78, 8, q, 4, .6)
    m.box(W - .06, D - .06, .08, 0, yb + .01, 0, 'dark', BLACK, .002); m.box(W, D - .02, T - .11, 0, yb + .01, .08, 'plastic', '#2f5d62', .004); m.prism(rounded(W + .02, D + .02, .012, 3, 0, yb), .030, 0, 0, T - .030, 'oak', '#ffffff', .004)
    for x in (-1, 1):
        m.box(W / 2 - .012, .018, .585, x * W / 4, f - .001, .09, 'plastic', '#376b70', .004, 1); _handle(m, x * .045, f - .010, .52, .14, 'z', '#d9b46a'); m.box(W / 2 - .012, .018, .165, x * W / 4, f - .001, .685, 'plastic', '#376b70', .004, 1); _handle(m, x * W / 4, f - .010, .785, .14, 'x', '#d9b46a')
    # machine
    with m.at(-.17, yb + .03, T):
        m.box(.36, .44, .05, 0, 0, .006, 'dark', '#1b1e28', .008, 1); m.box(.36, .20, .37, 0, .12, .05, 'dark', '#22252f', .014, 2); m.box(.36, .42, .15, 0, .01, .30, 'dark', '#22252f', .018, 2); m.box(.30, .010, .24, 0, .016, .058, 'metal', '#9aa0ac', .003); m.box(.364, .016, .012, 0, -.205, .300, 'chrome', '#d9b46a', .003)
        m.box(.27, .18, .012, 0, -.105, .054, 'metal', '#8d94a4', .003)
        for i in range(12):
            m.box(.0075, .165, .004, -.118 + i * .0215, -.105, .065, 'dark', '#0c0d12', .001)
        m.quad(.20, .100, -.045, -.2006 - .0008, .378, '-y', 'Screen'); m.box(.215, .004, .114, -.045, -.1985, .3205, 'glossdark', '#05060a', .002)
        for i in range(3):
            m.cyl(.0135, .006, .115, -.198, .415 - i * .037, '-y', 'chrome', '#c6cbd6', .002, 18); m.cyl(.009, .003, .115, -.203, .415 - i * .037, '-y', 'Led', n=14, led=('white', 'teal', 'amber')[i])
        m.box(.075, .060, .060, -.02, -.120, .245, 'dark', BLACK, .010, 1)
        for x in (-.038, -.002):
            m.cyl(.0075, .022, x, -.125, .247, '-z', 'chrome', '#c6cbd6', .002, 12)
        m.lathe([(.022, 0), (.034, .062, 1), (.0325, .063), (.0305, .050)], -.02, -.125, .070, mat='gloss', c='#f4f5fb', n=20, sharp=40); m.lathe([(.031, .052), (0, .052)], -.02, -.125, .070, mat='satin', c='#7a4a28', n=16); m.tube([(.11, -.13, .30), (.112, -.145, .24), (.118, -.155, .15)], .005, 'chrome', '#d8dbe2', 8, 3)
        m.prism(rounded(.16, .18, .025, 4, -.08, .09), .11, 0, 0, .448, 'Glass', b=.004); m.prism(rounded(.148, .168, .022, 4, -.08, .09), .075, 0, 0, .450, 'soil', '#5a3320', .012, bottom=False); m.prism(rounded(.168, .188, .027, 4, -.08, .09), .014, 0, 0, .556, 'dark', '#1b1e28', .004)
        for i in range(8):
            _cup_stack(m, .045 + (i % 2) * .075 + .0, .03 + (i // 2) * .0 + (i // 2 % 2) * .08, .450, 2) if i < 4 else None
    # beside it: jars, stirrers, tray with cups, syrup
    z = T; _cup_stack(m, .13, yb + .18, z, 6, '#ffb057'); _cup_stack(m, .22, yb + .20, z, 4, '#3fb6a8')
    for x, y, c, h in ((.33, .19, '#f4efe4', .10), (.40, .10, '#5a3320', .12)):
        m.cyl(.036, h, x, yb + y, z + .003, mat='satin', c=c, n=20); m.cyl(.040, h + .03, x, yb + y, z, mat='Glass', n=22, b=.006); m.cyl(.042, .018, x, yb + y, z + h + .03, mat='birch', c='#d9b07a', n=22, b=.004)
    m.lathe([(0, 0), (.028, 0), (.030, .003), (.030, .085, 1), (.027, .086), (.027, .01)], .20, yb + .06, z, mat='satin', c='#2b3a66', n=20)
    for i in range(7):
        a = i * .95; m.tube([(.20 + math.cos(a) * .010, yb + .06 + math.sin(a) * .010, z + .01), (.20 + math.cos(a) * .026, yb + .06 + math.sin(a) * .026, z + .14)], .0028, 'birch', '#e0c49a', 5)
    m.box(.26, .18, .008, .29, yb - .14, z, 'walnut', '#ffffff', .003, 1)
    for i, (x, y) in enumerate(((.24, -.16), (.33, -.12))):
        m.lathe([(0, 0), (.045, 0), (.060, .008, 1), (.058, .010), (.040, .004), (0, .004)], x, yb + y, z + .008, mat='gloss', c='#f4f5fb', n=24); m.lathe([(.020, .004), (.034, .060, 1), (.0325, .061), (.030, .048)], x, yb + y, z + .008, mat='gloss', c='#f4f5fb', n=20, sharp=40); m.lathe([(.0305, .049), (0, .049)], x, yb + y, z + .008, mat='satin', c='#c9945c', n=16); m.ring(.013, .0035, x + .043, yb + y, z + .044, 'y', 'gloss', '#f4f5fb', 14, 6)
    m.note(.36, f - .0115, .60, '-y', '#ffe27a', .06, -6); m.look.screen = tex.save('coffee_screen', s.a, 92)


def make_kitchen(m):
    W, D, T = 1.92, .64, .91; yb = .13; f = yb - D / 2; c = '#e3ded2'
    m.box(W - .04, D - .08, .09, 0, yb + .02, 0, 'dark', BLACK, .002); m.box(W, D - .03, T - .285, 0, yb + .015, .09, 'plastic', c, .003)
    for a, b in ((-W / 2, -.50), (.02, W / 2)):  # beside the basin
        m.box(b - a, D - .03, .156, (a + b) / 2, yb + .015, T - .197, 'plastic', c, 0)
    m.box(.52, .02, .156, -.24, yb - D / 2 + .040, T - .197, 'plastic', c, 0); m.box(.52, .02, .156, -.24, yb + D / 2 - .012, T - .197, 'plastic', c, 0)
    xs = (-.72, -.24, .24, .72)
    for i, x in enumerate(xs):
        if i == 3:
            for k, (z, h) in enumerate(((.10, .30), (.41, .20), (.62, .20))):
                m.box(.472, .019, h, x, f - .002, z, 'plastic', '#3f7f86', .004, 1); _handle(m, x, f - .012, z + h - .045, .16, 'x', '#d9b46a')
        else:
            m.box(.472, .019, .72, x, f - .002, .10, 'plastic', '#3f7f86', .004, 1); _handle(m, x + (.19 if i % 2 == 0 else -.19), f - .012, .70, .16, 'z', '#d9b46a')
    # stone top around the sink
    sx, sy, sw, sd = -.24, yb - .02, .50, .40; z0 = T - .035
    for w, d, x, y in ((sx - sw / 2 + W / 2, D, (-W / 2 + sx - sw / 2) / 2, yb), (W / 2 - sx - sw / 2, D, (W / 2 + sx + sw / 2) / 2, yb), (sw, yb + D / 2 - sy - sd / 2, sx, (yb + D / 2 + sy + sd / 2) / 2), (sw, sy - sd / 2 - f, sx, (sy - sd / 2 + f) / 2)):
        m.box(w, d, .035, x, y, z0, 'stone', '#55585f', 0)
    m.bar((-W / 2, f, T - .006), (W / 2, f, T - .006), .0058, 'stone', '#55585f', 10)
    # basin
    for w, d, h, x, y, z in ((sw, sd, .004, sx, sy, T - .18), (.004, sd, .18, sx - sw / 2, sy, T - .18), (.004, sd, .18, sx + sw / 2, sy, T - .18), (sw, .004, .18, sx, sy - sd / 2, T - .18), (sw, .004, .18, sx, sy + sd / 2, T - .18)):
        m.box(w, d, h, x, y, z, 'metal', '#c6cbd6', 0)
    P = [(sx + a, sy + b, T + .001) for a, b in rounded(sw + .012, sd + .012, .02, 4)]; m.tube(P + P[:1], .006, 'metal', '#dfe2e8', 8, caps=False); m.lathe([(.032, .0), (.032, .003), (.020, .003), (.018, .001), (0, .001)], sx, sy + .05, T - .176, mat='chrome', c='#8d94a4', n=22)
    tx, ty = sx, sy + sd / 2 + .055; m.cyl(.026, .012, tx, ty, T, mat='chrome', c='#d8dbe2', n=24, b=.004); m.tube([(tx, ty, T + .01), (tx, ty, T + .26), (tx, ty - .03, T + .32), (tx, ty - .09, T + .335), (tx, ty - .15, T + .30), (tx, ty - .16, T + .25)], .0115, 'chrome', '#d8dbe2', 12, 5); m.tube([(tx + .02, ty, T + .05), (tx + .055, ty, T + .06), (tx + .085, ty, T + .09)], [.008, .007, .0055], 'chrome', '#d8dbe2', 8, 3)
    # tiled wall with grout, rail and shelf
    w0 = yb + D / 2; H = .58; m.box(W, .020, H, 0, w0 + .012, T, 'matte', '#c9c4b8', 0); tw, th = W / 16, H / 8
    for r in range(8):
        for i in range(17 if r % 2 else 16):
            x = -W / 2 + (i + .5 - (.5 if r % 2 else 0)) * tw; a, b = max(-W / 2, x - tw / 2) + .002, min(W / 2, x + tw / 2) - .002
            m.box(b - a, .010, th - .004, (a + b) / 2, w0 - .001, T + r * th + .002, 'gloss', ('#f2efe6', '#ece8dd', '#f5f3ec', '#8fc7c0')[3 if (i * 5 + r * 7) % 13 == 0 else (i + r * 2) % 3], .0022, skip='y')
    yw = w0 - .006; m.bar((-.02, yw - .035, T + .34), (.86, yw - .035, T + .34), .006, 'chrome', '#d9b46a', 10)
    for x in (.0, .84):
        m.bar((x, yw, T + .34), (x, yw - .035, T + .34), .005, 'chrome', '#d9b46a', 8)
    for i in range(5):
        x = .12 + i * .075; m.tube([(x, yw - .035, T + .352), (x, yw - .044, T + .346), (x, yw - .044, T + .32)], .0022, 'chrome', '#c6cbd6', 5); m.tube([(x, yw - .044, T + .33), (x, yw - .044, T + .20)], .0045, 'birch', '#c99a63', 7)
        if i % 2:
            m.ball(.026, x, yw - .044, T + .165, 'birch', '#c99a63', 14, 8, (1, .35, 1.35))
        else:
            m.box(.045, .004, .075, x, yw - .044, T + .125, 'chrome', '#c6cbd6', .0015)
    m.surf(lambda u, v: (.56 + u * .20 + .004 * math.sin(v * 9), yw - .046 - .010 * math.sin(u * 19) ** 2, T + .345 - v * .27), 20, 6, 'paper', '#e8dcc4')
    for q in (.10, .16):
        m.surf(lambda u, v: (.56 + u * .20, yw - .0475 - .010 * math.sin(u * 19) ** 2, T + .345 - q - .18 * v * .08), 20, 1, 'paper', CORAL)
    m.box(1.80, .20, .028, 0, yw - .10, T + H - .03, 'oak', '#ffffff', .004)
    for x in (-.78, 0, .78):
        m.prism([(0, 0), (-.16, 0), (-.16, -.012), (-.012, -.13), (0, -.13)], .016, x - .008, yw, T + H - .03, 'metal', '#8d94a4', .002, 'x')
    Z = T + H - .002
    for i in range(6):
        m.lathe([(0, 0), (.06, 0), (.098, .012, 1), (.097, .014), (.06, .003), (0, .003)], -.72, yw - .10, Z + i * .009, mat='gloss', c=('#f4f5fb', '#f4f5fb', '#8fc7c0')[i % 3], n=26)
    for i in range(4):
        m.lathe([(0, 0), (.030, 0), (.062, .042, 1), (.060, .043), (.029, .005), (0, .005)], -.50, yw - .10, Z + i * .016, mat='gloss', c=('#ffb057', '#f4f5fb', '#3fb6a8', '#f4f5fb')[i], n=24, sharp=50)
    for i in range(5):
        m.lathe([(0, 0), (.026, 0), (.031, .10, 1), (.0295, .10), (.025, .006), (0, .006)], -.33 + i * .072, yw - .06 - .07 * (i % 2), Z, mat='Glass', n=16, sharp=50)
    for i in range(4):
        m.mug(.12 + i * .105, yw - .10, Z, ('#f4f5fb', '#ff8f6b', '#2b5f7a', '#ffc53d')[i], 60 + i * 37)
    for i in range(3):
        x = .58 + i * .095; m.cyl(.038, .13 - i * .02, x, yw - .10, Z, mat='satin', c=('#d9b07a', '#e8dcc4', '#8a5a3a')[i], n=20); m.cyl(.040, .020, x, yw - .10, Z + .13 - i * .02, mat='birch', c='#c99a63', n=20, b=.004)
    # on the top: kettle, board with bread, soap, sponge, dish rack with plates
    with m.at(.34, yb + .10, T, rz=-30):
        m.cyl(.085, .016, mat='dark', c=BLACK, n=32, b=.004); m.lathe([(.078, .018), (.082, .03), (.076, .12), (.058, .19, 1), (.055, .195), (.030, .205), (0, .208)], mat='metal', c='#dfe2e8', n=36, sharp=40); m.ball(.013, 0, 0, .218, 'dark', BLACK, 12); m.tube([(.055, 0, .185), (.105, 0, .195), (.125, 0, .15), (.118, 0, .08), (.082, 0, .05)], .0105, 'dark', BLACK, 10, 4); m.tube([(-.068, 0, .13), (-.095, 0, .165), (-.108, 0, .185)], [.020, .014, .010], 'metal', '#dfe2e8', 12, 2)
    with m.at(.70, yb - .05, T, rz=6):
        m.box(.34, .22, .020, 0, 0, 0, 'walnut', '#ffffff', .006, 1); m.ball(.055, -.04, .01, .050, 'matte', '#b9783c', 22, 12, (1.9, 1, .8))
        for i in range(4):
            m.box(.006, .050, .003, -.10 + i * .037, .01, .0925 - abs(i - 1.5) * .003, 'matte', '#e8c08a', .001, rot=(0, 0, 24))
        m.box(.012, .09, .0015, .115, -.015, .022, 'chrome', '#dfe2e8', 0, rot=(0, 0, 10)); m.box(.014, .08, .012, .130, -.10 + .03, .020, 'dark', BLACK, .003, rot=(0, 0, 10))
    m.lathe([(0, 0), (.030, 0), (.032, .004), (.032, .11), (.014, .130), (.012, .145), (.006, .146), (.006, .165)], .09, yb + .18, T, mat='satin', c='#8fcf96', n=20); m.tube([(.09, yb + .18, T + .165), (.07, yb + .165, T + .168), (.055, yb + .155, T + .160)], .005, 'satin', '#f4f5fb', 7); m.box(.085, .055, .020, .07, yb + .0, T, 'matte', '#ffd24d', .004); m.box(.085, .055, .006, .07, yb + .0, T + .020, 'matte', '#3a9f76', .002)
    with m.at(-.73, yb + .0, T):
        m.box(.36, .30, .012, 0, 0, 0, 'plastic', '#e8eaf0', .005, 1)
        for y in (-.13, .13):
            m.tube([(-.17, y, .03), (-.17, y, .10), (.17, y, .10), (.17, y, .03)], .003, 'chrome', '#c6cbd6', 6)
        for i in range(10):
            m.tube([(-.15 + i * .033, -.13, .03), (-.15 + i * .033, -.13, .09), (-.15 + i * .033, 0, .025), (-.15 + i * .033, .13, .09)], .002, 'chrome', '#c6cbd6', 5)
        for i in range(4):
            m.lathe([(0, 0), (.065, 0), (.105, .012, 1), (.104, .014), (.065, .003), (0, .003)], -.135 + i * .034, 0, .122, 'x', 'gloss', ('#f4f5fb', '#8fc7c0')[i % 2], n=26)
        m.lathe([(.032, 0), (.036, .085, 1), (.034, .087), (.030, .004)], .09, -.05, .030, mat='gloss', c='#ff8f6b', n=18, sharp=40)


def make_fridge(m):
    W, D, H = .70, .66, 1.82; yb = .10; f = yb - D / 2; c = '#8fc9c0'; c2 = tex.Canvas(512, 256, '#f8f6ee')
    # child's drawing and a picture of the beach
    c2.rect(0, 0, 256, 256, '#fbfaf4'); c2.circ(210, 44, 24, '#ffc53d')
    for a in range(0, 360, 45):
        c2.line(210 + math.cos(math.radians(a)) * 30, 44 + math.sin(math.radians(a)) * 30, 210 + math.cos(math.radians(a)) * 42, 44 + math.sin(math.radians(a)) * 42, 4, '#ffb030')
    c2.rect(0, 206, 256, 50, '#8fcf7a'); c2.rect(50, 130, 90, 80, '#e2725b'); c2.line(40, 132, 95, 84, 9, '#7a4a28'); c2.line(95, 84, 150, 132, 9, '#7a4a28'); c2.rect(84, 166, 24, 44, '#3c6fb0'); c2.line(190, 210, 190, 96, 6, '#4a5064')
    for r in (16, 28, 40):
        c2.ring(190, 96, r, 4, CORAL, a0=300, a1=420)
    c2.grad(256, 0, 256, 130, '#7cc4e8', '#d8eef2'); c2.grad(256, 130, 256, 50, '#2f86a8', '#5fb4c4'); c2.rect(256, 180, 256, 76, '#ecd7a4'); c2.rect(430, 96, 12, 50, '#d8322e'); c2.rect(426, 86, 20, 12, '#f4f5fb'); c2.circ(330, 52, 18, '#fff6d8')
    m.box(W - .06, D - .08, .07, 0, yb + .01, .0, 'dark', BLACK, .004); m.box(W, D - .07, H - .06, 0, yb + .035, .06, 'plastic', c, .035, 4)
    for z, h in ((.085, 1.10), (1.205, .595)):
        m.box(W - .002, .075, h, 0, f + .030, z, 'plastic', c, .030, 4); m.box(W - .03, .012, h - .02, 0, f + .072, z + .01, 'rubber', '#3a3f4f', .002)
    m.tube([(-.27, f - .004, .76), (-.27, f - .045, .775), (-.27, f - .050, .95), (-.27, f - .045, 1.125), (-.27, f - .004, 1.14)], [.012, .011, .010, .011, .012], 'chrome', '#dfe2e8', 12, 4); m.tube([(-.27, f - .004, 1.25), (-.27, f - .045, 1.262), (-.27, f - .050, 1.36), (-.27, f - .045, 1.458), (-.27, f - .004, 1.47)], [.012, .011, .010, .011, .012], 'chrome', '#dfe2e8', 12, 4); m.box(.10, .003, .018, .20, f - .0075, 1.725, 'chrome', '#dfe2e8', .004, 1)
    F = f - .0078
    def magnet(x, z, col, kind=0):
        if kind == 0:
            m.cyl(.013, .007, x, F - .001, z, '-y', 'satin', col, .003, 16)
        elif kind == 1:
            m.box(.030, .006, .022, x, F - .004, z - .011, 'satin', col, .003, 1)
        else:
            m.prism([(math.sin(i * math.pi / 5) * (.019 if i % 2 == 0 else .008), math.cos(i * math.pi / 5) * (.019 if i % 2 == 0 else .008)) for i in range(10)], .006, x, F - .001, z, 'satin', col, .0015, '-y')
    m.quad(.19, .19, .03, F - .0008, .98, '-y', 'art', (0, 0, .5, 1), spin=-3); m.quad(.145, .145, .215, F - .0012, 1.085, '-y', 'art', (.5, 0, 1, 1), spin=5)
    magnet(.03, 1.066, CORAL); magnet(.22, 1.148, '#ffc53d'); magnet(-.16, 1.02, TEAL, 2); magnet(-.14, .90, BLUE, 1); magnet(.24, .93, PINK, 2); magnet(.12, 1.63, AMBER, 2); magnet(-.10, 1.65, '#f4f5fb', 1); magnet(.05, 1.52, VIOLET); magnet(.20, 1.55, CORAL, 1); magnet(.02, 1.40, GREEN); magnet(-.09, 1.33, TEAL); magnet(.17, 1.42, BLUE, 2)
    with m.face(.03, F - .0008, 1.335, '-y'):
        m.quad(.10, .145, 0, 0, 0, 'z', 'paper', c='#f6f2e6', spin=4)
        for i in range(6):
            m.quad(.05 + .011 * (i * 3 % 4), .004, -.008, .050 - i * .018, .0008, 'z', 'paper', c='#56618a', spin=4)
    m.note(-.10, F - .0005, 1.27 + .0, '-y', '#ffe27a', .062, -5); m.note(.20, F - .0005, 1.33, '-y', '#ff9fc9', .062, 6)
    for x in (-.28, .28):
        for y in (-.22, .28):
            m.cyl(.020, .012, x, yb + y, 0, mat='rubber', c='#101218', n=12, bottom=True)
    # basket with bread rolls and a box of cereal on top
    with m.at(.10, yb + .06, H):
        for k in range(6):
            m.ring(.118 + k * .006, .0085, 0, 0, .010 + k * .016, mat='birch', c=('#c99a63', '#b98548')[k % 2], n=36, m=6)
        m.cyl(.118, .008, mat='birch', c='#b98548', n=30)
        for i in range(7):
            a = i * 1.05; r = .065 if i < 6 else 0; m.ball(.042, math.cos(a) * r, math.sin(a) * r, .075 + (.022 if i == 6 else 0), 'matte', ('#c98a48', '#b9783c', '#d9a05a')[i % 3], 14, 8, (1, 1, .8))
    m.box(.06, .19, .27, -.22, yb + .10, H, 'satin', '#ffb057', .002, rot=(0, 0, 10)); m.box(.0615, .15, .09, -.22, yb + .10, H + .09, 'satin', '#f4f5fb', .001, rot=(0, 0, 10)); m.look.art = tex.save('fridge', c2.a, 92)


def binder(m, x, y, z, c, w=.072, h=.315, d=.285, lean=0):
    with m.at(x, y, z, ry=lean):
        m.box(w, d, h, 0, 0, 0, 'satin', c, .003); m.box(w - .012, d - .004, h - .012, 0, .006, .006, 'paper', '#f4f1e6', 0); m.quad(w * .66, .11, 0, -d / 2 - .0006, h * .66, '-y', 'paper', c='#fbfaf5')
        for i in range(3):
            m.quad(w * (.44 - .09 * i), .005, 0, -d / 2 - .0012, h * (.74 - .05 * i), '-y', 'paper', c='#56618a')
        m.ring(.0125, .0026, 0, -d / 2 - .0006, h * .24, '-y', 'chrome', '#c6cbd6', 16, 5); m.lathe([(.011, .0006), (0, .0006)], 0, -d / 2 - .0003, h * .24, '-y', 'dark', '#05060a', 14)


def make_cabinet(m):
    W, D, H = .94, .46, 1.36; yb = .24; f = yb - D / 2; mat = 'birch'
    for x in (-W / 2 + .011, W / 2 - .011):
        m.box(.022, D, H - .06, x, yb, .06, mat, '#ffffff', .002)
    for z in (.06, .68, 1.03, H - .024):
        m.box(W - .04 if z != H - .024 else W + .01, D if z != H - .024 else D + .01, .022 if z != H - .024 else .026, 0, yb, z, mat, '#ffffff', .003)
    m.box(W - .04, .008, H - .08, 0, yb + D / 2 - .006, .07, mat, '#d9c4a0', 0)
    for x in (-.40, .40):
        for y in (-.17, .17):
            _leg(m, x, yb + y, .065, r=.018, lean=.008)
    for s in (-1, 1):
        m.box(W / 2 - .026, .019, .585, s * (W / 4 - .010), f + .006, .088, 'plastic', '#e2725b' if s < 0 else '#e6e2d8', .003, 1); m.cyl(.011, .020, s * .045, f - .002, .42, '-y', 'chrome', '#d9b46a', .004, 16); m.cyl(.006, .006, s * .045, f + .001, .42, '-y', 'chrome', '#d9b46a', n=10)
    cols = ('#d8453f', '#2f6fc4', '#2b3148', '#ffb057', '#3a9f76', '#f4f5fb', '#8a5ab8'); x = -.405
    for i in range(10):
        binder(m, x, yb - .03, .702, cols[(i * 3) % 7]); x += .0745
    binder(m, x + .035, yb - .03, .703, cols[2], lean=-13)
    x = -.405
    for i in range(5):
        binder(m, x, yb - .03, 1.052, cols[(i * 2 + 1) % 7], h=.27); x += .0745
    for i in range(3):
        m.box(.25, .30, .060, .10, yb - .02, 1.052 + i * .064, 'paper', ('#3c8f86', '#d9c4a0', '#e8a08a')[i], .003); m.box(.256, .306, .020, .10, yb - .02, 1.052 + i * .064 + .042, 'paper', ('#347d75', '#c9b18a', '#d98d76')[i], .002); m.quad(.05, .022, .10, yb - .1712, 1.075 + i * .064, '-y', 'paper', c='#f4f5fb')
    for i, c in enumerate(('#f4f5fb', '#ffc53d', '#f4f5fb', '#9fd8d2')):
        m.box(.022, .25, .24 - i * .01, .275 + i * .026, yb - .02, 1.052, 'satin', c, .002)
    z = H + .002
    # on top: small printer and a plant
    with m.at(-.18, yb, z):
        m.box(.44, .34, .15, 0, 0, 0, 'plastic', '#e8eaf0', .016, 2); m.box(.36, .03, .035, 0, -.160, .030, 'dark', BLACK, .004); m.box(.24, .16, .004, 0, -.215 + .03, .040, 'dark', '#2a2e3b', .002); m.box(.21, .14, .003, 0, -.18, .045, 'paper', '#fbfaf5', 0); m.box(.11, .05, .005, .14, -.12, .150, 'glossdark', '#05060a', .002); m.led(.105, -.12, .155, 'z', .005, 'green'); m.led(.13, -.12, .155, 'z', .005, 'blue'); m.box(.30, .010, .16, 0, .13, .145, 'plastic', '#dfe2e8', .003, rot=(-18, 0, 0)); m.box(.21, .004, .20, 0, .122, .150, 'paper', '#fbfaf5', 0, rot=(-18, 0, 0)); m.vents(.18, .04, 0, -.1702, .105, 5, rib='#c9ced8')
    pot(m, .30, yb - .01, z, .070, .115, '#3c6fb0', n=26); leafy(m, .30, yb - .01, z + .10, .31, 9, seed=5, cut=False, tall=.50)


def old_radio(m, x, y, z, s=1.0):
    """Table radio with a cloth front and a lit dial."""
    with m.at(x, y, z, s=s):
        m.box(.34, .15, .21, 0, 0, .010, 'walnut', '#ffffff', .030, 3); m.box(.18, .006, .15, -.055, -.0755, .038, 'fabric', '#d9c08a', .004, 1)
        for i in range(7):
            m.box(.0035, .008, .145, -.13 + i * .025, -.079, .040, 'chrome', '#d9b46a', .001)
        m.cyl(.040, .005, .100, -.0755, .140, '-y', 'Glow', b=.001, n=30); m.ring(.041, .004, .100, -.078, .140, '-y', 'chrome', '#d9b46a', 30, 7)
        for i in range(9):
            a = math.radians(-120 + i * 30); m.bar((.100 + math.sin(a) * .028, -.0808, .140 + math.cos(a) * .028), (.100 + math.sin(a) * .035, -.0808, .140 + math.cos(a) * .035), .0009, 'dark', '#3a2414', 4)
        m.bar((.100, -.0815, .140), (.118, -.0815, .164), .0013, 'satin', '#c9322e', 5)
        for q in (.075, .125):
            m.knob(q, -.0755, .060, '-y', .013, .014, '#3a2414', '#d9b46a', 18, 30)
        for a in (-.13, .13):
            m.cyl(.012, .012, a, 0, 0, mat='rubber', c='#101218', n=12, bottom=True)


def make_bookcase(m):
    W, D, H = 1.88, .34, 1.92; yb = .30; f = yb - D / 2; rnd = m.rnd; cols = ['#b8433a', '#2f6fc4', '#2b3a66', '#e0a63a', '#3a9f76', '#ece6d8', '#6a4a8a', '#c96a4a', '#1f5f68', '#d8cdb4', '#8a2f3c', '#3f4658', '#ff9fb8', '#8fc7c0']; rows = [.075, .455, .815, 1.165, 1.515]; xs = (-W / 2, -.32, .32, W / 2)
    for x in (-W / 2 + .012, -.32, .32, W / 2 - .012):
        m.box(.024, D, H - (.02 if abs(x) > .5 else .08), x, yb, 0.0 if abs(x) > .5 else .06, 'oak', '#ffffff', .002)
    for z in rows + [H - .024]:
        m.box(W - .03 if z != H - .024 else W + .01, D - .004, .024, 0, yb, z - .024 if z != H - .024 else z, 'oak', '#ffffff', .002)
    m.box(W - .04, .03, .05, 0, f + .03, 0, 'oak', '#d9c4a8', .001); m.box(W - .03, .008, H - .06, 0, yb + D / 2 - .006, .05, 'oak', '#d9c8b0', 0)

    def books(x0, x1, z, H0, lean_end=True):
        x = x0 + .004; k = 0
        while True:
            w = rnd.choice((.018, .022, .026, .030, .036, .044)); h = H0 * rnd.uniform(.72, .96); d = rnd.uniform(.17, .225); c = rnd.choice(cols)
            if x + w > x1:
                break
            last = x + w + .10 > x1 and lean_end
            with m.at(x + w / 2 + (.016 if last else 0), f + .030 + d / 2 + rnd.uniform(0, .018), z, ry=-9 if last else 0):
                m.box(w, d, h, 0, 0, 0, 'satin' if k % 3 else 'fabric', c, .0025, skip='y'); m.box(w - .006, d - .002, h - .010, 0, .0025, .005, 'paper', '#f4ecd8', 0, skip='-y')
                g = '#e0c07a' if c in ('#2b3a66', '#8a2f3c', '#1f5f68', '#6a4a8a', '#3f4658') else '#fbfaf5' if c not in ('#ece6d8', '#d8cdb4') else '#8a2f3c'; q = -d / 2 - .0006; st = k % 4
                if st in (0, 1):
                    for t in (.86, .12):
                        m.quad(w * .92, .005, 0, q, h * t, '-y', 'satin', c=g)
                if st in (0, 2):
                    m.quad(w * .34, h * .36, 0, q, h * .55, '-y', 'satin', c=g)
                if st == 3:
                    m.quad(w * .9, h * .22, 0, q, h * .70, '-y', 'satin', c=g); m.quad(w * .5, .010, 0, q, h * .18, '-y', 'satin', c=g)
            x += w + .0008; k += 1
            if last:
                break
    L = lambda i: (xs[i] + .026 if i == 0 else xs[i] + .013, xs[i + 1] - (.026 if i == 2 else .013))
    hs = [.335, .315, .305, .305, .34]
    plan = {(0, 0): 1, (0, 1): 'boxes', (0, 2): 1, (1, 0): 1, (1, 1): 1, (1, 2): 'half', (2, 0): 'globe', (2, 1): 1, (2, 2): 1, (3, 0): 1, (3, 1): 'radio', (3, 2): 'award', (4, 0): 'half', (4, 1): 1, (4, 2): 'plant'}
    for (r, k), p in plan.items():
        a, b = L(k); z = rows[r]
        if p == 1:
            books(a, b, z, hs[r])
        elif p == 'boxes':
            for i in range(2):
                x = (a + b) / 2 + (i - .5) * .30; m.box(.28, .26, .24, x, f + .15, z, 'fabric', ('#3c6f78', '#c9b18a')[i], .012, 1); m.ring(.020, .0035, x, f + .018, z + .15, '-y', 'chrome', '#d9b46a', 18, 6); m.lathe([(.018, 0), (0, 0)], x, f + .0195, z + .15, '-y', 'dark', '#05060a', 14)
        elif p == 'half':
            books(a, a + .34, z, hs[r]); x = a + .46
            for i in range(4):
                m.box(.20 - i * .012, .15, .026 + .006 * (i % 2), x, f + .12, z + i * .031, 'satin', cols[(i * 4 + r) % 14], .002, rot=(0, 0, 5 * (i % 3) - 4))
            if r == 1:
                m.mug(x, f + .11, z + .125, '#ffc53d', 200)
            else:
                m.lathe([(0, 0), (.035, 0), (.050, .05), (.040, .10), (.020, .13), (.026, .15, 1), (.023, .151), (.018, .13)], x, f + .12, z + .125, mat='gloss', c='#3c8f86', n=26, sharp=50)
        elif p == 'globe':
            books(a + .25, b, z, hs[r]); x = a + .125; m.lathe([(0, 0), (.055, 0), (.058, .006, 1), (.050, .014), (.008, .022), (.007, .05)], x, f + .15, z, mat='walnut', c='#ffffff', n=26); m.ball(.088, x, f + .15, z + .150, 'satin', '#2f86a8', 30, 18); m.ring(.097, .0035, x, f + .15, z + .150, '-y', 'chrome', '#d9b46a', 36, 6, arc=200, start=-120)
            for i, (q, t, s_) in enumerate(((-1.9, .35, 1), (-1.2, -.1, .9), (-.5, .5, 1.1), (-2.4, -.45, .7), (-.9, .9, .6), (.6, .2, 1), (1.5, .4, 1.2), (2.6, .1, .8))):
                n = Vector((math.cos(q) * math.cos(t), math.sin(q) * math.cos(t), math.sin(t))); p0 = Vector((x, f + .15, z + .150)) + n * .0872; r0 = .030 * s_; m.lathe([(r0, -.0052 * s_ * s_), (r0 * .5, -.0008), (0, .0016)], *p0, tuple(n), 'satin', ('#8fb85a', '#d9c07a')[i % 2], 9, sharp=80)
        elif p == 'radio':
            old_radio(m, (a + b) / 2 - .09, f + .13, z, 1.0); m.look.glow = '#ffd08a'; m.look.glow_k = 1.0; books(b - .17, b, z, hs[r], False)
        elif p == 'award':
            x = a + .09; m.box(.09, .07, .030, x, f + .12, z, 'walnut', '#ffffff', .004, 1); m.cyl(.008, .05, x, f + .12, z + .03, mat='chrome', c='#e0b94a', n=12)
            m.lathe([(.008, 0), (.024, .010), (.034, .05), (.038, .09, 1), (.035, .09), (.030, .05), (0, .02)], x, f + .12, z + .075, mat='chrome', c='#e0b94a', n=26, sharp=50)
            for s_ in (-1, 1):
                m.ring(.018, .003, x + s_ * .040, f + .12, z + .130, '-y', 'chrome', '#e0b94a', 16, 6)
            x = a + .25; m.box(.15, .012, .19, x, f + .15, z + .002, 'walnut', '#ffffff', .003, 1, rot=(-10, 0, 0)); m.box(.125, .003, .165, x, f + .1435, z + .013, 'satin', '#8fd0e0', 0, rot=(-10, 0, 0)); m.box(.125, .003, .06, x, f + .1505, z + .0135, 'satin', '#ecd7a4', 0, rot=(-10, 0, 0)); books(a + .36, b, z, hs[r])
        elif p == 'plant':
            pot(m, a + .13, f + .14, z, .065, .11, '#e2725b', n=26); leafy(m, a + .13, f + .14, z + .09, .33, 9, seed=8, cut=False, tall=.52); books(a + .28, b, z, hs[r])
    # on top: crates of magazines and a trailing plant
    z = H; m.box(.40, .26, .17, -.62, yb, z, 'birch', '#e8d4ae', .004); m.box(.38, .24, .004, -.62, yb, z + .168, 'dark', '#2a2e3b', 0)
    for i in range(14):
        m.box(.010, .21, .20 + .012 * (i % 3), -.78 + i * .024, yb, z + .01, 'paper', cols[(i * 5) % 14], .0005)
    pot(m, .62, yb - .02, z, .085, .13, '#dcd6ca', 'stone', n=28); leafy(m, .62, yb - .02, z + .11, .44, 11, ('#6aa84a', '#7fb85a', '#558f3e'), 11, False, .42)


def sleeves(c, n=4, px=256):
    """Sixteen made-up record covers."""
    P = ['#e2525c', '#3c8fc0', '#ffb057', '#3a9f76', '#f4f5fb', '#2b3148', '#a98bff', '#ff6fb5', '#f2d8a8', '#1f5f68', '#d8432e', '#14161e']
    for i in range(n * n):
        x, y = (i % n) * px, (i // n) * px; a, b, d = P[(i * 5) % 12], P[(i * 7 + 3) % 12], P[(i * 3 + 6) % 12]; b = b if b != a else P[(i + 4) % 12]; u = px / 256; c.rect(x, y, px, px, a); k = i % 8
        # drawing stays inside its own square
        if k == 0:
            for q in range(5):
                c.ring(x + 128 * u, y + 138 * u, (100 - q * 20) * u, 10 * u, b if q % 2 else d)
        elif k == 1:
            for q in range(8):
                c.rect(x + 16 * u, y + (60 + q * 22) * u, (60 + (q * 53) % 160) * u, 12 * u, b if q % 3 else d, 6)
        elif k == 2:
            c.circ(x + 128 * u, y + 150 * u, 78 * u, d)
            for q in range(7):
                c.rect(x + 40 * u, y + (150 + q * 12) * u, 176 * u, (2 + q) * u, a)
        elif k == 3:
            for q in range(4):
                for r in range(4):
                    c.circ(x + (40 + q * 58) * u, y + (62 + r * 50) * u, 19 * u, (b, d, '#ffffff')[(q + r * 2) % 3])
        elif k == 4:
            c.line(x + 30 * u, y + 216 * u, x + 128 * u, y + 70 * u, 16 * u, b); c.line(x + 128 * u, y + 70 * u, x + 226 * u, y + 216 * u, 16 * u, b); c.line(x + 86 * u, y + 216 * u, x + 160 * u, y + 120 * u, 12 * u, d); c.circ(x + 196 * u, y + 62 * u, 22 * u, d)
        elif k == 5:
            c.grad(x, y, px, px, b, a); c.circ(x + 128 * u, y + 120 * u, 54 * u, d); c.circ(x + 128 * u, y + 120 * u, 18 * u, a)
        elif k == 6:
            c.wave(x + 20 * u, y + 76 * u, 216 * u, 120 * u, b, i, 9 * u, 5 * u)
        else:
            for q in range(6):
                c.rect(x + (18 + q * 37) * u, y + 52 * u, 30 * u, (184 - (q * 61) % 120) * u, b if q % 2 else d, 4)
        c.label(x + 16 * u, y + 16 * u, 130 * u, 14 * u, '#ffffff' if a not in ('#f4f5fb', '#f2d8a8') else '#14161e', .95, i); c.label(x + 16 * u, y + 36 * u, 70 * u, 7 * u, '#ffffff' if a not in ('#f4f5fb', '#f2d8a8') else '#14161e', .7, i + 20)
        c.frame(x, y, px, px, 3, '#000000', a=.25)


def make_records(m):
    W, D, H = .90, .42, .80; yb = .12; f = yb - D / 2; c = tex.Canvas(1024, 1024); sleeves(c); rnd = m.rnd; cols = ['#e2525c', '#3c8fc0', '#ffb057', '#3a9f76', '#f4f5fb', '#2b3148', '#a98bff', '#ff6fb5', '#f2d8a8', '#1f5f68', '#d8432e', '#14161e', '#e8e2d4', '#8a5a3a']
    for x in (-W / 2 + .014, 0, W / 2 - .014):
        m.box(.028 if x else .022, D, H - .10, x, yb, .10, 'walnut', '#ffffff', .003)
    for z in (.10, .435, H - .028):
        m.box(W + (.01 if z > .7 else -.03), D + (.01 if z > .7 else 0), .028 if z != .435 else .022, 0, yb, z, 'walnut', '#ffffff', .003)
    m.box(W - .03, .008, H - .12, 0, yb + D / 2 - .006, .11, 'walnut', '#c9b8a8', 0)
    for x in (-.38, .38):
        for y in (-.14, .14):
            _leg(m, x, yb + y, .105, mat='oak', r=.019, lean=.022)
    for k, (x0, z) in enumerate(((-.423, .128), (.016, .128), (-.423, .457), (.016, .457))):
        x = x0; i = 0
        while x < x0 + .400 - (.06 if k == 2 else 0):
            w = rnd.choice((.0045, .0055, .0065, .010)); q = rnd.uniform(-.006, .010); h = .308; m.box(w, .308, h, x + w / 2, f + .050 + .154 + q, z, 'satin' if i % 2 else 'paper', rnd.choice(cols), .0006, skip='y -z')
            if i % 4 == 0:
                m.quad(w * .6, .10, x + w / 2, f + .050 + q - .0005, z + .19, '-y', 'paper', c='#f4f5fb' if i % 8 else '#14161e')
            x += w + .0006; i += 1
        if k == 2:
            m.box(.308, .0045, .308, x0 + .22, f + .030, z, 'paper', '#ffffff', 0, rot=(-5, 0, 0), faces={'-y': ('art', region(256, 512, 256, 256, 1024, 1024))}); m.lathe([(.149, 0), (.149, .0015)], x0 + .30, f + .046, z + .155, '-y', 'glossdark', '#08090d', 40)
    # browsing box on top, sleeves lean back
    z = H; T = .012; bx, bw, bd, bh = -.14, .58, .36, .17
    for w, d, x, y in ((bw, T, bx, yb - bd / 2), (bw, T, bx, yb + bd / 2), (T, bd, bx - bw / 2, yb), (T, bd, bx + bw / 2, yb)):
        m.box(w + (T if d == T else 0), d, bh, x, y, z, 'oak', '#ffffff', .002)
    m.box(bw, bd, .01, bx, yb, z, 'oak', '#ffffff', 0); m.box(T * .8, bd, bh * .85, bx - .0, yb, z, 'oak', '#ffffff', .001)
    for s in (0, 1):
        for i in range(11):
            j = (i * 3 + s * 7 + 2) % 16; lean = -13 + (i < 2) * 24 + rnd.uniform(-2, 2); y = yb - .140 + i * .0265; u = region((j % 4) * 256, (j // 4) * 256, 256, 256, 1024, 1024)
            with m.at(bx + (s - .5) * .288 + rnd.uniform(-.004, .004), y, z + .012, rx=lean * (.72 if i >= 2 else 1)):
                m.box(.268, .0042, .268, 0, 0, 0, 'paper', cols[(j * 5) % 12], 0, faces={'-y': ('art', u), 'y': ('art', u)})
    # beside it: a record on display and a small pile
    with m.at(.325, yb + .05, z, rz=-12):
        for i in range(5):
            j = (i * 5 + 1) % 16; m.box(.22, .22, .006, 0, 0, i * .0064, 'paper', cols[(j * 5) % 12], 0, rot=(0, 0, (i * 37) % 13 - 6), faces={'z': ('art', region((j % 4) * 256, (j // 4) * 256, 256, 256, 1024, 1024))})
        m.lathe([(.080, 0), (.080, .0015, 1), (.079, .002), (.030, .002)], 0, 0, .033, mat='glossdark', c='#0c0d12', n=40); m.lathe([(.030, .0022), (0, .0022)], 0, 0, .033, mat='satin', c=CORAL, n=24)
        for r in (.040, .052, .064, .074):
            m.ring(r, .0004, 0, 0, .0352, mat='glossdark', c='#2a2e3b', n=36, m=4)
    m.look.art = tex.save('records', c.a, 90)


def make_armchair(m):
    c, d = '#a3572f', '#7d3f20'
    # oak frame: legs run into curved arms
    for s in (-1, 1):
        x = s * .355; m.tube([(x + s * .010, -.355, .012), (x, -.325, .30), (x, -.315, .50)], [.0155, .020, .019], 'oak', '#ffffff', 14, 3); m.tube([(x + s * .010, .375, .012), (x, .330, .26), (x, .300, .55)], [.0155, .020, .018], 'oak', '#ffffff', 14, 3); m.tube([(x, -.385, .525), (x, -.30, .533), (x, .0, .535), (x, .20, .545), (x, .345, .575)], [.021, .027, .024, .022, .017], 'oak', '#ffffff', 14, 4, flat=1.45); m.tube([(x, -.315, .245), (x, .325, .215)], .014, 'oak', '#ffffff', 12)
        for y in (-.355, .375):
            m.cyl(.016, .013, x + s * .010, y, 0, mat='rubber', c='#101218', n=12, bottom=True)
    for y, z in ((-.30, .255), (.31, .225)):
        m.tube([(-.355, y, z), (.355, y, z)], .016, 'oak', '#ffffff', 12)
    m.tube([(-.30, .33, .70), (.30, .33, .70)], .014, 'oak', '#ffffff', 12)
    for i in range(5):
        x = -.24 + i * .12; m.tube([(x, .290, .24), (x, .345, .50), (x, .355, .72)], .008, 'oak', '#ffffff', 8, 3)
    m.box(.64, .66, .05, 0, -.01, .235, 'leather', d, .020, 2)
    for a in (0,):
        m.box(.655, .665, .150, 0, -.030, .270, 'leather', c, .052, 4, puff=.026, div=10, rot=(3, 0, 0)); m.box(.640, .165, .56, 0, .225, .385, 'leather', c, .060, 4, puff=.030, div=10, rot=(-15, 0, 0))
    def line(w, h, off, tilt, x, y, z):
        with m.at(x, y, z, rx=tilt):
            P = [(a, off, b) for a, b in rounded(w, h, .05, 5)]; m.tube(P + P[:1], .0045, 'leather', d, 6, caps=False)
    line(.620, .535, -.078, -15, 0, .225, .665); _piping(m, .645, .655, 0, -.033, .398, d, .0045, .05, 3)
    for i in range(3):
        for j in range(2):
            x = -.19 + i * .19; t = math.radians(-15); v = -.07 + j * .19; m.cyl(.011, .006, x, .225 - .1105 * math.cos(t) - v * math.sin(t) * 1.0, .665 + v * math.cos(t) - .1105 * math.sin(t), (0, -math.cos(t), -math.sin(t)), 'leather', d, .003, 12)
    m.pillow(.38, .25, .12, .05, .085, .545, (70, 0, -5), c='#e8dcc4'); m.place('place_seat1', 0, -.06, 0)
