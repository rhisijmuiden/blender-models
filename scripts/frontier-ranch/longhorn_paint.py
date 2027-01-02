"""Textures of the longhorn. Everything is a function of the place on the skin in 3D, never of the UV map,
so there are no visible seams. numpy only; every step runs in blocks on all processor cores."""
import os, numpy as np
from concurrent.futures import ThreadPoolExecutor
import longhorn_shape as shape
from longhorn_shape import V, smooth, POLL, HA, HN, head, ear_frame

CORES = max(4, (os.cpu_count() or 8) - 2)
TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FCLEFT, HCLEFT, FSOLE, HSOLE, HORN, EYE, LASH = range(16)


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


# ---- where is what (also used for the vertex colours) ----
def head_coords(P):
    q = P - POLL; return np.abs(P[:, 0]), q @ HA, q @ HN


def zone(P, L):
    """masks per point: P in x f z, L island numbers"""
    x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); m = {}; isin = lambda *a: np.isin(L, a)
    face = isin(HEAD); body = isin(TORSO)
    m['horn'] = isin(HORN).astype('f4'); m['eye'] = isin(EYE).astype('f4'); m['lash'] = isin(LASH).astype('f4')
    # bare nose: front of the muzzle round the nostrils, down the upper lip, and the lower lip
    a = np.sqrt((hx / .067) ** 2 + ((h - .505) / .054) ** 2 + ((d + .020) / .060) ** 2); m['nose'] = (face * smooth((1.05 - a) / .10)).astype('f4')
    nos = np.sqrt(((hx - .044) / .021) ** 2 + ((h - .483) / .022) ** 2 + ((d - .004) / .018) ** 2); m['nostril'] = (face * smooth((1.0 - nos) / .5)).astype('f4')
    m['lip'] = (face * smooth((h - .36) / .06) * np.exp(-((d + .070) / .012) ** 2)).astype('f4')
    m['chin'] = (face * smooth((h - .40) / .05) * smooth((-.07 - d) / .01)).astype('f4')
    m['muzzle'] = (face * smooth((h - .33) / .13)).astype('f4')
    ex, eh, ed = shape.EYE; e2 = (d - ed) + (h - eh) * .18; r1 = .0280; off = .0130; c = h - eh
    al = np.maximum(np.sqrt(c * c + (e2 + off) ** 2) - r1, np.sqrt(c * c + (e2 - off) ** 2) - r1); near = face * (hx > .06)
    m['lid'] = (near * smooth((.0055 - al) / .0035)).astype('f4'); m['eyering'] = (near * np.exp(-(np.maximum(al, 0) / .016) ** 2)).astype('f4')
    u, v, w = ear_frame(); E = head(*shape.EAR['base']); q = np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - E; t = q @ u / shape.EAR['length']; m['ear'] = isin(EARF, EARB).astype('f4'); m['earin'] = (isin(EARF) * smooth((t - .25) / .16)).astype('f4'); m['eart'] = np.clip(t, 0, 1).astype('f4')
    low = z < .125; m['hoof'] = 0; cor = {}
    for name, O in (('fore', (FOREO, FOREI, FCLEFT, FSOLE)), ('hind', (HINDO, HINDI, HCLEFT, HSOLE))):
        ff = shape.FOOT[name][1]; on = np.isin(L, O) & low; line = .068 + .30 * np.clip(f - ff, -.06, .035); cleft = np.abs(x - shape.FOOT[name][0]) < .012
        k = on * np.where(cleft, smooth((.055 - z) / .006), smooth((line - z) / .0022))
        claw = on * smooth((1.05 - np.sqrt(((f - ff + .047) / .012) ** 2 + ((z - .110) / .0155) ** 2)) / .12) * (f - ff < -.036); m['hoof'] = m['hoof'] + np.maximum(k, claw); cor[name] = on * (line - z)
    m['hoof'] = np.clip(m['hoof'], 0, 1).astype('f4'); m['hoofz'] = (cor['fore'] + cor['hind']).astype('f4')
    ud = np.sqrt((x / .120) ** 2 + ((f + .475) / .140) ** 2 + ((z - .610) / .085) ** 2); m['udder'] = (body * smooth((1.05 - ud) / .22)).astype('f4')
    lw = np.where(isin(FOREO, FOREI, HINDO, HINDI, FCLEFT, HCLEFT), 1, body * smooth((x - .03) / .05) * np.maximum(smooth((.15 - np.abs(f - .405)) / .05), smooth((.21 - np.abs(f + .68)) / .07)))      # 1 where a leg is
    m['leg'] = (lw * smooth((.76 - z) / .26)).astype('f4'); m['limb'] = (lw * smooth((.84 - z) / .22)).astype('f4')
    m['switch'] = (isin(TAIL) * smooth((.72 - z) / .08)).astype('f4'); m['tail'] = isin(TAIL).astype('f4')
    m['poll'] = (face * np.exp(-((h - .01) / .07) ** 2 - ((d - .03) / .07) ** 2)).astype('f4')
    m['back'] = (smooth((z - 1.14) / .14) * (f < .80) * (f > -.95)).astype('f4'); m['neck'] = (smooth((f - .42) / .16) * (1 - face) * body).astype('f4'); m['belly'] = (body * smooth((.74 - z) / .10) * (1 - lw)).astype('f4')
    return m


def fur_length(m):
    """0 = bare, 1 = longest"""
    bare = 1 - np.clip(np.maximum.reduce([m['horn'], m['eye'], m['lash'], m['nose'], m['hoof'], m['lid'], np.minimum(m['udder'] * 1.2, 1), m['nostril'], m['lip'] * .9]), 0, 1)
    l = .62 + .38 * np.maximum.reduce([m['back'] * .75, m['neck'], m['poll'], m['switch']]); l = l * (1 - m['leg']) + .40 * m['leg']; l = np.where(m['ear'] > 0, .55, l)
    hd = m['muzzle']; l = l * (1 - .55 * hd) - .12 * (m['eyering']); return np.clip(l, 0, 1) * bare


# ---- direction in which the hairs lie ----
def flow(P, N, L, noise=None):
    x, f, z = P[:, 0], P[:, 1], P[:, 2]; s = np.sign(x) + (x == 0); ax = np.abs(x); d = np.zeros_like(P)
    side = smooth(ax / .16); d[:, 1] = -1; d[:, 2] = -.18 - .55 * side * smooth((1.25 - z) / .35)                      # trunk: back and down
    def mix(w, v):
        nonlocal d; w = w[:, None]; d = d * (1 - w) + unit(v) * w
    vec = lambda a, b, c: np.stack([np.broadcast_to(a, x.shape), np.broadcast_to(b, x.shape), np.broadcast_to(c, x.shape)], -1).astype('f8')
    mix(smooth((f - .35) / .3), vec(0, -.75, -.65))                                                                # neck
    mix(smooth((-.45 - f) / .25) * smooth((1.15 - z) / .3), vec(0, -.45, -1))                                          # thigh
    mix(smooth((.86 - z) / .22) * smooth((ax - .03) / .05) * ((np.abs(f - .40) < .16) | (f < -.42)), vec(0, -.12, -1))      # legs
    mix(smooth((.68 - z) / .06) * (f > -.42) * (f < .28), vec(0, -1, 0)); mix((np.isin(L, (TAIL,))).astype('f8'), vec(0, 0, -1))
    # flank: a whorl where the hair of thigh and belly meet
    c = V(0, -.42, .93); v = P - c; r = np.sqrt(v[:, 1] ** 2 + v[:, 2] ** 2); w = np.exp(-(r / .11) ** 2) * (ax > .12); mix(w * .8, np.stack([0 * r, v[:, 1] * .5 - v[:, 2], v[:, 2] * .5 + v[:, 1]], -1) + 1e-6)
    # head: everything runs away from the whorl on the forehead
    wc = head(0, .105, .05); v = P - wc; cr = np.cross(N, v); r = np.sqrt((v * v).sum(1)); on = np.isin(L, (HEAD,)) | ((L == TORSO) & (f > .70)); hv = unit(v) + unit(cr) * (.9 * np.exp(-(r / .07) ** 2) + .10)[:, None]
    mix(np.where(L == HEAD, 1, smooth((f - .68) / .10)) * on, hv); mix(np.isin(L, (HEAD,)) * smooth((.83 - f) / .07), vec(0, -.75, -.65))
    u, _, _ = ear_frame(); mix(np.isin(L, (EARF, EARB)).astype('f8'), np.stack([u[0] * s, np.full_like(x, u[1]), np.full_like(x, u[2])], -1))
    if noise is not None:
        a = .11 * noise.fbm(P, .07, 2) + .07 * noise.fbm(P, .016, 1, True); d = unit(d) + unit(np.cross(N, d)) * a[:, None]
    d = d - N * dot(N, d)[:, None]; return unit(d)


def strands(no, P, D, B, cell, length, shift=0.):
    """noise smeared along the hair direction: single hairs. One sample per layer of noise cells, so that the
    pattern does not change along a hair (evenly spaced samples give ladder ripples). B = how the direction
    bends per metre, with the skin and with the coat."""
    Q = P / cell + shift; S = D * (length / cell); K = .5 * B * (length * length / cell); k = np.abs(S).argmax(1)[:, None]; q = np.take_along_axis(Q, k, 1)[:, 0]; s = np.take_along_axis(S, k, 1)[:, 0]; g = np.sign(s) + (s == 0); s = np.where(np.abs(s) < 1, g, s); bend = np.take_along_axis(K, k, 1)[:, 0]
    first = np.floor(q - .62 * s); out = np.zeros(len(P), 'f4'); W = np.zeros(len(P), 'f4')
    for i in range(int(np.ceil(1.44 * length / cell)) + 1):
        layer = first + i * g + .5; t = (layer - q) / s; t = t - np.clip(bend * t * t / s, -.2, .2); w = np.exp(-((t - .1) / .36) ** 2).astype('f4'); X = Q + S * t[:, None] + K * (t * t)[:, None]; np.put_along_axis(X, k, layer[:, None], 1); out += w * no.near(no.fine, X); W += w * w
    return out / np.sqrt(W)


def skin_ao(skin, P, N):
    o = 0; w = 0
    for r, k in ((.005, 1.), (.014, 1.), (.035, 1.), (.08, .9), (.16, .6)): d = np.clip(skin.value((P + N * r)), 0, r); o = o + k * (1 - d / r); w += k
    return np.clip(1 - 1.15 * o / w, .12, 1)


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


# ---------------------------------------------------------------- coats
COATS = ('', '-speckled', '-brindle', '-black-pied', '-dun')


def spots(no, P, cell, keep, rough, seed):
    """irregular flecks: 1 inside"""
    Q = P + np.stack([no.fbm(P + k, cell * .9, 2, k > 1) for k in (0., 1.3, 2.9)], -1) * cell * rough; C = np.floor(Q / cell).astype('i4'); best = np.full(len(P), 9., 'f4')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                K = C + (a, b, c); h = (K[:, 0].astype('i8') * 73856093) ^ (K[:, 1].astype('i8') * 19349663) ^ (K[:, 2].astype('i8') * 83492791) ^ seed; r = [((h * m) % 1009) / 1009 for m in (7919, 104729, 1299709, 15485863, 32452843)]
                on = r[3] < keep; d = np.sqrt((((K + .2 + .6 * np.stack(r[:3], -1)) * cell - Q) ** 2).sum(1)) / (cell * (.16 + .42 * r[4] ** 2)); best = np.where(on, np.minimum(best, d), best)
    return best


def coat(name, P, N, L, m, no, fine, clump):
    """colour of the hair in linear light, plus the tint of bare skin"""
    j = P + N * 0; edge = (fine * .6 + clump * .8)[:, None] * flow(P, N, L) * .0045; Q = P + edge; x, f, z = P[:, 0], P[:, 1], P[:, 2]; hx, h, d = head_coords(P); big = no.fbm(P, .45, 2); mid = no.fbm(P, .10, 3, True); sm = no.fbm(P, .022, 2)
    mix = lambda a, b, w: a * (1 - w[:, None]) + b * w[:, None]; full = lambda c: np.broadcast_to(lin(c), (len(P), 3)).astype('f4').copy(); cl = lambda w: np.clip(w, 0, 1).astype('f4')
    skin = full((196, 148, 128)); nose = full((168, 118, 104))
    if name in ('', None):                                               # solid red-brown
        c = full((112, 62, 38)); c = mix(c, full((72, 37, 24)), cl(.24 + .20 * big + .10 * mid) * .9); c = mix(c, full((148, 90, 56)), cl(m['belly'] * .55 + .35 * smooth((-.52 - f) / .2) * smooth((.95 - z) / .2) + .22 * mid * (mid > 0)))
        c = mix(c, full((56, 26, 17)), cl(.55 * m['neck'] * smooth((1.15 - z) / .25) + .35 * m['leg'] + .45 * m['back'] * smooth((.03 - np.abs(x)) / .03))); c = mix(c, full((74, 32, 18)), cl(m['muzzle'] * .55)); c = mix(c, full((156, 92, 54)), cl(m['eyering'] * .35)); c = mix(c, full((92, 44, 24)), m['switch'] * .5); nose = full((84, 58, 53))
    elif name == '-speckled':                                            # cream with red flecks and a red head and neck
        c = full((222, 208, 184)); c = mix(c, full((198, 176, 146)), cl(.30 + .28 * big + .15 * mid)); red = mix(full((140, 66, 34)), full((98, 42, 22)), cl(.4 + .3 * mid)); dens = no.fbm(P, .33, 2, True)
        a = smooth((1.05 - spots(no, Q, .040, .46, .55, 11)) / .28); b = smooth((1.05 - spots(no, Q, .014, .42, .5, 23)) / .35) * .85; g = smooth((1.08 - spots(no, Q, .115, .40, .8, 37)) / .14)
        w = np.maximum.reduce([a * smooth((dens + 1.0) / .9), b * smooth((dens + .6) / 1.0), g * smooth((dens + .3) / .5)]); n2 = no.fbm(Q, .16, 3); blaze = np.abs(x) < (.024 + .016 * np.sin(h * 14) + .010 * n2)
        hd = np.isin(L, (HEAD, EARB, EARF)) | (L == TORSO); rh = smooth((f - .60 - .10 * n2) / .030) * hd * (1 - smooth(((.030 + .012 * n2) - np.abs(Q[:, 0])) / .006) * (d > -.03) * (h > .05)); w = np.maximum(w, rh * .97); w = np.maximum(w, m['ear']); w = np.maximum(w, cl(m['leg'] * 1.2 - .5) * smooth((no.fbm(Q, .05, 2) + .1) / .3) * .9); c = mix(c, red, cl(w)); nose = full((186, 132, 120))
    elif name == '-brindle':                                             # dark tiger stripes on tan
        c = full((142, 98, 60)); c = mix(c, full((98, 62, 38)), cl(.4 + .35 * big)); wob = no.fbm(Q, .10, 2) * 1.1 + no.fbm(Q, .34, 1, True) * 1.9; lean = np.where(np.isin(L, (HEAD,)), h * 9 + d * 4, f * 8.6 - z * 2.6); leg = m['leg'] > .5; ph = np.where(leg, z * 14, lean * 1.75) * 2 * np.pi * .62 + wob
        st = np.sin(ph) + .55 * np.sin(2.3 * ph + 1.7 * no.fbm(Q, .07, 2, True) + 1) + .70 * no.fbm(Q * V(1, 1, .30), .035, 3); w = smooth((st + .25) / 1.5); c = mix(c, full((32, 20, 15)), cl(w * (.80 + .16 * big))); c = mix(c, full((26, 15, 11)), cl(.75 * m['muzzle'] + .55 * m['leg'] * smooth((.35 - z) / .2) + .5 * m['neck'] * smooth((1.05 - z) / .2) + m['switch'] * .8)); c = mix(c, full((176, 118, 70)), cl(.5 * m['back'] * smooth((.022 - np.abs(x)) / .02))); nose = full((58, 46, 44)); skin = full((120, 96, 88))
    elif name == '-black-pied':                                          # black with large white patches
        c = full((24, 20, 19)); c = mix(c, full((48, 32, 25)), cl(.25 + .35 * big + .2 * m['back'])); wh = mix(full((228, 219, 204)), full((204, 190, 168)), cl(.3 + .3 * mid)); n = no.fbm(Q, .62, 3, False, .42) + .55 * no.fbm(Q + 3.1, .9, 1, True)
        w = smooth((n - .25 + .9 * smooth((.80 - z) / .22) * (L != HEAD) * (1 - m['neck'] * .7) - .9 * m['neck'] * smooth((f - .60) / .1)) / .055); bl = smooth(((.034 + .020 * smooth((h - .30) / .12) + .014 * no.fbm(Q, .07, 2)) - np.abs(Q[:, 0])) / .005) * (L == HEAD) * (d > -.055) * smooth((h - .015) / .02); w = np.where(np.isin(L, (HEAD, EARF, EARB)), bl, w); w = np.maximum(w, m['switch'])
        sp = smooth((1.0 - spots(no, Q, .030, .30, .5, 51)) / .25) * smooth((.85 - z) / .2); c = mix(c, wh, cl(w * (1 - .92 * sp))); nose = full((52, 42, 42)); pink = no.fbm(P, .05, 2); nose = mix(nose, full((178, 126, 116)), smooth((pink - .7) / .1)); skin = full((176, 136, 122))
    else:                                                                # dun with dark points
        c = full((178, 140, 96)); c = mix(c, full((140, 104, 68)), cl(.30 + .28 * big + .12 * mid)); c = mix(c, full((208, 180, 140)), cl(m['belly'] * .8 + .4 * smooth((-.55 - f) / .2) * smooth((1.0 - z) / .25) * (L != HINDO))); n = .05 * mid
        pt = np.maximum.reduce([m['leg'] * smooth((.58 + n - z) / .22) * .92, m['muzzle'] * .9, m['eyering'] * .75, m['switch'], m['ear'] * smooth((m['eart'] - .45) / .4) * .9, m['neck'] * smooth((1.06 - z) / .35) * .75, .8 * m['back'] * smooth((.030 - np.abs(x)) / .022), .5 * (L == HEAD) * smooth((.25 - h) / .2), .55 * np.isin(L, (TORSO,)) * smooth((f - .25) / .25) * smooth((.95 - z) / .25)]); c = mix(c, full((40, 28, 22)), cl(pt)); c = mix(c, full((214, 190, 154)), cl(np.exp(-((h - .395) / .022) ** 2) * (L == HEAD) * (d < .0) * .55)); nose = full((48, 40, 39)); skin = full((128, 104, 94))
    c = c * (1 + .10 * sm + .07 * big)[:, None]; return c, skin, nose


# ---------------------------------------------------------------- the whole skin at once
def bake(work, skin, M, size, no):
    """per filled texel: place, normal, masks, hairs, relief. M = the full mesh. Returns what the coats need."""
    from longhorn_mesh import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(3, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx]; w = W[ry, rx].astype('f8'); T = M['T'][tri]; del W
    bl = M['X'] * V(1, -1, 1); nl = M['N'] * V(1, -1, 1); L = M['L'][tri].astype('i4')                                      # from here on: x f z

    def place(s):
        P = (bl[T[s]] * w[s][:, :, None]).sum(1); n0 = unit((nl[T[s]] * w[s][:, :, None]).sum(1)); l = L[s]; own = ~np.isin(l, (HORN, EYE, LASH)); Q = P.copy(); n = n0.copy()
        if own.any():
            m = np.abs(P[:, 0]); q = P[own]; sx = np.where(q[:, 0] < 0, -1, 1.)[:, None] * V(1, 0, 0) + V(0, 1, 1); a = q * sx; a = skin.project(a, far=.012); g = unit(skin.normal(a, 1.0)); g2 = g * sx; ok = (g2 * n0[own]).sum(1) > .15
            Q[own] = np.where(ok[:, None], a * sx, q); n[own] = np.where(ok[:, None], g2, n0[own])
        return Q.astype('f4'), n.astype('f4'), n0.astype('f4')
    P, N, N0 = blocks(place, len(tri)); print('  placed', len(P), flush=True)

    def surface(s):
        p, n, l = P[s].astype('f8'), N[s].astype('f8'), L[s]; m = zone(p, l); D = flow(p, n, l, no); fur = fur_length(m); E = []
        for e in (.003, -.003):                                                    # the hair direction a little further on
            q = p + D * e; sx = np.where(q[:, :1] < 0, V(-1, 1, 1), 1.); g = unit(skin.normal(q * sx, 1.)) * sx; g = np.where((dot(g, n) > .3)[:, None], g, n); E.append(flow(q, g, l, no))
        B = (E[0] - E[1]) / .006; B = B * np.minimum(1, 60 / np.maximum(np.sqrt(dot(B, B)), 1e-6))[:, None]
        across = np.cross(n, D) * .00013
        def hairs(cell, length, shift):                                            # three samples per texel: a hair is hardly wider than one
            return sum(strands(no, p + across * k, D, B, cell, length, shift) for k in (-1, 0, 1)) / 3
        a = hairs(.00050, .0105, 0.) * 1.3; b = hairs(.0011, .018, 31.) * 1.08; c = hairs(.0021, .026, 77.); fine = a * .62 + b * .52; clump = c
        lng = np.maximum(m['switch'], m['poll'] * .8); long = strands(no, p, D, B, .0021, .07, 11.); clump = clump * (1 - .5 * lng) + long * lng * .9
        hf = (.00026 * fine + .00020 * clump) * np.clip(fur * 1.5, 0, 1) * (1 + .9 * lng)
        # skin: pebbled nose, wrinkled lids and udder
        nose = np.clip(m['nose'], 0, 1); hs = np.zeros(len(p)); k = nose > .01
        if k.any(): d1, d2 = worley(p[k], .0046); hs[k] += nose[k] * (.00062 * smooth((d2 - d1) / .28) - .00015 * d1)
        k = (m['udder'] > .02) | (m['lid'] > .02) | (m['earin'] > .02)
        hs += no.fbm(p, .004, 2) * .00012 * np.maximum.reduce([m['udder'], m['lid'], m['nostril'], nose * .4])
        # horn and hoof: growth rings and fine lines
        hr = np.zeros(len(p)); t = np.zeros(len(p)); k = m['horn'] > 0
        if k.any():
            import longhorn as main
            Cn, ln = main.horn_line(200); q = np.abs(p[k]) * V(1, 0, 0) + p[k] * V(0, 1, 1); dd = ((q[:, None, :] - Cn[None, ::2]) ** 2).sum(2) if len(q) < 1 else None; near = np.zeros(len(q), int)
            for i in range(0, len(q), 20000): near[i:i + 20000] = ((q[i:i + 20000, None, :] - Cn[None, :, :]) ** 2).sum(2).argmin(1)
            i0 = np.clip(near, 1, len(Cn) - 2); tg = unit(Cn[i0 + 1] - Cn[i0 - 1]); tt = (i0 + ((q - Cn[i0]) * tg).sum(1) / (ln / 199)) / 199; t[k] = np.clip(tt, 0, 1); s0 = tt * ln; wob = no.fbm(p[k], .05, 2) * .0035; base = smooth((.45 - tt) / .4)
            ph = (s0 + wob) / (.0125 + .012 * tt); hr[k] = base * .00115 * (np.abs(np.sin(np.pi * ph)) ** .6 - .6) + .00030 * no.fbm(np.stack([s0 * 260, tt * 0 + 3, tt * 0], -1), 1., 2) * (.35 + base)
            rad = q - Cn[i0]; an = np.arctan2(rad @ unit(np.cross(tg.mean(0), V(0, 1, 0))), rad @ V(0, 1, 0)); hr[k] += .00016 * no.lin(no.soft, np.stack([an * 14, s0 * 9, np.sign(p[k][:, 0]) * 9], -1)) + .00012 * no.fbm(p[k], .006, 2)
        k = m['hoof'] > .01
        if k.any(): hz = m['hoofz'][k]; hr[k] += m['hoof'][k] * (.00045 * np.sin(2 * np.pi * (hz + .0016 * no.fbm(p[k], .03, 2)) / .0078) + .00022 * no.lin(no.fine, p[k] * V(420, 420, 22)) + .00022 * no.fbm(p[k], .012, 2))
        H = hf + hs + hr + m['hoof'] * -.0006
        return tuple(a.astype('f4') for a in (H, fine, clump, t, skin_ao(skin, np.abs(p) * V(1, 0, 0) + p * V(0, 1, 1), np.where(p[:, :1] < 0, n * V(-1, 1, 1), n)), fur))
    H, fine, clump, t, ao, fur = blocks(surface, len(tri), 120000); print('  hairs', flush=True)
    # relief -> normal, with the real size of every texel
    full = np.zeros((size, size), 'f4'); full[ry, rx] = H; PP = np.zeros((size, size, 3), 'f4'); PP[ry, rx] = P

    def slope(s):
        y, x = ry[s], rx[s]; g = []
        for dy, dx in ((0, 1), (1, 0)):
            y1, x1, y0, x0 = np.minimum(y + dy, size - 1), np.minimum(x + dx, size - 1), np.maximum(y - dy, 0), np.maximum(x - dx, 0); a = filled[y1, x1]; b = filled[y0, x0]; y1, x1 = np.where(a, y1, y), np.where(a, x1, x); y0, x0 = np.where(b, y0, y), np.where(b, x0, x)
            g += [PP[y1, x1] - PP[y0, x0], full[y1, x1] - full[y0, x0]]
        Pu, hu, Pv, hv = g; E, F, G = dot(Pu, Pu), dot(Pu, Pv), dot(Pv, Pv); det = E * G - F * F; ok = (det > 1e-16) & (E < (.012) ** 2) & (G < (.012) ** 2); det = np.where(ok, det, 1); a = (G * hu - F * hv) / det; b = (E * hv - F * hu) / det
        gr = np.where(ok[:, None], Pu * a[:, None] + Pv * b[:, None], 0); l = np.sqrt(dot(gr, gr)); gr = gr * (np.minimum(l, 1.3) / np.maximum(l, 1e-9))[:, None]; return unit(N[s] - gr).astype('f4')
    NN = blocks(slope, len(tri)); print('  relief', flush=True)
    return dict(size=size, ry=ry, rx=rx, R=R, C=C, have=have, tri=tri, w=w.astype('f4'), P=P, N=N, L=L, NN=NN, fine=fine, clump=clump, t=t, ao=ao, fur=fur)


def spread(B, values, empty):
    """texel list -> picture, islands grown outwards so that no border shows"""
    s = B['size']; A = np.empty((s, s) + values.shape[1:], 'f4'); A[:] = empty; A[B['ry'], B['rx']] = values; A = A[B['R'], B['C']]; return fill(A, B['have'])


def fill(A, have):
    """the empty rest gets the average of its surroundings, for the small mip levels and the far model"""
    if have.all() or A.shape[0] < 4: return A
    a, h = shrink(A, have, 2); a = fill(a, h).astype('f4'); return np.where(have.reshape(have.shape + (1,) * (A.ndim - 2)), A, a.repeat(2, 0).repeat(2, 1))


def colours(B, name, no):
    """base colour (sRGB) and roughness per texel"""
    def f(s):
        P, N, L = B['P'][s].astype('f8'), B['N'][s].astype('f8'), B['L'][s]; m = zone(P, L); fine, clump, t, ao, fur = (B[k][s] for k in ('fine', 'clump', 't', 'ao', 'fur')); c, skin, nose = coat(name, P, N, L, m, no, fine, clump); one = lambda k: np.clip(m[k], 0, 1)[:, None]; col = lambda q: lin(q)[None, :]
        lng = np.maximum(m['switch'], m['poll'] * .8); k = np.clip(1 + .17 * fine + clump * (.065 + .16 * lng), .34, 1.75); c = c * (1 + (k - 1) * np.clip(fur * 2.2, 0, 1))[:, None]; c = c * (1 + np.clip(k - 1, 0, 1)[:, None] * np.array([.16, .05, -.06]))         # tips warmer
        c = c * (.62 + .38 * ao)[:, None]; r = .70 - .07 * fine * np.clip(fur * 2, 0, 1) - .05 * clump; x, f_, z = P.T; hx, h, d = head_coords(P); sm = no.fbm(P, .012, 2); mid = no.fbm(P, .05, 2, True)
        mix = lambda a, b, w: a * (1 - w) + b * w
        # bare skin
        u = np.clip(m['udder'], 0, 1); c = mix(c, skin * (1 + .10 * mid + .06 * sm)[:, None] * (.75 + .25 * ao)[:, None], (u * .88)[:, None]); r = mix(r, .62, u)
        ei = m['earin'] * np.exp(-((m['eart'] - .30) / .26) ** 2); c = mix(c, skin * .62 * (1 + .25 * clump)[:, None], (ei * .62)[:, None])
        n = np.clip(np.maximum(m['nose'], m['lip'] * .85), 0, 1); wet = nose * (1 + .13 * sm + .12 * mid)[:, None]; c = mix(c, wet, n[:, None]); r = mix(r, .36 + .06 * sm, n); dk = np.clip(1.15 - ao, 0, 1) * one('nostril')[:, 0]; c = mix(c, col((20, 12, 12)), np.clip(dk * 1.5, 0, .95)[:, None]); r = mix(r, .6, np.clip(dk * 1.3, 0, 1))
        lk = np.clip(m['lip'] * (.95 - ao) * 2.2, 0, 1); c = mix(c, col((22, 13, 12)), lk[:, None]); r = mix(r, .85, lk); ch = m['chin'] * (1 - n); c = mix(c, c * 1.25 + .02, (ch * .5)[:, None]); l = one('lid'); c = mix(c, col((26, 19, 17)), l); r = mix(r, .36, l[:, 0]); c = mix(c, col((40, 26, 20)), one('eyering') ** 2 * .45 * (1 - l))
        c = mix(c, col((14, 10, 9)), one('lash')); r = mix(r, .5, m['lash'])
        # horn: ivory, darker at the skull, black tips
        k = m['horn'] > 0
        if k.any():
            q = t[k]; s1 = no.fbm(P[k], .06, 3); s2 = no.fbm(np.stack([q * 30, q * 0, np.sign(P[k][:, 0])], -1), 1., 3); v = mix(col((214, 198, 166)), col((168, 142, 104)), np.clip(.35 + .30 * s1 + .22 * s2, 0, 1)[:, None]); v = mix(v, col((112, 88, 62)), (smooth((.13 - q + .02 * s1) / .13) * .80)[:, None]); v = mix(v, col((96, 74, 54)), (smooth((q - .52 + .05 * s1) / .28) * .75)[:, None]); v = mix(v, col((22, 18, 17)), smooth((q - .74 + .035 * s1) / .12)[:, None])
            v = v * (1 + .10 * no.fbm(P[k], .008, 2))[:, None]; c[k] = v; r[k] = mix(.46, .30, smooth((q - .45) / .4)) + .05 * s1
        k = m['hoof'] > .003
        if k.any():
            hz = m['hoofz'][k]; s1 = no.fbm(P[k], .02, 3); s2 = no.lin(no.fine, P[k] * V(300, 300, 14)); v = mix(col((48, 40, 35)), col((92, 77, 62)), np.clip(.35 + .30 * s1 + .18 * s2 + 4 * (hz - .03), 0, 1)[:, None]); v = mix(v, col((150, 128, 100)), (smooth((z[k] * -1 + .012) / .012) * .5)[:, None]); w = m['hoof'][k]; c[k] = mix(c[k], v * (.6 + .4 * ao[k])[:, None], w[:, None]); r[k] = mix(r[k], .64 + .07 * s1, w)
        # dust and dry mud near the ground, a little on the back, grass stain on the nose
        du = smooth((.50 - z) / .50) ** 1.6 * (.62 + .30 * mid + .15 * sm) + .10 * m['back'] * smooth(mid) + .22 * m['belly'] * smooth(mid) + .20 * m['hoof'] * smooth(.5 + sm * .6); du = np.clip(du * (1 - .55 * m['hoof']), 0, .72) * (L != EYE) * (L != HORN) * (1 - n * .8); dc = col((146, 120, 88)) * (1 + .12 * sm)[:, None]; c = mix(c, dc, (du * .74)[:, None]); r = mix(r, .88, du * .8)
        # eye: dark brown, wide pupil lying flat, bluish rim
        k = L == EYE
        if k.any():
            q = np.abs(P[k]) * V(1, 0, 0) + P[k] * V(0, 1, 1) - head(*shape.EYE); ax = unit(V(1, .10, .05)); q = unit(q); fw = unit(V(0, 1, 0) - ax * ax[1]); up = np.cross(ax, fw); up = up * np.sign(up[2]); a, b = q @ fw, q @ up; a, b = a * .94 - b * .34, b * .94 + a * .34; rr = np.sqrt(a * a + b * b); an = np.arctan2(b, a); st = no.lin(no.soft, np.stack([an * 16, rr * 4, rr * 0], -1))
            v = mix(col((52, 30, 18)), col((24, 14, 10)), np.clip(smooth((rr - .30) / .34) + .22 * st, 0, 1)[:, None]); pu = np.sqrt((a / .48) ** 2 + (b / .31) ** 2); v = mix(v, col((6, 5, 7)), smooth((1.04 - pu) / .09)[:, None]); v = mix(v, col((44, 38, 40)), smooth((rr - .66) / .05)[:, None] * .8); v = mix(v, col((150, 126, 112)), smooth((rr - .76) / .08)[:, None]); c[k] = v; r[k] = .055
        return np.clip(srgb(np.clip(c, 0, 1)), 0, 1).astype('f4'), np.clip(r, .04, 1).astype('f4')
    return blocks(f, len(B['tri']), 120000)


def tangent_map(M, tangents, normals_picture, size):
    """object-space normals (picture, x f z) -> tangent-space picture for one mesh level"""
    from longhorn_mesh import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(2, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx]; w = W[ry, rx]; fl = np.array([1, -1, 1], 'f4')
    cn = (M['N'][M['T']] * fl).astype('f4'); ct = tangents[..., :3] * fl; cs = tangents[..., 3]

    def f(s):
        t = tri[s]; b = w[s][:, :, None]; n = (cn[t] * b).sum(1); g = (ct[t] * b).sum(1); sg = cs[t][:, 0]; bt = -np.cross(n, g) * sg[:, None]            # x f z is a mirrored frame, hence the minus
        v = normals_picture[ry[s], rx[s]]; det = dot(n, np.cross(g, bt)); det = np.where(np.abs(det) < 1e-6, 1e-6, det)
        o = np.stack([dot(v, np.cross(bt, n)) / det, dot(v, np.cross(n, g)) / det, dot(v, np.cross(g, bt)) / det], -1); o[:, 2] = np.maximum(o[:, 2], .12); return unit(o).astype('f4')
    O = blocks(f, len(tri)); A = np.empty((size, size, 3), 'f4'); A[:] = (0, 0, 1); A[ry, rx] = O; return A[R, C] * .5 + .5


def shrink(A, have, factor):
    """smaller picture from the filled texels only"""
    s = A.shape[0] // factor; w = have.astype('f4').reshape(s, factor, s, factor).sum((1, 3)); q = (A * have.reshape(have.shape + (1,) * (A.ndim - 2))).reshape((s, factor, s, factor) + A.shape[2:]).sum((1, 3)); return q / np.maximum(w, 1e-6).reshape(w.shape + (1,) * (A.ndim - 2)), w > 0
