"""What the newsroom gets its news with: the tip line, the press agency, a phone for reports, a press card and the board for election night."""
import math
import tex
from kit import rounded
from studio import TEAL, CORAL, AMBER, PINK, BLUE, GREEN
from tech import BLACK, GRAPH, STEEL

WHITE = '#eceef3'; RED = '#d8323a'; DEEP = '#a8202a'


def make_news_tipline(m):
    """The red telephone: a heavy old one with a dial, a coiled cord and a lamp that is lit when somebody calls."""
    m.prism(rounded(.215, .190, .030, 6), .012, 0, 0, 0, 'rubber', BLACK, .003); m.prism(rounded(.210, .185, .034, 6), .034, 0, 0, .008, 'gloss', RED, .010, 'z')
    with m.at(0, .012, .040):
        m.lathe([(0, .068), (.050, .067), (.064, .058), (.076, .030), (.090, 0)], mat='gloss', c=RED, n=48, sharp=40)
    # the dial leans to the front
    with m.at(0, -.058, .066, rx=42):
        m.cyl(.054, .050, 0, 0, -.050, mat='gloss', c=RED, n=44, b=.002); m.cyl(.050, .010, 0, 0, 0, mat='gloss', c=DEEP, n=44, b=.003); m.cyl(.046, .004, 0, 0, .010, mat='satin', c='#f4efe2', n=44, b=.001); m.cyl(.044, .0035, 0, 0, .0145, mat='chrome', c='#c6cbd6', n=44, b=.001)
        for i in range(10):
            a = math.radians(-50 + i * 28); m.cyl(.0062, .0012, math.cos(a) * .033, math.sin(a) * .033, .0180, mat='dark', c=BLACK, n=14)
        m.cyl(.016, .003, 0, 0, .0178, mat='satin', c='#f4efe2', n=26, b=.001); m.bar((.030, -.032, .020), (.046, -.038, .020), .0022, 'chrome', '#c6cbd6', 8)
    # cradle and receiver
    for x in (-.052, .052):
        m.box(.020, .060, .030, x, .030, .088, 'gloss', RED, .007, 2)
    m.tube([(-.114, .030, .116), (-.105, .030, .128), (-.060, .030, .146), (0, .030, .152), (.060, .030, .146), (.105, .030, .128), (.114, .030, .116)], .0155, 'gloss', RED, 18, 5)
    for x in (-.108, .108):
        m.lathe([(0, 0), (.027, 0), (.031, .006), (.029, .020), (.016, .036), (0, .038)], x, .030, .098, mat='gloss', c=RED, n=32); m.cyl(.022, .002, x, .030, .0965, mat='dark', c=BLACK, n=26)
    pts = []
    for i in range(90):
        t = i / 89; a = i * .95; x = -.112 - .050 * math.sin(t * math.pi); y = .030 - t * .060; z = .096 * (1 - t) ** 1.6 + .016; pts.append((x + math.cos(a) * .0075, y + math.sin(a) * .0075, z))
    m.tube(pts, .0024, 'rubber', DEEP, 6, 1)
    m.cyl(.011, .004, .078, -.070, .041, mat='chrome', c='#c6cbd6', n=20); m.ball(.0095, .078, -.070, .046, 'Led', n=16, led='amber')
    m.note(-.066, -.0935, .024, '-y', '#ffe27a', .030, 4)


def make_news_agency(m):
    """Receiver of the press agency: a display with headlines, and a roll of paper that never stops."""
    s = tex.Canvas(512, 288, '#0b1424')
    for i in range(6):
        s.rect(18, 20 + i * 42, 62, 24, ('#e0484f', '#2fb5a6', '#2fb5a6', '#e9a23a', '#2fb5a6', '#3a7fd0')[i]); s.rect(94, 20 + i * 42, 300 + (i * 67) % 100, 9, '#f4f5fb'); s.rect(94, 36 + i * 42, 220 + (i * 91) % 150, 7, '#7f8cab')
    m.prism(rounded(.34, .25, .022, 5), .085, 0, 0, .010, 'plastic', '#2b3040', .008); m.prism(rounded(.32, .23, .016, 5), .004, 0, 0, .095, 'dark', GRAPH, .001)
    for x in (-.14, .14):
        for y in (-.095, .095):
            m.cyl(.013, .010, x, y, 0, mat='rubber', c='#101218', n=14, bottom=True)
    with m.at(-.065, -.090, .100, rx=62):
        m.box(.190, .118, .010, 0, .052, -.005, 'plastic', '#20242f', .004, 1); m.quad(.174, .098, 0, .052, .0056, 'z', 'Screen')
    # paper roll in a cradle, with the strip that comes out at the front
    for x in (.050, .146):
        m.prism([(-.040, 0), (.040, 0), (.018, .070), (-.018, .070)], .007, x, .045, .098, 'metal', STEEL, .002, 'x')
    m.cyl(.040, .078, .0605, .045, .150, 'x', 'paper', '#f6f3ea', .001, 40); m.cyl(.008, .110, .044, .045, .150, 'x', 'metal', STEEL, .001, 14)
    strip = [(.045, .150 + .040), (.000, .176), (-.045, .132), (-.085, .118), (-.128, .106), (-.160, .070), (-.172, .030), (-.200, .006), (-.250, .003)]
    for (y0, z0), (y1, z1) in zip(strip, strip[1:]):
        with m.at(.0995, (y0 + y1) / 2, (z0 + z1) / 2, rx=math.degrees(math.atan2(z0 - z1, y0 - y1))):
            m.box(.072, math.hypot(y1 - y0, z1 - z0) + .002, .0012, 0, 0, 0, 'paper', '#f6f3ea', 0)
    for i in range(3):
        m.quad(.050 - i * .010, .004, .0975, -.212 - i * .012, .0082 - i * .0012, 'z', 'paper', c='#3b4359')
    m.box(.090, .016, .020, .0995, -.062, .099, 'dark', BLACK, .003)
    for i, q in enumerate(('green', 'teal', 'amber')):
        m.led(-.140 + i * .020, -.1255, .040, '-y', .0036, q)
    m.ring(.012, .0022, .140, -.1255, .045, '-y', 'Led', n=22, m=5, led='teal'); m.vents(.10, .030, .01, -.1252, .045, 7, '-y', rib='#3c4258', depth=.002)
    m.tube([(.10, .125, .04), (.11, .17, .03), (.18, .20, .006), (.27, .19, .006)], .0036, 'rubber', BLACK, 8, 4); m.look.screen = tex.save('news_agency_screen', s.a, 92)


def make_news_phonekit(m):
    """Phone in a grip with two handles, a microphone with a foam cap and a small lamp: everything a reporter needs in one bag."""
    s = tex.Canvas(512, 256, '#274a6b')
    s.rect(0, 120, 512, 60, '#3a7f86'); s.rect(0, 180, 512, 76, '#d9b46a'); s.rect(60, 60, 90, 120, '#b5533c'); s.rect(170, 84, 70, 96, '#e8e2d2'); s.rect(360, 40, 26, 140, '#f4f5fb'); s.rect(356, 30, 34, 22, '#e0484f'); s.rect(14, 14, 74, 24, '#e0484f'); s.rect(424, 96, 60, 60, '#f4f5fb'); s.rect(300, 214, 190, 12, '#f4f5fb')
    z = .20
    # frame and handles
    m.box(.225, .016, .008, 0, 0, z - .052, 'dark', GRAPH, .003); m.box(.225, .016, .008, 0, 0, z + .046, 'dark', GRAPH, .003)
    for q in (-1, 1):
        m.tube([(q * .108, 0, z + .050), (q * .132, 0, z + .046), (q * .142, 0, z + .010), (q * .140, 0, z - .060), (q * .126, 0, z - .078), (q * .104, 0, z - .050)], .0085, 'dark', GRAPH, 12, 4); m.tube([(q * .1425, 0, z + .022), (q * .1435, 0, z - .015), (q * .1405, 0, z - .052)], .0140, 'rubber', '#2fb5a6', 16, 3)
    with m.at(0, 0, z - .001):
        m.prism(rounded(.166, .080, .011, 5), .009, 0, .0045, 0, 'metal', '#3c4258', .003, 'y'); m.quad(.156, .071, 0, -.0048, 0, '-y', 'Screen'); m.cyl(.0075, .003, -.060, .0045, .022, 'y', 'glossdark', '#05060a', .001, 20); m.cyl(.0075, .003, -.042, .0045, .022, 'y', 'glossdark', '#05060a', .001, 20)
    # microphone on top and a lamp next to it
    m.box(.040, .018, .010, -.040, 0, z + .050, 'chrome', '#c6cbd6', .002); m.cyl(.0055, .022, -.040, 0, z + .058, mat='dark', c=BLACK, n=14); m.cyl(.0085, .050, -.040, .020, z + .088, '-y', 'dark', BLACK, .001, 18)
    m.lathe([(0, 0), (.018, .002), (.023, .016), (.022, .052), (.014, .068), (0, .072)], -.040, -.018, z + .088, axis='-y', mat='fabric', c=CORAL, n=30)
    m.box(.040, .018, .010, .050, 0, z + .050, 'chrome', '#c6cbd6', .002); m.box(.058, .016, .038, .050, 0, z + .062, 'dark', GRAPH, .004, 1)
    for i in range(4):
        for j in range(2):
            m.led(.032 + i * .012, -.0086, z + .074 + j * .014, '-y', .0036, 'white')
    # a small tripod below
    m.cyl(.011, .030, 0, 0, z - .084, mat='dark', c=BLACK, n=18); m.ball(.013, 0, 0, z - .092, 'chrome', '#c6cbd6', 18)
    for i in range(3):
        a = math.radians(90 + i * 120); m.bar((math.cos(a) * .006, math.sin(a) * .006, z - .096), (math.cos(a) * .082, math.sin(a) * .082, .006), .0060, 'dark', GRAPH, 10); m.ball(.0080, math.cos(a) * .082, math.sin(a) * .082, .008, 'rubber', n=12)
    m.look.screen = tex.save('news_phonekit_screen', s.a, 92)


def make_news_correspondent(m):
    """A press card on a ribbon, a notebook full of news from the street, and a pen."""
    with m.at(.030, .010, 0, rz=-9):
        m.box(.150, .210, .004, 0, 0, 0, 'matte', '#2f6f8f', .002); m.box(.142, .204, .014, .001, 0, .004, 'paper', '#f6f3ea', .001); m.box(.150, .210, .003, 0, 0, .018, 'matte', '#2f6f8f', .0015); m.box(.010, .212, .0240, .056, 0, -.0005, 'rubber', CORAL, .001)
        for i in range(11):
            m.ring(.0085, .0013, -.072, -.090 + i * .018, .011, 'y', 'chrome', '#c6cbd6', 16, 5)
    with m.at(-.050, -.055, .0225, rz=14, rx=3):
        m.prism(rounded(.090, .125, .010, 5), .003, 0, 0, 0, 'gloss', '#f4f5fb', .001); m.quad(.084, .026, 0, .044, .0032, 'z', 'satin', c=CORAL); m.quad(.034, .042, -.021, .002, .0032, 'z', 'satin', c='#9fc4d6'); m.cyl(.0085, .0006, -.021, .009, .0032, mat='satin', c='#e0a884', n=20); m.prism([(-.0135, -.0180), (.0135, -.0180), (.0100, -.0050), (-.0100, -.0050)], .0006, -.021, 0, .0032, 'satin', '#3a4052', 0)
        for i in range(4):
            m.quad(.032 - (i % 2) * .010, .0045, .020 - (i % 2) * .005, .016 - i * .012, .0032, 'z', 'satin', c='#56618a')
        m.quad(.070, .005, 0, -.046, .0032, 'z', 'satin', c=TEAL); m.box(.014, .010, .003, 0, .064, .0015, 'chrome', '#c6cbd6', .001)
    for q in (-1, 1):
        m.tube([(-.066, .008, .030), (-.066 + q * .030, .070, .026), (-.040 + q * .075, .130, .012 if q < 0 else .028), (-.020 + q * .030, .165, .006), (.0, .172, .004)], .0036, 'fabric', TEAL, 6, 4)
    m.bar((.085, -.105, .0285), (.050, .035, .0285), .0050, 'satin', '#1c2b5a', 14); m.bar((.050, .035, .0285), (.0462, .050, .0285), .0030, 'chrome', '#c6cbd6', 12); m.bar((.0855, -.107, .0285), (.0875, -.115, .0285), .0052, 'chrome', '#c6cbd6', 14)


def make_news_election(m):
    """Results board for election night: a large screen with bars on a stand, and a ballot box with a red pencil."""
    s = tex.Canvas(1024, 576, '#101a30'); cols = (CORAL, TEAL, AMBER, BLUE, GREEN, PINK, '#8d97a6')
    for i, h in enumerate((330, 270, 236, 190, 128, 90, 60)):
        x = 70 + i * 132; s.rect(x, 470 - h, 88, h, cols[i]); s.rect(x + 14, 486, 60, 14, '#f4f5fb'); s.rect(x + 20, 508, 48, 8, '#7f8cab'); s.rect(x + 22, 442 - h, 44, 16, '#f4f5fb')
    s.rect(40, 470, 944, 4, '#f4f5fb'); s.rect(40, 28, 300, 22, '#f4f5fb'); s.rect(40, 60, 190, 12, '#7f8cab'); s.rect(880, 28, 104, 30, '#e0484f')
    m.box(1.42, .050, .82, 0, .10, .82, 'dark', GRAPH, .012, 2); m.quad(1.36, .765, 0, .0745, 1.23, '-y', 'Screen')
    for x in (-.50, .50):
        m.bar((x, .14, .06), (x, .14, 1.20), .022, 'metal', STEEL, 16); m.bar((x, -.24, .035), (x, .42, .035), .020, 'metal', STEEL, 14)
        for y in (-.24, .42):
            m.cyl(.035, .034, x, y, 0, mat='rubber', c=BLACK, n=18, bottom=True)
    m.bar((-.50, .14, .40), (.50, .14, .40), .014, 'metal', STEEL, 12)
    # ballot box
    with m.at(.34, -.30, 0, rz=-14):
        m.box(.36, .30, .44, 0, 0, .010, 'plastic', '#3a6fb0', .014, 2); m.box(.39, .33, .035, 0, 0, .445, 'plastic', '#2c568c', .010, 1); m.box(.20, .018, .004, 0, 0, .4785, 'dark', BLACK, .001); m.box(.150, .002, .100, .01, .0, .470, 'paper', '#f6f3ea', .0005); m.box(.22, .004, .15, 0, -.1515, .18, 'satin', WHITE, .002)
        for i in range(3):
            m.box(.022, .002, .022, -.075, -.1545, .285 - i * .038, 'satin', CORAL if i == 1 else '#c3c8d2', .001); m.box(.110, .002, .010, .010, -.1545, .291 - i * .038, 'satin', '#56618a', .001)
        m.bar((.08, -.12, .486), (.19, -.09, .486), .0055, 'satin', RED, 12); m.bar((.19, -.09, .486), (.205, -.086, .486), .003, 'oak', '#ffffff', 10)
    m.look.screen = tex.save('news_election_screen', s.a, 92)
