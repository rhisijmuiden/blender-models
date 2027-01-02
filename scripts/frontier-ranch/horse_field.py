"""Smooth distance fields for sculpting by numbers (numpy only): solids, lofts, cross-sections and brushes.

Coordinates: x to the side, f forward (Blender -Y), z up, in metres.
"""
import numpy as np
from concurrent.futures import ThreadPoolExecutor

V = lambda *a: np.array(a, 'f8')
unit = lambda v: np.asarray(v, 'f8') / np.linalg.norm(v)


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
        """distance to an elliptical tube; pts rows: x f z radius-along-side radius-across. Every piece only looks round itself"""
        P = spline(pts, n); r = P[:, 3:].max() + margin; b = s.box(P[:, :3].min(0) - r, P[:, :3].max(0) + r)
        if b is None: return None
        sl = b[0]; side = V(*side); best = np.full(tuple(q.stop - q.start for q in sl), .5, 'f4')
        for i in range(len(P) - 1):
            A, B = P[i], P[i + 1]; r = max(A[3:].max(), B[3:].max()) + margin; c = s.box(np.minimum(A, B)[:3] - r, np.maximum(A, B)[:3] + r)
            if c is None: continue
            cs, X, F, Z = c; ab = B[:3] - A[:3]; L = ab @ ab; T = ab / np.sqrt(L); u = unit(side - T * (side @ T)); w = np.cross(T, u)
            px, pf, pz = X - float(A[0]), F - float(A[1]), Z - float(A[2])
            t = np.clip((px * float(ab[0]) + pf * float(ab[1]) + pz * float(ab[2])) / float(L), 0, 1)
            px = px - t * float(ab[0]); pf = pf - t * float(ab[1]); pz = pz - t * float(ab[2])
            ra = float(A[3]) + t * float(B[3] - A[3]); rb = float(A[4]) + t * float(B[4] - A[4]); rt = np.minimum(ra, rb)
            a = (px * float(u[0]) + pf * float(u[1]) + pz * float(u[2])) / ra; c = (px * float(w[0]) + pf * float(w[1]) + pz * float(w[2])) / rb; e = (px * float(T[0]) + pf * float(T[1]) + pz * float(T[2])) / rt
            k0 = np.sqrt(a * a + c * c + e * e); a /= ra; c /= rb; e /= rt; k1 = np.sqrt(a * a + c * c + e * e) + 1e-5; d = np.where(k0 < .02, -rt, k0 * (k0 - 1) / k1)
            q = tuple(slice(x.start - y.start, x.stop - y.start) for x, y in zip(cs, sl)); best[q] = np.minimum(best[q], d)
        return sl, best

    def loft(s, pts, side=(1, 0, 0), k=.03, op='add', n=6):
        b = s.loft_d(pts, side, n, k + .03)
        if b is None: return
        (s._smin if op == 'add' else s._smax)(b[0], b[1] if op == 'add' else -b[1], k)

    def soften(s, layers):
        """evens out the seams between the solids. layers: (radius in metres, strength 0..1 as a grid)"""
        for sigma, w in layers:
            A = s.D; k = max(1, int(np.ceil(2.2 * sigma / s.h))); t = np.arange(-k, k + 1); g = np.exp(-.5 * (t * s.h / sigma) ** 2); g = (g / g.sum()).astype('f4')
            for ax in range(3):
                n = A.shape[ax]; r = np.arange(-k, n + k); z0 = int(round(-s.lo[0] / s.h)) if ax == 0 and s.lo[0] > -.1 else None
                P = np.moveaxis(A, ax, 0)[np.clip(r if z0 is None else np.abs(r - z0) + z0, 0, n - 1)]        # the middle plane mirrors
                P = np.ascontiguousarray(P); flat = P.reshape(len(P), -1)

                def part(q):
                    o = flat[q.start:q.stop] * g[0]
                    for i in range(1, 2 * k + 1): o += flat[q.start + i:q.stop + i] * g[i]
                    return o
                with ThreadPoolExecutor(8) as ex: A = np.ascontiguousarray(np.moveaxis(np.concatenate(list(ex.map(part, [slice(i, min(i + 8, n)) for i in range(0, n, 8)]))).reshape((n,) + P.shape[1:]), 0, ax))
            s.D = (s.D + (A - s.D) * w).astype('f4')

    # -- sculpting brushes: amp > 0 raises the skin, < 0 presses it in --
    def brush(s, c, r, amp, R=np.eye(3)):
        c = V(*c); r = V(*r); b = s.local(c, R, r.max() * 2.3)
        if b is None: return
        sl, q = b; s.D[sl] -= amp * np.exp(-np.minimum(sum((u / a) ** 2 for u, a in zip(q, r.astype('f4'))) * 1.0, 30)).astype('f4')

    def stroke(s, pts, width, amp, n=6):
        """a soft ridge or groove along a line"""
        P = np.array([list(p[:3]) + [1, 1] for p in pts], 'f8'); P = spline(P, n); r = width * 2.6; b = s.box(P[:, :3].min(0) - r, P[:, :3].max(0) + r)
        if b is None: return
        sl = b[0]; best = np.zeros(tuple(q.stop - q.start for q in sl), 'f4'); m = len(P) - 1
        for i in range(m):
            A, B = P[i][:3], P[i + 1][:3]; c = s.box(np.minimum(A, B) - r, np.maximum(A, B) + r)
            if c is None: continue
            cs, X, F, Z = c; ab = B - A; L = max(ab @ ab, 1e-9)
            px, pf, pz = X - float(A[0]), F - float(A[1]), Z - float(A[2]); t = np.clip((px * float(ab[0]) + pf * float(ab[1]) + pz * float(ab[2])) / float(L), 0, 1)
            d2 = (px - t * float(ab[0])) ** 2 + (pf - t * float(ab[1])) ** 2 + (pz - t * float(ab[2])) ** 2
            w = np.sqrt(np.maximum(np.sin(np.pi * np.clip((i + t) / m, 0, 1)), 0)); e = (np.exp(-d2 / float(width) ** 2) * w).astype('f4')
            q = tuple(slice(x.start - y.start, x.stop - y.start) for x, y in zip(cs, sl)); best[q] = np.maximum(best[q], e)
        s.D[sl] -= amp * best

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


def rot(axis, deg):
    a = unit(axis); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K)


def frame(long, side=(1, 0, 0)):
    """rows: side-ish, third, long"""
    l = unit(long); u = unit(V(*side) - l * (V(*side) @ l)); return np.array([u, np.cross(l, u), l])



class Grid:
    """a stored field that can be asked for values and slopes. mirror: only x >= 0 is stored"""
    def __init__(s, D, lo, h, mirror): s.D, s.lo, s.h, s.mirror = D, np.asarray(lo, 'f8'), float(h), mirror; s.top = s.lo + s.h * (np.array(D.shape) - 1)

    def at(s, P):
        P = np.asarray(P, 'f8'); q = P - s.lo
        if s.mirror: q[:, 0] = np.abs(P[:, 0]) - s.lo[0]
        q = q / s.h; q = np.clip(q, 0, np.array(s.D.shape) - 1.001).astype('f4'); i = q.astype('i4'); t = q - i; out = 0
        for c in range(8):
            o = [(c >> j) & 1 for j in range(3)]; w = 1
            for j in range(3): w = w * (t[:, j] if o[j] else 1 - t[:, j])
            out = out + s.D[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]] * w
        return out.astype('f4')

    def normal(s, P, e=1.):
        h = s.h * e; return np.stack([(s.at(P + np.eye(3)[i] * h) - s.at(P - np.eye(3)[i] * h)) / (2 * h) for i in range(3)], -1)


class Skin:
    """one or two grids; the finer one is blended in where it lies"""
    def __init__(s, grids): s.g = grids

    def _mix(s, P, f):
        out = f(s.g[0])(P)
        for g in s.g[1:]:
            a = P.copy()
            if g.mirror: a[:, 0] = np.abs(a[:, 0])
            lo = g.lo.copy(); lo[0] = -9 if g.mirror else lo[0]; d = np.minimum(a - lo, g.top - a).min(1); w = smooth((d - .006) / .02); m = w > 0
            if m.any(): x = f(g)(P[m]); k = w[m] if x.ndim == 1 else w[m][:, None]; out[m] = out[m] * (1 - k) + x * k
        return out.astype('f4')

    def value(s, P): return s._mix(P, lambda g: g.at)
    def normal(s, P, e=1.): return s._mix(P, lambda g: lambda Q: g.normal(Q, e))

    def project(s, P, steps=3, far=.02, level=0.):
        Q = P.copy()
        for _ in range(steps): n = s.normal(Q); d = s.value(Q) - level; Q = Q - n * (d / np.maximum((n * n).sum(1), .2))[:, None]
        move = Q - P; l = np.linalg.norm(move, axis=1, keepdims=True); return P + move * np.minimum(1, far / np.maximum(l, 1e-9))


def polygons(D, lo, h, mirror, level=0.):
    """surface of a field as vertices and triangles that look outwards"""
    import openvdb
    D = np.asarray(D); mirror = mirror and lo[0] <= 0
    if mirror: n0 = int(round(-lo[0] / h)); A = np.concatenate([D[n0 + 1:][::-1], D[n0:]], 0); x0 = -(D.shape[0] - n0 - 1) * h
    else: A = D; x0 = lo[0]
    g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(A)); P, T, Q = g.convertToPolygons(level, 0.); P = np.asarray(P, 'f8') * h + V(x0, lo[1], lo[2]); Q = np.asarray(Q)
    F = np.concatenate([np.asarray(T).reshape(-1, 3), Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]).astype('i4')
    vol = np.einsum('ij,ij->i', P[F[:, 0]], np.cross(P[F[:, 1]], P[F[:, 2]])).sum()
    return P, (F if vol > 0 else F[:, ::-1])
