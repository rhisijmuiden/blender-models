"""Longhorn cow for Longhorn Legacy: shape, mesh levels, skeleton, animations, textures, .glb files.

    blender --background --python scripts/frontier-ranch/longhorn.py -- WORKFOLDER [stage ...]

Stages, in order: field mesh rig paint export pictures (none given = all). Each stage keeps its result in
WORKFOLDER, so a later stage can be run again on its own. WORKFOLDER must be an absolute path.
"""
import os, sys, time
import numpy as np, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import longhorn_shape as shape
from longhorn_shape import V, smooth

STEP, HEAD_STEP = .0025, .00125
HEAD_BOX = ((-.0125, .755, .93), (.315, 1.20, 1.50))
LEVELS = {'': (17600, 4096), '-medium': (4000, 1024), '-low': (1000, 512), '-far': (480, 256)}        # triangles, texture size
TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FCLEFT, HCLEFT, FSOLE, HSOLE, HORN, EYE, LASH = range(16)
DENSITY = {HEAD: 1.5, EARF: 1.1, EARB: .9, FCLEFT: .8, HCLEFT: .8, FSOLE: .35, HSOLE: .35, HORN: 1.1, EYE: 2.4, TAIL: 1., LASH: .5, FOREO: 1.2, FOREI: 1.1, HINDO: 1.2, HINDI: 1.1}


# ------------------------------------------------------------------ field
def fields(work):
    for name, kw in (('body', dict(step=STEP)), ('head', dict(lo=HEAD_BOX[0], hi=HEAD_BOX[1], step=HEAD_STEP))):
        t = time.time(); s = shape.build(**kw); np.save(f'{work}/field_{name}.npy', s.D); np.savez(f'{work}/field_{name}.npz', lo=s.lo, h=s.h); print('field', name, s.D.shape, round(time.time() - t))


class Grid:
    def __init__(s, work, name):
        q = np.load(f'{work}/field_{name}.npz'); s.lo = q['lo']; s.h = float(q['h']); s.D = np.load(f'{work}/field_{name}.npy', mmap_mode='r'); s.top = s.lo + s.h * (np.array(s.D.shape) - 1)

    def at(s, P):
        q = (np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - s.lo) / s.h; q = np.clip(q, 0, np.array(s.D.shape) - 1.001).astype('f4'); i = q.astype('i4'); t = q - i; out = 0
        for c in range(8):
            o = [(c >> j) & 1 for j in range(3)]; w = 1
            for j in range(3): w = w * (t[:, j] if o[j] else 1 - t[:, j])
            out = out + s.D[i[:, 0] + o[0], i[:, 1] + o[1], i[:, 2] + o[2]] * w
        return out


class Skin:
    """the distance field, fine in the head box and blended into the body grid at its border"""
    def __init__(s, work): s.b = Grid(work, 'body'); s.h = Grid(work, 'head')

    def _mix(s, P, fb, fh):
        lo, hi = s.h.lo, s.h.top; d = np.minimum(np.minimum(P[:, 1] - lo[1], P[:, 2] - lo[2]), np.minimum(hi[1] - P[:, 1], hi[2] - P[:, 2])); w = smooth((d - .006) / .02)
        out = fb(P); m = w > 0
        if m.any():
            x = fh(P[m]); k = w[m] if x.ndim == 1 else w[m][:, None]; out[m] = out[m] * (1 - k) + x * k
        return out.astype('f4')

    def value(s, P): return s._mix(P, s.b.at, s.h.at)

    def normal(s, P, e=1.):
        def g(G):
            def f(P):
                h = G.h * e; return np.stack([(G.at(P + np.eye(3)[i] * h) - G.at(P - np.eye(3)[i] * h)) / (2 * h) for i in range(3)], -1)
            return f
        return s._mix(P, g(s.b), g(s.h))

    def project(s, P, steps=3, far=.02):
        Q = P.copy()
        for _ in range(steps):
            n = s.normal(Q); d = s.value(Q); Q = Q - n * (d / np.maximum((n * n).sum(1), .2))[:, None]
        move = Q - P; l = np.linalg.norm(move, axis=1, keepdims=True); return P + move * np.minimum(1, far / np.maximum(l, 1e-9))


def unit(n): return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


# ------------------------------------------------------------------ mesh
def horn_line(n=60):
    P = shape.spline(shape.HORN, 12); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([np.interp(t, d, P[:, i]) for i in range(3)], 1) + shape.POLL, d[-1]


def horn_radius(t):
    """t from 0 at the skull to 1 at the tip"""
    return .0385 * (1 - t ** 1.9) ** .95 * (1 - .10 * t) + .0012


def half_mesh(work):
    """right half (x >= 0) of the cow as triangles with an island number per triangle"""
    import openvdb
    from longhorn_mesh import cut, clean
    G = Grid(work, 'body'); D = np.array(G.D); n0 = int(round(-G.lo[0] / G.h)); g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.concatenate([D[n0 + 1:][::-1], D[n0:]], 0))); P, T, Q = g.convertToPolygons(0., 0.)
    P = np.asarray(P, 'f8') * G.h; P[:, 0] -= (D.shape[0] - n0 - 1) * G.h; P[:, 1] += G.lo[1]; P[:, 2] += G.lo[2]
    me = bpy.data.meshes.new('high'); me.from_pydata(P.tolist(), [], np.asarray(Q).tolist()); o = bpy.data.objects.new('high', me); bpy.context.scene.collection.objects.link(o); print('high', len(P))
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 260000 / (2 * len(Q)); m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); N = len(e.vertices); X = np.empty(N * 3, 'f4'); e.vertices.foreach_get('co', X); X = X.reshape(-1, 3).astype('f8'); e.calc_loop_triangles(); F = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3)
    bpy.data.objects.remove(o)
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); c = X[F].mean(1); up = (n[:, 2] * (c[:, 2] > 1.3)).sum()
    if up < 0: F = F[:, ::-1]
    L = np.zeros(len(F), 'i4'); every = lambda: np.arange(len(F))
    X, F, L, s = cut(X, F, L, X[:, 0].copy(), every()); k = s > 0; X, F, u, L = clean(X, F[k], L[k]); X[np.abs(X[:, 0]) < 1e-5, 0] = 0
    cen = lambda: X[F].mean(1)

    def split(gf, box, a, b=None):
        """cuts the faces for which box(centre) holds; positive side gets island a, the other side b"""
        nonlocal X, F, L
        sel = np.nonzero(box(cen()))[0]; X, F, L, s = cut(X, F, L, gf(X), sel); L = np.where(s > 0, a, L) if b is None else np.where(s > 0, a, np.where(s < 0, b, L)); X, F, u, L = clean(X, F, L)
    zc = lambda T: np.interp
    line = lambda T, z: np.interp(z, [p[2] for p in T[::-1]], [p[0] for p in T[::-1]])
    split(lambda P: P[:, 1] - .775, lambda c: c[:, 1] > .70, HEAD)
    from longhorn_shape import ear_frame, head
    u, v, w = ear_frame(); E = head(*shape.EAR['base']); EL = shape.EAR['length']
    split(lambda P: (P - E) @ u - .052, lambda c: (L == HEAD) & ((c - E) @ u > .03) & (c[:, 0] > .1) & ((c - E) @ w < .06), EARB)

    def mid(P):
        q = P - E - u * EL * .5; a, c, e = q @ u, q @ v, q @ w; tc = np.clip(a / EL + .5, 0, 1); cv = .30 * (c / shape.EAR['width']) ** 2 * shape.EAR['width'] * (1.35 - tc) + .018 * tc ** 2 - .006; return e - cv
    split(mid, lambda c: L == EARB, EARF, EARB)
    split(lambda P: .600 - P[:, 2], lambda c: (c[:, 1] > .2) & (c[:, 1] < .62) & (c[:, 0] > .04) & (c[:, 2] < .66) & (L == TORSO), FOREO)
    split(lambda P: .655 - P[:, 2], lambda c: (c[:, 1] < -.60) & (c[:, 1] > -.90) & (c[:, 0] > .04) & (c[:, 2] < .72) & (L == TORSO), HINDO)
    # tail: what hangs free behind the cow
    split(lambda P: 1.165 - P[:, 2], lambda c: (c[:, 1] < -.945) & (c[:, 0] < .06) & (c[:, 2] > 1.1) & (c[:, 2] < 1.23) & (L == TORSO), TAIL)
    L[(L == TORSO) & (cen()[:, 1] < -.945) & (cen()[:, 2] < 1.165) & (cen()[:, 0] < .065)] = TAIL
    for T, O, I, K, S, name in ((shape.FORE, FOREO, FOREI, FCLEFT, FSOLE, 'fore'), (shape.HIND, HINDO, HINDI, HCLEFT, HSOLE, 'hind')):
        x0 = shape.FOOT[name][0]; split(lambda P: P[:, 0] - line(T, P[:, 2]), lambda c: L == O, O, I)
        split(lambda P: .0032 - P[:, 2], lambda c: (L == O) | (L == I), S)
        for lab, sx in ((O, 1), (I, -1)):
            split(lambda P: np.minimum(-sx * (P[:, 0] - x0 - sx * (.0262 + .0045 * np.clip((.078 - P[:, 2]) / .078, 0, 1))), .058 - P[:, 2]), lambda c: (L == lab) & (c[:, 2] < .08), K)
    L = tidy(F, L, 40); X, F, u, L = clean(X, F[L >= 0], L[L >= 0])
    # horn: a tube with a closed tip
    C, length = horn_line(200); R = 15; rows = 27; t = np.linspace(0, 1, rows) ** .93; ci = np.stack([np.interp(t, np.linspace(0, 1, 200), C[:, i]) for i in range(3)], 1); tg = unit(np.gradient(C, axis=0)); ti = np.stack([np.interp(t, np.linspace(0, 1, 200), tg[:, i]) for i in range(3)], 1)
    a0 = unit(np.cross(ti, V(0, 1, 0))); HV, HN_, HF = [], [], []; b0 = np.cross(a0, ti); r = horn_radius(t); dr = np.gradient(r, t * length)
    for i in range(rows):
        for j in range(R):
            an = 2 * np.pi * j / R; d = a0[i] * np.cos(an) + b0[i] * np.sin(an); HV.append(ci[i] + d * r[i]); HN_.append(d - ti[i] * dr[i])
    HV.append(C[-1] + tg[-1] * .003); HN_.append(tg[-1]); nb = len(X)
    for i in range(rows - 1):
        for j in range(R): a, b = i * R + j, i * R + (j + 1) % R; HF += [(a, b, a + R), (b, b + R, a + R)]
    HF += [((rows - 1) * R + j, (rows - 1) * R + (j + 1) % R, rows * R) for j in range(R)]; HV = np.array(HV); HF = np.array(HF)
    q = HV[HF[5]]; 
    if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - ci[0]) < 0: HF = HF[:, ::-1]; print('horn turned')
    # eye: the part of the ball that can be seen
    c = head(*shape.EYE); ax = unit(V(1, .10, .05)); s1 = unit(np.cross(ax, V(0, 0, 1))); s2 = np.cross(ax, s1); EV, EF = [c + ax * shape.EYE_R], []; er, es = 7, 18
    for i in range(1, er + 1):
        for j in range(es): ph = i / er * 1.22; an = 2 * np.pi * j / es; EV.append(c + shape.EYE_R * (ax * np.cos(ph) + np.sin(ph) * (s1 * np.cos(an) + s2 * np.sin(an))))
    EF = [(0, 1 + j, 1 + (j + 1) % es) for j in range(es)]
    for i in range(er - 1):
        for j in range(es): a, b = 1 + i * es + j, 1 + i * es + (j + 1) % es; EF += [(a, a + es, b), (b, a + es, b + es)]
    EV = np.array(EV); EF = np.array(EF); q = EV[EF[0]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ ax < 0: EF = EF[:, ::-1]
    return X, F, L, (HV, HF, np.array(HN_)), (EV, EF, unit(EV - c))


def far_horn(b, uv):
    """three-sided horn from points of the full one. b = its first vertex, uv = place on the picture per vertex"""
    R, rows = 15, 27; ring = lambda i: [b + i * R, b + i * R + 5, b + i * R + 10, b + rows * R + 1 + i]; I = [0, 8, 14, 19, 24]; T = []
    for a, c in zip(I[:-1], I[1:]):
        p, q = ring(a), ring(c)
        for k in range(3): T += [(p[k], p[k + 1], q[k]), (p[k + 1], q[k + 1], q[k])]
    p = ring(I[-1]); T += [(p[k], p[k + 1], b + rows * R) for k in range(3)]; T = np.array(T)[:, ::-1]
    return T, np.array([[uv[int(v), HORN] for v in t] for t in T])


def far_cow(X, N, T, L):
    """half a cow for the distance: rings through points of the full mesh. Returns triangles, island per triangle
    and, per corner, the point whose place on the picture is used (it lies in the island of the triangle)."""
    isl = {l: np.unique(T[L == l]) for l in (TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL)}; on = lambda *l: np.concatenate([isl[i] for i in l]); F = []
    mid = np.abs(X[:, 0]) < 1e-9

    def pick(c, d, among, axis, thick):
        """the point that lies furthest in direction d, in the slice around c; near the middle line: on it"""
        d = unit(V(*d)); q = X[among] - c; near = np.abs(q @ axis) < thick; r = q @ d; side = np.linalg.norm(q - np.outer(r, d), axis=1); s = r - .55 * side - 9 * ~near
        if abs(d[0]) < 1e-9: s = s - 9 * ~mid[among]
        else: s = s - 9 * mid[among]
        return int(among[s.argmax()])

    def add(fs):
        """a patch of triangles that belong together; turned as a whole so that it looks outwards"""
        fs = [f for f in fs if len(set(f)) == 3]; s = sum(np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]) @ N[list(f)].sum(0) for f in fs); F.extend([f if s > 0 else f[::-1] for f in fs])

    def strip(a, b): add([q for k in range(len(a) - 1) for q in ((a[k], a[k + 1], b[k]), (a[k + 1], b[k + 1], b[k]))])
    FAN = lambda up: (up, V(.6, 0, 0) + up, V(1, 0, 0) + up * .35, V(1, 0, 0) - up * .35, V(.6, 0, 0) - up, -up)
    body = on(TORSO); body = body[(X[body, 2] > .60)]; rings = []
    for f, z, tilt in ((-.945, 1.14, 0), (-.87, 1.11, 0), (-.72, 1.08, 0), (-.52, 1.06, 0), (-.36, 1.03, 0), (-.12, .99, 0), (.12, .98, 0), (.30, .98, 0), (.45, 1.0, .25), (.59, 1.05, .45), (.71, 1.15, .6)):
        ax = unit(V(0, 1, tilt)); up = unit(np.cross(V(1, 0, 0), ax)); c = V(0, f, z); rings.append([pick(c, d, body, ax, .035) for d in FAN(up)])
    hd = on(HEAD); from longhorn_shape import head, HA, HN
    for h, d in ((.0, .01), (.14, -.02), (.27, -.03), (.44, -.035)):
        ax = unit(HA); up = unit(HN); c = head(0, h, d); rings.append([pick(c, q, hd, ax, .025) for q in FAN(up)])
    k = len(rings) - 4; rings[k] = rings[k][:3] + rings[k + 1][3:]                                  # the throat starts at the jaw
    for a, b in zip(rings[:-1], rings[1:]): strip(a, b)
    for r in (rings[0], rings[-1]): add([(r[0], r[i], r[i + 1]) for i in range(1, 5)])
    ears = on(EARB); u = shape.ear_frame()[0]; q = X[ears] @ u; tip = ears[q.argmax()]; root = ears[q < q.min() + .03]; a, b = root[X[root, 2].argmax()], root[X[root, 2].argmin()]; w = ears[np.abs(q - (q.min() + .09)) < .02]; m, n = w[X[w, 2].argmax()], w[X[w, 2].argmin()]; blade = [(a, b, m), (b, n, m), (m, n, tip)]
    for O, I, line, high in ((FOREO, FOREI, shape.FORE, ((.80, .14), (.62, .10), (.44, .12), (.14, .12), (.006, .13))), (HINDO, HINDI, shape.HIND, ((1.05, .27), (.74, .15), (.52, .12), (.14, .12), (.006, .13)))):
        leg = on(O, I, TORSO); leg = leg[(X[leg, 1] > 0) == (O == FOREO)]; old = None
        for z, far in high:
            z_ = np.array([p[2] for p in line[::-1]]); c = V(np.interp(z, z_, [p[0] for p in line[::-1]]), np.interp(z, z_, [p[1] for p in line[::-1]]), z); near = leg[(np.linalg.norm(X[leg] - c, axis=1) < far)]; new = [pick(c, d, near, V(0, 0, 1), .02 if z < .7 else .03) for d in ((.15, 1, 0), (.8, -.7, 0), (-.8, -.7, 0))]
            if old: strip(old + old[:1], new + new[:1])
            old = new
    tl = on(TAIL); lo = X[tl, 2].min(); q = body[mid[body] & (X[body, 2] > 1.17)]; old = [int(q[X[q, 1].argmin()])] * 3
    for z in (1.14, lo + .30, lo + .16):
        s = tl[np.abs(X[tl, 2] - z) < .03]; c = X[s].mean(0) * V(0, 1, 1); new = [pick(c, d, s, V(0, 0, 1), .03) for d in ((0, 1, 0), (1, 0, 0), (0, -1, 0))]
        if old: strip(old, new)
        old = new
    end = int(tl[X[tl, 2].argmin()]); add([(old[0], old[1], end), (old[1], old[2], end)]); out = list(F)
    for f in blade: out += [f, f[::-1]]
    out = np.array(out); names = np.array(list(isl)); G, lab = out.copy(), []
    for i, f in enumerate(out):
        d = [sum(np.linalg.norm(X[isl[l]] - X[v], axis=1).min() for v in f) for l in names]; l = int(names[int(np.argmin(d))]); lab.append(l)
        for k, v in enumerate(f):
            if v not in isl[l]: G[i, k] = isl[l][np.linalg.norm(X[isl[l]] - X[v], axis=1).argmin()]
    return out, np.array(lab), G


def tidy(F, L, least):
    """scraps of an island (fewer triangles than `least`) go to the island they touch most"""
    L = L.copy(); E = {}
    for i, f in enumerate(F):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append(i)
    nb = [[] for _ in F]
    for fs in E.values():
        if len(fs) == 2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    for _ in range(4):
        seen = np.zeros(len(F), bool); moved = 0
        for s in range(len(F)):
            if seen[s]: continue
            C = [s]; seen[s] = True; out = []
            for i in C:
                for j in nb[i]:
                    if L[j] != L[i]: out.append(L[j])
                    elif not seen[j]: seen[j] = True; C.append(j)
            if len(C) < (400 if L[s] == TAIL and least > 20 else least) and out: L[C] = np.bincount(out).argmax(); moved += 1
            elif len(C) < 12 and not out: L[C] = -1                       # a loose crumb
        if not moved: break
    return L


def lashes():
    """a row of thin curved hairs on the upper lid; two triangles each"""
    from longhorn_shape import head, HA, HN, EYE_R, EYE
    c = head(*EYE); Vv, Ff = [], []
    for sg, N, ln in ((1, 26, .020),):
        for q in np.linspace(-.0185, .0195, N):
            z = sg * (np.sqrt(max(.0280 ** 2 - q * q, 0)) - .0130 + .0012) - q * .18; x = np.sqrt(max((EYE_R + .0035) ** 2 - q * q - z * z, 0)); p = c + V(1, 0, 0) * x + HA * q + HN * z
            d = unit(V(1, 0, 0) * .75 + HN * sg * .55 + HA * q * 22); e = unit(V(1, 0, 0) * .35 + HN * sg * .95 + HA * q * 30); sd = unit(np.cross(d, HN)) * .00042; l = ln * (1 - .35 * abs(q / .02) ** 2); b = len(Vv)
            Vv += [p - sd - d * .002, p + sd - d * .002, p + d * l * .55, p + d * l * .55 + e * l * .5]; Ff += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return np.array(Vv), np.array(Ff)


def unwrap(X, F, L, work):
    """flattens the islands of the whole cow in Blender; returns uv per corner"""
    me = bpy.data.meshes.new('u'); me.from_pydata(X.tolist(), [], F.tolist()); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or L[e.link_faces[0].index] != L[e.link_faces[1].index])
    # the horn and the closed shapes need one cut along their length
    bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.001); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.minimize_stretch(iterations=200); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); k = np.array([DENSITY.get(int(i) % 100, 1.) for i in L]); uv = uv * k[:, None, None]
    me.uv_layers.active.data.foreach_set('uv', uv.ravel().astype('f4')); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=.0028, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active.data.foreach_get('uv', uv_ := np.empty(len(me.loops) * 2, 'f4')); bpy.data.objects.remove(o); return uv_.reshape(-1, 3, 2).astype('f8')


def horn_seam(HV, HF):
    """doubles the vertices along one line of the horn so that it can be rolled flat"""
    R = 15; rows = (len(HV) - 1) // R; n = len(HV); HV = np.vstack([HV, HV[np.arange(rows) * R]]); HF = HF.copy()
    for f in HF:
        if any(v < rows * R and v % R == R - 1 for v in f):
            for k in range(3):
                if f[k] < rows * R and f[k] % R == 0: f[k] = n + f[k] // R
    return HV, HF


def mirror_sheet(Xh, Fh): return Xh * V(-1, 1, 1), Fh[:, ::-1]


def mesh(work):
    from longhorn_mesh import Simplifier, clean
    t0 = time.time(); skin = Skin(work); X, F, L, horn, eye = half_mesh(work); print('half', len(F), round(time.time() - t0))
    f, z = X[:, 1], X[:, 2]; imp = np.ones(len(X)); leg = (z < .66) & (X[:, 0] > .05) & (f < .6) & (f > -.9)
    face = np.zeros(len(X), bool); face[F[np.isin(L, [HEAD, EARF, EARB])]] = True; tail = np.zeros(len(X), bool); tail[F[L == TAIL]] = True
    imp[leg] = 3.; imp[leg & (z < .17)] = 9.; imp[face] = 7.; imp[tail] = 1.2
    from longhorn_shape import head, EYE as EY
    for c, r, k in ((head(*EY), .05, 40.), (head(.04, .48, .0), .045, 22.), (head(.03, .44, -.09), .055, 16.)): imp = np.maximum(imp, k * np.exp(-((X - c) ** 2).sum(1) / r ** 2))
    far = np.full(len(X), .075); far[leg] = .045; far[face] = .035; far[(f > .45) & ~face] = .05; far[tail] = .055
    extra = 2 * (len(horn[1]) + len(eye[1]) + len(lashes()[1])); target = (LEVELS[''][0] - extra) // 2
    S = Simplifier(X, F, L, imp, length=2e-4, maxlen=far); T, keep, _ = S.run(target); L = L[keep]; X, T, u, L = clean(X, T, L); L = tidy(T, L, 4); X, T, u, L = clean(X, T[L >= 0], L[L >= 0]); print('full half', len(T), round(time.time() - t0))
    N = unit(skin.normal(X, 1.6)); mid = X[:, 0] == 0; N[mid, 0] = 0; N = unit(N)
    HV, HF = horn_seam(horn[0], horn[1]); HNn = unit(np.vstack([horn[2], horn[2][np.arange((len(horn[0]) - 1) // 15) * 15]]))
    LV, LF = lashes(); parts = [(X, T, L, N), (HV, HF, np.full(len(HF), HORN), HNn), (eye[0], eye[1], np.full(len(eye[1]), EYE), eye[2]), (LV, LF, np.full(len(LF), LASH), unit(LV - head(*EY)))]
    Xs, Ts, Ls, Ns, b = [], [], [], [], 0
    for x, t, l, n in parts: Xs.append(x); Ts.append(t + b); Ls.append(l); Ns.append(n); b += len(x)
    X, T, L, N = np.concatenate(Xs), np.concatenate(Ts), np.concatenate(Ls), np.concatenate(Ns); mX, mT = mirror_sheet(X, T)
    uv = unwrap(np.vstack([X, mX]), np.vstack([T, mT + len(X)]), np.r_[L, L + 100], work); uvL, uvR = uv[:len(T)], uv[len(T):][:, ::-1]; print('unwrapped', round(time.time() - t0))
    T0, L0 = T, L; wedge = {}
    for i, t in enumerate(T):
        for k in range(3): wedge[int(t[k]), int(L[i])] = uvR[i, k]
    out = {}; cur = (T, L, uvL); full = {(int(v), int(l)): uvL[i, k] for i, (t, l) in enumerate(zip(T, L)) for k, v in enumerate(t)}
    for name, (tri, size) in LEVELS.items():
        if name:
            T, L, uvL = cur
            if name == '-medium': k = L != LASH; T, L, uvL = T[k], L[k], uvL[k]
            on = lambda *a: np.isin(np.arange(len(X)), T[np.isin(L, a)]); ho, ey, fc, lg, tl = on(HORN), on(EYE), on(HEAD, EARF, EARB), on(FOREO, FOREI, HINDO, HINDI, FCLEFT, HCLEFT), on(TAIL); k = {'-medium': (3, 4, 8, 14, 2.5), '-low': (3, 4, 8, 60, 2.5)}.get(name); w = np.ones(len(X))
            if name == '-far':
                T, L, G = far_cow(X, N, T0, L0); FT, FU = far_horn(len(parts[0][0]), full); T = np.vstack([T, FT]); G = np.vstack([G, FT]); L = np.r_[L, np.full(len(FT), HORN)]
            else:
                w[lg] = k[0]; w[fc] = k[1]; w[fc & (X[:, 2] < 1.15)] = k[2]; w[ho] = k[3]; w[ey] = 3.; w[tl] = k[4]
                if name == '-low': q = ~np.isin(L, [FSOLE, HSOLE]); T, L, uvL = T[q], L[q], uvL[q]         # what nobody sees from that distance
                S = Simplifier(X, T, L, w, uv=uvL, length=1e-5); T, keep, uvL = S.run(tri // 2); L = L[keep]; G = T
            cur = (T, L, uvL); uvL = np.array([[full[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        else: G = T
        uR = np.array([[wedge[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        # both halves together; the middle line is shared
        n = len(X); mp = np.arange(n) + n; mid = np.abs(X[:, 0]) < 1e-9; mp[mid] = np.nonzero(mid)[0]
        AX = np.vstack([X, X * V(-1, 1, 1)]); AN = np.vstack([N, N * V(-1, 1, 1)]); AT = np.vstack([T, mp[T][:, ::-1]]); AU = np.concatenate([uvL, uR[:, ::-1]]); AL = np.r_[L, L]; u, inv = np.unique(AT, return_inverse=True)
        out[name] = dict(X=AX[u] * V(1, -1, 1), N=AN[u] * V(1, -1, 1), T=inv.reshape(-1, 3)[:, ::-1], UV=AU[:, ::-1], L=AL, side=np.r_[np.zeros(len(L)), np.ones(len(L))]); print(name or 'full', len(AT), len(u), round(time.time() - t0))
    np.savez(f'{work}/mesh.npz', **{f'{k or "-full"}/{a}': b for k, d in out.items() for a, b in d.items()})


def load_mesh(work):
    q = np.load(f'{work}/mesh.npz'); out = {}
    for k in q.files: a, b = k.split('/'); out.setdefault('' if a == '-full' else a, {})[b] = q[k]
    return out


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]; work = arg[0]; stages = arg[1:] or ['field', 'mesh', 'rig', 'paint', 'export', 'pictures']; os.makedirs(work, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for st in stages:
        t = time.time(); print('==', st, flush=True)
        if st == 'field': fields(work)
        elif st == 'mesh': mesh(work)
        else:
            import longhorn_out as out
            getattr(out, st)(work)
        print('== done', st, round(time.time() - t), flush=True)
