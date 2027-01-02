"""One texture sheet for every building, wagon and tool of the frontier ranch: weathered boards, peeling paint,
shingles, poles, iron, canvas, stone, straw, cloth. All numpy, nothing photographed. 4096 px is 4 metres, so 1 px is
about 1 mm and the heights below are in millimetres.  The bands lie side by side in V and repeat in U.
blender --background --python timber_sheet.py -- <work folder> [size]"""
import os, sys
import numpy as np

W = 4096
# name, number of strips, pixels per strip; row 0 is the top of the picture (v = 1)
BANDS = [('grey', 5, 176), ('brown', 3, 176), ('paint', 3, 176), ('pole', 1, 232), ('patch', 1, 256), ('shingle', 1, 416),
         ('iron', 1, 160), ('canvas', 1, 384), ('stone', 1, 384), ('straw', 1, 224), ('rope', 1, 104)]
PATCH = ['log', 'log2', 'end', 'end2', 'sack', 'sack2', 'gingham', 'curtain', 'wool', 'wool2', 'leather', 'soot', 'ash', 'tin', 'glow', 'earth']


def rows():
    """band name -> list of (first row, last row) in pixels"""
    y, out = 0, {}
    for n, k, h in BANDS:
        out[n] = [(y + i * h, y + (i + 1) * h) for i in range(k)]; y += k * h
    assert y == W, y
    return out


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t)[..., None]; return np.asarray(a) * (1 - t) + np.asarray(b) * t
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def spec(h, w, seed, beta=2., ax=1., ay=1., lo=1, hi=1e9):
    """noise with a power spectrum, mean 0, deviation 1, repeating both ways; ax > 1 stretches it along the grain"""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.normal(size=(h, w)))
    k = np.hypot(np.fft.fftfreq(h)[:, None] * 4096 * ay, np.fft.rfftfreq(w)[None] * 4096 * ax); k[0, 0] = 1
    a = k ** (-beta / 2 - .5) * (k >= lo) * (k <= hi); a[0, 0] = 0; o = np.fft.irfft2(f * a, s=(h, w)); return o / (o.std() + 1e-9)


def blur(x, s):
    h, w = x.shape; g = np.exp(-2 * np.pi ** 2 * s * s * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2)); return np.fft.irfft2(np.fft.rfft2(x) * g, s=(h, w))


def periodic(r, x, n, amp):
    return sum(r.normal() * amp / (k ** .8) * np.sin(2 * np.pi * (k * x + r.random())) for k in range(1, n + 1))


def wood(h, w, seed, knots=3, crack=1., nails=True, pole=False, ring=.0052):
    """One board: the year rings of a log cut lengthwise, bent round the knots. Returns tone 0..1, height (mm), masks."""
    r = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w].astype('f4'); X = xx / w; y = (yy - h / 2) / 1024; mw = w / 1024
    warp = spec(h, w, seed + 1, 2.4, 6, 1, 1, 200)
    if pole: R = .05 + .004 * np.sin(2 * np.pi * yy / h) + .0035 * warp
    else:
        c = r.uniform(-.07, .07); d = .035 + periodic(r, X, 4, .022); R = np.sqrt((y - c - periodic(r, X, 3, .012)) ** 2 + d * d) + .0011 * warp
    core = np.zeros((h, w)); krad = np.zeros((h, w)) + 9.
    for _ in range(knots):
        kx, ky, rk = r.uniform(0, mw), r.uniform(-.36, .36) * h / 1024, r.uniform(.005, .013) * (1.1 if pole else 1)
        dx = (xx / 1024 - kx + mw / 2) % mw - mw / 2; dy = y - ky
        if pole: dy = (dy + h / 2048) % (h / 1024) - h / 2048
        q = np.hypot(dx / 1.9, dy); R = R + .016 * np.exp(-(q / (2.3 * rk)) ** 2) * (1 if r.random() < .5 else -1); m = np.hypot(dx / 1.25, dy) / rk; core = np.maximum(core, ss(1.15, .8, m)); krad = np.minimum(krad, m)
    f1 = spec(h, w, seed + 2, 1.3, 34, 1, 30); f2 = spec(h, w, seed + 3, .5, 60, 1, 140); f3 = spec(h, w, seed + 4, 1.9, 9, 1, 2, 300)
    p = (R / ring + .10 * f1) % 1.; late = ss(.25, .88, p) * ss(1., .93, p); late = np.where(core > .3, .5 + .5 * np.sin(krad * 9), late)
    chk = spec(h, w, seed + 5, 1.5, 42, 1, 24, 900); cr = ss(2.05, 2.75, chk + .25 * f3) * crack       # long drying cracks
    big = ss(.012, .0, np.abs(y - r.uniform(-.3, .3) * h / 1024 - periodic(r, X, 5, .002))) * 0
    if crack and not pole:     # one or two splits that run in from an end or a nail
        for _ in range(r.integers(1, 3)):
            x0, L, y0 = r.uniform(0, mw), r.uniform(.25, .9), r.uniform(-.38, .38) * h / 1024; dx = ((xx / 1024 - x0) % mw) / L; wd = .0022 * np.clip(1 - dx, 0, 1); big = np.maximum(big, ss(1., .55, np.abs(y - y0 - .0035 * f1 * 0 - periodic(r, X * 3, 4, .0016)) / np.maximum(wd, 1e-5)) * (dx < 1))
    cr = np.maximum(np.clip(cr, 0, 1), big)
    t = .50 + .30 * (late - .45) * -1 + .10 * f1 + .085 * f2 + .09 * f3
    hgt = .55 * late + .16 * f1 + .15 * f2 + .25 * f3 - 2.6 * cr + .8 * core * (krad < 1) + .6 * warp * (0 if pole else .5)
    edge = np.minimum(yy + .5, h - yy - .5) / 1. ; e = np.zeros((h, w))
    if not pole:
        wob = 3.5 + 1.6 * spec(h, w, seed + 6, 1.8, 5, 1, 3, 200); e = ss(1.7, .15, edge / np.maximum(wob + 3, 2)); hgt = hgt - 4.5 * e ** 1.5
    nail = np.zeros((h, w)); rust = np.zeros((h, w)); ring_ = np.zeros((h, w))
    if nails:
        for k in range(int(mw + .5)):
            for s in (-1, 1):
                nx, ny = (k + .13) * 1024 + r.normal(0, 9), h / 2 + s * h * r.uniform(.24, .33); dx = (xx - nx + w / 2) % w - w / 2; dy = yy - ny; q = np.hypot(dx, dy)
                nail = np.maximum(nail, ss(5.6, 4.4, q)); ring_ = np.maximum(ring_, ss(10, 5.5, q)); rust = np.maximum(rust, .75 * ss(16, 4, q)); tail = np.exp(-np.abs(dy + .7 * f3) / (4 + 2 * r.random())) * ss(-4, 4, -dx) * ss(r.uniform(40, 130), 0, -dx); rust = np.maximum(rust, .7 * tail)
    return dict(t=np.clip(t, 0, 1), h=hgt, crack=cr, knot=core, edge=e, nail=nail, rust=rust, dent=ring_, f=f1, fine=f2, low=f3, late=late, warp=warp)


NAIL = np.array([.045, .032, .026]); RUST = np.array([.16, .062, .026])
def colour(b, dark, light, warm, seed, wa=.5, stain=.5):
    h, w = b['t'].shape; c = mix(dark, light, b['t']); m = ss(-.5, 1.6, spec(h, w, seed + 20, 2.2, 3, 1)) * wa; c = c * (1 - m[..., None]) + mix(np.array(warm) * .42, np.array(warm) * 1.15, b['t']) * m[..., None]
    c = c * (1 + .12 * spec(h, w, seed + 21, 2.4, 2, 1))[..., None]; st = ss(.9, 2.2, spec(h, w, seed + 22, 2.1, 5, 1, 2)) * stain; c = c * (1 - .55 * st)[..., None]
    c = mix(c, np.array([.07, .042, .026]), .75 * b['knot']); c = mix(c, c * .12, b['crack']); c = mix(c, c * .42, b['edge'] * .85); wear = ss(.0, .25, b['edge']) * ss(.5, .2, b['edge']); c = mix(c, c * 1.35, wear * .6)
    return c


def nailed(c, b):
    c = mix(c, c * np.array([.62, .40, .27]) + RUST * .25, b['rust'] * .8); c = mix(c, c * .3, b['dent'] * (1 - b['nail'])); return mix(c, NAIL * (1 + .9 * np.clip(b['fine'], -1, 1))[..., None] + RUST * .25, b['nail'])
def nail_h(b): return b['h'] * (1 - b['dent']) + b['dent'] * -1.0 + b['nail'] * 1.6


def band_boards(kind, i, h):
    s = {'grey': 100, 'brown': 300, 'paint': 500}[kind] + 40 * i; b = wood(h, W, s, knots=(4, 6, 3, 5, 2)[i], crack=(1, .8, 1, .6, 1)[i])
    if kind == 'grey': c = colour(b, (.072, .060, .049), (.37, .325, .275), (.335, .215, .125), s, (.35, .65, .25, .8, .5)[i]); rough = .86 - .05 * b['late']
    elif kind == 'brown': c = colour(b, (.042, .028, .019), (.225, .148, .092), (.255, .168, .102), s, .5, .7); rough = .80 - .06 * b['late']
    else:
        w0 = colour(b, (.085, .068, .054), (.34, .285, .235), (.30, .20, .125), s, .4); w0 = mix(w0, RUST, b['rust'] * .5); n = spec(h, W, s + 30, 1.7, 7, 1, 3); n2 = spec(h, W, s + 31, 1.0, 4, 1, 60)
        q = n + .45 * n2 - .55 * (b['late'] - .5) + 2.0 * b['edge'] + 1.4 * b['crack'] + 1.2 * b['dent'] + .9 * b['knot']; lim = (1.15, 1.45, .85)[i]; keep = ss(lim + .07, lim - .07, q)
        craq = ss(1.3, 2.2, spec(h, W, s + 32, .9, 9, 1, 50)) ; pc = np.array([.70, .685, .64]) * (1 + .05 * n + .03 * b['fine'] - .07 * np.clip(b['low'], 0, 2))[..., None]; dirt = ss(-.2, 2.2, spec(h, W, s + 33, 2, 5, 1)); pc = mix(pc, pc * np.array([.68, .60, .49]), dirt * .8); pc = mix(pc, pc * .45, craq * .55); rim = ss(lim - .55, lim - .05, q); pc = mix(pc, pc * .80, rim)
        c = w0 * (1 - keep[..., None]) + pc * keep[..., None]; b['h'] = b['h'] * (1 - .6 * keep) + keep * (1.5 + .5 * rim) - craq * keep * .5; rough = .86 - .26 * keep + .1 * dirt * keep
    return nailed(c, b), nail_h(b), rough, .0 * rough, 1.


def band_pole(h):
    b = wood(h, W, 700, knots=9, crack=1, nails=False, pole=True); chk = spec(h, W, 720, 1.4, 30, 1, 12, 500); cr = ss(1.75, 2.35, chk); b['h'] -= 5 * cr; b['crack'] = np.maximum(b['crack'], cr)
    c = colour(b, (.085, .066, .050), (.35, .295, .235), (.30, .20, .12), 700, .6); bark = ss(1.25, 1.5, spec(h, W, 721, 2.0, 4, 1, 3) + .2 * b['fine']); br = mix((.035, .024, .017), (.13, .088, .058), ss(-1.5, 1.5, spec(h, W, 722, 1.2, 3, 1, 20))); c = mix(c, br, bark); b['h'] = b['h'] + bark * (3 + .9 * spec(h, W, 722, 1.2, 3, 1, 20))
    return c, b['h'], .88 + 0 * bark, 0 * bark, 1.


def band_shingle(h):
    n, w = 16, W // 16; C, H, Rr = [], [], []
    for i in range(n):
        s = 900 + i * 12; b = wood(w, h, s, knots=int(i % 5 == 0), crack=.9, nails=False, ring=.0034); r = np.random.default_rng(s); c = colour(b, (.075, .058, .045), (.34, .285, .23), (.31, .19, .105), s, r.uniform(.1, .9)); c = c.transpose(1, 0, 2); g = b['h'].T; k = r.uniform(.62, 1.15); c = c * k
        y = np.arange(h)[:, None] / h; but = ss(.86, 1.0, y + .018 * spec(h, w, s + 9, 1.2, 1, 1, 30)); c = mix(c, c * .5, but * np.ones((h, w))); c = mix(c, c * np.array([1.22, 1.12, 1.0]), ss(.5, .0, y) * np.ones((h, w)) * .6)
        if i % 4 == 1: li = ss(1.1, 1.6, spec(h, w, s + 8, 1.5, 1, 1, 25)); c = mix(c, np.array([.25, .255, .17]), li * .7); g = g + li * 1.2
        C.append(c); H.append(g - 2 * but); Rr.append(.88 + 0 * g)
    return np.concatenate(C, 1), np.concatenate(H, 1), np.concatenate(Rr, 1), 0 * np.concatenate(Rr, 1), 1.


def band_iron(h):
    a = spec(h, W, 1200, 1.9); f = spec(h, W, 1201, .9, 1, 1, 60); m = ss(-.5, .9, a + .35 * f); base = mix((.055, .052, .050), (.13, .122, .115), ss(-1.5, 1.5, f + .5 * spec(h, W, 1202, 1.5, 8, 1, 10))); ru = mix((.085, .034, .016), (.27, .115, .045), ss(-1.4, 1.5, f * .7 + .6 * spec(h, W, 1203, 1.6, 1, 1, 12)))
    c = base * (1 - m[..., None]) + ru * m[..., None]; pit = ss(1.2, 2.2, f + .4 * a); return c, .25 * f + .8 * m * (.5 + .3 * f) - pit * .8, .48 + .40 * m, .85 * (1 - m), 1.


def weave(h, w, px, seed, amp=1.):
    yy, xx = np.mgrid[0:h, 0:w]; u, v = xx * np.pi / px, yy * np.pi / px; j = .35 * spec(h, w, seed, 1., 1, 1, 60); over = np.sign(np.sin(u) * np.sin(v)); return amp * (.5 + .5 * np.where(over > 0, np.abs(np.sin(v + j)), np.abs(np.sin(u + j)))) + .12 * spec(h, w, seed + 1, .8, 1, 1, 200)


def band_canvas(h):
    wv = weave(h, W, 4, 1300); lo = spec(h, W, 1301, 2.6, 1, 1, 1, 30); wr = spec(h, W, 1302, 2.3, 1.4, 1, 4, 120); st = ss(.5, 2., spec(h, W, 1303, 2., 1, 1, 2)); yy = np.mgrid[0:h, 0:W][0]
    c = mix((.40, .345, .26), (.60, .545, .445), ss(-1.8, 1.8, .7 * lo + .5 * wr)) * (.80 + .22 * wv)[..., None]; c = mix(c, c * np.array([.66, .54, .40]), st * .8); e = np.minimum(yy, h - 1 - yy); seam = ss(26, 20, e); stitch = ss(2.4, 1.2, np.abs(e - 20)) * (((np.mgrid[0:h, 0:W][1]) % 16) < 10); c = mix(c, c * .78, seam); c = mix(c, c * .5, ss(3, 0, np.abs(e - 27))); c = mix(c, np.array([.60, .55, .45]), stitch * .7)
    return c, .5 * wv + 3.2 * wr + 1.6 * seam + stitch * .8, .93 - .0 * wv, 0 * wv, 1.


def band_stone(h):
    a = spec(h, W, 1400, 2.2, 1, 1, 2); f = spec(h, W, 1401, 1.0, 1, 1, 50); lay = spec(h, W, 1402, 1.8, 5, 1, 4); cr = ss(.10, .0, np.abs(spec(h, W, 1403, 2.5, 1, 1, 3, 80))) * ss(-.2, .8, spec(h, W, 1404, 2, 1, 1, 2))
    t = ss(-1.9, 1.9, .5 * a + .5 * lay + .5 * f); c = mix((.17, .140, .105), (.52, .455, .355), t); tint = ss(-.6, 1.3, spec(h, W, 1405, 2.4, 1, 1, 2)); c = mix(c, c * np.array([1.12, .90, .68]), tint * .7); c = mix(c, c * .35, cr * .8); li = ss(1.25, 1.7, spec(h, W, 1406, 1.5, 1, 1, 10) + .2 * f); c = mix(c, np.array([.30, .30, .20]), li * .55)
    pit = ss(1.3, 2.3, f); return mix(c, c * .5, pit * .6), 1.7 * a + 1.3 * lay + .7 * f - 3.2 * cr - 1.5 * pit, .90 + 0 * a, 0 * a, 1.


def strokes(h, w, n, L, wd, cols, seed, ang=0., spread=.5, bg=(.05, .035, .015), layers=6):
    """straw, rope fibres, wool: bands of strokes over each other"""
    r = np.random.default_rng(seed); C = np.ones((h, w, 3)) * bg; H = np.zeros((h, w)); cols = np.array(cols)
    for q in range(layers):
        m = n // layers; x, y = r.uniform(0, w, m), r.uniform(0, h, m); a = ang + r.normal(0, spread, m); l = L * r.uniform(.4, 1.4, m); col = cols[r.integers(len(cols), size=m)] * r.uniform(.65, 1.3, (m, 1)) * (.45 + .55 * (q + 1) / layers); S = int(L * 1.5); bend = r.normal(0, .4, m) / L
        for k in range(-wd, wd + 1):
            s = np.linspace(-.5, .5, S)[None] * l[:, None]; px = (x[:, None] + np.cos(a)[:, None] * s - np.sin(a)[:, None] * (k * .7 + bend[:, None] * s * s)).astype(int) % w; py = (y[:, None] + np.sin(a)[:, None] * s + np.cos(a)[:, None] * (k * .7 + bend[:, None] * s * s)).astype(int) % h; sh = 1 - .45 * abs(k) / (wd + .5)
            C[py, px] = (col * sh)[:, None]; H[py, px] = (q + 1) * .8 + 1.2 * sh
    return C, H


def band_straw(h):
    C, H = strokes(h, W, 42000, 110, 2, [(.52, .385, .16), (.44, .315, .12), (.60, .46, .215), (.36, .245, .09), (.30, .22, .10)], 1500, 0, .42); return C, blur(H, .6) * 1.5, .9 + 0 * H, 0 * H, 1.


def band_rope(h):
    yy, xx = np.mgrid[0:h, 0:W]; p = (xx + yy * 1.15) / (W / 64) % 1; r = np.sqrt(np.clip(1 - (2 * p - 1) ** 2, 0, 1)); f = spec(h, W, 1601, .8, 1, 1, 80); c = mix((.13, .088, .045), (.47, .36, .215), np.clip(r * .85 + .12 * f, 0, 1)); return c, 7 * r + .5 * f, .93 + 0 * f, 0 * f, 1.


def band_patch(h):
    C, Hh, Rr, Mm = [], [], [], []; n = h; yy, xx = np.mgrid[0:n, 0:n]; X, Y = (xx - n / 2 + .5) / (n / 2), (yy - n / 2 + .5) / (n / 2)
    for i, name in enumerate(PATCH):
        s = 1700 + 20 * i; q = lambda k, b=2., **a: spec(n, n, s + k, b, **a); ro = .9 + 0 * X; me = 0 * X; g = 0 * X
        if name in ('log', 'log2'):       # sawn end of a pole: rings, star cracks
            rr = np.hypot(X * 1.03 + .05, Y - .06) + .03 * q(1, 2.4, lo=16, hi=200); an = np.arctan2(Y - .06, X + .05) + .12 * q(2, 2.5, lo=16); sp = ss(.10, .0, np.abs(np.sin(an * (1.5 if name == 'log' else 2)))*rr) * ss(.95, .2, rr); late = ss(.3, .9, (rr * 11) % 1) * ss(1, .93, (rr * 11) % 1); c = mix((.13, .10, .078), (.37, .30, .225), np.clip(.75 - .5 * late + .12 * q(3, .8, lo=60), 0, 1)); c = mix(c, c * .12, sp); c = mix(c, c * .5, ss(.8, 1, rr)); g = late * .8 - 5 * sp
        elif name in ('end', 'end2'):
            late = ss(.3, .9, (np.hypot(X * .5, Y * .5 - 1.2) * 20 + .3 * q(1, 2)) % 1); c = mix((.12, .092, .072), (.34, .275, .21), np.clip(.8 - .6 * late + .15 * q(2, .7, lo=60), 0, 1)) * (.8 if name == 'end' else .62); g = late + .3 * q(2, .7, lo=60)
        elif name in ('sack', 'sack2'):
            w = weave(n, n, 8, s); c = mix((.17, .12, .068), (.50, .395, .25), np.clip(.15 + .75 * w + .10 * q(4, 2), 0, 1)); st = ss(.4, 2, q(5, 2.2)); c = mix(c, c * .55, st * .6) * (1 if name == 'sack' else np.array([1.15, 1.18, 1.22])); g = 1.5 * w
        elif name == 'gingham':
            w = weave(n, n, 4, s); a_ = (xx // 16) % 2; b_ = (yy // 16) % 2; c = mix((.62, .56, .48), (.33, .035, .03), (a_ + b_) * .46) * (.78 + .25 * w)[..., None]; c = mix(c, c * np.array([.8, .7, .55]), ss(0, 2, q(3)) * .6); g = .5 * w
        elif name == 'curtain':
            w = weave(n, n, 4, s); c = np.array([.58, .53, .44]) * (.78 + .25 * w)[..., None]; c = mix(c, c * .66, ss(0, 2, q(3)) * .6); g = .5 * w
        elif name in ('wool', 'wool2'):
            f = .5 * weave(n, n, 5, s) + .35 * q(2, .6, lo=70); bd = (np.abs((yy % 128) - 64) < 20).astype(float); bd2 = (np.abs((yy % 128) - 64) < 8).astype(float); A, B_, D = ((.16, .032, .026), (.055, .05, .055), (.50, .44, .33)) if name == 'wool' else ((.10, .115, .125), (.34, .295, .215), (.20, .05, .035)); c = mix(mix(np.ones((n, n, 3)) * A, B_, bd), D, bd2) * (.62 + .5 * np.clip(f, -.2, 1.2))[..., None]; g = 1.3 * f; ro = ro + .06
        elif name == 'leather': f = q(1, 1.4, lo=16); c = mix((.085, .043, .024), (.165, .088, .047), ss(-2.2, 2.2, f + .5 * q(2, 2.4))); g = .5 * f; ro = ro - .35 + .08 * f
        elif name == 'soot': f = q(1, 1.6); c = mix((.012, .011, .011), (.060, .054, .048), ss(-1, 2, f)); g = .6 * f; ro = ro - .2 + .1 * f; me = me + .4
        elif name == 'ash': f = q(1, 1.3); c = mix((.03, .027, .025), (.33, .30, .27), ss(-.8, 1.8, f)); g = 2 * f
        elif name == 'tin': f = q(1, 1.8); m = ss(.3, 1.4, f + .3 * q(2, .9, lo=60)); c = mix((.33, .33, .32), (.20, .095, .045), m); me = .85 * (1 - m); ro = .42 + .45 * m; g = .4 * f
        elif name == 'glow': c = np.ones((n, n, 3)) * np.array([.72, .69, .62])
        else: f = q(1, 1.5); c = mix((.16, .105, .062), (.40, .29, .185), ss(-1.8, 1.8, f)); g = 2.5 * f
        C.append(c); Hh.append(g); Rr.append(ro); Mm.append(me)
    j = lambda a: np.concatenate(a, 1); return j(C), j(Hh), j(Rr), j(Mm), 1.


def normal(h, s=1.25):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * s; gy = np.gradient(h, axis=0) * s; n = np.stack([-gx, gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5      # row 0 is the top: +Y up as glTF wants


def build():
    out = np.zeros((W, W, 9), 'f4')
    for name, lst in rows().items():
        for i, (a, b) in enumerate(lst):
            h = b - a; f = {'pole': band_pole, 'shingle': band_shingle, 'iron': band_iron, 'canvas': band_canvas, 'stone': band_stone, 'straw': band_straw, 'rope': band_rope, 'patch': band_patch}.get(name)
            c, g, ro, me, ns = f(h) if f else band_boards(name, i, h)
            ao = np.clip(1 - .11 * np.clip(blur(g, 5) - g, 0, 9) - .05 * np.clip(blur(g, 14) - g, 0, 9), .25, 1)
            out[a:b, :, :3] = srgb(c * (.55 + .45 * ao)[..., None]); out[a:b, :, 3:6] = normal(g); out[a:b, :, 6] = ao; out[a:b, :, 7] = np.clip(ro, .05, 1); out[a:b, :, 8] = np.clip(me, 0, 1); print(name, i, flush=True)
    return out


def write(path, A, q=88):
    """A: rows from the top, 0..1; stored as it is"""
    import bpy
    h, w = A.shape[:2]; im = bpy.data.images.new('x', w, h, alpha=False); im.colorspace_settings.name = 'sRGB'; B = np.ones((h, w, 4), 'f4'); B[..., :3] = A[::-1]; im.pixels.foreach_set(B.ravel()); im.update(); im.filepath_raw = path; im.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; im.save(quality=q) if path.endswith('jpg') else im.save(); bpy.data.images.remove(im)


def shrink(A, k):
    h, w = A.shape[0] // k, A.shape[1] // k; return A.reshape(h, k, w, k, -1).mean((1, 3))


def renorm(n): v = n * 2 - 1; return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5


def save(A, out):
    for size, q in ((4096, 84), (2048, 88), (1024, 90), (512, 92)):
        S = A if size == 4096 else shrink(A, 4096 // size); write(f'{out}/sheet-{size}-col.jpg', S[..., :3], q); write(f'{out}/sheet-{size}-nor.jpg', renorm(S[..., 3:6]), q); write(f'{out}/sheet-{size}-orm.jpg', S[..., 6:9], q - 6)


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; os.makedirs(out, exist_ok=True); A = build(); save(A, out)
    for n in ('col', 'nor', 'orm'): print(n, [os.path.getsize(f'{out}/sheet-{s}-{n}.jpg') // 1000 for s in (4096, 2048, 1024, 512)])
