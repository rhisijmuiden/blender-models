"""Grey wolf for Longhorn Legacy: shape, mesh levels, skeleton, animations, textures, .glb files.

    blender --background --python scripts/frontier-ranch/wolf.py -- WORKFOLDER [stage ...]

Stages, in order: field mesh rig paint export pictures (none given = all). Each stage keeps its result in
WORKFOLDER, so a later stage can be run again on its own. WORKFOLDER must be an absolute path.
"""
import os, sys, time
import numpy as np, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import wolf_shape as shape
from wolf_shape import V, smooth

STEP, HEAD_STEP = .0015, .0007
HEAD_BOX = ((-.007, .395, .705), (.130, .822, 1.050))
LEVELS = {'': (14000, 4096), '-medium': (3500, 1024), '-low': (900, 512), '-far': (250, 256)}        # triangles, texture size
TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FSOLE, HSOLE, EYE = range(12)
DENSITY = {HEAD: 1.7, EARF: 1.3, EARB: 1.1, FSOLE: .6, HSOLE: .6, EYE: 2.6, TAIL: .95, FOREO: 1.15, FOREI: 1.05, HINDO: 1.15, HINDI: 1.05}


# ------------------------------------------------------------------ field
def fields(work):
    for name, kw in (('body', dict(step=STEP)), ('head', dict(lo=HEAD_BOX[0], hi=HEAD_BOX[1], step=HEAD_STEP))):
        t = time.time(); s = shape.build(**kw); np.save(f'{work}/field_{name}.npy', s.D); np.savez(f'{work}/field_{name}.npz', lo=s.lo, h=s.h); print('field', name, s.D.shape, round(time.time() - t), flush=True)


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
def half_mesh(work):
    """right half (x >= 0) of the wolf as triangles with an island number per triangle"""
    import openvdb
    from wolf_mesh import cut, clean
    G = Grid(work, 'body'); D = np.array(G.D); skin = Skin(work); ax = [G.lo[i] + np.arange(D.shape[i]) * G.h for i in range(3)]
    sl = tuple(slice(int(np.searchsorted(ax[i], skin.h.lo[i])), int(np.searchsorted(ax[i], skin.h.top[i]))) for i in range(3)); g3 = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1)
    for a in range(g3.shape[0]): D[sl[0].start + a, sl[1], sl[2]] = skin.value(g3[a].reshape(-1, 3)).reshape(g3.shape[1:3])          # the finer head into the body grid
    n0 = int(round(-G.lo[0] / G.h)); g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.concatenate([D[n0 + 1:][::-1], D[n0:]], 0))); P, T, Q = g.convertToPolygons(0., 0.)
    P = np.asarray(P, 'f8') * G.h; P[:, 0] -= (D.shape[0] - n0 - 1) * G.h; P[:, 1] += G.lo[1]; P[:, 2] += G.lo[2]
    me = bpy.data.meshes.new('high'); me.from_pydata(P.tolist(), [], np.asarray(Q).tolist()); o = bpy.data.objects.new('high', me); bpy.context.scene.collection.objects.link(o); print('high', len(P))
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 300000 / (2 * len(Q)); m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); N = len(e.vertices); X = np.empty(N * 3, 'f4'); e.vertices.foreach_get('co', X); X = X.reshape(-1, 3).astype('f8'); e.calc_loop_triangles(); F = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3)
    bpy.data.objects.remove(o)
    if (np.einsum('ij,ij->i', X[F[:, 0]], np.cross(X[F[:, 1]], X[F[:, 2]]))).sum() < 0: F = F[:, ::-1]
    L = np.zeros(len(F), 'i4'); X, F, L, s = cut(X, F, L, X[:, 0].copy(), np.arange(len(F))); k = s > 0; X, F, u, L = clean(X, F[k], L[k]); X[np.abs(X[:, 0]) < 1e-5, 0] = 0
    cen = lambda: X[F].mean(1)

    def split(gf, box, a, b=None):
        """cuts the faces for which box(centre) holds; positive side gets island a, the other side b"""
        nonlocal X, F, L
        sel = np.nonzero(box(cen()))[0]; X, F, L, s = cut(X, F, L, gf(X), sel); L = np.where(s > 0, a, L) if b is None else np.where(s > 0, a, np.where(s < 0, b, L)); X, F, u, L = clean(X, F, L)
    line = lambda T, z: np.interp(z, [p[2] for p in T[::-1]], [p[0] for p in T[::-1]])
    split(lambda P: P[:, 1] - .430, lambda c: c[:, 1] > .38, HEAD)
    u, v, w = shape.ear_frame(); E = shape.head1(*shape.EAR['base']); EL = shape.EAR['length']
    loc = lambda P: shape.size1(P) - E; inear = lambda c: (np.abs(loc(c) @ w) < .034) & (np.abs(loc(c) @ v) < .05)
    split(lambda P: loc(P) @ u - .030, lambda c: (L == HEAD) & (loc(c) @ u > .015) & inear(c), EARB)
    split(lambda P: loc(P) @ w - shape.ear_curve(np.clip(loc(P) @ v, -.038, .038), np.clip(loc(P) @ u / EL, 0, 1)), lambda c: L == EARB, EARF, EARB)
    split(lambda P: .395 - P[:, 2], lambda c: (c[:, 1] > .12) & (c[:, 1] < .36) & (c[:, 0] > np.where(c[:, 2] < .15, .004, .03)) & (c[:, 2] < .425) & (L == TORSO), FOREO)
    tail = lambda P: (P - V(0, -.474, .648)) @ V(0, -.5, -.866)
    split(tail, lambda c: (c[:, 1] < -.435) & (c[:, 0] < .055) & (np.abs(tail(c)) < .03) & (L == TORSO), TAIL)
    # the tail is all that hangs below that cut
    g = tail(cen()); c = cen(); ok = g > 0; Q = shape.spline(shape.TAIL, 8); dd = np.concatenate([(np.sqrt(((c[i:i + 20000, None, :] - Q[None, :, :3]) ** 2).sum(2)) - Q[None, :, 3] * 1.05 - .016).min(1) for i in range(0, len(c), 20000)]); ok &= (dd < 0) & (c[:, 1] < -.435); seen = max(loose(F, ok), key=len)
    L[L == TAIL] = TORSO; L[seen] = TAIL; print('tail', len(seen), c[seen].min(0).round(3), c[seen].max(0).round(3))
    parts = loose(F, L == TORSO); big = max(len(p) for p in parts); c = cen()
    for p in parts:
        if len(p) < big and c[p].mean(0)[1] < -.45: L[p] = TAIL                      # locks at the edge of the tail
    split(lambda P: .500 - P[:, 2], lambda c: (c[:, 1] < -.13) & (c[:, 0] > np.where(c[:, 2] < .15, .004, .03)) & (c[:, 2] < .53) & (L == TORSO), HINDO)
    for T, O, I, S in ((shape.FORE, FOREO, FOREI, FSOLE), (shape.HIND, HINDO, HINDI, HSOLE)):
        split(lambda P: P[:, 0] - line(T, P[:, 2]), lambda c: L == O, O, I); split(lambda P: .0040 - P[:, 2], lambda c: (L == O) | (L == I), S)
    L = tidy(F, L, 60); X, F, u, L = clean(X, F[L >= 0], L[L >= 0])
    # eye: the part of the ball that can be seen
    c = shape.head(*shape.EYE); ax, s1, s2 = shape.eye_frame(); EV, EF = [c + ax * shape.EYE_R * shape.HS], []; er, es = 6, 16
    for i in range(1, er + 1):
        for j in range(es): ph = i / er * 1.25; an = 2 * np.pi * j / es; EV.append(c + shape.EYE_R * shape.HS * (ax * np.cos(ph) + np.sin(ph) * (s1 * np.cos(an) + s2 * np.sin(an))))
    EF = [(0, 1 + j, 1 + (j + 1) % es) for j in range(es)]
    for i in range(er - 1):
        for j in range(es): a, b = 1 + i * es + j, 1 + i * es + (j + 1) % es; EF += [(a, a + es, b), (b, a + es, b + es)]
    EV = np.array(EV); EF = np.array(EF); q = EV[EF[0]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ ax < 0: EF = EF[:, ::-1]
    return X, F, L, (EV, EF, unit(EV - c))


def far_wolf(X, N, T, L):
    """half a wolf for the distance: rings through points of the full mesh. Returns triangles, island per triangle
    and, per corner, the point whose place on the picture is used (it lies in the island of the triangle)."""
    isl = {l: np.unique(T[L == l]) for l in (TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL)}; on = lambda *l: np.concatenate([isl[i] for i in l]); F = []
    mid = np.abs(X[:, 0]) < 1e-9

    def pick(c, d, among, axis, thick):
        """the point that lies furthest in direction d, in the slice around c; near the middle line: on it"""
        d = unit(V(*d)); q = X[among] - c; near = np.abs(q @ axis) < thick; r = q @ d; side = np.linalg.norm(q - np.outer(r, d), axis=1); s = r - .55 * side - 9 * ~near
        s = s - 9 * (~mid[among] if abs(d[0]) < 1e-9 else mid[among]); return int(among[s.argmax()])

    def add(fs):
        """a patch of triangles that belong together; turned as a whole so that it looks outwards"""
        fs = [f for f in fs if len(set(f)) == 3]; s = sum(np.cross(X[f[1]] - X[f[0]], X[f[2]] - X[f[0]]) @ N[list(f)].sum(0) for f in fs); F.extend([f if s > 0 else f[::-1] for f in fs])
    def strip(a, b): add([q for k in range(len(a) - 1) for q in ((a[k], a[k + 1], b[k]), (a[k + 1], b[k + 1], b[k]))])
    body = np.unique(on(TORSO, HINDO, HINDI)); body = body[X[body, 2] > .41]; rings = []; collar = np.intersect1d(isl[TORSO], isl[HEAD])
    for f, z, tilt in ((-.435, .66, 0), (-.33, .64, 0), (-.16, .65, 0), (.02, .62, 0), (.17, .61, 0), (.30, .63, .30)):
        ax = unit(V(0, 1, tilt)); up = unit(np.cross(V(1, 0, 0), ax)); c = V(0, f, z); rings.append([pick(c, d, body, ax, .02) for d in (up, V(1, 0, 0) * .8 + up, V(1, 0, 0) - up * .6, -up)])
    rings.append([pick(V(0, .43, .775), d, collar, V(0, 1, 0), .03) for d in (V(0, 0, 1), V(.8, 0, 1), V(1, 0, -.6), V(0, 0, -1))]); hd = on(HEAD)      # on the seam, so that no triangle crosses it
    for h, d in ((.045, -.04), (.150, -.05), (.262, -.055)):
        ax = unit(shape.HA); up = unit(shape.HN); c = shape.head(0, h, d); rings.append([pick(c, q, hd, ax, .012) for q in (up, V(1, 0, 0) + up * .55, V(1, 0, 0) - up * .6, -up)])
    for a, b in zip(rings[:-1], rings[1:]): strip(a, b)
    for r in (rings[0], rings[-1]): add([(r[0], r[1], r[2]), (r[0], r[2], r[3])])
    ears = on(EARB); u, v, w = shape.ear_frame(); q = X[ears] @ u; tip = ears[q.argmax()]; root = ears[q < q.min() + .012]; near = lambda p: int(hd[np.linalg.norm(X[hd] - p, axis=1).argmin()]); a, b = near(X[root[(X[root] @ v).argmax()]] - u * .030), near(X[root[(X[root] @ v).argmin()]] - u * .030); blade = [(a, b, tip)]
    for O, I, line, high in ((FOREO, FOREI, shape.FORE, ((.50, .085), (.395, .07), (.15, .06), (.006, .075))), (HINDO, HINDI, shape.HIND, ((.55, .12), (.50, .10), (.36, .08), (.25, .06), (.10, .06), (.006, .075)))):
        seam = np.intersect1d(isl[TORSO], np.r_[isl[O], isl[I]]); leg = np.unique(on(O, I, TORSO)); leg = leg[(X[leg, 1] > 0) == (O == FOREO)]; old = None
        for z, far in high:
            z_ = np.array([p[2] for p in line[::-1]]); c = V(np.interp(z, z_, [p[0] for p in line[::-1]]), np.interp(z, z_, [p[1] for p in line[::-1]]), z); near = leg[(np.linalg.norm(X[leg] - c, axis=1) < far)]; near = seam if z in (.395, .50) and np.abs(X[seam, 2] - z).max() < .01 else near; new = [pick(c, d, near, V(0, 0, 1), .015) for d in ((.15, 1, 0), (.8, -.7, 0), (-.8, -.7, 0))]
            if old: strip(old + old[:1], new + new[:1])
            old = new
    tl = on(TAIL); lo = X[tl, 2].min(); rear = body[mid[body] & (X[body, 1] < -.40)]; old = [int(rear[np.abs(X[rear, 2] - .60).argmin()]), rings[0][1], rings[0][0]]
    for z in (.60, .44):
        s = tl[np.abs(X[tl, 2] - z) < .02]; c = X[s].mean(0) * V(0, 1, 1); new = [pick(c, d, s, V(0, 0, 1), .02) for d in ((0, 1, 0), (1, 0, 0), (0, -1, 0))]; strip(old, new); old = new
    te = tl[mid[tl]]; end = int(te[X[te, 2].argmin()]); add([(old[0], old[1], end), (old[1], old[2], end)]); out = list(F)
    for f in blade: out += [f, f[::-1]]
    out = np.array(out); names = np.array(list(isl)); G, lab = out.copy(), []
    for i, f in enumerate(out):
        d = [sum(np.linalg.norm(X[isl[l]] - X[v], axis=1).min() for v in f) for l in names]; l = int(names[int(np.argmin(d))]); lab.append(l)
        for k, v in enumerate(f):
            if v not in isl[l]: G[i, k] = isl[l][np.linalg.norm(X[isl[l]] - X[v], axis=1).argmin()]
    return out, np.array(lab), G


def loose(F, on):
    """the connected pieces of the chosen faces"""
    own = {}; nb = {}; I = np.nonzero(on)[0]
    for i in I:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = (min(F[i][a], F[i][b]), max(F[i][a], F[i][b])); j = own.setdefault(k, i)
            if j != i: nb.setdefault(i, []).append(j); nb.setdefault(j, []).append(i)
    seen = set(); out = []
    for i in I:
        if i in seen: continue
        C = [i]; seen.add(i)
        for q in C:
            for j in nb.get(q, []):
                if j not in seen: seen.add(j); C.append(j)
        out.append(np.array(C))
    return out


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
            if len(C) < least and out: L[C] = np.bincount(out).argmax(); moved += 1
            elif len(C) < 12 and not out: L[C] = -1                       # a loose crumb
        if not moved: break
    return L


def unwrap(X, F, L, work):
    """flattens the islands of the whole wolf in Blender; returns uv per corner"""
    me = bpy.data.meshes.new('u'); me.from_pydata(X.tolist(), [], F.tolist()); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or L[e.link_faces[0].index] != L[e.link_faces[1].index])
    bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.001); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.minimize_stretch(iterations=200); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); k = np.array([DENSITY.get(int(i) % 100, 1.) for i in L]); uv = uv * k[:, None, None]
    me.uv_layers.active.data.foreach_set('uv', uv.ravel().astype('f4')); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    # nothing inside the hull of an island: the big triangles of the far levels cut its corners
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=.0028, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active.data.foreach_get('uv', uv_ := np.empty(len(me.loops) * 2, 'f4')); bpy.data.objects.remove(o); return uv_.reshape(-1, 3, 2).astype('f8')


def mirror_sheet(Xh, Fh): return Xh * V(-1, 1, 1), Fh[:, ::-1]


def mesh(work):
    from wolf_mesh import Simplifier, clean
    from wolf_shape import head, EYE as EY, FOOT
    t0 = time.time(); skin = Skin(work); X, F, L, eye = half_mesh(work); print('half', len(F), np.bincount(L), round(time.time() - t0), flush=True)
    f, z = X[:, 1], X[:, 2]; imp = np.ones(len(X)); on = lambda *l: np.isin(np.arange(len(X)), F[np.isin(L, l)]); leg = on(FOREO, FOREI, HINDO, HINDI, FSOLE, HSOLE); face = on(HEAD, EARF, EARB); tail = on(TAIL)
    imp[leg] = 3.; imp[leg & (z < .075)] = 5.; imp[face & (f > .47)] = 6.; imp[on(EARF, EARB)] = 7.; imp[tail] = .9
    for c, r, k in ((head(*EY), .024, 60.), (head(.0, .275, -.045), .024, 30.), (head(.02, .25, -.075), .030, 14.)): imp = np.maximum(imp, k * np.exp(-((X - c) ** 2).sum(1) / r ** 2))
    far = np.full(len(X), .034); far[leg] = .022; far[face] = .017; far[tail] = .030
    target = LEVELS[''][0] // 2 - len(eye[1]); S = Simplifier(X, F, L, imp, length=2e-4, maxlen=far); T, keep, _ = S.run(target); L = L[keep]; X, T, u, L = clean(X, T, L); L = tidy(T, L, 4); X, T, u, L = clean(X, T[L >= 0], L[L >= 0]); print('full half', len(T), np.bincount(L), round(time.time() - t0), flush=True)
    N = unit(skin.normal(X, 1.6)); mid = X[:, 0] == 0; N[mid, 0] = 0; N = unit(N); nb = len(X)
    X, T, L, N = np.vstack([X, eye[0]]), np.vstack([T, eye[1] + nb]), np.r_[L, np.full(len(eye[1]), EYE)], np.vstack([N, eye[2]]); mX, mT = mirror_sheet(X, T)
    uv = unwrap(np.vstack([X, mX]), np.vstack([T, mT + len(X)]), np.r_[L, L + 100], work); uvL, uvR = uv[:len(T)], uv[len(T):][:, ::-1]; print('unwrapped', round(time.time() - t0), flush=True)
    T0, L0 = T, L; wedge = {}
    for i, t in enumerate(T):
        for k in range(3): wedge[int(t[k]), int(L[i])] = uvR[i, k]
    out = {}; cur = (T, L, uvL); full = {(int(v), int(l)): uvL[i, k] for i, (t, l) in enumerate(zip(T, L)) for k, v in enumerate(t)}
    for name, (tri, size) in LEVELS.items():
        if name:
            T, L, uvL = cur; on = lambda *a: np.isin(np.arange(len(X)), T[np.isin(L, a)]); w = np.ones(len(X)); w[on(FOREO, FOREI, HINDO, HINDI)] = 3; w[on(HEAD, EARF, EARB) & (X[:, 1] > .47)] = 5; w[on(EARF, EARB)] = 9; w[on(EYE)] = 3; w[on(TAIL)] = 1.5
            if name == '-far': T, L, G = far_wolf(X, N, T0, L0)
            else:
                if name == '-low': q = ~np.isin(L, [FSOLE, HSOLE, EYE]); T, L, uvL = T[q], L[q], uvL[q]         # what nobody sees from that distance
                S = Simplifier(X, T, L, w, uv=uvL, length=1e-5, free=name == '-low', sliver=.07 if name != '-low' else .03); few = 4 if name == '-low' else 0; T, keep, uvL = S.run(tri // 2 - few); L = L[keep]; G = T
            if name in ('-low', '-far'):                                                  # an eye of four triangles
                turn = eye[1][0][1] > eye[1][0][2]; ring = [nb + 49 + 4 * i for i in range(4)]; e4 = np.array([(nb, ring[i], ring[(i + 1) % 4])[::-1 if turn else 1] for i in range(4)]); T = np.vstack([T, e4]); G = np.vstack([G, e4]); L = np.r_[L, [EYE] * 4]
            if name == '-medium': cur = (T, L, uvL)
            uvL = np.array([[full[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        else: G = T
        uR = np.array([[wedge[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        # both halves together; the middle line is shared
        n = len(X); mp = np.arange(n) + n; mid = np.abs(X[:, 0]) < 1e-9; mp[mid] = np.nonzero(mid)[0]
        AX = np.vstack([X, X * V(-1, 1, 1)]); AN = np.vstack([N, N * V(-1, 1, 1)]); AT = np.vstack([T, mp[T][:, ::-1]]); AU = np.concatenate([uvL, uR[:, ::-1]]); AL = np.r_[L, L]; u, inv = np.unique(AT, return_inverse=True)
        out[name] = dict(X=AX[u] * V(1, -1, 1), N=AN[u] * V(1, -1, 1), T=inv.reshape(-1, 3)[:, ::-1], UV=AU[:, ::-1], L=AL); print(name or 'full', len(AT), len(u), round(time.time() - t0), flush=True)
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
            import wolf_out as out
            getattr(out, st)(work)
        print('== done', st, round(time.time() - t), flush=True)
