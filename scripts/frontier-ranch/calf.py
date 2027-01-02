"""Longhorn calf for Longhorn Legacy: shape, mesh levels, skeleton, animations, textures, .glb files.

    blender --background --python scripts/frontier-ranch/calf.py -- WORKFOLDER [stage ...]

Stages, in order: field mesh rig paint export pictures (none given = all). Each stage keeps its result in
WORKFOLDER, so a later stage can be run again on its own. WORKFOLDER must be an absolute path.
Made with the method and the tools of longhorn.py; the measurements are those of the calf.
"""
import os, sys, time
import numpy as np, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calf_shape as shape
from longhorn_shape import V, smooth
from longhorn import Grid, Skin, unit, tidy, unwrap, mirror_sheet

STEP, HEAD_STEP = .0014, .0008
HEAD_BOX = ((-.0080, .350, .615), (.218, .655, .945))
LEVELS = {'': (14000, 2048), '-medium': (3200, 1024), '-low': (900, 512), '-far': (400, 256)}        # triangles, texture size
TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FCLEFT, HCLEFT, FSOLE, HSOLE, HORN, EYE, LASH = range(16)        # the numbers of the cow; a calf has no horn


def fields(work):
    for name, kw in (('body', dict(step=STEP)), ('head', dict(lo=HEAD_BOX[0], hi=HEAD_BOX[1], step=HEAD_STEP))):
        t = time.time(); s = shape.build(**kw); np.save(f'{work}/field_{name}.npy', s.D); np.savez(f'{work}/field_{name}.npz', lo=s.lo, h=s.h); print('field', name, s.D.shape, round(time.time() - t))


def half_mesh(work):
    """right half (x >= 0) of the calf as triangles with an island number per triangle"""
    import openvdb
    from longhorn_mesh import cut, clean
    G = Grid(work, 'body'); D = np.array(G.D); n0 = int(round(-G.lo[0] / G.h)); g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.concatenate([D[n0 + 1:][::-1], D[n0:]], 0))); P, T, Q = g.convertToPolygons(0., 0.)
    P = np.asarray(P, 'f8') * G.h; P[:, 0] -= (D.shape[0] - n0 - 1) * G.h; P[:, 1] += G.lo[1]; P[:, 2] += G.lo[2]
    me = bpy.data.meshes.new('high'); me.from_pydata(P.tolist(), [], np.asarray(Q).tolist()); o = bpy.data.objects.new('high', me); bpy.context.scene.collection.objects.link(o); print('high', len(P))
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 260000 / (2 * len(Q)); m.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); N = len(e.vertices); X = np.empty(N * 3, 'f4'); e.vertices.foreach_get('co', X); X = X.reshape(-1, 3).astype('f8'); e.calc_loop_triangles(); F = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3)
    bpy.data.objects.remove(o)
    n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); c = X[F].mean(1); up = (n[:, 2] * (c[:, 2] > .80)).sum()
    if up < 0: F = F[:, ::-1]
    L = np.zeros(len(F), 'i4'); every = lambda: np.arange(len(F))
    X, F, L, s = cut(X, F, L, X[:, 0].copy(), every()); k = s > 0; X, F, u, L = clean(X, F[k], L[k]); X[np.abs(X[:, 0]) < 1e-5, 0] = 0
    cen = lambda: X[F].mean(1)

    def split(gf, box, a, b=None):
        """cuts the faces for which box(centre) holds; positive side gets island a, the other side b"""
        nonlocal X, F, L
        sel = np.nonzero(box(cen()))[0]; X, F, L, s = cut(X, F, L, gf(X), sel); L = np.where(s > 0, a, L) if b is None else np.where(s > 0, a, np.where(s < 0, b, L)); X, F, u, L = clean(X, F, L)
    line = lambda T, z: np.interp(z, [p[2] for p in T[::-1]], [p[0] for p in T[::-1]])
    split(lambda P: P[:, 1] - .392, lambda c: c[:, 1] > .35, HEAD)
    from calf_shape import ear_frame, head
    u, v, w = ear_frame(); E = head(*shape.EAR['base']); EL = shape.EAR['length']
    split(lambda P: (P - E) @ u - .030, lambda c: (L == HEAD) & ((c - E) @ u > .016) & (c[:, 0] > .055) & ((c - E) @ w < .035), EARB)

    def mid(P):
        q = P - E - u * EL * .5; a, c, e = q @ u, q @ v, q @ w; tc = np.clip(a / EL + .5, 0, 1); return e - shape.ear_curve(c, tc)
    split(mid, lambda c: L == EARB, EARF, EARB)
    split(lambda P: .350 - P[:, 2], lambda c: (c[:, 1] > .10) & (c[:, 1] < .35) & (c[:, 0] > .02) & (c[:, 2] < .385) & (L == TORSO), FOREO)
    split(lambda P: .392 - P[:, 2], lambda c: (c[:, 1] < -.13) & (c[:, 1] > -.376) & (c[:, 0] > .02) & (c[:, 2] < .43) & (L == TORSO), HINDO)
    # tail: what hangs free behind the cow
    split(lambda P: .638 - P[:, 2], lambda c: (c[:, 1] < -.384) & (c[:, 0] < .025) & (c[:, 2] > .60) & (c[:, 2] < .67) & (L == TORSO), TAIL)
    L[(L == TORSO) & (cen()[:, 1] < -.384) & (cen()[:, 2] < .638) & (cen()[:, 0] < .025)] = TAIL
    for T, O, I, K, S, name in ((shape.FORE, FOREO, FOREI, FCLEFT, FSOLE, 'fore'), (shape.HIND, HINDO, HINDI, HCLEFT, HSOLE, 'hind')):
        x0 = shape.FOOT[name][0]; split(lambda P: P[:, 0] - line(T, P[:, 2]), lambda c: L == O, O, I)
        split(lambda P: .0020 - P[:, 2], lambda c: (L == O) | (L == I), S)
        for lab, sx in ((O, 1), (I, -1)):
            split(lambda P: np.minimum(-sx * (P[:, 0] - x0 - sx * shape.HOOF * (.0262 + .0035 * np.clip((.047 - P[:, 2]) / .047, 0, 1))), .035 - P[:, 2]), lambda c: (L == lab) & (c[:, 2] < .048), K)
    L = tidy(F, L, 40); X, F, u, L = clean(X, F[L >= 0], L[L >= 0])
    # eye: the part of the ball that can be seen
    c = head(*shape.EYE); ax = unit(V(1, .10, .05)); s1 = unit(np.cross(ax, V(0, 0, 1))); s2 = np.cross(ax, s1); EV, EF = [c + ax * shape.EYE_R], []; er, es = 7, 18
    for i in range(1, er + 1):
        for j in range(es): ph = i / er * 1.22; an = 2 * np.pi * j / es; EV.append(c + shape.EYE_R * (ax * np.cos(ph) + np.sin(ph) * (s1 * np.cos(an) + s2 * np.sin(an))))
    EF = [(0, 1 + j, 1 + (j + 1) % es) for j in range(es)]
    for i in range(er - 1):
        for j in range(es): a, b = 1 + i * es + j, 1 + i * es + (j + 1) % es; EF += [(a, a + es, b), (b, a + es, b + es)]
    EV = np.array(EV); EF = np.array(EF); q = EV[EF[0]]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ ax < 0: EF = EF[:, ::-1]
    return X, F, L, (EV, EF, unit(EV - c))


def far_calf(X, N, T, L):
    """half a calf for the distance: rings through points of the full mesh. Returns triangles, island per triangle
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
    body = on(TORSO); body = body[(X[body, 2] > .40)]; rings = []
    for f, z, tilt in ((-.372, .660, 0), (-.338, .645, 0), (-.27, .632, 0), (-.18, .628, 0), (-.11, .615, 0), (-.03, .600, 0), (.06, .595, 0), (.135, .595, 0), (.200, .605, .25), (.258, .630, .45), (.318, .705, .7)):
        ax = unit(V(0, 1, tilt)); up = unit(np.cross(V(1, 0, 0), ax)); c = V(0, f, z); rings.append([pick(c, d, body, ax, .020) for d in FAN(up)])
    hd = on(HEAD); from calf_shape import head, HA, HN
    for h, d in ((.0, .004), (.068, -.026), (.125, -.028), (.200, -.022)):
        ax = unit(HA); up = unit(HN); c = head(0, h, d); rings.append([pick(c, q, hd, ax, .014) for q in FAN(up)])
    k = len(rings) - 4; rings[k] = rings[k][:3] + rings[k + 1][3:]                                  # the throat starts at the jaw
    for a, b in zip(rings[:-1], rings[1:]): strip(a, b)
    for r in (rings[0], rings[-1]): add([(r[0], r[i], r[i + 1]) for i in range(1, 5)])
    ears = on(EARB); u = shape.ear_frame()[0]; q = X[ears] @ u; tip = ears[q.argmax()]; root = ears[q < q.min() + .02]; a, b = root[X[root, 2].argmax()], root[X[root, 2].argmin()]; w = ears[np.abs(q - (q.min() + .055)) < .012]; m, n = w[X[w, 2].argmax()], w[X[w, 2].argmin()]; blade = [(a, b, m), (b, n, m), (m, n, tip)]
    for O, I, line, high in ((FOREO, FOREI, shape.FORE, ((.47, .085), (.36, .060), (.258, .065), (.085, .065), (.004, .075))), (HINDO, HINDI, shape.HIND, ((.60, .150), (.43, .085), (.305, .065), (.085, .065), (.004, .075)))):
        leg = on(O, I, TORSO); leg = leg[(X[leg, 1] > 0) == (O == FOREO)]; old = None
        for z, far in high:
            z_ = np.array([p[2] for p in line[::-1]]); c = V(np.interp(z, z_, [p[0] for p in line[::-1]]), np.interp(z, z_, [p[1] for p in line[::-1]]), z); near = leg[(np.linalg.norm(X[leg] - c, axis=1) < far)]; new = [pick(c, d, near, V(0, 0, 1), .012 if z < .4 else .018) for d in ((.15, 1, 0), (.8, -.7, 0), (-.8, -.7, 0))]
            if old: strip(old + old[:1], new + new[:1])
            old = new
    tl = on(TAIL); lo = X[tl, 2].min(); q = body[mid[body] & (X[body, 2] > .69)]; old = [int(q[X[q, 1].argmin()])] * 3
    for z in (.63, lo + .14, lo + .07):
        s = tl[np.abs(X[tl, 2] - z) < .018]; c = X[s].mean(0) * V(0, 1, 1); new = [pick(c, d, s, V(0, 0, 1), .018) for d in ((0, 1, 0), (1, 0, 0), (0, -1, 0))]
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


def lashes():
    """a row of thin curved hairs on the upper lid; two triangles each"""
    from calf_shape import head, HA, HN, EYE_R, EYE
    c = head(*EYE); k = shape.EK; Vv, Ff = [], []
    for sg, N, ln in ((1, 20, .0105),):
        for q in np.linspace(-.0185, .0195, N):
            z = sg * (np.sqrt(max(shape.LID[0] ** 2 - q * q, 0)) - shape.LID[1] + .0012) - q * .08; x = np.sqrt(max((EYE_R + .0035 * k) ** 2 - (q * q + z * z) * k * k, 0)); q0 = q; q, z = q * k, z * k; p = c + V(1, 0, 0) * x + HA * q + HN * z
            d = unit(V(1, 0, 0) * .75 + HN * sg * .55 + HA * q * 29); e = unit(V(1, 0, 0) * .35 + HN * sg * .95 + HA * q * 39); sd = unit(np.cross(d, HN)) * .00034; l = ln * (1 - .35 * abs(q0 / .02) ** 2); b = len(Vv)
            Vv += [p - sd - d * .002, p + sd - d * .002, p + d * l * .55, p + d * l * .55 + e * l * .5]; Ff += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return np.array(Vv), np.array(Ff)


def two_sided(d):
    """a triangle that lies back to back with another (the ears of the far model) gets points of its own, facing the other way"""
    seen = set(); d['T'] = d['T'].copy(); X, N = list(d['X']), list(d['N'])
    for i, t in enumerate(d['T']):
        t = t.copy(); k = tuple(sorted(map(int, t)))
        if k in seen:
            n = np.cross(d['X'][t[1]] - d['X'][t[0]], d['X'][t[2]] - d['X'][t[0]]); n = n / np.linalg.norm(n); d['T'][i] = range(len(X), len(X) + 3); X += [d['X'][v] for v in t]; N += [n] * 3
        seen.add(k)
    d['X'], d['N'] = np.array(X), np.array(N)


def mesh(work):
    from longhorn_mesh import Simplifier, clean
    t0 = time.time(); skin = Skin(work); X, F, L, eye = half_mesh(work); print('half', len(F), round(time.time() - t0))
    f, z = X[:, 1], X[:, 2]; imp = np.ones(len(X)); leg = (z < .40) & (X[:, 0] > .022) & (f < .35) & (f > -.376)
    face = np.zeros(len(X), bool); face[F[np.isin(L, [HEAD, EARF, EARB])]] = True; tail = np.zeros(len(X), bool); tail[F[L == TAIL]] = True
    imp[leg] = 3.; imp[leg & (z < .098)] = 9.; imp[face] = 7.; imp[tail] = 1.2
    from calf_shape import head, EYE as EY
    for c, r, k in ((head(*EY), .032, 40.), (head(.024, .214, .0), .026, 22.), (head(.018, .190, -.054), .032, 16.)): imp = np.maximum(imp, k * np.exp(-((X - c) ** 2).sum(1) / r ** 2))
    far = np.full(len(X), .042); far[leg] = .025; far[face] = .022; far[(f > .22) & ~face] = .028; far[tail] = .032
    extra = 2 * (len(eye[1]) + len(lashes()[1])); target = (LEVELS[''][0] - extra) // 2
    S = Simplifier(X, F, L, imp, length=2e-4, maxlen=far); T, keep, _ = S.run(target); L = L[keep]; X, T, u, L = clean(X, T, L); L = tidy(T, L, 4); X, T, u, L = clean(X, T[L >= 0], L[L >= 0]); print('full half', len(T), round(time.time() - t0))
    N = unit(skin.normal(X, 1.6)); mid = X[:, 0] == 0; N[mid, 0] = 0; N = unit(N)
    LV, LF = lashes(); parts = [(X, T, L, N), (eye[0], eye[1], np.full(len(eye[1]), EYE), eye[2]), (LV, LF, np.full(len(LF), LASH), unit(LV - head(*EY)))]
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
            on = lambda *a: np.isin(np.arange(len(X)), T[np.isin(L, a)]); ey, fc, lg, tl = on(EYE), on(HEAD, EARF, EARB), on(FOREO, FOREI, HINDO, HINDI, FCLEFT, HCLEFT), on(TAIL); k = {'-medium': (3, 4, 8, 0, 2.5), '-low': (3, 4, 8, 0, 2.5)}.get(name); w = np.ones(len(X))
            if name == '-far':
                T, L, G = far_calf(X, N, T0, L0)
            else:
                w[lg] = k[0]; w[fc] = k[1]; w[fc & (X[:, 2] < .745)] = k[2]; w[ey] = 3.; w[tl] = k[4]
                if name == '-low': q = ~np.isin(L, [FSOLE, HSOLE]); T, L, uvL = T[q], L[q], uvL[q]         # what nobody sees from that distance
                S = Simplifier(X, T, L, w, uv=uvL, length=1e-5); T, keep, uvL = S.run(tri // 2); L = L[keep]; G = T
            cur = (T, L, uvL); uvL = np.array([[full[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        else: G = T
        uR = np.array([[wedge[int(v), int(l)] for v in t] for t, l in zip(G, L)])
        # both halves together; the middle line is shared
        n = len(X); mp = np.arange(n) + n; mid = np.abs(X[:, 0]) < 1e-9; mp[mid] = np.nonzero(mid)[0]
        AX = np.vstack([X, X * V(-1, 1, 1)]); AN = np.vstack([N, N * V(-1, 1, 1)]); AT = np.vstack([T, mp[T][:, ::-1]]); AU = np.concatenate([uvL, uR[:, ::-1]]); AL = np.r_[L, L]; u, inv = np.unique(AT, return_inverse=True)
        out[name] = dict(X=AX[u] * V(1, -1, 1), N=AN[u] * V(1, -1, 1), T=inv.reshape(-1, 3)[:, ::-1], UV=AU[:, ::-1], L=AL, side=np.r_[np.zeros(len(L)), np.ones(len(L))]); two_sided(out[name]); print(name or 'full', len(AT), len(out[name]['X']), round(time.time() - t0))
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
            import calf_out as out
            getattr(out, st)(work)
        print('== done', st, round(time.time() - t), flush=True)
