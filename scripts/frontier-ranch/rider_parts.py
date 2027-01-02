"""Everything of horse and rider that is not sculpted: hat, straps, reins, rope, mane, tail and the draft harness.

A part is a dictionary: X points, F triangles, L island name per triangle, st place in metres along and across, flow = direction
of hair or grain, mat = material, rule = which bones it follows. Coordinates x, f forward, z up in metres.
"""
import numpy as np
import horse_shape as H
from horse_field import V, smooth, spline, unit
from horse_shape import HA, HN, head
import rider_shape as R

nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def part(mat, X, F, L, st, flow, rule, **k): return dict(mat=mat, X=np.asarray(X, 'f8'), F=np.asarray(F, 'i4'), L=list(L) if not isinstance(L, str) else [L] * len(F), st=np.asarray(st, 'f8'), flow=nrm(np.asarray(flow, 'f8') + 1e-12), rule=rule, **k)


def join(mat, parts, rule=None, **k):
    X, F, L, S, D, b = [], [], [], [], [], 0
    for i, p in enumerate(parts): X.append(p['X']); F.append(p['F'] + b); L += [f'{l}.{i}' for l in p['L']]; S.append(p['st']); D.append(p['flow']); b += len(p['X'])
    t = np.concatenate([np.full(len(p['X']), i) for i, p in enumerate(parts)]); return part(mat, np.concatenate(X), np.concatenate(F), L, np.concatenate(S), np.concatenate(D), rule or parts[0]['rule'], piece=t, **k) | ({'nn': np.concatenate([p['nn'] for p in parts])} if 'nn' in parts[0] else {})


def mirror(p):
    """the same thing on the other side"""
    q = dict(p); q['X'] = p['X'] * V(-1, 1, 1); q['F'] = p['F'][:, ::-1]; q['flow'] = p['flow'] * V(-1, 1, 1); q['L'] = [l + "'" for l in p['L']]; return q


def along(P): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return d
def even(P, n):
    """n points at equal distances on a smooth line through P (extra columns go along)"""
    Q = spline(np.asarray(P, 'f8'), 12); d = along(Q[:, :3]); t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, Q[:, i]) for i in range(Q.shape[1])], 1)
def tangents(P): return nrm(np.gradient(P[:, :3], axis=0))


def grid(nx, ny, turn=False, ring=False):
    """triangles of a grid of nx rows with ny points"""
    F = []
    for i in range(nx - 1):
        for j in range(ny - (0 if ring else 1)): a, b, c, d = i * ny + j, i * ny + (j + 1) % ny, (i + 1) * ny + (j + 1) % ny, (i + 1) * ny + j; F += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    F = np.array(F); return F[:, ::-1] if turn else F


def outward(X, F, c):
    """turns the faces away from the points c (one per face, or one for all)"""
    q = X[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return F if ((q.mean(1) - c) * n).sum() > 0 else F[:, ::-1]


def tube(name, mat, P, r, sides, rule, side=(1, 0, 0), flat=1., caps=True, bump=None, **k):
    """P: rows x f z; r radius (number or list); flat = second radius as part of the first"""
    P = np.asarray(P, 'f8'); n = len(P); r = np.broadcast_to(np.asarray(r, 'f8'), n); T = tangents(P); u = nrm(V(*side) - T * (T @ V(*side))[:, None]); w = np.cross(T, u); d = along(P); X, st, D = [], [], []
    for i in range(n):
        for j in range(sides + 1): a = 2 * np.pi * j / sides; q = r[i] * (1 if bump is None else bump(i, a)); X.append(P[i] + u[i] * np.cos(a) * q + w[i] * np.sin(a) * q * flat); st.append((d[i], a * r[i])); D.append(T[i])
    F = grid(n, sides + 1); c = P[F // (sides + 1)].mean(1); F = list(outward(np.array(X), F, c)); L = [name] * len(F)
    if caps:
        for i, s in ((0, -1), (n - 1, 1)):
            if r[i] < 1e-4: continue
            b = len(X); X.append(P[i] + T[i] * s * r[i] * .25); st.append((d[i], 0)); D.append(T[i])
            for j in range(sides): f = (i * (sides + 1) + j, i * (sides + 1) + j + 1, b); q = np.array([X[v] for v in f]); F.append(f if np.cross(q[1] - q[0], q[2] - q[0]) @ T[i] * s > 0 else f[::-1]); L.append(name)
    return part(mat, X, np.array(F), L, st, D, rule, **k)


PROFILE = {3: ((-1, .0), (0, 1.), (1, .0)), 4: ((-1, -.3), (-.86, 1.), (.86, 1.), (1, -.3)), 5: ((-1, -.3), (-.88, .9), (0, 1.15), (.88, .9), (1, -.3))}
def strap(name, mat, P, N, width, thick, rule, form=3, **k):
    """a band lying on a surface with normals N"""
    P = np.asarray(P, 'f8'); n = len(P); N = nrm(np.asarray(N, 'f8')); T = tangents(P); u = nrm(np.cross(N, T)); d = along(P); W = np.broadcast_to(np.asarray(width, 'f8'), n); X, st, D = [], [], []
    for i in range(n):
        for a, b in PROFILE[form]: X.append(P[i] + u[i] * a * W[i] / 2 + N[i] * b * thick); st.append((d[i], a * W[i] / 2)); D.append(T[i])
    F = grid(n, form); q = np.array(X)[F]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = F if (c * N[F[:, 0] // form]).sum() > 0 else F[:, ::-1]; return part(mat, X, F, name, st, D, rule, half=float(W.max() / 2), **k)


def sheet(name, mat, P, thick, rule, **k):
    """a loose piece with two sides. P: n x m x 3"""
    n, m = P.shape[:2]; G = P.reshape(-1, 3); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = nrm(np.cross(du, dv)).reshape(-1, 3); s = np.concatenate([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); t = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); t = t - t[:, -1:] / 2; st = np.stack([s, t], -1).reshape(-1, 2)
    F = grid(n, m); q = G[F]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = F if (c * N[F[:, 0]]).sum() > 0 else F[:, ::-1]
    A, B = G + N * thick / 2, G - N * thick / 2; X = np.vstack([A, B]); E = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]; e = [i * m + j for i, j in E]; rim = []
    for a, b in zip(e, e[1:] + e[:1]): rim += [(a, b, b + n * m), (a, b + n * m, a + n * m)]
    rim = np.array(rim); q = X[rim]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); rim = rim if ((q.mean(1) - G.mean(0)) * c).sum() > 0 else rim[:, ::-1]
    return part(mat, X, np.vstack([F, rim, F[:, ::-1] + n * m]), [name] * (len(F) + len(rim)) + [name + '_back'] * len(F), np.vstack([st, st]), np.vstack([du.reshape(-1, 3)] * 2), rule, half=float(np.abs(st[:, 1]).max()), **k)


def on_skin(skin, P, n, level, ends=None):
    """a line over the skin at height `level`; returns points and normals"""
    Q = even(P, n); L = np.broadcast_to(np.asarray(level, 'f8'), n)
    for _ in range(4):
        d = skin.value(Q) - L; g = skin.normal(Q, 1.5); Q = Q - g * (d / np.maximum((g * g).sum(1), .2))[:, None]
    return Q, nrm(skin.normal(Q, 3.).astype('f8'))


# ---------------------------------------------------------------- rider
def hat(rng):
    """cattleman crown, wide brim turned up at the sides"""
    c = V(0, .026, 2.327); M = 30; X, st, D = [], [], []; tilt = np.radians(-5); ra, rb = .0835, .1060; F, L = [], []
    def put(a, r, h): x, f = np.sin(a) * r[0], np.cos(a) * r[1]; f2, h2 = f * np.cos(tilt) - h * np.sin(tilt) * 1., f * np.sin(tilt) + h * np.cos(tilt); return c + V(x, f2, h2)
    def brim(a, t): s, q = abs(np.sin(a)), np.cos(a); w = (.082 + .010 * q) * t; lift = .050 * s ** 2.4 * t ** 1.7 - .016 * max(q, 0) ** 2 * t ** 1.5 - .008 * max(-q, 0) ** 2 * t + .003 * np.sin(5 * a + 1) * t; return (ra + w * (1 - .16 * s * t), rb + w * 1.0), lift
    def crown(a, t):
        """t 0 at the band, 1 in the middle of the top"""
        s, q = np.sin(a), np.cos(a); u = min(t / .62, 1); h = .112 * (1 - (1 - u) ** 1.7); k = 1 - .20 * u ** 1.5; x, f = s * ra * k * (1 - .24 * smooth((q - .1) / .9) * u), q * rb * k; top = max(t - .62, 0) / .38; x *= 1 - top; f *= 1 - top; h += .012 * np.sin(np.pi * min(top + .18, 1)) ; rr = np.hypot(x / ra, f / rb)
        if t > .45: w = smooth((t - .45) / .2); h -= w * (.034 * np.exp(-(x / .018) ** 2) * smooth((.095 - abs(f)) / .05) + .016 * np.exp(-((abs(x) - .052) / .014) ** 2 - ((f - .045) / .040) ** 2))
        h += .007 * q * u; return (x, f), h
    rows = []
    def row(fn): b = len(X); [X.append(p) for p in (fn(np.pi + 2 * np.pi * j / M) for j in range(M + 1))]; [st.append((2 * np.pi * j / M * .1, 0)) for j in range(M + 1)]; [D.append((np.cos(2 * np.pi * j / M), -np.sin(2 * np.pi * j / M), 0)) for j in range(M + 1)]; rows.append(b); return b
    # under the brim, round the edge, over the brim, band, crown
    und = [row(lambda a, t=t: put(a, *brim(a, t)) - V(0, 0, .0045)) for t in (.02, .5, .97)]; top = [row(lambda a, t=t: put(a, *brim(a, t))) for t in (1., .55, .10)]
    band = [row(lambda a, h=h, g=g: put(a, (ra + g, rb + g), h)) for h, g in ((.004, .0045), (.022, .0035))]
    cr = [row(lambda a, t=t: (lambda q, h: put(a, (1, 1), h) * 0 + c + V(q[0], q[1] * np.cos(tilt) - h * np.sin(tilt), q[1] * np.sin(tilt) + h * np.cos(tilt)))(*crown(a, t))) for t in (.115, .28, .46, .58, .66, .76, .88)]
    def lace(rs, name):
        for a, b in zip(rs[:-1], rs[1:]):
            for j in range(M): F.extend([(a + j, a + j + 1, b + j + 1), (a + j, b + j + 1, b + j)]); L.extend([name] * 2)
    lace([und[0], und[1], und[2], top[0]], 'hat_under'); n1 = len(F); lace([top[0], top[1], top[2], band[0]], 'hat_brim'); n2 = len(F); lace([band[0], band[1]], 'hat_band'); lace([band[1]] + cr, 'hat_crown'); b = len(X); q, h = crown(0, .999); X.append(c + V(0, -h * np.sin(tilt), h * np.cos(tilt))); st.append((0, 0)); D.append((1, 0, 0))
    for j in range(M): F.append((cr[-1] + j, cr[-1] + j + 1, b)); L.append('hat_crown')
    X = np.array(X); F = np.array(F); q = X[F]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F[:n1] = F[:n1] if nn[:n1, 2].sum() < 0 else F[:n1, ::-1]; F[n1:] = F[n1:] if nn[n1:n2, 2].sum() > 0 else F[n1:, ::-1]; return part('felt', X, F, L, st, D, 'rider_head')


def rider_tack(skin, rng, leg):
    """straps, stirrup leathers, bridle, reins, rope"""
    out = []; A = lambda *p: out.extend(p); pair = lambda p: (p, mirror(p))
    # girth: leather down from the saddle, woven cinch under the belly
    for name, mat, pts, w, n in (('latigo', 'strap', [(.215, .185, 1.215), (.235, .188, 1.11), (.232, .190, 1.03)], .044, 5), ('cinch', 'cord', [(.233, .190, 1.05), (.205, .192, .93), (.130, .194, .84), (.0, .195, .80)], .074, 9)):
        P, N = on_skin(skin, pts, n, .004); P[-1, 0] = 0 if name == 'cinch' else P[-1, 0]; A(*pair(strap(name, mat, P, N, w, .007, 'near', 4 if name == 'latigo' else 5)))
    Pm, Nm = on_skin(skin, [(.233, .190, 1.06), (.234, .190, 1.03)], 2, .012); c = Pm[0]; u = V(0, 1, 0); v = nrm(np.cross(Nm[0], u)); a = np.linspace(0, 2 * np.pi, 11); A(*pair(tube('ring', 'metal', [c + u * np.cos(q) * .030 + v * np.sin(q) * .030 for q in a], .0045, 4, 'near', side=tuple(Nm[0]), caps=False)))
    # breast collar
    P, N = on_skin(skin, [(.190, .285, 1.235), (.195, .40, 1.19), (.185, .53, 1.14), (.120, .645, 1.105), (.050, .685, 1.085), (0, .678, 1.08)], 13, .004); P[-1, 0] = 0; A(*pair(strap('breast', 'strap', P, N, .046, .007, 'near', 4)))
    # stirrup leather (fender), hanging between horse and leg
    C = even([(.262, .045, 1.300, .060), (.292, .085, 1.185, .082), (.322, .130, 1.050, .074), (.350, .165, .950, .036), (.376, .186, .880, .022)], 9); T = tangents(C); S = nrm(np.cross(T, V(1, 0, .1))); G = np.stack([C[:, :3] + S * C[:, 3:4] * q - V(1, 0, 0) * (.008 * q * q) for q in (-1, 0, 1)], 1); A(*pair(sheet('fender', 'saddle', G, .006, 'fender')))
    # wings of the chaps
    w = even([(.302, -.060, 1.385, .020), (.352, .010, 1.255, .055), (.392, .010, 1.110, .070), (.412, -.022, .970, .078), (.412, -.030, .845, .078)], 9); G = []
    for i, (x, f, z, h) in enumerate(w): t = i / 8; o = nrm(V(.55, -1, 0)); G.append([V(x, f, z) + o * h * (q - .12) + V(.014 * np.sin(q * 3.4 + i * 1.3) * q, 0, -.010 * q * t) for q in (0, .45, 1.)])
    G = np.array(G)
    for i in range(len(G)):                                            # the inner edge is sewn to the back of the leg
        z = G[i, 0, 2]; k = (R.HIP[2] - z) / (R.HIP[2] - R.KNEE[2]); c = R.HIP + (R.KNEE - R.HIP) * k if k < 1 else R.KNEE + (R.ANKLE - R.KNEE) * (R.KNEE[2] - z) / (R.KNEE[2] - R.ANKLE[2]); o = nrm(V(.42, -1, 0)); d = np.linspace(.02, .14, 61); Q = c + o * d[:, None]; out_ = np.nonzero(leg.at(Q) > -.003)[0]; G[i] += Q[out_[0] if len(out_) else 30] - G[i, 0]
    A(*pair(sheet('wing', 'chaps', G, .006, 'leg')))
    # bridle
    K = lambda pts: [tuple(head(*p)) for p in pts]; k = .0035
    for name, pts, w, n in (('cheek', K([(.050, .487, -.070), (.054, .42, -.066), (.062, .33, -.066), (.083, .225, -.055), (.086, .115, -.048), (.072, .035, -.030), (.040, -.030, .012), (0, -.055, .025)]), .019, 13), ('brow', K([(.084, .072, -.044), (.064, .070, .030), (.034, .074, .054), (0, .076, .060)]), .020, 7), ('throat', K([(.074, .040, -.035), (.076, .050, -.110), (.056, .075, -.185), (0, .095, -.215)]), .013, 8)):
        P, N = on_skin(skin, pts, n, k if name != 'throat' else .007); P[-1, 0] = 0 if name != 'x' else P[-1, 0]; A(*pair(strap(name, 'strap', P, N, w, .0045, 'head', 3)))
    bit = head(.056, .487, -.074); end = head(.060, .535, -.145); A(*pair(tube('bit', 'metal', [head(.056, .465, -.052), bit, head(.060, .505, -.110), end], [.0035, .0075, .0045, .0055], 5, 'head')))
    # reins: both run to the left hand, the rest hangs from the right hand
    hl, hr = R.HAND, R.HAND * V(-1, 1, 1); n = 15
    for s in (1, -1):
        e = end * V(s, 1, 1); P = even([e, V(.080 * s, 1.17, 1.215), V(.118 * s, .93, 1.335), V(.118 * s, .68, 1.475), V(.050 + .030 * s, .46, 1.655), hl + V(.0, .018, .004 * s)], n); A(strap('rein' + 'lr'[s < 0], 'strap', P, np.tile(V(s, 0, .25), (n, 1)), .016, .0035, 'rein', 4, length=True)); q = strap('reinback' + 'lr'[s < 0], 'strap', P, np.tile(V(-s, 0, -.25), (n, 1)), .016, .0035, 'rein', 3, length=True); A(q)
    P = even([hl + V(-.01, -.012, -.040), V(.006, .300, 1.660), V(-.030, .315, 1.668), hr + V(0, .004, -.036)], 7); A(tube('bight', 'strap', P, .0055, 4, 'bight', flat=.5, caps=False)); P = even([hr + V(0, .0, .045), hr + V(-.030, .012, .050), V(-.118, .345, 1.640), V(-.150, .330, 1.500), V(-.158, .318, 1.420)], 9); A(tube('tailrein', 'strap', P, .0065, 4, 'tailrein', flat=.45))
    # coiled rope on the right of the fork
    c = V(-.232, .262, 1.375); o = nrm(V(-1, .18, .42)); u = nrm(np.cross(o, V(0, 0, 1))); v = np.cross(u, o); v = v * np.sign(v[2]); loops = 4; m = 15; P = []
    for i in range(loops):
        r = .128 - .006 * (i % 2) + .005 * i
        ring = [c + u * np.cos(a) * r * .86 + v * (np.sin(a) * r * 1.10 - .006 * i) + o * (.011 * i + .004 * np.sin(2 * a + i)) for a in np.linspace(.5 * np.pi, 2.5 * np.pi, m)]; P.append(tube('rope', 'rope', ring, .0062, 4, "spine2", side=tuple(o), caps=False))
    top = c + v * .135; P.append(tube('ropestrap', 'strap', even([V(-.035, .235, 1.600), V(-.100, .262, 1.570), top + o * .045, top + o * .030 - v * .040, top - o * .010 - v * .02, V(-.105, .250, 1.545)], 10), .0085, 4, 'spine2', side=tuple(u), flat=.4, caps=False)); A(join('rope', P[:-1], length=True), P[-1])
    # straps of the bedroll, spurs
    for x, z in ((.095, 1.511), (.200, 1.480)): a = np.linspace(-.4, 2 * np.pi - .9, 12); P = [V(x + .006, -.291 + .0625 * np.cos(q), z + .0625 * np.sin(q)) for q in a]; A(*pair(strap('roll', 'strap', P, [V(.25, np.cos(q), np.sin(q)) for q in a], .020, .0045, 'spine2', 3)))
    a = R.ANKLE + V(.002, -.008, -.052); P = [a + V(.038 * np.sin(q), -.044 * np.cos(q) + .004, -.006 * np.cos(q)) for q in np.linspace(-1.9, 1.9, 9)]; A(*pair(join('metal', [strap('spur', 'metal', P, [p - a for p in P], .010, .004, 'rider_foot', 3), tube('shank', 'metal', [a + V(0, -.040, -.006), a + V(0, -.066, -.004), a + V(.0, -.082, -.012)], [.0045, .004, .0035], 4, 'rider_foot'), tube('rowel', 'metal', [a + V(-.0025, -.086, -.014), a + V(.0025, -.086, -.014)], .0155, 8, 'rider_foot', side=(0, 1, 0))])))
    return out


# ---------------------------------------------------------------- mane and tail
def hang(skin, P0, pull, length, n, level, sway=0.):
    """a line of hair that starts at P0 and hangs over the skin"""
    P = [V(*P0)]; d = length / (n - 1); q = P[0]; old = None
    for i in range(1, n):
        for _ in range(3):
            g = nrm(skin.normal(q[None], 3.)[0].astype('f8')); t = pull(q, i / (n - 1)); t = t - g * (t @ g) + V(0, 1, 0) * sway * np.sin(i * 1.9 + sway * 40); t = nrm(t); t = t if old is None else nrm(t + old * .8); old = t; q = q + t * d / 3; L = level(i / (n - 1)); v = float(skin.value(q[None])[0]); q = q - g * (v - L) * (1. if v < L else .55)
        P.append(q)
    return np.array(P)


def lock(name, P, N, width, thick, rule, both=False):
    """one pointed lock of hair"""
    n = len(P); t = np.linspace(0, 1, n); W = width * (.28 + .27 * smooth(t / .12) + .45 * np.sin(np.pi * np.clip(t * 1.25, 0, 1) ** .8)) * (1 - smooth((t - .45) / .55)) ** .8 + .0015; a = strap(name, 'hair', P, N, W, thick, rule, 3)
    a['nn'] = np.repeat(N, 3, 0)
    if both: b = strap(name + 'b', 'hair', P, -N, W, thick * .8, rule, 3); b['nn'] = -np.repeat(N, 3, 0); a = join('hair', [a, b], rule)
    return a


def crest(skin, t):
    """highest point of the neck; t 0 behind the ears, 1 on the withers"""
    f = .945 - .545 * t; z = np.linspace(1.80, 1.35, 120); P = np.stack([z * 0, z * 0 + f, z], 1); return P[np.argmax(skin.value(P) < 0)]


def hair(skin, rng, big):
    """mane on the right side, forelock and tail"""
    out = []; k = 1.12 if big else 1.; pull = lambda q, t: V(-.9 * (q[0] > -.055) - .05, -.30, -.95 * smooth((-.01 - q[0]) / .03) - .05); rows, n = 30, 7; G, T = [], []
    size = lambda u: k * (.150 + .075 * np.sin(np.pi * min(u * 1.15, 1)) ** .8) * (1 - .45 * smooth((u - .82) / .18)); N0 = []
    for i in range(rows):
        u = i / (rows - 1); c = crest(skin, u); a = V(.016, 0, -.006) + c; P = hang(skin, a, pull, size(u) * rng.uniform(.86, 1.02), n + 1, lambda t: .003 + .008 * np.sin(np.pi * min(t * 1.1, 1))); G.append(P)
    G = np.array(G); n1 = G.shape[1]; F = grid(rows, n1); nn = skin.normal(G.reshape(-1, 3), 3.); q = G.reshape(-1, 3)[F]; c = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); F = F if (c * nn[F[:, 0]]).sum() > 0 else F[:, ::-1]; fl = np.gradient(G, axis=1).reshape(-1, 3); s = np.tile(np.arange(n1) * .03, rows); out.append(part('hair', G.reshape(-1, 3), F, 'mane', np.stack([s, np.repeat(np.arange(rows) * .02, n1)], 1), fl, 'mane'))
    L = []
    for layer, (m, lv) in enumerate(((17, .010), (19, .015))):
        for i in range(m):
            u = np.clip((i + .5 + rng.uniform(-.3, .3)) / m, .01, .985); c = crest(skin, u); a = c + V(.008 - .010 * layer, 0, -.003); ln = size(u) * rng.uniform(.95, 1.22); l0 = lv + rng.uniform(-.002, .003); P = hang(skin, a, pull, ln, 7, lambda t: (l0 + .004 * t) * smooth((t - .04) / .42), rng.uniform(-.10, .10)); N = nrm(skin.normal(P, 4.).astype('f8')); L.append(lock('lock', P, N, rng.uniform(.036, .056) * k, .0055, 'mane'))
    # forelock
    for i in range(6): x = (-.024, -.010, .006, .020, -.016, .013)[i]; a = head(x, -.018, .050); P = hang(skin, a, lambda q, t: HA + V(x * .7, 0, 0), rng.uniform(.145, .19), 6, lambda t: .006 + .004 * (i > 3)); N = nrm(skin.normal(P, 4.).astype('f8')); L.append(lock('fore', P, N, .030, .0055, 'head'))
    out.append(join('hair', L[:-6], 'mane')); out.append(join('hair', L[-6:], 'head'))
    # tail
    C = even([(0, -.800, 1.372, .024), (0, -.872, 1.368, .032), (0, -.930, 1.318, .040), (0, -.962, 1.21, .049), (0, -.975, 1.05, .058), (0, -.980, .88, .062), (0, -.976, .71, .058), (0, -.966, .55, .046), (0, -.955, .43, .026), (0, -.950, .36, .006)], 15); C[:, 3] *= k; ph = rng.uniform(0, 6, 4)
    out.append(tube('tail', 'hair', C[:, :3], C[:, 3], 14, 'tail', bump=lambda i, a: 1 + smooth(i / 5) * (.10 * np.cos(4 * a + ph[0] + i * .18) + .08 * np.cos(7 * a + ph[1] - i * .22)), flat=.92)); L = []
    for i in range(18):
        a = 2 * np.pi * (i * 7 % 18 + rng.uniform(-.25, .25)) / 18; s = rng.uniform(.08, .42); e = rng.uniform(.80, 1.04); q = np.linspace(s, e, 7); D = along(C[:, :3]); D = D / D[-1]; B = np.stack([np.interp(q, D, C[:, j]) for j in range(4)], 1); o = V(np.cos(a), np.sin(a), 0); r = B[:, 3] * (1.0 + .05 * np.sin(q * 9 + i)) + .002 + .016 * smooth((q - .75) / .25); P = B[:, :3] + o * r[:, None] + V(0, 0, -1) * (np.maximum(q - 1, 0) * 1.1)[:, None]; L.append(lock('wisp', P, np.tile(o, (7, 1)), rng.uniform(.022, .038) * k, .007, 'tail', both=True))
    out.append(join('hair', L, 'tail')); return out


# ---------------------------------------------------------------- draft harness
def harness(skin, rng):
    out = []; A = lambda *p: out.extend(p); pair = lambda p: (p, mirror(p))
    # collar: a padded ring round the foot of the neck
    w = [(0, .405, 1.520), (.085, .440, 1.465), (.145, .490, 1.345), (.165, .555, 1.215), (.140, .625, 1.085), (.075, .680, 1.000), (0, .700, .975)]; P, N = on_skin(skin, w, 15, .030); P[[0, -1], 0] = 0; r = .046 + .010 * np.sin(np.linspace(0, np.pi, 15)); c = tube('collar', 'collar', P, r, 10, 'kit', side=(0, 1, .3), caps=False); c['X'][:11, 0] = 0; c['X'][-11:, 0] = 0; A(*pair(c))          # both halves meet in the middle
    B_ = nrm(np.cross(tangents(P), N)); B_ *= np.where(B_[:, 1:2] < 0, -1, 1); on = lambda k, n, b: np.stack([np.interp(k, np.arange(15), (P + N * (r * n)[:, None] + B_ * (r * b)[:, None])[:, i]) for i in range(3)], -1); RIM = P, N, B_, r
    N_ = N.copy(); N_[[0, -1], 0] = 0; A(*pair(strap('pad', 'strap', P + N * (r[:, None] * .86) - B_ * .012, N_, .046, .010, 'kit', 4)))
    low = on(np.linspace(2.4, 13.7, 11), .62, .86); H_ = np.vstack([(.032, low[0, 1] - .005, 1.700), low[0] * .45 + V(.040, low[0, 1] - .002, 1.640) * .55, low[0] * .85 + V(.055, low[0, 1], 1.600) * .15, low])          # the irons lie in the groove in front
    A(*pair(tube('hames', 'wood', H_[:, :3], np.interp(np.linspace(0, 1, 14), [0, .25, .6, 1], [.011, .016, .017, .012]), 6, 'kit', side=(1, 0, 0), flat=.75))); c = H_[0] + V(0, 0, .004); A(*pair(tube('knob', 'brass', [c + V(0, 0, z) for z in (-.008, .002, .012, .022, .030)], [.010, .018, .0205, .016, .004], 8, 'kit')))
    j = int(np.argmin(np.abs(P[:, 2] - 1.205))); hook = P[j] + N[j] * r[j] * .95 - B_[j] * r[j] * .30
    # traces along the side to the breeching ring
    P, N = on_skin(skin, [tuple(hook), (.27, .36, 1.178), (.285, .12, 1.155), (.28, -.12, 1.137), (.27, -.34, 1.118), (.262, -.50, 1.105)], 13, .010); P[0] = hook; P[1] = P[1] * .5 + (hook + P[2]) * .25; A(*pair(strap('trace', 'strap', P, N, .050, .010, 'trace', 4)))
    a = np.linspace(0, 2 * np.pi, 10); ring = lambda c, N, r: tube('ring', 'brass', [c + nrm(np.cross(N, V(0, 1, 0))) * np.sin(q) * r + V(0, 1, 0) * np.cos(q) * r for q in a], .0048, 4, 'near', side=tuple(N), caps=False); e = P[-1] + N[-1] * .010; A(*pair(ring(e, N[-1], .034))); A(*pair(ring(P[4] + N[4] * .014, N[4], .032)))
    # saddle pad with back band and belly band
    P, N = on_skin(skin, [(0, .150, 1.44), (.07, .152, 1.41), (.15, .155, 1.34), (.20, .158, 1.27)], 9, .002); P[0, 0] = N[0, 0] = 0; A(*pair(strap('backpad', 'collar', P, N, .088, .014, 'near', 5))); P, N = on_skin(skin, [(0, .150, 1.44), (.10, .152, 1.40), (.20, .158, 1.27), (.245, .165, 1.10), (.225, .17, .95), (.13, .175, .84), (0, .18, .80)], 19, .004); P[[0, -1], 0] = 0; N[[0, -1], 0] = 0; P[:6] += N[:6] * .013; A(*pair(strap('bellyband', 'strap', P, N, .050, .009, 'near', 4)))
    # turn-back strap over the spine, hip straps, breeching behind the thighs
    P, N = on_skin(skin, [(0, .13, 1.44), (0, -.15, 1.42), (0, -.45, 1.47), (0, -.66, 1.455), (0, -.77, 1.41)], 18, .001); P[:, 0] = 0; A(strap('spine', 'strap', P, N, .040, .008, 'near', 4))
    for f, z in ((-.50, 1.47), (-.66, 1.455)): P, N = on_skin(skin, [(0, f, z), (.11, f - .01, 1.43), (.20, f - .03, 1.32), (.235, f - .05, 1.20), (.235, f - .06, 1.09)], 15, .003); P[0, 0] = N[0, 0] = 0; A(*pair(strap('hip', 'strap', P, N, .036, .008, 'near', 4)))
    P, N = on_skin(skin, [(.262, -.50, 1.105), (.242, -.66, 1.090), (.190, -.80, 1.080), (.100, -.872, 1.075), (.0, -.870, 1.072)], 13, .008); P[-1, 0] = 0; P[-2:, 1] = np.minimum(P[-2:, 1], -.872); N[-2:] = (0, -1, .05); A(*pair(strap('breeching', 'strap', P, N, .068, .010, 'near', 4)))
    # bridle with blinkers
    K = lambda pts: [tuple(head(*p)) for p in pts]
    for name, pts, w, n in (('cheek', K([(.052, .487, -.070), (.056, .42, -.066), (.064, .33, -.066), (.086, .225, -.055), (.090, .115, -.048), (.076, .035, -.030), (.040, -.030, .012), (0, -.055, .025)]), .026, 13), ('brow', K([(.088, .072, -.044), (.066, .070, .030), (.034, .074, .054), (0, .076, .060)]), .026, 7), ('throat', K([(.078, .040, -.035), (.080, .050, -.110), (.058, .075, -.185), (0, .095, -.215)]), .018, 8), ('nose', K([(0, .36, .040), (.040, .36, .020), (.056, .365, -.060), (.040, .37, -.130), (0, .375, -.150)]), .028, 11)):
        P, N = on_skin(skin, pts, n, .004 if name != 'throat' else .008); P[-1, 0] = 0
        if name == 'nose': P[0, 0] = 0
        A(*pair(strap(name, 'strap', P, N, w, .006, 'head', 3 if name != 'nose' else 4)))
    G = np.array([[head(.091 + .030 * (v + 1) / 2 + .006 * (1 - u * u), .172 + .047 * u * (1 - .22 * max(v, 0) ** 2), -.012 + (.050 if v > 0 else .040) * v * (1 - .22 * u * u)) for v in (-1, -.5, 0, .5, 1)] for u in (-1, -.5, 0, .5, 1)]); A(*pair(sheet('blinker', 'collar', G, .007, 'head'))); b = head(.060, .487, -.074); A(*pair(tube('bitring', 'brass', [b + HA * np.cos(q) * .030 + HN * np.sin(q) * .030 for q in np.linspace(0, 2 * np.pi, 11)], .0045, 4, 'head', caps=False)))
    # lines from the bit to the ring on the hames and on to the back pad
    b = head(.062, .490, -.085)
    for s in (1, -1): hp = (H_[2, :3] + V(.020, .010, .0)) * V(s, 1, 1); P = even([b * V(s, 1, 1), V(.110 * s, 1.10, 1.33), V(.138 * s, .82, 1.445), V(.130 * s, .60, 1.515), hp], 11); A(strap('line', 'strap', P, np.tile(V(s, 0, .2), (11, 1)), .019, .004, 'line', 4, length=True), strap('lineback', 'strap', P, np.tile(V(-s, 0, -.2), (11, 1)), .019, .004, 'line', 3, length=True))
    return out
