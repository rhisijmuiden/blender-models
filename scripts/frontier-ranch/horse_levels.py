"""The simpler meshes. The middle one is a simplified copy; for the two far ones horse, rider and harness melt into one closed
shape, and every triangle looks up its place on the picture on the full mesh, so that all levels share one layout."""
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import horse as main
from horse_field import V, polygons, smooth
from horse_tris import Simplifier, clean

SKIP_MEDIUM = ('ring', 'bit', 'spur', 'throat', 'roll', 'reinback', 'lineback')
MELT = ('body', 'saddle', 'shirt', 'legs', 'boots', 'gloves', 'face', 'bedroll')                     # solid fields
BLOB = dict(felt=.0095, hair=.011, chaps=.0095, collar=.012, wood=.011, stirrup=.0095, bandana=.008, vest=.006, blanket=.005)      # thin things: points with this radius


LOOSE = ('trace', 'ring', 'bellyband', 'spine', 'hip', 'breeching', 'cheek', 'brow', 'throat', 'nose', 'bitring', 'line', 'lineback')         # harness straps, too thin for the far levels


def parts(M):
    """name of the part of every triangle"""
    return np.array([n.split('|')[0].rstrip('0123456789') for n in M['names']])[M['L']]


def without(M, names):
    k = ~np.isin(parts(M), names); return M | {q: M[q][k] for q in ('F', 'L', 'UV', 'K', 'M')}, np.nonzero(k)[0]


def load(work, level=''):
    q = np.load(f'{work}/mesh{level}.npz', allow_pickle=True); return {k: (list(q[k]) if k in ('names', 'mats', 'rules', 'fields') else q[k]) for k in q.files}


def medium(M, target):
    names = [n.split('|')[0].rstrip('0123456789') for n in M['names']]; isl = [n.split('|')[1].split('.')[0].rstrip("~'") for n in M['names']]; drop = np.array([a in SKIP_MEDIUM or b in SKIP_MEDIUM or b in ('fores', 'hinds') for a, b in zip(names, isl)]); k = ~drop[M['L']]; F, L, UV, K, Mt = (M[q][k] for q in ('F', 'L', 'UV', 'K', 'M')); X = M['X']; w = np.ones(len(X)); pn = np.array(names)[L]; mk = lambda *n: np.isin(np.arange(len(X)), F[np.isin(pn, n)]); hor = mk('horse'); leg = hor & (X[:, 2] < .75); hd = hor & (X[:, 1] > .93)
    w[leg] = 5; w[leg & (X[:, 2] < .2)] = 3; w[hd] = 6; w[mk('eye')] = 4; w[mk('face')] = 7; w[mk('hat')] = 4; w[mk('rope')] = .5; w[mk('gloves')] = 2.5; w[mk('boots', 'stirrup')] = 2; w[mk('rein', 'line')] = 8; w[mk('tail')] = 1.5
    S = Simplifier(X, F, L, w, uv=UV, length=1e-5, sliver=.05); T, keep, uv = S.run(target); return dict(X=X, F=T, L=L[keep], UV=uv, K=K[keep], M=Mt[keep])


def melt(work, M, h=.009, far=False):
    """one closed shape round everything"""
    lo, hi = V(-.52, -1.06, -.027), V(.52, 1.50, 2.52 if 'rider_head' in M['rules'] else 1.95); n = np.ceil((hi - lo) / h).astype(int) + 1; D = np.full(n, .05, 'f4'); ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; import os
    for name in MELT:
        if not os.path.exists(f'{work}/field_{name}.npz'): continue
        g = main.load_field(work, name); sl = []
        for i in range(3): a, b = g.lo[i], g.top[i]; a = -b if i == 0 else a; sl.append(slice(*np.searchsorted(ax[i], [a + 1e-6, b - 1e-6])))
        P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1); q = P.reshape(-1, 3); q = q if g.mirror else q * np.where(q[:, :1] < 0, V(-1, 1, 1), 1.); ok = np.all((q * (V(0, 1, 1) if g.mirror else 1) >= g.lo) | np.array([g.mirror, False, False]), 1); d = np.full(len(q), .05, 'f4')
        for a in range(0, len(q), 2000000): k = np.nonzero(ok[a:a + 2000000])[0] + a; d[k] = g.at(q[k])
        D[tuple(sl)] = np.minimum(D[tuple(sl)], d.reshape(P.shape[:3]))
    mats = np.array(M['mats'])[M['M']]
    for m, r in BLOB.items():
        if far and m in ('stirrup', 'chaps'): continue
        T = M['X'][M['F'][mats == m]]
        if not len(T): continue
        pts = []; ln = np.linalg.norm(T - np.roll(T, 1, 1), axis=2).max(1)
        for k in range(1, 40):
            s = (ln > (k - 1) * h * .9) & (ln <= k * h * .9)
            if s.any(): i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij'); o = i + j <= k; b = np.stack([i[o], j[o], k - i[o] - j[o]], 1) / k; pts.append(np.einsum('kb,tbc->tkc', b, T[s]).reshape(-1, 3))
        P = np.concatenate(pts); c = np.round((P - lo) / h).astype(int); R = int(np.ceil(r / h)) + 1
        for dx in range(-R, R + 1):
            for dy in range(-R, R + 1):
                for dz in range(-R, R + 1): q = c + (dx, dy, dz); ok = np.all((q >= 0) & (q < n), 1); d = (np.linalg.norm(lo + q[ok] * h - P[ok], axis=1) - r).astype('f4'); np.minimum.at(D, tuple(q[ok].T), d)
    D = fill(D, h, .030 if far else .014); X, F = polygons(D, lo, h, False)
    # only the outside
    root = np.arange(len(X))
    while True:
        r = root.copy(); m = np.minimum.reduce([root[F[:, 0]], root[F[:, 1]], root[F[:, 2]]]); [np.minimum.at(r, F[:, i], m) for i in range(3)]; r = r[r]
        if (r == root).all(): break
        root = r
    big = np.bincount(root[F[:, 0]]).argmax(); X, F, u = clean(X, F[root[F[:, 0]] == big]); me = bpy.data.meshes.new('m'); me.from_pydata(X.tolist(), [], F.tolist()); o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = (8000 if far else 14000) / len(F); m.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); X = np.array([v.co for v in e.vertices], 'f8'); F = np.array([t.vertices for t in e.loop_triangles], 'i4'); bpy.data.objects.remove(o); return X, F


def flood(air):
    """the part of the air that is connected to the outside"""
    out = np.zeros_like(air); out[:, :, -1] = air[:, :, -1]; n = 0
    while out.sum() != n:
        n = out.sum()
        for ax in range(3):
            A, O = np.moveaxis(air, ax, 0), np.moveaxis(out, ax, 0)
            for i in range(1, len(A)): O[i] |= O[i - 1] & A[i]
            for i in range(len(A) - 2, -1, -1): O[i] |= O[i + 1] & A[i]
    return out


def fill(D, h, r=.014):
    """closes hollows and narrow gaps, so that no triangles are spent on what nobody sees"""
    out = flood(D > r); air = D > 0
    for _ in range(int(np.ceil(r / h)) + 1):
        o = out.copy()
        for ax in range(3): a, b = np.moveaxis(o, ax, 0), np.moveaxis(out, ax, 0); a[1:] |= b[:-1]; a[:-1] |= b[1:]
        out = o & air
    return np.where(air & ~out, np.float32(-h * .4), D)


def lookup(M, X, F):
    """for every corner its place on the picture, for every point the spot on the full mesh it stands for"""
    A = M['X']; T = M['F']; whole = BVHTree.FromPolygons(A.tolist(), T.tolist()); N = np.cross(A[T[:, 1]] - A[T[:, 0]], A[T[:, 2]] - A[T[:, 0]]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); trees = {}
    def tree(l):
        if l not in trees: k = np.nonzero(M['L'] == l)[0]; trees[l] = (BVHTree.FromPolygons(A.tolist(), T[k].tolist()), k)
        return trees[l]
    def bary(p, t): a, b, c = A[T[t]]; v0, v1, v2 = b - a, c - a, p - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; q = d00 * d11 - d01 * d01; q = q if abs(q) > 1e-18 else 1e-18; v = (d11 * d20 - d01 * d21) / q; w = (d00 * d21 - d01 * d20) / q; B = np.clip([1 - v - w, v, w], 0, 1); return B / B.sum()
    def spot(l, p):
        t, k = tree(l); c, n, i, d = t.find_nearest(p.tolist()); i = k[i]; b = bary(np.array(c), i); return b @ M['UV'][i], d, N[i]
    fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); UV = np.zeros((len(F), 3, 2)); L = np.zeros(len(F), 'i4'); B6 = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3, 1 / 3, 1 / 3], [.67, .165, .165], [.165, .67, .165], [.165, .165, .67]])
    for i, f in enumerate(F):
        P = B6 @ X[f]; near = []
        for p in P[3:]:
            for q in (p, p + fn[i] * .02):
                t = whole.find_nearest(q.tolist())[2]
                if N[t] @ fn[i] > -.2: near.append(M['L'][t])
        best = None; n = {l: near.count(l) for l in set(near)} or {M['L'][whole.find_nearest(P[6].tolist())[2]]: 1}
        for l, c in sorted(n.items(), key=lambda a: -a[1])[:4]:
            s = [spot(l, p) for p in P]; u = np.array([q[0] for q in s]); away = np.mean([q[1] for q in s]); bent = np.abs(B6[3:] @ u[:3] - u[3:]).max(); cost = away * 6 + bent * 4 - .25 * c / len(near or [1]) + .2 * (np.mean([q[2] @ fn[i] for q in s]) < 0)
            if bent > .035: u = u.copy(); u[:3] = u[6] + np.array([[0, 0], [.003, 0], [0, .003]])             # wraps round a seam: one flat patch
            if best is None or cost < best[0]: best = (cost, l, u[:3])
        L[i] = best[1]; UV[i] = best[2]
    tri = np.zeros(len(X), 'i4'); ba = np.zeros((len(X), 3))
    for i, p in enumerate(X): c, n, t, d = whole.find_nearest(p.tolist()); tri[i] = t; ba[i] = bary(np.array(c), t)
    return UV, L, tri, ba


def levels(work, kind):
    M = load(work); skip = {k: M[k] for k in ('names', 'mats', 'rules', 'fields')}; m = medium(M, main.LEVELS['-medium'][0]); u, inv = np.unique(m['F'], return_inverse=True); ref = {int(v): (i, k) for i, f in enumerate(M['F']) for k, v in enumerate(f)}; tri = np.array([ref[int(v)][0] for v in u]); ba = np.eye(3)[[ref[int(v)][1] for v in u]]
    np.savez(f'{work}/mesh-medium.npz', X=M['X'][u], N=M['N'][u], F=inv.reshape(-1, 3), L=m['L'], UV=m['UV'], M=m['M'], tri=tri, ba=ba, **skip); main.log('medium', len(m['F']))
    X0, F0 = melt(work, M); main.log('melted', len(F0)); S = None
    for name in ('-low', '-far'):
        if 'rider_head' not in M['rules']: G, real = without(M, LOOSE + (('blinker', 'backpad', 'knob', 'hames') if name == '-far' else ('backpad',)))
        else: G, real = M, np.arange(len(M['F']))
        if name == '-far' or G is not M: X0, F0 = melt(work, G, far=name == '-far')
        X, F = X0, F0; z, f, x = X[:, 2], X[:, 1], np.abs(X[:, 0]); w = np.ones(len(X)); leg = (z < .80) & (x > .03) & (np.abs(x - .125) < .10); w[leg] = 7. if name == '-low' else 14.; w[(f > .95) & (z < 1.95)] = 3.5; w[z > 2.05] = 5.; w[z > 2.28] = 7. if name == '-low' else 45.; w[(z > 1.66) & (z < 1.84) & (f > .15) & (x < .3)] = 2.5; w[(f < -.90)] = 2.; near = KDTree(len(E := M['X'][np.unique(M['F'][np.isin(M['L'], [i for i, n in enumerate(M['names']) if 'ear' in n.split('|')[1] and n.startswith('horse')])])])); [near.insert(p, i) for i, p in enumerate(E)]; near.balance(); w[np.array([near.find(p)[2] for p in X]) < (.012 if name == '-low' else .024)] = 22. if name == '-low' else 130.
        S = Simplifier(X, F, np.zeros(len(F), 'i4'), w, length=2e-5, sliver=.04, free=name == '-far'); T, keep, _ = S.run(main.LEVELS[name][0]); X, T, u = clean(X, T); UV, L, tri, ba = lookup(G, X, T); tri = real[tri]; N = (M['N'][M['F'][tri]] * ba[:, :, None]).sum(1); own = main.normals(X, T); bad = (N * own).sum(1) < .2; N = main.unit(N * .6 + own * .4); N[bad] = own[bad]
        np.savez(f'{work}/mesh{name}.npz', X=X, N=N, F=T, L=L, UV=UV, M=np.zeros(len(T), 'i4') + M['mats'].index('hide'), tri=tri, ba=ba, **skip); main.log(name, len(T))
