"""Internet, energy, antenna sites and the own AI server: everything you choose on the technology screen and with an antenna."""
import math
import tex
from kit import rounded
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN, VIOLET
from server import _case, _handles2, _status, _power, tray
from tech import _save, BLACK, GRAPH, STEEL

WHITE = '#eceef3'; GREY = '#c3c8d2'; GALV = '#aab0bc'


def _stub(m, r, pts, c='#15171f'):
    m.tube(pts, r, 'rubber' if c == '#15171f' else 'satin', c, 8, 4)


def _whip(m, x, y, z, h, lean=0, c=BLACK):
    """Aerial with a hinge at its foot."""
    m.cyl(.006, .016, x, y, z, mat='chrome', c='#c6cbd6', n=12)
    with m.at(x, y, z + .014, ry=lean):
        m.lathe([(0, 0), (.0062, 0), (.0068, .01), (.0052, h * .96), (.003, h), (0, h)], mat='rubber', c=c, n=14)


def make_kit_aiserver(m):
    c, p, f, H = _case(m, 4, .56, '#10121b'); s = tex.Canvas(512, 288); _status(s, 0, 0, 512, 288, 2); _handles2(m, f, H, '#d9b46a')
    with m.face(0, f, H / 2):
        # eight accelerators on their end behind a lit grille
        p.print_rect(-.042, .004, .320, .150, '#07080c', .003)
        for i in range(8):
            x = -.182 + i * .0400; m.box(.0365, .140, .010, x, .004, 0, 'dark', '#262a38', .002, skip='-z'); m.box(.0270, .100, .003, x, -.006, .010, 'metal', '#3c4258', .001, skip='-z')
            for k in range(7):
                m.quad(.0210, .0062, x, -.046 + k * .0130, .0134, 'z', 'dark', c='#05060a')
            m.box(.0270, .0030, .0015, x, .0520, .010, 'Led', b=0, led=('teal', 'teal', 'blue', 'teal', 'amber', 'teal', 'blue', 'teal')[i], skip='-z'); m.box(.012, .010, .004, x, .0640, .010, 'satin', '#d9b46a', .001, skip='-z')
        m.box(.090, .120, .005, .168, .012, 0, 'dark', '#22252f', .003, skip='-z'); m.box(.080, .050, .003, .168, .040, .005, 'glossdark', '#05060a', .001, skip='-z'); m.quad(.074, .042, .168, .040, .0083, 'z', 'Screen')
        with m.at(0, 0, .005):
            _power(m, .140, -.012, .0070, 'teal'); m.ring(.0160, .0016, .186, -.014, .001, 'z', 'Led', n=26, m=5, led='teal'); m.cyl(.0120, .002, .186, -.014, 0, 'z', 'glossdark', '#05060a', .0005, 22)
            for i in range(5):
                m.led(.136 + i * .016, -.038, 0, 'z', .0024, ('green', 'teal', 'amber', 'blue', 'off')[i])
        m.box(.404, .0030, .0020, 0, -H / 2 + .0030, 0, 'Led', b=0, led='teal', skip='-z'); m.box(.404, .0020, .0015, 0, H / 2 - .0030, 0, 'Led', b=0, led='blue', skip='-z')
    _save(m, c, s)


def make_net_cable(m):
    """Cable modem standing on its foot, with the cable and a network lead."""
    m.prism(rounded(.14, .12, .030, 5), .012, 0, 0, 0, 'dark', GRAPH, .004); m.prism(rounded(.052, .175, .020, 5), .225, 0, 0, .010, 'plastic', WHITE, .006); m.box(.034, .002, .190, 0, -.0885, .026, 'glossdark', '#0c0f18', .001)
    for i, q in enumerate(('green', 'green', 'teal', 'blue', 'amber')):
        m.led(0, -.0898, .190 - i * .024, '-y', .0042, q)
    m.vents(.030, .110, 0, .005, .2352, 9, 'z', rib='#c3c8d2', depth=.002); m.ring(.011, .002, 0, -.0898, .046, '-y', 'Led', n=20, m=5, led='teal')
    for i in range(4):
        m.plug(0, .0880, .065 + i * .030, 'y', 'rj45')
    m.cyl(.0075, .022, 0, .0880, .200, 'y', 'chrome', '#d9b46a', .001, 6); _stub(m, .0036, [(0, .110, .200), (0, .145, .190), (.03, .160, .08), (.08, .150, .006), (.19, .120, .006)]); _stub(m, .0028, [(0, .098, .095), (0, .135, .085), (-.03, .150, .03), (-.09, .140, .005), (-.18, .100, .005)], '#3a7fd0')


def make_net_neighbour(m):
    """A small aerial behind the window, aimed at the neighbours, and the note with the password."""
    m.box(.62, .20, .030, 0, .06, 0, 'oak', '#ffffff', .006, 1)
    for x in (-.29, .29):
        m.box(.040, .050, .52, x, .13, .030, 'plastic', WHITE, .004)
    m.box(.62, .050, .040, 0, .13, .55, 'plastic', WHITE, .004); m.box(.54, .006, .52, 0, .13, .030, 'Glass', b=.001)
    with m.at(-.09, .03, .030):  # panel aerial on a little tripod
        for i in range(3):
            a = math.radians(90 + i * 120); m.bar((0, 0, .09), (math.cos(a) * .075, math.sin(a) * .075, .006), .0045, 'metal', BLACK, 8); m.ball(.007, math.cos(a) * .075, math.sin(a) * .075, .006, 'rubber', n=10)
        m.cyl(.007, .06, 0, 0, .085, mat='metal', c=GALV, n=12)
        with m.at(0, 0, .215, rz=14, rx=-6):
            m.prism(rounded(.17, .17, .025, 5), .026, 0, 0, 0, 'plastic', WHITE, .005, 'y'); m.led(.060, -.0005, -.065, '-y', .003, 'green')
            for i in range(3):
                m.ring(.022 + i * .018, .0016, 0, -.0005, 0, '-y', 'satin', TEAL, 24, 5, arc=100, start=40)
    _stub(m, .0026, [(-.09, .05, .17), (-.06, .07, .10), (.02, .05, .034), (.13, .02, .034), (.30, .01, .034)])
    with m.at(.155, .005, .030, rz=-12):  # cookies for the neighbours
        m.cyl(.060, .010, mat='gloss', c='#3fb6a8', n=32, b=.003)
        for i in range(6):
            a = i * 1.05; m.cyl(.021, .009, math.cos(a) * .030, math.sin(a) * .030, .010 + (i % 2) * .006, mat='fabric', c=('#c98a4a', '#b5713a')[i % 2], n=14, b=.003)
    m.note(.17, .1255, .40, '-y', '#ffe27a', .085, -7)
    for i in range(3):
        m.quad(.050 - i * .010, .005, .168 - i * .004, .1248, .415 - i * .018, '-y', 'paper', c='#56618a', spin=-7)


def make_net_fibre(m):
    """Fibre box on a piece of wall, with yellow fibres in a loop."""
    m.box(.44, .020, .40, 0, .10, 0, 'birch', '#ffffff', .004); m.box(.17, .046, .21, -.085, .066, .13, 'plastic', WHITE, .010, 2); m.box(.125, .003, .070, -.085, .0425, .235, 'glossdark', '#0c0f18', .001)
    for i, q in enumerate(('green', 'green', 'teal', 'blue')):
        m.led(-.130 + i * .030, .0410, .270, '-y', .0036, q)
    m.ring(.030, .0022, -.085, .0410, .190, '-y', 'satin', TEAL, 30, 6); m.ring(.016, .0022, -.085, .0410, .190, '-y', 'satin', TEAL, 24, 6)
    for i in range(3):
        m.plug(-.125 + i * .026, .066, .130, '-z', 'rj45')
    m.box(.100, .032, .125, .120, .073, .215, 'plastic', '#dfe3ea', .008, 2); m.box(.078, .002, .016, .120, .0565, .305, 'satin', AMBER, .001)
    for s in (-1, 1):
        m.box(.010, .014, .024, .120 + s * .016, .073, .192, 'satin', GREEN, .002)
        _stub(m, .0021, [(.120 + s * .016, .073, .192), (.120 + s * .018, .060, .150), (.10 + s * .03, .050, .075), (.02, .045, .045 + s * .008), (-.03, .050, .085), (-.040 + s * .006, .060, .128)], '#f2c832')
    m.ring(.046, .0021, .150, .084, .085, '-y', 'satin', '#f2c832', 36, 6); m.ring(.050, .0021, .148, .080, .087, '-y', 'satin', '#f2c832', 36, 6)
    for a in (0, 120, 240):
        t = math.radians(a); m.box(.010, .020, .006, .150 + math.cos(t) * .048, .080, .085 + math.sin(t) * .048, 'dark', GRAPH, .001)
    _stub(m, .005, [(.19, .078, 0), (.19, .078, .10), (.155, .074, .18), (.145, .074, .215)], '#2b2f3b')


def make_net_mobile(m):
    """Modem for the mobile network with four aerials."""
    m.prism(rounded(.24, .150, .022, 5), .034, 0, 0, .008, 'dark', '#232734', .006); m.prism(rounded(.18, .095, .016, 5), .003, 0, .008, .0415, 'satin', '#2f9d92', .001)
    for i in range(4):  # strength of the signal, in bars
        m.box(.014, .008 + i * .012, .0022, -.033 + i * .022, -.018 + i * .006, .0445, 'Led', b=.0005, led='white' if i < 3 else 'teal')
    for x in (-.095, .095):
        for y in (-.055, .055):
            m.cyl(.012, .008, x, y, 0, mat='rubber', c='#101218', n=14, bottom=True)
    for i, q in enumerate(('green', 'teal', 'blue', 'green', 'amber')):
        m.led(-.060 + i * .030, -.0755, .027, '-y', .0030, q)
    for i, (x, l) in enumerate(((-.095, -14), (-.035, -4), (.035, 4), (.095, 14))):
        _whip(m, x, .080, .024, .21, l)
    m.box(.050, .003, .010, 0, -.0760, .013, 'metal', GALV, .001); m.box(.030, .018, .0014, 0, -.086, .0165, 'satin', '#f4f5fb', .0005); m.quad(.010, .008, .006, -.088, .0181, 'z', 'satin', c='#d9b46a')
    _stub(m, .0026, [(.06, .078, .018), (.08, .11, .014), (.13, .13, .004), (.21, .12, .004)])


def make_net_satellite(m):
    """Flat satellite dish on a tripod; the face looks up and to the front."""
    for i in range(3):
        a = math.radians(-90 + i * 120); x, y = math.cos(a) * .36, math.sin(a) * .36; m.bar((0, 0, .36), (x, y, .020), .014, 'metal', GREY, 12); m.cyl(.045, .016, x, y, 0, mat='rubber', c='#1b1e28', n=20, b=.004, bottom=True); m.bar((0, 0, .15), (x * .58, y * .58, .165), .006, 'metal', GREY, 8)
    m.cyl(.024, .34, 0, 0, .14, mat='metal', c='#dfe3ea', n=22); m.cyl(.036, .055, 0, 0, .46, mat='dark', c=GRAPH, n=24, b=.006)
    with m.at(0, 0, .56, rx=38):
        m.box(.16, .12, .045, 0, 0, -.055, 'dark', GRAPH, .012, 2); m.prism(rounded(.60, .46, .060, 8), .030, 0, 0, -.010, 'plastic', '#eff1f5', .010); m.prism(rounded(.53, .39, .045, 7), .003, 0, 0, .020, 'satin', '#dfe4ec', .002)
        for i in range(7):
            m.quad(.44 - abs(i - 3) * .03, .0028, 0, -.135 + i * .045, .0235, 'z', 'satin', c='#c3cad8')
        m.led(.255, -.195, .0205, 'z', .005, 'green'); m.ring(.022, .0025, -.225, .155, .0235, 'z', 'satin', TEAL, 24, 6)
    _stub(m, .005, [(0, .05, .50), (.03, .09, .38), (.035, .05, .18), (.06, .02, .05), (.14, .05, .007), (.34, .12, .007)])


def make_tool_monitoring(m):
    """Small box that watches everything, with a display and a flashing lamp."""
    s = tex.Canvas(512, 320, '#081019'); s.rect(0, 0, 512, 46, '#12304a'); s.label(20, 15, 200, 16, '#dff6f4', .9, 2); s.circ(482, 23, 11, GREEN)
    for i in range(3):
        s.rect(16, 62 + i * 84, 300, 72, '#0d1a28', 8); s.wave(26, 70 + i * 84, 280, 56, (TEAL, BLUE, AMBER)[i], 3 + i, 6, 4)
    for i in range(6):
        s.rect(332 + (i % 2) * 86, 62 + (i // 2) * 84, 76, 72, (GREEN, GREEN, GREEN, AMBER, GREEN, GREEN)[i], 10); s.rect(350 + (i % 2) * 86, 92 + (i // 2) * 84, 40, 12, '#0a1220', 6)
    m.prism([(-.075, 0), (-.075, .018), (.050, .150), (.085, .150), (.085, 0)], .28, -.14, 0, 0, 'dark', '#262a36', .008, 'x', sharp=20)
    with m.at(0, -.0125, .0840, rx=46.6):
        m.box(.250, .158, .006, 0, 0, -.002, 'glossdark', '#05060a', .003); m.quad(.232, .142, 0, 0, .0045, 'z', 'Screen')
    m.cyl(.026, .012, .095, .066, .150, mat='dark', c=GRAPH, n=24, b=.003); m.lathe([(.021, 0), (.021, .024), (.014, .036), (0, .040)], .095, .066, .162, mat='Led', n=22, led='amber'); _whip(m, -.105, .068, .148, .13, -6)
    for i in range(4):
        m.plug(-.09 + i * .03, .085, .040, 'y', 'rj45'); _stub(m, .0024, [(-.09 + i * .03, .094, .040), (-.09 + i * .03, .13, .030), (-.11 + i * .05, .16, .004), (-.14 + i * .07, .21, .004)], ('#3a7fd0', '#2f9d92', '#d9803a', '#3a7fd0')[i])
    m.look.screen = tex.save('tool_monitoring_screen', s.a, 92)


def make_tool_solar(m):
    """Two panels side by side on a tilted frame with ballast, for a flat roof. The panels face -Y."""
    tilt = 24; W, L = 1.04, 1.28; a = math.radians(tilt)
    for x in (-1.06, 0, 1.06):
        m.box(.045, 1.34, .030, x, .02, 0, 'metal', GALV, .003); m.bar((x, .58, .03), (x, .58, .03 + L * math.sin(a) + .05), .016, 'metal', GALV, 10); m.bar((x, -.1, .03), (x, .58, .46), .009, 'metal', GALV, 8)
    for x in (-.53, .53):
        for y in (-.36, .34):
            m.box(.40, .19, .070, x, y, .006, 'stone', '#b5b2a8', .010, 1)
    with m.at(0, .02, .055 + L / 2 * math.sin(a), rx=tilt):
        for sx in (-1, 1):
            x = sx * (W / 2 + .006); m.box(W, L, .036, x, 0, 0, 'metal', '#2a2e3b', .003); m.quad(W - .03, L - .03, x, 0, .0365, 'z', 'glossdark', c='#f4f5fb')
            for i in range(6):
                for j in range(8):
                    cx = x - W / 2 + .096 + i * .1696; cy = -L / 2 + .092 + j * .1566; m.prism([(cx + px * .0815, cy + py * .0750) for px, py in ((-1, -.82), (-.84, -1), (.84, -1), (1, -.82), (1, .82), (.84, 1), (-.84, 1), (-1, .82))], .0012, 0, 0, .0366, 'gloss', ('#13244f', '#172a5c', '#11204a')[(i * 2 + j) % 3], 0, bottom=False)
                    for q in (-.027, .027):
                        m.quad(.0022, .150, cx + q, cy, .0380, 'z', 'satin', c='#8fa0c8')
        for x in (-1.06, 0, 1.06):
            m.box(.040, .050, .012, x, -L / 2 + .25, .034, 'metal', GALV, .002); m.box(.040, .050, .012, x, L / 2 - .25, .034, 'metal', GALV, .002)
    _stub(m, .006, [(0, .58, .40), (.03, .62, .30), (.03, .64, .05), (.25, .66, .010), (.60, .67, .010)]); m.box(.16, .09, .22, .80, .625, .10, 'plastic', WHITE, .010, 2); m.led(.80, .579, .285, '-y', .006, 'green'); m.box(.10, .003, .045, .80, .579, .215, 'glossdark', '#0c0f18', .001)


def make_tool_batterypack(m):
    """Three flat batteries stacked on a foot, with a converter on top and a strip that shows how full they are."""
    W, D = .66, .24; yb = .06; f = yb - D / 2
    m.box(W - .04, D - .02, .060, 0, yb, 0, 'dark', BLACK, .004)
    for k in range(3):
        z = .062 + k * .322; m.prism(rounded(W, D, .030, 5, 0, yb), .314, 0, 0, z, 'plastic', WHITE, .008); m.box(W - .10, .003, .004, 0, f - .0005, z + .060, 'satin', '#c3c8d2', .001); m.ring(.020, .0030, -W / 2 + .070, f - .001, z + .235, '-y', 'satin', TEAL, 24, 6)
        for s in (-1, 1):
            m.box(.010, .10, .040, s * (W / 2 + .001), yb, z + .235, 'dark', GRAPH, .004)
    m.box(.016, .004, .860, W / 2 - .060, f - .001, .100, 'glossdark', '#0c0f18', .002)
    for i in range(14):
        m.box(.010, .003, .046, W / 2 - .060, f - .0030, .110 + i * .060, 'Led', b=.0008, led='green' if i < 11 else 'off')
    z = 1.030; m.prism(rounded(W, D, .030, 5, 0, yb), .300, 0, 0, z, 'dark', '#262a36', .010); m.box(.22, .004, .120, -.10, f - .001, z + .120, 'glossdark', '#05060a', .003); s = tex.Canvas(512, 288, '#07121c')
    s.ring(130, 144, 92, 28, '#16304a', a0=0, a1=360); s.ring(130, 144, 92, 28, GREEN, a0=0, a1=285); s.rect(104, 112, 52, 70, '#eef2f8', 10); s.rect(118, 100, 24, 14, '#eef2f8', 4)
    for i in range(4):
        s.label(260, 54 + i * 52, 110, 18, '#8f97b5', .9, i); s.rect(390, 54 + i * 52, 96 - i * 16, 18, (AMBER, GREEN, TEAL, BLUE)[i], 8)
    m.quad(.200, .104, -.10, f - .0032, z + .180, '-y', 'Screen'); m.vents(.20, .18, .18, f - .0002, z + .165, 9, '-y', rib='#3a4052')
    for i in range(3):
        _stub(m, .009, [(-.20 + i * .05, yb + .03, z + .30), (-.20 + i * .05, yb + .04, z + .38), (-.20 + i * .05, yb + .085, z + .42), (-.20 + i * .05, yb + .095, z + .50)], ('#d9803a', '#15171f', '#3a7fd0')[i])
    m.look.screen = tex.save('tool_batterypack_screen', s.a, 92)


def make_tool_wifi(m):
    """Round wireless access point against a wall: the back is at y = 0."""
    m.cyl(.095, .012, 0, 0, 0, '-y', 'dark', GRAPH, .002, 48); m.lathe([(.105, .010), (.112, .018), (.110, .030, 1), (.092, .040), (.045, .045), (0, .0455)], 0, 0, 0, '-y', 'plastic', '#f4f5f8', 56, sharp=50); m.ring(.046, .0022, 0, -.0445, 0, '-y', 'Led', n=48, m=6, led='teal')
    for i in range(3):
        m.ring(.010 + i * .009, .0018, 0, -.0455, -.012, '-y', 'satin', '#7884a8', 20, 5, arc=84, start=48)
    m.ball(.0042, 0, -.0455, -.012, 'satin', '#7884a8', 10)


def make_tool_sdwan(m):
    """Desk box that joins several internet lines: three coloured cables in, one out."""
    m.prism(rounded(.32, .20, .018, 5), .050, 0, 0, .010, 'plastic', '#26403c', .006); m.prism(rounded(.30, .18, .012, 4), .004, 0, 0, .060, 'dark', '#1b2c2a', .001)
    for x in (-.13, .13):
        for y in (-.07, .07):
            m.cyl(.012, .010, x, y, 0, mat='rubber', c='#101218', n=14, bottom=True)
    # drawn on top: three lines that come together
    for i, q in enumerate((AMBER, TEAL, BLUE)):
        y = (-1 + i) * .050; m.tube([(-.115, y, .0650), (-.050, y, .0650), (.005, 0, .0650), (.050, 0, .0650)], .0030, 'satin', q, 8, 4); m.cyl(.0090, .004, -.115, y, .0630, mat='satin', c=q, n=18)
    m.cyl(.022, .005, .066, 0, .0630, mat='satin', c='#f4f5fb', n=26, b=.001); m.cyl(.011, .003, .066, 0, .0680, mat='Led', n=20, led='teal')
    for i, q in enumerate(('green', 'green', 'amber', 'green', 'teal', 'blue')):
        m.led(-.115 + i * .022, -.1005, .044, '-y', .0032, q)
    m.ring(.012, .0022, .115, -.1005, .035, '-y', 'Led', n=22, m=5, led='teal')
    for i, q in enumerate(('#e9a23a', '#2fb5a6', '#3a7fd0', '#dfe3ea')):
        x = -.105 + i * .060 + (.03 if i == 3 else 0); m.plug(x, .100, .032, 'y', 'rj45'); _stub(m, .0032, [(x, .110, .034), (x, .145, .030), (x * 1.3, .175, .006), (x * 1.9, .25, .005)], q)


def _mpx(m, c, two):
    """Case for the multiplex box: half a rack wide, 2 units high."""
    W, D, H = .30, .24, .088; s = tex.Canvas(512, 288, '#07121c'); s.rect(0, 0, 512, 42, '#12304a'); s.label(18, 13, 170, 16, '#dff6f4', .9, 4); s.circ(484, 21, 10, GREEN)
    for i in range(40):  # the multiplex spectrum: sound, pilot, stereo and text
        x = i / 39; v = (.85 - x * .8 if x < .25 else .95 if abs(x - .32) < .014 else .75 - abs(x - .60) * 3.2 if .42 < x < .78 else .35 if abs(x - .92) < .03 else .05); v = max(.05, v); s.rect(16 + i * 12.2, 268 - v * 200, 9, v * 200, TEAL if x < .25 else AMBER if x < .36 else BLUE if x < .8 else PINK, 3)
    m.box(W, D, H, 0, 0, .010, 'metal', c, .004, 1); m.box(W + .004, .010, H + .002, 0, -D / 2 - .003, .009, 'dark', '#1b1e28', .003, 1)
    for x in (-.12, .12):
        for y in (-.09, .09):
            m.cyl(.012, .010, x, y, 0, mat='rubber', c='#101218', n=14, bottom=True)
    f = -D / 2 - .0085; m.box(.120, .004, .070, -.075, f, .019, 'glossdark', '#05060a', .002); m.quad(.110, .060, -.075, f - .0024, .054, '-y', 'Screen'); m.knob(.030, f, .054, '-y', .017, .018, '#22242c', TEAL if two else AMBER)
    for i in range(5):
        m.led(.066 + i * .014, f - .0003, .082, '-y', .0030, ('green', 'green', 'green', 'amber', 'offred')[i]); m.led(.066 + i * .014, f - .0003, .068, '-y', .0030, ('green', 'green', 'teal', 'off', 'off')[i])
    for i in range(3):
        m.cyl(.0045, .005, .070 + i * .022, f, .036, '-y', 'satin', (TEAL, '#dfe3ea', CORAL)[i], .001, 14)
    for i in range(3):
        m.plug(-.10 + i * .035, D / 2, .050, 'y', 'bnc')
    m.plug(.04, D / 2, .050, 'y', 'xlr'); m.plug(.09, D / 2, .050, 'y', 'rj45')
    for x in (-.10, -.065):
        _stub(m, .0040, [(x, D / 2 + .016, .050), (x, D / 2 + .05, .046), (x - .04, D / 2 + .09, .007), (x - .12, D / 2 + .13, .006)])
    m.vents(.20, .10, .0, .02, H + .0102, 12, 'z', vertical=True, rib=c); m.look.screen = tex.save('mpx_' + ('sync' if two else 'simple') + '_screen', s.a, 92); return H + .010


def make_mpx_simple(m):
    _mpx(m, '#c3c8d2', False)


def make_mpx_sync(m):
    """The same box with a clock on top that listens to satellites, so that all transmitters run exactly alike."""
    z = _mpx(m, '#3f7f86', True); m.box(.15, .15, .030, -.06, .015, z, 'dark', '#232734', .006, 1)
    for i in range(3):
        m.led(-.10 + i * .020, -.0605, z + .016, '-y', .0030, ('green', 'teal', 'amber')[i])
    m.cyl(.006, .10, .085, .03, z, mat='chrome', c='#c6cbd6', n=14); m.cyl(.030, .006, .085, .03, z, mat='dark', c=GRAPH, n=24); m.lathe([(0, 0), (.036, 0), (.040, .008), (.036, .030), (.020, .046), (0, .050)], .085, .03, z + .095, mat='plastic', c='#f4f5f8', n=32, sharp=50); m.ring(.0385, .0020, .085, .03, z + .104, mat='Led', n=32, m=5, led='teal')


def _clamp(m, z):
    """Two clips round a mast that stands at the origin; what they hold sits in front, at -Y."""
    m.box(.060, .008, .190, 0, -.108, z - .095, 'metal', GALV, .003)
    for q in (-.06, .06):
        m.ring(.036, .006, 0, 0, z + q, mat='metal', c=GALV, n=24, m=6); m.box(.050, .080, .022, 0, -.070, z + q - .011, 'metal', GALV, .003)


def make_extra_locationset(m):
    """Receiver box for reports on location with two aerials, for on a mast."""
    _clamp(m, .20); m.box(.26, .11, .32, 0, -.165, .04, 'plastic', '#f0a13a', .016, 3); m.box(.22, .006, .20, 0, -.221, .10, 'plastic', '#e48f22', .004); m.cyl(.030, .004, 0, -.224, .235, '-y', 'dark', BLACK, .001, 26)
    m.cyl(.0085, .022, 0, -.226, .228, '-y', 'chrome', '#c6cbd6', .002, 16); m.ball(.013, 0, -.252, .228, 'satin', WHITE, 14)
    for i in range(3):
        m.led(-.03 + i * .03, -.2245, .130, '-y', .0042, ('green', 'teal', 'amber')[i])
    for x in (-.090, .090):
        m.cyl(.011, .025, x, -.165, .360, mat='chrome', c='#c6cbd6', n=14); m.lathe([(0, 0), (.012, 0), (.013, .02), (.011, .60), (0, .61)], x, -.165, .382, mat='plastic', c=WHITE, n=16)
    for i in range(3):
        x = -.07 + i * .07; m.cyl(.012, .018, x, -.165, .024, mat='dark', c=BLACK, n=12); _stub(m, .005, [(x, -.165, .026), (x, -.160, -.03), (x * .5, -.09, -.08), (x * .2 + .01, -.045, -.16), (x * .2 + .01, -.045, -.24)])


def make_extra_weather(m):
    """Weather station on an arm: cups for the wind, a vane and a white shelter."""
    _clamp(m, .0); m.bar((0, -.09, 0), (0, -.56, 0), .013, 'metal', GALV, 14); m.bar((0, -.09, -.10), (0, -.34, -.01), .007, 'metal', GALV, 8)
    m.cyl(.011, .16, 0, -.50, 0, mat='metal', c=GALV, n=14); m.cyl(.022, .040, 0, -.50, .155, mat='dark', c=BLACK, n=20, b=.004)
    for i in range(3):
        a = math.radians(i * 120 + 20); x, y = math.cos(a) * .125, math.sin(a) * .125; m.bar((0, -.50, .205), (x, -.50 + y, .205), .0035, 'chrome', '#c6cbd6', 8)
        with m.at(x, -.50 + y, .205, rz=i * 120 + 110):
            m.lathe([(.036, 0), (.0345, .012), (.026, .027), (.012, .034), (0, .036), (0, .033), (.011, .031), (.024, .024), (.032, .011), (.034, 0), (.036, 0)], axis='-y', mat='satin', c='#d8413f', n=22, sharp=50)
    m.cyl(.012, .016, 0, -.50, .195, mat='dark', c=BLACK, n=16)
    m.cyl(.009, .11, 0, -.30, 0, mat='metal', c=GALV, n=12); m.cyl(.015, .022, 0, -.30, .105, mat='dark', c=BLACK, n=16)
    with m.at(0, -.30, .130, rz=35):
        m.bar((-.11, 0, 0), (.12, 0, 0), .0045, 'dark', BLACK, 8); m.prism([(-.17, -.045), (-.10, -.012), (-.10, .012), (-.17, .045), (-.145, 0)], .004, 0, .002, 0, 'satin', '#d8413f', .0006, 'y'); m.lathe([(0, 0), (.010, .004), (.007, .024), (0, .036)], .118, 0, 0, 'x', 'dark', BLACK, 14)
    for i in range(7):
        m.lathe([(.020, .006), (.050, 0), (.053, .003), (.030, .012), (.020, .012)], 0, -.44, -.045 - i * .017, mat='plastic', c='#f4f5f8', n=30, sharp=40)
    m.cyl(.018, .13, 0, -.44, -.165, mat='plastic', c='#dfe3ea', n=18); m.cyl(.034, .012, 0, -.44, -.032, mat='plastic', c='#f4f5f8', n=26, b=.004)


def make_extra_webcam(m):
    """Camera under a dome on an arm, that looks over the town."""
    _clamp(m, .0); m.box(.12, .012, .17, 0, -.112, -.085, 'plastic', WHITE, .005); m.tube([(0, -.115, .030), (0, -.20, .040), (0, -.285, .030), (0, -.300, -.010)], .020, 'plastic', WHITE, 16, 4)
    m.lathe([(0, .075), (.040, .074), (.090, .050), (.100, .020), (.100, 0, 1), (.086, 0), (0, .002)], 0, -.300, -.085, mat='plastic', c='#f4f5f8', n=44, sharp=50); m.ring(.0995, .0035, 0, -.300, -.080, mat='satin', c=TEAL, n=44, m=6)
    m.lathe([(.082, 0), (.078, -.035), (.055, -.066), (.025, -.080), (0, -.083)], 0, -.300, -.085, mat='Glass', n=36)
    with m.at(0, -.300, -.105, rx=-28):
        m.ball(.050, 0, 0, 0, 'dark', '#1b1e28', 26); m.cyl(.026, .022, 0, -.036, 0, '-y', 'dark', BLACK, .003, 28); m.cyl(.018, .003, 0, -.058, 0, '-y', 'glossdark', '#1c2b5a', .001, 24); m.led(.030, -.040, .016, '-y', .0035, 'red')
    for i in range(8):
        a = i * math.pi / 4; m.led(math.cos(a) * .090, -.300 + math.sin(a) * .090, -.0855, '-z', .0035, 'white' if i % 2 else 'off')
