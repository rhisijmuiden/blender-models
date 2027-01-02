"""Building kit of the frontier ranch: boards, poles, shingles, stone, canvas, barrels, windows. Everything is put together
from real pieces and mapped on the one sheet of timber_sheet.py.  Blender axes: metres, Z up, front -Y.
Kit(low=True) gives the light version out of the same recipe: one face per board, whole courses of shingles."""
import math, random
import numpy as np
from timber_sheet import rows, PATCH, W
R_ = rows(); PX = 1024.
def V(*a): return np.array(a[0] if len(a) == 1 else a, 'f8')
def unit(a): a = V(a); return a / (np.linalg.norm(a) + 1e-12)
Z = V(0, 0, 1)


def turn(axis, a):
    """4 x 4 rotation, angle in degrees"""
    x, y, z = unit({'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis); a = math.radians(a); c, s = math.cos(a), math.sin(a); C = 1 - c; M = np.eye(4)
    M[:3, :3] = [[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]; return M
def move(*p): M = np.eye(4); M[:3, 3] = V(*p); return M


def lump(P, seed=0., f=1.):
    """cheap smooth noise, about -1..1"""
    P = np.asarray(P) * f; x, y, z = P[..., 0], P[..., 1], P[..., 2]; s = seed * 7.13
    return (np.sin(1.7 * x + 2.3 * y + s) * np.cos(1.9 * z - 1.1 * x + 1.3 * s) + .6 * np.sin(3.1 * y - 2.7 * z + 2 * s + 1.5 * np.sin(2.2 * x)) + .4 * np.sin(5.3 * x + 4.1 * z - 4.7 * y + 3 * s)) / 1.5


def cube_faces(n=3):
    """surface of a cube: 6 faces of n x n points"""
    out = []; g = np.linspace(-1, 1, n)
    for ax in range(3):
        for s in (-1, 1):
            a, b = [(1, 2), (2, 0), (0, 1)][ax]; P = np.zeros((n, n, 3)); P[..., ax] = s; u, v = np.meshgrid(g, g, indexing='ij'); P[..., a] = u if s > 0 else v; P[..., b] = v if s > 0 else u; out.append((ax, P))
    return out
CUBE = {3: cube_faces(3), 4: cube_faces(4)}


class Kit:
    def __init__(k, seed=1, low=False): k.low, k.q, k.M, k.stack, k.part, k.parts, k.mat, k.origin, k.empties, k.ghost = low, random.Random(seed), np.eye(4), [], 'body', {}, 'Frontier', {'body': V(0, 0, 0)}, {}, False
    # ---- where things go
    def push(k, *Ms):
        k.stack.append(k.M)
        for m in Ms: k.M = k.M @ m
        return k
    def __enter__(k): return k
    def __exit__(k, *a): k.M = k.stack.pop()
    def at(k, p): p = np.asarray(p, 'f8'); return p @ k.M[:3, :3].T + k.M[:3, 3]
    def own(k, name, origin):
        """the next pieces go into an object of their own that the game can move; origin in the present axes"""
        k.part = name; k.origin[name] = k.at(V(origin))
    def body(k): k.part = 'body'
    def u(k, a, b): return k.q.uniform(a, b)
    def tone(k, a=.72, b=1.0, hue=.05): t = k.u(a, b); h = k.u(-hue, hue); return V(min(1, t * (1 + h)), t, t * (1 - h))

    def raw(k, P, N, UV, C, F):
        P = k.at(P); N = np.asarray(N) @ k.M[:3, :3].T; k.parts.setdefault(k.part, {}).setdefault(k.mat, []).append((P.astype('f4'), N.astype('f4'), np.asarray(UV, 'f4'), np.clip(np.broadcast_to(C, (len(P), 3)), 0, 1).astype('f4'), np.asarray(F, 'i4').reshape(-1, 3), k.ghost))

    def grid(k, P, UV, tone=1., out=None, N=None):
        """a sheet of points (rows, columns, 3) with smooth normals. out: a direction, or a point with out=('from', p)"""
        P = np.asarray(P, 'f8'); r, c = P.shape[:2]; A = np.cross(P[1:, :-1] - P[:-1, :-1], P[1:, 1:] - P[:-1, :-1]); A = A + np.cross(P[1:, 1:] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1])
        if N is not None: N = np.broadcast_to(np.asarray(N, 'f8'), P.shape); flip = (A * (N[:-1, :-1] + N[1:, 1:] + N[1:, :-1] + N[:-1, 1:])).sum() < 0
        else:
            N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12); flip = False
            if out is not None: flip = (A * ((P[1:, :-1] + P[:-1, 1:]) / 2 - V(out[1]))).sum() < 0 if isinstance(out[0], str) else A.sum((0, 1)) @ V(out) < 0
            if flip: N = -N
        i = (np.arange(r - 1)[:, None] * c + np.arange(c - 1)[None]).ravel(); F = np.concatenate([np.stack([i, i + c, i + c + 1], 1), np.stack([i, i + c + 1, i + 1], 1)])
        if flip: F = F[:, ::-1]
        C = np.broadcast_to(np.asarray(tone) if np.ndim(tone) < 2 else np.asarray(tone).reshape(r * c, -1), (r * c, 3)); k.raw(P.reshape(-1, 3), N.reshape(-1, 3), np.asarray(UV).reshape(-1, 2), C, F)

    def quads(k, P, UV, C, N=None):
        """many loose flat quads at once: P (n, 4, 3) anticlockwise, C (n, 3)"""
        P = np.asarray(P, 'f8'); n = len(P)
        if not n: return
        if N is None: N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) + np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        i = np.arange(n)[:, None] * 4; F = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]])
        k.raw(P.reshape(-1, 3), np.repeat(N, 4, 0), np.asarray(UV).reshape(-1, 2), np.repeat(np.broadcast_to(C, (n, 3)), 4, 0), F)
    def quad(k, a, b, c, d, uv, tone=1.): k.quads([[a, b, c, d]], [uv], np.broadcast_to(tone, (1, 3)))

    def patch(k, name, a=.04): i = PATCH.index(name); y0, y1 = R_['patch'][0]; return (i + a) / 16, (y0 + a * 256) / W, (i + 1 - a) / 16, (y1 - a * 256) / W
    def strip(k, kind, i=None, inset=3): a, b = R_[kind][k.q.randrange(len(R_[kind])) if i is None else i]; return (a + inset) / W, (b - inset) / W

    # ---- timber
    def board(k, a, b, w, t, n, kind='grey', seg=None, back=False, ends=True, sides=True, tone=None, skew=(0, 0), bow=.006, bev=0., strip=None, nails=True, rag=.006, cuts=()):
        """Plank from a to b (middle line), w wide, t thick, face along n. skew: how much farther the edge on the n x d side goes at each end (cut along a roof)."""
        a, b = V(a), V(b); d = b - a; L = np.linalg.norm(d); d = d / L; n = unit(V(n) - d * (V(n) @ d)); s = np.cross(n, d); low = k.low; tone = k.tone() if tone is None else np.broadcast_to(tone, 3)
        m = seg or (1 if low else max(1, round(L / 1.1))); ts = np.unique(np.concatenate([np.linspace(0, 1, m + 1), [c / L for c in cuts if .03 < c / L < .97 and not low]])); bw = k.u(-bow, bow); tw = k.u(-.02, .02) * (0 if low else 1); ph = k.q.random() * 6
        if low: rag = 0
        wob = lambda t_: 1 + (0 if low else .014) * np.sin(ph + 9 * t_ * L) ; nz = np.sin(np.pi * ts) * bw
        e = [k.u(-rag, rag) for _ in range(4)]
        def line(sx, sy):      # one edge of the board: sx across (-1..1), sy through (-1..1)
            o = s * (sx * w / 2) * wob(ts * 1.)[:, None] + n * (sy * t / 2 + nz + sx * tw * w / 2 * (ts - .5) * 2)[:, None]
            g = np.zeros(len(ts)); g[0] = -(skew[0] * sx / 2) + e[0 if sx < 0 else 1]; g[-1] = skew[1] * sx / 2 + e[2 if sx < 0 else 3]; return a + d * (ts * L + g)[:, None] + o
        v0, v1 = k.strip(kind, strip); u0 = (k.q.randrange(4) if nails else k.q.randrange(4) + .17 + max(0, k.u(0, .9 - L)) * (L < .9)) / 4.; U = u0 + ts * L / 4.
        if k.q.random() < .5: v0, v1 = v1, v0
        q = 1 - 2 * bev / w if bev and not low else 1; qt = 1 - 2 * bev / t if bev and not low else 1; f = lambda A, B, va, vb: (np.stack([A, B]), np.stack([np.stack([U, U * 0 + va], 1), np.stack([U, U * 0 + vb], 1)]))
        vq = lambda x: v0 + (v1 - v0) * x
        k.grid(*f(line(-q, 1), line(q, 1), vq(.5 - q / 2), vq(.5 + q / 2)), tone, n)
        if back: k.grid(*f(line(-q, -1), line(q, -1), v1, v0), tone * .9, -n)
        if sides and not (low and t < .036):
            dv = (v1 - v0) * min(.5, t * PX / 176)
            for g, va in ((-1, v0), (1, v1 - dv))[:1 if sides == -1 else 2]: k.grid(*f(line(g, -qt), line(g, qt), va + dv, va), tone * (.8 if t < .05 else .95), s * g)
        if bev and not low:
            for gx in (-1, 1):
                for gy in ((-1, 1) if back else (1,)): k.grid(*f(line(gx * q, gy), line(gx, gy * qt), vq(.5 + gx * q / 2), vq(.5 + gx * .5)), np.minimum(tone * 1.12, 1), s * gx + n * gy)
        if ends and not (low and t < .05):
            p = k.patch(k.q.choice(('end', 'end2'))); du = min(1, w / .25) * (p[2] - p[0]); dv = min(1, t / .25) * (p[3] - p[1]); x = p[0] + k.q.random() * (p[2] - p[0] - du); y = p[1] + k.q.random() * (p[3] - p[1] - dv); uv = [[(x, y), (x + du, y)], [(x, y + dv), (x + du, y + dv)]]
            for i, sg in ((0, -1), (-1, 1)): k.grid([[line(-1, -1)[i], line(1, -1)[i]], [line(-1, 1)[i], line(1, 1)[i]]], uv, tone * .95, d * sg)

    def beam(k, a, b, w, t, n, kind='grey', **o): o.setdefault('bev', .012); o.setdefault('back', True); o.setdefault('bow', .008); k.board(a, b, w, t, n, kind, **o)

    def pole(k, a, b, r, r2=None, seg=10, rings=None, tone=None, caps=(True, True), split=0., bend=.02, band='pole', knob=.05, tip=0.):
        """Round or split wood. split > 0 makes the wedge shape of a split rail; tip: length of a rounded or pointed top."""
        a, b = V(a), V(b); d = b - a; L = np.linalg.norm(d); d /= L; r2 = r * .9 if r2 is None else r2; x = unit(np.cross(d, Z if abs(d[2]) < .9 else V(0, 1, 0))); y = np.cross(d, x); n = max(5, seg // 2) if k.low else seg; m = 1 if k.low else (rings or max(1, round(L / .7))); tone = k.tone() if tone is None else np.broadcast_to(tone, 3)
        ts = np.linspace(0, 1, m + 1)
        if tip: ts = np.unique(np.append(ts, 1 - tip / L)); ts = ts[(ts <= 1 - tip / L + 1e-9) | (ts == 1)]
        an = np.linspace(0, 2 * np.pi, n + 1); ph = k.u(0, 6.28); bd = (x * k.u(-1, 1) + y * k.u(-1, 1)) * bend * L; prof = np.ones(n + 1)
        if split: prof = 1 - split * np.abs(np.sin(1.5 * (an + ph))) + .5 * split * np.sin(an * 2 + ph)
        prof[-1] = prof[0]; P = []; sd = k.u(0, 99)
        for t_ in ts:
            rr = (r + (r2 - r) * t_) * (1 if not (tip and t_ == 1) else .35); w = rr * prof * (1 + (0 if k.low else knob) * np.sin(an * 2 + ph + t_ * L * 2.3 + sd) * np.cos(t_ * L * 3.1 + sd)); c = a + d * L * t_ + bd * np.sin(np.pi * t_); P.append(c + x * (np.cos(an + ph) * w)[:, None] + y * (np.sin(an + ph) * w)[:, None])
        P = np.array(P); v0, v1 = k.strip(band, 0, 0); u0 = k.q.random(); rep = 1 if r < .065 or n % 2 or k.low else 4 if r > .17 and n % 4 == 0 else 2; fr = np.linspace(0, 1, n + 1); VV = v0 + (v1 - v0) * (fr if rep == 1 else 1 - np.abs(fr * rep % 2 - 1)); k.grid(P, np.stack([np.broadcast_to(u0 + ts[:, None] * L / 4, P.shape[:2]), np.broadcast_to(VV, P.shape[:2])], -1), tone, ('from', (a + b) / 2) if L < r * 3 else None, None if L < r * 3 else k.radial(P, a, d))
        for i, on in ((0, caps[0]), (-1, caps[1])):
            if on: k.cap(P[i], -d if i == 0 else d, tone, 'log' if k.q.random() < .5 else 'log2')
    def radial(k, P, a, d): c = P[:, :-1].mean(1)[:, None]; v = P - c; v = v - (v @ d)[..., None] * d; return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
    def cap(k, ring, n, tone=1., patch='log', size=None):
        """closes a ring of points (first = last) with a flat face"""
        Q = np.asarray(ring)[:-1]; c = Q.mean(0); n = unit(n); x = unit(Q[0] - c); y = np.cross(n, x); r = size or np.linalg.norm(Q - c, axis=1).max(); p = k.patch(patch, .02); cu, cv, h = (p[0] + p[2]) / 2, (p[1] + p[3]) / 2, (p[2] - p[0]) / 2; uv = np.stack([cu + (Q - c) @ x / r * h, cv + (Q - c) @ y / r * h], 1); m = len(Q); F = np.array([(0, i, i + 1) for i in range(1, m - 1)])
        if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ n < 0: F = F[:, ::-1]
        k.raw(Q, np.repeat(n[None], m, 0), uv, np.broadcast_to(tone, 3), F)

    # ---- lathe, iron, rope
    def lathe(k, prof, seg=16, band='iron', scale=1., tone=1., axis=(0, 0, 1), c=(0, 0, 0), a0=0., a1=360., wrap=None, inside=False, patch=None):
        """prof: [(radius, height)]; seams come from doubled points in prof"""
        c, d = V(c), unit(axis); x = unit(np.cross(d, V(0, 1, 0) if abs(d[1]) < .9 else V(1, 0, 0))); y = np.cross(d, x); n = max(5, seg // 2) if k.low else seg; an = np.radians(np.linspace(a0, a1, n + 1)); prof = [V(p) for p in prof]; run = [[prof[0]]]
        for p in prof[1:]:
            if np.allclose(p, run[-1][-1]): run.append([p])
            else: run[-1].append(p)
        s0 = 0; u0 = k.q.random()
        for rn in run:
            if len(rn) < 2: continue
            rn = np.array(rn); P = np.stack([c + d * p[1] + (x * np.cos(an)[:, None] + y * np.sin(an)[:, None]) * p[0] for p in rn]); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rn, axis=0), axis=1))]); t2 = np.gradient(rn, axis=0); nr = np.stack([t2[:, 1], -t2[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9; N = (x * np.cos(an)[:, None] + y * np.sin(an)[:, None])[None] * nr[:, :1, None] + d * nr[:, 1:, None]
            if inside: N = -N
            if patch: p_ = k.patch(patch); UV = np.stack([np.broadcast_to(p_[0] + (p_[2] - p_[0]) * (np.abs(an / np.pi % 2 - 1)), P.shape[:2]), np.broadcast_to((p_[1] + (p_[3] - p_[1]) * np.abs((ln * 3 / scale) % 2 - 1))[:, None], P.shape[:2])], -1)
            else: a_, b_ = k.strip(band, 0, 4); h = (b_ - a_) * W / PX; tri = np.abs(((s0 + ln) * scale / h + 1) % 2 - 1); R = max(p[0] for p in prof); UV = np.stack([np.broadcast_to(u0 + an * R / 4 * scale, P.shape[:2]), np.broadcast_to((a_ + (b_ - a_) * tri)[:, None], P.shape[:2])], -1)
            k.grid(P, UV, tone, N=N); s0 += ln[-1]

    def tube(k, pts, r, seg=6, band='iron', tone=1., caps=True):
        """bar or rope along points"""
        if k.low and r < .012: return
        if k.low: pts = pts[::max(1, len(pts) // 6)] + ([pts[-1]] if (len(pts) - 1) % max(1, len(pts) // 6) else []) if isinstance(pts, list) else pts
        pts = np.array([V(p) for p in pts]); n = max(3, seg // 2) if k.low else seg; T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; x = unit(np.cross(T[0], Z if abs(T[0][2]) < .9 else V(0, 1, 0))); an = np.linspace(0, 2 * np.pi, n + 1); P, N = [], []
        for p, t in zip(pts, T): x = unit(x - t * (x @ t)); y = np.cross(t, x); q = x * np.cos(an)[:, None] + y * np.sin(an)[:, None]; N.append(q); P.append(p + q * r)
        P, N = np.array(P), np.array(N); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]); a_, b_ = k.strip(band, 0, 2); h = min(1., 2 * np.pi * r * PX / ((b_ - a_) * W) * (2.5 if band == 'rope' else 1)); u = ln / 4 * (1.3 if band == 'rope' else 1) + k.q.random(); k.grid(P, np.stack([np.broadcast_to(u[:, None], P.shape[:2]), np.broadcast_to(a_ + (b_ - a_) * h * np.linspace(0, 1, n + 1), P.shape[:2])], -1), tone, N=N)
        if caps and not k.low: k.cap(P[0], -T[0], tone, 'soot' if band == 'iron' else 'sack'); k.cap(P[-1], T[-1], tone, 'soot' if band == 'iron' else 'sack')
    def horn(k, pts, rs, seg=10, band='canvas', tones=None):
        """tapering bent cone"""
        pts = np.array([V(p) for p in pts]); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); x = unit(np.cross(T[0], Z)); n = 5 if k.low else seg; an = np.linspace(0, 2 * np.pi, n + 1); P, N = [], []
        for p, t, r in zip(pts, T, rs): x = unit(x - t * (x @ t)); y = np.cross(t, x); q = x * np.cos(an)[:, None] + y * np.sin(an)[:, None]; N.append(q); P.append(p + q * r)
        a_, b_ = k.strip(band, 0, 60); k.grid(P, [[(i * .03, a_ + (b_ - a_) * .5 * abs(2 * j / n - 1)) for j in range(n + 1)] for i in range(len(pts))], None if tones is None else [[t] * (n + 1) for t in tones], N=N)
    def rope(k, a, b, sag=.1, r=.012, n=8, seg=5): a, b = V(a), V(b); k.tube([a + (b - a) * t - Z * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, 3 if k.low else n)], r, seg, 'rope')
    def strap(k, pts, w, n, t=.006, tone=1., band='iron', sides=True):
        """flat iron along points, its face along n (one normal or one per point)"""
        if k.low and w < .045: return
        pts = np.array([V(p) for p in pts]); T = np.gradient(pts, axis=0); n = np.broadcast_to(np.array(n, 'f8'), pts.shape); s = np.cross(n, T); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9; n = n / np.linalg.norm(n, axis=1, keepdims=True); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) / 4 + k.q.random(); a_, b_ = k.strip(band, 0, 4); dv = min(w * PX / W, (b_ - a_) * .96); v = a_ + (b_ - a_ - dv) * k.q.random(); uv = lambda x0, x1: np.stack([np.stack([ln, ln * 0 + x0], 1), np.stack([ln, ln * 0 + x1], 1)]); e = s * w / 2; k.grid(np.stack([pts - e + n * t, pts + e + n * t]), uv(v, v + dv), tone, N=np.stack([n, n]))
        if sides and not k.low:
            for g in (-1, 1): k.grid(np.stack([pts + e * g, pts + e * g + n * t]), uv(v, v + t / 4), np.asarray(tone) * .8, N=np.stack([s * g, s * g]))
    def nail(k, p, n, r=.012, h=.006):
        if k.low: return
        k.lathe([(r, 0), (r * .8, h), (.0005, h * 1.3)], 6, 'iron', tone=.8, axis=n, c=p)

    # ---- stone
    def stone(k, c, size, rough=.10, rnd=.45, skip=(), tone=None, rot=0., res=3):
        """a rounded lump with flat faces"""
        sz = V(size) / 2; sd = k.u(0, 99); tone = k.tone(.62, 1., .09) if tone is None else tone; R = turn('Z', rot)[:3, :3]; lowres = k.low
        def pos(P): l = np.linalg.norm(P, axis=-1, keepdims=True); Q = P * (1 - rnd + rnd * 1.28 / np.maximum(l, 1e-6)); return (Q * (1 + rough * lump(P * 1.3 + sd, sd)[..., None])) * sz
        for ax, P in CUBE[3 if lowres else res]:
            s = np.sign(P[1, 1, ax])
            if (ax, s) in skip: continue
            if lowres: P = P[::2, ::2]
            Q = pos(P); a, b = [(1, 2), (2, 0), (0, 1)][ax]; e = 1e-2; da, db = np.zeros(3), np.zeros(3); da[a] = e; db[b] = e; n1 = np.cross(pos(P + da) - pos(P - da), pos(P + db) - pos(P - db)) * s; n1 /= np.linalg.norm(n1, axis=-1, keepdims=True) + 1e-9; o = P * sz; o = o / (np.linalg.norm(o, axis=-1, keepdims=True) + 1e-9); eg = (np.abs(P) > .9).sum(-1, keepdims=True); N = n1 + P * .55 * (eg - 1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
            hv = a if ax == 2 else 2; hu = [i for i in (0, 1, 2) if i not in (ax, hv)][0]; a_, b_ = k.strip('stone', 0, 6); mid = a_ + (b_ - a_) * (.5 + k.u(-.18, .18)); span = (b_ - a_) * .3; UV = np.stack([sd / 7 + Q[..., hu] / 4, mid - np.clip(Q[..., hv] * PX / W, -span, span)], -1); k.grid(Q @ R.T + V(c), UV, tone, ('from', c), N @ R.T)

    def stones(k, lo, hi, h=.24, l=.36, d=.24, skip_up=True, core=True, taper=0., faces='xXyY'):
        """a stack of field stone: all visible sides of the box lo..hi"""
        lo, hi = V(lo), V(hi); z = lo[2]; row = 0; h, l = (h * 1.4, l * 1.6) if k.low else (h, l)
        if core: k.box((lo + d * V(.35, .35, 0)), hi - d * V(.35, .35, .05), 'stone', .42)
        while z < hi[2] - .04:
            hh = min(h * k.u(.75, 1.25), hi[2] - z); hh = hi[2] - z if hi[2] - z - hh < h * .45 else hh; X0, Y0, X1, Y1 = lo[0], lo[1], hi[0], hi[1]
            for side, a, b, c0, c1 in (('y', X0, X1, Y0, 1), ('Y', X0, X1, Y1, -1), ('x', Y0, Y1, X0, 1), ('X', Y0, Y1, X1, -1)):
                if side not in faces: continue
                own = (row % 2 == 0) == (side in 'yY'); p, e = (a, b) if own else (a + d * .92 * (1 if ('x' if side in 'yY' else 'y') in faces else 0), b - d * .92 * (1 if ('X' if side in 'yY' else 'Y') in faces else 0))
                while p < e - .02:
                    q = min(l * k.u(.6, 1.45), e - p); q = e - p if e - p - q < l * .5 else q; g = .014; m = (p + q / 2); dp = d * k.u(.92, 1.1); C = (m, c0 + c1 * d / 2, z + hh / 2) if side in 'yY' else (c0 + c1 * d / 2, m, z + hh / 2); S = (q - g, dp, hh - g) if side in 'yY' else (dp, q - g, hh - g); sk = [(1 if side in 'yY' else 0, c1)] + ([(2, 1)] if skip_up and z + hh < hi[2] - .01 and not k.low else []) + [(2, -1)]; k.stone(C, S, .05, .34, sk); p += q
            z += hh; row += 1

    def box(k, lo, hi, band='brown', tone=1., skip=''):
        """plain block for what hides in the dark behind the boards"""
        lo, hi = V(lo), V(hi); s = k.strip(band, 0, 20); a, b = s
        for ax, c, sg in ((0, 'x', -1), (0, 'X', 1), (1, 'y', -1), (1, 'Y', 1), (2, 'z', -1), (2, 'Z', 1)):
            if c in skip: continue
            i, j = [(1, 2), (0, 2), (0, 1)][ax]; P = np.zeros((2, 2, 3)); P[..., ax] = hi[ax] if sg > 0 else lo[ax]; P[0, :, i] = lo[i]; P[1, :, i] = hi[i]; P[:, 0, j] = lo[j]; P[:, 1, j] = hi[j]; n = np.zeros(3); n[ax] = sg; k.grid(P, [[(0, a), (0, b)], [((hi[i] - lo[i]) / 4, a), ((hi[i] - lo[i]) / 4, b)]], tone, n)

    # ---- roof and walls
    def shingles(k, p, ex, ey, L, S, exposure=.27, width=.21, thick=.022, bare=.012, left=None, tone=(.62, 1.)):
        """Layered wooden shingles. p: corner at the eave, ex along the ridge, ey up the slope; the face looks along ex x ey."""
        p, ex, ey = V(p), unit(ex), unit(ey); n = np.cross(ex, ey); rows_ = max(1, round(S / exposure)); e = S / rows_; y0, y1 = R_['shingle'][0]; v0, v1 = (y0 + 4) / W, (y1 - 4) / W; q = k.q
        if k.low:
            m = max(1, round(L / 3)); xs = np.linspace(0, L, m + 1)
            for i in range(rows_):
                lo, hi = i * e - .03, min((i + 1) * e + .01, S); A = np.stack([p + ex * xs[:, None] + ey * lo + n * thick * 1.5, p + ex * xs[:, None] + ey * hi + n * .004]); u = q.random() + xs / 3.4; t = k.u(.74, .92); k.grid(A, np.stack([np.stack([u, u * 0 + v1], 1), np.stack([u, u * 0 + v0 + (v1 - v0) * .3], 1)]), t, n); B = np.stack([A[0] - n * thick * 1.6, A[0]]); k.grid(B, np.stack([np.stack([u, u * 0 + v1], 1), np.stack([u, u * 0 + v1 - .004], 1)]), .5, -ey)
            return
        P, UV, C, T, TU, TC = [], [], [], [], [], []; hole = (q.randrange(rows_ // 3, rows_ - 2), L * k.u(.2, .8)) if bare and rows_ > 5 and L > 3 and q.random() < .6 else (-1, 0)
        a_, b_, c_, d_ = k.patch('soot'); m = max(2, round(L / 1.2)); xs = np.linspace(.01, L - .01, m + 1); k.ghost = True      # closed underside: no sky between the rows when seen from below
        k.grid([[p + ex * x + ey * s_ + n * .001 for x in xs] for s_ in np.linspace(0, S, 2 if S < 1 else 4)], [[(a_ + (c_ - a_) * x / L, v) for x in xs] for v in np.linspace(b_, d_, 2 if S < 1 else 4)], .8, -n); k.ghost = False
        for i in range(rows_):
            x = -k.u(0, .03)
            while x < L - .02:
                w = width * k.u(.62, 1.5); w = L + k.u(0, .02) - x if L - x - w < width * .5 else w; g = .006; a, b = x + g / 2, x + w - g / 2; x += w
                if i == hole[0] and a <= hole[1] < b + g:      # one shingle gone: the roof boards show
                    (h0, h1), u = k.strip('grey', 1), q.random(); P.append([p + ex * (a + sx * (b - a)) + ey * (i * e + sy) + n * thick * .5 for sx, sy in ((-.1, -.02), (1.1, -.02), (1.1, e + .01), (-.1, e + .01))]); UV.append([(u, h1), (u + .07, h1), (u + .07, h0), (u, h0)]); C.append(V(.80, .73, .66)); continue
                lo = i * e - .035 + k.u(-.016, .016); hi = (i + 1) * e + .05; hi = min(hi, S + .01); lift = thick * k.u(.8, 1.35) + (k.u(.006, .018) if q.random() < .06 else 0); sk = k.u(-.010, .010); l2 = lift + k.u(-.005, .006); j = q.randrange(16); t = k.tone(tone[0], tone[1], .06); uu0, uu1 = (j + .03) / 16, (j + .97) / 16
                if q.random() < .5: uu0, uu1 = uu1, uu0
                c = [p + ex * a + ey * (lo + sk) + n * lift, p + ex * b + ey * (lo - sk) + n * l2, p + ex * b + ey * hi + n * .003, p + ex * a + ey * hi + n * .003]; vv = v1 - (v1 - v0) * min(1, (hi - lo) * PX / 416); P.append(c); UV.append([(uu0, v1), (uu1, v1), (uu1, vv), (uu0, vv)]); C.append(t)
                th = thick * .95; d = n * th; P.append([c[0] - d, c[1] - d, c[1], c[0]]); UV.append([(uu0, v1), (uu1, v1), (uu1, v1 - .005), (uu0, v1 - .005)]); C.append(t * .72)
                if lift > thick * 1.15 or S < 1:
                  for ca, cb, f, uu in ((c[0], c[3], 0, uu0), (c[1], c[2], 1, uu1)): tr = [ca - d, ca, cb] if f == 0 else [ca - d, cb, ca]; T += tr; TU += [(uu, v1), (uu, v1 - .01), (uu, vv)] if f == 0 else [(uu, v1), (uu, vv), (uu, v1 - .01)]; TC += [t * .7] * 3
        k.quads(P, UV, np.array(C))
        if not T: return
        T = np.array(T); N = np.cross(T[1::3] - T[::3], T[2::3] - T[::3]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; k.raw(T, np.repeat(N, 3, 0), TU, np.array(TC), np.arange(len(T)).reshape(-1, 3))

    def wall(k, p, ex, L, H, holes=(), style='lap', kind='grey', top=None, tone=None, w=None, back=False, lean=0., split=3.6, gap=.008, thick=.022, liner=True, z0=0., strips=None, batten=False):
        """Boards on a frame. p: lower left corner seen from outside, ex to the right; holes (s0, s1, z0, z1); top(s): height of a gable.
        style: lap (boards that overlap), flat (boards side by side), upright."""
        p, ex = V(p), unit(ex); n = np.cross(ex, Z); top = top or (lambda s: H); tone = tone or (lambda: k.tone(.72, 1.)); P = lambda s, z, o=0.: p + ex * s + Z * z + n * o; pk = lambda: None if strips is None else k.q.choice(strips); mx = max(top(s) for s in np.linspace(0, L, 41))
        def cutout(a, b, H_):      # free intervals
            out = [(a, b)]
            for h0, h1 in H_: out = [z for x, y in out for z in ((x, min(y, h0)), (max(x, h1), y)) if z[1] - z[0] > .03]
            return out
        if style == 'upright':
            w = w or .2; s = 0.
            while s < L - .02:
                ww = w * k.u(.75, 1.3); ww = L - s if L - s - ww < w * .5 else ww; xs = np.linspace(s, s + ww, 41); cut = [x for x, y in zip(xs[1:], xs[:-1]) if abs(top(x) - top(y)) > .3]; ww = max(cut[0] - s, .004) if cut else ww      # a stepped front: end the board at the step
                a, b = s, s + ww; m = (a + b) / 2; s += ww; sl = 0 if cut else top(b) - top(a + .002)
                for c, d in cutout(z0, top(m), [(h[2], h[3]) for h in holes if h[0] < m < h[1]]):
                    at = abs(d - top(m)) < 1e-6; k.board(P(m, c, lean), P(m, d, lean), max(ww - gap, .002), thick, n, kind, tone=tone(), back=back, skew=(0, -sl if at else 0), strip=pk(), cuts=(.35,) if c < .1 else (), sides=not k.low)
                if batten and not k.low and s < L - .05:
                    for c, d in cutout(z0, top(s) - .01, [(h[2] - .06, h[3] + .06) for h in holes if h[0] - .05 < s < h[1] + .05]): k.board(P(s, c, .022), P(s, d, .022), .05, .018, n, kind, tone=tone() * .95, ends=False, strip=pk(), seg=2)
        else:
            w = (w or .19) * (1.5 if k.low else 1); z = z0; step = 0
            while z < mx - .02:
                e = w * k.u(.94, 1.06); e = mx - z if mx - z - e < w * .4 else e; zm = z + e * .5; xs = np.linspace(0, L, 241); ok = xs[np.array([top(s) for s in xs]) > zm + (0 if mx <= H + .01 else .08 if k.low else .035)]
                if not len(ok): break
                a, b = (0 if ok[0] < .05 else ok[0]), (L if ok[-1] > L - .05 else ok[-1]); ga, gb = top(a + .02) < mx - .05 and ok[0] > .05, ok[-1] < L - .05
                slope = abs(top(L * .1) - top(L * .1 + .1)) / .1 or 1
                for c, d in cutout(a, b, [(h[0], h[1]) for h in holes if h[2] < zm < h[3]]):
                    cs = [c]
                    while d - cs[-1] > split * 1.35: cs.append(cs[-1] + split * k.u(.6, 1.2))
                    if not k.low or len(cs) < 3: cs = [x for x in cs if x == c or d - x > .5]
                    cs.append(d)
                    for i in range(len(cs) - 1):
                        x0, x1 = cs[i], cs[i + 1]; tl = .016 if style == 'lap' else 0; nn = n * 1. + Z * (-.07 if style == 'lap' else 0); ht = e + (.022 if style == 'lap' else -gap); sk = (e / slope if (ga and i == 0 and c == a) else 0, e / slope if (gb and x1 == b) else 0); o = tl * .5 + (k.u(0, .004) if not k.low else 0)
                        k.board(P(x0 + .002, zm, o), P(x1 - .002, zm, o), ht, thick, nn, kind, tone=tone(), back=back, strip=pk(), skew=(sk[0], -sk[1]), ends=not k.low and kind != 'paint', sides=-1 if not k.low else False, rag=.002, bow=.004, seg=None if k.low else max(1, round((x1 - x0) / 2.4)), cuts=((.17,) if i == 0 else ()) + ((x1 - x0 - .17,) if x1 == d else ()))
                z += e; step += 1
        if liner:       # dark inside, so the gaps are dark and nothing shows through
            s = np.unique(np.concatenate([[0, L], np.linspace(0, L, 9 if L > 3 else 3)])); hs = sorted({x for h in holes for x in (h[0], h[1])}); s = np.unique(np.concatenate([s, hs])); sb = k.patch('soot')
            for a, b in zip(s[:-1], s[1:]):
                m = (a + b) / 2
                for c, d in cutout(z0, 99, [(h[2], h[3]) for h in holes if h[0] < m < h[1]]):
                    ta, tb = (top(a) - .03, top(b) - .03) if d > 90 else (d, d)
                    if ta > c or tb > c: k.quad(P(a, c, -.03), P(b, c, -.03), P(b, max(c, tb), -.03), P(a, max(c, ta), -.03), [(sb[0], sb[3]), (sb[2], sb[3]), (sb[2], sb[1]), (sb[0], sb[1])], .7)

    def glass(k, a, b, c, d): k.mat = 'Glass'; k.quad(a, b, c, d, [(0, 1), (1, 1), (1, 0), (0, 0)], 1.); k.mat = 'Frontier'

    def window(k, p, ex, w, h, panes=(2, 2), trim='grey', curtain=None, tone=None, frame=.10, proud=.03, head=0., shutters=None, lift=0.):
        """p: middle of the lower edge of the opening. Outside trim, sill, sash bars, glass set back, curtains close behind it."""
        p, ex = V(p), unit(ex); n = np.cross(ex, Z); P = lambda s, z, o=0.: p + ex * s + Z * z + n * o; t = (lambda: k.tone(.8, 1.)) if tone is None else (lambda: V(tone) * k.u(.88, 1.)); g = -.05
        k.glass(P(-w / 2, 0, g - .012), P(w / 2, 0, g - .012), P(w / 2, h, g - .012), P(-w / 2, h, g - .012))
        for s in (-1, 1): k.board(P(s * (w / 2 + frame / 2 - .01), -.02, proud), P(s * (w / 2 + frame / 2 - .01), h + .02, proud), frame, .035, n, trim, tone=t(), ends=False, rag=0, seg=1, nails=h > .9); k.low or k.board(P(s * (w / 2 - .012), 0, -.03), P(s * (w / 2 - .012), h, -.03), .09, .03, ex * -s, trim, tone=t() * .8, ends=False, sides=False, rag=0, seg=1)
        k.board(P(-w / 2 - frame * 1.25, h + frame * .5, proud + .006), P(w / 2 + frame * 1.25, h + frame * .5, proud + .006), frame * 1.1, .045, n, trim, tone=t(), seg=1); k.board(P(-w / 2, h - .012, -.03), P(w / 2, h - .012, -.03), .09, .03, -Z, trim, tone=t() * .7, ends=False, sides=False, seg=1)
        if head: k.board(P(-w / 2 - frame * 1.6, h + frame * 1.08 + .02, proud + .03), P(w / 2 + frame * 1.6, h + frame * 1.08 + .02, proud + .03), .12, .03, Z * 1. + n * .2, trim, tone=t(), seg=1)
        k.beam(P(-w / 2 - frame * 1.3, -.025, proud + .01), P(w / 2 + frame * 1.3, -.025, proud + .01), .14, .05, Z * 1. + n * .12, trim, tone=t(), seg=1, nails=False)
        for i in range(panes[0] + 1): s = -w / 2 + w * i / panes[0]; f = .045 if i in (0, panes[0]) else .022; s = min(max(s, -w / 2 + f * .6), w / 2 - f * .6); k.board(P(s, 0, g + .012), P(s, h, g + .012), f, .025, n, trim, tone=t() * .92, ends=False, rag=0, seg=1, nails=False, sides=not k.low)
        for i in range(panes[1] + 1): z = h * i / panes[1]; f = .05 if i in (0, panes[1]) or (panes[1] % 2 == 0 and i == panes[1] // 2) else .022; z = min(max(z, f * .6), h - f * .6); k.board(P(-w / 2, z, g + .015), P(w / 2, z, g + .015), f, .025, n, trim, tone=t() * .92, ends=False, rag=0, seg=1, nails=False, sides=not k.low)
        if curtain:
            a, b, c, d = k.patch(curtain, .03); m = 3 if k.low else 13
            for s in (-1, 1):
                u = np.linspace(0, 1, m); zz = np.linspace(0, 1, 2 if k.low else 5); wd = (lambda z: .50 + .38 * z) if k.low else (lambda z: (1 - tie * math.exp(-((z - .38) / .30) ** 2)) * (1 - .18 * (z < .38) * (.38 - z))); tie = .55 + .1 * k.q.random(); E = np.stack([[P(s * (w / 2 - .02 - (w * .47) * uu * wd(z)), h * z * .97 + .01, g - .004 + .010 * math.sin(uu * 21 + s)) for uu in u] for z in zz]); k.grid(E, [[(a + (c - a) * uu, d - (d - b) * z) for uu in u] for z in zz], [[V(1, 1, 1) * (.62 + .22 * math.sin(uu * 21 + s)) for uu in u] for z in zz], n)
        if shutters is not None:
            for s in (-1, 1):
                x = s * (w / 2 + frame + w * .25 + .01); c_ = V(shutters)
                for i in range(3): k.board(P(x + (i - 1) * w * .5 / 3, -.03, proud + .01), P(x + (i - 1) * w * .5 / 3, h + .05, proud + .01), w * .5 / 3 - .006, .022, n, 'paint', tone=c_ * k.u(.85, 1.), seg=1, nails=False)
                for z in (.2, h - .18): k.board(P(x - w * .24, z, proud + .035), P(x + w * .24, z, proud + .035), .08, .02, n, 'paint', tone=c_ * .92, seg=1)

    def door(k, p, ex, w, h, kind='brown', trim='grey', tone=None, ttone=None, open_=0., frame=.11, glass=0., step=True):
        """plank door with ledges, brace, iron hinges and latch; glass > 0: a pane in the upper part"""
        p, ex = V(p), unit(ex); n = np.cross(ex, Z); P = lambda s, z, o=0.: p + ex * s + Z * z + n * o; c = (lambda: k.tone(.75, 1.)) if tone is None else (lambda: V(tone) * k.u(.86, 1.)); tt = (lambda: k.tone(.8, 1.)) if ttone is None else (lambda: V(ttone) * k.u(.88, 1.))
        for s in (-1, 1): k.board(P(s * (w / 2 + frame / 2), 0, .03), P(s * (w / 2 + frame / 2), h + .02, .03), frame, .045, n, trim, tone=tt(), ends=False, rag=0); k.board(P(s * w / 2, 0, -.03), P(s * w / 2, h, -.03), .12, .02, -s * ex, trim, tone=tt() * .7, ends=False, sides=False, rag=0, seg=1)
        k.board(P(-w / 2 - frame * 1.2, h + frame * .55, .036), P(w / 2 + frame * 1.2, h + frame * .55, .036), frame * 1.15, .05, n, trim, tone=tt())
        if step: k.beam(P(-w / 2 - .06, -.02, .05), P(w / 2 + .06, -.02, .05), .22, .05, Z, trim, tone=tt() * .85, seg=1)
        R = move(*P(-w / 2 + .01, 0, -.035)) @ turn('Z', -open_) @ move(*-P(-w / 2 + .01, 0, -.035)) if open_ else np.eye(4)
        with k.push(R):
            m = max(3, round(w / .17)); hz = h * (1 - glass); g = -.035
            for i in range(m):
                s = -w / 2 + .012 + (i + .5) * (w - .024) / m; edge = i in (0, m - 1); k.board(P(s, .012, g), P(s, h - .01 if edge or not glass else hz, g), (w - .024) / m - .005, .035, n, kind, tone=c(), back=open_ != 0, seg=2, ends=False, rag=0)
            if glass:
                x = w / 2 - .012 - (w - .024) / m; k.glass(P(-x, hz, g - .005), P(x, hz, g - .005), P(x, h - .1, g - .005), P(-x, h - .1, g - .005)); k.board(P(-x, h - .055, g), P(x, h - .055, g), .09, .035, n, kind, tone=c(), seg=1); k.board(P(0, hz, g), P(0, h - .1, g), .025, .03, n, kind, tone=c(), seg=1, nails=False); k.board(P(-x, hz, g + .01), P(x, hz, g + .01), .06, .045, n, kind, tone=c(), seg=1)
            for z in (.26, hz - .2): k.board(P(-w / 2 + .03, z, g + .028), P(w / 2 - .03, z, g + .028), .13, .024, n, kind, tone=c() * .95, seg=1)
            if not k.low: k.board(P(-w / 2 + .10, .34, g + .027), P(w / 2 - .10, hz - .28, g + .027), .11, .022, n, kind, tone=c() * .95, seg=1)
            for z in (.26, hz - .2): k.strap([P(-w / 2 + .0, z, g + .042), P(w * .12, z, g + .042)], .045, n, .005); [k.nail(P(-w / 2 + .05 + .14 * j, z, g + .046), n, .009, .005) for j in range(4)]
            if not k.low: k.tube([P(w / 2 - .09, h * .42, g + .02), P(w / 2 - .09, h * .43, g + .075), P(w / 2 - .09, h * .50, g + .075), P(w / 2 - .09, h * .51, g + .02)], .009, 6); k.strap([P(w / 2 - .17, h * .52, g + .02), P(w / 2 + .03, h * .52, g + .02)], .03, n, .008)

    def post(k, x, y, z0, z1, r=.09, braces=(), **o): k.pole((x, y, z0), (x + k.u(-.02, .02), y + k.u(-.02, .02), z1), r, r * .9, **o); [k.pole((x, y, z1 - .55), (x + bx, y + by, z1 - .05), r * .55, r * .5, seg=7, rings=1) for bx, by in braces]

    # ---- small things
    def barrel(k, x=0., y=0., z=0., h=.88, r=.27, r2=.335, water=False, lid=True, kind='brown', hoops=(.10, .27, .73, .90)):
        with k.push(move(x, y, z), turn('Z', k.u(0, 360))):
            n = 8 if k.low else 16; ts = np.linspace(0, 1, 3 if k.low else 6); rad = lambda t: r + (r2 - r) * np.sin(np.pi * np.asarray(t)) ** .85
            for i in range(n):
                a0, a1 = 2 * np.pi * i / n + .008, 2 * np.pi * (i + 1) / n - .008; v0, v1 = k.strip(kind, None, 8); u0 = k.q.randrange(4) / 4 + .045; dr = k.u(-.003, .003); up = k.u(-.006, .004); P = np.array([[((rad(t) + dr) * math.cos(a), (rad(t) + dr) * math.sin(a), h * t + up * (t > .9)) for a in (a0, a1)] for t in ts]); N = np.array([[(math.cos(a), math.sin(a), -math.cos(np.pi * t) * .35) for a in (a0, a1)] for t in ts]); N /= np.linalg.norm(N, axis=-1, keepdims=True); k.grid(P, [[(u0 + h * t / 4, v) for v in (v0 + (v1 - v0) * .1, v0 + (v1 - v0) * .9)] for t in ts], k.tone(.72, .98), ('from', (0, 0, h / 2)), N)
            if not k.low: k.lathe([(r - .02, 0), (r2 - .02, h * .5), (rad(1) - .02, h * .97)], 10, 'iron', tone=.12)
            if not k.low: k.lathe([(rad(1) - .002, h), (rad(1) - .028, h), (rad(1) - .028, h), (rad(.95) - .028, h * .93)], 16, 'brown', tone=.7)
            for t in hoops: a, b = t - .022, t + .022; k.lathe([(rad(a) + .005, a * h), (rad(b) + .005, b * h)], 16, 'iron', tone=.9) if k.low else k.lathe([(rad(a), a * h), (rad(a) + .006, a * h), (rad(a) + .006, a * h), (rad(b) + .006, b * h), (rad(b) + .006, b * h), (rad(b), b * h)], 16, 'iron', tone=.95)
            zz = h * (.86 if water else .945); R = rad(.9) - .02
            if water: k.mat = 'Water'; an = np.linspace(0, 2 * np.pi, 13); k.cap(np.stack([np.cos(an) * R, np.sin(an) * R, an * 0 + zz], 1), Z, 1., 'soot'); k.mat = 'Frontier'
            elif lid:
                m = 1 if k.low else 4
                if k.low: an = np.linspace(0, 2 * np.pi, 9); k.cap(np.stack([np.cos(an) * R, np.sin(an) * R, an * 0 + zz], 1), Z, .7, 'end')
                else:
                    for i in range(m): s = -R + (i + .5) * 2 * R / m; c = lambda q: math.sqrt(max(0, R * R - q * q)) + .004; a, b = s - R / m, s + R / m; k.board((-(c(a) + c(b)) / 2, s, zz - .01), ((c(a) + c(b)) / 2, s, zz - .01), 2 * R / m - .004, .02, Z, kind, skew=(c(b) - c(a), c(b) - c(a)), sides=False, ends=False, seg=1, nails=False, bow=0, rag=0)
    def crate(k, x, y, z, a=.55, b=.42, h=.38, yaw=0., open_=False, kind='brown', slats=3):
        with k.push(move(x, y, z), turn('Z', yaw)):
            t = .018; s = slats
            for i in range(s):
                zz = (i + .5) * h / s; hh = h / s - .01
                for g in (-1, 1): k.board((-a / 2, g * (b / 2 - t / 2), zz), (a / 2, g * (b / 2 - t / 2), zz), hh, t, (0, g, 0), kind, seg=1, nails=False, back=open_); k.board((g * (a / 2 - t / 2), -b / 2 + t, zz), (g * (a / 2 - t / 2), b / 2 - t, zz), hh, t, (g, 0, 0), kind, seg=1, nails=False, back=open_)
            for gx in (-1, 1):
                for gy in (-1, 1): k.board((gx * (a / 2 - .035), gy * (b / 2 + .007), 0), (gx * (a / 2 - .035), gy * (b / 2 + .007), h), .06, .016, (0, gy, 0), kind, seg=1, nails=False, sides=not k.low)
            if not open_:
                m = 3
                for i in range(m): yy = -b / 2 + (i + .5) * b / m; k.board((-a / 2 - .004, yy, h + .008), (a / 2 + .004, yy, h + .008), b / m - .008, .018, Z, kind, seg=1, nails=False)
                k.box((-a / 2 + .03, -b / 2 + .03, .01), (a / 2 - .03, b / 2 - .03, h - .01), 'brown', .15, 'zZ') if not k.low else None
            else: k.box((-a / 2 + .02, -b / 2 + .02, .01), (a / 2 - .02, b / 2 - .02, h * .4), 'brown', .3, 'zxyXY')
    def sack(k, x, y, z, l=.62, w=.40, h=.22, yaw=0., stand=False, patch=None, slump=.0):
        """a filled sack, lying (long side along X) or standing with a tied neck"""
        patch = patch or k.q.choice(('sack', 'sack2')); sd = k.u(0, 50); a, b = (7, 5) if k.low else ((22, 12) if stand else (15, 9))
        with k.push(move(x, y, z), turn('Z', yaw)):
            p = k.patch(patch, .03); T = np.linspace(0, 2 * np.pi, a); S = np.linspace(0, 1, b); P = np.zeros((b, a, 3))
            for i, s in enumerate(S):
                if stand: r = (math.sin(min(1, s * 5) * math.pi / 2) * (1 - .18 * s)) if s < .78 else (.40 if s < .9 else .55); r = .55 if i == 0 else r; c = np.cos(T); d = np.sin(T); c, d = (np.sign(v) * np.abs(v) ** (.72 + .28 * min(1, s * 1.3)) for v in (c, d)); fo = 1 + (.03 + .13 * max(0, s - .45)) * np.sin(T * 7 + sd + 3 * s) + .035 * np.sin(T * 3 + 8 * s + sd) - .05 * math.sin(s * 15) * (s < .7); P[i] = np.stack([c * w / 2 * r * fo, d * w * .42 * r * fo, np.full(a, l * s) * (1 - .05 * np.cos(T + sd))], 1)
                else: r = math.sin(math.pi * (s * .93 + .035)) ** .32; e = 2.6; c = np.sign(np.cos(T)) * np.abs(np.cos(T)) ** (2 / e); d = np.sign(np.sin(T)) * np.abs(np.sin(T)) ** (2 / e); P[i] = np.stack([np.full(a, (s - .5) * l), c * w / 2 * r, h / 2 + d * h / 2 * (r ** 1.6)], 1)
            n_ = lump(P * 6 + sd, sd); P = P * (1 + .07 * n_[..., None]); P[..., 2] = np.maximum(P[..., 2] - (slump * P[..., 1] ** 2), .002); P[:, -1] = P[:, 0]; c = (0, 0, l * .4) if stand else (0, 0, h / 2); ab = np.abs(T / np.pi * 1.5 % 2 - 1); UV = np.stack([np.broadcast_to(p[0] + (p[2] - p[0]) * ab, P.shape[:2]), np.broadcast_to((p[1] + (p[3] - p[1]) * np.abs(S * 2 % 2 - 1))[:, None], P.shape[:2])], -1); fold = .82 + .18 * n_; C = np.stack([fold] * 3, -1) * k.u(.8, 1.); k.grid(P, UV, C, ('from', c))
            if not stand and not k.low:
                for i in (0, -1): k.cap(P[i], (1 if i else -1, 0, 0), .8, patch)
            elif stand and not k.low: k.cap(P[-1], Z, .6, patch); k.lathe([(w * .215, l * .80), (w * .235, l * .815), (w * .215, l * .83)], 10, 'rope')
    def bedroll(k, x, y, z, l=.9, r=.13, yaw=0., patch='wool', pitch=0.):
        with k.push(move(x, y, z + r), turn('Z', yaw)):
            n = 7 if k.low else 16; an = np.linspace(0, 2 * np.pi, n + 1); xs = np.linspace(-l / 2, l / 2, 2 if k.low else 7); p = k.patch(patch, .03); sq = lambda s: 1 - .16 * math.exp(-((abs(s) - l * .27) / .035) ** 2); P = np.array([[(s, math.cos(a) * r * sq(s) * (1 + .03 * math.sin(3 * a)), math.sin(a) * r * sq(s) * (.94)) for a in an] for s in xs]); k.grid(P, [[(p[0] + (p[2] - p[0]) * abs((a / np.pi * 2) % 2 - 1), p[1] + (p[3] - p[1]) * (i / (len(xs) - 1))) for a in an] for i in range(len(xs))], k.u(.8, 1.), ('from', (0, 0, 0)))
            for g in (-1, 1):
                k.cap(P[0 if g < 0 else -1], (g, 0, 0), .55, patch)
                if not k.low:      # the spiral of the rolled blanket
                    sp = [(g * (l / 2 + .004), math.cos(t) * r * (1 - t / 17) * .95, math.sin(t) * r * (1 - t / 17) * .9) for t in np.linspace(0, 14, 22)]; k.strap(sp, .016, [V(0, math.cos(t), math.sin(t)) for t in np.linspace(0, 14, 22)], .004, .9, 'canvas', False); k.lathe([(r * .86, g * l * .27 - .012), (r * .90, g * l * .27), (r * .86, g * l * .27 + .012)], 12, 'rope', axis=(1, 0, 0), tone=.7)
    def bench(k, x, y, z, l=1.5, yaw=0., back=False, kind='grey'):
        with k.push(move(x, y, z), turn('Z', yaw)):
            for i in (-1, 1): k.board((-l / 2, i * .09, .45), (l / 2, i * .09, .45), .17, .04, Z, kind, back=True, bow=.012)
            for s in (-1, 1):
                k.board((s * (l / 2 - .22), 0, 0), (s * (l / 2 - .22), 0, .43), .30, .04, (s, 0, 0), kind, back=True, seg=1, nails=False)
                if back: k.board((s * (l / 2 - .2), .17, .35), (s * (l / 2 - .2), .27, .95), .07, .04, (0, -1, .1), kind, back=True, seg=1)
            k.board((-l / 2 + .2, 0, .25), (l / 2 - .2, 0, .25), .08, .03, (0, -1, 0), kind, back=True, seg=1)
            if back:
                for zz, yy in ((.62, .19), (.82, .225)): k.board((-l / 2, yy, zz), (l / 2, yy, zz), .14, .025, (0, -1, .15), kind, back=True)
    def steps(k, x, y, z, w=1.5, n=2, run=.30, kind='grey'):
        """steps down from height z at (x, y), towards -Y"""
        for i in range(n):
            h = z * (i + 1) / (n + 1); yy = y - run * (n - i - .5)
            for j in (0, 1): k.board((x - w / 2, yy + (j - .5) * run * .5, h - .02), (x + w / 2, yy + (j - .5) * run * .5, h - .02), run * .5 - .006, .04, Z, kind, back=True, ends=True, rag=.015)
            k.board((x - w / 2 + .05, yy + run * .3, h / 2 - .02), (x + w / 2 - .05, yy + run * .3, h / 2 - .02), h - .04, .02, (0, -1, 0), kind, tone=.55, seg=1, nails=False)
        for s in (-1, 1): k.board((x + s * (w / 2 - .06), y - run * n + .04, -.02), (x + s * (w / 2 - .06), y + .05, z - z / (n + 1) * 1.05), .17, .045, (s, 0, 0), kind, back=True)
    def woodpile(k, x, y, z, l=1.6, h=.7, d=.42, yaw=0.):
        with k.push(move(x, y, z), turn('Z', yaw)):
            r = .065; row = 0; zz = r
            while zz < h:
                m = int((l - row % 2 * r) / (2.05 * r))
                for i in range(m if not k.low else m // 2): rr = r * k.u(.78, 1.12) * (2 if k.low else 1); xx = -l / 2 + row % 2 * r + (i + .5) * 2.05 * r * (2 if k.low else 1); o = k.u(-.03, .03); k.pole((xx, -d / 2 + o, zz + (r if k.low else 0)), (xx, d / 2 + o, zz + (r if k.low else 0)), rr, rr, seg=7, rings=1, split=k.q.choice((0, .25, .35)), knob=0, bend=0, caps=(True, False))
                zz += r * 1.78 * (2 if k.low else 1); row += 1
    def lantern(k, x, y, z, hook=.12):
        with k.push(move(x, y, z)):
            k.lathe([(.058, 0), (.062, .03), (.05, .05), (.03, .055)], 10, patch='tin', tone=.6); k.mat = 'Glass'; k.lathe([(.032, .055), (.045, .10), (.034, .16)], 10); k.mat = 'Frontier'; k.lathe([(.034, .16), (.042, .175), (.03, .20), (.012, .215)], 10, patch='tin', tone=.6)
            if not k.low: [k.tube([(s * .056, 0, .02), (s * .06, 0, .10), (s * .05, 0, .18)], .004, 4) for s in (-1, 1)]; k.tube([(-.05, 0, .17), (-.03, 0, .25), (0, 0, .28), (.03, 0, .25), (.05, 0, .17)], .003, 4); k.tube([(0, 0, .28), (0, 0, .28 + hook)], .003, 4)
    def wheel(k, r, c, axis=(1, 0, 0), spokes=12, width=.055, hub=.10, dish=.03, kind='brown', tone=None):
        """spoked wagon wheel with iron tyre, felloes, turned spokes and hub; axis points outwards"""
        c, d = V(c), unit(axis); x = unit(np.cross(d, Z)); y = np.cross(d, x); rim = .075; n = spokes * 2; A = lambda a: x * math.cos(a) + y * math.sin(a); t0 = tone if tone is not None else (.9, .9, .9)
        seg = 13 if k.low else n * 2; an = np.linspace(0, 2 * np.pi, seg + 1); ri, ro = r - rim, r - .012
        ring = lambda rr, o: np.array([c + A(a) * rr + d * o for a in an]); v0, v1 = k.strip(kind, 1, 30); U = an * r / 4 + .05; uv = lambda a, b: np.stack([np.stack([U, U * 0 + a], 1), np.stack([U, U * 0 + b], 1)]); rad = np.array([A(a) for a in an]); dd = np.repeat(d[None], seg + 1, 0); hw = width / 2; jt = np.array([1. - .0 * (i % 4 == 0) for i in range(seg + 1)])[None, :, None] * np.ones((2, 1, 3)) * np.broadcast_to(t0, 3)
        for s in (-1, 1): k.grid([ring(ri, s * hw), ring(ro, s * hw)], uv(v0, v1), jt, d * s, np.stack([dd * s * .9 - rad * .43, dd * s * .9 + rad * .2]))
        k.grid([ring(ri, -hw), ring(ri, hw)], uv(v0, v1), np.broadcast_to(t0, 3) * .85, N=np.stack([-rad, -rad]))
        i0, i1 = k.strip('iron', 0, 10); tw = hw + .004
        for a, b, na in ((ring(ro - .004, -tw), ring(r, -tw), -dd), (ring(ro - .004, tw), ring(r, tw), dd), (ring(r, -tw), ring(r, tw), rad)): k.grid([a, b], uv(i0, i0 + (i1 - i0) * .4), 1., N=np.stack([na, na]))
        if not k.low:       # joints of the felloes: small iron clips
            for i in range(spokes // 2): a = 2 * math.pi * (i + .25) / (spokes / 2); q = c + A(a) * (r - .045) + d * (hw + .001); k.strap([q - A(a) * .03, q + A(a) * .03], .03, d, .004, .8)
        for i in range(spokes):      # staggered in the hub, oval
            a = 2 * math.pi * i / spokes; g = dish * (1 if i % 2 else -.4); p0 = c + A(a) * hub * .8 + d * g; p1 = c + A(a) * (ri + .008)
            if k.low: k.board(p0, p1, .042, .01, d, 'brown', tone=t0, back=True, sides=False, ends=False, seg=1, rag=0, bow=0)
            else: L = p1 - p0; k.spoke(p0, p0 + L * .3, p1, .024, .016, t0)
        if k.low: k.lathe([(hub * .7, -.12), (hub, 0), (hub * .5, .17), (.001, .175)], 10, 'brown', axis=d, c=c, tone=.8); return
        k.lathe([(.03, -.125), (hub * .70, -.12), (hub * .70, -.12), (hub * .95, -.07), (hub, .0), (hub * .98, .06), (hub * .66, .10), (hub * .62, .135), (.040, .14)], 14, 'brown', axis=d, c=c, tone=np.broadcast_to(t0, 3) * .9)
        for z, q in ((.105, .70), (.055, 1.02), (-.065, 1.0)): k.lathe([(hub * q, z - .012), (hub * q + .006, z - .012), (hub * q + .006, z - .012), (hub * q + .006, z + .012), (hub * q + .006, z + .012), (hub * q, z + .012)], 14, 'iron', axis=d, c=c) if not k.low else None
        k.lathe([(.044, .135), (.042, .165), (.028, .183), (.001, .185)], 8, 'iron', axis=d, c=c)
    def spoke(k, a, m, b, r0, r1, tone): 
        d = unit(b - a); x = unit(np.cross(d, V(1, 0, 0) if abs(d[0]) < .9 else V(0, 1, 0))); y = np.cross(d, x); an = np.linspace(0, 2 * np.pi, 7); P = np.array([p + (x * np.cos(an)[:, None] * 1.25 + y * np.sin(an)[:, None]) * r for p, r in ((a, r0), (m, r0 * 1.05), (b, r1))]); N = np.array([x * np.cos(an)[:, None] + y * np.sin(an)[:, None]] * 3); v0, v1 = k.strip('brown', None, 20); L = np.linalg.norm(b - a); u = k.q.randrange(4) / 4 + .05; k.grid(P, np.stack([np.broadcast_to(np.array([u, u + L * .3 / 4, u + L / 4])[:, None], P.shape[:2]), np.broadcast_to(v0 + (v1 - v0) * np.linspace(0, 1, 7), P.shape[:2])], -1), np.broadcast_to(tone, 3) * k.u(.85, 1.), N=N)
    def canvas(k, P, tone=1., out=None, both=True, u0=None, turn_=False, scale=1.):
        """cloth over a sheet of points (rows along the strips); sewn from lanes of 75 cm"""
        P = np.asarray(P, 'f8'); r, c = P.shape[:2]; lu = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.mean(0), axis=0), axis=1))]); lv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))]); a_, b_ = k.strip('canvas', 0, 3); u0 = k.q.random() if u0 is None else u0
        if turn_: lu, lv = lv, lu
        t = lambda l: a_ + (b_ - a_) * np.abs((l / (.75 * scale) + 1) % 2 - 1); UV = np.stack([np.broadcast_to((u0 + lu / 4 / scale)[:, None] if turn_ else u0 + lu / 4 / scale, (r, c)), np.broadcast_to(t(lv) if turn_ else t(lv)[:, None], (r, c))], -1); k.grid(P, UV, tone, out)
        if both: N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12; sg = 1 if N.reshape(-1, 3).mean(0) @ V(out) > 0 else -1; k.grid(P - N * sg * .004, UV, np.asarray(tone) * .75, -V(out))
