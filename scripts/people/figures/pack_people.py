"""npz bakes of people.py -> textures. Needs numpy, scipy, pillow."""
import numpy as np, os, sys; from PIL import Image; from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, 'build', 'assets', 'textures', 'people'); os.makedirs(T, exist_ok=True)
for k in sys.argv[1:] or ('guard_a', 'guard_b', 'survivor_a', 'survivor_b'):
    d = np.load(H + '/build/%s.npz' % k); c = d['c'].astype('f4'); n = d['n'].astype('f4'); s = np.clip(c[..., :3], 0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); a = np.clip(nd.gaussian_filter(c[..., 3], .7), 0, 1)
    # fill the empty parts with the nearest colour: otherwise small islands (creases, seams) go black in the smaller mip levels
    ix = nd.distance_transform_edt(~nd.binary_opening(c[..., :3].max(-1) > 1e-4, iterations=1), return_distances=False, return_indices=True); s, n, a = s[ix[0], ix[1]], n[ix[0], ix[1]], a[ix[0], ix[1]]
    opaque = 'guard' in k; Image.fromarray(((s if opaque else np.concatenate([s, a[..., None]], -1)) * 255 + .5).astype('u1')).save(T + '/%s_albedo.png' % k); Image.fromarray((np.clip(n, 0, 1) * 255 + .5).astype('u1')).save(T + '/%s_nr.png' % k); print(k)
def elbows(k):
    """The thick jacket folds into itself in the crook of the arm: smooth those few points and point their normals outwards. Once per export."""
    import json, struct
    F = os.path.join(H, 'build', 'assets', 'models', k + '.glb'); b = open(F, 'rb').read(); e = 20 + struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:e]); B = bytearray(b[e + 8:])
    if J['asset'].get('extras', {}).get('elbows'): return
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(B, t, a['count'] * c, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    p = next(m['primitives'][0] for m in J['meshes'] if m['name'] == 'Person'); A = p['attributes']; P, N, I = acc(A['POSITION']), acc(A['NORMAL']), acc(p['indices'])[:, 0].reshape(-1, 3)
    jn = np.array([J['nodes'][j]['name'] for j in J['skins'][0]['joints']]); w = acc(A['WEIGHTS_0']).astype('f8'); w /= w.sum(1, keepdims=True); nm = jn[acc(A['JOINTS_0'])]; W = lambda s: (w * np.isin(nm, s)).sum(1)
    _, one, q = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True); q = q.ravel(); X = P[one].astype('f8'); K = q[I]; m = len(X)
    E = np.unique(np.sort(np.concatenate([K[:, [0, 1]], K[:, [1, 2]], K[:, [2, 0]]]), 1), axis=0); E = E[E[:, 0] != E[:, 1]]; deg = np.bincount(E.ravel(), minlength=m)[:, None]
    u = np.clip((np.minimum(W(['arm_l', 'arm_r']), W(['forearm_l', 'forearm_r']))[one] - .08) / .2, 0, 1)[:, None]
    for _ in range(12): s = np.zeros((m, 3)); np.add.at(s, E[:, 0], X[E[:, 1]]); np.add.at(s, E[:, 1], X[E[:, 0]]); X += (s / np.maximum(deg, 1) - X) * .5 * u
    f = np.cross(X[K[:, 1]] - X[K[:, 0]], X[K[:, 2]] - X[K[:, 0]]); g = np.zeros((m, 3)); [np.add.at(g, K[:, i], f) for i in range(3)]; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
    n2 = N * (1 - u[q]) + g[q] * u[q]; n2 /= np.linalg.norm(n2, axis=1, keepdims=True); P2 = X[q].astype('f4')
    for i, x in ((A['POSITION'], np.where(u[q] > 0, P2, P)), (A['NORMAL'], n2.astype('f4'))): a = J['accessors'][i]; o = J['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0); z = x.astype('<f4').tobytes(); B[o:o + len(z)] = z
    J['asset']['extras'] = {**J['asset'].get('extras', {}), 'elbows': 1}; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(F, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(k, 'elbows', int((u > 0).sum()))


if 'survivor_b' in (sys.argv[1:] or ['survivor_b']): elbows('survivor_b')
