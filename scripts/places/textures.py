"""Makes the game's own tiling textures (albedo + normal) for floors, walls and roofs.

    blender -b -P tools/models/outdoor/textures.py

Everything repeats without a seam: the noise is filtered in frequency space, so it wraps around.
Writes game/assets/textures/own/<name>_albedo.png and <name>_normal.png.
"""
import bpy, os, numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'))
OUT = os.path.join(ROOT, 'game/assets/textures/own'); os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def noise(n, fx, fy, sharp=2.0):
    """Wrapping noise 0..1 with about fx by fy blobs over the tile."""
    f = np.fft.fft2(rng.standard_normal((n, n)))
    ky = np.fft.fftfreq(n) * n; kx = np.fft.fftfreq(n) * n
    r = np.sqrt((kx[None, :] / fx) ** 2 + (ky[:, None] / fy) ** 2)
    out = np.real(np.fft.ifft2(f * np.exp(-r ** sharp)))
    out -= out.mean(); out /= out.std() * 5
    return np.clip(out + 0.5, 0, 1)


def normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    l = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / l * 0.5 + 0.5, dy / l * 0.5 + 0.5, 1 / l * 0.5 + 0.5], -1)


def write(name, rgb, h=None, strength=1.0):
    def put(path, a):
        n = a.shape[0]
        im = bpy.data.images.new('t', n, n, alpha=False)
        px = np.ones((n, n, 4), np.float32); px[..., :3] = np.clip(a[::-1], 0, 1)
        im.pixels.foreach_set(px.ravel()); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    put(os.path.join(OUT, name + '_albedo.png'), rgb)
    if h is not None: put(os.path.join(OUT, name + '_normal.png'), normal(h, strength))
    print('texture', name)


def hexc(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def ramp(t, *cols):
    t = np.clip(t, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]
    c = np.array([hexc(x) for x in cols]); return c[i] * (1 - f) + c[i + 1] * f


def planks(name, n, rows, cols, grain_cols, gap, strength):
    """Boards along x: rows boards over the tile height, each row shifted, with its own grain and tone."""
    y, x = np.mgrid[0:n, 0:n] / n
    row = np.floor(y * rows).astype(int)
    shift = rng.permutation(rows) / rows
    u = (x + shift[row]) * cols; col = np.floor(u).astype(int) % cols
    tone = rng.random((rows, cols)); off = rng.integers(0, n, (rows, cols, 2))
    fine = noise(n, 5, 260); wide = noise(n, 2.2, 46); pores = noise(n, 26, 420)
    yy, xx = np.mgrid[0:n, 0:n]
    oy = off[row, col, 0]; ox = off[row, col, 1]
    pick = lambda a: a[(yy + oy) % n, (xx + ox) % n]
    wave = pick(wide); rings = 0.5 + 0.5 * np.sin(wave * 46 + pick(fine) * 3)
    t = 0.32 * tone[row, col] + 0.34 * rings * 0.8 + 0.34 * pick(fine)
    rgb = ramp(t, *grain_cols) * (0.9 + 0.16 * tone[(row + 1) % rows, col])[..., None]
    rgb *= (1 - 0.35 * np.clip((pick(pores) - 0.74) * 4, 0, 1))[..., None]
    fy = np.abs((y * rows) % 1 - 0.5) * 2; fx = np.abs(u % 1 - 0.5) * 2
    g = np.maximum(np.clip((fy - (1 - gap)) / gap, 0, 1), np.clip((fx - (1 - gap * cols / rows)) / (gap * cols / rows), 0, 1))
    rgb *= (1 - 0.72 * g ** 1.5)[..., None]
    write(name, rgb, -g * 1.2 + pick(fine) * 0.10 - 0.1 * pick(pores) + tone[row, col] * 0.02, strength)


# warm oak floor, 12 boards over 2.4 m
planks('wood', 2048, 12, 2, ('#8a5a34', '#a8714a', '#bf8a5c', '#d0a075'), 0.035, 5)
# smoother light oak for slats, desk tops and cladding
planks('oak', 1024, 6, 1, ('#a8754a', '#bd8a58', '#cf9f6c', '#dbb384'), 0.0001, 2)

# carpet tiles of half a metre: short loops with a little colour between them, turned a quarter per tile
n = 1024; yy, xx = np.mgrid[0:n, 0:n]; cell = ((xx // (n // 2)) + (yy // (n // 2))) % 2
a = xx; b = yy
loops_a = 0.5 + 0.5 * np.sin(a * np.pi / 4) * np.cos(b * np.pi / 8 + (a // 8) * np.pi)
loops_b = 0.5 + 0.5 * np.sin(b * np.pi / 4) * np.cos(a * np.pi / 8 + (b // 8) * np.pi)
loops = np.where(cell == 0, loops_a, loops_b); big = noise(n, 9, 9); sp = noise(n, 250, 250)
edge = np.minimum(np.minimum(xx % 512, 511 - xx % 512), np.minimum(yy % 512, 511 - yy % 512)) < 2
v = 0.56 + 0.22 * loops + 0.16 * (sp - 0.5) + 0.10 * (big - 0.5) + 0.035 * (cell - 0.5); v = np.where(edge, v * 0.72, v)
write('carpet', np.stack([v, v, v], -1), loops * 0.5 + sp * 0.5, 2.2)

# vinyl: fine chips in three greys, seams every metre
chips = noise(n, 130, 130); c2 = noise(n, 60, 60); v = 0.80 + 0.05 * (c2 - 0.5)
v = np.where(chips > 0.70, v * 0.80, v); v = np.where(chips < 0.27, v * 1.14, v)
seam = np.minimum(np.minimum(xx, n - 1 - xx), np.minimum(yy, n - 1 - yy)) < 2
write('vinyl', np.stack([v, v, v], -1) * np.where(seam, 0.7, 1)[..., None], np.where(seam, 0.0, 1.0) + noise(n, 40, 40) * 0.25, 1.0)

# plaster: roller texture
p = noise(n, 120, 120) * 0.6 + noise(n, 45, 45) * 0.4; w = noise(n, 4, 4)
v = 0.93 + 0.05 * (w - 0.5) + 0.05 * (p - 0.5); write('plaster', np.stack([v, v, v], -1), p, 1.6)

# woven fabric for acoustic panels
th = 8; wa = np.sin(xx * 2 * np.pi / th) ; wb = np.sin(yy * 2 * np.pi / th)
over = ((xx // th + yy // th) % 2) == 0; h = np.where(over, np.abs(np.sin(yy * np.pi / th)), np.abs(np.sin(xx * np.pi / th)))
v = 0.66 + 0.26 * h + 0.14 * (noise(n, 200, 200) - 0.5) + 0.06 * (noise(n, 8, 8) - 0.5); write('fabric', np.stack([v, v, v], -1), h, 1.8)

# Dutch roof tiles: 5 across and 4 up over 1.2 m, each with a roll on the side and an overlap line
cx, cy = 5, 4; u = xx / n * cx; q = yy / n * cy; fu = u % 1; fq = q % 1
prof = np.where(fu < 0.34, np.sin(fu / 0.34 * np.pi) * 1.0, -0.35 * np.sin((fu - 0.34) / 0.66 * np.pi))
h = prof + fq * 0.9
tone = rng.random((cy, cx))[(q.astype(int)) % cy, (u.astype(int)) % cx]
t = 0.55 * tone + 0.3 * noise(n, 14, 14) + 0.15 * noise(n, 90, 90)
rgb = ramp(t, '#8e3f27', '#b0543a', '#c46a48', '#d08058'); rgb *= (0.80 + 0.16 * prof)[..., None]
rgb *= np.where(fq > 0.94, 0.45, 1.0)[..., None] * np.where((fu > 0.33) & (fu < 0.37), 0.7, 1)[..., None]
moss = np.clip((noise(n, 7, 7) - 0.62) * 4, 0, 1)[..., None] * 0.35; rgb = rgb * (1 - moss) + hexc('#6f6a4a') * moss
write('rooftile', rgb, h * 6, 1.0)

# painted timber boards (upright) for sheds and doors, neutral so it can be tinted
pl = xx / n * 8; f = np.abs(pl % 1 - 0.5) * 2; gap = np.clip((f - 0.92) / 0.08, 0, 1)
gr = noise(n, 200, 6); v = (0.86 + 0.14 * (gr - 0.5) + 0.07 * (rng.random(8)[pl.astype(int) % 8] - 0.5)) * (1 - 0.6 * gap)
write('boards', np.stack([v, v, v], -1), gr * 0.15 - gap, 4)
