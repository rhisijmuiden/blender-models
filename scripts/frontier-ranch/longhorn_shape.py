"""Body shape of the longhorn cow as one smooth distance field (numpy only).

The cow is a set of lofts, ellipsoids and sculpting brushes that flow into each other.
Coordinates: x to the side, f forward (Blender -Y), z up, in metres. Only the half x >= 0 is
computed; the other half is its mirror image.
"""
import numpy as np
from concurrent.futures import ThreadPoolExecutor

V = lambda *a: np.array(a, 'f8')
unit = lambda v: np.asarray(v, 'f8') / np.linalg.norm(v)

# ---- the head has its own frame: h from the poll to the nose, d out of the forehead ----
TILT = np.radians(50.)
POLL = V(0, .855, 1.415)
HA = V(0, np.cos(TILT), -np.sin(TILT))
HN = V(0, np.sin(TILT), np.cos(TILT))
EYE_R = .0245
EYE = (.0900, .152, .004)                       # x, h, d of the eyeball


def head(x, h, d):
    """head coordinates -> world (x, f, z)"""
    return V(x, 0, 0) + POLL + HA * h + HN * d


def spline(P, n):
    """Catmull-Rom through the rows of P, n steps per piece."""
    P = np.asarray(P, 'f8'); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, e = Q[i - 1:i + 3]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out + [P[-1]])


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Field:
    def __init__(s, lo, hi, step):
        s.h = step; s.lo = V(*lo); n = np.ceil((V(*hi) - s.lo) / step).astype(int) + 1
        s.ax = [(s.lo[i] + np.arange(n[i]) * step).astype('f4') for i in range(3)]
        s.D = np.full(n, .5, 'f4')

    def box(s, lo, hi):
        sl = []
        for i in range(3):
            a = int(np.clip(np.floor((lo[i] - s.lo[i]) / s.h), 0, len(s.ax[i]))); b = int(np.clip(np.ceil((hi[i] - s.lo[i]) / s.h) + 1, 0, len(s.ax[i])))
            if b - a < 2: return None
            sl.append(slice(a, b))
        sl = tuple(sl); X = s.ax[0][sl[0]][:, None, None]; F = s.ax[1][sl[1]][None, :, None]; Z = s.ax[2][sl[2]][None, None, :]
        return sl, X, F, Z

    def _smin(s, sl, d, k):
        a = s.D[sl]; q = np.maximum(k - np.abs(a - d), 0) / k
        s.D[sl] = np.minimum(a, d) - q * q * k * .25

    def _smax(s, sl, d, k):
        a = s.D[sl]; q = np.maximum(k - np.abs(a - d), 0) / k
        s.D[sl] = np.maximum(a, d) + q * q * k * .25

    def local(s, c, R, reach):
        """box round c; gives coordinates along the rows of R"""
        b = s.box(c - reach, c + reach)
        if b is None: return None
        sl, X, F, Z = b; X = X - c[0]; F = F - c[1]; Z = Z - c[2]
        return sl, [(X * float(r[0]) + F * float(r[1]) + Z * float(r[2])) for r in R]

    # -- solids --
    def ell(s, c, r, R=np.eye(3), k=.03, op='add'):
        c = V(*c); r = V(*r); reach = r.max() + k + .03; b = s.local(c, R, reach)
        if b is None: return
        sl, q = b
        k0 = np.sqrt(sum((u / a) ** 2 for u, a in zip(q, r.astype('f4')))); k1 = np.sqrt(sum((u / a ** 2) ** 2 for u, a in zip(q, r.astype('f4')))) + 1e-6
        d = k0 * (k0 - 1) / k1
        if op == 'add': s._smin(sl, d, k)
        else: s._smax(sl, -d, k)

    def loft_d(s, pts, side=(1, 0, 0), n=6, margin=.05):
        """distance to an elliptical tube; pts rows: x f z radius-along-side radius-across"""
        P = spline(pts, n); r = P[:, 3:].max() + margin; b = s.box(P[:, :3].min(0) - r, P[:, :3].max(0) + r)
        if b is None: return None
        sl, X, F, Z = b; shape = tuple(len(s.ax[i][sl[i]]) for i in range(3)); side = V(*side)

        def part(I):
            best = np.full(shape, 9., 'f4')
            for i in I:
                A, B = P[i], P[i + 1]; ab = B[:3] - A[:3]; L = ab @ ab; T = ab / np.sqrt(L); u = unit(side - T * (side @ T)); w = np.cross(T, u)
                px, pf, pz = X - float(A[0]), F - float(A[1]), Z - float(A[2])
                t = np.clip((px * float(ab[0]) + pf * float(ab[1]) + pz * float(ab[2])) / float(L), 0, 1)
                px = px - t * float(ab[0]); pf = pf - t * float(ab[1]); pz = pz - t * float(ab[2])
                ra = float(A[3]) + t * float(B[3] - A[3]); rb = float(A[4]) + t * float(B[4] - A[4]); rt = np.minimum(ra, rb)
                a = px * float(u[0]) + pf * float(u[1]) + pz * float(u[2]); c = px * float(w[0]) + pf * float(w[1]) + pz * float(w[2]); e = px * float(T[0]) + pf * float(T[1]) + pz * float(T[2])
                k0 = np.sqrt((a / ra) ** 2 + (c / rb) ** 2 + (e / rt) ** 2); k1 = np.sqrt((a / ra ** 2) ** 2 + (c / rb ** 2) ** 2 + (e / rt ** 2) ** 2) + 1e-5
                best = np.minimum(best, np.where(k0 < .02, -rt, k0 * (k0 - 1) / k1))
            return best
        m = len(P) - 1; best = None
        with ThreadPoolExecutor(8) as ex:
            for g in ex.map(part, [range(i, min(i + 6, m)) for i in range(0, m, 6)]): best = g if best is None else np.minimum(best, g)
        return sl, best

    def loft(s, pts, side=(1, 0, 0), k=.03, op='add', n=6):
        b = s.loft_d(pts, side, n, k + .03)
        if b is None: return
        (s._smin if op == 'add' else s._smax)(b[0], b[1] if op == 'add' else -b[1], k)

    # -- sculpting brushes: amp > 0 raises the skin, < 0 presses it in --
    def brush(s, c, r, amp, R=np.eye(3)):
        c = V(*c); r = V(*r); b = s.local(c, R, r.max() * 2.3)
        if b is None: return
        sl, q = b; s.D[sl] -= amp * np.exp(-np.minimum(sum((u / a) ** 2 for u, a in zip(q, r.astype('f4'))) * 1.0, 30)).astype('f4')

    def stroke(s, pts, width, amp, n=6):
        """a soft ridge or groove along a line"""
        P = np.array([list(p[:3]) + [1, 1] for p in pts], 'f8'); P = spline(P, n); r = width * 2.6; b = s.box(P[:, :3].min(0) - r, P[:, :3].max(0) + r)
        if b is None: return
        sl, X, F, Z = b; best = None; m = len(P) - 1
        for i in range(m):
            A, B = P[i][:3], P[i + 1][:3]; ab = B - A; L = max(ab @ ab, 1e-9)
            px, pf, pz = X - float(A[0]), F - float(A[1]), Z - float(A[2]); t = np.clip((px * float(ab[0]) + pf * float(ab[1]) + pz * float(ab[2])) / float(L), 0, 1)
            d2 = (px - t * float(ab[0])) ** 2 + (pf - t * float(ab[1])) ** 2 + (pz - t * float(ab[2])) ** 2
            w = np.sqrt(np.maximum(np.sin(np.pi * np.clip((i + t) / m, 0, 1)), 0)); e = np.exp(-d2 / float(width) ** 2) * w
            best = e if best is None else np.maximum(best, e)
        s.D[sl] -= amp * best.astype('f4')

    def skin(s, f, z, x=0.):
        """how far to the side the skin lies at this place; x when there is no body"""
        i, j = (int(np.clip(round((v - s.lo[a]) / s.h), 0, len(s.ax[a]) - 1)) for v, a in ((f, 1), (z, 2))); c = s.D[:, i, j]; k = np.nonzero(c < 0)[0]
        if len(k) == 0 or k[-1] + 1 >= len(c): return x
        k = k[-1]; return float(s.ax[0][k] + s.h * c[k] / (c[k] - c[k + 1]))

    def sections(s, axis, table, place, lo, hi, k):
        """body of cross-sections. table rows: position top bottom half-width height-of-width upper-power lower-power"""
        b = s.box(lo, hi)
        if b is None: return
        sl, X, F, Z = b; X = X.astype('f4'); p, v = place(F, Z)
        T = np.asarray(table, 'f8'); fine = spline(T, 12); o = np.argsort(fine[:, 0]); fine = fine[o]
        g = [np.interp(p, fine[:, 0], fine[:, i]).astype('f4') for i in range(1, 7)]; top, bot, hw, zw, nu, nl = g
        end = np.maximum(p - fine[-1, 0], fine[0, 0] - p).astype('f4')
        up = v > zw; q = np.where(up, (v - zw) / np.maximum(top - zw, 1e-3), (zw - v) / np.maximum(zw - bot, 1e-3)).astype('f4'); e = np.where(up, nu, nl).astype('f4')
        a = np.abs(X) / hw; G = (np.power(a + 1e-6, e) + np.power(q + 1e-6, e)) ** (1 / e)
        # G grows linearly from the axis: divide by its slope to get a distance
        gr = np.gradient(G, s.h); gl = np.maximum(np.sqrt(sum(u * u for u in gr)), 1 / np.maximum(hw, np.maximum(top - zw, zw - bot)))
        d = np.clip((G - 1) / gl, -.3, .5).astype('f4'); q = np.maximum(.03 - np.abs(d - end), 0) / .03; s._smin(sl, np.maximum(d, end) + q * q * .0075, k)


# f top bottom half-width height-of-width upper lower
TORSO = [(-.93, 1.212, 1.05, .080, 1.13, 2.0, 2), (-.88, 1.262, .98, .122, 1.13, 1.9, 2), (-.78, 1.296, .90, .150, 1.11, 1.75, 2.1), (-.64, 1.324, .83, .168, 1.08, 1.8, 2.1),
         (-.50, 1.338, .775, .190, 1.06, 1.8, 2.1), (-.36, 1.322, .738, .204, 1.00, 1.55, 2.1), (-.18, 1.306, .695, .226, .95, 1.55, 2.1), (.02, 1.300, .658, .238, .93, 1.55, 2.1), (.20, 1.312, .640, .218, .93, 1.5, 2.1),
         (.36, 1.344, .640, .172, .95, 1.35, 2.1), (.48, 1.336, .668, .142, .97, 1.4, 2), (.56, 1.290, .715, .112, .98, 1.7, 2), (.61, 1.23, .78, .075, 1.0, 2, 2)]
# h top bottom half-width height-of-width upper lower
HEAD = [(-.03, .030, -.100, .064, -.03, 2.2, 2), (.02, .047, -.138, .090, -.022, 2.6, 2), (.08, .052, -.170, .101, -.016, 2.9, 1.8), (.14, .050, -.186, .101, -.014, 2.9, 1.7),
        (.20, .044, -.180, .087, -.016, 2.6, 1.75), (.27, .038, -.163, .075, -.02, 2.5, 1.9), (.34, .034, -.141, .067, -.026, 2.5, 2), (.40, .031, -.125, .065, -.032, 2.5, 2.1), (.445, .025, -.115, .066, -.036, 2.5, 2.3), (.475, .012, -.100, .057, -.038, 2.3, 2.2)]

FORE = [(.126, .435, .87, .052, .098), (.131, .405, .79, .053, .088), (.127, .398, .70, .046, .070), (.121, .402, .60, .036, .050), (.117, .406, .51, .030, .0365), (.115, .411, .455, .0385, .0405), (.115, .409, .415, .0355, .0390),
        (.115, .398, .365, .0240, .0300), (.115, .394, .28, .0205, .0270), (.115, .391, .195, .0240, .0300), (.115, .393, .15, .0325, .0345), (.115, .408, .105, .0300, .0310), (.115, .420, .075, .032, .034)]
HIND = [(.110, -.66, 1.06, .070, .150), (.134, -.59, .93, .076, .150), (.140, -.565, .82, .068, .128), (.134, -.615, .725, .051, .088), (.126, -.695, .635, .036, .055), (.121, -.752, .565, .0345, .0490), (.118, -.768, .505, .0335, .0455),
        (.117, -.763, .44, .0260, .0370), (.117, -.755, .35, .0222, .0310), (.117, -.748, .25, .0222, .0305), (.117, -.742, .19, .0260, .0340), (.117, -.735, .148, .0335, .0375), (.117, -.716, .103, .0310, .0330), (.117, -.702, .075, .033, .035)]
FOOT = {'fore': (.115, .408), 'hind': (.117, -.715)}                 # middle of the hoof at the coronet
TAIL = [(0, -.840, 1.262, .030, .026), (0, -.915, 1.248, .029, .026), (0, -.966, 1.185, .023, .023), (0, -.985, 1.08, .0185, .0185), (0, -.992, .94, .0155, .0155), (0, -.995, .80, .013, .013), (0, -.997, .68, .012, .012)]
SWITCH = [(0, -.997, .72, .013, .013), (0, -1.0, .66, .025, .026), (0, -1.004, .58, .038, .040), (0, -1.005, .49, .043, .045), (0, -1.003, .40, .036, .038), (0, -.998, .33, .019, .020), (0, -.994, .285, .005, .005)]
EAR = dict(base=(.090, .050, -.045), dir=(.93, -.27, -.26), face=(.10, .80, -.35), length=.205, width=.053)


def rot(axis, deg):
    a = unit(axis); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K)


def frame(long, side=(1, 0, 0)):
    """rows: side-ish, third, long"""
    l = unit(long); u = unit(V(*side) - l * (V(*side) @ l)); return np.array([u, np.cross(l, u), l])


def ear_frame():
    u = unit(HA * EAR['dir'][1] * 0 + V(EAR['dir'][0], EAR['dir'][1], EAR['dir'][2])); w = V(*EAR['face']); w = unit(w - u * (w @ u)); return u, np.cross(w, u), w


def build(lo=(-.0125, -1.06, -.01), hi=(.42, 1.20, 1.50), step=.005):
    s = Field(lo, hi, step); HR = np.array([[1, 0, 0], HA, HN])
    H = lambda x, h, d: tuple(head(x, h, d))
    # ------------------------------------------------ trunk
    s.sections('f', TORSO, lambda F, Z: (F, Z), (-1, -1.0, .55), (.42, .78, 1.42), .02)
    s.loft([(0, .34, 1.085, .112, .245), (0, .50, 1.120, .104, .205), (0, .62, 1.165, .088, .170), (0, .73, 1.228, .076, .142), (0, .81, 1.292, .072, .120), (0, .865, 1.345, .070, .084)], k=.045, n=16)
    s.loft([(0, .800, 1.12, .022, .040), (0, .765, 1.000, .023, .066), (0, .705, .880, .026, .080), (0, .630, .780, .032, .078), (0, .53, .715, .040, .055), (0, .42, .675, .040, .035)], k=.055)     # dewlap
    s.ell((0, .550, .840), (.088, .100, .115), k=.07)                                         # brisket
    # ------------------------------------------------ hindquarters
    s.loft([(.080, -.450, 1.266, .022, .022), (.135, -.470, 1.252, .026, .026), (.168, -.494, 1.230, .034, .032), (.170, -.540, 1.200, .030, .028), (.150, -.620, 1.165, .024, .024)], side=(0, 1, 0), k=.085)     # hip bone, its corner is the hook
    s.ell((.094, -.922, 1.150), (.030, .038, .042), k=.055)                                     # pin
    s.ell((.106, -.665, 1.00), (.078, .172, .215), frame((0, .28, 1)), k=.06)                  # thigh
    s.loft([(.084, -.878, 1.11, .050, .052), (.100, -.858, .98, .058, .060), (.113, -.818, .85, .054, .060), (.120, -.768, .73, .040, .048), (.122, -.768, .665, .025, .032)], k=.045)   # back of the thigh
    s.ell((.146, -.458, .838), (.046, .070, .100), frame((0, -.25, 1)), k=.06)                  # stifle
    s.loft(HIND, k=.04)
    s.loft([(.126, -.785, .74, .018, .022), (.122, -.806, .66, .0125, .018), (.119, -.824, .595, .0160, .018), (.118, -.806, .55, .018, .022)], k=.018)      # tendon and point of the hock
    s.ell((.121, -.772, .660), (.0125, .040, .085), k=.022); s.ell((.122, -.715, .775), (.034, .060, .075), k=.05)
    # ------------------------------------------------ shoulder and front legs
    R = frame((-.10, -.42, 1))
    s.ell((.122, .450, 1.085), (.042, .108, .215), R, k=.05)                                    # shoulder blade
    s.ell((.138, .385, .900), (.047, .102, .112), frame((0, .5, 1)), k=.05)                     # triceps
    s.ell((.120, .535, .955), (.040, .046, .078), frame((0, .4, 1)), k=.085)                    # point of the shoulder
    s.loft(FORE, k=.04)
    s.ell((.124, .316, .778), (.023, .030, .036), k=.03)                                        # elbow
    # ------------------------------------------------ udder
    s.ell((0, -.475, .668), (.092, .115, .085), k=.05)
    for x, f in ((.048, -.415), (.045, -.515)): s.loft([(x, f, .605, .017, .017), (x * 1.06, f, .570, .0115, .0115), (x * 1.1, f + .002, .545, .0085, .0085)], k=.02)
    # ------------------------------------------------ tail
    s.loft(TAIL, k=.03); s.loft(SWITCH, k=.012)
    b = s.box((-.1, -1.07, .27), (.1, -.94, .70))                                              # locks in the switch
    if b is not None:
        sl, X, F, Z = b; w = np.arctan2(X, F + 1.003 + .006 * np.sin(Z * 21)); m = smooth((.68 - Z) / .10)
        s.D[sl] += (m * (.0042 * np.cos(7 * w + 3 * np.sin(Z * 17)) + .0026 * np.cos(13 * w - Z * 30))).astype('f4')
    # ------------------------------------------------ head
    place = lambda F, Z: ((F - POLL[1]) * HA[1] + (Z - POLL[2]) * HA[2], (F - POLL[1]) * HN[1] + (Z - POLL[2]) * HN[2])
    c = head(0, .22, -.06); s.sections('h', HEAD, place, c - .36, c + .36, .035)
    s.ell(H(.066, .145, -.085), (.026, .078, .066), HR, k=.035)                                 # cheek muscle
    s.ell(H(.046, .125, -.160), (.022, .050, .022), HR, k=.03)                                  # jaw angle
    s.ell(H(0, -.008, .012), (.062, .042, .048), HR, k=.04)                                      # poll knob
    s.ell(H(.078, .005, -.004), (.036, .032, .032), HR, k=.035)                                 # horn base
    s.ell(H(0, .438, -.026), (.067, .066, .056), HR, k=.03)
    s.ell(H(.032, .462, -.014), (.034, .034, .036), HR, k=.025)                                  # muzzle pads
    s.ell(H(.015, .440, -.100), (.042, .054, .025), HR, k=.022)                                 # chin
    s.ell(H(.034, .36, -.055), (.020, .060, .030), HR, k=.03)                                   # lip muscle
    # ears
    u, v, w = ear_frame(); E = head(*EAR['base']); L = EAR['length']
    s.loft([tuple(E - u * .02) + (.024, .024), tuple(E + u * .03) + (.021, .021), tuple(E + u * .055) + (.016, .015)], side=tuple(v), k=.025)
    b = s.local(E + u * L * .5, np.array([u, v, w]), L * .72)
    if b is not None:
        sl, (a, c, e) = b; t = a / L + .5; tc = np.clip(t, 0, 1)
        half = EAR['width'] * np.clip(np.sin(np.pi * np.clip(tc * .86 + .14, 0, 1) ** .92), 0, 1) ** .72 + .0005
        curve = .30 * (c / EAR['width']) ** 2 * EAR['width'] * (1.35 - tc) + .018 * tc ** 2 - .006       # a cup, tip bent forward
        thick = .0062 - .0022 * tc; q = np.sqrt(np.maximum(1 - (c / half) ** 2, 0)); d = np.abs(e - curve) - thick * (.45 + .55 * q)
        side = np.abs(c) - half; end = np.maximum(t - 1, .07 - t) * L; d = np.maximum(d, np.maximum(side, end)); s._smin(sl, (d * .8).astype('f4'), .012)
    # eye: raised orbit, ball, almond opening between two lids
    ex, eh, ed = EYE
    s.ell(H(ex - .006, eh - .004, ed + .004), (.029, .043, .036), HR, k=.03)
    s.ell(H(ex - .014, eh - .028, ed + .030), (.028, .034, .018), HR, k=.03)                     # brow
    b = s.local(head(ex, eh, ed), HR, .05)
    if b is not None:
        sl, (a, c, e) = b; r = np.sqrt(a * a + c * c + e * e); shell = r - (EYE_R + .0042)       # lids hug the ball
        s._smin(sl, np.maximum(shell, -a - .004).astype('f4'), .006)
        r1 = .0280; off = .0130; e2 = e + c * .18; almond = np.maximum(np.sqrt(c * c + (e2 + off) ** 2) - r1, np.sqrt(c * c + (e2 - off) ** 2) - r1)
        s._smax(sl, -np.maximum(almond, .004 - a).astype('f4'), .0022)                              # opening
        s._smax(sl, -(r - EYE_R * .985).astype('f4'), .0015)                                       # room for the ball
    rim = lambda sg: [tuple(head(ex, eh, ed) + np.array([1, 0, 0]) * np.sqrt(max((EYE_R + .004) ** 2 - q * q - z * z, 0)) + HA * q + HN * z) for q in np.linspace(-.0235, .0235, 7) for z in [sg * (np.sqrt(max(r1 * r1 - q * q, 0)) - off + .0025) - q * .18]]
    s.stroke(rim(1), .0036, .0042); s.stroke(rim(-1), .0032, .0030)                            # thick lid edges
    cr = lambda x, h, d: H(x, eh + h, ed + d)
    s.stroke([cr(.094, -.030, -.002), cr(.098, -.018, .019), cr(.097, .002, .024), cr(.092, .022, .014)], .0032, -.0022)      # crease over the eye
    s.stroke([cr(.094, -.022, -.018), cr(.096, .0, -.023), cr(.089, .022, -.016)], .003, -.0018)
    s.stroke([cr(.090, -.018, -.028), cr(.092, .004, -.032), cr(.085, .024, -.023)], .003, -.0012)
    # nostril: a comma with a raised rim, open to the front and side
    s.ell(H(0.0451, .468, .004), (.022, .025, .021), HR, k=.016)
    s.loft([H(0.0253, .499, -.008) + (.0065, .0085), H(0.0374, .496, .002) + (.0090, .0115), H(0.0506, .485, .010) + (.0088, .0110), H(0.0611, .470, .013) + (.0060, .0075), H(0.0671, .456, .009) + (.0025, .0040)], side=tuple(HA), k=.006, op='cut')
    s.loft([H(0.0374, .496, .000) + (.0085, .0095), H(0.0330, .470, -.004) + (.007, .008), H(0.0308, .452, -.010) + (.004, .004)], side=tuple(HN), k=.008, op='cut')
    # mouth
    mouth = [(.0, .505, -.068), (.026, .498, -.068), (.049, .477, -.069), (.062, .447, -.070), (.066, .412, -.071), (.066, .380, -.070), (.067, .357, -.066)]
    s.loft([H(*p) + (.012 if i < 5 else .007, .0016) for i, p in enumerate(mouth)], side=(1, 0, 0), k=.007, op='cut', n=8)
    s.stroke([H(x * 1.02, h, d + .010) for x, h, d in mouth], .008, .0020); s.stroke([H(x * .98, h, d - .010) for x, h, d in mouth], .008, .0018)
    s.stroke([H(.0, .515, -.01), H(.0, .510, -.035), H(0, .508, -.055)], .0035, -.0035)               # groove in the upper lip
    # ------------------------------------------------ bones and muscles of the head
    s.stroke([H(.098, .175, -.030), H(.088, .22, -.040), H(.070, .275, -.046), H(.056, .325, -.048)], .012, .0045)     # cheekbone ridge
    s.brush(H(.082, .235, -.085), (.03, .045, .028), -.006, HR); s.brush(H(.060, .29, -.005), (.03, .05, .022), -.0045, HR)
    s.brush(H(.100, .095, -.035), (.03, .025, .022), -.006, HR); s.brush(H(0, .11, .055), (.045, .05, .03), -.0035, HR)
    s.brush(H(.058, .25, -.150), (.03, .06, .02), -.005, HR)
    s.stroke([H(.072, .175, -.055), H(.062, .24, -.088), H(.054, .29, -.100)], .006, .0018)                      # face vein
    s.stroke([H(.050, .33, -.075), H(.052, .37, -.084), H(.048, .41, -.088)], .005, -.0016)
    for i in range(4): s.stroke([H(.052 - i * .001, .352 + i * .018, -.046), H(.045, .366 + i * .018, -.018), H(.034, .374 + i * .018, .008)], .0042, -.0011)     # wrinkles over the nose
    # ------------------------------------------------ body: bones, hollows, muscles
    B = s.brush; S = s.stroke
    on = lambda pts: [(s.skin(f, z, .15), f, z) for f, z in pts]                                                   # a line over the skin
    at = lambda f, z: on([(f, z)])[0]
    B(at(-.375, 1.15), (.055, .085, .075), -.026); B(at(-.42, 1.03), (.05, .075, .08), -.014); B(at(-.34, .95), (.05, .07, .10), -.010)     # hollow in front of the hip
    B((.11, -.71, 1.27), (.055, .13, .05), -.016); B((.052, -.865, 1.235), (.030, .05, .05), -.016)                # between hook and pin, beside the tail head
    B((.05, -.20, 1.305), (.028, .36, .035), .006); B((.100, -.12, 1.265), (.04, .28, .030), -.006)                # loin muscle beside the spine
    for f in np.arange(-.62, .36, .062): B((0, f, 1.33), (.014, .019, .035), .0050)                                # spine
    S(on([(-.41, 1.215), (-.29, 1.195), (-.16, 1.185)]), .018, .0055)                                            # ends of the loin bones
    for i, f in enumerate(np.linspace(.185, -.255, 8)):                                                            # ribs
        S(on([(f + .035, 1.17), (f + .005, 1.06), (f - .035, .94), (f - .070, .83), (f - .085, .76)]), .0155, (.0008 + .0044 * smooth(i / 5)) * (1 + .3 * np.sin(i * 2.3)))
    S(on([(.245, 1.20), (.255, 1.06), (.240, .92), (.215, .78)]), .032, -.013)                                     # behind the shoulder
    S(on([(.345, 1.285), (.405, 1.19), (.470, 1.07), (.535, .965)]), .015, .0090)                                  # spine of the shoulder blade
    S(on([(.285, 1.235), (.335, 1.11), (.395, .99)]), .026, -.0045); S(on([(.47, 1.20), (.515, 1.09), (.545, 1.02)]), .020, -.0070)
    S(on([(.505, .905), (.43, .865), (.335, .835)]), .015, -.0065); S(on([(.475, 1.0), (.385, .96), (.305, .885)]), .014, -.0055)     # triceps heads
    S(on([(.595, .985), (.665, 1.085), (.745, 1.175), (.805, 1.235)]), .020, -.0070)                                # jugular groove
    S(on([(.53, 1.18), (.64, 1.245), (.755, 1.325)]), .030, .0060)                                                 # neck muscle
    for i in range(5): S(on([(.585 + i * .045, 1.20 + i * .024), (.620 + i * .043, 1.09 + i * .030), (.655 + i * .034, .98 + i * .042)]), .010, -.0030)      # folds in the neck
    for i in range(5): S([(.018, .655 + i * .028, .79 + i * .072), (.017, .640 + i * .028, .87 + i * .068), (.030, .620 + i * .028, .96 + i * .055)], .010, -.0030)          # folds in the dewlap
    S([(.095, .50, .72), (.11, .46, .80), (.14, .47, .88)], .018, -.007)
    # thigh and leg
    S(on([(-.685, 1.17), (-.71, 1.03), (-.735, .90), (-.728, .84)]), .015, -.0085)                                  # between the thigh muscles
    S(on([(-.835, 1.09), (-.825, .96), (-.80, .83)]), .013, -.0060)
    S(on([(-.505, 1.175), (-.505, 1.05), (-.475, .93)]), .030, .0060)                                              # front edge of the thigh
    S(on([(-.375, .86), (-.365, .80)]) + [(.10, -.36, .745)], .024, .010)                                          # flank fold
    S(on([(-.55, .80), (-.60, .72), (-.66, .62)]), .010, -.0045); S(on([(-.63, .80), (-.68, .71), (-.725, .63)]), .009, -.0045)
    S([(.150, -.765, .71), (.140, -.775, .645), (.138, -.780, .59)], .010, -.0035)                                # in front of the tendon
    B((.150, -.74, .525), (.02, .03, .03), .003); B((.118, -.695, .53), (.03, .012, .04), .003)
    for name, f0, s0 in (('fore', .400, 0), ('hind', -.722, 0)):
        x = FOOT[name][0]; b0 = f0 - .012
        for sx in (-1, 1): S([(x + sx * .024, b0, .40), (x + sx * .0235, b0 - .003, .30), (x + sx * .026, b0 - .004, .20)], .0052, -.0034)        # tendon groove
        S([(x, f0 + .03, .38), (x, f0 + .03, .28), (x, f0 + .03, .19)], .010, .0012)
    S(on([(.395, .73), (.398, .63), (.405, .53)]), .010, -.0045); S(on([(.43, .75), (.43, .65), (.43, .56)]), .012, .0035)
    B((.115, .447, .44), (.026, .012, .035), .0035); S([(.14, .447, .475), (.115, .452, .48), (.09, .447, .475)], .005, -.0016); S([(.14, .442, .402), (.115, .447, .40), (.09, .442, .402)], .005, -.0016)
    B((.115, .365, .445), (.022, .012, .03), .004)
    S(on([(.14, .735), (.02, .742), (-.10, .757), (-.24, .785)]), .0120, .0022)                       # milk vein
    S([(.0, .3, .638), (.0, .0, .660), (.0, -.3, .722)], .02, .003)
    # dewclaws, pasterns, hooves
    for name, (x, f) in FOOT.items():
        for sx in (-1, 1):
            s.ell((x + sx * .019, f - .040, .116), (.0105, .0125, .0175), frame((0, -.35, 1)), k=.014)
            S([(x + sx * .03, f + .025, .135), (x + sx * .034, f - .005, .128), (x + sx * .028, f - .032, .122)], .006, -.0015)
        b = s.box((x - .09, f - .11, -.02), (x + .09, f + .16, .13))
        if b is None: continue
        sl, X, F, Z = b; both = None
        for sx in (-1, 1):
            t = np.clip((.078 - Z) / .078, -.3, 1.1); cf = f + .006 + t * .034; rl = .0395 + .0195 * t; rx = .0235 + .0060 * t; cx = x + sx * (.0262 + .0045 * t)
            a = (X - cx) / rx; c = (F - cf) / rl; a = a * (1 + .24 * np.clip(c, -1, 1.2))                       # narrower toe
            g = np.sqrt(a * a + c * c) + 1e-5; d = (g - 1) * np.minimum(rx, rl) * .95
            cap = Z - (.066 + .30 * np.clip(F - f, -.06, .03)); q = np.maximum(.028 - np.abs(d - cap), 0) / .028; d = np.maximum(d, cap) + q * q * .007; d = np.maximum(d, -Z)
            both = d if both is None else np.minimum(both, d)
        groove = None; s._smin(sl, both.astype('f4'), .014)
        s.ell((x, f + .050, .070), (.0035, .030, .022), k=.010, op='cut')                                         # cleft between the claws
        s.ell((x, f - .040, .040), (.0035, .022, .030), k=.008, op='cut')
    # nothing under the floor
    z = s.ax[2]; s.D = np.maximum(s.D, -z[None, None, :])
    return s


def gradient(s):
    return np.stack(np.gradient(s.D, s.h), -1).astype('f4')


def sample(A, s, P):
    """trilinear values of grid A at world points P (x taken as |x|)"""
    q = (np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - s.lo) / s.h; q = np.clip(q, 0, np.array(A.shape[:3]) - 1.001).astype('f4'); i = q.astype('i4'); t = q - i; out = 0
    for c in range(8):
        o = [(c >> j) & 1 for j in range(3)]; w = 1
        for j in range(3): w = w * (t[:, j] if o[j] else 1 - t[:, j])
        v = A[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]]; out = out + (v * w if A.ndim == 3 else v * w[:, None])
    return out


# ---- horns: out and a little forward, then up, tips turned back (offsets from the poll: x f z) ----
HORN = [(.045, .004, .002), (.100, .006, .006), (.180, .016, .002), (.290, .040, .006), (.410, .070, .034), (.530, .088, .092), (.630, .080, .175), (.700, .048, .270), (.738, .006, .355), (.750, -.036, .425)]
