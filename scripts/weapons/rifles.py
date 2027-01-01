"""Sniper rifles: six frames, and the parts that go on them. Own designs, no brand or model names.
build(frame, scope, magazine, muzzle) makes one rifle; every object carries o['grp'] (Body, Bolt, Scope, Magazine, Suppressor).
Muzzle +X, up +Z, right side -Y, 1 unit = 10 cm. The bore is the X axis, the top rail sits at z .20."""
import bpy, math
from mathutils import Vector as V, Matrix
import rifle as r, gunkit as k
from gunkit import M, T, R, ext, box, lathe, loft, smooth, sweep, prism, chamfer, cut, cut_join, capsule, bevel, text, side_text, round_text, bolt_head, rail, moved, now, cartridge
FRAMES = ('chassis', 'classic', 'thumb', 'heavy', 'semi', 'bull'); SCOPES = ('long', 'compact', 'night', 'field'); MAGS = ('standard', 'short', 'long'); MUZZLES = ('suppressor', 'wrapped', 'stubby', 'brake')
DEFAULT = {'chassis': ('long', 'standard', 'suppressor'), 'classic': ('field', None, 'stubby'), 'thumb': ('long', 'standard', 'brake'), 'heavy': ('long', 'long', 'brake'), 'semi': ('compact', 'long', 'suppressor'), 'bull': ('field', 'long', 'stubby')}
SZ = .78      # scope axis above the bore
def group(g, since):
    for o in r.C.objects:
        if o not in since and not o.get('cutter'): o['grp'] = g
def lens(name, x0, x1, rad, at):
    """curved glass: x0 in the middle, x1 at the rim"""
    lathe(name, [(x0 + (x1 - x0) * t * t, max(rad * t, .0005)) for t in (0, .15, .3, .45, .6, .75, .9, 1)], M['Lens'], at, 'X', 40, bw=0, open_=True, look=1 if x0 > x1 else -1)
# ================================================= scopes, axis at z = SZ, eye side at x = -1.62
def turret(at, ax, height, rad, marks, label, cap=False):
    s = -1 if ax[0] == '-' else 1; A = ax[-1]; f = lambda *p: [(s * a, b) for a, b in p]
    lathe('tur', f((.13, rad * .80), (.20, rad * .80), (.205, rad * .96), (.245, rad * .96), (.25, rad * .84), (.262, rad * .84)), 'Black', at, A)
    h = .262 + height; lathe('tur', f((.262, rad * .93), (.270, rad), (.262 + height * .36, rad), (.262 + height * .37, rad * .97)), 'Black', at, A, 48, bw=0)
    n = 30; lathe('tur', f((.262 + height * .37, rad * .97), (.262 + height * .40, rad * 1.02), (h - .035, rad * 1.02), (h - .012, rad * .97)), 'Black', at, A, teeth=(min(s * (.262 + height * .39), s * (h - .03)), max(s * (.262 + height * .39), s * (h - .03)), .012, n), bw=0)
    lathe('tur', f((h - .012, rad * .97), (h, rad * .92), (h, rad * .30), (h - .012, rad * .28)), 'Black', at, A, 40, bw=0); lathe('coin', f((h - .010, rad * .27), (h - .006, rad * .25)), 'DarkSteel', at, A, 20, bw=0)
    q = {'Z': Matrix(), 'Y': R(-90, 'X'), '-Y': R(90, 'X')}[ax]
    for i in range(marks * 5):      # tick marks around the skirt, a long one at every number
        a = 360 / (marks * 5) * i; L = height * (.16 if i % 5 == 0 else .09); o = ext('tick', [(-.0028, 0), (.0028, 0), (.0028, L), (-.0028, L)], -rad - .0012, -rad + .002, M['Paint'], 0); o.matrix_world = T(at) @ q @ R(a - 90, 'Z') @ T((0, 0, .274))
    round_text([(360 / marks * i - 90, str(i)) for i in range(marks)], height * .20, 'Paint', at, ax, rad, .262 + height * .27)
    if label: text(label, rad * .42, 'Paint', T(at) @ q @ T((0, 0, h + .0016)) @ T((0, -rad * .60, 0)))
    o = ext('tick', [(-.005, .207), (.005, .207), (.005, .243), (-.005, .243)], -rad * .96 - .0016, -rad * .9, M['Red' if not cap else 'Paint'], 0); o.matrix_world = T(at) @ q @ R(-90, 'Z')
def mount(x0, x1, tube, level=True):
    """one-piece mount with two rings"""
    z = SZ; prism('mount', [(-.15, .283), (.15, .283), (.15, .39), (.11, .43), (-.11, .43), (-.15, .39)], x0, x1, 'Black', .012)
    for a, b in ((x0, x0 + .30), (x1 - .30, x1)): d = .05 if a == x0 else -.05; ext('mount', [(a - max(-d, 0) * 1.6, .425), (b + max(d, 0) * 1.6, .425), (b, .50), (b, z - tube * .72), (a, z - tube * .72), (a, .50)], -.105, .105, M['Black'], .012)
    for x in (x0 + .15, x1 - .15):
        lathe('ring', [(x - .135, tube + .001), (x - .135, tube + .045), (x - .12, tube + .058), (x + .12, tube + .058), (x + .135, tube + .045), (x + .135, tube + .001)], 'Black', (0, 0, z), hollow=True, bw=0)
        for s in (-1, 1):
            box('lug', x - .125, x + .125, s * (tube + .045) - .042, s * (tube + .045) + .042, z - .055, z + .055, M['Black'], .012); box('gap', x - .126, x + .126, s * (tube + .045) - .0425, s * (tube + .045) + .0425, z - .004, z + .004, M['Hole'], 0)
            for d in (-.065, .065): bolt_head(x + d, s * (tube + .048), z + .055, 'Z', .024)
    for x in (x0 + .18, x1 - .18):      # clamps on the rail
        box('clamp', x - .11, x + .11, -.19, -.135, .262, .375, M['Black'], .012); lathe('nut', [(-.19, .052), (-.235, .052), (-.243, .044)], 'DarkSteel', (x, 0, .325), 'Y', 6, bw=.004); bolt_head(x, -.243, .325, '-Y', .022)
    if level:      # bubble level on the rear ring, seen while you look over the scope
        x = x0 + .15; box('lev', x - .05, x + .05, -.13, .13, z + tube + .045, z + tube + .105, M['Black'], .012); lathe('lev', [(-.085, .018), (.085, .018)], 'Level', (x - .030, 0, z + tube + .095), 'Y', 12, bw=0)
        for y in (-.03, .03): lathe('lev', [(y - .003, .0188), (y + .003, .0188)], 'Hole', (x - .030, 0, z + tube + .095), 'Y', 12, bw=0)
def eyepiece(x, rad, tube, tx, numbers):
    """ocular bell with a rubber ring, a glass that lies deep, a quick focus ring and a numbered zoom ring with a lever"""
    c = (0, 0, SZ); L = tx - x
    lathe('ocular', [(x + .005, rad - .035), (x - .010, rad - .012), (x + .004, rad + .008), (x + .085, rad + .010), (x + .10, rad - .004)], 'Rubber', c, bw=0, open_=True, look='out')
    lathe('scope', [(x + .004, rad - .034), (x + .03, rad - .045), (x + .16, rad - .066), (x + .17, .001)], 'Black', c, bw=0, open_=True, look='in'); lens('lensR', x + .070, x + .100, rad - .052, c)
    lathe('scope', [(x + .10, rad - .006), (x + .115, rad + .004), (x + .28, rad + .004), (x + .29, rad - .006), (x + .305, rad - .006), (x + .315, rad + .002), (x + L * .52, rad), (x + L * .53, rad - .012), (x + L * .56, rad - .012)], 'Black', c, bw=0)
    lathe('focus', [(x + .125, rad + .005), (x + .13, rad + .016), (x + .265, rad + .016), (x + .27, rad + .005)], 'Knurl', c, bw=0)
    a, b = x + L * .56, x + L * .86; lathe('zoom', [(a, rad - .012), (a + .012, rad + .004), (a + (b - a) * .46, rad + .004), (a + (b - a) * .48, rad - .002)], 'Black', c, bw=0); lathe('zoom', [(a + (b - a) * .48, rad - .006), (a + (b - a) * .52, rad + .014), (b - .015, rad + .014), (b, rad - .01)], 'Black', c, teeth=(a + (b - a) * .5, b - .01, .014, 26), bw=0)
    round_text([(-150 + 24 * i, s) for i, s in enumerate(numbers)], .070, 'Paint', c, 'X', rad + .004, a + (b - a) * .25)
    t = now(); ext('lever', [(0, 0), (.11, 0), (.095, .085), (.075, .11), (.035, .11), (.015, .085)], -.022, .022, M['Black'], .010); moved(t, T((b - .145, 0, SZ)) @ R(-38, 'X') @ T((0, 0, rad + .008)))
    lathe('scope', [(b, rad - .02), (b + (tx - b) * .5, (rad + tube) * .5), (tx + .04, tube)], 'Black', c, bw=0); text('–  0  +', .05, 'Paint', T((x + .20, 0, SZ + rad + .0185)) @ R(-90, 'Z'))
def front_cap(x, rad):
    """flip-up lens cap, standing open"""
    lathe('cap', [(x - .07, rad + .004), (x - .07, rad + .022), (x + .005, rad + .022), (x + .005, rad - .01)], 'Polymer', (0, 0, SZ), bw=0, open_=True, look='out'); t = now()
    lathe('cap', [(-.022, rad * .2), (-.022, rad + .012), (.016, rad + .012), (.016, rad - .012), (-.006, rad - .018), (-.006, rad * .2)], 'Polymer', bw=0); lathe('cap', [(-.045, .030), (.045, .030)], 'Polymer', (0, 0, -rad - .02), 'Y', 12, bw=0)
    moved(t, T((0, 0, SZ)) @ R(90, 'X') @ T((x - .02, 0, rad + .034)) @ R(16, 'Y') @ T((0, 0, rad + .02)))
def scope(kind):
    s0 = now(); c = (0, 0, SZ); z = SZ
    if kind == 'long':
        tb = .170; eyepiece(-1.62, .232, tb, -.66, ('5', '8', '10', '15', '20', '25')); mount(-.60, 1.32, tb)
        lathe('scope', [(-.64, tb), (.02, tb), (.05, .195), (.085, .205), (.60, .205), (.635, .195), (.66, tb), (1.42, tb), (1.56, .180), (2.12, .288), (2.30, .302), (2.66, .304)], 'Black', c, n=64, bw=.004)
        lathe('scope', [(2.66, .296), (2.69, .296), (2.70, .308), (3.38, .308), (3.40, .300), (3.40, .276), (3.34, .272), (3.02, .262), (3.01, .001)], 'Black', c, n=64, bw=0); lathe('band', [(3.28, .3088), (3.31, .3088)], 'Red', c, n=64, bw=0, open_=True, look='out')
        for i in range(5): lathe('scope', [(3.30 - i * .05, .2745 - i * .002), (3.295 - i * .05, .266 - i * .002), (3.28 - i * .05, .2735 - i * .002)], 'Black', c, n=40, bw=0, hollow=True)
        lens('lensF', 3.10, 3.04, .264, c); front_cap(3.40, .306); tx = .34
        turret((tx, 0, z), 'Z', .30, .172, 10, 'UP'); turret((tx, 0, z), '-Y', .23, .150, 10, 'R'); turret((tx, 0, z), 'Y', .21, .158, 8, ''); side_text('5–25 × 56', .062, 'Paint', 2.42, z, .3035); side_text('0.1 MIL', .050, 'Paint', 2.42, z, -.3035)
    elif kind == 'compact':
        tb = .170; eyepiece(-1.30, .215, tb, -.52, ('1', '2', '3', '4', '6', '8')); mount(-.48, 1.06, tb); tx = .30
        lathe('scope', [(-.50, tb), (.0, tb), (.03, .190), (.56, .190), (.59, tb), (1.52, tb), (1.56, .182), (1.86, .182), (1.875, .174), (1.875, .150), (1.72, .142), (1.71, .001)], 'Black', c, n=56, bw=.004); lens('lensF', 1.77, 1.745, .143, c); lathe('band', [(1.80, .1828), (1.82, .1828)], 'Red', c, n=48, bw=0, open_=True, look='out')
        turret((tx, 0, z), 'Z', .15, .135, 10, '', True); turret((tx, 0, z), '-Y', .13, .130, 10, '', True); turret((tx, 0, z), 'Y', .16, .135, 6, ''); side_text('1–8 × 24', .055, 'Paint', 1.28, z, tb + .0015)
    elif kind == 'field':      # slim hunting scope with capped turrets
        tb = .150; eyepiece(-1.50, .205, tb, -.62, ('3', '4', '5', '6', '7', '9')); tx = .28
        lathe('scope', [(-.60, tb), (.0, tb), (.03, .172), (.52, .172), (.55, tb), (1.20, tb), (1.34, .158), (1.80, .228), (1.95, .236), (2.22, .236), (2.235, .228), (2.235, .206), (2.02, .196), (2.01, .001)], 'Blued', c, n=56, bw=.004); lens('lensF', 2.10, 2.06, .198, c)
        for ax, h in (('Z', .17), ('-Y', .15)):
            sg = -1 if ax[0] == '-' else 1; lathe('tur', [(sg * a, b) for a, b in ((.13, .125), (.20, .125), (.205, .11), (.215, .11), (.22, .125), (.20 + h, .125), (.215 + h, .112))], 'Blued', (tx, 0, z), ax[-1], teeth=(min(sg * .23, sg * (.17 + h)), max(sg * .23, sg * (.17 + h)), .008, 20), bw=0)
        for x in (-.36, .86):      # two separate steel rings
            lathe('ring', [(x - .11, tb + .001), (x - .11, tb + .04), (x - .095, tb + .05), (x + .095, tb + .05), (x + .11, tb + .04), (x + .11, tb + .001)], 'Blued', c, hollow=True, bw=0); ext('mount', [(x - .13, .285), (x + .13, .285), (x + .09, z - tb * .8), (x - .09, z - tb * .8)], -.085, .085, M['Blued'], .02); box('clamp', x - .13, x + .13, -.165, .165, .262, .36, M['Blued'], .02)
            for s in (-1, 1): box('lug', x - .10, x + .10, s * (tb + .035) - .035, s * (tb + .035) + .035, z - .045, z + .045, M['Blued'], .012); [bolt_head(x + d, s * (tb + .038), z + .045, 'Z', .020) for d in (-.05, .05)]
            lathe('nut', [(-.165, .045), (-.205, .045), (-.212, .038)], 'DarkSteel', (x, 0, .318), 'Y', 6, bw=0)
    else:      # digital night sight
        prism('body', chamfer(.235, .50, 1.13, .07), -1.02, 1.62, 'Black', .02, 2); b = r.C.objects[-1]; cut_join(b, [box('g', x, x + .05, -.5, -.222, .60, .95, M['Black'], 0) for x in (.98, 1.08, 1.18, 1.28, 1.38, 1.48)] + [box('g', x, x + .05, .222, .5, .60, .95, M['Black'], 0) for x in (.98, 1.08, 1.18, 1.28, 1.38, 1.48)])
        lathe('ocular', [(-1.62, .175), (-1.635, .20), (-1.62, .228), (-1.50, .226), (-1.47, .200), (-1.43, .226), (-1.38, .200), (-1.34, .215), (-1.30, .180)], 'Rubber', (0, 0, .80), bw=0, open_=True, look='out'); lathe('scope', [(-1.615, .172), (-1.47, .150), (-1.46, .001)], 'Black', (0, 0, .80), bw=0, open_=True, look='in'); lathe('lensR', [(-1.53, .001), (-1.54, .158)], M['Lens'], (0, 0, .80), 'X', 32, bw=0); lathe('focus', [(-1.30, .18), (-1.29, .195), (-1.05, .195), (-1.02, .185)], 'Knurl', (0, 0, .80), bw=0)
        lathe('scope', [(1.60, .255), (1.68, .270), (1.70, .285), (1.96, .285), (1.98, .270), (2.30, .270), (2.31, .285), (2.56, .285), (2.58, .275), (2.58, .250), (2.36, .240), (2.35, .001)], 'Black', (0, 0, .81), bw=0); lathe('focus', [(1.71, .286), (1.72, .298), (1.94, .298), (1.95, .286)], 'Knurl', (0, 0, .81), bw=0); lens('lensF', 2.46, 2.41, .242, (0, 0, .81))
        for i in range(4): box('key', -.62 + i * .27, -.44 + i * .27, -.12, .06, 1.125, 1.155, M['Rubber'], .014); text(('ON', 'IR', '–', '+')[i], .062, 'Paint', T((-.53 + i * .27, -.03, 1.1568)) @ R(-90, 'Z'))
        box('led', .58, .62, .10, .14, 1.125, 1.136, M['Red'], 0); prism('ir', chamfer(.10, 1.13, 1.33, .04), .55, 1.30, 'Black', .012); lathe('lensF', [(1.302, .001), (1.303, .065)], M['Lens'], (0, 0, 1.23), 'X', 24, bw=0); lathe('port', [(.235, .075), (.262, .075), (.27, .065)], 'Rubber', (-.60, 0, .82), 'Y', 20, bw=0)
        ext('batt', [(-.45, .60), (.55, .60), (.55, 1.02), (-.45, 1.02)], .225, .275, M['Polymer'], .025); side_text('NV-2', .11, 'Paint', .05, .81, .2768); side_text('QUIET RIDGE', .065, 'Paint', .25, .98, -.2368); prism('mt', chamfer(.125, .285, .52, .03), -.72, 1.38, 'Black', .012)
        for x in (-.45, 1.10): box('clamp', x - .13, x + .13, -.185, -.11, .262, .40, M['Black'], .014); ext('lever', [(x - .15, .30), (x + .12, .30), (x + .15, .34), (x + .12, .38), (x - .10, .38)], -.225, -.185, M['DarkSteel'], .012)
    for o in r.C.objects:
        if o not in s0: o['part'] = 1
    group('Scope', s0)
# ================================================= magazines, top in the well at (x .15 .. 1.22, z -.55)
def magazine(kind, w=.165):
    s0 = now(); d = {'short': .36, 'standard': .68, 'long': 1.22}[kind]; lean = .085 * d; z0, z1 = -.50, -.55 - d; P = M['Polymer']
    def X(x, z): return x + lean * (z0 - z) / (z0 - z1)
    o = ext('mag', [(.16, z0), (1.215, z0), (X(1.215, z1), z1 + .055), (X(.16, z1), z1)], -w, w, P, .030, 3); cs = []
    for s in (-1, 1):      # pressed panels with windows that show the rounds
        for i in range(3):
            a = .27 + i * .30; cs.append(ext('g', [(X(a, -.68), -.68), (X(a + .21, -.68), -.68), (X(a + .21, z1 + .10), z1 + .135), (X(a, z1 + .10), z1 + .10)], s * w - .012, s * w + .012, P, 0))
    cut_join(o, cs); n = {'short': 1, 'standard': 2, 'long': 4}[kind]
    for s in (-1, 1):
        for i in range(n): z = -.74 - i * .26; lathe('round', [(s * (w - .0115), .026), (s * (w - .0105), .026)], 'Brass', (X(1.145, z), 0, z), 'Y', 16, bw=0)
        side_text({'short': '5', 'standard': '10', 'long': '20'}[kind], .085, 'Paint', X(.215, z1 + .17), z1 + .17, s * (w + .0015))
    ext('mag', [(X(.16, z1) - .03, z1 + .035), (X(1.215, z1) + .05, z1 + .095), (X(1.215, z1) + .055, z1 + .01), (X(1.215, z1) + .02, z1 - .025), (X(.16, z1) - .01, z1 - .085), (X(.16, z1) - .035, z1 - .06)], -w - .026, w + .026, P, .018, 3)
    for i in range(6): x = X(.30, z1) + i * .15; z = z1 - .077 + (x - X(.16, z1)) * .0567; box('rib', x, x + .06, -w + .03, w - .03, z - .012, z + .02, P, .006)
    for s in (-1, 1): ext('lip', [(.20, -.52), (1.16, -.52), (1.10, -.455), (.24, -.455)], s * .125 - .028, s * .125 + .028, M['DarkSteel'], .010)
    for y, z in ((-.040, -.462), (.044, -.545)): cartridge((.235, y, z), 0, 1.02, 16)
    group('Magazine', s0)
# ================================================= muzzles; x is where the barrel ends
def muzzle(kind, x, big=False):
    s0 = now(); q = 1.18 if big else 1.
    if kind in ('suppressor', 'wrapped'):
        e = x + 2.10; lathe('sup', [(x - .30, .135 * q), (x - .30, .178 * q), (x - .27, .192 * q), (x - .05, .192 * q), (x - .04, .20 * q)], 'DarkSteel', teeth=(x - .28, x - .05, .012, 18), bw=0); body = 'Tan' if kind == 'suppressor' else 'Black'
        P = [(x - .04, .20 * q), (x - .02, .222 * q), (x + .30, .222 * q)]
        if kind == 'suppressor':
            for i in range(6): a = x + .36 + i * .235; P += [(a, .222 * q), (a + .012, .207 * q), (a + .045, .207 * q), (a + .057, .222 * q)]
        P += [(e - .03, .222 * q), (e, .205 * q), (e, .150 * q), (e - .025, .145 * q), (e - .025, .060), (e - .25, .052)]; lathe('sup', P, body, n=56, bw=0); lathe('bore', [(e - .251, .053), (e - .24, .053)], 'Hole', n=20, bw=0)
        for i in range(8): a = math.pi / 4 * i; lathe('bore', [(e - .0245, .020), (e - .0242, .020)], 'Hole', (0, .103 * q * math.cos(a), .103 * q * math.sin(a)), 'X', 12, bw=0)
        if kind == 'suppressor': round_text([(-80, 'QUIET RIDGE')] + [(100, '.338')], .066, 'Paint', (0, 0, 0), 'X', .222 * q, x + .14); [side_text('.338  SD-9', .062, 'Paint', x + .14, 0, y * .222 * q) for y in ()]
        else:      # canvas heat cover with straps
            cv = []; n = 46
            for i in range(n + 1): a = x + .08 + (e - x - .16) * i / n; f = min(i, n - i) / 2; cv.append((a, (.232 + .018 * min(f, 1) + .006 * math.sin(i * 1.9) * min(f, 1)) * q))
            lathe('wrap', [(cv[0][0], .220 * q)] + cv + [(cv[-1][0], .220 * q)], 'Cloth', n=48, bw=0, open_=True, look='out')
            for a in (x + .28, x + .98, x + 1.72): lathe('strap', [(a, .240 * q), (a, .264 * q), (a + .11, .264 * q), (a + .11, .240 * q)], 'Strap', n=40, bw=0, open_=True, look='out'); box('bkl', a - .015, a + .125, -.290 * q, -.245 * q, -.06, .06, M['Polymer'], .012)
    elif kind == 'stubby':
        e = x + 1.30; P = [(x - .28, .13 * q), (x - .28, .185 * q), (x - .02, .185 * q), (x, .245 * q)]; [P.extend([(x + .06 + i * .30, .255 * q), (x + .25 + i * .30, .255 * q), (x + .262 + i * .30, .240 * q), (x + .288 + i * .30, .240 * q)]) for i in range(4)]
        P += [(e - .04, .255 * q), (e, .235 * q), (e, .11 * q), (e - .05, .06), (e - .2, .05)]; lathe('sup', P, 'DarkSteel', n=8 * 7, bw=0); lathe('bore', [(e - .201, .051), (e - .19, .051)], 'Hole', n=20, bw=0); round_text([(-80, 'SD-5')], .07, 'Paint', (0, 0, 0), 'X', .255 * q, x + .155)
    else:      # brake with side ports
        L = .98; w = .175 * q; prism('sup', chamfer(w, -w * .92, w * .92, .05), x - .18, x + L, 'DarkSteel', .012); b = r.C.objects[-1]; cs = [ext('v', [(x + .10 + i * .28, -.10 * q), (x + .25 + i * .28, -.10 * q), (x + .19 + i * .28, .10 * q), (x + .04 + i * .28, .10 * q)], -1, 1, M['DarkSteel'], 0) for i in range(3)]; cut_join(b, cs)
        b = r.C.objects[-2] if r.C.objects[-1].get('cutter') else b; lathe('bore', [(x + L + .0005, .066), (x + L + .001, .066)], 'Hole', n=24, bw=0); lathe('sup', [(x + L, .105 * q), (x + L + .03, .105 * q), (x + L + .03, .062)], 'DarkSteel', n=32, bw=0, open_=True, look='out'); lathe('sup', [(x - .24, .13 * q), (x - .24, .165 * q), (x - .18, .165 * q)], 'DarkSteel', n=24, bw=0); bolt_head(x - .08, 0, -w * .92, '-Z', .03)
    group('Suppressor', s0)
# ================================================= shared metal parts
def barrel(x1, r0=.172, r1=.126, flutes=8, m='DarkSteel', x0=2.0):
    o = lathe('barrel', [(x0, r0), (x0 + .55, r0), (x0 + 1.15, (r0 + r1) / 2 + .012), (x1 - .45, r1), (x1 - .44, r1 - .012), (x1 - .02, r1 - .012), (x1, r1 - .03)], m, n=64, bw=0)
    if flutes:
        c = []; a0, a1 = 5.4 if x1 > 7 else x0 + 1.6, x1 - .75
        for i in range(flutes): t = 2 * math.pi * i / flutes + .2; rr = r1 * 1.34; c.append(lathe('fl', [(a0, .001), (a0 + .16, .046), (a1 - .16, .046), (a1, .001)], m, (0, rr * math.cos(t), rr * math.sin(t)), 'X', 12, bw=0))
        cut_join(o, c)
def bolt(m='Steel'):
    s0 = now(); o = lathe('bolt', [(-1.42, .128), (-1.40, .136), (1.0, .136)], m, n=48, bw=0); c = []
    for i in range(6): a = math.pi / 3 * i + .3; c.append(lathe('fl', [(-.95, .001), (-.85, .032), (.65, .032), (.75, .001)], m, (0, .152 * math.cos(a), .152 * math.sin(a)), 'X', 10, bw=0))
    cut_join(o, c); lathe('bolt', [(-1.62, .165), (-1.60, .172), (-1.42, .172), (-1.405, .160)], 'DarkSteel', n=48, bw=0); ext('claw', [(.20, .0), (.95, .0), (.97, .035), (.20, .035)], -.152, -.128, M['DarkSteel'], .006)
    lathe('shroud', [(-2.04, .050), (-2.04, .092), (-2.01, .112), (-1.92, .136), (-1.70, .164), (-1.625, .166)], 'Black', n=40, bw=0); lathe('pin', [(-2.085, .018), (-2.08, .034), (-2.03, .034)], 'Steel', n=16, bw=0); lathe('pin', [(-2.055, .0348), (-2.045, .0348)], 'Red', n=16, bw=0)
    for i in range(5): x = -1.96 + i * .055; lathe('shroud', [(x, .128 + i * .0065), (x + .010, .139 + i * .0065), (x + .024, .139 + i * .0065), (x + .032, .130 + i * .0065)], 'Black', n=32, bw=0)
    ext('safety', [(-1.80, .03), (-1.64, .03), (-1.60, .065), (-1.66, .10), (-1.80, .085)], -.205, -.150, M['DarkSteel'], .012); lathe('dot', [(-.2055, .014), (-.2062, .014)], 'Red', (-1.755, 0, .058), 'Y', 12, bw=0)
    t = now(); lathe('boltarm', [(0, .060), (.16, .050), (.40, .042), (.49, .046)], 'DarkSteel', axis='Z', n=24, bw=0); lathe('boltarm', [(.49, .05), (.50, .072), (.53, .088), (.56, .088), (.58, .100), (.80, .122), (.90, .112), (.955, .070), (.962, .030)], 'Black', axis='Z', teeth=(.57, .86, .010, 14), bw=0)
    moved(t, T((-1.50, -.10, 0)) @ R(118, 'X') @ R(-10, 'Y')); group('Bolt', s0)
def receiver(m='DarkSteel', name='R-1', left=True):
    o = lathe('receiver', [(-1.37, .190), (-1.345, .226), (1.98, .226), (2.0, .236), (2.16, .236), (2.19, .205)], m, n=64, bw=.008); cut_join(o, [ext('port', capsule(-.18, .90, .055, .25), -.5, -.04, M[m], 0), ext('slot', [(-1.5, -.045), (-1.1, -.045), (-1.1, .045), (-1.5, .045)], -.5, -.1, M[m], 0)])
    box('liner', -.20, .92, .02, .10, -.10, .19, M['Hole'], 0); lathe('chamb', [(.90, .150), (1.3, .150)], 'DarkSteel', n=32, bw=0)
    rail(-1.34, 2.14, .185, numbers=True); ext('release', [(-1.22, -.035), (-.98, -.035), (-.96, .045), (-1.0, .075), (-1.20, .06)], .205, .262, M['DarkSteel'], .014)
    if left: side_text('QUIET RIDGE', .105, 'Paint', .30, .075, .2255); side_text(name + '   .338', .070, 'Paint', .30, -.030, .2285); side_text('No. 0147', .058, 'Paint', 1.35, .04, .228)
def guard(x=0, z=0, m='Black'):
    sweep('guard', [(.02 + x, 0, -.56 + z), (-.06 + x, 0, -.74 + z), (-.24 + x, 0, -.845 + z), (-.56 + x, 0, -.855 + z), (-.82 + x, 0, -.79 + z), (-.93 + x, 0, -.58 + z), (-.95 + x, 0, -.42 + z)], .024, m, 3.4, 12, 5)
    o = ext('trigger', [(-.50 + x, -.36 + z), (-.38 + x, -.36 + z), (-.400 + x, -.47 + z), (-.385 + x, -.57 + z), (-.325 + x, -.68 + z), (-.300 + x, -.735 + z), (-.330 + x, -.752 + z), (-.400 + x, -.68 + z), (-.460 + x, -.57 + z), (-.480 + x, -.47 + z)], -.042, .042, M['Steel'], .014, 2)
    for i in range(4): box('trg', -.395 + x + (i > 1) * .02 * (i - 1), -.37 + x + (i > 1) * .02 * (i - 1), -.03, .03, -.50 - i * .045 + z, -.48 - i * .045 + z, M['DarkSteel'], 0)
def grip(x=0, z=0, m='Polymer'):
    """shaped to the hand: swell for the palm, finger grooves in front, rough panels on the sides"""
    K = [(-1.20, -.34, 8, .150, .28, 4), (-1.215, -.44, 10, .140, .235, 3.4), (-1.255, -.56, 12, .142, .205, 3), (-1.300, -.70, 13, .158, .212, 2.8), (-1.345, -.84, 13, .168, .214, 2.7), (-1.385, -.97, 13, .168, .210, 2.7), (-1.430, -1.11, 12, .162, .208, 2.8), (-1.470, -1.24, 11, .160, .218, 3), (-1.500, -1.35, 10, .164, .232, 3.4)]
    for mat, grow, a, b in ((m, 0, 0, 99), ('Stipple', .006, 9, 27)):
        q = []
        for i, (cx, cz, an, hw, hl, p) in enumerate(smooth(K, 4)[a:b]):
            j = i + a; f = -.014 * math.cos(j / 32 * 2 * math.pi * 3.2) if j > 7 else 0; g = grow - (.008 if grow and (i == 0 or i == 17) else 0); q.append((cx + x, cz + z, hw + g, hl + f + (g if grow else 0), p))
        # rings lie flat (seen from above), so they are built by hand
        n = 30; vv = []; ff = []
        for cx, cz, hw, hl, p in q:
            for i in range(n): t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); e = lambda v: math.copysign(abs(v) ** (2 / p), v); u = e(s) * hl * (.86 if s < 0 else 1); vv.append((cx + u, hw * e(c) * (1 - .18 * max(0, s) ** 2), cz + u * -.20 - .0))
        for j in range(len(q) - 1):
            for i in range(n): ff.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
        ff += [tuple(range(n)), tuple(range((len(q) - 1) * n, len(q) * n))]; me = bpy.data.meshes.new('grip'); me.from_pydata(vv, [], ff); k._finish(me, 'grip', mat)
    cx, cz = -1.50 + x, -1.38 + z; ext('gripcap', [(cx - .20, cz + .065), (cx + .24, cz - .025), (cx + .235, cz - .065), (cx - .215, cz + .022)], -.150, .150, M['Rubber'], .016); bolt_head(cx + .02, 0, cz - .020, '-Z', .03)
def pad(x, z0, z1, w=.175, m='Rubber', lean=.0):
    """ribbed recoil pad, hollow towards the shoulder"""
    zs = [z0 + (z1 - z0) * i / 12 for i in range(13)]; f = lambda z: .17 - .045 * math.sin(math.pi * (z - z0) / (z1 - z0)); ext('pad', [(x, z1), (x, z0)] + [(x - f(z) + .03 * (i in (0, 12)), z) for i, z in enumerate(zs)], -w, w, M[m], .035, 4); n = 9
    for i in range(n): z = z0 + .10 + (z1 - z0 - .2) * i / (n - 1); box('pr', x - f(z) - .014, x - f(z) + .02, -w + .035, w - .035, z - .018, z + .018, M[m], .008)
    box('spacer', x - .002, x + .035, -w, w, z0 + .005, z1 - .005, M['Black'], .010)
def cheek(x0, x1, z, m='Polymer', posts=True, w=.185):
    K = [(x0, z - .030, 90, w * .60, .030, 5), (x0 - .035, z - .010, 90, w * .86, .060, 5), (x0 - .20, z + .030, 90, w, .088, 5), ((x0 + x1) / 2, z + .018, 90, w, .080, 5), (x1 + .20, z + .030, 90, w, .088, 5), (x1 + .035, z - .010, 90, w * .86, .060, 5), (x1, z - .030, 90, w * .60, .030, 5)]
    n = 26; vv = []; ff = []; q = smooth(K, 4)
    for cx, cz, _a, hw, hh, p in q:
        for i in range(n): t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); e = lambda v: math.copysign(abs(v) ** (2 / p), v); up = e(s) * hh; vv.append((cx, hw * e(c) * (1.0 if s < 0 else .90), cz + up))
    for j in range(len(q) - 1):
        for i in range(n): ff.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    ff += [tuple(range(n)), tuple(range((len(q) - 1) * n, len(q) * n))]; me = bpy.data.meshes.new('cheek'); me.from_pydata(vv, [], ff); k._finish(me, 'cheek', m)
    for i in range(6): x = (x0 + x1) / 2 + (i - 2.5) * .13; box('rib', x - .022, x + .022, -w * .62, w * .62, z + .092, z + .118, M['Rubber'], .008)
    prism('cheekbase', chamfer(w * .62, z - .125, z - .06, .02), x1 + .14, x0 - .14, 'Black', .008)
    if posts:
        for x in (x0 - .36, x1 + .36):
            lathe('post', [(z - .46, .044), (z - .10, .044)], 'Steel', (x, 0, 0), 'Z', 20, bw=0)
            for i in range(5): lathe('post', [(z - .30 + i * .04, .0448), (z - .296 + i * .04, .0448)], 'Hole', (x, 0, 0), 'Z', 20, bw=0)
def wheel(x, y, z, rad=.085, ax='-Y'):
    s = -1 if ax[0] == '-' else 1; lathe('wheel', [(0, rad * .8), (s * .012, rad), (s * .060, rad), (s * .072, rad * .85), (s * .072, rad * .3), (s * .064, rad * .28)], 'Black', (x, y, z), ax[-1], teeth=(min(s * .008, s * .064), max(s * .008, s * .064), .009, 15), bw=0)
def qd(x, y, z):
    s = -1 if y < 0 else 1; lathe('qd', [(0, .075), (s * .012, .075), (s * .016, .068), (s * .016, .050), (-s * .03, .046), (-s * .03, .001)], 'DarkSteel', (x, y, z), 'Y', 24, bw=0)
def bipod(x=4.55, z=-.33, spread=24, back=-9, L=0.):
    box('bpmount', x - .24, x + .24, -.155, .155, z - .10, z, M['Black'], .022); lathe('bpknob', [(-.155, .06), (-.20, .06), (-.205, .078), (-.255, .078), (-.262, .066)], 'Black', (x, 0, z - .05), 'Y', teeth=(-.258, -.204, .009, 10), bw=0)
    prism('bphead', [(-.24, z - .25), (.24, z - .25), (.27, z - .17), (.16, z - .10), (-.16, z - .10), (-.27, z - .17)], x - .085, x + .085, 'Black', .018); lathe('bppivot', [(-.285, .045), (-.275, .055), (.275, .055), (.285, .045)], 'DarkSteel', (x, 0, z - .19), 'Y', 20, bw=0)
    for s in (-1, 1):
        t = now(); y = s * .215; h = z - .19
        box('bphead', x - .085, x + .085, y - .062, y + .062, h - .23, h + .05, M['Black'], .022); lathe('leg1', [(h - .20, .058), (h - 1.02, .058), (h - 1.03, .050)], 'Black', (x, y, 0), 'Z', 20, bw=0)
        for i in range(5): lathe('leg1', [(h - .36 - i * .11, .0585), (h - .365 - i * .11, .063), (h - .385 - i * .11, .063), (h - .39 - i * .11, .0585)], 'Black', (x, y, 0), 'Z', 20, bw=0)
        lathe('leg1', [(h - .98, .066), (h - 1.0, .076), (h - 1.12, .076), (h - 1.14, .060)], 'Black', (x, y, 0), 'Z', teeth=(h - 1.13, h - .99, .008, 10), bw=0); lathe('leg2', [(h - 1.1, .038), (h - 1.72 - L, .038)], 'Steel', (x, y, 0), 'Z', 16, bw=0)
        for i in range(5): lathe('leg2', [(h - 1.24 - i * .09, .0385), (h - 1.245 - i * .09, .033), (h - 1.265 - i * .09, .033), (h - 1.27 - i * .09, .0385)], 'DarkSteel', (x, y, 0), 'Z', 16, bw=0)
        q = h - 1.68 - L; lathe('foot', [(q, .046), (q - .03, .072), (q - .07, .084), (q - .16, .088), (q - .20, .074), (q - .215, .04)], 'Rubber', (x, y, 0), 'Z', 20, bw=0)
        sweep('spring', [(x - .05, y + s * .070, h - .06), (x - .055, y + s * .078, h - .2), (x - .05, y + s * .07, h - .36)], .014, 'Steel', 1, 6, 3); moved(t, T((x, y, h)) @ R(s * spread, 'X') @ R(back, 'Y') @ T((-x, -y, -h)))
def side_slots(x0, n, step, L, z, h=.085):
    return [ext('s', capsule(x0 + i * step, x0 + i * step + L, z, h, 6), -.8, .8, M['Black'], 0) for i in range(n)]
# ================================================= frames
def chassis(paint='Tan'):
    P = M[paint]; barrel(7.75); receiver(); bolt()
    # fore-end: eight sides, slots on the sides and below, dovetail rail underneath
    sec = [(-.16, -.335), (.16, -.335), (.285, -.17), (.285, .075), (.185, .195), (-.185, .195), (-.285, .075), (-.285, -.17)]; prism('handguard', sec, 2.03, 5.22, paint, .018, 2); o = r.C.objects[-1]
    c = [lathe('hb', [(1.5, .188), (5.6, .188)], paint, n=40, bw=0)]; cut(o, c); cut_join(o, side_slots(2.32, 5, .565, .40, -.045)); bevel(o, 0, 1) if False else None
    cut_join(o, [ext('v', [(2.42 + i * .565, .105), (2.66 + i * .565, .105), (2.58 + i * .565, .19), (2.34 + i * .565, .19)], -.8, .8, P, 0) for i in range(5)])
    rail(2.16, 5.16, .185, numbers=False); prism('arca', [(-.12, -.335), (.12, -.335), (.19, -.385), (.19, -.405), (-.19, -.405), (-.19, -.385)], 2.25, 5.05, 'Black', .006, 1)
    for s in (-1, 1):
        for x in (2.14, 5.11): bolt_head(x, s * .285, -.045, 'Y' if s > 0 else '-Y', .038)
        qd(4.98, s * .285, -.11) if False else None
    # body
    b = ext('chassis', [(-1.52, .015), (2.05, .015), (2.05, -.335), (1.62, -.36), (1.44, -.44), (1.36, -.68), (1.27, -.70), (.10, -.70), (.02, -.68), (-.02, -.43), (-.98, -.405), (-1.16, -.38), (-1.52, -.335)], -.270, .270, P, .034, 3)
    c = [ext('p', [(.18, -.27), (1.22, -.27), (1.16, -.60), (.18, -.60)], s * .27 - .018, s * .27 + .018, P, 0) for s in (-1, 1)] + [ext('p', [(-.92, -.18), (-.16, -.18), (-.24, -.31), (-.92, -.31)], s * .27 - .018, s * .27 + .018, P, 0) for s in (-1, 1)] + [box('t', -.20, .94, -.4, -.14, -.045, .1, P, 0)]
    cut_join(b, c)
    for s in (-1, 1):
        d = 'Y' if s > 0 else '-Y'; [bolt_head(x, s * .270, z, d, .046) for x, z in ((-1.36, -.10), (1.84, -.20), (1.50, -.10))]
        for i in range(4): ext('grp', [(.36 + i * .18, -.30), (.42 + i * .18, -.30), (.38 + i * .18, -.57), (.32 + i * .18, -.57)], s * .252 - .012, s * .252 + .012, P, .006, 1)
        side_text('QR  R-1', .085, 'Paint', -.54, -.245, s * .2535); ext('catch', [(-.10, -.50), (.0, -.50), (.0, -.66), (-.06, -.67)], s * .15 - .03, s * .15 + .03, M['DarkSteel'], .012)
    bolt_head(-1.10, -.270, -.10, '-Y', .036); qd(1.84, .270, -.06); ext('catch', [(-.08, -.52), (.02, -.52), (.02, -.80), (-.045, -.82)], -.10, .10, M['DarkSteel'], .016)
    guard(); grip()
    # hinge and folding stock
    for z0, z1 in ((-.335, -.225), (-.115, .005)): lathe('hinge', [(z0, .085), (z0 + .01, .094), (z1 - .01, .094), (z1, .085)], 'Black', (-1.60, .185, 0), 'Z', 24, bw=0)
    lathe('hinge', [(-.222, .092), (-.118, .092)], 'DarkSteel', (-1.60, .185, 0), 'Z', 24, bw=0); lathe('hinge', [(.005, .05), (.018, .046)], 'Steel', (-1.60, .185, 0), 'Z', 16, bw=0); box('hinge', -1.70, -1.50, -.225, .20, -.325, -.005, M['Black'], .020); box('button', -1.66, -1.56, -.262, -.20, -.215, -.115, M['DarkSteel'], .014)
    st = ext('stock', [(-1.68, .005), (-1.68, -.325), (-2.02, -.37), (-3.16, -.93), (-3.34, -.985), (-3.86, -.985), (-3.86, .085), (-3.40, .085), (-2.24, .005)], -.150, .150, P, .036, 3)
    c = [ext('w', [(-2.36, -.30), (-3.10, -.67), (-3.26, -.67), (-3.26, -.26), (-3.16, -.20), (-2.40, -.20)], -.5, .5, P, 0), ext('w', [(-3.42, -.28), (-3.74, -.28), (-3.74, -.60), (-3.42, -.60)], -.5, .5, P, 0), ext('w', capsule(-2.16, -1.86, -.165, .11, 6), -.5, .5, P, 0)]
    cut_join(st, c); cheek(-2.20, -3.48, .285)
    for x in (-2.56, -3.12): wheel(x, -.150, -.085 if x > -2.5 else -.085, .078); lathe('bush', [(-.01, .07), (.035, .07), (.04, .06)], 'DarkSteel', (x, 0, .01), 'Z', 20, bw=0)
    for x in (-3.925, -3.99, -4.055): box('spacer', x - .028, x + .028, -.150, .150, -.965, .070, M['Polymer'], .012)
    pad(-4.10, -1.06, .13); wheel(-3.58, -.150, -.44 - .30, .07); qd(-3.60, .150, -.13); qd(-3.60, -.150, -.13)
    ext('hook', [(-3.02, -.90), (-3.30, -1.02), (-3.80, -1.02), (-3.80, -.95), (-3.34, -.95), (-3.06, -.84)], -.085, .085, M['Black'], .014)
    for s in (-1, 1): [bolt_head(x, s * .150, z, 'Y' if s > 0 else '-Y', .040) for x, z in ((-1.78, -.06), (-3.76, -.13), (-3.76, -.84), (-3.42, -.84))]
    bipod(4.62, -.405); return 7.75
def classic():
    """walnut stock in one piece, blued steel"""
    barrel(7.5, .165, .108, 0, 'Blued'); receiver('Blued', 'R-2'); bolt()
    K = [(3.90, -.135, 90, .060, .050, 2.2), (3.84, -.140, 90, .135, .115, 2.3), (3.55, -.150, 90, .185, .165, 2.4), (2.60, -.175, 90, .225, .200, 2.5), (1.40, -.205, 90, .250, .235, 2.7), (.20, -.225, 90, .258, .255, 2.9), (-.70, -.215, 92, .250, .245, 2.8), (-1.20, -.225, 97, .215, .235, 2.4), (-1.62, -.335, 103, .165, .235, 2.2), (-2.00, -.455, 100, .155, .265, 2.2), (-2.50, -.520, 97, .170, .345, 2.3), (-3.20, -.590, 95, .185, .440, 2.4), (-4.02, -.655, 93, .178, .515, 2.6)]
    st = ring_loft('stock', K, 'Walnut', 5, 34); cut(st, [lathe('ch', [(-1.60, .232), (1.9, .232), (2.5, .185), (5.0, .165)], 'Walnut', n=36, bw=0)]); cut_join(st, [box('t', -.24, .98, -.5, -.12, -.03, .2, M['Walnut'], 0), ext('tg', [(.0, -.60), (-.95, -.60), (-.95, -.30), (.0, -.30)], -.07, .07, M['Walnut'], 0)])
    patch(K, 2.15, 3.35, -62, 20, 'Checker'); patch(K, -1.72, -1.30, -48, 42, 'Checker')
    ring_loft('comb', [(-2.35, -.165, 92, .05, .02, 2.4), (-2.45, -.135, 92, .125, .070, 2.6), (-3.0, -.115, 92, .150, .085, 2.6), (-3.55, -.135, 92, .135, .070, 2.6), (-3.66, -.17, 92, .05, .02, 2.4)], 'Walnut', 4, 22)
    guard(0, .06, 'Blued'); ext('plate', [(.02, -.492), (1.26, -.465), (1.24, -.43), (.02, -.45)], -.115, .115, M['Blued'], .012); bolt_head(1.18, 0, -.472, '-Z', .036); bolt_head(-.98, 0, -.475, '-Z', .030); pad(-4.02, -1.165, -.150, .160)
    for x, z in ((3.30, -.325), (-3.45, -1.085)): sweep('swivel', [(x - .07, 0, z), (x - .075, 0, z - .11), (x, 0, z - .145), (x + .075, 0, z - .11), (x + .07, 0, z)], .018, 'Blued', 1, 8, 4)
    box('sight', 6.95, 7.10, -.028, .028, .09, .20, M['Blued'], .012); return 7.5
def ring_loft(name, K, m, k_=5, n=32): return loft(name, [(x, z, 90 - a + 0, w, h, p) for x, z, a, w, h, p in smooth(K, k_)], m, n)
def patch(K, x0, x1, a0, a1, m, grow=.0045):
    """a thin skin over part of a loft, on both sides: chequering"""
    q = [t for t in smooth(K, 14) if min(x0, x1) <= t[0] <= max(x0, x1)]; n = 9
    for s in (-1, 1):
        vv = []; ff = []
        for x, z, a, w, h, p in q:
            for i in range(n):
                t = math.radians(a0 + (a1 - a0) * i / (n - 1)); c, sn = math.cos(t), math.sin(t); e = lambda v: math.copysign(abs(v) ** (2 / p), v); g = grow if 0 < i < n - 1 else -.002; an = math.radians(90 - a); vv.append((x - math.sin(an) * (h + g) * e(sn), s * (w + g) * e(c), z + math.cos(an) * (h + g) * e(sn)))
        for j in range(len(q) - 1):
            for i in range(n - 1): f = (j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i); ff.append(f)
        me = bpy.data.meshes.new('check'); me.from_pydata(vv, [], ff); at = me.attributes.new('kn', 'FLOAT_VECTOR', 'CORNER')
        for l_ in me.loops: c = me.vertices[l_.vertex_index].co; at.data[l_.index].vector = (c.x, c.z, 0)
        o = k._finish(me, 'check', m); f = o.data.polygons[len(o.data.polygons) // 2]
        if f.normal.y * s < 0: o.data.flip_normals()
def thumb():
    """green thumbhole stock"""
    P = M['Olive']; barrel(7.9, .172, .124); receiver(name='R-3'); bolt()
    st = ext('stock', [(4.05, .045), (4.10, -.06), (3.95, -.24), (3.60, -.315), (1.55, -.43), (1.36, -.70), (.10, -.70), (.0, -.50), (-.90, -.48)] + smooth([(-.98, -.48), (-1.13, -.55), (-1.24, -.78), (-1.38, -1.14), (-1.48, -1.33), (-1.64, -1.41), (-1.84, -1.43), (-2.04, -1.40), (-2.22, -1.28), (-2.42, -1.09), (-2.66, -1.03)], 3) + [(-3.90, -1.14), (-3.90, .03), (-2.35, .03), (-2.10, -.04), (-1.52, .02)], -.245, .245, P, .070, 5)
    cut(st, [lathe('ch', [(-1.60, .234), (2.2, .234), (2.3, .200), (5, .180)], 'Olive', n=36, bw=0)]); hole = [(-1.94 + (.34 if math.cos(a * math.pi / 14) > 0 else .42) * math.cos(a * math.pi / 14), -.55 + .25 * math.sin(a * math.pi / 14) - .12 * math.cos(a * math.pi / 14)) for a in range(28)]
    cut_join(st, [ext('h', hole, -.6, .6, P, 0), box('t', -.22, .96, -.5, -.12, -.03, .2, P, 0), ext('w', [(-3.0, -.38), (-3.62, -.38), (-3.62, -.84), (-2.92, -.80)], .20, .5, P, 0), ext('w', [(-3.0, -.38), (-3.62, -.38), (-3.62, -.84), (-2.92, -.80)], -.5, -.20, P, 0), box('tg', -.95, -.02, -.085, .085, -.9, -.44, P, 0)])
    for s in (-1, 1):
        d = 'Y' if s > 0 else '-Y'; [bolt_head(x, s * .245, z, d, .044) for x, z in ((3.72, -.12), (1.72, -.22), (-.25, -.28), (-1.28, -.18), (-2.62, -.16), (-3.72, -.16), (-3.72, -1.0))]
        for i in range(4): ext('grv', capsule(2.05 + i * .36, 2.33 + i * .36, -.19, .055, 5), s * .2452 - .0015, s * .2452 + .0015, M['Hole'], 0)
        side_text('QR  R-3', .085, 'Paint', .72, -.33, s * .2465)
    cheek(-2.50, -3.66, .235, 'Polymer', True, .175); wheel(-2.86, -.245, -.10, .07); wheel(-3.30, -.245, -.10, .07); [box('spacer', x - .028, x + .028, -.20, .20, -1.12, .01, M['Polymer'], .012) for x in (-3.95, -4.015)]; pad(-4.06, -1.17, .05, .195)
    guard(0, -.02); bipod(3.62, -.315); return 7.9
def heavy():
    """long and heavy: thick barrel, bare metal frame"""
    P = M['Grey']; barrel(8.9, .235, .178, 8); receiver(name='R-5'); bolt()
    prism('fore', chamfer(.300, -.44, .0, .07), 2.0, 5.3, 'Grey', .022); o = r.C.objects[-1]; cut(o, [lathe('ch', [(1.6, .248), (6, .248)], 'Grey', n=40, bw=0)]); cut_join(o, side_slots(2.32, 5, .58, .40, -.24, .10)); rail(2.16, 2.9, .185)
    b = ext('chassis', [(-1.52, .015), (2.02, .015), (2.02, -.44), (1.50, -.48), (1.38, -.70), (.08, -.70), (-.02, -.46), (-1.0, -.42), (-1.52, -.35)], -.285, .285, P, .034, 3); cut_join(b, [box('t', -.20, .94, -.4, -.14, -.045, .1, P, 0)] + [ext('p', [(.20, -.24), (1.40, -.24), (1.26, -.58), (.20, -.58)], s * .285 - .02, s * .285 + .02, P, 0) for s in (-1, 1)])
    for s in (-1, 1): side_text('QR  R-5', .11, 'Paint', .74, -.41, s * .2668); [bolt_head(x, s * .285, z, 'Y' if s > 0 else '-Y', .050) for x, z in ((-1.34, -.11), (-.42, -.24), (1.80, -.14), (1.80, -.34))]; [bolt_head(x, s * .300, -.24, 'Y' if s > 0 else '-Y', .040) for x in (2.16, 5.16)]
    guard(); grip(); lathe('tube', [(-4.0, .115), (-1.5, .115)], 'DarkSteel', (0, 0, -.13), n=36, bw=.01); lathe('tube', [(-4.0, .075), (-2.2, .075)], 'DarkSteel', (0, 0, -.86), n=28, bw=.01); lathe('nut', [(-1.72, .15), (-1.70, .165), (-1.56, .165), (-1.54, .15)], 'Black', (0, 0, -.13), teeth=(-1.71, -1.55, .012, 14), bw=0)
    ext('strut', [(-2.15, -.10), (-2.40, -.10), (-2.52, -.94), (-2.26, -.94)], -.105, .105, P, .03, 3); ext('strut', [(-3.72, .0), (-4.02, .0), (-4.02, -1.06), (-3.72, -1.02)], -.150, .150, P, .03, 3); cheek(-2.20, -3.56, .225, 'Polymer', True, .18); pad(-4.06, -1.16, .12, .18)
    for s in (-1, 1): [bolt_head(x, s * y, z, 'Y' if s > 0 else '-Y', .042) for x, y, z in ((-2.28, .105, -.22), (-2.38, .105, -.86), (-3.88, .15, -.13), (-3.88, .15, -.86))]
    bipod(4.7, -.44, 26, -8, .18); sweep('handle', [(2.02, .30, -.05), (2.0, .36, .25), (2.05, .34, .50), (2.3, .30, .58), (3.0, .26, .58), (3.25, .28, .5), (3.3, .30, .25), (3.3, .30, -.05)], .034, 'DarkSteel', 1, 10, 5); return 8.9
def semi():
    """self-loading, straight stock"""
    up = prism('upper', [(-.14, -.20), (.14, -.20), (.19, -.14), (.19, .12), (.13, .19), (-.13, .19), (-.19, .12), (-.19, -.14)], -1.34, 1.72, 'Black', .016); cut_join(up, [ext('port', [(-.08, -.05), (.98, -.05), (.98, .115), (-.08, .115)], -.5, -.09, M['Black'], 0)]); s0 = now(); lathe('carrier', [(-.30, .125), (1.1, .125)], 'Steel', (0, 0, .025), n=32, bw=0); group('Bolt', s0); ext('door', [(-.06, -.20), (.97, -.20), (.97, -.065), (-.06, -.065)], -.222, -.186, M['DarkSteel'], .012); lathe('assist', [(-.19, .07), (-.30, .07), (-.31, .055)], 'DarkSteel', (-.62, 0, .03), 'Y', teeth=(-.3, -.2, .008, 9), bw=0)
    lw = ext('lower', [(-1.40, -.17), (1.66, -.17), (1.66, -.40), (1.55, -.70), (.12, -.70), (.02, -.45), (-.88, -.42), (-1.10, -.46), (-1.40, -.36)], -.165, .165, M['Black'], .030, 3); box('well', .08, 1.60, -.205, .205, -.70, -.30, M['Black'], .034)
    for s in (-1, 1):
        d = 'Y' if s > 0 else '-Y'; [lathe('pin', [(s * .165, .045), (s * .178, .045), (s * .182, .036)], 'DarkSteel', (x, 0, -.245), 'Y', 16, bw=0) for x in (-1.12, -.52, -.18)]; ext('sel', [(-.86, -.20), (-.66, -.20), (-.62, -.235), (-.66, -.27), (-.86, -.25)], s * .175 - .015, s * .175 + .015, M['DarkSteel'], .008); side_text('QR  R-6', .085, 'Paint', .84, -.45, s * .2068); side_text('SAFE   FIRE', .040, 'Paint', -.78, -.315, s * .1668)
    hg = prism('hg', [(-.13, -.262), (.13, -.262), (.262, -.13), (.262, .13), (.14, .205), (-.14, .205), (-.262, .13), (-.262, -.13)], 1.74, 5.45, 'Tan', .018); cut(hg, [lathe('hb', [(1, .190), (6, .190)], 'Tan', n=36, bw=0)]); cut_join(hg, side_slots(2.05, 6, .56, .40, .0)); cut_join(hg, [ext('b', capsule(2.05 + i * .56, 2.45 + i * .56, 0, .08, 6), -.8, .8, M['Tan'], 0) for i in range(0)]) if False else None
    rail(-1.30, 5.40, .185); barrel(6.7, .125, .100, 0, x0=1.5); box('gasb', 5.5, 5.78, -.085, .085, -.10, .16, M['DarkSteel'], .02); guard(0, .02); grip(.08, .02, 'Polymer'); ext('charge', [(-1.52, .09), (-1.34, .09), (-1.34, .17), (-1.52, .17)], -.24, .24, M['Black'], .02); lathe('tube', [(-3.3, .118), (-1.36, .118)], 'Black', (0, 0, -.02), n=36, bw=0); lathe('nut', [(-1.52, .15), (-1.38, .15)], 'DarkSteel', (0, 0, -.02), teeth=(-1.52, -1.38, .014, 8), bw=0)
    st = ext('stock', [(-2.10, .13), (-2.10, -.17), (-2.42, -.22), (-3.30, -.80), (-3.86, -.90), (-3.90, .13)], -.155, .155, M['Tan'], .040, 3); cut_join(st, [ext('w', [(-2.72, -.22), (-3.62, -.22), (-3.62, -.70), (-3.32, -.64)], -.5, .5, M['Tan'], 0)]); cheek(-2.25, -3.55, .245, 'Polymer', False, .17); wheel(-3.0, -.155, -.02, .07); pad(-3.94, -.96, .16, .165); qd(-2.28, -.155, -.02); qd(-2.28, .155, -.02)
    for s in (-1, 1): bolt_head(-3.76, s * .155, -.05, 'Y' if s > 0 else '-Y', .038); bolt_head(-3.76, s * .155, -.80, 'Y' if s > 0 else '-Y', .038)
    bipod(4.9, -.262); return 6.7
def bull():
    """short: the magazine sits behind the grip"""
    P = M['Olive']; rc = prism('rec', chamfer(.195, -.30, .19, .05), -3.66, 2.30, 'Black', .016); cut_join(rc, [ext('port', [(-2.16, -.04), (-1.22, -.04), (-1.22, .12), (-2.16, .12)], -.5, -.10, M['Black'], 0)]); s0 = now(); lathe('carrier', [(-2.4, .12), (-1.1, .12)], 'Steel', (0, 0, .03), n=28, bw=0); box('handle', .62, .78, -.40, -.19, .02, .10, M['DarkSteel'], .02); group('Bolt', s0)
    sh = prism('shell', [(-.17, -.40), (.17, -.40), (.250, -.28), (.250, .06), (.20, .16), (-.20, .16), (-.250, .06), (-.250, -.28)], -.30, 2.72, 'Polymer', .030, 3); cut_join(sh, [ext('v', [(1.22 + i * .24, -.20), (1.32 + i * .24, -.20), (1.42 + i * .24, .05), (1.32 + i * .24, .05)], -.8, .8, M['Polymer'], 0) for i in range(5)] + [box('hs', .30, 1.05, -.8, -.2, .0, .12, M['Polymer'], 0)])
    bt = ext('butt', [(-1.00, .15), (-1.00, -.34), (-2.40, -.42), (-2.52, -.50), (-2.98, -.62), (-3.42, -1.16), (-3.82, -1.20), (-3.82, .17), (-3.6, .205), (-1.2, .205)], -.225, .225, P, .055, 4); cut_join(bt, [box('pt', -2.20, -1.18, -.5, -.18, -.06, .14, P, 0)]); cheek(-2.45, -3.60, .30, 'Polymer', False, .16); pad(-3.86, -1.22, .17, .20)
    box('well', -2.42, -1.08, -.215, .215, -.66, -.32, P, .035); rail(-2.1, 2.62, .185); barrel(4.5, .125, .105, 0, x0=2.2); lathe('gas', [(2.6, .05), (4.0, .05)], 'DarkSteel', (0, 0, .17), n=20, bw=0); box('fsb', 3.95, 4.15, -.075, .075, -.10, .25, M['DarkSteel'], .02)
    sg = now(); guard(); grip(0, 0, 'Polymer'); moved(sg, T((1.42, 0, .04)))
    for s in (-1, 1): side_text('QR  R-4', .085, 'Paint', -1.75, -.50, s * .2168); [bolt_head(x, s * y, z, 'Y' if s > 0 else '-Y', .042) for x, y, z in ((-3.62, .225, .02), (-3.62, .225, -1.02), (-2.62, .225, .02), (.0, .25, -.12), (2.52, .25, -.12))]
    qd(-3.0, -.225, .0); qd(-3.0, .225, .0); ext('catch', [(-1.06, -.56), (-.96, -.56), (-.94, -.74), (-1.02, -.76)], -.09, .09, M['DarkSteel'], .014); bipod(2.45, -.40, 24, -9, -.1); return 4.5
# ================================================= together
def build(frame='chassis', sc=None, mag=None, muz=None, name='Rifle', new_materials=True):
    """a part: None takes the usual one of the frame, '' leaves it out"""
    d = DEFAULT[frame]; sc, mag, muz = (d[i] if v is None else v for i, v in enumerate((sc, mag, muz)))
    if new_materials or not M: k.materials()
    r.C = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(r.C); s0 = now(); end = globals()[frame]()
    if mag:
        t = now(); magazine(mag); moved(t, T({'bull': (-2.42, 0, .07), 'semi': (.14, 0, .04)}.get(frame, (0, 0, 0))))
    if muz: muzzle(muz, end, frame == 'heavy')
    else: t = now(); lathe('bore', [(end + .0005, .056), (end + .001, .056)], 'Hole', n=20, bw=0); group('Body', t)
    if sc: t = now(); scope(sc); moved(t, T({'semi': (.10, 0, 0), 'bull': (.55, 0, 0)}.get(frame, (0, 0, 0))))
    for o in r.C.objects:
        if not o.get('cutter') and 'grp' not in o: o['grp'] = 'Body'
    k.weigh(); bpy.context.view_layer.update(); return end
