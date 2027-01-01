"""Self-made tileable PBR textures (numpy, scipy, pillow). Usage: python textures.py <folder>"""
import numpy as np, os, sys, math
from scipy import ndimage as nd
from PIL import Image, ImageDraw
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
R = np.random.default_rng(7); N = 1024
def spec(n=N, beta=2.0, lo=1, hi=1e9, seed=0, ax=1.0, ay=1.0):
    """tileable noise with a power spectrum, 0 mean, unit deviation"""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None] * n * ay, np.fft.fftfreq(n)[None] * n * ax)
    k[0, 0] = 1; a = k ** (-beta / 2 - .5) * (k >= lo) * (k <= hi); a[0, 0] = 0; o = np.fft.ifft2(f * a).real; return o / o.std()
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def normal(h, s):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.stack([-gx, gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5   # OpenGL (Y+), as Godot wants
def lerp(a, b, t): return a + (b - a) * t[..., None]
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def save(name, a, q=92): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(os.path.join(OUT, name), **({'quality': q} if name.endswith('jpg') else {}))
def strokes(n, ln, wd, cols, curve=.3, ang=None, ss_=2, layers=5, bg=None):
    """many overlapping blades/needles, tileable; returns colour (linear) and height"""
    M = N * ss_; col = np.zeros((M, M, 3)) if bg is None else bg.repeat(ss_, 0).repeat(ss_, 1); hgt = np.zeros((M, M))
    for L in range(layers):
        idx = Image.new('L', (M, M), 0); im = Image.new('RGB', (M, M)); d = ImageDraw.Draw(im); dh = ImageDraw.Draw(idx)
        for i in range(n // layers):
            x, y = R.uniform(0, M, 2); a = R.uniform(0, 6.283) if ang is None else ang + R.normal(0, .35); l = ln * ss_ * R.uniform(.5, 1.3); c = np.array(cols[R.integers(len(cols))]) * R.uniform(.7, 1.3) * (.5 + .5 * (L + 1) / layers)
            pts = []; b = a
            for k in range(5): pts.append((x, y)); x += math.cos(b) * l / 4; y += math.sin(b) * l / 4; b += R.normal(0, curve)
            w = max(1, int(wd * ss_ * R.uniform(.7, 1.3))); cc = tuple(int(v) for v in np.clip(srgb(c) * 255, 0, 255)); hv = int(90 + 160 * R.random())
            for ox in (-M, 0, M):
                for oy in (-M, 0, M):
                    q = [(px + ox, py + oy) for px, py in pts]
                    if max(p[0] for p in q) < 0 or min(p[0] for p in q) > M or max(p[1] for p in q) < 0 or min(p[1] for p in q) > M: continue
                    d.line(q, fill=cc, width=w); dh.line(q, fill=hv, width=w)
        a = np.asarray(im) / 255.; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); hh = np.asarray(idx) / 255.; m = hh > 0
        sh = nd.gaussian_filter(m.astype(float), 3 * ss_, mode='wrap'); col = col * (1 - .35 * sh[..., None]); col[m] = a[m]; hgt[m] = hh[m] * .5 + (L + 1) / layers
    col = col.reshape(N, ss_, N, ss_, 3).mean((1, 3)); hgt = hgt.reshape(N, ss_, N, ss_).mean((1, 3)); return col, hgt
def put(name, col, h, ns, rough):
    save(name + '_albedo.jpg', srgb(col)); rn = normal(h, ns); a = np.concatenate([rn[..., :2], np.clip(rough, 0, 1)[..., None]], -1)
    save(name + '_nr.png', a)     # RG = normal xy, B = roughness
def grass():
    b = lerp(np.array([.035, .03, .016]), np.array([.07, .06, .03]), ss(-1, 1, spec(seed=1)))
    c, h = strokes(26000, 52, 2.0, [(.11, .105, .035), (.16, .135, .05), (.075, .085, .025), (.2, .16, .07), (.09, .095, .03)], .28, bg=b)
    c = c * (1 + .18 * spec(seed=2, beta=2.2, hi=12))[..., None]; put('grass', c, nd.gaussian_filter(h, .7, mode='wrap'), 1.6, .86 + .05 * spec(seed=3))
def forest():
    b = lerp(np.array([.022, .015, .01]), np.array([.06, .04, .025]), ss(-1, 1, spec(seed=4)))
    c, h = strokes(30000, 26, 1.3, [(.13, .07, .032), (.09, .05, .025), (.17, .10, .05), (.06, .038, .02), (.11, .075, .045)], .08, bg=b)
    m = ss(.7, 2.0, spec(seed=5, beta=1.9, lo=3) + .25 * spec(seed=9, beta=.6, lo=40)) * .85; mc = lerp(np.array([.028, .032, .012]), np.array([.075, .078, .028]), ss(-1, 1.4, spec(seed=6, beta=.8, lo=20))); c = c * (1 - m[..., None]) + mc * m[..., None]
    h = nd.gaussian_filter(h, .6, mode='wrap') * (1 - m) + m * (1.4 + .25 * spec(seed=6, beta=.8, lo=20)); put('forest', c, h, 1.5, .92 + .04 * spec(seed=8))
def rock():
    a = spec(seed=10, beta=2.4); w = spec(seed=11, beta=2.6, hi=20); yy, xx = np.mgrid[0:N, 0:N]
    s = nd.map_coordinates(spec(seed=12, beta=1.7, lo=2, ax=1, ay=.22), [yy + w * 26, xx + a * 14], order=1, mode='grid-wrap')
    cr = np.abs(nd.map_coordinates(spec(seed=13, beta=2.7, lo=2, hi=60), [yy + a * 20, xx + w * 20], order=1, mode='grid-wrap')); crack = ss(.09, .0, cr) * ss(-.6, .5, spec(seed=14, lo=1, hi=8))
    fine = spec(seed=15, beta=1.0, lo=30); h = a * .30 + s * .35 + fine * .05 - crack * .75; t = ss(-1.6, 1.7, s * .6 + a * .4 + fine * .35)
    c = lerp(np.array([.075, .066, .060]), np.array([.27, .245, .215]), t); c = c * (1 - .7 * crack[..., None]); lich = ss(.9, 1.5, spec(seed=16, beta=1.7, lo=5)) * ss(-.4, .4, fine); c = lerp(c, np.array([.20, .20, .12]), lich * .55)
    warm = ss(.2, 1.6, spec(seed=17, beta=2.4)); c = c * lerp(np.array([1, 1, 1.]), np.array([1.12, .95, .78]), warm); put('rock', c, h, 5.5, .84 + .07 * fine * .5)
def bark():
    yy, xx = np.mgrid[0:N, 0:N]; w = spec(seed=20, beta=2.6, hi=30); f = spec(seed=21, beta=1.9, lo=3, ax=1, ay=5); f = nd.map_coordinates(f, [yy + w * 18, xx + w * 9], order=1, mode='grid-wrap')
    ridge = 1 - np.abs(f) / 2.2; pl = ss(.42, .95, ridge); fine = spec(seed=22, beta=1.1, lo=20, ax=1, ay=2.5); h = pl * .9 + fine * .07 + spec(seed=23, beta=1.5, lo=8, ax=3, ay=1) * .07
    c = lerp(np.array([.022, .015, .011]), np.array([.125, .088, .064]), np.clip(pl * .8 + fine * .13 + .06, 0, 1)); li = ss(1.0, 1.7, spec(seed=24, beta=1.6, lo=4)) * pl; c = lerp(c, np.array([.13, .14, .09]), li * .6); put('bark', c, h, 5, .9 + .04 * fine)
def wood():
    """8 planks wide, grain along V"""
    yy, xx = np.mgrid[0:N, 0:N]; k = 8; W = N // k; pi = xx // W; u = (xx % W) / W; off = R.uniform(0, N, k)[pi]; tone = R.uniform(.72, 1.22, k)[pi]; gr = np.zeros((N, N)); fi = np.zeros((N, N))
    a = spec(seed=30, beta=1.5, lo=2, ax=1, ay=14); b = spec(seed=31, beta=.7, lo=30, ax=1, ay=22); wob = spec(seed=32, beta=2.6, hi=14)
    s = lambda f, m: nd.map_coordinates(f, [(yy + off) % N, (xx + wob * m + off * .37) % N], order=1, mode='grid-wrap')
    gr = s(a, 9); fi = s(b, 2); ring = .5 + .5 * np.sin((u * 5 + gr * .55 + wob * .5) * 6.283); knots = np.zeros((N, N))
    for i in range(k):
        for j in range(R.integers(0, 3)):
            kx, ky = (i + R.uniform(.25, .75)) * W, R.uniform(0, N); d = np.hypot((xx - kx) / 1.0, ((yy - ky + N / 2) % N - N / 2) / 1.7); m = (pi == i); r0 = R.uniform(7, 13); knots = np.maximum(knots, np.where(m, ss(r0 * 1.7, r0 * .5, d), 0)); ring = np.where(m & (d < r0 * 3), .5 + .5 * np.sin(d * .75), ring)
    t = np.clip(.5 + .16 * gr + .20 * (ring - .5) + .13 * fi, 0, 1); c = lerp(np.array([.075, .046, .029]), np.array([.30, .205, .135]), t) * tone[..., None]; gray = ss(-.3, 1.5, spec(seed=33, beta=2.0)); c = lerp(c, c.mean(-1, keepdims=True) * np.array([1.1, 1.0, .9]), gray * .55)
    c = c * (1 - .75 * knots[..., None]); gap = ss(.045, .012, np.minimum(u, 1 - u)); crk = ss(1.9, 2.5, s(spec(seed=34, beta=1.2, lo=12, ax=1, ay=16), 2)); c *= (1 - .85 * gap - .0)[..., None] * (1 - .6 * crk)[..., None]
    h = .12 * gr + .10 * fi + .12 * ring - gap * 1.6 - crk * .7; put('wood', c, h, 3.0, .82 - .05 * fi)
def water():
    h = spec(seed=40, beta=1.6, lo=4, hi=90) + .5 * spec(seed=41, beta=1.2, lo=20, hi=200); save('water_n.png', normal(h, 1.1))
def cloth():
    yy, xx = np.mgrid[0:512, 0:512]; w = np.sin(xx * 2 * np.pi / 4) * np.sin(yy * 2 * np.pi / 4); tw = np.sin((xx + yy) * 2 * np.pi / 6); h = .5 * w + .6 * tw + .3 * spec(512, 1.0, 10, seed=50); save('fabric_n.png', normal(h, .55))
def branch():
    """spruce branches with needles: left a full one, right a thin one. Stem at the bottom, tip up."""
    S_ = 3; W, Hh = 1024 * S_, 1024 * S_; im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); nz = Image.new('L', (W, Hh), 128); dn = ImageDraw.Draw(nz)
    def needle(x, y, a, l, c, w): 
        e = (x + math.cos(a) * l, y + math.sin(a) * l); d.line([(x, y), e], fill=c, width=w); dn.line([(x, y), e], fill=int(128 + 90 * math.cos(a)), width=w)
    def col(k): c = np.array([.030, .052, .020]) * (.65 + .7 * k) + np.array([.045, .035, .0]) * max(0, k - .72) * 1.6; return tuple(int(v) for v in srgb(c) * 255) + (255,)
    def twig(x, y, a, L, w, dn_, depth):
        n = int(L / (3.1 * S_)); br = tuple(int(v) for v in srgb(np.array([.055, .035, .022])) * 255) + (255,); px, py = x, y; b = a; pts = [(x, y)]; ang = []
        for i in range(n):
            b += R.normal(0, .012 if depth < 2 else .004); px += math.cos(b) * L / n; py += math.sin(b) * L / n; pts.append((px, py)); ang.append(b)
        d.line(pts, fill=br, width=max(1, int(w)))
        if depth:
            m = int(L / ((21 if dn_ > 1 else 27) * S_)) if depth == 2 else 0
            for i in range(m):
                t = (i + .8) / m; q = pts[int(t * n)]; s = 1 if i % 2 else -1
                twig(q[0], q[1], ang[min(int(t * n), n - 1)] + s * R.uniform(.62, .92), L * .33 * (1 - t * .80) * (.55 + .45 * min(1, t * 5)) * R.choice([.45, .7, .9, 1.0, 1.25]) * R.uniform(.85, 1.1), w * .55, dn_, 1)
        for i in range(1, n + 1):
            for s in (-1, 1):
                for r in range(dn_): 
                    k = R.random(); needle(*pts[i], ang[min(i, n - 1)] + s * R.uniform(.45, 1.15), R.uniform(9, 15) * S_ * (1.05 if i < n * .9 else .8), col(k), max(1, int(1.45 * S_)))
    twig(256 * S_, 1022 * S_, -math.pi / 2, 985 * S_, 8 * S_, 2, 2); twig(768 * S_, 1022 * S_, -math.pi / 2, 940 * S_, 6 * S_, 1, 2)
    a = np.asarray(im).astype(float) / 255; al = a[..., 3:]; dw = lambda q: q.reshape(1024, S_, 1024, S_, -1).mean((1, 3)); al1 = dw(al); c = dw(np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4) * al) / np.maximum(al1, 1e-4)
    fill = np.array([.032, .05, .022]); c = np.where(al1 > .02, c, fill); save('branch.png', np.concatenate([srgb(c), al1], -1))
    x = dw(np.asarray(nz).astype(float)[..., None] / 255)[..., 0]; save('branch_n.png', np.stack([x, np.full_like(x, .5), np.full_like(x, .9)], -1))
    print('branch coverage', (al1 > .5).mean())
def leaf():
    """left: a leafy twig (hazel); right: a tuft of tall dry grass with seed heads"""
    S_ = 3; W = 1024 * S_; im = Image.new('RGBA', (W, W), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rgb = lambda c: tuple(int(v) for v in np.clip(srgb(np.array(c)), 0, 1) * 255) + (255,)
    def one(x, y, a, L, k):
        h = R.random(); c = np.array([.050, .072, .018]) * (.55 + .75 * k) * R.uniform(.8, 1.2) if h > .16 else np.array([.135, .085, .020]) * R.uniform(.6, 1.1); u = np.array([math.cos(a), math.sin(a)]); n = np.array([-u[1], u[0]]); p = np.array([x, y]); wd = L * R.uniform(.30, .38); up = []; lo = []; m = 14; cv = R.normal(0, .10)
        for i in range(m + 1): t = i / m; b = math.sin(math.pi * t ** .72) ** .85 * (1 + .10 * (i % 2)); q = p + u * L * t + n * cv * L * t * t; up.append(tuple(q + n * wd * b)); lo.append(tuple(q - n * wd * b))
        d.polygon(up + lo[::-1], fill=rgb(c * .84)); mid = [tuple(p + u * L * i / m + n * cv * L * (i / m) ** 2) for i in range(m + 1)]; d.polygon(up + mid[::-1], fill=rgb(c * 1.12))
        for i in range(2, m - 1, 2): d.line([mid[i], up[min(i + 2, m)]], fill=rgb(c * .92), width=S_); d.line([mid[i], lo[min(i + 2, m)]], fill=rgb(c * .70), width=S_)
        d.line(mid, fill=rgb(c * 1.5 + .01), width=2 * S_)
    def twig(x, y, a, L, w, dep):
        n = 26; pts = [(x, y)]; b = a
        for i in range(n): b += R.normal(0, .045) - (b - a) * .12; x += math.cos(b) * L / n; y += math.sin(b) * L / n; pts.append((x, y))
        d.line(pts, fill=rgb((.050, .034, .022)), width=max(2, int(w)))
        if dep:
            for i in range(11): t = (i + .7) / 12; q = pts[int(t * n)]; twig(q[0], q[1], a + (1 if i % 2 else -1) * R.uniform(.6, .95), L * .40 * (1 - t * .55) * R.uniform(.8, 1.1), w * .5, dep - 1)
        st = 3 if dep else 2
        for i in range(8 if dep else 3, n + 1, st): s = 1 if (i // st) % 2 else -1; one(*pts[i], a + s * R.uniform(.5, 1.2), R.uniform(46, 78) * S_, R.random())
        one(*pts[-1], a, 60 * S_, .9)
    twig(256 * S_, 1020 * S_, -math.pi / 2, 900 * S_, 9 * S_, 1)
    for i in range(190):
        x = (768 + np.clip(R.normal(0, 70), -140, 140)) * S_; L = R.uniform(420, 960) * S_; e = (x / S_ - 768) * 1.9 + R.normal(0, 45); e = np.clip(e, 545 - x / S_, 990 - x / S_) * S_; k = R.random(); w = R.uniform(3.0, 6.5) * S_; c0 = np.array([.040, .046, .016]); c1 = np.array([.150, .128, .058]) if k > .35 else np.array([.105, .112, .040]); c1 = c1 * R.uniform(.7, 1.15); m = 16; P = []; bd = R.uniform(.0, .30) * L
        for j in range(m + 1): t = j / m; P.append((x + e * t * t, 1022 * S_ - L * t + bd * t ** 4))
        for j in range(m): t = j / m; ww = w * (1 - t) ** .6 + 1.2; ww2 = w * (1 - (j + 1) / m) ** .6 + 1; a, b = P[j], P[j + 1]; d.polygon([(a[0] - ww, a[1]), (a[0] + ww, a[1]), (b[0] + ww2, b[1]), (b[0] - ww2, b[1])], fill=rgb(c0 + (c1 - c0) * min(1, t * 1.5)))
        if k > .72:
            for j in range(60): t = R.uniform(.80, 1.0); q = P[min(int(t * m), m)]; z = P[min(int(t * m) + 1, m)]; f = t * m % 1; g = (q[0] + (z[0] - q[0]) * f, q[1] + (z[1] - q[1]) * f); an = -math.pi / 2 + R.normal(0, .7); d.line([g, (g[0] + math.cos(an) * 20 * S_, g[1] + math.sin(an) * 20 * S_)], fill=rgb(np.array([.18, .145, .072]) * R.uniform(.7, 1.1)), width=2 * S_)
    a = np.asarray(im).astype(float) / 255; al = a[..., 3:]; dw = lambda q: q.reshape(1024, S_, 1024, S_, -1).mean((1, 3)); al1 = dw(al); c = dw(np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4) * al) / np.maximum(al1, 1e-4)
    f = np.empty((1024, 1024, 3)); f[:, :512] = (.045, .060, .018); f[:, 512:] = (.13, .115, .05); c = np.where(al1 > .02, c, f); save('leaf.png', np.concatenate([srgb(c), al1], -1)); print('leaf coverage', (al1[:, :512] > .5).mean(), (al1[:, 512:] > .5).mean())
def noise():
    q = lambda x: np.clip(x * .17 + .5, 0, 1); save('noise.png', np.stack([q(spec(512, 2.2, 1, seed=60)), q(spec(512, 1.4, 4, seed=61)), q(spec(512, .6, 16, seed=62)), q(spec(512, 2.6, 2, 20, seed=63))], -1))
ALL = [noise, grass, forest, rock, bark, wood, water, cloth, branch, leaf]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f(); print(f.__name__, flush=True)
