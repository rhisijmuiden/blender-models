"""Triangle tools for the horse and rider: clean cuts, a seam-safe simplifier, a texture rasteriser (numpy only)."""
import heapq, numpy as np


def cut(V, F, L, g, faces, snap=.18):
    """Cuts the chosen faces along g(V)=0. L = attributes per face, carried along. Returns V, F, L, sign per face."""
    F = F.copy(); g = g.copy(); touched = np.zeros(len(V), bool); touched[F[faces]] = True
    sel = np.zeros(len(F), bool); sel[faces] = True
    # vertices very near the line are put on it
    E = np.concatenate([F[sel][:, [0, 1]], F[sel][:, [1, 2]], F[sel][:, [2, 0]]]); a, b = E[:, 0], E[:, 1]; cr = g[a] * g[b] < 0; a, b = a[cr], b[cr]; t = g[a] / (g[a] - g[b])
    V = V.copy()
    for i, o, q in zip(np.r_[a, b], np.r_[b, a], np.r_[t, 1 - t]):
        if q < snap and g[i] != 0: V[i] = V[i] * (1 - q) + V[o] * q; g[i] = 0
    new = {}; VV = list(V); G = list(g); out, lab, sg = [], [], []

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in new:
            t = G[a] / (G[a] - G[b]); VV.append(VV[a] * (1 - t) + VV[b] * t); G.append(0.); new[k] = len(VV) - 1
        return new[k]
    keep = ~sel; out.append(F[keep]); lab.append(L[keep]); sg.append(np.zeros(keep.sum(), 'i4')); ex, el, es = [], [], []
    for fi in np.nonzero(sel)[0]:
        f = F[fi]; s = [0 if G[i] == 0 else (1 if G[i] > 0 else -1) for i in f]
        if not (1 in s and -1 in s): ex.append(f); es.append(1 if sum(s) >= 0 and 1 in s else -1); el.append(L[fi]); continue
        if 0 in s:
            k = s.index(0); a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; m = mid(b, c); ex += [(a, b, m), (a, m, c)]; es += [s[(k + 1) % 3], s[(k + 2) % 3]]; el += [L[fi]] * 2
        else:
            k = [i for i in range(3) if s[i] != s[(i + 1) % 3] and s[i] != s[(i + 2) % 3]][0]; a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; m, n = mid(a, b), mid(a, c)
            ex += [(a, m, n), (m, b, c), (m, c, n)]; es += [s[k], -s[k], -s[k]]; el += [L[fi]] * 3
    return np.array(VV), np.concatenate([out[0], np.array(ex, 'i4').reshape(-1, 3)]), np.concatenate([lab[0], np.array(el, 'i4').reshape(-1)]), np.concatenate([sg[0], np.array(es, 'i4')])


def clean(V, F, *fa):
    """drops empty triangles and unused vertices"""
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F = F[ok]; u, inv = np.unique(F, return_inverse=True)
    return (V[u], inv.reshape(-1, 3).astype('i4'), u) + tuple(a[ok] for a in fa)


class Simplifier:
    """Half-edge collapses on quadric error. The vertices that stay do not move, so UVs, normals, weights and
    colours stay exactly right. Seams (island borders, open borders) only collapse along themselves."""
    def __init__(s, V, F, island, weight=None, uv=None, length=0., maxlen=None, sliver=.07, free=False):
        s.V = [tuple(map(float, v)) for v in V]; s.F = [list(map(int, f)) for f in F]; s.isl = [int(i) for i in island]; s.W = np.ones(len(V)) if weight is None else weight
        s.uv = None if uv is None else [[tuple(map(float, q)) for q in f] for f in uv]                # per corner
        s.vf = [set() for _ in V]; s.len = length; s.alive = [True] * len(F); s.n = len(F); s.maxlen = maxlen; s.sliver = sliver; s.free = free
        for i, f in enumerate(s.F):
            for v in f: s.vf[v].add(i)
        P = np.asarray(V, 'f8'); T = np.asarray(F); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); A = np.linalg.norm(n, axis=1); nn = n / np.maximum(A, 1e-20)[:, None]
        q = np.concatenate([nn, -(nn * P[T[:, 0]]).sum(1)[:, None]], 1); K = q[:, :, None] * q[:, None, :] * (A * .5)[:, None, None]; Q = np.zeros((len(V), 4, 4)); [np.add.at(Q, T[:, i], K) for i in range(3)]
        cnt = {}
        for i, f in enumerate(s.F):
            for a, b in ((0, 1), (1, 2), (2, 0)): cnt.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append(i)
        s.seam = set()
        for e, fs in cnt.items():
            if len(fs) != 2 or s.isl[fs[0]] != s.isl[fs[1]] or (s.uv and not s._same(e, fs)):
                s.seam.add(e); a, b = P[e[0]], P[e[1]]; d = b - a; L = np.linalg.norm(d) + 1e-12            # seams keep their line
                m = nn[fs[0]]; c = np.cross(d / L, m); k = np.r_[c, -c @ a]; Q[e[0]] += np.outer(k, k) * L * L * .5; Q[e[1]] += np.outer(k, k) * L * L * .5
        s.Q = Q; s.sn = [0] * len(V); s.sv = [set() for _ in V]
        for a, b in s.seam: s.sv[a].add(b); s.sv[b].add(a)
        s.ver = [0] * len(V); s.heap = []
        for v in range(len(V)): s._push(v)

    def _same(s, e, fs):
        g = [{v: s.uv[i][k] for k, v in enumerate(s.F[i]) if v in e} for i in fs]
        return all(abs(g[0][v][0] - g[1][v][0]) + abs(g[0][v][1] - g[1][v][1]) < 1e-7 for v in e)

    def _nb(s, v): return {w for f in s.vf[v] for w in s.F[f]} - {v}

    def _push(s, u):
        """best neighbour for u to move onto"""
        s.ver[u] += 1; best = None; on = s.sv[u]
        if on and len(on) != 2: return                                   # corner of islands: stays
        for v in (on if on else s._nb(u)):
            p = np.array(s.V[v] + (1.,)); d2 = sum((a - b) ** 2 for a, b in zip(s.V[u], s.V[v])); c = float(p @ (s.Q[u] + s.Q[v] * .0) @ p) * s.W[u] + s.len * d2 * d2 * s.W[u]
            if s.maxlen is not None and d2 > s.maxlen[u] ** 2: continue
            if best is None or c < best[0]: best = (c, v)
        if best: heapq.heappush(s.heap, (best[0], u, best[1], s.ver[u]))

    def _ok(s, u, v):
        nu, nv = s._nb(u), s._nb(v); common = nu & nv; shared = s.vf[u] & s.vf[v]
        if len(common) != len(shared): return False                      # would pinch
        if s.sv[u]:
            a, b = tuple(s.sv[u]); o = b if a == v else a
            if o in s.sv[v] or o in nv: return False                     # would close a seam
        V = s.V; p = V[v]; far = None if s.maxlen is None else (1.25 * min(s.maxlen[u], s.maxlen[v])) ** 2
        if far is not None and any(_l2(p, V[w]) > far and _l2(p, V[w]) > _l2(V[u], V[w]) for w in nu - {v}): return False
        for f in s.vf[u] - shared:
            t = s.F[f]; q = [V[w] for w in t]; r = [p if w == u else V[w] for w in t]
            n0, n1 = _n(q), _n(r); a0 = _d(n0, n0) ** .5; a1 = _d(n1, n1) ** .5
            if a1 < 1e-9 or _d(n0, n1) < (-.2 if s.free else .25) * a0 * a1: return False
            e = max(_l2(r[0], r[1]), _l2(r[1], r[2]), _l2(r[2], r[0]))
            if a1 / e < s.sliver and a1 / e < a0 / max(_l2(q[0], q[1]), _l2(q[1], q[2]), _l2(q[2], q[0])): return False       # no slivers
            if s.uv:
                x = s._wedge(u, v, f, shared)
                if x is None: return False
                m = [x if w == u else s.uv[f][k] for k, w in enumerate(t)]; z = s.uv[f]; c = lambda m: (m[1][0] - m[0][0]) * (m[2][1] - m[0][1]) - (m[2][0] - m[0][0]) * (m[1][1] - m[0][1])
                if not s.free and (c(m) * c(z) <= 0 or abs(c(m)) < 1e-9): return False
        return True

    def _wedge(s, u, v, f, shared):
        for g in shared:
            if s.isl[g] == s.isl[f]: return s.uv[g][s.F[g].index(v)]
        return None

    def run(s, target):
        while s.n > target and s.heap:
            c, u, v, k = heapq.heappop(s.heap)
            if k != s.ver[u] or not s.vf[u]: continue
            if not s._ok(u, v):
                # try the other neighbours in order of cost
                o = [(float(np.array(s.V[w] + (1.,)) @ s.Q[u] @ np.array(s.V[w] + (1.,))) * s.W[u] + s.len * sum((a - b) ** 2 for a, b in zip(s.V[u], s.V[w])) ** 2 * s.W[u], w) for w in (s.sv[u] or s._nb(u)) if w != v]
                o = [(a, w) for a, w in sorted(o) if s._ok(u, w)]
                if not o: s.ver[u] += 1; continue
                if o[0][0] > c * 1.5 + 1e-14: s.ver[u] += 1; heapq.heappush(s.heap, (o[0][0], u, o[0][1], s.ver[u])); continue
                v = o[0][1]
            shared = s.vf[u] & s.vf[v]; near = s._nb(u) | {v}
            if s.uv:
                w = {f: s._wedge(u, v, f, shared) for f in s.vf[u] - shared}
                for f, x in w.items(): s.uv[f][s.F[f].index(u)] = x
            for f in shared:
                for q in s.F[f]: s.vf[q].discard(f)
                s.alive[f] = False; s.n -= 1
            for f in s.vf[u]: s.F[f][s.F[f].index(u)] = v; s.vf[v].add(f)
            s.vf[u] = set(); s.Q[v] += s.Q[u]; s.W[v] = max(s.W[v], s.W[u])
            if s.sv[u]:
                o = (s.sv[u] - {v}).pop(); s.sv[o].discard(u); s.sv[v].discard(u); s.sv[o].add(v); s.sv[v].add(o); s.sv[u] = set()
            for q in near: s._push(q)
        i = [k for k, a in enumerate(s.alive) if a]
        return np.array([s.F[k] for k in i], 'i4'), np.array(i), (np.array([s.uv[k] for k in i], 'f8') if s.uv else None)


def _n(q):
    a, b, c = q; x, y, z = b[0] - a[0], b[1] - a[1], b[2] - a[2]; p, r, t = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return (y * t - z * r, z * p - x * t, x * r - y * p)
def _d(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _l2(a, b): return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def raster(uv, size, pad=0):
    """uv: triangles x 3 x 2 -> face index (-1 = empty) and barycentric weights per texel; row 0 is v = 0"""
    idx = np.full((size, size), -1, 'i4'); W = np.zeros((size, size, 3), 'f4'); P = uv * size - .5
    for i, t in enumerate(P):
        lo = np.maximum(np.floor(t.min(0) - pad), 0).astype(int); hi = np.minimum(np.ceil(t.max(0) + pad), size - 1).astype(int)
        if (hi < lo).any(): continue
        x = np.arange(lo[0], hi[0] + 1)[None, :]; y = np.arange(lo[1], hi[1] + 1)[:, None]; a, b, c = t; A = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(A) < 1e-9: continue
        w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / A; w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / A; w0 = 1 - w1 - w2; m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        s = (slice(lo[1], hi[1] + 1), slice(lo[0], hi[0] + 1)); idx[s][m] = i; w = W[s]; w[m] = np.stack([w0[m], w1[m], w2[m]], -1)
    return idx, W


def dilate_index(mask, steps):
    """for empty texels near an island: the (row, column) of a filled neighbour"""
    h, w = mask.shape; R, C = np.meshgrid(np.arange(h, dtype='i4'), np.arange(w, dtype='i4'), indexing='ij'); have = mask.copy()
    for k in range(steps):
        e = ~have; grew = np.zeros_like(have)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            src = np.zeros_like(have); ys, yd = (slice(max(-dy, 0), h - max(dy, 0)), slice(max(dy, 0), h - max(-dy, 0))); xs, xd = (slice(max(-dx, 0), w - max(dx, 0)), slice(max(dx, 0), w - max(-dx, 0)))
            src[yd, xd] = have[ys, xs]; m = src & e & ~grew; y, x = np.nonzero(m); R[y, x], C[y, x] = R[y - dy, x - dx], C[y - dy, x - dx]; grew |= m
        have |= grew
    return R, C, have
