"""First-person gloved hands with sleeves (arms.glb: HandR, HandL) and the brass case (case.glb).
Origin = palm, axes = rifle axes (Godot: muzzle -Z, up +Y), so a hand placed on GripR / GripL with no rotation fits.
Morph targets: open, pinch. python hands.py <mpfb2 data dir> [--nobake]"""
import sys, os, math, json, gzip; import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix, Quaternion as Q, noise
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; MD = os.path.join(HERE, 'build', 'assets', 'models'); os.makedirs(MD, exist_ok=True); TX = os.path.join(HERE, 'build', 'assets', 'textures', 'arms'); os.makedirs(TX, exist_ok=True); BAKE = '--nobake' not in sys.argv; SIZE = 2048
co = []; faces = []; fg = []; g = ''
for l in open(D + '/3dobjs/base.obj'):
    p = l.split()
    if p and p[0] == 'v': co.append([float(x) for x in p[1:4]])
    elif p and p[0] == 'g': g = p[1]
    elif p and p[0] == 'f': faces.append([int(k.split('/')[0]) - 1 for k in p[1:]]); fg.append(g)
v = np.array(co); FG = np.array(fg)
for n, w in (('caucasian-male-young', 1), ('universal-male-young-averagemuscle-averageweight', .7), ('universal-male-young-maxmuscle-averageweight', .3)):
    for l in gzip.open(D + '/targets/macrodetails/' + n + '.target.gz', 'rt'):
        p = l.split()
        if len(p) == 4 and p[0] != '#': v[int(p[0])] += w * np.array([float(x) for x in p[1:]])
s = 1.86 / (v[:13380, 1].max() - v[:13380, 1].min()); P = np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1) * s       # Blender axes, facing -Y, left = +X
RIG = json.load(open(D + '/rigs/standard/rig.game_engine.json')); RIG = RIG.get('bones', RIG); VG = json.load(open(D + '/mesh_metadata/basemesh_vertex_groups.json')); WJ = json.load(open(D + '/rigs/standard/weights.game_engine.json'))['weights']
jc = lambda c: P[[i for a, b in VG[c] for i in range(a, b + 1)] if isinstance(VG[c][0], list) else VG[c]].mean(0)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); S = bpy.context.scene
nz = lambda v: v / np.linalg.norm(v)
def rot(ax, deg): return np.array(Matrix.Rotation(math.radians(deg), 3, V(ax)))
FI = ('index', 'middle', 'ring', 'pinky')
# finger curl per joint in degrees; thumb: swing over the palm, then curl
POSES = {'R': {'grip': dict(index=(6, 24, 16), middle=(40, 92, 58), ring=(44, 94, 58), pinky=(48, 92, 58), thumb=(30, 34, 34), splay=3), 'open': dict(index=(12, 16, 10), middle=(16, 18, 12), ring=(20, 20, 14), pinky=(24, 22, 16), thumb=(8, 6, 6), splay=5), 'pinch': dict(index=(48, 52, 30), middle=(56, 58, 34), ring=(66, 66, 40), pinky=(70, 70, 44), thumb=(42, 26, 22), splay=1)},
 'L': {'grip': dict(index=(30, 40, 26), middle=(34, 42, 28), ring=(38, 42, 28), pinky=(42, 42, 28), thumb=(-4, 12, 12), splay=4), 'open': dict(index=(10, 14, 10), middle=(12, 16, 12), ring=(16, 18, 14), pinky=(20, 20, 14), thumb=(0, 6, 6), splay=6), 'pinch': dict(index=(44, 48, 28), middle=(48, 52, 30), ring=(52, 54, 32), pinky=(56, 56, 34), thumb=(36, 24, 20), splay=1)}}
# wanted directions in rifle axes (Blender: muzzle +Y, right +X, up +Z): fingers, palm normal, wrist -> elbow
DIR = {'R': dict(F=(-.10, .93, -.34), N=(-1, 0, 0), E=(.30, -.80, -.52)), 'L': dict(F=(.74, .64, .06), N=(0, -.05, 1), E=(-.42, -.66, -.62))}
objs = []
for side in 'RL':
    q = side.lower(); J = {n: np.array(jc(b['head']['cube_name'])) for n, b in RIG.items() if n.endswith('_' + q) and b['head']['strategy'] == 'CUBE'}; TL = {n: np.array(jc(b['tail']['cube_name'])) for n, b in RIG.items() if n.endswith('_' + q) and b['tail']['strategy'] == 'CUBE'}
    wr = J['hand_' + q]; F0 = nz(J['middle_01_' + q] - wr); T0 = J['index_01_' + q] - J['pinky_01_' + q]; T0 = nz(T0 - F0 * (T0 @ F0)); N0 = np.cross(T0, F0) if side == 'R' else np.cross(F0, T0); d = DIR[side]; F1 = nz(np.array(d['F'])); N1 = np.array(d['N'], float); N1 = nz(N1 - F1 * (N1 @ F1)); T1 = np.cross(F1, N1) if side == 'R' else np.cross(N1, F1)
    A = np.stack([F1, N1, T1], 1) @ np.stack([F0, N0, T0], 1).T; pc = wr * .30 + J['middle_01_' + q] * .70 + N0 * .021
    names = ['lowerarm_' + q, 'hand_' + q] + ['%s_0%d_%s' % (f, i, q) for f in FI + ('thumb',) for i in (1, 2, 3)]; W = np.zeros((len(P), len(names)))
    for j, n in enumerate(names): a = np.array(WJ[n], float); W[a[:, 0].astype(int), j] = a[:, 1]
    keep = W.sum(1) > .97; W /= np.maximum(W.sum(1, keepdims=True), 1e-6); al = ((P - J['lowerarm_' + q]) @ (wr - J['lowerarm_' + q])) / ((wr - J['lowerarm_' + q]) @ (wr - J['lowerarm_' + q])); L_ = np.linalg.norm(wr - J['lowerarm_' + q])
    def pose(X, ps):
        G = {'hand_' + q: (A, A @ (wr - pc))}      # rotation, new joint position
        e0 = nz(J['lowerarm_' + q] - wr); e1 = nz(np.array(d['E'])); R_ = np.array(V(A @ e0).rotation_difference(V(e1)).to_matrix()) @ A; G['lowerarm_' + q] = (R_, G['hand_' + q][1], wr)
        for f in FI + ('thumb',):
            par = 'hand_' + q
            for i in (1, 2, 3):
                n = '%s_0%d_%s' % (f, i, q); Rp, pp = G[par][:2]; jp = pp + Rp @ (J[n] - (J[par])); dr = nz(TL[n] - J[n]); a = ps[f][i - 1]
                if f == 'thumb':
                    ax = nz(np.cross(T0, N0)) if i == 1 else nz(np.cross(dr, N0 * .75 + F0 * .25 - T0 * .55)); r = rot(ax, a)
                else:
                    r = rot(nz(np.cross(dr, N0)), a)
                    if i == 1: r = r @ rot(N0, ps['splay'] * (1.4 - FI.index(f)) * (1 if side == 'R' else -1) * .8)
                G[n] = (Rp @ r, jp); par = n
        out = np.zeros_like(X)
        for j, n in enumerate(names): Rb, pb = G[n][:2]; piv = wr if n.startswith('lower') else J[n]; out += (W[ids, j] if part == 'glove' else np.full(len(ids), float(j == 0)))[:, None] * ((X - piv) @ Rb.T + pb)
        return out
    nrm = np.zeros_like(P)
    for f in faces: n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); [nrm.__setitem__(k, nrm[k] + n) for k in f]
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    # glove: hand skin, slightly thicker, creases softened; cuff of the glove; sleeve from the clothing helper
    for part in ('glove', 'sleeve'):
        sel = [f for f, gr in zip(faces, FG) if gr == ('body' if part == 'glove' else 'helper-tights') and keep[f].all() and (al[f].mean() > (.86 if part == 'glove' else .02)) and (part == 'glove' or al[f].mean() < 1.0)]
        ids = sorted({k for f in sel for k in f}); mp = {k: i for i, k in enumerate(ids)}; X = P[ids].copy(); n = nrm[ids]; F_ = [[mp[k] for k in f] for f in sel]
        if part == 'glove':
            nb = [set() for _ in ids]
            for f in F_:
                for a, b in zip(f, f[1:] + f[:1]): nb[a].add(b); nb[b].add(a)
            nb = [list(b) for b in nb]
            for _ in range(3): X = X * .45 + .55 * np.array([X[b].mean(0) for b in nb])
            cu = np.clip((1.0 - al[ids]) / .14, 0, 1); X = X + n * (.0021 + .0045 * cu)[:, None]
        else:
            fo = np.array([noise.noise(V(x) * 26) * .55 + noise.noise(V((x[0] * 60, x[1] * 60, x[2] * 22))) * .45 for x in X]); ta = al[ids]; X = X + n * (.0145 + .010 * fo - .004 * np.clip((ta - .8) / .2, 0, 1))[:, None]
        # straight hems: border rings go to one level along the arm, plus a turned-in edge
        ec = {}
        for f in F_:
            for a, b in zip(f, f[1:] + f[:1]): ec.setdefault((min(a, b), max(a, b)), []).append((a, b))
        bd = [e[0] for e in ec.values() if len(e) == 1]; ax_ = (wr - J['lowerarm_' + q]); ta = ((X - J['lowerarm_' + q]) @ ax_) / (ax_ @ ax_); bv = sorted({k for e in bd for k in e}); top = {k for k in bv if ta[k] > .5}
        for k in bv: tg_ = {'glove': (.84, .84), 'sleeve': (-.45, .955)}[part][k in top]; X[k] = X[k] + ax_ * (tg_ - ta[k])
        cen = {t: X[[k for k in bv if (k in top) == t]].mean(0) for t in {k in top for k in bv}}; add = {k: len(X) + i for i, k in enumerate(bv)}
        X = np.concatenate([X, [X[k] + (cen[k in top] - X[k]) * .14 + ax_ * (.03 if (part == 'glove' or k not in top) else -.03) for k in bv]]); n = np.concatenate([n, n[bv]]); ids = list(ids) + [ids[k] for k in bv]; F_ += [[b, a, add[a], add[b]] for a, b in bd]
        base = pose(X, POSES[side]['grip']); me = bpy.data.meshes.new(part); me.from_pydata([tuple(x) for x in base], [], F_); o = bpy.data.objects.new('%s_%s' % (part, side), me); S.collection.objects.link(o); o['side'] = side; me.polygons.foreach_set('use_smooth', [True] * len(F_))
        at = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); knuck = np.zeros(len(ids))
        if part == 'glove':
            for f in FI: 
                for i, r_ in ((1, .013), (2, .010)): knuck = np.maximum(knuck, np.clip(1.6 - np.linalg.norm(P[ids] - J['%s_0%d_%s' % (f, i, q)], axis=1) / r_, 0, 1) * (n @ -N0 > .15))
        palm = np.clip((n @ N0) * 1.6, 0, 1); at.data.foreach_set('color', np.stack([knuck, palm, np.clip(al[ids], 0, 1.5) / 1.5, np.ones(len(ids))], -1).ravel()); o.shape_key_add(name='Basis')
        for k in ('open', 'pinch'): sk = o.shape_key_add(name=k); sk.data.foreach_set('co', pose(X, POSES[side][k]).ravel())
        objs.append(o)
# ---- materials
def mk(name, f):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; n.clear(); tc = n.new('ShaderNodeTexCoord').outputs['Object']; vc = n.new('ShaderNodeVertexColor'); vc.layer_name = 'Mask'; sp = n.new('ShaderNodeSeparateColor'); l.new(vc.outputs[0], sp.inputs[0])
    def no(sc, det=5): t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; l.new(tc, t.inputs[0]); return t.outputs['Fac']
    def setv(so, x): so.default_value = x if isinstance(x, (int, float)) else (*x, 1) if isinstance(x, tuple) else so.default_value; (not isinstance(x, (int, float, tuple))) and l.new(x, so)
    def mix(a, b, c, mode='MIX'): x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; setv(x.inputs[0], a); setv(x.inputs[6], b); setv(x.inputs[7], c); return x.outputs[2]
    def rng(x, a, b, c=0., d=1.): r = n.new('ShaderNodeMapRange'); l.new(x, r.inputs[0]); r.inputs[1].default_value = a; r.inputs[2].default_value = b; r.inputs[3].default_value = c; r.inputs[4].default_value = d; return r.outputs[0]
    def mul(a, b): x = n.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; setv(x.inputs[0], a); setv(x.inputs[1], b); return x.outputs[0]
    def bump(h, st, dist, prev=None): b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = dist; l.new(h, b.inputs['Height']); prev and l.new(prev, b.inputs['Normal']); return b.outputs[0]
    ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .02; c, r, nr = f(sp.outputs, no, mix, rng, mul, bump); c = mix(1., c, mix(rng(ao.outputs['AO'], .15, .9), (.35, .33, .32), (1., 1., 1.)), 'MULTIPLY'); res = {}
    for k, x in (('color', c), ('rough', r)): e = n.new('ShaderNodeEmission'); setv(e.inputs[0], x if not isinstance(x, float) else (x, x, x)); res[k] = e.outputs[0]
    d = n.new('ShaderNodeBsdfDiffuse'); l.new(nr, d.inputs['Normal']); res['normal'] = d.outputs[0]; return m, res, n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeTexImage')
def glove(m, no, mix, rng, mul, bump):
    kn, palm, arm = m[0], m[1], m[2]; c = mix(rng(no(60, 8), .35, .65), (.040, .036, .030), (.075, .066, .053)); lea = mix(rng(no(90, 6), .35, .7), (.060, .038, .022), (.115, .075, .044)); c = mix(rng(palm, .15, .45), c, lea); c = mix(rng(kn, .35, .6), c, (.022, .021, .020)); c = mix(mul(rng(no(35, 8), .52, .75), .5), c, (.13, .105, .075))
    b = bump(no(160, 4), .5, .0009); b = bump(rng(kn, .30, .55), .8, .0016, b); b = bump(rng(palm, .20, .28), .5, .0008, b); b = bump(no(900, 1), .4, .0003, b); return c, rng(no(50), .3, .7, .62, .82), b
def sleeve(m, no, mix, rng, mul, bump):
    c = mix(rng(no(14, 7), .35, .65), (.055, .060, .035), (.100, .102, .062)); c = mix(rng(no(38, 5), .50, .56), c, (.040, .036, .022)); c = mix(rng(no(26, 4), .57, .62), c, (.125, .108, .068)); c = mix(mul(rng(no(20, 9), .5, .75), .4), c, (.07, .055, .035)); b = bump(no(34, 4), .8, .006); b = bump(no(75, 3), .5, .002, b); b = bump(no(1000, 1), .5, .0004, b); return c, .9, b
mt = {'glove': mk('g', glove), 'sleeve': mk('s', sleeve)}
for o in objs: o.data.materials.append(mt[o.name.split('_')[0]][0])
hands = {}; parts = {k: [o for o in objs if o['side'] == k] for k in 'RL'}
for side in 'RL':
    L = parts[side]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = 'Hand' + side; hands[side] = L[0]
bpy.ops.object.select_all(action='DESELECT')
for o in hands.values(): o.select_set(True); o.data.uv_layers.new(name='UVMap')
bpy.context.view_layer.objects.active = hands['R']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.002, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
if BAKE:
    S.render.engine = 'CYCLES'; S.world = bpy.data.worlds.new('w'); hands['L'].location.x = -1; bpy.context.view_layer.update(); R = {}
    for k, kind, spp in (('color', 'EMIT', 8), ('rough', 'EMIT', 2), ('normal', 'NORMAL', 8)):
        i = bpy.data.images.new(k, SIZE, SIZE, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; S.cycles.samples = spp
        for m, res, out, t in mt.values(): t.image = i; m.node_tree.nodes.active = t; m.node_tree.links.new(res[k], out.inputs[0])
        bpy.ops.object.bake(type=kind, margin=8, use_clear=True); a = np.zeros(SIZE * SIZE * 4, 'f'); i.pixels.foreach_get(a); R[k] = a.reshape(SIZE, SIZE, 4)
    hands['L'].location.x = 0; c = np.clip(R['color'][..., :3], 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); one = np.ones((SIZE, SIZE, 1), 'f')
    for n, a in (('arms_albedo', np.concatenate([c, one], -1)), ('arms_nr', np.concatenate([R['normal'][..., :2], R['rough'][..., :1], one], -1))): i = bpy.data.images.new(n, SIZE, SIZE); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(a.astype('f').ravel()); i.filepath_raw = os.path.join(TX, n + '.png'); i.file_format = 'PNG'; i.save()
am = bpy.data.materials.new('arms')
for o in hands.values(): o.data.materials.clear(); o.data.materials.append(am); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.color_attributes.remove(o.data.color_attributes['Mask']); print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
exp = lambda fn: bpy.ops.export_scene.gltf(filepath=os.path.join(MD, fn), export_format='GLB', use_selection=True, export_yup=True, export_image_format='NONE', export_morph=True, export_morph_normal=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'build', 'arms.blend')); exp('arms.glb')
