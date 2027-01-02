"""Textures of horse, rider and tack. Everything is a function of the place in 3D (straps, ropes and hair: of the place along the
strap), never of the UV map, so there are no visible seams. numpy only; every step runs in blocks on all processor cores."""
import os, numpy as np
from concurrent.futures import ThreadPoolExecutor
import horse_shape as HS, rider_shape as RS
from horse_field import V, Skin, smooth
from horse_shape import HA, HN, POLL, head, head_coords, ear_frame

CORES = max(4, (os.cpu_count() or 8) - 2)


def blocks(fn, n, size=200000):
    """runs fn(slice) over n items in parallel and joins the results"""
    S = [slice(i, min(i + size, n)) for i in range(0, n, size)]
    with ThreadPoolExecutor(CORES) as ex: R = list(ex.map(fn, S))
    return tuple(np.concatenate([r[i] for r in R]) for i in range(len(R[0]))) if isinstance(R[0], tuple) else np.concatenate(R)


def unit(v): return v / np.maximum(np.sqrt((v * v).sum(-1, keepdims=True)), 1e-9)
def dot(a, b): return (a * b).sum(-1)


# ---- noise from repeating 3D tables ----
def table(n, blur, seed):
    """smooth noise, mean 0, spread 1, repeats after n cells"""
    r = np.random.default_rng(seed).standard_normal((n, n, n)).astype('f4'); k = np.fft.fftfreq(n); kz = np.fft.rfftfreq(n); K = k[:, None, None] ** 2 + k[None, :, None] ** 2 + kz[None, None, :] ** 2
    r = np.fft.irfftn(np.fft.rfftn(r) * np.exp(-2 * (np.pi * blur) ** 2 * K), s=(n, n, n)).astype('f4'); return (r - r.mean()) / r.std()


class Noise:
    def __init__(s): s.fine = table(256, .85, 1); s.soft = table(128, 1.1, 2); s.soft2 = table(128, 1.1, 3)

    def near(s, T, Q):
        i = np.floor(Q).astype('i4') & (T.shape[0] - 1); return T[i[:, 0], i[:, 1], i[:, 2]]

    def lin(s, T, Q):
        f = np.floor(Q); t = (Q - f).astype('f4'); t = t * t * (3 - 2 * t); i = f.astype('i4'); m = T.shape[0] - 1; out = 0
        for c in range(8):
            o = [(c >> j) & 1 for j in range(3)]; w = 1
            for j in range(3): w = w * (t[:, j] if o[j] else 1 - t[:, j])
            out = out + T[(i[:, 0] + o[0]) & m, (i[:, 1] + o[1]) & m, (i[:, 2] + o[2]) & m] * w
        return out

    def fbm(s, P, size, octaves=3, second=False, gain=.5):
        """smooth noise with lumps of about `size` metres"""
        T = s.soft2 if second else s.soft; out = 0; a = 1; n = 0
        for o in range(octaves): out = out + a * s.lin(T, P * (2.6 * 2 ** o / size) + 17.3 * o); n += a * a; a *= gain
        return out / np.sqrt(n)


def strands(no, P, D, B, cell, length, shift=0.):
    """noise smeared along the hair direction: single hairs. One sample per layer of noise cells, so that the
    pattern does not change along a hair (evenly spaced samples give ladder ripples). B = how the direction
    bends per metre, with the skin and with the coat."""
    Q = P / cell + shift; S = D * (length / cell); K = .5 * B * (length * length / cell); k = np.abs(S).argmax(1)[:, None]; q = np.take_along_axis(Q, k, 1)[:, 0]; s = np.take_along_axis(S, k, 1)[:, 0]; g = np.sign(s) + (s == 0); s = np.where(np.abs(s) < 1, g, s); bend = np.take_along_axis(K, k, 1)[:, 0]
    first = np.floor(q - .62 * s); out = np.zeros(len(P), 'f4'); W = np.zeros(len(P), 'f4')
    for i in range(int(np.ceil(1.44 * length / cell)) + 1):
        layer = first + i * g + .5; t = (layer - q) / s; t = t - np.clip(bend * t * t / s, -.2, .2); w = np.exp(-((t - .1) / .36) ** 2).astype('f4'); X = Q + S * t[:, None] + K * (t * t)[:, None]; np.put_along_axis(X, k, layer[:, None], 1); out += w * no.near(no.fine, X); W += w * w
    return out / np.sqrt(W)


def worley(P, size, seed=5):
    """distance to the nearest and second nearest random point, in cells"""
    Q = P / size; B = np.floor(Q).astype('i4'); d1 = np.full(len(P), 9., 'f4'); d2 = d1.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                C = B + (a, b, c); h = (C[:, 0].astype('i8') * 73856093) ^ (C[:, 1].astype('i8') * 19349663) ^ (C[:, 2].astype('i8') * 83492791) ^ seed; j = np.stack([((h * m) % 1009) / 1009 for m in (7919, 104729, 1299709)], -1)
                d = np.sqrt((((C + .15 + .7 * j) - Q) ** 2).sum(1)).astype('f4'); n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); d1 = np.where(n, d, d1)
    return d1, d2


def lin(c): c = np.array(c, 'f4') / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(l): return np.where(l < .0031308, l * 12.92, 1.055 * np.clip(l, 0, None) ** (1 / 2.4) - .055)


def spots(no, P, cell, keep, rough, seed):
    """irregular flecks: 1 inside"""
    Q = P + np.stack([no.fbm(P + k, cell * .9, 2, k > 1) for k in (0., 1.3, 2.9)], -1) * cell * rough; C = np.floor(Q / cell).astype('i4'); best = np.full(len(P), 9., 'f4')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                K = C + (a, b, c); h = (K[:, 0].astype('i8') * 73856093) ^ (K[:, 1].astype('i8') * 19349663) ^ (K[:, 2].astype('i8') * 83492791) ^ seed; r = [((h * m) % 1009) / 1009 for m in (7919, 104729, 1299709, 15485863, 32452843)]
                on = r[3] < keep; d = np.sqrt((((K + .2 + .6 * np.stack(r[:3], -1)) * cell - Q) ** 2).sum(1)) / (cell * (.16 + .42 * r[4] ** 2)); best = np.where(on, np.minimum(best, d), best)
    return best


# ---------------------------------------------------------------- where is what on the horse
LOOKS = {
    'rider': {'': dict(coat='bay', shirt=(120, 130, 140), stripe=None, vest=(66, 48, 36), chaps=(130, 94, 66), jean=(64, 67, 76), hat=(168, 140, 104), band=(62, 40, 26), bandana=(146, 34, 28), blanket=((138, 40, 30), (222, 204, 168), (34, 34, 44)), saddle=(122, 70, 38), strap=(74, 43, 26), glove=(182, 142, 88), boot=(70, 43, 28), bedroll=(122, 118, 100), hair=(66, 44, 30)),
              '-buckskin': dict(coat='buckskin', shirt=(214, 204, 184), stripe=(120, 84, 70), vest=(44, 42, 42), chaps=(88, 56, 36), jean=(70, 64, 56), hat=(70, 54, 44), band=(150, 108, 62), bandana=(38, 62, 104), blanket=((44, 74, 92), (222, 206, 172), (160, 62, 36)), saddle=(92, 52, 30), strap=(58, 34, 22), glove=(140, 100, 62), boot=(44, 32, 26), bedroll=(132, 92, 60), hair=(42, 32, 26)),
              '-dark': dict(coat='dark', shirt=(150, 66, 50), stripe=(46, 36, 38), vest=(146, 122, 88), chaps=(156, 126, 90), jean=(58, 61, 70), hat=(196, 182, 156), band=(50, 36, 28), bandana=(206, 164, 62), blanket=((190, 172, 138), (120, 42, 34), (40, 42, 48)), saddle=(124, 82, 54), strap=(90, 52, 30), glove=(196, 160, 108), boot=(92, 56, 34), bedroll=(84, 92, 104), hair=(120, 104, 88))},
    'draft': {'': dict(coat='sorrel', strap=(44, 30, 24), collar=(52, 34, 26), wood=(122, 44, 30)), '-grey': dict(coat='grey', strap=(62, 38, 24), collar=(40, 30, 27), wood=(70, 82, 64))}}
COATS = dict(bay=dict(body=(106, 60, 36), dark=(62, 33, 22), light=(146, 96, 62), mane=(25, 19, 17), point=(26, 19, 17), nose=(40, 31, 29), point_at=.60, star=.55, sock=(0, .22, 0, 0)),
             buckskin=dict(body=(190, 148, 92), dark=(150, 108, 64), light=(216, 184, 136), mane=(32, 24, 20), point=(36, 27, 22), nose=(44, 36, 34), point_at=.56, star=0, sock=(0, 0, 0, 0)),
             dark=dict(body=(50, 33, 25), dark=(25, 18, 16), light=(88, 54, 34), mane=(20, 16, 15), point=(24, 18, 16), nose=(44, 36, 35), point_at=.45, star=1., sock=(.30, .36, .24, .33)),
             sorrel=dict(body=(146, 80, 40), dark=(104, 52, 27), light=(190, 130, 80), mane=(208, 176, 128), point=(150, 90, 50), nose=(150, 108, 96), point_at=.0, star=1.1, sock=(.42, .48, .40, .50)),
             grey=dict(body=(142, 140, 138), dark=(86, 84, 86), light=(190, 187, 181), mane=(188, 182, 172), point=(60, 57, 58), nose=(52, 46, 46), point_at=.55, star=0, sock=(0, 0, 0, 0)))
RIDER_SKIN, WHITE, DUST = (190, 132, 100), (228, 220, 206), (150, 124, 92)


def zone(P, I):
    """masks per point of the hide: P in x f z, I island names"""
    x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); m = {}; isin = lambda *a: np.isin(I, a); hd = isin('head'); ears = isin('earf', 'earb'); leg = isin('foreo', 'forei', 'fores', 'hindo', 'hindi', 'hinds')
    a = np.sqrt((hx / .062) ** 2 + ((h - .552) / .060) ** 2 + ((d + .035) / .075) ** 2); m['nose'] = hd * smooth((1.05 - a) / .30); m['muzzle'] = hd * smooth((h - .36) / .14)
    m['nostril'] = hd * smooth((1. - np.sqrt(((hx - .038) / .020) ** 2 + ((h - .520) / .024) ** 2 + ((d + .008) / .024) ** 2)) / .4); m['lip'] = hd * smooth((h - .42) / .04) * np.exp(-((d + .077) / .0060) ** 2)
    ec = head(*HS.EYE); q = np.stack([x, f, z], 1); r = np.linalg.norm(q - ec, axis=1); m['lid'] = hd * smooth((HS.EYE_R + .0062 - r) / .0035); m['eyering'] = hd * np.exp(-(np.maximum(r - .024, 0) / .016) ** 2)
    t = (q - head(*HS.EAR['base'])) @ ear_frame()[0] / HS.EAR['length']; m['ear'] = ears * 1.; m['earin'] = isin('earf') * smooth((t - .12) / .16); m['eart'] = np.clip(t, 0, 1); hz = np.zeros(len(P))
    for n, k in (('fore', isin('foreo', 'forei', 'fores')), ('hind', isin('hindo', 'hindi', 'hinds'))): hz = np.where(k, .074 + .42 * np.clip(f - HS.FOOT[n][1], -.065, .035) - z, hz)
    m['hoof'] = leg * smooth(hz / .003 + .5) * (z < .13); m['hoofz'] = hz; lw = np.where(leg, 1, (1 - hd) * (1 - ears) * smooth((x - .03) / .05) * np.maximum(smooth((.15 - np.abs(f - .40)) / .05), smooth((-.42 - f) / .07))); m['leg'] = lw * smooth((.84 - z) / .20)
    m['back'] = smooth((z - 1.34) / .10) * (f < .45) * (f > -.95); m['neck'] = smooth((f - .40) / .16) * (1 - hd) * (1 - ears); m['belly'] = (1 - lw) * smooth((.98 - z) / .12); m['head'] = np.maximum(hd, ears); m['x'] = x; return m


def fur_length(P, I, hide):
    """0 = bare; the short coat of a horse goes up to .4"""
    m = zone(P, I); bare = np.maximum.reduce([m['hoof'], m['lid'], m['nostril'], m['nose'] * .8, m['lip']]); l = .34 + .06 * np.maximum(m['belly'], m['neck']) - .10 * np.maximum(m['leg'], m['muzzle']) - .04 * m['ear']; return np.clip(l * (1 - bare), 0, .4) * hide


def flow(P, N, I, noise=None):
    """direction in which the hairs lie"""
    x, f, z = P[:, 0], P[:, 1], P[:, 2]; s = np.sign(x) + (x == 0); ax = np.abs(x); d = np.zeros_like(P); side = smooth(ax / .16); d[:, 1] = -1; d[:, 2] = -.15 - .55 * side * smooth((1.35 - z) / .35)
    def mix(w, v):
        nonlocal d; w = w[:, None]; d = d * (1 - w) + unit(v) * w
    vec = lambda a, b, c: np.stack([np.broadcast_to(a, x.shape), np.broadcast_to(b, x.shape), np.broadcast_to(c, x.shape)], -1).astype('f8'); hd = np.isin(I, ('head',)); ear = np.isin(I, ('earf', 'earb')); leg = np.isin(I, ('foreo', 'forei', 'fores', 'hindo', 'hindi', 'hinds'))
    mix(smooth((f - .35) / .3), vec(0, -.80, -.62)); mix(smooth((-.45 - f) / .25) * smooth((1.25 - z) / .3), vec(0, -.45, -1)); mix(np.maximum(leg * 1., smooth((.96 - z) / .22) * smooth((ax - .03) / .05) * ((np.abs(f - .40) < .16) | (f < -.45))), vec(0, -.10, -1))
    c = V(0, -.45, 1.02); v = P - c; r = np.sqrt(v[:, 1] ** 2 + v[:, 2] ** 2); mix(.8 * np.exp(-(r / .10) ** 2) * (ax > .12), np.stack([0 * r, v[:, 1] * .5 - v[:, 2], v[:, 2] * .5 + v[:, 1]], -1) + 1e-6)          # whorl on the flank
    v = P - head(0, .16, .06); cr = np.cross(N, v); r = np.sqrt((v * v).sum(1)); mix(hd * 1., unit(v) + unit(cr) * (.9 * np.exp(-(r / .05) ** 2) + .08)[:, None]); u, _, _ = ear_frame(); mix(ear * 1., np.stack([u[0] * s, np.full_like(x, u[1]), np.full_like(x, u[2])], -1))
    if noise is not None: a = .10 * noise.fbm(P, .07, 2) + .06 * noise.fbm(P, .018, 1, True); d = unit(d) + unit(np.cross(N, d)) * a[:, None]
    return unit(d - N * dot(N, d)[:, None])


# ---------------------------------------------------------------- materials
full = lambda c, n: np.broadcast_to(lin(c), (n, 3)).astype('f4').copy()
mixc = lambda a, b, w: a * (1 - np.clip(w, 0, 1)[:, None]) + b * np.clip(w, 0, 1)[:, None]
mixv = lambda a, b, w: a * (1 - np.clip(w, 0, 1)) + b * np.clip(w, 0, 1)
def line(P, pts):
    """distance to a line through points"""
    d = np.full(len(P), 9.)
    for a, b in zip(pts[:-1], pts[1:]): a, b = V(*a), V(*b); t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * (b - a), axis=1))
    return d


class T:
    """the texels of one material in one block"""
    def __init__(s, no, look, p, n, st, q, isl, edge, ao, name): s.no, s.k, s.p, s.n, s.s, s.t, s.piece, s.half, s.I, s.edge, s.ao, s.name = no, look, p, n, st[:, 0], st[:, 1], q[:, 0], q[:, 1], isl, edge, ao, name; s.N = len(p)
    def f(s, size, o=3, second=False): return s.no.fbm(s.p, size, o, second)
    def col(s, name): return full(s.k.get(name, (120, 90, 60)) if isinstance(name, str) else name, s.N)

    def leather(s, base, shine=.50, crease=1., wear=1.):
        d1, d2 = worley(s.p, .0024); H = .00010 * smooth((d2 - d1) / .35); a = s.f(.030, 3); cr = np.exp(-(a / .16) ** 2); b = s.f(.010, 2, True); cr2 = np.exp(-(b / .14) ** 2); H -= .00034 * crease * cr + .00016 * crease * cr2; big = s.f(.09, 3, True); c = s.col(base); c = c * (1 + .13 * big + .05 * b)[:, None]; c = mixc(c, c * .55, (.22 * cr + .07 * cr2) * crease)
        w = np.clip(s.edge * 2.2 + .12 * big, 0, 1) * wear; c = mixc(c, c * V(1.75, 1.60, 1.40) + .018, w * .75); c = mixc(c, c * .45, np.clip(-s.edge * 2.5, 0, .8)); return H, c, shine + .07 * big + .10 * w - .04 * cr

    def stitch(s, H, c, off=.0045, thread=(196, 170, 124)):
        """two rows of stitches along a strap, and a dark burnished edge"""
        if s.half.max() <= 0: return H, c
        e = s.half - np.abs(s.t); k = (s.half > .008) * smooth((.0012 - np.abs(e - off)) / .0008); dash = smooth((.33 - np.abs((s.s / .0062) % 1 - .5)) / .08); H = H - .00035 * k + .00075 * k * dash; c = mixc(c, c * .5, smooth((.0022 - e) / .002) * .6); return H, mixc(c, full(thread, s.N), k * dash * .75)

    def weave(s):
        """threads are finer than a texel: only their unevenness shows"""
        ax = np.abs(s.n); u = np.where(ax[:, 0] > ax[:, 1], s.p[:, 1], s.p[:, 0]); v = s.p[:, 2]; return .00003 * (s.no.lin(s.no.fine, s.p * V(700, 700, 90)) + s.no.lin(s.no.fine, s.p * V(90, 90, 700))), u, v

    def cloth(s, base, rough=.86, fade=1.):
        h, u, v = s.weave(); big = s.f(.12, 3); sm = s.f(.007, 2); c = s.col(base); c = c * (1 + .09 * big + .05 * sm)[:, None]; c = mixc(c, c * 1.35 + .02, np.clip(s.edge * 2.4, 0, 1) * .5 * fade); c = mixc(c, c * .68, np.clip(-s.edge * 1.4, 0, .7)); return h + .00012 * s.f(.014, 2) + .00003 * sm, c, np.full(s.N, rough) - .03 * big, u, v

    # ---- one method per material ----
    def blanket(s):
        a, b = s.k['blanket'][1:]; x, f, z = s.p.T; c = s.col(s.k['blanket'][0]); e = np.minimum(.345 - np.abs(f + .035), z - 1.10); dz = .010 * np.abs(((f if 1 else 0) / .045) % 2 - 1); dz = np.where(z - 1.10 < .345 - np.abs(f + .035), dz, .010 * np.abs((z / .045) % 2 - 1)); wob = .0008 * s.f(.02, 2); e = e + wob
        band = lambda lo, hi: smooth((e - lo) / .0014) * smooth((hi - e) / .0014); c = mixc(c, full(b, s.N), 1 - smooth((e - .009) / .0014)); c = mixc(c, full(a, s.N), band(.020, .030)); c = mixc(c, full(b, s.N), band(.030, .034)); c = mixc(c, full(a, s.N), band(.046 + dz, .052 + dz)); c = mixc(c, full(b, s.N), band(.070, .078)); c = mixc(c, full(a, s.N), band(.078, .082))
        yarn = np.sin(2 * np.pi * (z / .0052 + .25 * s.f(.03, 2))); tw = s.no.lin(s.no.soft, s.p * V(260, 260, 700)); H = .00045 * yarn + .00016 * tw + .0002 * s.f(.02, 2); c = c * (1 + .16 * yarn + .10 * tw + .08 * s.f(.10, 2))[:, None]; c = mixc(c, full(DUST, s.N), .12 + .10 * s.f(.15, 2)); return H, c, np.full(s.N, .94)

    def saddle(s):
        H, c, r = s.leather('saddle', .44); x, f, z = s.p.T; ax = np.abs(x); m = smooth((1.455 - z) / .012) * smooth((ax - .10) / .03) * (s.I == 'saddle'); q = .0095; a, b = f / q, z / q; par = (np.floor(a) + np.floor(b)) % 2; u, v = a % 1, b % 1; w = np.where(par > .5, u, v); cr = np.where(par > .5, v, u); st = np.abs(np.sin(np.pi * 3 * w)) ** .5 * smooth(np.minimum(cr, 1 - cr) / .10); H = H + m * .00034 * (st - .7); c = mixc(c, c * .58, m * (1 - st) * .75)
        k = (s.I == 'horn') * smooth((1.655 - z) / .004) * smooth((z - 1.598) / .004); wr = np.sin(2 * np.pi * z / .0058); H += k * .0006 * wr; c = mixc(c, full((150, 118, 80), s.N) * (1 + .22 * wr)[:, None], k * .8); seat = np.exp(-((f + .05) / .11) ** 2 - (x / .10) ** 2) * (z > 1.48); c = mixc(c, c * 1.18, seat * .5); r = mixv(r, .33, seat * .6)
        if s.I[0] is not None: fe = np.char.startswith(s.I.astype(str), 'fender'); H2, c2 = s.stitch(H, c, .007); H = np.where(fe, H2, H); c = np.where(fe[:, None], c2, c)
        return H, c, r

    def strap(s): H, c, r = s.leather('strap', .47, .6); H, c = s.stitch(H, c); return H + .0003 * smooth((s.half - np.abs(s.t)) / .004) * (s.half > 0), c, r

    def shirt(s, soft=False):
        H, c, r, u, v = s.cloth('shirt'); x, f, z = s.p.T; ax = np.abs(x); d = unit(RS.ELBOW - RS.SHOULDER); e = unit(RS.WRIST - RS.ELBOW); q = np.stack([ax, f, z], 1); up = ((q - RS.SHOULDER) @ d > -.02) & (ax > .12); lo = (q - RS.ELBOW) @ e > .0; a = np.where(lo & (ax < RS.ELBOW[0] + .06) & (f > RS.ELBOW[1]), (q - RS.ELBOW) @ e, np.where(up, (q - RS.SHOULDER) @ d, z)); fa = lo & (ax < RS.ELBOW[0] + .06) & (f > RS.ELBOW[1]); ang = []
        for o, g in ((RS.SHOULDER, d), (RS.ELBOW, e)): i1 = unit(np.cross(g, V(1, 0, 0))); i2 = np.cross(g, i1); w = q - o; ang.append(np.arctan2(w @ i1, w @ i2) * .0525)          # round the sleeve
        b = np.where(fa, ang[1], np.where(up, ang[0], ax))
        if s.k.get('stripe'):
            st = full(s.k['stripe'], s.N)
            if s.k['coat'] == 'dark': g = lambda t: smooth((.28 - np.abs((t / .034) % 1 - .5)) / .05); c = mixc(c, st, .62 * g(a)); c = mixc(c, st, .62 * g(b)); c = mixc(c, full((206, 190, 160), s.N), .5 * smooth((.035 - np.abs((a / .034 + .5) % 1 - .5)) / .02))
            else: c = mixc(c, st, .75 * smooth((.10 - np.abs((b / .01099) % 1 - .5)) / .05))
        pl = (ax < .05) * (f > 0); H += .0004 * pl * smooth((.0135 - ax) / .001); c = mixc(c, c * .6, pl * np.exp(-((ax - .0145) / .0009) ** 2)); k = (z - 1.70) / .062; bt = pl * smooth((.0052 - np.hypot(x, ((k + .5) % 1 - .5) * .062)) / .0008); H += .0010 * bt; c = mixc(c, full((226, 214, 190), s.N), bt); return H, c, mixv(r, .4, bt)

    def vest(s):
        H, c, r, u, v = s.cloth('vest', .80); x, f, z = s.p.T; ax = np.abs(x); op = ax - (.016 + .105 * smooth((z - 1.845) / .225)); fr = f > 0; c = mixc(c, c * .55, fr * np.exp(-((op - .0065) / .0009) ** 2)); H -= .0003 * fr * np.exp(-((op - .0065) / .0009) ** 2); k = (z - 1.700) / .040; on = fr * (z > 1.69) * (z < 1.85)
        bt = on * (x > 0) * smooth((.0058 - np.hypot(op - .0085, ((k + .5) % 1 - .5) * .040)) / .0008); H += .0012 * bt; c = mixc(c, full((150, 116, 66), s.N), bt); back = (1 - fr) * smooth(.5); c = mixc(c, c * 1.12, back); return H, c, mixv(r, .38, bt)

    def legs(s):
        x, f, z = s.p.T; ax = np.abs(x); H, c, r = s.leather('chaps', .62, 1., .35 * smooth((1.56 - z) / .06)); top = 1.645 - .30 * np.maximum(.17 - ax, 0) - .55 * np.maximum(-.02 - f, 0) - .20 * np.maximum(f - .02, 0) * (ax < .12); Hj, cj, rj, u, v = s.cloth('jean', .84); j = np.maximum(smooth((z - top) / .002), smooth((.030 - ax) / .002)); H, c, r = mixv(H, Hj, j), mixc(c, cj, j), mixv(r, rj, j)
        e = np.minimum(top - z, (ax - .030) * 2); k = (1 - j) * np.exp(-((e - .007) / .0009) ** 2); H -= .0003 * k; c = mixc(c, c * .5, k * .7); bz = z - 1.652 + .10 * f; on = (z > 1.60) * 1.; Hs, cs, rs = T(s.no, s.k, s.p, s.n, np.zeros((s.N, 2)), np.zeros((s.N, 2)), s.I, s.edge, s.ao, s.name).shirt(); ab = on * smooth((bz - .019) / .0015); H, c, r = mixv(H, Hs, ab), mixc(c, cs, ab), mixv(r, rs, ab)
        b = on * smooth((.0195 - np.abs(bz)) / .0015); Hb, cb, rb = s.leather('strap', .50, .5, .15); bu = b * (f > 0) * smooth((.030 - ax) / .0015); ring = np.maximum(ax / .030, np.abs(bz) / .0195); cb = mixc(cb, full((178, 148, 84), s.N) * (.75 + .35 * (ring > .78))[:, None], bu); Hb += bu * .0008 * (ring > .78); rb = mixv(rb, .32, bu); H, c, r = mixv(H, Hb, b), mixc(c, cb, b), mixv(r, rb, b)
        q = np.stack([ax, f, z], 1); o = unit(V(1, -.35, .35))
        for A, B, ts in ((RS.HIP, RS.KNEE, (.45, .75)), (RS.KNEE, RS.ANKLE, (.12, .36, .60, .84))):
            for t in ts:
                C = A * (1 - t) + B * t; a = unit(B - A); w = q - C; w = w - (w @ a)[:, None] * 0; n = unit(o - a * (o @ a)); g = np.linalg.norm(w - (w @ n)[:, None] * n, axis=1); k = (w @ n > 0) * smooth((.0112 - g) / .001) * (1 - j); c = mixc(c, c * .4, (w @ n > 0) * np.exp(-((g - .0118) / .0012) ** 2) * .7 * (1 - j)); c = mixc(c, full((150, 140, 122), s.N) * (.45 + .75 * np.cos(g * 760) ** 2)[:, None], k); H += k * (.0016 - 11 * g * g); r = mixv(r, .33, k)
        du = smooth((1.05 - z) / .25) * (.35 + .25 * s.f(.06, 2)); return H, mixc(c, full(DUST, s.N), du * .5), mixv(r, .85, du)

    def chaps(s): H, c, r = s.leather('chaps', .66, 1.0, .6); z = s.p[:, 2]; c = mixc(c, c * 1.25, .5 * (s.I == 'wing_back')); H, c = s.stitch(H, c, .008, (92, 62, 40)); du = smooth((1.05 - z) / .25) * (.3 + .2 * s.f(.06, 2)); return H, mixc(c, full(DUST, s.N), du * .5), r
    def boot(s):
        H, c, r = s.leather('boot', .36, .8); x, f, z = s.p.T; so = smooth((.7285 - z) / .001); c = mixc(c, full((34, 24, 19), s.N), so); wl = np.exp(-((z - .7305) / .0011) ** 2); c = mixc(c, full((150, 116, 76), s.N), wl * .5 * ((f / .005) % 1 < .6)); du = np.clip(.30 + .25 * s.f(.03, 3) + .25 * so - .2 * np.clip(s.n[:, 2], 0, 1), 0, .7); return H, mixc(c, full(DUST, s.N), du * .45), mixv(r, .8, du)
    def glove(s): H, c, r = s.leather('glove', .76, .9, .5); g = s.f(.012, 2); c = c * (1 + .06 * g)[:, None]; pal = (s.I == 'glovei') * .25; return H, mixc(c, c * .5, pal + .1), r

    def face(s):
        x, f, z = s.p.T; ax = np.abs(x); q = np.stack([ax, f, z], 1); d1, d2 = worley(s.p, .0016); H = .00004 * smooth((d2 - d1) / .3) + .00007 * s.f(.006, 2); c = s.col(RIDER_SKIN); m = s.f(.030, 3); c = c * (1 + .06 * m + .03 * s.f(.005, 2))[:, None]; r = np.full(s.N, .52) + .05 * m; hot = np.exp(-(line(q, [(0, .158, 2.241), (0, .140, 2.27)]) / .014) ** 2) * .8 + np.exp(-(np.linalg.norm(q - V(.046, .100, 2.250), axis=1) / .020) ** 2) * .7 + np.exp(-(np.linalg.norm(q - V(.070, .018, 2.262), axis=1) / .034) ** 2) * .6 * (ax > .066) + .45 * smooth((2.17 - z) / .03); c = mixc(c, full((168, 84, 62), s.N), hot * .55)
        strand = s.no.lin(s.no.fine, s.p * V(900, 900, 90)); sc = s.no.near(s.no.fine, s.p * 1500); st = smooth((2.243 - z) / .022) * smooth((f - .012) / .03) * smooth((z - 2.145) / .03); side = smooth((.017 - np.abs(f - .040 - (z - 2.25) * .12)) / .008) * (ax > .05) * smooth((2.33 - z) / .02) * smooth((z - 2.222) / .02) * .9; hr = full(s.k['hair'], s.N); c = mixc(c, hr * .8, np.maximum(st * (.30 + .10 * sc), side * (.92 + .10 * strand))); H += .00005 * sc * st
        hf = smooth((.040 - f) / .012) * smooth((z - 2.165) / .012) * smooth((f * -1 + .05 + (z - 2.24) * .25) / .014) * np.where(ax > .055, smooth((np.sqrt(((f - .018) / .027) ** 2 + ((z - 2.262) / .038) ** 2) - .95) / .20), 1); hf = np.clip(hf + .25 * strand * (hf > .05), 0, 1); c = mixc(c, hr * (1 + .30 * strand)[:, None], hf * .96); H += hf * .00035 * strand; r = mixv(r, .62, hf)
        b = line(q, [(.014, .134, 2.2935), (.024, .130, 2.2990), (.044, .114, 2.2965), (.058, .094, 2.2885)]); bm = smooth((.0068 - b + .0010 * strand) / .003); hs = s.no.lin(s.no.fine, s.p * V(160, 1100, 1100)); c = mixc(c, hr * (.85 + .25 * hs)[:, None], bm * .86); H += bm * .0003 * hs
        mu = line(q, [(.002, .1475, 2.2240), (.012, .1470, 2.2215), (.024, .1385, 2.2135), (.031, .1285, 2.2015), (.033, .1220, 2.1900)]); mm = smooth((.0100 - mu + .0008 * strand) / .0025) * (z < 2.2325); c = mixc(c, hr * (1.05 + .42 * strand)[:, None], mm); H += mm * .0004 * strand; r = mixv(r, .62, np.maximum(bm, mm))
        lp = np.exp(-((z - 2.2030) / .0042) ** 2 - (x / .018) ** 2) * (f > .125) * (1 - mm); c = mixc(c, full((150, 78, 64), s.N), lp * .75); fold = np.exp(-((z - 2.2085) / .0013) ** 2) * (ax < .026) * (f > .122); c = mixc(c, full((52, 24, 20), s.N), fold * .8 * (1 - mm))
        M3 = np.array([[.93, .36, -.06], [-.36, .92, .16], [.02, -.15, .99]]); w = (q - V(.0700, .016, 2.262)) @ M3.T; er = np.sqrt((w[:, 1] / .0185) ** 2 + (w[:, 2] / .0310) ** 2); on = (ax > .062) * (w[:, 0] > .001) * (er < 1.15); c = mixc(c, c * V(.50, .36, .32), on * (.75 * np.exp(-((er - .62) / .13) ** 2) * smooth((w[:, 1] + .012) / .01 * -1 + 1.6) + .85 * smooth((.34 - er) / .15)))
        ec = V(.0315, .1060, 2.2805); w = q - ec; er = np.linalg.norm(w, axis=1); ey = smooth((.01215 - er) / .0005) * (f > .104); lid = np.exp(-(np.abs(er - .0135) / .0016) ** 2) * (f > .100) * (1 - ey); c = mixc(c, full((64, 34, 26), s.N), lid * .75); e = np.hypot(w[:, 0], w[:, 2] + .0008); ce = full((132, 116, 104), s.N); ce = mixc(ce, full((72, 50, 34), s.N), smooth((.0060 - e) / .0006)); ce = mixc(ce, full((30, 32, 34), s.N), np.exp(-((e - .0058) / .0006) ** 2) * .7); ce = mixc(ce, full((8, 8, 9), s.N), smooth((.0025 - e) / .0005)); ce = mixc(ce, ce * .35, smooth((w[:, 2] - .0005) / .002) * .8); lz = np.maximum(smooth((w[:, 2] - .0026) / .0006), smooth((-.0040 - w[:, 2]) / .0006)); ce = mixc(ce, c * .62, lz); ce = mixc(ce, full((30, 18, 15), s.N), np.exp(-((w[:, 2] - .0026) / .0006) ** 2) * .9); c = mixc(c, ce, ey); r = mixv(r, .10, ey); return H * (1 - ey), c, r

    def bandana(s):
        H, c, r, u, v = s.cloth('bandana', .82, .6); d1, d2 = worley(s.p, .020, 9); w = full((226, 216, 196), s.N); c = mixc(c, w, .85 * smooth((.15 - d1) / .03)); c = mixc(c, w, .7 * smooth((.028 - np.abs(d1 - .27)) / .015) * (s.no.lin(s.no.soft, s.p * 420) > 0)); return H, c, r
    def felt(s):
        a = s.f(.0022, 2); b = s.f(.05, 3); x, f, z = s.p.T; c = s.col('hat') * (1 + .07 * b + .05 * a)[:, None]; H = .00006 * a; zb = z - 2.327 + .087 * (f - .026); sw = np.exp(-((zb - .030) / .012) ** 2) * (s.I == 'hat_crown') * np.clip(.5 + .4 * b, 0, 1); c = mixc(c, c * .50, sw * .8); c = mixc(c, c * .78, (s.I == 'hat_under') * .6); c = mixc(c, full(DUST, s.N), .20 * smooth(b) * (s.I != 'hat_under')); rad = np.hypot(x / .158, (f - .026) / .19); c = mixc(c, c * .6, (s.I == 'hat_brim') * smooth((rad - .985) / .02) * .5); r = np.full(s.N, .93)
        k = (s.I == 'hat_band') * 1.; an = np.arctan2(x, f - .026); br = np.sin(an * 60) * np.cos((zb) / .0035); c = mixc(c, s.col('band') * (1 + .30 * br)[:, None], k); return H + k * .0005 * br, c, mixv(r, .55, k)

    def rope(s): a = s.t / .0062; w = np.sin(3 * a + 2 * np.pi * s.s / .030); fi = s.no.lin(s.no.fine, np.stack([(a * .0062 + s.s * .35) * 1100, s.s * 90, s.piece * 9], -1)); c = full((178, 150, 102), s.N) * (1 + .26 * w + .10 * fi + .08 * s.f(.05, 2))[:, None]; return .0008 * w + .0001 * fi, c, np.full(s.N, .88)
    def cord(s): w = np.abs(np.sin(np.pi * s.t / .0066)); k = np.sin(2 * np.pi * (s.s / .0055 + np.sign(np.sin(np.pi * s.t / .0066)) * s.t * 110)); c = full((196, 180, 146), s.N) * (.55 + .5 * w + .10 * k + .08 * s.f(.04, 2))[:, None]; bar = smooth((.010 - np.abs((s.s / .14) % 1 - .5) * .14) / .002); return .0009 * w + .0002 * k, mixc(c, full((110, 52, 38), s.N) * (.6 + .5 * w)[:, None], bar * .8), np.full(s.N, .9)
    def metal(s, c=(150, 148, 144)): a = s.f(.012, 3); b = s.f(.003, 2); k = full(c, s.N) * (1 + .12 * a)[:, None]; k = mixc(k, k * .30, np.clip(.55 - s.ao + .12 * a, 0, .8)); return .00005 * b, k, .36 + .07 * a
    def brass(s): return s.metal((186, 142, 72))
    def wood(s, base='wood'): g = s.no.fbm(np.stack([s.p[:, 0] * 9, s.p[:, 1] * 9, s.p[:, 2]], -1), .05, 4); c = s.col(base) * (1 + .18 * g)[:, None]; w = np.clip(s.edge * 2 + .15 * g, 0, 1); return .00015 * g, mixc(c, full((150, 116, 80), s.N), w * .55), .48 + .08 * g
    def stirrup(s): H, c, r = s.wood((134, 92, 56)); z, f = s.p[:, 2], s.p[:, 1]; k = smooth((.726 - z) / .003) * 1. + smooth((z - .862) / .003); Hl, cl, rl = s.leather('strap', .5); return mixv(H, Hl, k), mixc(c, cl, k), mixv(r, rl, k)
    def collar(s):
        H, c, r = s.leather('collar', .42, 1.1); H, c = s.stitch(H, c, .010); return H, c, r
    def bedroll(s):
        H, c, r, u, v = s.cloth('bedroll', .92); x, f, z = s.p.T; ax = np.abs(x); c = c * (1 + .10 * s.f(.004, 2))[:, None]; st = smooth((.008 - np.abs(ax - .245)) / .001) + smooth((.003 - np.abs(ax - .262)) / .001); c = mixc(c, c * .35, st * .8); e = s.I == 'end'; rr = np.hypot(f + .298, (z - 1.405) * 1.25); an = np.arctan2(z - 1.405, f + .298); sp = np.sin(2 * np.pi * rr / .0105 + an); H = H + e * .0009 * sp; return H, mixc(c, c * .35, e * smooth((-sp - .2) / .6)), r
    def holster(s): H, c, r = s.leather('strap', .44); g = s.I == 'grip'; Hw, cw, rw = s.wood((70, 40, 26)); k = g * 1.; return mixv(H, Hw, k), mixc(c, cw, k), mixv(r, rw * .8, k)

    def hair(s):
        c = s.col(COATS[s.k['coat']]['mane']); pc = (s.piece * 7.31) % 64; q = lambda a, b, k=0.: s.no.lin(s.no.fine, np.stack([s.t / a + k, s.s / b, pc + 0 * s.t], -1)); fine = q(.00085, .05); mid = q(.0022, .09, 40.); big = q(.0065, .16, 80.); H = .00042 * fine + .0007 * mid + .0010 * big; k = np.clip(1 + .24 * fine + .24 * mid + .22 * big, .30, 2.); c = c * k[:, None]; tip = smooth((s.s - .25) / .5); sun = lin((110, 76, 50)) if lin(COATS[s.k['coat']]['mane']).mean() < .1 else lin((226, 204, 166)); c = mixc(c, sun * k[:, None], .05 + .16 * tip * np.clip(.5 + .5 * big, 0, 1)); return H, c, .50 - .05 * fine - .04 * mid

    def eye(s):
        q = np.abs(s.p) * V(1, 0, 0) + s.p * V(0, 1, 1) - head(*HS.EYE); ax = unit(V(1, .10, .05)); q = unit(q); fw = unit(V(0, 1, 0) - ax * ax[1]); up = np.cross(ax, fw); up = up * np.sign(up[2]); a, b = q @ fw, q @ up; a, b = a * .80 - b * .60, b * .80 + a * .60; rr = np.sqrt(a * a + b * b); an = np.arctan2(b, a); st = s.no.lin(s.no.soft, np.stack([an * 16, rr * 4, rr * 0], -1))
        v = mixc(full((58, 34, 20), s.N), full((24, 14, 10), s.N), smooth((rr - .30) / .34) + .22 * st); v = mixc(v, full((5, 5, 8), s.N), smooth((1.04 - np.sqrt((a / .50) ** 2 + (b / .30) ** 2)) / .09)); v = mixc(v, full((40, 32, 30), s.N), smooth((rr - .70) / .05) * .8); v = mixc(v, full((38, 29, 26), s.N), smooth((rr - .84) / .08)); return np.zeros(s.N), v, np.full(s.N, .06)


def hide(no, look, p, n, I, m, fine, clump, ao, fur, edge):
    """coat of the horse"""
    K = COATS[look['coat']]; N = len(p); x, f, z = p.T; ax = np.abs(x); hx, h, d = head_coords(p); Q = p + (fine * .6 + clump * .8)[:, None] * flow(p, n, I) * .005; F = lambda s, o=3, k=False: no.fbm(p, s, o, k); big, mid, sm = F(.45, 2), F(.10, 3, True), F(.022, 2); col = lambda c: full(c, N)
    c = col(K['body']); c = mixc(c, col(K['dark']), .20 + .20 * big + .10 * mid + .45 * m['back'] * smooth((z - 1.40) / .06) + .35 * m['neck'] * smooth((1.35 - z) / .2)); c = mixc(c, col(K['light']), .70 * m['belly'] + .35 * smooth((-.50 - f) / .15) * smooth((1.12 - z) / .2) * (1 - m['leg']) + .35 * np.exp(-((f + .43) / .09) ** 2 - ((z - 1.02) / .12) ** 2) + .10 * np.clip(mid, 0, 1))
    sp = spots(no, p, .055, .80, .35, 77); ring = smooth((sp - .7) / .5); rump = np.clip(smooth((-.20 - f) / .25) + .5 * m['belly'] + .3 * (np.abs(f - .35) < .25), 0, 1) * (1 - m['leg']) * (1 - m['head'])
    if look['coat'] == 'grey': c = mixc(c, col(K['light']), (1 - ring) * np.clip(rump + .35 * (1 - m['head']), 0, 1) * .8); c = mixc(c, col(K['light']), .55 * m['head'] + .4 * m['neck'])
    else: c = c * (1 + .10 * rump * (.5 - ring))[:, None]
    if K['point_at'] > 0: pt = np.maximum.reduce([m['leg'] * smooth((K['point_at'] + .04 * mid - z) / .22) * .95, .70 * m['muzzle'], m['ear'] * smooth((m['eart'] - .55) / .4) * .85, .35 * m['eyering'], .8 * (look['coat'] == 'buckskin') * m['back'] * smooth((.022 - ax) / .012)]); c = mixc(c, col(K['point']), pt)
    c = mixc(c, col(K['mane']), smooth((-.835 - f) / .03) * (ax < .05) * (z > 1.24) * (m['leg'] < .3)); wh = col(WHITE) * (1 + .05 * mid)[:, None]; n2 = no.fbm(Q, .05, 2); hd = (I == 'head') * (d > -.06) * 1.; qx = np.abs(Q[:, 0])
    if K['star'] >= 1: w = hd * smooth((.021 + .012 * np.cos(h * 9) + .006 * n2 + .014 * smooth((h - .42) / .08) - qx) / .004) * smooth((h - .09) / .02) * smooth((.60 - h) / .02)
    elif K['star'] > 0: w = hd * np.maximum(smooth((1 - np.sqrt((qx / .024) ** 2 + ((h - .175) / .036) ** 2) + .16 * n2) / .14), smooth((1 - np.sqrt((qx / .012) ** 2 + ((h - .50) / .022) ** 2) + .2 * n2) / .2))
    else: w = np.zeros(N)
    c = mixc(c, wh, w); so = np.where(f > 0, np.where(x > 0, K['sock'][0], K['sock'][2]), np.where(x > 0, K['sock'][1], K['sock'][3])); w2 = m['leg'] * (so > 0) * smooth((so + .030 * no.fbm(Q, .06, 2) - Q[:, 2]) / .012); c = mixc(c, wh * .97, w2); w = np.maximum(w, w2)
    c = c * (1 + .03 * sm + .05 * big)[:, None]; c = mixc(c, c * .50, np.clip(-edge, 0, 1) * .65); c = mixc(c, c * 1.45 + .006, np.clip(edge, 0, 1) * .60); k = np.clip(1 + .10 * fine + .035 * clump, .5, 1.6); c = c * k[:, None]; r = .56 - .05 * fine - .03 * clump + .05 * mid
    nose = col(K['nose']) * (1 + .12 * sm + .12 * mid)[:, None]; pink = w * m['nose']; nose = mixc(nose, col((196, 138, 124)), pink * .9); b = np.clip(np.maximum(m['nose'] * .85, m['lip'] * .8), 0, 1); c = mixc(c, nose, b); r = mixv(r, .52, b); dk = np.clip(1.05 - ao, 0, 1) * m['nostril']; c = mixc(c, col((22, 13, 13)), dk * 1.5); c = mixc(c, col((26, 16, 15)), m['lip'] * .6); c = mixc(c, col((24, 18, 16)), m['lid']); r = mixv(r, .34, m['lid']); c = mixc(c, c * .55, m['eyering'] * .45 * (1 - m['lid'])); ei = m['earin'] * np.exp(-((m['eart'] - .36) / .28) ** 2); c = mixc(c, col((120, 92, 78)) * (1 + .25 * clump)[:, None], ei * .55); c = mixc(c, c * .35, m['earin'] * np.clip(.8 - ao, 0, 1))
    k = m['hoof']; s1 = F(.02, 3); s2 = no.lin(no.fine, p * V(300, 300, 14)); v = mixc(col((54, 45, 39)), col((104, 88, 70)), .35 + .28 * s1 + .18 * s2); v = mixc(v, col((172, 150, 118)), w2 * .6 + .5 * smooth((.014 - z) / .012)); c = mixc(c, v, k); r = mixv(r, .58 + .06 * s1, k); du = smooth((.46 - z) / .46) ** 1.6 * (.50 + .28 * mid + .15 * sm) + .18 * k; du = np.clip(du, 0, .7); c = mixc(c, full(DUST, N) * (1 + .12 * sm)[:, None], du * .55); return c, mixv(r, .86, du * .8)


# ---------------------------------------------------------------- everything at once
def classes(M):
    """material name and island name per triangle"""
    isl = np.array([n.split('|')[1].split('.')[0].rstrip("~'") for n in M['names']]); return np.array(M['mats'])[M['M']], isl[M['L']]


def raster_mask(UV, size):
    from horse_tris import raster
    return raster(UV, size)[0] >= 0


def shade(A, rx, ry, size):
    """the small occlusion picture at the texels of the large one"""
    s = A.shape[0]; u = (rx + .5) / size * s - .5; v = (ry + .5) / size * s - .5; x, y = np.clip(np.floor(u).astype('i4'), 0, s - 2), np.clip(np.floor(v).astype('i4'), 0, s - 2); a, b = np.clip(u - x, 0, 1), np.clip(v - y, 0, 1)
    return ((A[y, x] * (1 - a) + A[y, x + 1] * a) * (1 - b) + (A[y + 1, x] * (1 - a) + A[y + 1, x + 1] * a) * b).astype('f4')


def bake(grids, skin, M, size, no, ao_map, looks):
    """per filled texel place, normal, hairs, relief. grids = the field of every sculpted piece"""
    from horse_tris import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(3, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx].astype('i4'); w = W[ry, rx].astype('f4'); del W, idx; F = M['F']; mat, isl = classes(M); fid = M['K']; get = lambda A, s: (A[F[tri[s]]] * w[s][:, :, None]).sum(1)
    skins = {i: (skin if n == 'horse' else Skin([grids[n]])) for i, n in enumerate(M['fields']) if n}

    def place(s):
        P = get(M['X'], s); n0 = unit(get(M['N'], s)); Q = P.copy(); n = n0.copy(); e = np.zeros(len(P)); k_ = fid[tri[s]]
        for i, sk in skins.items():
            o = np.nonzero(k_ == i)[0]
            if not len(o): continue
            g = sk.g[0]; q = P[o]; flip = np.where((q[:, 0] < 0) & (g.lo[0] > 0), -1., 1.)[:, None] * V(1, 0, 0) + V(0, 1, 1); a = sk.project(q * flip, far=.012 if M['fields'][i] == 'horse' else .006); gr = unit(sk.normal(a, 1.)) * flip; ok = dot(gr, n0[o]) > .25; Q[o] = np.where(ok[:, None], a * flip, q); n[o] = np.where(ok[:, None], gr, n0[o])
            hs = M['fields'][i] == 'horse'; h = .020 if hs else .005; v = sk.value(a); e[o] = np.clip((sum(sk.value(a + np.eye(3)[j] * h) + sk.value(a - np.eye(3)[j] * h) for j in range(3)) - 6 * v) / (6 * h) * (6 if hs else 5) - (.16 if hs else 0), -1, 1)          # + on edges, - in grooves
        return Q.astype('f4'), n.astype('f4'), e.astype('f4')
    P, N, edge = blocks(place, len(tri)); print('  placed', len(P), flush=True); ao = shade(ao_map, rx, ry, size); B = dict(size=size, ry=ry, rx=rx, R=R, C=C, have=have, tri=tri, w=w, P=P, N=N, ao=ao, edge=edge, mat=mat, isl=isl, get=get, M=M)

    def surface(s):
        p, n = P[s].astype('f8'), N[s].astype('f8'); mt, I = mat[tri[s]], isl[tri[s]]; H = np.zeros(len(p)); fine = H.copy(); clump = H.copy(); fur = H.copy()
        for name in np.unique(mt):
            k = np.nonzero(mt == name)[0]
            if name != 'hide': H[k] = texels(B, s, k, name, looks, no, p, n, I)[0]; continue
            q, g, i = p[k], n[k], I[k]; m = zone(q, i); D = flow(q, g, i, no); E = []
            for e in (.003, -.003): a = q + D * e; gg = unit(skin.normal(a, 1.)); gg = np.where((dot(gg, g) > .3)[:, None], gg, g); E.append(flow(a, gg, i, no))
            Bn = (E[0] - E[1]) / .006; Bn = Bn * np.minimum(1, 60 / np.maximum(np.sqrt(dot(Bn, Bn)), 1e-6))[:, None]; ac = np.cross(g, D) * .00018; hairs = lambda cell, ln, sh: sum(strands(no, q + ac * j, D, Bn, cell, ln, sh) for j in (-1, 1)) / 2
            fi = hairs(.0008, .010, 0.) * 1.1 + hairs(.0016, .016, 31.) * .55; cl = hairs(.0034, .028, 77.); fu = fur_length(q, i, 1.) / .4; ho = m['hoof']; fine[k], clump[k], fur[k] = fi, cl, fu; d1, d2 = worley(q, .0042); hh = (.00013 * fi + .00005 * cl) * np.clip(fu * 1.5, 0, 1) + m['nose'] * .00016 * smooth((d2 - d1) / .3) + m['lid'] * .00012 * no.fbm(q, .004, 2)
            hz = m['hoofz']; hh += ho * (.00022 * np.sin(2 * np.pi * (hz + .0016 * no.fbm(q, .03, 2)) / .0085) + .00020 * no.lin(no.fine, q * V(420, 420, 22)) + .0002 * no.fbm(q, .012, 2)); H[k] = hh
        return tuple(a.astype('f4') for a in (H, fine, clump, fur))
    H, fine, clump, fur = blocks(surface, len(tri), 120000); print('  relief', flush=True); pic = np.zeros((size, size), 'f4'); pic[ry, rx] = H; PP = np.zeros((size, size, 3), 'f4'); PP[ry, rx] = P; TR = np.full((size, size), -1, 'i4'); TR[ry, rx] = M['L'][tri]

    def slope(s):
        y, x = ry[s], rx[s]; g = []; own = TR[y, x]
        for dy, dx in ((0, 1), (1, 0)):
            y1, x1, y0, x0 = np.minimum(y + dy, size - 1), np.minimum(x + dx, size - 1), np.maximum(y - dy, 0), np.maximum(x - dx, 0); a = TR[y1, x1] == own; b = TR[y0, x0] == own; y1, x1 = np.where(a, y1, y), np.where(a, x1, x); y0, x0 = np.where(b, y0, y), np.where(b, x0, x); g += [PP[y1, x1] - PP[y0, x0], pic[y1, x1] - pic[y0, x0]]
        Pu, hu, Pv, hv = g; E, F_, G = dot(Pu, Pu), dot(Pu, Pv), dot(Pv, Pv); det = E * G - F_ * F_; ok = (det > 1e-16) & (E < .012 ** 2) & (G < .012 ** 2); det = np.where(ok, det, 1); a = (G * hu - F_ * hv) / det; b = (E * hv - F_ * hu) / det; gr = np.where(ok[:, None], Pu * a[:, None] + Pv * b[:, None], 0); l = np.sqrt(dot(gr, gr)); gr = gr * (np.minimum(l, 1.1) / np.maximum(l, 1e-9))[:, None]; return unit(N[s] - gr).astype('f4')
    B.update(NN=blocks(slope, len(tri)), fine=fine, clump=clump, fur=fur); return B


def texels(B, s, k, name, look, no, p, n, I):
    i = np.arange(s.start, s.stop)[k]; st = B['get'](B['M']['S'], i); q = B['M']['Q'][B['M']['F'][B['tri'][i], 0]]; return getattr(T(no, look, p[k], n[k], st, q, I[k], B['edge'][i], B['ao'][i], name), name)()


def colours(B, look, no):
    """base colour (sRGB) and roughness per texel"""
    def f(s):
        p, n = B['P'][s].astype('f8'), B['N'][s].astype('f8'); mt, I = B['mat'][B['tri'][s]], B['isl'][B['tri'][s]]; ao = B['ao'][s]; c = np.zeros((len(p), 3)); r = np.zeros(len(p))
        for name in np.unique(mt):
            k = np.nonzero(mt == name)[0]
            if name == 'hide': c[k], r[k] = hide(no, look, p[k], n[k], I[k], zone(p[k], I[k]), B['fine'][s][k], B['clump'][s][k], ao[k], B['fur'][s][k], B['edge'][s][k])
            else: h, c[k], r[k] = texels(B, s, k, name, look, no, p, n, I)
        c = c * np.where(mt == 'eye', 1, .55 + .45 * ao)[:, None]; return np.clip(srgb(np.clip(c, 0, 1)), 0, 1).astype('f4'), np.clip(r, .04, 1).astype('f4')
    return blocks(f, len(B['tri']), 120000)


def spread(B, values, empty):
    """texel list -> picture, islands grown outwards so that no border shows"""
    s = B['size']; A = np.empty((s, s) + values.shape[1:], 'f4'); A[:] = empty; A[B['ry'], B['rx']] = values; A = A[B['R'], B['C']]; return fill(A, B['have'])


def fill(A, have):
    """the empty rest gets the average of its surroundings, for the small mip levels and the far model"""
    if have.all() or A.shape[0] < 4: return A
    a, h = shrink(A, have, 2); a = fill(a, h).astype('f4'); return np.where(have.reshape(have.shape + (1,) * (A.ndim - 2)), A, a.repeat(2, 0).repeat(2, 1))


def tangent_map(M, tangents, normals_picture, size):
    """object-space normals (picture, x f z) -> tangent-space picture for one mesh level"""
    from horse_tris import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(2, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx]; w = W[ry, rx]; fl = np.array([1, -1, 1], 'f4')
    cn = M['N'][M['F']].astype('f4'); ct = tangents[..., :3] * fl; cs = tangents[..., 3]

    def f(s):
        t = tri[s]; b = w[s][:, :, None]; n = (cn[t] * b).sum(1); g = (ct[t] * b).sum(1); sg = cs[t][:, 0]; bt = -np.cross(n, g) * sg[:, None]            # x f z is a mirrored frame, hence the minus
        v = normals_picture[ry[s], rx[s]]; det = dot(n, np.cross(g, bt)); det = np.where(np.abs(det) < 1e-6, 1e-6, det)
        o = np.stack([dot(v, np.cross(bt, n)) / det, dot(v, np.cross(n, g)) / det, dot(v, np.cross(g, bt)) / det], -1); o[:, 2] = np.maximum(o[:, 2], .12); return unit(o).astype('f4')
    O = blocks(f, len(tri)); A = np.empty((size, size, 3), 'f4'); A[:] = (0, 0, 1); A[ry, rx] = O; return A[R, C] * .5 + .5


def shrink(A, have, factor):
    """smaller picture from the filled texels only"""
    s = A.shape[0] // factor; w = have.astype('f4').reshape(s, factor, s, factor).sum((1, 3)); q = (A * have.reshape(have.shape + (1,) * (A.ndim - 2))).reshape((s, factor, s, factor) + A.shape[2:]).sum((1, 3)); return q / np.maximum(w, 1e-6).reshape(w.shape + (1,) * (A.ndim - 2)), w > 0
