"""Textures of the longhorn calf. Every point of the calf has a matching place on the cow (`like_cow`), so that the
masks and coats of the cow fall on the right parts; hairs, relief and eyes are made in the calf's own metres."""
import os, numpy as np
import calf_shape as shape
import longhorn_paint as cow
from calf_shape import V, smooth, POLL, HA, HN, head, ear_frame
from longhorn_paint import COATS, TORSO, HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, TAIL, FCLEFT, HCLEFT, FSOLE, HSOLE, HORN, EYE, LASH, blocks, unit, dot, Noise, strands, worley, lin, srgb, spread, shrink, tangent_map


# ---- calf place -> place on the cow ----
KF = ([-.410, -.370, -.283, -.185, -.090, .030, .212, .285, .392, .436], [-.99, -.93, -.715, -.47, -.25, .02, .408, .56, .775, .855])
KZ = ([0, .047, .068, .086, .255, .300, .370, .455, .530, .600, .670, .750, .862], [0, .078, .116, .148, .435, .505, .600, .665, .800, .950, 1.12, 1.305, 1.415])
KX = ([0, .060, .092, .200], [0, .115, .225, .420])
KH = ([-.030, 0, .080, .140, .229], [-.055, 0, .152, .355, .505])
def lerp(v, K):
    """straight between the points, and on with the last slope outside them"""
    a, b = (np.asarray(k, 'f8') for k in K); y = np.interp(v, a, b); lo, hi = (b[1] - b[0]) / (a[1] - a[0]), (b[-1] - b[-2]) / (a[-1] - a[-2]); return y + np.minimum(v - a[0], 0) * lo + np.maximum(v - a[-1], 0) * hi


def head_coords(P):
    q = P - POLL; return np.abs(P[:, 0]), q @ HA, q @ HN


def like_cow(P, L):
    s = np.sign(P[:, 0]) + (P[:, 0] == 0); ax = np.abs(P[:, 0]); body = np.stack([s * lerp(ax, KX), lerp(P[:, 1], KF), lerp(P[:, 2], KZ)], -1); hx, h, d = head_coords(P)
    top = np.stack([s * hx * np.interp(h, [.08, .14], [1.80, 1 / shape.MK]), 0 * h, 0 * h], -1) + cow.POLL + np.outer(lerp(h, KH), cow.HA) + np.outer(d / shape.MK, cow.HN)
    w = np.where(np.isin(L, (HEAD, EARF, EARB, EYE, LASH)), 1., smooth((P[:, 1] - .300) / .092) * (L == TORSO))[:, None]; return body * (1 - w) + top * w


def zone(P, L):
    """masks per point: P in x f z, L island numbers"""
    m = cow.zone(like_cow(P, L), L); x, f, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; hx, h, d = head_coords(P); isin = lambda *a: np.isin(L, a); m['udder'] = np.zeros(len(P), 'f4')
    ex, eh, ed = shape.EYE; k = shape.EK; c = (h - eh) / k; e2 = (d - ed) / k + c * .08; r1, off = shape.LID; al = np.maximum(np.sqrt(c * c + (e2 + off) ** 2) - r1, np.sqrt(c * c + (e2 - off) ** 2) - r1); near = isin(HEAD) * (hx > .03)
    m['lid'] = (near * smooth((.0050 - al) / .0035)).astype('f4'); m['eyering'] = (near * np.exp(-(np.maximum(al, 0) / .016) ** 2)).astype('f4')
    u, v, w = ear_frame(); E = head(*shape.EAR['base']); t = (np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - E) @ u / shape.EAR['length']; m['earin'] = (isin(EARF) * smooth((t - .25) / .16)).astype('f4'); m['eart'] = np.clip(t, 0, 1).astype('f4')
    k = shape.HOOF; m['hoof'] = 0; cor = 0
    for name, O in (('fore', (FOREO, FOREI, FCLEFT, FSOLE)), ('hind', (HINDO, HINDI, HCLEFT, HSOLE))):
        fx, ff = shape.FOOT[name]; on = isin(*O) & (z < .125 * k); line = .068 * k + .30 * np.clip(f - ff, -.06 * k, .035 * k); cleft = np.abs(x - fx) < .012 * k
        a = on * np.where(cleft, smooth((.055 * k - z) / (.006 * k)), smooth((line - z) / .0018)); claw = on * smooth((1.05 - np.sqrt(((f - ff + .0275) / .0066) ** 2 + ((z - .0635) / .0085) ** 2)) / .12) * (f - ff < -.021); m['hoof'] = m['hoof'] + np.maximum(a, claw); cor = cor + on * (line - z)
    m['hoof'] = np.clip(m['hoof'], 0, 1).astype('f4'); m['hoofz'] = np.asarray(cor, 'f4'); return m


def fur_length(m):
    """0 = bare, 1 = longest; the coat of a calf is fluffier than that of a cow, also on legs, ears and face"""
    bare = 1 - np.clip(np.maximum.reduce([m['eye'], m['lash'], m['nose'], m['hoof'], m['lid'], m['nostril'], m['lip'] * .9]), 0, 1)
    l = .78 + .22 * np.maximum.reduce([m['back'] * .75, m['neck'], m['poll'], m['switch'], m['belly']]); l = l * (1 - m['leg']) + .52 * m['leg']; l = np.where(m['ear'] > 0, .68, l)
    l = l * (1 - .55 * m['muzzle']) - .12 * m['eyering']; return np.clip(l, 0, 1) * bare


def flow(P, N, L, noise=None):
    O = like_cow(P, L); x, f, z = O[:, 0], O[:, 1], O[:, 2]; s = np.sign(x) + (x == 0); ax = np.abs(x); d = np.zeros_like(P)
    side = smooth(ax / .16); d[:, 1] = -1; d[:, 2] = -.18 - .55 * side * smooth((1.25 - z) / .35)                      # trunk: back and down
    def mix(w, v):
        nonlocal d; w = w[:, None]; d = d * (1 - w) + unit(v) * w
    vec = lambda a, b, c: np.stack([np.broadcast_to(a, x.shape), np.broadcast_to(b, x.shape), np.broadcast_to(c, x.shape)], -1).astype('f8')
    mix(smooth((f - .35) / .3), vec(0, -.75, -.65))                                                                # neck
    mix(smooth((-.45 - f) / .25) * smooth((1.15 - z) / .3), vec(0, -.45, -1))                                          # thigh
    mix(smooth((.86 - z) / .22) * smooth((ax - .03) / .05) * ((np.abs(f - .40) < .16) | (f < -.42)), vec(0, -.12, -1))      # legs
    mix(smooth((.68 - z) / .06) * (f > -.42) * (f < .28), vec(0, -1, 0)); mix((np.isin(L, (TAIL,))).astype('f8'), vec(0, 0, -1))
    # flank: a whorl where the hair of thigh and belly meet
    c = V(0, -.42, .93); v = O - c; r = np.sqrt(v[:, 1] ** 2 + v[:, 2] ** 2); w = np.exp(-(r / .11) ** 2) * (ax > .12); mix(w * .8, np.stack([0 * r, v[:, 1] * .5 - v[:, 2], v[:, 2] * .5 + v[:, 1]], -1) + 1e-6)
    # head: everything runs away from the whorl on the forehead
    wc = head(0, .052, .030); v = P - wc; cr = np.cross(N, v); r = np.sqrt((v * v).sum(1)); on = np.isin(L, (HEAD,)) | ((L == TORSO) & (f > .70)); hv = unit(v) + unit(cr) * (.9 * np.exp(-(r / .040) ** 2) + .10)[:, None]
    mix(np.where(L == HEAD, 1, smooth((f - .68) / .10)) * on, hv); mix(np.isin(L, (HEAD,)) * smooth((.83 - f) / .07), vec(0, -.75, -.65))
    u, _, _ = ear_frame(); mix(np.isin(L, (EARF, EARB)).astype('f8'), np.stack([u[0] * s, np.full_like(x, u[1]), np.full_like(x, u[2])], -1))
    if noise is not None:
        a = .15 * noise.fbm(P, .045, 2) + .08 * noise.fbm(P, .014, 1, True); d = unit(d) + unit(np.cross(N, d)) * a[:, None]
    d = d - N * dot(N, d)[:, None]; return unit(d)


def skin_ao(skin, P, N):
    o = 0; w = 0
    for r, k in ((.003, 1.), (.008, 1.), (.020, 1.), (.045, .9), (.09, .6)): d = np.clip(skin.value((P + N * r)), 0, r); o = o + k * (1 - d / r); w += k
    return np.clip(1 - 1.10 * o / w, .14, 1)


# ---- the coats of the cow, lighter and softer: a second colour mixed in, and how much of it ----
SOFT = {'': ((178, 104, 60), .24), '-speckled': ((232, 214, 188), .16), '-brindle': ((168, 122, 82), .24), '-black-pied': ((74, 58, 50), .10), '-dun': ((220, 190, 146), .36)}
def coat(name, P, N, L, m, no, fine, clump):
    O = like_cow(P, L); c, skin, nose = cow.coat(name, O, N, L, m, no, fine, clump); q, w = SOFT[name]; z = P[:, 2]; c = c * (1 - w) + lin(q) * w
    pale = lin((226, 200, 166)); k = (.30 * m['belly'] * smooth((P[:, 1] + .17) / .05) + .18 * m['eyering'] * (1 - m['lid']) + .10 * m['muzzle'] * (1 - m['nose']))[:, None] * (1 if name in ('', '-dun', '-brindle') else .3); c = c * (1 - k) + pale * k          # pale belly, rings round the eyes
    return c, skin, nose * .8 + lin((176, 128, 118)) * .2


def bake(work, skin, M, size, no):
    """per filled texel: place, normal, masks, hairs, relief. M = the full mesh. Returns what the coats need."""
    from longhorn_mesh import raster, dilate_index
    idx, W = raster(M['UV'], size); filled = idx >= 0; R, C, have = dilate_index(filled, max(3, size // 340)); ry, rx = np.nonzero(filled); tri = idx[ry, rx]; w = W[ry, rx].astype('f8'); T = M['T'][tri]; del W
    bl = M['X'] * V(1, -1, 1); nl = M['N'] * V(1, -1, 1); L = M['L'][tri].astype('i4')                                      # from here on: x f z

    def place(s):
        P = (bl[T[s]] * w[s][:, :, None]).sum(1); n0 = unit((nl[T[s]] * w[s][:, :, None]).sum(1)); l = L[s]; own = ~np.isin(l, (HORN, EYE, LASH)); Q = P.copy(); n = n0.copy()
        if own.any():
            m = np.abs(P[:, 0]); q = P[own]; sx = np.where(q[:, 0] < 0, -1, 1.)[:, None] * V(1, 0, 0) + V(0, 1, 1); a = q * sx; a = skin.project(a, far=.007); g = unit(skin.normal(a, 1.0)); g2 = g * sx; ok = (g2 * n0[own]).sum(1) > .15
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
        a = hairs(.00050, .0100, 0.) * 1.3; b = hairs(.0009, .015, 31.) * 1.08; c = hairs(.0017, .020, 77.); fine = a * .62 + b * .52; clump = c
        lng = np.maximum(m['switch'], m['poll'] * .45); long = strands(no, p, D, B, .0021, .045, 11.); clump = clump * (1 - .5 * lng) + long * lng * .9
        hf = (.00025 * fine + .00027 * clump) * np.clip(fur * 1.5, 0, 1) * (1 + .9 * lng)
        # skin: pebbled nose, wrinkled lids and udder
        nose = np.clip(m['nose'], 0, 1); hs = np.zeros(len(p)); k = nose > .01
        if k.any(): d1, d2 = worley(p[k], .0032); hs[k] += nose[k] * (.00045 * smooth((d2 - d1) / .28) - .00011 * d1)
        k = (m['udder'] > .02) | (m['lid'] > .02) | (m['earin'] > .02)
        hs += no.fbm(p, .004, 2) * .00012 * np.maximum.reduce([m['udder'], m['lid'], m['nostril'], nose * .4])
        # hoof: faint growth rings
        hr = np.zeros(len(p)); t = np.zeros(len(p))
        k = m['hoof'] > .01
        if k.any(): hz = m['hoofz'][k]; hr[k] += m['hoof'][k] * (.00018 * np.sin(2 * np.pi * (hz + .0010 * no.fbm(p[k], .018, 2)) / .0056) + .00022 * no.lin(no.fine, p[k] * V(420, 420, 22)) + .00014 * no.fbm(p[k], .010, 2))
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


def colours(B, name, no):
    """base colour (sRGB) and roughness per texel"""
    def f(s):
        P, N, L = B['P'][s].astype('f8'), B['N'][s].astype('f8'), B['L'][s]; m = zone(P, L); fine, clump, t, ao, fur = (B[k][s] for k in ('fine', 'clump', 't', 'ao', 'fur')); c, skin, nose = coat(name, P, N, L, m, no, fine, clump); one = lambda k: np.clip(m[k], 0, 1)[:, None]; col = lambda q: lin(q)[None, :]
        lng = np.maximum(m['switch'], m['poll'] * .45); k = np.clip(1 + .13 * fine + clump * (.042 + .09 * lng), .34, 1.75); c = c * (1 + (k - 1) * np.clip(fur * 2.2, 0, 1))[:, None]; c = c * (1 + np.clip(k - 1, 0, 1)[:, None] * np.array([.16, .05, -.06]))         # tips warmer
        c = c * (.62 + .38 * ao)[:, None]; r = .70 - .07 * fine * np.clip(fur * 2, 0, 1) - .05 * clump; x, f_, z = P.T; sm = no.fbm(P, .008, 2); mid = no.fbm(P, .03, 2, True)
        mix = lambda a, b, w: a * (1 - w) + b * w
        # bare skin
        ei = m['earin'] * np.exp(-((m['eart'] - .30) / .26) ** 2); c = mix(c, skin * .62 * (1 + .25 * clump)[:, None], (ei * .62)[:, None])
        n = np.clip(np.maximum(m['nose'], m['lip'] * .85), 0, 1); wet = nose * (1 + .13 * sm + .12 * mid)[:, None]; c = mix(c, wet, n[:, None]); r = mix(r, .36 + .06 * sm, n); dk = np.clip(1.15 - ao, 0, 1) * one('nostril')[:, 0]; c = mix(c, col((20, 12, 12)), np.clip(dk * 1.5, 0, .95)[:, None]); r = mix(r, .6, np.clip(dk * 1.3, 0, 1))
        lk = np.clip(m['lip'] * (.80 - ao) * 2.0, 0, .9); c = mix(c, col((22, 13, 12)), lk[:, None]); r = mix(r, .85, lk); ch = m['chin'] * (1 - n); c = mix(c, c * 1.25 + .02, (ch * .5)[:, None]); l = one('lid'); c = mix(c, col((26, 19, 17)), l); r = mix(r, .36, l[:, 0]); c = mix(c, col((40, 26, 20)), one('eyering') ** 2 * .45 * (1 - l))
        c = mix(c, col((14, 10, 9)), one('lash')); r = mix(r, .5, m['lash'])
        k = m['hoof'] > .003
        if k.any():
            hz = m['hoofz'][k]; s1 = no.fbm(P[k], .014, 3); s2 = no.lin(no.fine, P[k] * V(300, 300, 14)); v = mix(col((62, 51, 44)), col((112, 94, 76)), np.clip(.35 + .30 * s1 + .18 * s2 + 7 * (hz - .018), 0, 1)[:, None]); v = mix(v, col((150, 128, 100)), (smooth((z[k] * -1 + .012) / .012) * .5)[:, None]); w = m['hoof'][k]; c[k] = mix(c[k], v * (.6 + .4 * ao[k])[:, None], w[:, None]); r[k] = mix(r[k], .64 + .07 * s1, w)
        # a little dust near the ground and on the back
        du = smooth((.24 - z) / .24) ** 1.6 * (.44 + .30 * mid + .15 * sm) + .10 * m['back'] * smooth(mid) + .06 * m['belly'] * smooth(mid) + .20 * m['hoof'] * smooth(.5 + sm * .6); du = np.clip(du * (1 - .55 * m['hoof']), 0, .72) * (L != EYE) * (1 - n * .8); dc = col((146, 120, 88)) * (1 + .12 * sm)[:, None]; c = mix(c, dc, (du * .74)[:, None]); r = mix(r, .88, du * .8)
        # eye: dark brown, wide pupil lying flat, bluish rim
        k = L == EYE
        if k.any():
            q = np.abs(P[k]) * V(1, 0, 0) + P[k] * V(0, 1, 1) - head(*shape.EYE); ax = unit(V(1, .10, .05)); q = unit(q); fw = unit(V(0, 1, 0) - ax * ax[1]); up = np.cross(ax, fw); up = up * np.sign(up[2]); a, b = q @ fw, q @ up; a, b = a * .94 - b * .34, b * .94 + a * .34; rr = np.sqrt(a * a + b * b); an = np.arctan2(b, a); st = no.lin(no.soft, np.stack([an * 16, rr * 4, rr * 0], -1))
            v = mix(col((40, 23, 15)), col((18, 11, 9)), np.clip(smooth((rr - .30) / .34) + .22 * st, 0, 1)[:, None]); pu = np.sqrt((a / .48) ** 2 + (b / .31) ** 2); v = mix(v, col((6, 5, 7)), smooth((1.04 - pu) / .09)[:, None]); v = mix(v, col((44, 38, 40)), smooth((rr - .66) / .05)[:, None] * .8); v = mix(v, col((150, 126, 112)), smooth((rr - .76) / .08)[:, None]); c[k] = v; r[k] = .055
        return np.clip(srgb(np.clip(c, 0, 1)), 0, 1).astype('f4'), np.clip(r, .04, 1).astype('f4')
    return blocks(f, len(B['tri']), 120000)
