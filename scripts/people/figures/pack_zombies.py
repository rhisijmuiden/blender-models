"""npz bakes -> textures. Needs numpy, scipy, pillow."""
import numpy as np, os, sys; from PIL import Image; from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, 'build', 'assets', 'textures', 'zombie'); os.makedirs(T, exist_ok=True)
for k in sys.argv[1:] or 'abc':
    d = np.load(H + '/build/zombie_%s.npz' % k); c = d['c'].astype('f4'); n = d['n'].astype('f4'); s = np.clip(c[..., :3], 0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); a = np.clip(nd.gaussian_filter(c[..., 3], .7), 0, 1)
    Image.fromarray((np.concatenate([s, a[..., None]], -1) * 255 + .5).astype('u1')).save(T + '/zombie_%s_albedo.png' % k); Image.fromarray((np.clip(n, 0, 1) * 255 + .5).astype('u1')).save(T + '/zombie_%s_nr.png' % k); print(k)
