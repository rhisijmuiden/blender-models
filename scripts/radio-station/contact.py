"""Contact with listeners and the other station: the studio telephone, the crate with request records, the chart trophy, the delay button and the lighthouse of the rival."""
import math
import tex
from kit import rounded
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN
from tech import BLACK, GRAPH, STEEL

WHITE = '#eceef3'; RED = '#d8323a'; GOLD = '#e2b04a'


def region(x, y, w, h, W, H):
    return (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)


def make_contact_phone(m):
    """Studio telephone: a sloping desk unit with a receiver, a display with callers that wait, and rows of lit line buttons."""
    s = tex.Canvas(512, 288, '#0b1424')
    for i, c in enumerate((GREEN, AMBER, AMBER, CORAL)):
        y = 20 + i * 66; s.rect(16, y, 480, 54, '#16223c', 10); s.circ(48, y + 27, 13, c); s.label(80, y + 10, 190 + i * 18, 16, '#f4f5fb', .95, i); s.label(80, y + 33, 130, 10, '#7f8cab', .9, i + 7); s.wave(330, y + 10, 150, 34, c, i + 2)
    m.look.screen = tex.save('contact_phone', s.a, 90)
    m.prism(rounded(.330, .230, .022, 6), .016, 0, 0, 0, 'rubber', BLACK, .003)
    with m.at(0, 0, .037, rx=14):
        m.prism(rounded(.322, .226, .020, 6), .034, 0, 0, -.010, 'plastic', '#2b3042', .006)
        m.box(.150, .096, .006, .066, .046, .0235, 'dark', BLACK, .003); m.quad(.140, .084, .066, .046, .0300, 'z', 'Screen')
        for r in range(3):
            for c in range(4):
                x = .012 + c * .036; y = -.026 - r * .029; m.box(.030, .022, .010, x, y, .0235, 'satin', '#3a4157', .003, 1); led = ('green', 'amber', 'amber', 'red', 'teal', 'teal', 'off', 'off', 'off', 'teal', 'off', 'off')[r * 4 + c]; m.box(.018, .004, .0012, x, y + .005, .0333, 'Led', led=led) if led != 'off' else m.box(.018, .004, .0012, x, y + .005, .0333, 'satin', '#5a627c', .0003)
        # receiver on the left
        for y in (-.072, .072):
            m.box(.050, .034, .010, -.108, y, .0235, 'dark', '#4a5068', .004)
        m.tube([(-.108, -.084, .046), (-.108, -.066, .058), (-.108, -.030, .068), (-.108, .030, .068), (-.108, .066, .058), (-.108, .084, .046)], .0145, 'satin', CORAL, 18, 5)
        for y in (-.078, .078):
            m.lathe([(0, 0), (.024, 0), (.027, .006), (.024, .018), (.012, .028), (0, .030)], -.108, y, .030, mat='satin', c=CORAL, n=30)
    pts = []
    for i in range(110):
        t = i / 109; a = i * .95; x = -.162 - .034 * math.sin(t * math.pi); y = -.078 + t * .150; z = .030 + .004 * math.sin(a * .1); pts.append((x + math.cos(a) * .0070, y, z + math.sin(a) * .0070))
    m.tube(pts, .0022, 'rubber', '#a8434a', 6, 1)


def make_contact_requests(m):
    """Birch crate with records and a bundle of request cards with a heart."""
    W, D, H = .36, .28, .17
    m.box(W, D, .012, 0, 0, .010, 'birch', '#ffffff', .002)
    for y in (-D / 2 + .006, D / 2 - .006):
        for z in (.022, .090):
            m.box(W, .012, .058, 0, y, z, 'birch', '#ffffff', .003)
    for x in (-W / 2 + .006, W / 2 - .006):
        for z in (.022, .090):
            m.box(.012, D - .024, .058, x, 0, z, 'birch', '#ffffff', .003)
    for x in (-W / 2 + .020, W / 2 - .020):
        for y in (-D / 2 + .020, D / 2 - .020):
            m.box(.016, .016, .130, x, y, .020, 'birch', '#e8d2a8', .002); m.cyl(.011, .010, x, y, 0, mat='rubber', c=BLACK, n=14)
    # sleeves, each with its own picture
    cols = (('#ff6f61', '#7a2f5a'), ('#3fe0d0', '#1d5570'), ('#f2b632', '#a8432a'), ('#8f6bff', '#2b2f7a'), ('#f4efe2', '#c9b48a'), ('#ff6fb5', '#5a2f8a'), ('#57c98a', '#1f5a4a'), ('#4da3ff', '#26307a'))
    c = tex.Canvas(1024, 512, '#ffffff')
    for i, (a, b) in enumerate(cols):
        x, y = (i % 4) * 256, (i // 4) * 256; c.grad(x, y, 256, 256, a, b)
        if i % 3 == 0:
            [c.ring(x + 128, y + 120, 30 + k * 24, 9, '#ffffff', .9 - k * .22) for k in range(3)]
        elif i % 3 == 1:
            c.circ(x + 128, y + 104, 62, '#ffffff', .85); c.rect(x + 40, y + 150, 176, 12, b)
        else:
            [c.rect(x + 46 + k * 44, y + 60 + (k * 37) % 50, 26, 120 - (k * 37) % 50, '#ffffff', 6, .85) for k in range(4)]
        c.label(x + 34, y + 212, 150, 20, '#ffffff', .95, i)
    for i in range(8):
        y = -.098 + i * .028
        with m.at(-.004 + (i % 3) * .004, y, .024, rx=-7 + i * 1.5):
            m.box(.300, .006, .236 - (i % 2) * .006, 0, 0, 0, 'paper', '#f2efe6', .0008); m.quad(.298, .232 - (i % 2) * .006, 0, -.0032, .118 - (i % 2) * .003, '-y', 'art', region((i % 4) * 256, (i // 4) * 256, 256, 256, 1024, 512))
    m.look.art = tex.save('contact_requests', c.a, 92)
    # a record that sticks out
    with m.at(.030, .126, .060, rx=-4):
        m.cyl(.140, .003, 0, 0, .125, '-y', 'glossdark', '#3a3d4a', n=64, b=.0006); m.cyl(.046, .0036, 0, -.0002, .125, '-y', 'satin', CORAL, n=40); m.cyl(.006, .004, 0, -.0004, .125, '-y', 'dark', BLACK, n=14)
    # request cards at the front, pinned to the crate
    for x, z, r, col in ((-.085, .075, 7, '#ffe27a'), (.0, .070, -5, '#f4f5fb'), (.085, .078, 4, '#ffc2dc')):
        with m.at(x, -D / 2 - .001, z, ry=r):
            m.box(.070, .0016, .060, 0, 0, -.030, 'paper', col, .0003)
            for k in range(3):
                m.box(.044 - k * .008, .0008, .0036, -.006, -.0010, .008 - k * .011, 'matte', '#5a627c', .0001)
            m.ball(.0055, 0, -.003, .024, 'gloss', RED, n=14)


def make_contact_chart(m):
    """Trophy of the chart: a golden record on a stand, with a one, a two and a three in steps in front."""
    m.prism(rounded(.300, .170, .022, 6), .020, 0, 0, 0, 'walnut', '#ffffff', .004); m.prism(rounded(.270, .140, .016, 6), .010, 0, 0, .020, 'satin', '#26304c', .003)
    with m.at(0, .040, .030):
        m.box(.030, .016, .060, 0, 0, 0, 'chrome', '#e6c77a', .003)
        m.cyl(.110, .006, 0, 0, .160, '-y', 'chrome', GOLD, n=72, b=.0016)
        for r in (.100, .088, .076, .064, .052):
            m.ring(r, .0011, 0, -.0032, .160, '-y', 'chrome', '#b9822e', 64, 6); m.ring(r, .0011, 0, .0092, .160, '-y', 'chrome', '#b9822e', 64, 6) if False else None
        m.cyl(.038, .008, 0, 0, .160, '-y', 'satin', CORAL, n=44, b=.001); m.cyl(.007, .010, 0, 0, .160, '-y', 'dark', BLACK, n=16)
        # laurel: two branches with leaves
        for side in (-1, 1):
            m.tube([(side * math.sin(math.radians(a)) * .128, 0, .160 - math.cos(math.radians(a)) * .128) for a in range(8, 150, 10)], .0026, 'chrome', '#c9952f', 8, 2)
            for a in range(22, 152, 14):
                q = math.radians(a)
                with m.at(side * math.sin(q) * .136, 0, .160 - math.cos(q) * .136, ry=-side * (a - 62)):
                    m.ball(.0105, 0, 0, 0, 'chrome', GOLD, n=12)
    # steps with their number in lit strokes
    for x, h, n in ((0, .052, 1), (-.082, .036, 2), (.082, .024, 3)):
        m.box(.078, .052, h, x, -.036, .030, 'satin', ('#3fb8ac', '#4a5578', '#4a5578')[n - 1], .004, 1)
        for k in range(n):
            m.box(.0055, .0016, h * .5, x + (k - (n - 1) / 2) * .012, -.0628, .030 + h * .25, 'Glow')
    for x, c, z in ((0, AMBER, .082), (-.082, PINK, .066), (.082, BLUE, .054)):
        m.cyl(.020, .0022, x, -.036, z, mat='glossdark', c='#3a3d4a', n=32); m.cyl(.0075, .0028, x, -.036, z, mat='satin', c=c, n=20)


def make_contact_delay(m):
    """The delay button: a large red one on a yellow and black box, with the seconds on a display."""
    s = tex.Canvas(256, 128, '#160a0c')
    P = dict(a=(0, 0, 56, 11), b=(45, 0, 11, 50), c=(45, 48, 11, 50), d=(0, 87, 56, 11), e=(0, 48, 11, 50), f=(0, 0, 11, 50), g=(0, 43, 56, 11))
    for x, segs in ((34, 'abcdef'), (116, 'abcdfg')):
        for k in segs:
            q = P[k]; s.rect(x + q[0], 15 + q[1], q[2], q[3], '#ff6a5f', 5)
    s.ring(212, 64, 24, 7, '#ff6a5f', 1, -90, 150); s.circ(212, 64, 5, '#ff6a5f'); m.look.screen = tex.save('contact_delay', s.a, 92)
    m.prism(rounded(.170, .150, .018, 6), .050, 0, 0, .006, 'satin', '#f2b632', .006)
    for x in (-.060, .060):
        for y in (-.050, .050):
            m.cyl(.011, .008, x, y, 0, mat='rubber', c=BLACK, n=16)
    for i in range(7):
        m.box(.012, .0012, .012, -.066 + i * .022, -.0752, .012, 'dark', BLACK, .0002)
    m.cyl(.058, .010, 0, .012, .055, mat='dark', c='#4a4f60', n=48, b=.003); m.cyl(.050, .004, 0, .012, .064, mat='chrome', c='#d6dae2', n=48, b=.001)
    m.lathe([(0, 0), (.044, 0), (.045, .012), (.042, .022), (.030, .030), (0, .034)], 0, .012, .066, mat='gloss', c=RED, n=52, sharp=50)
    m.box(.066, .003, .024, 0, -.0745, .027, 'dark', BLACK, .001); m.quad(.058, .018, 0, -.0765, .039, '-y', 'Screen')


def make_rival_station(m):
    """The rival: a red and white lighthouse that sends radio waves instead of light, on a rock with a small studio."""
    # rock
    m.lathe([(0, 0), (.215, 0), (.222, .018), (.196, .046), (.150, .062), (0, .066)], mat='stone', c='#8f95a6', n=11, sharp=20)
    for x, y, r in ((-.165, -.085, .040), (.150, -.110, .034), (.175, .060, .044), (-.120, .140, .036)):
        m.ball(r, x, y, r * .98, 'stone', '#7c8294', n=9)
    # tower in bands
    R = lambda z: .070 - z * .075
    for i in range(6):
        a, b = i * .062, (i + 1) * .062; m.lathe([(R(a), a), (R(b), b)], 0, .020, .060, mat='satin', c=(RED, WHITE)[i % 2], n=44, sharp=60)
    for i, z in enumerate((.110, .205, .300)):
        m.box(.016, .006, .026, 0, .020 - R(z - .047) - .0005, z, 'Glow', b=.001)
    m.prism(rounded(.032, .010, .003, 4, 0, .020 - .0685), .048, 0, 0, .060, 'walnut', '#ffffff', .002)
    # gallery, lamp room and roof
    m.cyl(.064, .010, 0, .020, .432, mat='dark', c='#5a6078', n=44, b=.003)
    for i in range(16):
        a = i * math.tau / 16; m.cyl(.0016, .026, math.cos(a) * .059, .020 + math.sin(a) * .059, .442, mat='dark', c='#5a6078', n=8)
    m.ring(.059, .0022, 0, .020, .469, 'z', 'dark', '#5a6078', 44, 8)
    m.cyl(.034, .050, 0, .020, .442, mat='Glow', n=36)
    for i in range(8):
        a = i * math.tau / 8; m.cyl(.0024, .052, math.cos(a) * .0355, .020 + math.sin(a) * .0355, .442, mat='dark', c=BLACK, n=8)
    m.lathe([(.046, 0), (.047, .006), (.026, .026), (.006, .036), (0, .037)], 0, .020, .493, mat='gloss', c=RED, n=40, sharp=50)
    # the mast with waves
    m.cyl(.0036, .070, 0, .020, .526, mat='chrome', c='#d6dae2', n=12); m.ball(.0085, 0, .020, .600, 'Led', n=16, led='red')
    for side in (0, 180):
        for k in range(3):
            m.ring(.030 + k * .022, .0036, 0, .020, .600, '-y', 'satin', (CORAL, CORAL, CORAL)[k], 20, 8, arc=70, start=side - 35)
    # small studio with a satellite dish
    m.box(.120, .090, .062, .108, -.030, .052, 'satin', WHITE, .004, 1); m.box(.132, .102, .008, .108, -.030, .114, 'satin', RED, .003); m.box(.060, .004, .026, .096, -.0755, .074, 'Glow', b=.001); m.box(.022, .004, .044, .148, -.0755, .054, 'walnut', '#ffffff', .001)
    m.cyl(.003, .030, .130, -.020, .122, mat='chrome', c='#d6dae2', n=10)
    with m.at(.130, -.022, .156, rx=52):
        m.lathe([(0, 0), (.014, .002), (.026, .008), (.033, .016), (.032, .017), (.025, .010), (.013, .004), (0, .002)], mat='satin', c='#f4f5fb', n=32); m.cyl(.0016, .024, 0, 0, .002, mat='chrome', c='#d6dae2', n=8); m.ball(.004, 0, 0, .027, 'dark', BLACK, n=10)
