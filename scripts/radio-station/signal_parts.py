"""Everything on the mast: the mast itself, FM antennas and the link dish. Antennas look along -Y; the origin is the axis of the mast."""
import math
from kit import rounded
from studio import CORAL

BLACK = '#14161e'; STEEL = '#c3c8d2'; HALF = .18; GALV = '#d8dce4'


def _bolt(m, x, y, z, axis='z', r=.008, h=.007, c='#aab0bc'):
    m.cyl(r * 1.5, .0018, x, y, z, axis, 'chrome', c, 0, 14); k = {'z': (0, 0, .0018), '-z': (0, 0, -.0018), '-y': (0, -.0018, 0), 'y': (0, .0018, 0), 'x': (.0018, 0, 0), '-x': (-.0018, 0, 0)}[axis]; m.cyl(r, h, x + k[0], y + k[1], z + k[2], axis, 'chrome', c, .0012, 6)


def make_mast(m):
    r = .0195; c = GALV
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * HALF, sy * HALF; m.cyl(r, 1, x, y, 0, mat='galv', c=c, b=0, n=16, top=False)
            for z, ax in ((0, 1), (.990, -1)):
                m.cyl(.040, .010, x, y, z, mat='galv', c=c, b=.0015, n=20, bottom=True)
                for i in range(4):
                    a = math.radians(45 + i * 90); px, py = x + math.cos(a) * .030, y + math.sin(a) * .030
                    if z == 0:
                        _bolt(m, px, py, .010)
                    else:
                        _bolt(m, px, py, .990, '-z')
    d = HALF
    for k in range(4):
        with m.at(rz=k * 90):
            # one side: two cross bars and a zigzag of slanted bars with gusset plates
            for z in (.06, .50, .94):
                m.box(2 * d - .03, .005, .030, 0, -d, z - .015, 'galv', c, .001); m.box(2 * d - .03, .026, .005, 0, -d + .013, z + .010, 'galv', c, .001)
            for z0, s in ((.06, 1), (.50, -1)):
                a = (-d * s, -d - .004, z0); b = (d * s, -d - .004, z0 + .44); m.tube([a, b], .0095, 'galv', c, 10)
            for z, s in ((.06, -1), (.50, 1), (.94, -1)):
                m.box(.075, .006, .075, s * (d - .026), -d - .006, z - .0375, 'galv', c, .002); _bolt(m, s * (d - .035), -d - .009, z + .018, '-y', .007, .006); _bolt(m, s * (d - .035), -d - .009, z - .018, '-y', .007, .006)
    # ladder at the back, feeder cables with clamps inside the front left corner
    for s in (-1, 1):
        m.box(.008, .030, 1, s * .135, d + .075, 0, 'galv', c, 0, skip='z -z')
    for i in range(4):
        z = .125 + i * .25; m.bar((-.135, d + .075, z), (.135, d + .075, z), .0095, 'galv', c, 10)
    for z in (.06, .94):
        for s in (-1, 1):
            m.box(.030, .085, .006, s * .135, d + .040, z + .003, 'galv', c, .001)
    for i, (rr, cc) in enumerate(((.014, '#15171f'), (.014, '#15171f'), (.008, '#2a2e3b'), (.006, '#8d94a4'))):
        m.cyl(rr, 1, -.095 + i * .038, -d + .050, 0, mat='rubber' if i < 3 else 'satin', c=cc, b=0, n=12, top=False)
    for z in (.28, .72):
        m.box(.17, .010, .026, -.045, -d + .070, z, 'galv', c, .002); m.box(.16, .006, .020, -.045, -d + .032, z + .003, 'dark', BLACK, .002)
        for x in (-.114, .022):
            _bolt(m, x, -d + .029, z + .013, '-y', .006, .005)
    for z in (.28, .72):
        m.bar((-d, -d + .070, z + .013), (-.12, -d + .070, z + .013), .006, 'galv', c, 8)
    m.ring(.0245, .006, d, -d, .46, mat='satin', c=CORAL, n=18, m=6); m.ring(.0245, .006, d, -d, .475, mat='satin', c='#f4f5fb', n=18, m=6)


def _mount(m, z=0, span=.10):
    """Two bars against the front of the mast with brackets round its legs."""
    y = -HALF - .028
    for q in (-span, span):
        m.box(2 * HALF + .11, .016, .040, 0, y, z + q - .020, 'galv', GALV, .003)
        for s in (-1, 1):
            x = s * HALF; m.tube([(x - .026, y - .020, z + q), (x - .026, -HALF, z + q), (x - .018, -HALF + .020, z + q), (x, -HALF + .027, z + q), (x + .018, -HALF + .020, z + q), (x + .026, -HALF, z + q), (x + .026, y - .020, z + q)], .0045, 'chrome', '#c6cbd6', 8, 2)
            for o in (-.026, .026):
                _bolt(m, x + o, y - .008, z + q, '-y', .008, .007)
    m.box(.11, .012, 2 * span + .10, 0, y - .013, z - span - .05, 'galv', GALV, .004)
    for x in (-.040, .040):
        for q in (-span, span):
            _bolt(m, x, y - .019, z + q, '-y', .008, .007)
    return y - .019


def _dipole(m, y0, z, reach=.62, half=.70, back=False):
    """Arm from y0 forward with a thick folded dipole, junction box and weather caps."""
    y1 = y0 - reach; m.cyl(.024, reach - .02, 0, y0, z, '-y', 'galv', GALV, .002, 20); m.cyl(.045, .010, 0, y0, z, '-y', 'galv', GALV, .002, 24)
    for a in range(4):
        t = math.radians(45 + a * 90); _bolt(m, math.cos(t) * .034, y0 - .010, z + math.sin(t) * .034, '-y', .0055, .005)
    m.box(.085, .120, .105, 0, y1 + .01, z - .0525, 'plastic', '#e6e8ee', .014, 2); m.box(.060, .004, .080, 0, y1 - .051, z - .040, 'plastic', '#cfd3dc', .004, 1)
    for x in (-.023, .023):
        for q in (-.030, .030):
            m.screw(x, y1 - .053, z + q, '-y', .0035)
    for s in (-1, 1):
        m.cyl(.026, .030, 0, y1 + .01, z + s * .050, 'z' if s > 0 else '-z', 'rubber', '#22252f', .006, 20); m.cyl(.0185, half - .08, 0, y1 + .01, z + s * .078, 'z' if s > 0 else '-z', 'metal', '#dfe2e8', .002, 20); m.cyl(.0205, .030, 0, y1 + .01, z + s * (half - .020), 'z' if s > 0 else '-z', 'satin', CORAL, .007, 20)
        # matching rod beside each half
        m.tube([(0, y1 + .01, z + s * .36), (.0, y1 + .062, z + s * .36), (.0, y1 + .068, z + s * .345), (.0, y1 + .068, z + s * .050)], .0065, 'chrome', '#c6cbd6', 10, 2); m.box(.042, .050, .022, 0, y1 + .012, z + s * .36 - .011, 'galv', GALV, .004, 1); _bolt(m, .021, y1 + .012, z + s * .36, 'x', .005, .005)
    m.plug(0, y1 + .060, z - .030, 'y', 'bnc') if back else None
    return y1


def make_antenna_dipole(m):
    y0 = _mount(m); y1 = _dipole(m, y0, 0)
    m.cable([(.0, y1 + .05, -.052), (.0, y1 + .08, -.085), (.0, y1 + .20, -.055), (.0, y0 - .25, -.040), (.0, y0 - .10, -.045), (-.05, y0 - .03, -.20), (-.080, -HALF - .010, -.40), (-.095, -HALF + .050, -.60)], .0105, n=10)
    for q in (.24, .44):
        m.ring(.031, .0035, 0, y0 - q, -.008, 'y', 'dark', BLACK, 20, 5)


def make_antenna_stacked(m):
    zs = (-1.35, -.45, .45, 1.35); y0 = -.30
    for z in (-.9, .9):
        ym = _mount(m, z)
        for q in (-.10, .10):
            m.box(.10, .060, .050, 0, ym - .020, z + q - .025, 'galv', GALV, .004, 1)
    m.cyl(.038, 3.30, 0, y0, -1.65, mat='galv', c=GALV, n=26, b=.003, bottom=True); m.cyl(.041, .02, 0, y0, 1.65, mat='dark', c=BLACK, n=22, b=.008)
    for z in zs:
        m.cyl(.050, .070, 0, y0, z - .035, mat='galv', c=GALV, n=26, b=.004, bottom=True); y1 = _dipole(m, y0 - .040, z, .52, .41)
        s = 1 if z < 0 else -1; m.cable([(.0, y1 + .05, z - .050), (.0, y1 + .09, z - .085), (.02, y0 - .22, z - .045), (.055, y0 - .03, z - .07 * (1 if abs(z) < 1 else 1)), (.060, y0 - .005, z * .6), (.050, y0 - .045, .12 * (1 if z > 0 else -1) * (1.4 if abs(z) > 1 else 1))], .0085, n=8)
    # power divider in the middle
    m.cyl(.034, .42, .050, y0 - .075, -.21, mat='metal', c='#dfe2e8', n=24, b=.004, bottom=True)
    for z in (-.16, .14):
        m.ring(.036, .005, .050, y0 - .075, z, mat='dark', c=BLACK, n=24, m=6); m.box(.030, .060, .020, .020, y0 - .045, z - .010, 'galv', GALV, .003)
    m.cable([(.050, y0 - .075, -.21), (.050, y0 - .075, -.29), (.030, y0 - .05, -.48), (-.045, y0 + .02, -.70), (-.090, -HALF + .03, -.95), (-.095, -HALF + .050, -1.30)], .0135, n=10)
    for z in (-1.1, -.55, .2, .75, 1.1):
        m.ring(.041, .0035, 0, y0, z, mat='dark', c=BLACK, n=22, m=5)


def make_antenna_beam(m):
    y0 = _mount(m, 0); L = 1.95; m.box(.040, L, .040, 0, y0 - L / 2, -.020, 'metal', '#dfe2e8', .004, 1); m.box(.044, .012, .044, 0, y0 - L - .004, -.022, 'dark', BLACK, .005, 1); m.box(.085, .07, .085, 0, y0 - .035, -.0425, 'galv', GALV, .006, 1)
    for s, half, y in ((0, .78, .16), (1, .70, .55), (2, .64, .98), (3, .60, 1.42), (4, .56, 1.86)):
        Y = y0 - y
        if s == 1:
            m.box(.080, .100, .100, .050, Y, -.050, 'plastic', '#e6e8ee', .012, 2); m.tube([(0, Y, .060), (0, Y, half - .03), (0, Y - .020, half), (0, Y - .045, half), (0, Y - .065, half - .03), (0, Y - .065, -half + .03), (0, Y - .045, -half), (0, Y - .020, -half), (0, Y, -half + .03), (0, Y, -.060)], .0095, 'metal', '#dfe2e8', 12, 4)
            for q in (-1, 1):
                m.cyl(.0145, .030, 0, Y, q * .050, 'z' if q > 0 else '-z', 'rubber', '#22252f', .004, 16)
            for q in (-.52, .52):
                m.box(.010, .080, .014, 0, Y - .032, half * q - .007, 'satin', BLACK, .003)
        else:
            m.cyl(.0095, 2 * half, 0, Y, -half, mat='metal', c='#dfe2e8', n=14, b=.002, bottom=True)
            for q in (-1, 1):
                m.cyl(.0115, .026, 0, Y, q * (half - .020), 'z' if q > 0 else '-z', 'satin', CORAL, .005, 14)
        m.box(.064, .060, .012, 0, Y, .020, 'galv', GALV, .003); m.box(.064, .060, .012, 0, Y, -.032, 'galv', GALV, .003)
        for x in (-.026, .026):
            m.cyl(.0035, .064, x, Y - .018, -.032, mat='chrome', c='#c6cbd6', n=8); _bolt(m, x, Y - .018, .032, 'z', .006, .005)
    # brace back to the mast, and the feeder
    m.tube([(0, y0 - .012, -.34), (0, y0 - .80, -.030)], .011, 'galv', GALV, 12); m.box(.11, .012, .10, 0, -HALF - .041, -.39, 'galv', GALV, .004); m.box(2 * HALF + .09, .014, .036, 0, -HALF - .028, -.36, 'galv', GALV, .003); m.box(.032, .030, .040, 0, y0 - .004, -.36, 'galv', GALV, .004, 1)
    for s in (-1, 1):
        x = s * HALF; m.tube([(x - .026, -HALF - .045, -.342), (x - .026, -HALF, -.342), (x - .018, -HALF + .020, -.342), (x, -HALF + .027, -.342), (x + .018, -HALF + .020, -.342), (x + .026, -HALF, -.342), (x + .026, -HALF - .045, -.342)], .0045, 'chrome', '#c6cbd6', 8, 2)
        for o in (-.026, .026):
            _bolt(m, x + o, -HALF - .035, -.342, '-y', .008, .007)
    m.cable([(.055, y0 - .55, -.050), (.055, y0 - .54, -.085), (.032, y0 - .42, -.040), (.030, y0 - .15, -.036), (.0, y0 - .03, -.12), (-.065, y0 + .0, -.25), (-.090, -HALF + .03, -.45), (-.095, -HALF + .050, -.70)], .0105, n=10)
    for q in (.25, .40):
        m.box(.046, .008, .046, .004, y0 - q, -.024, 'dark', BLACK, .002)


def make_dish(m):
    y0 = _mount(m, 0, .13); R = .45; yc = y0 - .26
    # pivot: pole piece, clamp plates and a turnbuckle for aiming
    m.cyl(.038, .52, 0, y0 - .060, -.26, mat='galv', c=GALV, n=26, b=.003, bottom=True)
    for z in (-.20, .20):
        m.box(.070, .070, .030, 0, y0 - .030, z - .015, 'galv', GALV, .003)
    m.box(.16, .030, .24, 0, y0 - .110, -.12, 'galv', GALV, .006, 1); m.box(.14, .100, .012, 0, y0 - .160, .080, 'galv', GALV, .003); m.box(.14, .100, .012, 0, y0 - .160, -.092, 'galv', GALV, .003)
    for z in (-.075, .075):
        for s in (-1, 1):
            m.tube([(s * .055, y0 - .130, z), (s * .055, y0 - .060, z), (s * .040, y0 - .022, z), (0, y0 - .012, z)], .0055, 'chrome', '#c6cbd6', 8, 2); _bolt(m, s * .055, y0 - .125, z, '-y', .009, .008)
    m.bar((.20, yc + .09, -.10), (.045, y0 - .075, -.20), .008, 'chrome', '#c6cbd6', 10); m.cyl(.014, .05, .125, y0 - .145, -.150, (-.7, .5, -.45), 'chrome', '#aab0bc', .003, 6)
    # the dish: bowl, shroud ring, pale cover bulging out
    m.lathe([(.09, -.085), (.18, -.070), (.30, -.035), (R - .03, .018), (R - .004, .040, 1), (R, .046, 1), (R, .195, 1), (R + .012, .199), (R + .012, .222), (R, .226, 1), (R - .012, .226)], 0, yc, 0, '-y', 'satin', '#dfe2e8', 64, sharp=40)
    m.lathe([(R - .010, .224), (R * .85, .243), (R * .6, .262), (R * .3, .273), (0, .277)], 0, yc, 0, '-y', 'satin', '#f0f1f5', 64, sharp=60)
    for i in range(12):
        a = math.radians(15 + i * 30); x, z = math.cos(a) * (R + .006), math.sin(a) * (R + .006); m.box(.030, .034, .014, x, yc - .211, z - .007, 'chrome', '#c6cbd6', .003, rot=(0, -math.degrees(a), 0))
    for i in range(8):  # ribs on the back
        a = math.radians(i * 45 + 22.5); C, S = math.cos(a), math.sin(a); m.tube([(C * .09, yc + .088, S * .09), (C * .24, yc + .060, S * .24), (C * (R - .04), yc - .006, S * (R - .04))], .009, 'galv', GALV, 8, 3)
    # printed mark on the cover: three waves
    for i, r in enumerate((.055, .095, .135)):
        m.ring(r, .006, 0, yc - .2755 + .0005 * i, -.06, '-y', 'satin', (CORAL, '#2b5f7a', '#2b5f7a')[i], 24, 5, arc=90, start=45)
    m.cyl(.018, .004, 0, yc - .2745, -.06, '-y', 'satin', CORAL, .002, 24)
    # radio unit behind with cooling fins, status light and two cables
    with m.at(0, yc + .100, 0):
        m.cyl(.085, .030, 0, .012, 0, '-y', 'galv', GALV, .004, 30)
    with m.at(-.215, yc + .125, .02):
        m.box(.20, .070, .24, 0, 0, -.12, 'plastic', '#e6e8ee', .012, 2); m.box(.06, .05, .05, .12, .0, -.02, 'galv', GALV, .003)
        for i in range(9):
            m.box(.004, .026, .20, -.080 + i * .020, .046, -.10, 'metal', '#dfe2e8', .001)
        m.led(.07, .0355, .105, 'y', .004, 'green')
        for i, x in enumerate((-.05, .03)):
            m.cyl(.011, .022, x, 0, -.120, '-z', 'chrome', '#c6cbd6', .002, 14); m.cable([(x, 0, -.140), (x + .01, .01, -.21), (x + .07, .05, -.31), (.13 + i * .02, .17, -.42), (.12 + i * .03, -yc - .125 - HALF + .05, -.60)], .0068 - .0015 * i, '#15171f', 8)
