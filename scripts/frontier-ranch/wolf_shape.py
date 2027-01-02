"""Body shape of the grey wolf as one smooth distance field (numpy only).

The wolf is a set of cross-sections, lofts, ellipsoids, sculpting brushes and locks of fur that flow into each other.
Coordinates: x to the side, f forward (Blender -Y), z up, in metres. Only the half x >= 0 is
computed; the other half is its mirror image.
"""
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

V = lambda *a: np.array(a, 'f8')
unit = lambda v: np.asarray(v, 'f8') / np.linalg.norm(v)
units = lambda v: v / np.maximum(np.sqrt((v * v).sum(-1, keepdims=True)), 1e-9)

# ---- the head has its own frame: h from the back of the skull to the nose, d out of the forehead ----
TILT = np.radians(13.)
POLL = V(0, .472, .884)
HS = 1.08                                       # size of the head; its pieces are written down at size 1
HA = V(0, np.cos(TILT), -np.sin(TILT))
HN = V(0, np.sin(TILT), np.cos(TILT))
HR = np.array([[1, 0, 0], HA, HN])
EYE_R = .0135
EYE = (.0330, .1270, -.0105)                    # x, h, d of the eyeball


def head(x, h, d):
    """head coordinates -> world (x, f, z)"""
    return POLL + HS * (V(x, 0, 0) + HA * h + HN * d)


def head1(x, h, d): return V(x, 0, 0) + POLL + HA * h + HN * d          # the same at size 1
def size1(P): return POLL + (P - POLL) / HS


def eye_frame():
    """world directions: where the eye looks, along the slit to the outer corner, up"""
    a = unit(V(.64, .69, .34) @ HR); e = V(.68, -.70, .13) @ HR; e = unit(e - a * (e @ a)); u = np.cross(a, e); return a, e, u * np.sign(u[2])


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
    def ell(s, c, r, R=np.eye(3), k=.03, op='add', pad=.03):
        c = V(*c); r = V(*r); reach = r.max() + k + pad; b = s.local(c, R, reach)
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

        ax = [s.ax[i][sl[i]] for i in range(3)]; best = np.full(shape, 9., 'f4'); lock = Lock()

        def part(i):
            A, B = P[i], P[i + 1]; ab = B[:3] - A[:3]; L = ab @ ab; T = ab / np.sqrt(L); u = unit(side - T * (side @ T)); w = np.cross(T, u); m = max(A[3], A[4], B[3], B[4]) + margin; lo, hi = np.minimum(A[:3], B[:3]) - m, np.maximum(A[:3], B[:3]) + m
            c_ = tuple(slice(int(np.searchsorted(ax[k], lo[k])), int(np.searchsorted(ax[k], hi[k]))) for k in range(3))
            if any(q.stop <= q.start for q in c_): return
            px, pf, pz = X[c_[0]] - float(A[0]), F[:, c_[1]] - float(A[1]), Z[:, :, c_[2]] - float(A[2])
            t = np.clip((px * float(ab[0]) + pf * float(ab[1]) + pz * float(ab[2])) / float(L), 0, 1)
            px = px - t * float(ab[0]); pf = pf - t * float(ab[1]); pz = pz - t * float(ab[2])
            ra = float(A[3]) + t * float(B[3] - A[3]); rb = float(A[4]) + t * float(B[4] - A[4]); rt = np.minimum(ra, rb)
            a = px * float(u[0]) + pf * float(u[1]) + pz * float(u[2]); c = px * float(w[0]) + pf * float(w[1]) + pz * float(w[2]); e = px * float(T[0]) + pf * float(T[1]) + pz * float(T[2])
            k0 = np.sqrt((a / ra) ** 2 + (c / rb) ** 2 + (e / rt) ** 2); k1 = np.sqrt((a / ra ** 2) ** 2 + (c / rb ** 2) ** 2 + (e / rt ** 2) ** 2) + 1e-5; d = np.where(k0 < .02, -rt, k0 * (k0 - 1) / k1).astype('f4')
            with lock: best[c_] = np.minimum(best[c_], d)
        with ThreadPoolExecutor(6) as ex: list(ex.map(part, range(len(P) - 1)))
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
TORSO = [(-.452, .705, .610, .034, .655, 2, 2), (-.425, .732, .565, .060, .655, 2, 2), (-.36, .752, .535, .083, .66, 2.1, 2), (-.27, .767, .535, .090, .665, 2.3, 2), (-.17, .771, .538, .083, .665, 2.3, 2),
         (-.07, .774, .512, .088, .645, 2.1, 2.1), (.04, .779, .462, .104, .615, 1.95, 2.0), (.13, .790, .428, .110, .595, 1.8, 1.9), (.21, .800, .416, .104, .59, 1.6, 1.8), (.29, .787, .430, .090, .60, 1.6, 1.8),
         (.35, .755, .475, .070, .61, 1.8, 1.9), (.388, .70, .535, .042, .61, 2, 2)]
# h top bottom half-width height-of-width upper lower
HEAD = [(-.035, -.014, -.100, .050, -.05, 2, 2), (.01, .006, -.110, .063, -.045, 2.1, 2), (.05, .016, -.118, .070, -.045, 2.2, 2), (.09, .0185, -.117, .068, -.045, 2.2, 1.9), (.122, .0100, -.115, .056, -.047, 2.3, 1.9), (.150, -.0065, -.1110, .0440, -.052, 2.4, 2.0),
        (.19, -.0165, -.1060, .0375, -.056, 2.5, 2.0), (.23, -.0215, -.0985, .0345, -.058, 2.6, 2.0), (.258, -.0250, -.0900, .0310, -.057, 2.5, 1.9), (.276, -.032, -.0810, .0220, -.056, 2.3, 2)]
FORE = [(0.07, 0.275, 0.56, 0.042, 0.072), (0.076, 0.236, 0.48, 0.04, 0.06), (0.074, 0.212, 0.42, 0.0342, 0.0477), (0.071, 0.209, 0.34, 0.0287, 0.0391), (0.069, 0.212, 0.26, 0.023, 0.0293), (0.068, 0.215, 0.205, 0.0218, 0.0264), (0.068, 0.215, 0.168, 0.0244, 0.0267), (0.068, 0.213, 0.125, 0.0205, 0.0224), (0.068, 0.222, 0.09, 0.0213, 0.0224), (0.069, 0.236, 0.05, 0.0264, 0.0276)]
HIND = [(0.062, -0.335, 0.62, 0.044, 0.092), (0.078, -0.305, 0.52, 0.044, 0.088), (0.083, -0.282, 0.445, 0.037, 0.062), (0.079, -0.33, 0.375, 0.0293, 0.0444), (0.073, -0.392, 0.31, 0.0241, 0.0359), (0.07, -0.438, 0.255, 0.0211, 0.0285), (0.069, -0.447, 0.215, 0.0207, 0.0262), (0.068, -0.441, 0.16, 0.0188, 0.0228), (0.068, -0.431, 0.1, 0.0196, 0.0228), (0.068, -0.418, 0.05, 0.0239, 0.0262)]
PAW = {'fore': 1.13, 'hind': 1.03}                                   # size of the paws
FOOT = {'fore': (.069, .243), 'hind': (.068, -.412)}                 # ball of the foot
TAIL = [(0, -.405, .700, .028, .028), (0, -.452, .678, .029, .029), (0, -.491, .620, .036, .037), (0, -.518, .54, .045, .048), (0, -.533, .45, .049, .051), (0, -.535, .365, .043, .045), (0, -.528, .295, .027, .029), (0, -.518, .245, .007, .007)]
EAR = dict(base=(.0435, .024, -.010), dir=(.27, -.02, 1.), face=(.40, .90, .0), length=.104, width=.0380)


def rot(axis, deg):
    a = unit(axis); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K)


def frame(long, side=(1, 0, 0)):
    """rows: side-ish, third, long"""
    l = unit(long); u = unit(V(*side) - l * (V(*side) @ l)); return np.array([u, np.cross(l, u), l])


def ear_frame():
    """along the ear, across, out of the open side"""
    u = unit(V(*EAR['dir'])); w = V(*EAR['face']); w = unit(w - u * (w @ u)); return u, np.cross(w, u), w


def ear_half(t): t = np.clip(t, 0, 1); return EAR['width'] * (1 - t ** 2.0) ** .74 * (.70 + .30 * smooth(t / .38)) + .0004
def ear_curve(c, t): return .36 * (c / EAR['width']) ** 2 * EAR['width'] * (1.5 - t) - .006 + .010 * t * t


def head_coords(P):
    q = (P - POLL) / HS; return np.abs(q[:, 0]), q @ HA, q @ HN


def lay(P):
    """direction in which the fur lies, without the detail (x >= 0)"""
    x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); D = np.zeros((len(P), 3)); side = smooth(x / .07); D[:, 1] = -1; D[:, 2] = -.10 - .45 * side * smooth((.72 - z) / .2)

    def mix(w, v):
        w = np.clip(w, 0, 1)[:, None]; v = np.stack([np.broadcast_to(a, x.shape) for a in v], -1).astype('f8'); D[:] = D * (1 - w) + units(v) * w
    mix(smooth((f - .20) / .16), (.10, -.80, -.62))                                                             # neck: away from the head
    mix(smooth((f - .24) / .14) * smooth((.72 - z + .9 * np.clip(f - .30, 0, .2)) / .10), (.07 * smooth((x - .015) / .05), -.24, -1))           # throat and breast: down
    mix(smooth((f - .12) / .08) * smooth((.62 - z) / .12) * smooth((x - .03) / .03), (0, -.45, -1))                     # upper arm
    mix(smooth((-.20 - f) / .10) * smooth((.72 - z) / .12), (0, -.62, -1))                                       # thigh
    mix(smooth((.44 - z) / .08) * smooth((x - .02) / .03), (0, -.14, -1))                                         # legs
    mix(smooth((-.452 - f) / .02) * smooth((z - .27) / .02) * smooth((.075 - x) / .02), (.12 * smooth(x / .03), -.15 - .5 * smooth((z - .62) / .08), -1))
    mix(smooth((-.400 - f) / .04) * smooth((z - .66) / .04), (0, -1, -.45))
    # head: everything runs away from the nose
    w = smooth((h + .02) / .04) * smooth((f - .38) / .03) * smooth((d + .140) / .022); ha = [(.25 + 1.0 * smooth((h * -1 + .10) / .09) * smooth((.01 - d) / .05)), -HA[1], -HA[2] - .9 * smooth((.10 - h) / .08) * smooth((-.02 - d) / .04)]; mix(w, ha); return D


_LOCKS = None
def locks():
    """locks of fur: place, direction, length, width, lift. Chosen once on a coarse copy of the bare shape, so that every grid gets the same ones"""
    global _LOCKS
    if _LOCKS is not None: return _LOCKS
    s = build(step=.004, fur=False); r = np.random.default_rng(12); out = []
    G = gradient(s)

    def grow(n, lo, hi, want, length, width, lift, gap):
        """n tries in a box; want(x, f, z, h, d) says where (0..1)"""
        P = r.uniform(lo, hi, (n, 3)); P[:, 0] = np.abs(P[:, 0])
        for _ in range(5): g = sample(G, s, P); P = P - g * (sample(s.D, s, P) / np.maximum((g * g).sum(1), .3))[:, None]; P[:, 0] = np.abs(P[:, 0])
        hx, h, d = head_coords(P); w = want(hx, P[:, 1], P[:, 2], h, d); k = (w > r.random(n)) & (np.abs(sample(s.D, s, P)) < .002); P, w = P[k], w[k]; N = units(sample(G, s, P)); D = lay(P) + r.normal(0, .10, (len(P), 3)); D = units(D - N * (D * N).sum(1)[:, None]); done = np.zeros((0, 3))
        for p, n_, d_, w_ in zip(P, N, D, w):
            if len(done) and (((done - p) ** 2).sum(1) < gap * gap).any(): continue
            done = np.vstack([done, p]); q = .75 + .5 * r.random(); out.append((p, n_, d_, length * q * (.6 + .4 * w_), width * (.8 + .4 * r.random()), lift))
    b = smooth
    ruff = lambda x, f, z, h, d: b((f - .27) / .12) * b((.53 - f + .20 * np.clip(.86 - z, 0, .3)) / .05) * b((z - .47) / .08) * b((.86 - z) / .05) * np.maximum(b((.02 - h) / .03), b((-.125 - d) / .01))
    grow(9000, (0, .24, .46), (.16, .60, .86), ruff, .082, .0080, .02, .0165)
    grow(3000, (.02, .45, .70), (.14, .60, .88), lambda x, f, z, h, d: b((.045 - h) / .03) * b((h + .03) / .02) * b((-.03 - d) / .02) * b((x - .025) / .02), .058, .0080, .06, .016)     # cheeks
    grow(5000, (0, -.60, .24), (.05, -.44, .66), lambda x, f, z, h, d: b((-.455 - f) / .012) * b((.64 - z) / .08) * b((z - .30) / .03) * (x < .056), .090, .0090, .05, .016)                                # tail
    grow(4000, (.0, -.49, .38), (.13, -.30, .68), lambda x, f, z, h, d: b((-.375 - f + .25 * np.clip(.5 - z, 0, .2)) / .03) * b((z - .41) / .05) * b((.66 - z) / .07) * (x > .020), .060, .0085, .03, .018)   # breeches
    grow(4000, (0, -.22, .40), (.09, .24, .60), lambda x, f, z, h, d: b((.070 - x) / .04) * b((.48 + .16 * b((.05 - f) / .25) - z) / .06) * (z > .41), .055, .0085, .05, .021)          # belly
    _LOCKS = out; print('locks', len(out), flush=True); return out


def build(lo=(-.007, -.60, -.007), hi=(.170, .83, 1.058), step=.0035, fur=True):
    L_ = locks() if fur else []
    s = Field(lo, hi, step); H = lambda x, h, d: tuple(head1(x, h, d)); B = s.brush; S = s.stroke
    # ------------------------------------------------ trunk and neck
    s.sections('f', TORSO, lambda F, Z: (F, Z), (-1, -.52, .38), (.16, .46, .84), .012)
    s.loft([(0, .205, .640, .092, .152), (0, .285, .666, .094, .148), (0, .345, .706, .094, .140), (0, .400, .753, .091, .126), (0, .445, .797, .083, .106), (0, .482, .828, .064, .076)], k=.035, n=24)
    s.ell((0, .400, .640), (.050, .060, .090), frame((0, .5, 1)), k=.05)                           # thick fur under the throat
    s.ell((0, .345, .545), (.052, .050, .078), k=.035)                                            # breast bone
    # ------------------------------------------------ hindquarters
    s.ell((.056, -.262, .708), (.026, .046, .024), frame((0, 1, -.2)), k=.05)                       # hip bone
    s.ell((.036, -.432, .665), (.020, .022, .030), k=.025)                                          # seat bone
    s.ell((.066, -.330, .575), (.042, .088, .135), frame((0, .22, 1)), k=.035)                      # thigh
    s.loft([(.045, -.425, .64, .030, .032), (.060, -.420, .56, .034, .036), (.070, -.400, .48, .030, .034), (.073, -.398, .41, .021, .027), (.072, -.408, .35, .014, .020)], k=.03, n=14)     # back of the thigh
    s.ell((.088, -.262, .462), (.027, .038, .048), frame((0, -.3, 1)), k=.03)                       # stifle
    s.ell((.075, -.372, .425), (.019, .034, .040), k=.03)
    s.loft(HIND, k=.022, n=16)
    s.loft([(.073, -.418, .350, .0100, .0140), (.071, -.445, .305, .0085, .0120), (.070, -.463, .268, .0095, .0115), (.069, -.461, .235, .0100, .0120)], k=.018, n=12)      # tendon and heel bone
    # ------------------------------------------------ shoulder and front legs
    R = frame((-.08, -.42, 1))
    s.ell((.070, .262, .655), (.033, .062, .125), R, k=.04)                                       # shoulder blade
    s.ell((.082, .205, .530), (.033, .060, .070), frame((0, .55, 1)), k=.035)                       # triceps
    s.ell((.076, .322, .565), (.032, .034, .046), frame((0, .4, 1)), k=.035)                        # point of the shoulder
    s.loft(FORE, k=.022, n=16)
    s.ell((.073, .163, .432), (.0140, .0165, .024), k=.02)                                        # elbow
    s.ell((.068, .194, .158), (.0095, .0070, .0110), k=.012)                                      # pad behind the wrist
    # ------------------------------------------------ tail
    s.loft(TAIL, k=.022, n=12); s.ell((0, -.450, .652), (.024, .024, .034), k=.03)
    # soften what the pieces left behind
    for _ in range(int(np.ceil(2 * (.0026 / step) ** 2))):
        for a in range(3): D = np.moveaxis(s.D, a, 0); D[1:-1] += .25 * (D[:-2] - 2 * D[1:-1] + D[2:])
    # ------------------------------------------------ head
    ax_, lo_, h_ = s.ax, s.lo, s.h; s.ax = [(POLL[i] + (a - POLL[i]) / HS).astype('f4') for i, a in enumerate(ax_)]; s.lo = size1(lo_); s.h = h_ / HS; s.D /= HS
    place = lambda F, Z: ((F - POLL[1]) * HA[1] + (Z - POLL[2]) * HA[2], (F - POLL[1]) * HN[1] + (Z - POLL[2]) * HN[2])
    c = head1(0, .12, -.05); s.sections('h', HEAD, place, c - .22, c + .22, .014)
    s.ell(H(.054, .060, -.064), (.028, .050, .044), HR, k=.03)                                 # cheek
    s.ell(H(.050, .010, -.070), (.039, .046, .062), HR, k=.04)                                  # fur behind the jaw
    s.ell(H(.050, .102, -.042), (.0125, .034, .0125), HR, k=.022)                                # cheekbone
    s.ell(H(0, .010, .002), (.022, .034, .014), HR, k=.02)                                      # crest at the back of the skull
    s.ell(H(.0190, .236, -.062), (.0165, .034, .0180), HR, k=.016)                               # whisker pads
    s.ell(H(0, .226, -.0895), (.0180, .038, .0095), HR, k=.012)                                 # chin
    s.ell(H(.0250, .1140, .0060), (.0165, .0240, .0085), HR, k=.018)                              # brow
    B(H(0, .125, .014), (.008, .035, .012), -.0012, HR)                                          # furrow in the forehead
    # ears
    u, v, w = ear_frame(); E = head1(*EAR['base']); EL = EAR['length']
    s.loft([tuple(E - u * .012) + (.030, .020), tuple(E + u * .014) + (.028, .017), tuple(E + u * .034) + (.022, .010)], side=tuple(v), k=.018)
    b = s.local(E + u * EL * .5, np.array([u, v, w]), EL * .75)
    if b is not None:
        sl, (a, c, e) = b; t = a / EL + .5; tc = np.clip(t, 0, 1); half = ear_half(tc); thick = .0042 - .0018 * tc; q = np.sqrt(np.maximum(1 - (c / half) ** 2, 0)); d = np.abs(e - ear_curve(np.clip(c, -half, half), tc)) - thick * (.45 + .55 * q)
        d = np.maximum(d, np.maximum(np.abs(c) - half, np.maximum(t - 1, .03 - t) * EL)); s._smin(sl, (d * .8).astype('f4'), .007)
        cup = np.sqrt((c / .021) ** 2 + ((a + EL * .5 - .040) / .036) ** 2 + ((e - .016) / .015) ** 2); s._smax(sl, -((cup - 1) * .015).astype('f4'), .008)         # hollow of the ear
    # muzzle: nose leather, nostrils, mouth
    s.ell(H(0, .2730, -.0420), (.0180, .0125, .0140), HR, k=.008); s.ell(H(0, .266, -.0350), (.0150, .0160, .0100), HR, k=.010)
    S([H(0, .2860, -.036), H(0, .2850, -.048), H(0, .2810, -.060)], .0015, -.0016)
    s.loft([H(.0078, .2875, -.0415) + (.0032, .0040), H(.0102, .2780, -.0405) + (.0030, .0038)], side=(1, 0, 0), k=.003, op='cut')
    S([H(.0125, .2830, -.0440), H(.0165, .2750, -.0465), H(.0185, .2660, -.0480)], .0020, -.0022)
    mouth = [(0, .2790, -.0690), (.0125, .2760, -.0700), (.0225, .2640, -.0735), (.0300, .2400, -.0800), (.0335, .2100, -.0850), (.0360, .1800, -.0885), (.0400, .1560, -.0900), (.0430, .1420, -.0885)]
    s.loft([H(x + .002, h, d) + ((.0050, .0010) if i < 6 else (.0038, .0006)) for i, (x, h, d) in enumerate(mouth)], side=(1, 0, 0), k=.0028, op='cut', n=8)
    S([H(x * 1.02, h, d + .0050) for x, h, d in mouth], .0042, .0011); S([H(x * .98, h, d - .0045) for x, h, d in mouth], .0035, .0008)
    B(H(.034, .165, -.040), (.012, .030, .012), -.0022, HR); B(H(.030, .148, -.030), (.010, .016, .010), -.0022, HR)     # below the eye, side of the bridge
    S([H(.0125, .155, -.0100), H(.0135, .19, -.0175), H(.0130, .24, -.0230)], .006, .0008)                     # bridge of the nose
    # eye
    C = head1(*EYE); a_, e_, u_ = eye_frame()
    s.ell(tuple(C - a_ * .0050), (.0165, .0215, .0165), np.array([a_, e_, u_]), k=.012)
    b = s.local(C, np.array([a_, e_, u_]), .030)
    if b is not None:
        sl, (a, c, e) = b; r = np.sqrt(a * a + c * c + e * e); s._smin(sl, np.maximum(r - (EYE_R + .0017), -a - .001).astype('f4'), .003)
        al = almond(c, e); s._smax(sl, -np.maximum(al, .002 - a).astype('f4'), .0008); s._smax(sl, -(r - EYE_R * .985).astype('f4'), .0006)
    rim = lambda sg: [tuple(C + a_ * np.sqrt(max((EYE_R + .0016) ** 2 - q * q - z * z, 0)) + e_ * q + u_ * z) for q in np.linspace(-.0110, .0110, 7) for z in [sg * (np.sqrt(max(ALM[0] ** 2 - q * q, 0)) - ALM[1] + .0010)]]
    S(rim(1), .0016, .0015); S(rim(-1), .0014, .0009)
    s.ax, s.lo, s.h = ax_, lo_, h_; s.D *= HS
    # ------------------------------------------------ bones, hollows, muscles
    B((.100, -.185, .645), (.035, .045, .055), -.0110); B((.085, -.20, .560), (.03, .045, .04), -.0060)          # hollow in front of the hip
    B((.055, -.350, .752), (.028, .055, .020), -.0035); B((.034, -.10, .765), (.018, .16, .018), .0022)          # croup, muscle beside the spine
    S([(.085, .145, .74), (.108, .155, .66), (.112, .150, .58), (.10, .145, .50)], .020, -.0110)                # behind the shoulder
    S([(.040, .215, .775), (.072, .250, .71), (.096, .290, .64), (.102, .325, .575)], .011, .0072)              # spine of the shoulder blade
    S([(.070, .195, .725), (.100, .225, .66), (.112, .26, .60)], .015, -.0050); S([(.066, .29, .745), (.088, .325, .67)], .015, -.0048)
    S([(.112, .300, .535), (.118, .250, .505), (.108, .190, .480)], .010, -.0060)                               # triceps and upper arm
    S([(.10, .265, .485), (.102, .245, .44), (.094, .235, .39)], .008, -.0026)
    for i, f in enumerate(np.linspace(.115, -.085, 6)): S([(.085, f + .02, .70), (.112, f, .63), (.110, f - .03, .555), (.085, f - .05, .50)], .0085, .0008 + .0012 * smooth(i / 3))     # ribs
    S([(.104, -.395, .655), (.112, -.395, .575), (.100, -.385, .50), (.092, -.392, .42)], .011, -.0064)            # between the thigh muscles
    S([(.096, -.225, .655), (.112, -.235, .565), (.112, -.235, .49)], .014, .0050)                              # front edge of the thigh
    S([(.100, -.305, .44), (.095, -.345, .385), (.085, -.395, .325)], .007, -.0020)
    S([(.083, -.405, .345), (.078, -.435, .305), (.076, -.448, .27)], .0065, -.0024)                             # in front of the tendon
    S([(.090, .222, .375), (.082, .215, .315), (.078, .212, .25)], .007, -.0015)
    for x0, f0 in ((.068, .206), (.068, -.452)):
        for sx in (-1, 1): S([(x0 + sx * .016, f0, .145), (x0 + sx * .015, f0 + .003, .12), (x0 + sx * .016, f0 + .008, .09)], .004, -.0014)
    # ------------------------------------------------ paws
    for name, (x, f) in FOOT.items():
        k = PAW[name]
        s.ell((x, f + .006 * k, .034), (.0315 * k, .036 * k, .024), frame((0, 1, -.28)), k=.014)
        s.ell((x, f - .008 * k, .012), (.0235 * k, .022 * k, .013), k=.008)                                 # main pad
        for i, (dx, df, sp) in enumerate(((-.0265, .013, -.10), (-.0100, .030, -.03), (.0100, .030, .05), (.0265, .013, .13))):
            tx, tf = x + dx * k, f + df * k; R = frame((sp, 1, -.10))
            s.ell((tx, tf, .0265), (.0122 * k, .0230 * k, .0160), frame((sp, 1, -.42)), k=.013); s.ell((tx + sp * .014, tf + .0150 * k, .0160), (.0122 * k, .0165 * k, .0150), R, k=.010)
            s.loft([(tx + sp * .024, tf + .026 * k, .0165, .0034, .0042), (tx + sp * .031, tf + .0325 * k, .0135, .0026, .0034), (tx + sp * .037, tf + .0385 * k, .0085, .0009, .0011)], k=.002)        # claw
        for dx, df in ((-.0180, .026), (0, .036), (.0180, .026)): S([(x + dx * k, f + (df - .016) * k, .046), (x + dx * k, f + df * k, .034), (x + dx * 1.04 * k, f + (df + .012) * k, .016)], .0032, -.0030)
    s.ell((.0490, .211, .100), (.0058, .0070, .0115), frame((0, .25, 1)), k=.006); s.loft([(.0475, .215, .092, .0028, .0030), (.0468, .2225, .080, .0009, .0009)], k=.002)                 # dewclaw
    # ------------------------------------------------ fur
    for p, n, d, l, wd, lift in L_:
        q = unit(d + n * lift); s.ell(tuple(p + q * l * .30 - n * wd * .26), (wd, wd * .44, l * .5), np.array([np.cross(n, d), np.cross(q, np.cross(n, d)), q]), k=.014, pad=.011)
    z = s.ax[2]; s.D = np.maximum(s.D, -z[None, None, :]); return s


ALM = (.0135, .0080)                                                     # the eye opening: two arcs of this radius, this far apart
def almond(c, e): return np.maximum(np.sqrt(c * c + (e + ALM[1]) ** 2) - ALM[0], np.sqrt(c * c + (e - ALM[1]) ** 2) - ALM[0])


def gradient(s): return np.stack(np.gradient(s.D, s.h), -1).astype('f4')


def sample(A, s, P):
    """trilinear values of grid A at world points P (x taken as |x|)"""
    q = (np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - s.lo) / s.h; q = np.clip(q, 0, np.array(A.shape[:3]) - 1.001).astype('f4'); i = q.astype('i4'); t = q - i; out = 0
    for c in range(8):
        o = [(c >> j) & 1 for j in range(3)]; w = 1
        for j in range(3): w = w * (t[:, j] if o[j] else 1 - t[:, j])
        v = A[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]]; out = out + (v * w if A.ndim == 3 else v * w[:, None])
    return out
