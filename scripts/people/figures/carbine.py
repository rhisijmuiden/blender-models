"""The worn carbine of the guards and survivors: models it, bakes one small atlas and puts it in the people glb files.
python carbine.py [atlas size, 0 only counts triangles] [guard_a ...]   Run again after people.py."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'weapons')]
import bpy, math, json, struct, numpy as np
from mathutils import Vector as V, Matrix
import rifle as r, gunkit as k, atlas
from rifle import ext, box, cut, capsule
from gunkit import lathe, loft, smooth, sweep, prism, chamfer, bolt_head, cut_join, M
SIZE = int(sys.argv[1]) if len(sys.argv) > 1 else 1024; OUT = os.path.join(HERE, 'build', 'assets'); WHO = sys.argv[2:] or ('guard_a', 'guard_b', 'survivor_a', 'survivor_b')
r.reset(); S = bpy.context.scene; r.C = bpy.data.collections.new('gun'); S.collection.children.link(r.C); k.materials(); k._LODN[0] = .5
m = k.material; m('Receiver', (.030, .031, .033), .75, .42, .9, .2, 200, dust=.45); m('Wood', (.095, .040, .018), 0, .52, .35, .15, 120, edge=(.30, .17, .09), pattern='wood', col2=(.036, .015, .007), dust=.45, scratch=.2); m('Tape', (.060, .056, .046), 0, .85, 0, .4, 140, pattern='cloth', knurl=.008, dust=.4, scratch=0)
# same place as the old weapon: grip at the origin, muzzle at x 7.9, z 0.6
Z = .60
def ring(name, K, mat, n=14, s=2): return loft(name, [(x, z, 90 - a, w, h, p) for x, z, a, w, h, p in smooth(K, s)], mat, n)
# receiver: pressed steel with a rounded cover on top
ext('receiver', [(-.62, .22), (-.62, .58), (2.25, .58), (2.25, .22), (1.95, .12), (-.35, .12)], -.185, .185, M['Receiver'], .022, 1)
c = loft('cover', [(x, .57 + d, 0, .172 * q, .27 * q, 2.5) for x, d, q in ((-.60, 0, .80), (-.54, 0, .98), (.9, 0, 1), (2.06, 0, 1), (2.14, 0, .9))], 'Receiver', 14)
for x in (-.30, .02, .34): loft('rib', [(x + d, .575, 0, .172 * q, .27 * q, 2.5) for d, q in ((-.045, 1.), (-.025, 1.055), (.025, 1.055), (.045, 1.))], 'Receiver', 8, False)
box('port', .72, 1.62, -.190, -.15, .46, .66, M['Hole'], 0); box('carrier', .78, 1.56, -.196, -.15, .48, .63, M['Steel'], 0)
sweep('handle', [(1.30, -.17, .56), (1.33, -.30, .57), (1.36, -.42, .60)], .038, 'DarkSteel', 1, 7, 1); lathe('handle', [(-.43, .030), (-.42, .050), (-.35, .050), (-.33, .035)], 'DarkSteel', (1.36, 0, .60), 'Y', 8, bw=0)
ext('selector', [(-.28, .36), (-.24, .44), (.62, .40), (.66, .33), (-.20, .32)], -.215, -.18, M['DarkSteel'], .008, 1)
for x, z in ((-.42, .22), (.20, .26), (.52, .22), (1.95, .30)):
    for s in (-1, 1): lathe('rivet', [(s * .18, .042), (s * .200, .034)], 'DarkSteel', (x, 0, z), 'Y', 6, bw=0)
ext('dimple', capsule(1.12, 1.62, .27, .13, 3), -.196, .196, M['Receiver'], 0)
# sights: notch on a block, post between two ears
box('rear', 1.98, 2.34, -.13, .13, .62, .90, M['Receiver'], 0); ext('leaf', [(2.02, .90), (2.10, .99), (2.14, .99), (2.44, .88), (2.44, .84)], -.085, .085, M['DarkSteel'], .008, 1)
box('front', 6.52, 6.84, -.065, .065, .50, .90, M['DarkSteel'], 0)
for s in (-1, 1): ext('ear', [(6.56, .86), (6.60, 1.14), (6.74, 1.14), (6.80, .86)], s * .070 - .014, s * .070 + .014, M['DarkSteel'], .006, 1)
box('post', 6.66, 6.69, -.011, .011, .88, 1.08, M['DarkSteel'], 0)
# barrel, gas tube, brake, cleaning rod
lathe('barrel', [(2.2, .115), (4.9, .105), (4.92, .088), (7.16, .084)], 'Blued', (0, 0, Z), n=12, bw=0); lathe('gastube', [(2.3, .075), (5.05, .075)], 'Blued', (0, 0, .84), n=10, bw=0)
ext('gasblock', [(4.84, .46), (4.84, .90), (4.98, .945), (5.20, .92), (5.34, .70), (5.34, .47)], -.105, .105, M['Receiver'], .025, 1); lathe('rod', [(4.3, .022), (6.95, .022), (6.97, .034), (7.05, .034)], 'DarkSteel', (0, 0, .44), n=6, bw=0)
b = lathe('brake', [(7.10, .118), (7.14, .135), (7.72, .135), (7.80, .122), (7.90, .122), (7.90, .05), (7.72, .05)], 'DarkSteel', (0, 0, Z), n=14, bw=0, open_=True); lathe('bore', [(7.74, .056), (7.741, .004)], 'Hole', (0, 0, Z), n=10, bw=0, open_=True, look=1)
for x in (7.24, 7.42, 7.60):
    for s in (-1, 1): box('vent', x, x + .085, s * .139 - .006, s * .139 + .006, .53, .68, M['Hole'], 0)
# wood: two-piece hand guard, pistol grip, stock with tape
ring('fore', [(2.24, .42, 90, .150, .17, 3.2), (2.36, .42, 90, .215, .215, 3.4), (3.0, .415, 90, .235, .235, 3.0), (3.9, .43, 90, .215, .215, 3.0), (4.68, .46, 90, .180, .175, 3.2), (4.74, .47, 90, .145, .14, 3.2)], 'Wood', 12, 1)
ring('upper', [(2.40, .81, 90, .11, .10, 2.6), (2.50, .80, 90, .165, .145, 2.6), (3.6, .80, 90, .165, .145, 2.6), (4.62, .79, 90, .145, .130, 2.6), (4.70, .79, 90, .10, .09, 2.6)], 'Wood', 10, 1)
for i in range(3):
    for s in (-1, 1): ext('hole', capsule(2.78 + i * .56, 3.12 + i * .56, .800, .075, 3), s * .160 - .008, s * .160 + .008, M['Hole'], 0)
for x0, w in ((2.235, .222), (4.72, .190)): ext('band', [(x0, .24), (x0 + .09, .24), (x0 + .09, .90), (x0, .90)], -w, w, M['Receiver'], .02, 1)
ring('grip', [(.10, .18, 190, .135, .24, 2.8), (.05, -.10, 192, .135, .235, 2.5), (-.06, -.42, 196, .142, .245, 2.4), (-.19, -.86, 198, .150, .255, 2.5), (-.23, -1.0, 198, .135, .235, 2.5)], 'Wood', 12, 1)
P = [(-.56, .36, 92, .160, .20, 3.0), (-.95, .33, 95, .150, .205, 2.6), (-1.55, .25, 97, .165, .27, 2.5), (-2.5, .09, 97, .180, .40, 2.5), (-3.62, -.10, 95, .172, .545, 2.7)]
ring('stock', P, 'Wood', 14, 1); ring('buttplate', [(-3.60, -.10, 95, .178, .552, 2.8), (-3.70, -.11, 95, .178, .552, 2.8), (-3.73, -.11, 95, .150, .52, 2.8)], 'DarkSteel', 14, 1)
for i, x in enumerate((-1.60, -1.80, -2.01, -2.21)):
    t = (x + 1.55) / -.95; g = .016 + .006 * (i % 2); z, w, h = .25 - .16 * t, .165 + .015 * t, .27 + .13 * t; ring('tape', [(x + .03, z + .004, 99, w + .006, h + .006, 2.5), (x + .02, z + .004, 99, w + g, h + g, 2.5), (x - .19, z - .030, 94, w + g + .003, h + g + .026, 2.5), (x - .20, z - .030, 94, w + .006, h + .018, 2.5)], 'Tape', 12, 1)
# trigger and guard
sweep('guard', [(.02, 0, .13), (.10, 0, -.13), (.32, 0, -.20), (.66, 0, -.19), (.86, 0, -.08), (.90, 0, .13)], .026, 'DarkSteel', 2.2, 7, 2); ext('trigger', [(.34, .14), (.44, .14), (.41, .02), (.47, -.11), (.42, -.12), (.33, .01)], -.035, .035, M['DarkSteel'], .008, 1)
# curved magazine with pressed ribs and a floor plate
def arc(t, d): a = math.radians(-6 + 26 * t); c = V((1.34 + .46 * t * t, 0, .16 - 1.36 * t)); return (c.x + d * math.cos(a), c.z + d * math.sin(a))
n = 7; ext('mag', [arc(i / n, -.30) for i in range(n + 1)] + [arc(i / n, .30) for i in range(n, -1, -1)], -.118, .118, M['Receiver'], .022, 1)
for d in (-.15, .0, .15): ext('mr', [arc(.16 + .76 * i / 5, d - .030) for i in range(6)] + [arc(.16 + .76 * i / 5, d + .030) for i in range(5, -1, -1)], -.130, .130, M['Receiver'], 0)
ext('floor', [arc(.975, -.325), arc(1.03, -.325), arc(1.03, .325), arc(.975, .325)], -.135, .135, M['Receiver'], .012, 1); ext('catch', [(.96, .12), (1.06, .12), (1.06, -.14), (1.01, -.17), (.95, -.05)], -.05, .05, M['DarkSteel'], .01, 1)
# sling of webbing, hanging on the left side
a, b, pts = V((4.05, .225, .30)), V((-3.05, .190, -.25)), []
for i in range(13): t = i / 12; p = a.lerp(b, t); pts.append(p - V((0, -.03 * math.sin(math.pi * t), 4 * t * (1 - t) * 1.25)))
vv = []; ff = []
for i, p in enumerate(pts):
    d = (pts[min(i + 1, 12)] - pts[max(i - 1, 0)]).normalized(); u = V((-d.z, 0, d.x)) * -.13; w = V((0, .012, 0)); vv += [p - u - w, p + u - w, p + u + w, p - u + w]
for i in range(12): ff += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
me = bpy.data.meshes.new('sling'); me.from_pydata(vv, [], ff + [(0, 1, 2, 3), (48, 49, 50, 51)]); k._finish(me, 'sling', 'Strap')
for p in (a, b): sweep('swivel', [(p.x - .13, p.y - .05, p.z + .10), (p.x - .14, p.y + .02, p.z - .02), (p.x + .14, p.y + .02, p.z - .02), (p.x + .13, p.y - .05, p.z + .10)], .018, 'DarkSteel', 1, 5, 1)
k.weigh()
parts = atlas.collect(r.C, lambda n, g: {'sling': .6, 'mag': .8, 'hole': .4, 'vent': .5, 'bore': .4}.get(n, 1.), 'Weapon')
if SIZE == 0: sys.exit()
bpy.data.collections.remove(r.C); G = atlas.unwrap(parts); atlas.bake_all(G, SIZE, 'gun', os.path.join(OUT, 'textures', 'people')); o = G['Weapon']
# 10 cm, muzzle +X -> metres, glTF axes of the weapon node: right +X, up +Y, muzzle -Z
me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); lp = np.zeros(nt * 3, 'i'); me.loop_triangles.foreach_get('loops', lp); vi = np.zeros(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi)
co = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); no = np.zeros(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', no); uv = np.zeros(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv)
turn = lambda a: np.stack([-a[:, 1], a[:, 2], -a[:, 0]], 1); co = turn(co.reshape(-1, 3)[vi[lp]]) * .1; no = turn(no.reshape(-1, 3)[lp]); uv = uv.reshape(-1, 2)[lp]; uv[:, 1] = 1 - uv[:, 1]
d = np.concatenate([co, no, uv], 1).astype('<f4'); _, one, ix = np.unique(np.round(d, 5), axis=0, return_index=True, return_inverse=True); d = d[one]; ix = ix.ravel().astype('<u2'); print('gun', nt, 'triangles', len(d), 'points')
def put(who):
    """swaps the Weapon mesh inside a glb; the rest of the file stays as it is"""
    F = os.path.join(OUT, 'models', who + '.glb'); b = open(F, 'rb').read(); e = 20 + struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:e]); B = b[e + 8:]; p = next(m for m in J['meshes'] if m['name'] == 'Weapon')['primitives'][0]; old = set(p['attributes'].values()) | {p['indices']}
    data = {'POSITION': (d[:, :3], 'VEC3', 5126, 34962), 'NORMAL': (d[:, 3:6], 'VEC3', 5126, 34962), 'TEXCOORD_0': (d[:, 6:], 'VEC2', 5126, 34962), 'i': (ix, 'SCALAR', 5123, 34963)}; p['attributes'] = {}; slots = sorted(old)
    for n, (a, t, c, tg) in data.items():      # the old accessors are used again, their old bytes are dropped below
        i = slots.pop(0) if slots else len(J['accessors']); J['accessors'][i:i + 1] = [{'bufferView': -1, 'componentType': c, 'count': len(a), 'type': t, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if n == 'POSITION' else {}), '_': (a.tobytes(), tg)}]
        if n == 'i': p['indices'] = i
        else: p['attributes'][n] = i
    views = []; buf = b''; seen = {}
    for i, a in enumerate(J['accessors']):
        if '_' in a: raw, tg = a.pop('_'); q = {'target': tg}
        elif a['bufferView'] in seen: a['bufferView'] = seen[a['bufferView']]; continue
        else: q = dict(J['bufferViews'][a['bufferView']]); raw = B[q.get('byteOffset', 0):q.get('byteOffset', 0) + q['byteLength']]; seen[a['bufferView']] = len(views)
        a['bufferView'] = len(views); views.append({**q, 'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(raw)}); buf += raw + b'\0' * (-len(raw) % 4)
    assert not J.get('images'); J['bufferViews'] = views; J['buffers'] = [{'byteLength': len(buf)}]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(F, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf); print(who, len(b), '->', 28 + len(j) + len(buf))
for w_ in WHO: put(w_)
