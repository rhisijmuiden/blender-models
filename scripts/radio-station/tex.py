"""Textures for the models, drawn with numpy: wood, fabric, brushed metal, and a small canvas for front panels and screens.

Every surface texture tiles. Files are kept in the temp folder and made again when this file changes.
"""
import bpy, hashlib, math, os, tempfile
import numpy as np

CACHE = os.path.join(tempfile.gettempdir(), 'studio-tex-' + hashlib.md5(open(__file__, 'rb').read()).hexdigest()[:8])
os.makedirs(CACHE, exist_ok=True)


def rgb(c):
    """'#rrggbb' as display values 0..1."""
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], dtype=np.float32)


def save(name, a, q=90):
    """Writes an image (row 0 on top) as JPEG and returns the path."""
    if a.ndim == 2:
        a = np.repeat(a[:, :, None], 3, 2)
    h, w = a.shape[:2]
    px = np.ones((h, w, 4), np.float32)
    px[:, :, :3] = np.clip(a[::-1], 0, 1)
    im = bpy.data.images.new('tmp', w, h)
    im.pixels.foreach_set(px.ravel())
    path = os.path.join(CACHE, name + '.jpg')
    im.filepath_raw = path
    im.file_format = 'JPEG'
    im.save(quality=q)
    bpy.data.images.remove(im)
    return path


def noise(n, fx, fy, seed, low=0.0):
    """Tiling noise around 0 with spread 1; fx and fy are the highest number of waves per tile."""
    r = np.random.default_rng(seed)
    k = np.fft.fft2(r.standard_normal((n, n)))
    f = np.fft.fftfreq(n) * n
    d = (f[None, :] / fx) ** 2 + (f[:, None] / fy) ** 2
    m = np.exp(-d)
    if low:
        m *= 1 - np.exp(-d / low ** 2)
    m[0, 0] = 0
    a = np.real(np.fft.ifft2(k * m))
    return (a / a.std()).astype(np.float32)


def normal(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    v = np.stack([-dx, dy, np.ones_like(dx)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return v * 0.5 + 0.5


def orm(rough, metal=0.0):
    a = np.ones(rough.shape + (3,), np.float32)
    a[:, :, 1] = np.clip(rough, 0.03, 1)
    a[:, :, 2] = metal
    return a


def _mix(a, b, t):
    t = np.clip(t, 0, 1)[:, :, None]
    return a * (1 - t) + b * t


def _wood(n, light, mid, dark, seed, rings=14):
    v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n
    warp = noise(n, 1.7, 4, seed) * 0.34 + noise(n, 5, 14, seed + 1) * 0.06
    ring = np.sin(2 * np.pi * (v * rings + warp * 1.7))
    ring = np.sign(ring) * np.abs(ring) ** 0.7
    fibre = noise(n, 9, n / 5, seed + 2)
    pores = np.clip(noise(n, 26, n / 3.2, seed + 3) - 1.25, 0, 1.5)
    tone = noise(n, 1.6, 3, seed + 4)
    a = _mix(rgb(light)[None, None], rgb(mid)[None, None], 0.45 + 0.3 * ring + 0.16 * fibre + 0.12 * tone)
    a = _mix(a, rgb(dark)[None, None], pores * 0.55 + np.clip(ring - 0.72, 0, 1) * 0.9)
    h = -pores * 0.8 + fibre * 0.12
    rough = 0.47 + pores * 0.2 + fibre * 0.03 - tone * 0.02
    return a, h, rough


def _build(name):
    n = 1024
    if name in ('oak', 'walnut', 'birch', 'worn'):
        cols = {'oak': ('#dcb27d', '#c08f58', '#875a31'), 'walnut': ('#8a5a3a', '#623b25', '#35200f'),
                'birch': ('#ead7b4', '#dcc299', '#b08f63'), 'worn': ('#b58450', '#8f5f35', '#553519')}[name]
        a, h, r = _wood(n, *cols, seed={'oak': 3, 'walnut': 11, 'birch': 19, 'worn': 27}[name], rings=11 if name == 'walnut' else 14)
        if name == 'worn':
            c = Canvas(n, n); c.a = a.astype(np.float32)
            g = np.random.default_rng(5)
            fade = np.clip(noise(n, 3, 3, 40) * 0.5, 0, 0.6)
            c.a = _mix(c.a, rgb('#cfa878')[None, None], fade * 0.7)
            for _ in range(70):
                x, y, t = g.random() * n, g.random() * n, g.random() * 6.3
                l = 20 + g.random() * 150
                c.line(x, y, x + math.cos(t) * l, y + math.sin(t) * l, 1.0 + g.random(), '#e6c79a' if g.random() > .4 else '#4a2d16', .28)
            for x, y, q in ((220, 300, 41), (252, 322, 41), (760, 640, 44), (610, 180, 38)):
                c.ring(x, y, q, 4, '#4a2b14', a=.34)
            for _ in range(26):
                c.circ(g.random() * n, g.random() * n, 2 + g.random() * 9, '#3b2413', .18)
            a = c.a; r = r + fade * 0.25 + 0.06
        return {'col': a, 'nrm': normal(h, 0.9), 'orm': orm(r)}
    n = 512
    if name == 'plastic':
        h = noise(n, 120, 120, 1, .25)
        return {'nrm': normal(h, .018), 'orm': orm(.44 + noise(n, 5, 5, 2) * .035 + h * .02)}
    if name == 'metal':
        h = noise(n, 14, 200, 3) * .7 + noise(n, 30, 220, 4) * .3
        return {'nrm': normal(h, .035), 'orm': orm(.33 + h * .035 + noise(n, 4, 4, 5) * .015, 1.0)}
    if name == 'rubber':
        h = noise(n, 90, 90, 6, .3)
        return {'nrm': normal(h, .08), 'orm': orm(.82 + h * .04)}
    if name == 'fabric':
        v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n
        k = 40
        over = (np.floor(u * k) + np.floor(v * k)) % 2
        pu, pv = np.abs(np.sin(np.pi * u * k)), np.abs(np.sin(np.pi * v * k))
        h = np.where(over > .5, pu ** .6 * (.55 + .45 * np.abs(np.cos(np.pi * (v * k - .5)))), pv ** .6 * (.55 + .45 * np.abs(np.cos(np.pi * (u * k - .5)))))
        fuzz = noise(n, 140, 140, 8) * .05
        tone = .80 + .20 * h + fuzz + noise(n, 9, 9, 9) * .025 + np.where(over > .5, .03, 0)
        return {'col': np.repeat(tone[:, :, None], 3, 2), 'nrm': normal(h + fuzz, 1.3), 'orm': orm(.93 - h * .05)}
    if name == 'leather':
        h = np.abs(noise(n, 34, 34, 12)) ** .6 + noise(n, 110, 110, 13) * .08
        return {'nrm': normal(h, .22), 'orm': orm(.50 - h * .09)}
    if name == 'stone':
        a = .5 + noise(n, 150, 150, 14) * .1 + noise(n, 30, 30, 15) * .05
        sp = np.clip(noise(n, 70, 70, 16) - 1.6, 0, 1)
        t = np.clip(.86 + (a - .5) * .35 - sp * .7, 0, 1)
        return {'col': np.repeat(t[:, :, None], 3, 2), 'orm': orm(.28 + (a - .5) * .2)}
    if name == 'soil':
        h = noise(n, 24, 24, 17) + noise(n, 80, 80, 18) * .7
        t = np.clip(.62 + h * .16, 0, 1)
        return {'col': np.repeat(t[:, :, None], 3, 2), 'nrm': normal(h, 1.2), 'orm': orm(np.full((n, n), .95, np.float32))}
    if name == 'leaf':
        # one leaf fills the picture: u along the leaf, v across it
        v, u = np.mgrid[0:n, 0:n].astype(np.float32) / n
        s = np.abs(v - .5) * 2
        vein = np.abs(((u * 9 - s * 1.7) % 1) - .5) * 2
        h = -np.clip(1 - s * 22, 0, 1) * .9 - np.clip(1 - (1 - vein) * 9, 0, 1) * .55 + noise(n, 40, 40, 20) * .05
        t = .80 - h * .22 + noise(n, 7, 7, 21) * .035 - s * .07
        return {'col': np.stack([t, np.clip(t * 1.02, 0, 1), t * .93], 2), 'nrm': normal(h, 2.2), 'orm': orm(.42 + np.abs(noise(n, 30, 30, 22)) * .05)}
    if name == 'galv':
        # spangled zinc
        r = np.random.default_rng(3)
        p = r.random((1300, 2)) * n
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        best = np.full((n, n), 1e9, np.float32); idx = np.zeros((n, n), int)
        for i, (x, y) in enumerate(p):
            dx = np.abs(xx - x); dx = np.minimum(dx, n - dx); dy = np.abs(yy - y); dy = np.minimum(dy, n - dy)
            d = dx * dx + dy * dy; m = d < best; best[m] = d[m]; idx[m] = i
        t = r.random(1300).astype(np.float32)[idx]
        return {'col': np.repeat((.84 + t * .07 + noise(n, 6, 6, 30) * .02)[:, :, None], 3, 2), 'orm': orm(.44 + t * .05, .9)}
    raise KeyError(name)


def surface(name):
    """Paths of the maps of a surface: col, nrm, orm (the ones it has)."""
    out = {}
    done = os.path.join(CACHE, name + '.ok')
    if not os.path.exists(done):
        for k, a in _build(name).items():
            save(name + '_' + k, a, 88 if k == 'col' else 80)
        open(done, 'w').close()
    for k in ('col', 'nrm', 'orm'):
        p = os.path.join(CACHE, name + '_' + k + '.jpg')
        if os.path.exists(p):
            out[k] = p
    return out


class Canvas:
    """A drawing with soft edges; coordinates in pixels, y down."""

    def __init__(self, w, h, bg='#000000'):
        self.w, self.h = w, h
        self.a = np.tile(rgb(bg), (h, w, 1)).astype(np.float32)

    def _put(self, x0, y0, x1, y1, sdf, c, a):
        x0, y0, x1, y1 = max(0, int(x0) - 2), max(0, int(y0) - 2), min(self.w, int(x1) + 3), min(self.h, int(y1) + 3)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) + .5
        m = np.clip(.5 - sdf(xx, yy), 0, 1)[:, :, None] * a
        self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] * (1 - m) + rgb(c) * m

    def rect(self, x, y, w, h, c, r=0, a=1.0):
        cx, cy, hw, hh = x + w / 2, y + h / 2, w / 2, h / 2
        r = min(r, hw, hh)

        def f(X, Y):
            dx, dy = np.abs(X - cx) - hw + r, np.abs(Y - cy) - hh + r
            return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
        self._put(x, y, x + w, y + h, f, c, a)

    def frame(self, x, y, w, h, t, c, r=0, a=1.0):
        cx, cy, hw, hh = x + w / 2, y + h / 2, w / 2, h / 2

        def f(X, Y):
            dx, dy = np.abs(X - cx) - hw + r, np.abs(Y - cy) - hh + r
            return np.abs(np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r + t / 2) - t / 2
        self._put(x, y, x + w, y + h, f, c, a)

    def circ(self, x, y, r, c, a=1.0):
        self._put(x - r, y - r, x + r, y + r, lambda X, Y: np.hypot(X - x, Y - y) - r, c, a)

    def ring(self, x, y, r, t, c, a=1.0, a0=None, a1=None):
        """A ring, or the part from a0 to a1 degrees (clockwise from the top)."""
        def f(X, Y):
            d = np.abs(np.hypot(X - x, Y - y) - r) - t / 2
            if a0 is not None:
                g = np.degrees(np.arctan2(X - x, y - Y)) % 360
                d = np.where((g - a0) % 360 <= a1 - a0, d, 9)
            return d
        self._put(x - r - t, y - r - t, x + r + t, y + r + t, f, c, a)

    def line(self, x0, y0, x1, y1, t, c, a=1.0):
        dx, dy = x1 - x0, y1 - y0
        q = max(1e-6, dx * dx + dy * dy)

        def f(X, Y):
            k = np.clip(((X - x0) * dx + (Y - y0) * dy) / q, 0, 1)
            return np.hypot(X - x0 - k * dx, Y - y0 - k * dy) - t / 2
        self._put(min(x0, x1) - t, min(y0, y1) - t, max(x0, x1) + t, max(y0, y1) + t, f, c, a)

    def ticks(self, x, y, r0, r1, n, t, c, span=270, a=1.0):
        """Scale marks around a knob, open at the bottom."""
        for i in range(n):
            g = math.radians(-span / 2 + span * i / (n - 1))
            s, k = math.sin(g), -math.cos(g)
            self.line(x + s * r0, y + k * r0, x + s * r1, y + k * r1, t, c, a)

    def grad(self, x, y, w, h, c0, c1):
        x, y, w, h = int(x), int(y), int(w), int(h)
        t = np.linspace(0, 1, h)[:, None, None]
        self.a[y:y + h, x:x + w] = rgb(c0) * (1 - t) + rgb(c1) * t

    def label(self, x, y, w, h, c, a=.8, seed=0):
        """Dashes where a caption would be; never letters."""
        r = np.random.default_rng(seed); p = 0
        while p < w - h * .6:
            q = min(w - p, h * (1.6 + r.random() * 2.6)); self.rect(x + p, y + h * .2, q - h * .5, h * .6, c, h * .3, a); p += q

    def wave(self, x, y, w, h, c, seed=0, step=3, t=2, played=1.0, c2=None, quiet=.12):
        """An audio waveform; the part after 'played' gets colour c2."""
        r = np.random.default_rng(seed)
        n = int(w / step)
        e = np.abs(np.convolve(r.standard_normal(n + 24), np.ones(12) / 12, 'same')[12:12 + n])
        e = e / e.max() * .6 + r.random(n) * .4
        beat = .55 + .45 * np.abs(np.sin(np.arange(n) * .55 + seed))
        for i in range(n):
            q = max(quiet, e[i] * beat[i]) * h
            self.rect(x + i * step, y + (h - q) / 2, t, q, c if i < n * played else (c2 or c), t / 2)
