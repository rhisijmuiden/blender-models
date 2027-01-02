"""Textures of the wolf. Everything is a function of the place on the skin in 3D, never of the UV map,
so there are no visible seams. numpy only; every step runs in blocks on all processor cores."""
import os, numpy as np
from concurrent.futures import ThreadPoolExecutor
import wolf_shape as shape
from wolf_shape import V, smooth, HA, HN, head, head_coords, ear_frame

CORES = max(4, (os.cpu_count() or 8) - 4)
TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FSOLE, HSOLE, EYE = range(12)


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
def zone(P, L):
    """masks per point: P in x f z, L island numbers"""
    L = np.where(np.isin(L, (HINDO, HINDI)) & (P[:, 2] > .400), TORSO, L); x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); m = {}; isin = lambda *a: np.isin(L, a).astype('f4'); A = np.stack([x, f, z], -1)
    face = isin(HEAD) * smooth((h + .01) / .03); legs = isin(FOREO, FOREI, HINDO, HINDI, FSOLE, HSOLE); m['face'] = face; m['eye'] = isin(EYE); m['tail'] = isin(TAIL); m['legs'] = legs
    a = np.sqrt((hx / .0200) ** 2 + ((h - .2780) / .0175) ** 2 + ((d + .0410) / .0185) ** 2); m['nose'] = face * smooth((1.0 - a) / .08)
    nos = np.sqrt(((hx - .0105) / .0065) ** 2 + ((h - .2810) / .009) ** 2 + ((d + .0425) / .006) ** 2); m['nostril'] = face * smooth((1. - nos) / .5)
    ml = np.interp(h, [.142, .156, .18, .21, .24, .264, .279], [-.0885, -.0900, -.0885, -.0850, -.0800, -.0735, -.0690]); m['lip'] = face * smooth((h - .140) / .030) * np.exp(-((d - ml) / .0024) ** 2); m['chin'] = face * smooth((h - .12) / .04) * smooth((ml - d) / .004)
    m['muzzle'] = face * smooth((h - .125) / .05)
    A1 = shape.size1(A); c = shape.head1(*shape.EYE); ax, e1, e2 = shape.eye_frame(); q = A1 - c; qa, qe, qu = q @ ax, q @ e1, q @ e2; al = shape.almond(qe, qu); near = face * (qa > 0); m['al'] = np.where(near > .5, al, 9.); m['lid'] = near * smooth((.0034 - al) / .0014); m['corner'] = near * smooth((.0055 - np.hypot(qe + .0125, qu + .0035)) / .003); m['eyering'] = near * np.exp(-(np.maximum(al, 0) / .008) ** 2); m['browspot'] = face * np.exp(-((hx - .021) / .011) ** 2 - ((h - .128) / .015) ** 2) * smooth((d - .000) / .006)
    u, v, w = ear_frame(); E = shape.head1(*shape.EAR['base']); q = A1 - E; t = q @ u / shape.EAR['length']; m['ear'] = isin(EARF, EARB); m['earin'] = isin(EARF) * smooth((t - .27) / .20); m['eart'] = np.clip(t, 0, 1); m['earb'] = isin(EARB) * smooth((t - .26) / .16); k = np.abs(q @ v) / shape.ear_half(t); m['earrim'] = np.clip(smooth((k - .72) / .25) * m['ear'] + smooth((t - .82) / .15) * m['ear'], 0, 1)
    pad, claw = 0 * x, 0 * x
    for name, O, k in (('fore', (FOREO, FOREI, FSOLE), shape.PAW['fore']), ('hind', (HINDO, HINDI, HSOLE), shape.PAW['hind'])):
        fx, ff = shape.FOOT[name]; on = isin(*O) * (z < .05)
        g = np.minimum(np.hypot((x - fx) / (.0215 * k), (f - ff + .009 * k) / (.0185 * k)), 9.)
        for dx, df, sp in ((-.0265, .013, -.10), (-.0100, .030, -.03), (.0100, .030, .05), (.0265, .013, .13)):
            tx, tf = fx + dx * k, ff + df * k; g = np.minimum(g, np.hypot((x - tx - sp * .016) / (.0088 * k), (f - tf - .013 * k) / (.0125 * k))); B = V(tx + sp * .026, tf + .0275 * k, .0165); D = shape.unit(V(sp * .013, .0125, -.0080)); q = A - B; s = q @ D; r = np.sqrt(np.maximum((q * q).sum(1) - s * s, 0)); claw = np.maximum(claw, on * smooth((s + .0015) / .0016) * smooth((.0068 - r) / .001))
        pad = np.maximum(pad, on * smooth((1.05 - g) / .12) * smooth((.0115 - z) / .003))
    m['pad'] = pad; m['claw'] = claw; m['paw'] = legs * smooth((.085 - z) / .03)
    trunk = (1 - face) * (1 - m['ear']) * (1 - legs) * (1 - m['tail']) * (1 - m['eye']); m['trunk'] = trunk
    top = np.interp(f, [-.45, -.36, -.17, .04, .21, .30, .40, .47], [.70, .757, .765, .764, .797, .815, .86, .89]); bot = np.interp(f, [-.45, -.27, -.17, -.07, .04, .13, .21, .29, .35, .40, .45], [.55, .535, .538, .512, .462, .428, .416, .43, .47, .57, .72]); m['up'] = np.clip((z - bot) / (top - bot), 0, 1); m['ruff'] = trunk * smooth((f - .25) / .12)
    hi = smooth((.68 - z) / .22) * smooth((x - .010) / .045) * smooth((-.13 - f) / .11); fo = smooth((.54 - z) / .13) * smooth((x - .025) / .035) * smooth((f - .07) / .07) * smooth((.36 - f) / .07); m['leg'] = np.maximum(legs, trunk * np.maximum(hi, fo)); m['tailt'] = m['tail'] * np.clip((.70 - z) / .45, 0, 1); m['lower'] = m['leg'] * smooth((.42 - z) / .16)
    m['cheek'] = np.exp(-((h - .055) / .05) ** 2 - ((d + .075) / .030) ** 2) * smooth((hx - .025) / .02) * (face + trunk > .5)
    return {k: np.asarray(a, 'f4') for k, a in m.items()}


def fur_length(m):
    """0 = bare, 1 = longest"""
    bare = 1 - np.clip(np.maximum.reduce([m['eye'], m['nose'], m['lid'], m['nostril'], m['lip'] * .8, m['pad'], m['claw']]), 0, 1); l = .78 + .22 * np.maximum(m['ruff'], smooth((m['up'] - .8) / .2) * m['trunk']); l = l * (1 - m['lower']) + .32 * m['lower']; l = l * (1 - m['paw']) + .22 * m['paw']
    l = l * (1 - m['tail']) + m['tail']; fc = np.clip(.30 + .30 * m['cheek'] - .14 * m['muzzle'] - .12 * m['eyering'], .12, 1); l = l * (1 - m['face']) + fc * m['face']; l = np.where(m['ear'] > 0, .25 + .20 * m['earin'] * (1 - m['eart']), l); return np.clip(l, 0, 1) * bare


def long_fur(m): return np.clip(m['ruff'] + m['tail'] + .45 * m['trunk'] * (1 - m['ruff']) + .6 * m['cheek'], 0, 1)


def flow(P, N, L, noise=None):
    """direction in which the hairs lie"""
    s = np.where(P[:, :1] < 0, V(-1, 1, 1), 1.); d = shape.lay(P) * s; u, v, w = ear_frame(); k = np.isin(L, (EARF, EARB)); d[k] = (u * s)[k]
    if noise is not None: a = .16 * noise.fbm(P, .05, 2) + .10 * noise.fbm(P, .012, 1, True); d = unit(d) + unit(np.cross(N, d)) * a[:, None]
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
    for r, k in ((.002, .8), (.006, 1.), (.016, 1.), (.04, .9), (.09, .6)): d = np.clip(skin.value((P + N * r)), 0, r); o = o + k * (1 - d / r); w += k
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
COATS = ('', '-dark')


def coat(name, P, N, D, L, no, fine, clump, tuft, fur):
    """colour of the hair in linear light. Borders follow the hairs: a colour runs on along the lock it lies in"""
    run = (clump * .0045 + tuft * .0120 + fine * .0015) * np.clip(fur * 1.5, 0, 1); P = P - D * run[:, None]; m = zone(P, L); x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); big = no.fbm(P, .22, 2); mid = no.fbm(P, .055, 3, True); up = np.maximum(m['up'], .42 * smooth((x - .045) / .035) * smooth((-.10 - f) / .08) * m['trunk']) + .05 * mid + .04 * big
    full = lambda c: np.broadcast_to(lin(c), (len(P), 3)).astype('f4').copy(); cl = lambda w: np.clip(w, 0, 1).astype('f4')
    mix = lambda a, b, w: a * (1 - cl(w)[:, None]) + b * cl(w)[:, None]; tr, fc, lg, tl, ru = (m[k] for k in ('trunk', 'face', 'leg', 'tail', 'ruff')); tr = tr * (1 - lg); ru = ru * (1 - lg); out = N[:, 0] * np.sign(P[:, 0]); thigh = lg * smooth((z - .30) / .22); t = m['tailt'] + .03 * mid
    grain = .55 * clump + .45 * tuft + .55 * fine                                        # which hairs show their dark tips
    tips = lambda a: smooth((a * 1.20 - .42 + .24 * grain) / .90)                         # a = how dark the place is, 0..1
    saddle = smooth((up - .42) / .45) * (1 - .35 * np.exp(-((f - .10) / .035) ** 2) * smooth((.9 - up) / .2)); spine = smooth((.045 - x) / .035) * smooth((up - .85) / .1)
    line = smooth((.011 - np.abs(x - .068 + .004 * mid)) / .006) * lg * (f > 0) * smooth((z - .10) / .05) * smooth((.42 - z) / .06) * (N[:, 1] > .2)            # dark line down the front leg
    white = np.maximum.reduce([fc * smooth((-.060 + .022 * smooth((h - .11) / .06) - d) / .022) * smooth((h - .00) / .03) * .95, m['cheek'] * .45, m['browspot'] * .60, fc * smooth((h - .17) / .05) * smooth((hx - .016) / .010) * smooth((.262 - h) / .02) * .85])
    mask = fc * smooth((d + .066) / .04) * smooth((.175 - h) / .07); nosebridge = fc * smooth((.020 - hx) / .010) * smooth((h - .13) / .04) * smooth((d + .045) / .01)
    eyeline = np.clip(m['eyering'] ** 2 * .9 + m['corner'] + fc * np.exp(-((d + .020 + (h - .105) * .55) / .006) ** 2) * smooth((.118 - h) / .01) * smooth((h - .040) / .03) * .55, 0, 1); ruff_line = ru * np.exp(-((f - .275 - .25 * (z - .62)) / .035) ** 2) * smooth((z - .55) / .1)
    spot = tl * np.exp(-((z - .615) / .035) ** 2) * (N[:, 1] < -.2); rim = m['earrim']
    if name in ('', None):                                                  # grey wolf
        c = full((134, 128, 117)); c = mix(c, full((158, 151, 139)), .45 + .35 * big); c = mix(c, full((140, 116, 90)), tr * (.32 * smooth((up - .20) / .2) * smooth((.70 - up) / .25) + .08 * mid) + .65 * lg * (1 - .6 * thigh) * smooth((out + .5) / .8) + .30 * mask); c = mix(c, full((208, 199, 181)), np.maximum.reduce([tr * .80 * smooth((.17 - up) / .20), lg * .75 * smooth((.10 - out) / .9) * (1 - .3 * thigh), white, .30 * m['paw'], ru * smooth((.48 - up) / .36) * smooth((.098 - x) / .075) * .9]))
        c = mix(c, full((150, 110, 76)), m['earb'] * .80 * (1 - rim * .5)); c = mix(c, full((216, 200, 174)), m['earin'] * .65); c = mix(c, full((118, 98, 78)), nosebridge * .85)
        a = np.maximum.reduce([tr * (.30 + .52 * saddle + .22 * spine) * smooth((up - .02) / .22) + .14 * lg + .42 * thigh * smooth((out + .2) / .6), ruff_line * .72, mask * .66, tl * (.34 + .30 * smooth((-N[:, 1] - .1) / .5)), .55 * line, rim * .55, fc * .20, .62 * m['ear'] * smooth((.48 - m['eart']) / .2), .45 * ru * np.exp(-((h + .012) / .018) ** 2) * (d < -.03)]); a = np.where(white > .5, a * .25, a); c = mix(c, full((98, 88, 76)), tips(a + .22) * .55 * (1 - white)); c = mix(c, full((36, 33, 31)), tips(a) * .93 * (a > .02)); k = np.maximum.reduce([tl * smooth((t - .80) / .08), spot * .9, eyeline * .9]); c = mix(c, full((26, 22, 21)), k)
    else:                                                                   # dark wolf: black with grizzled grey below
        low = smooth((-.095 - d) / .075) * fc; white = white * (1 - .9 * low)
        c = full((98, 90, 80)); c = mix(c, full((134, 124, 110)), .35 + .35 * big); c = mix(c, full((92, 72, 55)), .35 * tr * mid * (mid > 0) + .35 * lg); c = mix(c, full((158, 148, 132)), np.maximum.reduce([white * .62, tr * .45 * smooth((.22 - up) / .2), ru * smooth((.42 - up) / .3) * .45, m['earin'] * .5]))
        a = np.maximum.reduce([tr * (.66 + .34 * saddle), ru * .80, mask * .86, tl * .84, lg * (.74 + .15 * m['paw']), m['earb'] * .85, rim * .9, nosebridge * .8, fc * (.58 + .24 * low)]); a = a - .25 * white - .18 * tr * np.exp(-((f - .08) / .06) ** 2) * smooth((.8 - up) / .2) - .10 * tr * smooth((.35 - up) / .2); c = mix(c, full((30, 27, 26)), tips(a) * .96); c = mix(c, full((15, 13, 13)), np.maximum.reduce([tl * smooth((t - .78) / .1), eyeline * .85, spot * .6]))
    c = c * (1 + .05 * no.fbm(P, .012, 2) + .05 * big)[:, None]; return c


# ---------------------------------------------------------------- the whole skin at once
def bake(work, skin, M, size, no):
    """per filled texel: place, normal, hairs, relief. M = the full mesh. Returns what the coats need."""
    from wolf_mesh import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(3, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx]; w = W[ry, rx].astype('f8'); T = M['T'][tri]; del W
    bl = M['X'] * V(1, -1, 1); nl = M['N'] * V(1, -1, 1); L = M['L'][tri].astype('i4'); a3 = bl[M['T']]; print('  texels', len(tri), 'size mm', round(1000 * float(np.sqrt(np.linalg.norm(np.cross(a3[:, 1] - a3[:, 0], a3[:, 2] - a3[:, 0]), axis=1).sum() / 2 / len(tri))), 3), flush=True)     # from here on: x f z

    def place(s):
        P = (bl[T[s]] * w[s][:, :, None]).sum(1); n0 = unit((nl[T[s]] * w[s][:, :, None]).sum(1)); l = L[s]; own = l != EYE; Q = P.copy(); n = n0.copy()
        if own.any():
            q = P[own]; sx = np.where(q[:, 0] < 0, -1, 1.)[:, None] * V(1, 0, 0) + V(0, 1, 1); a = q * sx; out = n0[own] * sx; go = np.zeros(len(a))
            for _ in range(4): go = np.clip(go - .8 * skin.value(a + out * go[:, None]), -.006, .006)          # straight along the mesh normal, so that neighbours never land on different locks
            a = a + out * go[:, None]; soft = np.isin(l[own], (TORSO, TAIL, FOREO, FOREI, HINDO, HINDI)) & (q[:, 2] > .10); g = unit(np.where(soft[:, None], skin.normal(a, 3.), skin.normal(a, 1.))); g2 = g * sx; ok = (g2 * n0[own]).sum(1) > .15
            Q[own] = np.where(ok[:, None], a * sx, q); n[own] = np.where(ok[:, None], g2, n0[own])
        return Q.astype('f4'), n.astype('f4'), n0.astype('f4')
    P, N, N0 = blocks(place, len(tri)); print('  placed', len(P), flush=True)

    def surface(s):
        p, n, l = P[s].astype('f8'), N[s].astype('f8'), L[s]; m = zone(p, l); D = flow(p, n, l, no); fur = fur_length(m); lng = long_fur(m); E = []; soft = np.isin(l, (TORSO, TAIL, FOREO, FOREI, HINDO, HINDI))[:, None]; bend = np.where(soft[:, 0], 22, 70)
        for e in (.005, -.005):                                                    # the hair direction a little further on
            q = p + D * e; sx = np.where(q[:, :1] < 0, V(-1, 1, 1), 1.); g = unit(np.where(soft, skin.normal(q * sx, 5.), skin.normal(q * sx, 1.))) * sx; g = np.where((dot(g, n) > .3)[:, None], g, n); E.append(flow(q, g, l, no))
        B = (E[0] - E[1]) / .010; B = B * np.minimum(1, bend / np.maximum(np.sqrt(dot(B, B)), 1e-6))[:, None]; across = np.cross(n, D) * .00010
        def hairs(cell, length, shift, k3=(-1, 0, 1)): return sum(strands(no, p + across * k, D, B, cell, length, shift) for k in k3) / len(k3)
        a = hairs(.00042, .0095, 0.) * 1.3; b = hairs(.0009, .019, 31.) * 1.08; fine = a * .60 + b * .55; short = hairs(.0014, .012, 77., (0,)); c = hairs(.0019, .036, 57., (0,)); clump = short * (1 - lng) + c * lng; tuft = hairs(.0052, .050, 11., (0,)) * lng + hairs(.0034, .020, 19., (0,)) * (1 - lng) * .5
        fl = np.clip(fur * 1.5, 0, 1); hf = (.00013 * fine + (.00014 + .00022 * lng) * clump + (.00010 + .00060 * lng) * tuft) * fl
        nose = np.clip(m['nose'], 0, 1); hs = np.zeros(len(p)); k = nose > .01
        if k.any(): d1, d2 = worley(p[k], .0021); hs[k] += nose[k] * (.00026 * smooth((d2 - d1) / .28) - .00006 * d1)
        k = m['pad'] > .01
        if k.any(): d1, d2 = worley(p[k], .0017); hs[k] += m['pad'][k] * .00022 * smooth((d2 - d1) / .3)
        hs += no.fbm(p, .0025, 2) * .00005 * np.maximum(m['lid'], m['claw']); H = hf + hs - .0004 * m['pad']
        return tuple(a.astype('f4') for a in (H, fine, clump, tuft, skin_ao(skin, np.abs(p) * V(1, 0, 0) + p * V(0, 1, 1), np.where(p[:, :1] < 0, n * V(-1, 1, 1), n)), fur, D))
    H, fine, clump, tuft, ao, fur, D = blocks(surface, len(tri), 120000); print('  hairs', flush=True)
    # relief -> normal, with the real size of every texel
    full = np.zeros((size, size), 'f4'); full[ry, rx] = H; PP = np.zeros((size, size, 3), 'f4'); PP[ry, rx] = P

    def slope(s):
        y, x = ry[s], rx[s]; g = []
        for dy, dx in ((0, 1), (1, 0)):
            y1, x1, y0, x0 = np.minimum(y + dy, size - 1), np.minimum(x + dx, size - 1), np.maximum(y - dy, 0), np.maximum(x - dx, 0); a = filled[y1, x1]; b = filled[y0, x0]; y1, x1 = np.where(a, y1, y), np.where(a, x1, x); y0, x0 = np.where(b, y0, y), np.where(b, x0, x)
            g += [PP[y1, x1] - PP[y0, x0], full[y1, x1] - full[y0, x0]]
        Pu, hu, Pv, hv = g; E, F, G = dot(Pu, Pu), dot(Pu, Pv), dot(Pv, Pv); det = E * G - F * F; ok = (det > 1e-16) & (E < (.006) ** 2) & (G < (.006) ** 2); det = np.where(ok, det, 1); a = (G * hu - F * hv) / det; b = (E * hv - F * hu) / det
        gr = np.where(ok[:, None], Pu * a[:, None] + Pv * b[:, None], 0); l = np.sqrt(dot(gr, gr)); gr = gr * (np.minimum(l, 1.3) / np.maximum(l, 1e-9))[:, None]; return unit(N[s] - gr).astype('f4')
    NN = blocks(slope, len(tri)); print('  relief', flush=True)
    return dict(size=size, ry=ry, rx=rx, R=R, C=C, have=have, tri=tri, w=w.astype('f4'), P=P, N=N, L=L, NN=NN, fine=fine, clump=clump, tuft=tuft, D=D, ao=ao, fur=fur)


def spread(B, values, empty):
    """texel list -> picture, islands grown outwards so that no border shows"""
    s = B['size']; A = np.empty((s, s) + values.shape[1:], 'f4'); A[:] = empty; A[B['ry'], B['rx']] = values; A = A[B['R'], B['C']]; return fill(A, B['have'])


def fill(A, have):
    """the empty rest gets the average of its surroundings, for the small mip levels and the far model"""
    if have.all() or A.shape[0] < 4: return A
    a, h = shrink(A, have, 2); a = fill(a, h).astype('f4'); return np.where(have.reshape(have.shape + (1,) * (A.ndim - 2)), A, a.repeat(2, 0).repeat(2, 1))


def colours(B, name, no):
    """base colour (sRGB) and roughness per texel"""
    dark = name == '-dark'

    def f(s):
        P, N, L = B['P'][s].astype('f8'), B['N'][s].astype('f8'), B['L'][s]; m = zone(P, L); fine, clump, tuft, ao, fur = (B[k][s] for k in ('fine', 'clump', 'tuft', 'ao', 'fur')); c = coat(name, P, N, B['D'][s].astype('f8'), L, no, fine, clump, tuft, fur); one = lambda k: np.clip(m[k], 0, 1)[:, None]; col = lambda q: lin(q)[None, :]; lng = long_fur(m)
        k = np.clip(1 + .14 * fine + clump * (.06 + .09 * lng) + tuft * (.03 + .12 * lng), .40, 1.7); c = c * (1 + (k - 1) * np.clip(fur * 2.2, 0, 1))[:, None]; c = c * (.60 + .40 * ao)[:, None]; r = .74 - .06 * fine * np.clip(fur * 2, 0, 1) - .04 * clump; z = P[:, 2]; hx, h, d = head_coords(P); sm = no.fbm(P, .007, 2); mid = no.fbm(P, .035, 2, True)
        mix = lambda a, b, w: a * (1 - w) + b * w
        ei = m['earin'] * np.exp(-((m['eart'] - .28) / .20) ** 2) * (1 - m['earrim']); c = mix(c, col((84, 64, 56)) * (1 + .25 * clump)[:, None], np.clip(ei * (.75 - .25 * clump), 0, .9)[:, None])
        dots = np.zeros(len(P)); wh = m['muzzle'] * smooth((h - .205) / .012) * smooth((.255 - h) / .008) * smooth((hx - .018) / .006) * smooth((-.045 - d) / .006) * (d > -.073)
        for i, dd in enumerate((-.050, -.0565, -.063, -.0690)): hh = (h + .0035 * (i % 2)) / .0085; dots = np.maximum(dots, smooth((.0011 - np.hypot((hh - np.round(hh)) * .0085, d - dd)) / .0006))
        c = mix(c, col((40, 32, 29)), (dots * wh * .55)[:, None])                         # roots of the whiskers
        n = np.clip(m['nose'], 0, 1); c = mix(c, col((27, 24, 25)) * (1 + .15 * sm)[:, None], n[:, None]); r = mix(r, .40 + .05 * sm, n); dk = np.clip(1.2 - ao, 0, 1) * m['nostril']; c = mix(c, col((6, 5, 5)), np.clip(dk * 1.6, 0, 1)[:, None]); lk = np.clip(m['lip'] * 1.1, 0, 1) * (1 - n); c = mix(c, col((26, 21, 20)), lk[:, None]); r = mix(r, .55, lk)
        l = np.clip(one('lid') + one('corner'), 0, 1); c = mix(c, col((16, 13, 12)), l); r = mix(r, .38, l[:, 0]); k = m['pad']; c = mix(c, col((38, 34, 33)) * (1 + .15 * sm)[:, None], k[:, None]); r = mix(r, .82, k); k = m['claw']; c = mix(c, col((44, 38, 34)) * (1 + .2 * sm)[:, None], k[:, None]); r = mix(r, .45, k)
        du = np.clip(smooth((.16 - z) / .16) ** 1.5 * (.42 + .25 * mid + .15 * sm), 0, .5) * (L != EYE); c = mix(c, col((140, 114, 84)), (du * (.45 if dark else .6))[:, None]); r = mix(r, .88, du)
        # eye: amber, a dark ring round it and a round pupil
        k = L == EYE
        if k.any():
            ax, e1, e2 = shape.eye_frame(); q = unit(np.abs(P[k]) * V(1, 0, 0) + P[k] * V(0, 1, 1) - head(*shape.EYE)); fw = unit(ax + V(-.10, .12, .0)); u1 = unit(np.cross(V(0, 0, 1), fw)); u2 = np.cross(fw, u1); a, b = q @ u1, q @ u2; rr = np.sqrt(a * a + b * b); rr = np.where(q @ fw < 0, 2 - rr, rr); an = np.arctan2(b, a); st = no.lin(no.soft, np.stack([an * 14, rr * 3, rr * 0], -1)) * .5 + no.lin(no.soft2, np.stack([an * 30, rr * 5, rr * 0 + 7], -1)) * .5
            v = mix(col((206, 146, 48)), col((132, 78, 24)), np.clip(smooth((rr - .40) / .28) + .30 * st, 0, 1)[:, None]); v = mix(v, col((232, 186, 92)), (np.exp(-((rr - .36) / .07) ** 2) * .5)[:, None]); v = mix(v, col((4, 4, 5)), smooth((.27 - rr) / .03)[:, None]); v = mix(v, col((26, 17, 11)), smooth((rr - .64) / .07)[:, None]); v = mix(v, col((60, 48, 42)), smooth((rr - .80) / .08)[:, None]); c[k] = v; r[k] = .06
        return np.clip(srgb(np.clip(c, 0, 1)), 0, 1).astype('f4'), np.clip(r, .04, 1).astype('f4')
    return blocks(f, len(B['tri']), 120000)


def tangent_map(M, tangents, normals_picture, size):
    """object-space normals (picture, x f z) -> tangent-space picture for one mesh level"""
    from wolf_mesh import raster, dilate_index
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
