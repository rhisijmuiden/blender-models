"""Painted signs of the town: our own slab letters, drawn from bars and ellipses, in old paint on two planks.
One picture for all signs, eight rows.  blender --background --python town_sign.py -- <work folder>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from timber_sheet import wood, colour, spec, ss, mix, blur, normal, srgb, write, shrink, renorm, RUST
# text, ground, letters, shade
SIGNS = {'saloon': ('SALOON', (.30, .045, .030), (.78, .58, .24), (.05, .02, .015)), 'store': ('GENERAL STORE', (.06, .125, .095), (.80, .72, .52), (.02, .035, .03)),
         'hotel': ('HOTEL', (.70, .66, .55), (.055, .085, .135), (.42, .30, .16)), 'livery': ('LIVERY * FEED', (.66, .58, .42), (.28, .05, .03), (.06, .045, .035)),
         'sheriff': ('SHERIFF', (.055, .065, .08), (.76, .70, .55), (.015, .015, .018)), 'market': ('CATTLE MARKET', (.68, .61, .46), (.055, .045, .04), (.45, .12, .05)),
         'rooms': ('ROOMS * MEALS * BATHS', (.055, .085, .135), (.74, .68, .52), (.02, .025, .04)), 'goods': ('TOOLS * FLOUR * CLOTH', (.66, .58, .42), (.06, .125, .095), (.35, .22, .10))}
W, H = 2048, 256


def glyph(c, n=220):
    """mask of one letter: height 1, returns (mask, width)"""
    w = {'I': .46, 'M': 1.06, 'W': 1.16, 'L': .70, 'E': .74, 'F': .72, 'T': .80, 'S': .70, '*': .5, ' ': .40, 'O': .80, 'C': .78, 'G': .82, 'H': .88, 'N': .88, 'A': .90, 'R': .88, 'K': .88}.get(c, .80); m = int(w * n); x, y = np.meshgrid((np.arange(m) + .5) / n, 1 - (np.arange(n) + .5) / n)
    bar = lambda a, b, c_, d: (x > a) & (x < b) & (y > c_) & (y < d); s, t = .20, .135        # stems and slabs
    def diag(x0, y0, x1, y1, q): e = x0 + (x1 - x0) * (y - y0) / (y1 - y0); return (np.abs(x - e) < q / 2) & (y > min(y0, y1)) & (y < max(y0, y1))
    def ring(cx, cy, rx, ry, a, b, p=2.5): f = lambda u, v: np.abs((x - cx) / u) ** p + np.abs((y - cy) / v) ** p; return (f(rx, ry) < 1) & ~(f(max(rx - a, .01), max(ry - b, .01)) < 1)
    foot = lambda a, b, y0: bar(a, b, 0, t) if y0 == 0 else bar(a, b, 1 - t, 1); l = .09
    if c == 'I': g = bar(w / 2 - s / 2, w / 2 + s / 2, 0, 1) | foot(.02, w - .02, 0) | foot(.02, w - .02, 1)
    elif c == 'L': g = bar(l, l + s, 0, 1) | foot(.0, l + s + .1, 1) | foot(0, w, 0) | bar(w - .10, w, 0, .36)
    elif c == 'T': g = bar(w / 2 - s / 2, w / 2 + s / 2, 0, 1) | foot(0, w, 1) | foot(w * .22, w * .78, 0) | bar(0, .1, .66, 1) | bar(w - .1, w, .66, 1)
    elif c in 'EF': g = bar(l, l + s, 0, 1) | foot(0, w, 1) | bar(w - .1, w, .68, 1) | bar(l, w * .72, .445, .565) | bar(w * .62, w * .72, .36, .65); g |= (foot(0, w, 0) | bar(w - .1, w, 0, .32)) if c == 'E' else foot(0, l + s + .1, 0)
    elif c == 'H': g = bar(l, l + s, 0, 1) | bar(w - l - s, w - l, 0, 1) | bar(l, w - l, .44, .57); [g.__ior__(foot(a, b, q)) for a, b in ((0, 2 * l + s), (w - 2 * l - s, w)) for q in (0, 1)]
    elif c == 'N': g = bar(l, l + .11, 0, 1) | bar(w - l - .11, w - l, 0, 1) | diag(l + .1, 1, w - l - .1, 0, .24) | foot(0, 2 * l + .12, 0) | foot(0, l + .2, 1) | foot(w - 2 * l - .12, w, 1)
    elif c == 'M': g = bar(l, l + .11, 0, 1) | bar(w - l - s, w - l, 0, 1) | diag(l + .1, 1, w / 2, .12, .22) | diag(w - l - .1, 1, w / 2, .12, .16) | foot(0, 2 * l + .12, 0) | foot(w - 2 * l - s, w, 0) | foot(0, l + .2, 1) | foot(w - l - .25, w, 1)
    elif c == 'A': g = diag(.15, 0, w / 2, 1, .14) | diag(w - .17, 0, w / 2, 1, .24) | bar(.25, w - .25, .26, .37) | foot(0, .30, 0) | foot(w - .36, w, 0) | bar(w / 2 - .14, w / 2 + .12, .88, 1)
    elif c == 'V': g = diag(.17, 1, w / 2, 0, .24) | diag(w - .15, 1, w / 2, 0, .14) | foot(0, .36, 1) | foot(w - .30, w, 1)
    elif c == 'Y': g = diag(.15, 1, w / 2, .40, .22) | diag(w - .14, 1, w / 2, .40, .14) | bar(w / 2 - s / 2, w / 2 + s / 2, 0, .48) | foot(0, .33, 1) | foot(w - .28, w, 1) | foot(w * .24, w * .76, 0)
    elif c == 'K': g = bar(l, l + s, 0, 1) | diag(l + s, .36, w - .16, 1, .15) | diag(w - .16, 0, l + s + .12, .55, .23) | foot(0, 2 * l + s, 0) | foot(0, 2 * l + s, 1) | foot(w - .34, w, 0) | foot(w - .30, w, 1)
    elif c == 'O': g = ring(w / 2, .5, w / 2, .515, .205, .12)
    elif c in 'CG':
        g = ring(w / 2, .5, w / 2, .515, .205, .12) & ~((x > w * .60) & (np.abs(y - .5) < .20)); g |= bar(w - .11, w, .66, 1.) if c == 'C' else bar(w - .11, w, .68, 1.); g |= bar(w - .09, w, .02, .32) if c == 'C' else (bar(w - .23, w - .03, 0, .44) | bar(w - .40, w + .02, .36, .48))
    elif c == 'U': g = (ring(w / 2, .42, w / 2 - .06, .43, s, .13) & (y < .42)) | bar(.06, .06 + s, .4, 1) | bar(w - .06 - .13, w - .06, .4, 1) | foot(0, .34, 1) | foot(w - .30, w, 1)
    elif c in 'PRBD':
        g = bar(l, l + s, 0, 1) | foot(0, 2 * l + s * .8, 0) | foot(0, 2 * l + s, 1)
        if c == 'D': g |= ring(w * .42, .5, w * .58, .5, .21, t) & (x > w * .42); g |= bar(l, w * .43, 0, t) | bar(l, w * .43, 1 - t, 1)
        else:
            g |= (ring(w * .46, .73, w * .50, .27, .20, .12) & (x > w * .46)) | bar(l, w * .47, .46, .58) | bar(l, w * .47, 1 - .12, 1)
            if c == 'B': g |= (ring(w * .46, .285, w * .54, .285, .21, .13) & (x > w * .46)) | bar(l, w * .47, 0, .13)
            if c == 'R': g |= diag(w * .80, .0, w * .52, .50, .23) | bar(w * .68, w, 0, .12)
    elif c == 'S':
        u = np.linspace(-.42, 1.42, 90) * np.pi; cx = w / 2 + np.where(u < np.pi / 2, -1, 1) * 0; g = np.zeros_like(x, bool)
        for k in range(160):
            q = k / 159; a = np.pi * (.10 + 1.40 * q * 2) if q < .5 else None
            if q < .5: px, py = w / 2 + (w / 2 - .09) * np.cos(a), .725 + .205 * np.sin(a)
            else: a = np.pi * (.5 - 1.40 * (q - .5) * 2); px, py = w / 2 + (w / 2 - .09) * np.cos(a), .275 + .205 * np.sin(a)
            th = .075 + .035 * np.exp(-((q - .5) / .16) ** 2); g |= (x - px) ** 2 + (y - py) ** 2 < th ** 2
        g |= bar(w - .12, w - .02, .68, 1) | bar(.02, .12, 0, .32)
    elif c == '*': g = (np.abs(x - w / 2) / .16 + np.abs(y - .5) / .24) < 1
    else: g = np.zeros_like(x, bool)
    return g.astype('f4'), w


def line(text, h, room):
    """one line of letters, at most `room` px wide, slightly shaky by hand"""
    G = [glyph(c, h)[0] for c in text]; gap = int(h * .11); tot = sum(g.shape[1] + gap for g in G) - gap; f = min(1.35, room / tot); out = np.zeros((h, tot), 'f4'); x = 0
    for g in G: out[:, x:x + g.shape[1]] = np.maximum(out[:, x:x + g.shape[1]], g); x += g.shape[1] + gap
    xs = np.clip((np.arange(int(tot * f)) / f).astype(int), 0, tot - 1); return out[:, xs]


def build():
    out = np.zeros((W, W, 9), 'f4')
    for i, (key, (text, ground, ink, shade)) in enumerate(SIGNS.items()):
        s = 4000 + 60 * i; P = [wood(H // 2, W, s + j * 25, knots=3, crack=.8) for j in (0, 1)]; w0 = np.concatenate([colour(p, (.10, .08, .062), (.34, .285, .23), (.30, .20, .125), s + j * 25, .4) for j, p in enumerate(P)]); c_ = lambda n: np.concatenate([p[n] for p in P]); h = c_('h'); ed = c_('edge')
        M = np.zeros((H, W), 'f4'); L = line(text, 150, 1800); y0, x0 = (H - 150) // 2, (W - L.shape[1]) // 2; M[y0:y0 + 150, x0:x0 + L.shape[1]] = L; M = ss(.3, .7, blur(M, 1.1)); S = np.maximum(np.roll(M, (7, 8), (0, 1)), np.roll(M, (4, 4), (0, 1))); yy, xx = np.mgrid[0:H, 0:W]; e = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx)); fr = (ss(13, 15, e) * ss(22, 20, e))
        n = spec(H, W, s + 7, 1.7, 5, 1, 4); q = n + .45 * spec(H, W, s + 8, 1., 4, 1, 50) - .4 * (c_('late') - .5) + 1.6 * ed + 1.2 * c_('crack') + c_('dent'); wear = lambda lim: ss(lim + .08, lim - .08, q); keep = wear(1.5); col = np.ones((H, W, 3)) * ground * (1 + .06 * n + .05 * c_('fine'))[..., None]; col = mix(col, np.array(shade), S * wear(1.35) * .92); col = mix(col, np.array(ink) * (1 + .05 * n)[..., None], np.maximum(M, fr * .85) * wear(1.28)); dirt = ss(-.3, 2.2, spec(H, W, s + 9, 2, 1, 4)); col = mix(col, col * np.array([.66, .56, .44]), dirt * .7); sun = ss(0, 2.2, spec(H, W, s + 10, 2.2)); col = mix(col, col * .7 + .10, sun * .5)
        c = w0 * (1 - keep[..., None]) + col * keep[..., None]; h = h * (1 - .5 * keep) + keep * 1. + M * .5; na = c_('nail'); c = mix(c, c * .35, c_('dent')); c = mix(c, RUST * .5, na); h = h + 1.2 * na; ao = np.clip(1 - .1 * np.clip(blur(h, 5) - h, 0, 9), .3, 1); a = slice(i * H, (i + 1) * H); out[a, :, :3] = srgb(c * (.55 + .45 * ao)[..., None]); out[a, :, 3:6] = normal(h, .9); out[a, :, 6] = ao; out[a, :, 7] = .88 - .22 * keep + .1 * dirt * keep; out[a, :, 8] = 0
    return out


if __name__ == '__main__':
    o = sys.argv[sys.argv.index('--') + 1]; A = build()
    for nm, k in (('full', 1), ('512', 4)): [write(f'{o}/sign-{nm}-{t}.jpg', renorm(shrink(A, k * 2)[..., 3:6]) if t == 'nor' else shrink(A, k if t == 'col' else k * 2)[..., s], 88) for t, s in (('col', slice(0, 3)), ('nor', 0), ('orm', slice(6, 9)))]
