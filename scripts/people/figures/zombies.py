"""Three rigged, clothed, baked walkers from the CC0 MakeHuman/MPFB base mesh.
Used by build.py. python zombies.py <mpfb2 data dir> [a b c] [--size 2048] [--preview]   (data dir: see README.md)"""
import sys, os, math, json, gzip, random, re, time
import bpy, bmesh, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drape as dr
from mathutils import Vector as V, Matrix, Quaternion as Q, noise
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; WHICH = [a for a in sys.argv[2:] if a in 'abc'] or ['a', 'b', 'c']; SIZE = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 2048
MD = os.path.join(HERE, 'build', 'assets', 'models'); os.makedirs(MD, exist_ok=True); TX = os.path.join(HERE, 'build', 'assets', 'textures', 'zombie'); os.makedirs(TX, exist_ok=True); T0 = time.time()
def log(*a): print('[%.0fs]' % (time.time() - T0), *a, flush=True)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ------------------------------------------------ base mesh
co = []; uvs = []; faces = []; fuv = []; fg = []; g = ''
for l in open(D + '/3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': co.append([float(x) for x in p[1:4]])
    elif p[0] == 'vt': uvs.append([float(x) for x in p[1:3]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f': q = [k.split('/') for k in p[1:]]; faces.append([int(k[0]) - 1 for k in q]); fuv.append([int(k[1]) - 1 for k in q]); fg.append(g)
CO = np.array(co); UV = np.array(uvs); FG = np.array(fg); WJ = json.load(open(D + '/rigs/standard/weights.game_engine.json'))['weights']; RIG = json.load(open(D + '/rigs/standard/rig.game_engine.json')); VG = json.load(open(D + '/mesh_metadata/basemesh_vertex_groups.json'))
def target(v, name, w):
    if not w: return
    for l in gzip.open(D + '/targets/' + name + '.target.gz', 'rt'):
        p = l.split()
        if len(p) == 4 and p[0] != '#': v[int(p[0])] += w * np.array([float(x) for x in p[1:]])
NAME = {'pelvis': 'hips', 'spine_03': 'chest'}
SPEC = {
 'a': dict(macro=[('caucasian-male-young', .55), ('caucasian-male-old', .45), ('universal-male-young-averagemuscle-minweight', .5), ('universal-male-old-averagemuscle-averageweight', .5)], female=False, height=1.80, shirt=((.115, .10, .085), 'plain'), over=((.125, .028, .019), 'plaid'), trousers=(.038, .050, .072), sleeve=.42, osleeve=.80, hair=(.035, .024, .016), top='hair', shoes=(.045, .030, .020), skin=((.225, .215, .140), (.215, .150, .105))),
 'b': dict(macro=[('caucasian-female-young', .7), ('caucasian-female-old', .3), ('universal-female-young-averagemuscle-minweight', .7), ('universal-female-old-averagemuscle-minweight', .3)], female=True, height=1.70, shirt=((.115, .125, .085), 'plain'), over=None, trousers=(.045, .042, .040), sleeve=.86, osleeve=0, hair=(.075, .048, .026), top='long', shoes=(.10, .095, .085), skin=((.255, .245, .180), (.235, .175, .135))),
 'c': dict(macro=[('caucasian-male-old', .8), ('african-male-young', .2), ('universal-male-old-averagemuscle-averageweight', .55), ('universal-male-old-averagemuscle-maxweight', .45)], female=False, height=1.83, shirt=((.085, .080, .070), 'plain'), over=((.055, .070, .042), 'canvas'), trousers=(.085, .068, .045), sleeve=.80, osleeve=.88, hair=(.09, .085, .08), top='beanie', shoes=(.035, .030, .027), skin=((.205, .195, .140), (.185, .125, .090)))}
def build(key):
    sp = SPEC[key]; rnd = random.Random(ord(key)); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); S = bpy.context.scene
    v = CO.copy()
    for n, w in sp['macro']: target(v, 'macrodetails/' + n, w)
    ex = 'expression/units/caucasian/'
    for n, w in ((ex + 'mouth-open', {'a': .55, 'b': .34, 'c': .42}[key]), (ex + 'mouth-depression', .5), (ex + 'eyebrows-left-inner-up', .3), (ex + 'eye-left-closure', {'a': .30, 'b': .22, 'c': .46}[key]), (ex + 'eye-right-closure', {'a': .16, 'b': .30, 'c': .22}[key]), (ex + 'eyebrows-right-down', .5), ('cheek/l-cheek-volume-decr', .9), ('cheek/r-cheek-volume-decr', .9), ('cheek/l-cheek-inner-decr', .7), ('cheek/r-cheek-inner-decr', .7), ('cheek/l-cheek-bones-incr', .5), ('cheek/r-cheek-bones-incr', .5), ('eyes/l-eye-bag-incr', .8), ('eyes/r-eye-bag-incr', .8)): target(v, n, w)
    body = np.arange(13380); s = sp['height'] / (v[body, 1].max() - v[body, 1].min()) ; z0 = v[body, 1].min(); s *= .99
    P = np.stack([-v[:, 0] * s, v[:, 2] * s, (v[:, 1] - z0) * s + .014], -1)      # Blender axes, facing +Y, left = -X
    def jc(cube): return P[[i for a, b in VG[cube] for i in range(a, b + 1)] if isinstance(VG[cube][0], list) else VG[cube]].mean(0)
    # ------------------------------------------------ armature
    ad = bpy.data.armatures.new('Skeleton'); ao = bpy.data.objects.new('Skeleton', ad); S.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT'); J = {}
    def pt(d): return V(jc(d['cube_name'])) if d['strategy'] == 'CUBE' else V((0, 0, 0))
    skip = lambda n: n[:4] in ('ring', 'pink') and n.split('_')[1] in ('03',) or n == 'Root'
    for n, b in RIG['bones'].items() if 'bones' in RIG else RIG.items():
        if n == 'Root': continue
        e = ad.edit_bones.new(NAME.get(n, n)); e.head = pt(b['head']); e.tail = pt(b['tail']); e.roll = 0; J[NAME.get(n, n)] = (e.head.copy(), e.tail.copy())
    for n, b in (RIG['bones'] if 'bones' in RIG else RIG).items():
        if n != 'Root' and b['parent'] != 'Root': ad.edit_bones[NAME.get(n, n)].parent = ad.edit_bones[NAME.get(b['parent'], b['parent'])]
    bpy.ops.object.mode_set(mode='OBJECT')
    bones = [b.name for b in ad.bones]; bi = {n: i for i, n in enumerate(bones)}; W = np.zeros((len(P), len(bones)), 'f')
    for n, L in WJ.items():
        if not L: continue
        if n == 'Root': n = 'pelvis'
        a = np.array(L, float); np.add.at(W, (a[:, 0].astype(int), bi[NAME.get(n, n)]), a[:, 1])
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6); fam = lambda *k: W[:, [i for n, i in bi.items() if any(n.startswith(x) for x in k)]].sum(1)
    # ------------------------------------------------ regions along the limbs
    def along(a, b): a, b = np.array(a), np.array(b); return ((P - a) @ (b - a)) / ((b - a) @ (b - a))
    arm = np.zeros(len(P))        # 0 shoulder .. .5 elbow .. 1 wrist
    for sd in 'lr':
        ua, la = J['upperarm_' + sd], J['lowerarm_' + sd]; m = fam('upperarm_' + sd, 'lowerarm_' + sd, 'hand_' + sd, *[f + '_0%d_%s' % (i, sd) for f in ('index', 'middle', 'ring', 'pinky', 'thumb') for i in (1, 2, 3)]) > .5
        t = np.where(fam('lowerarm_' + sd, 'hand_' + sd, 'index', 'middle', 'ring', 'pinky', 'thumb') > .5, .5 + .5 * along(*la), .5 * np.clip(along(*ua), 0, 1)); arm = np.where(m, np.clip(t, 0, 1.4), arm)
    isarm = fam('upperarm', 'lowerarm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb') > .5; z = P[:, 2]; hipz = J['thigh_l'][0].z; kneez = J['calf_l'][0].z; ankz = J['foot_l'][0].z; neckz = J['neck_01'][0].z; headz = J['head'][0].z; chy = J['chest'][0].y
    ismale = not sp['female']; nrm = np.zeros_like(P)
    for f in faces:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        for k in f: nrm[k] += n
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    fc = np.array([P[f].mean(0) for f in faces]); farm = np.array([isarm[f].mean() for f in faces]); fat = np.array([arm[f].mean() for f in faces]); fz = fc[:, 2]
    nz3 = lambda p, k, sd=0: noise.noise(V(p) * k + V((sd, sd * 1.7, 0)))
    parts = []      # name, faces, function(position, normal, index) -> new position, tear function
    tights = FG == 'helper-tights'; fnz = np.array([np.mean([nrm[k][2] for k in f]) for f in faces]); tunic = ~((farm <= .5) & (fz < hipz + .03) & (fnz < -.45))       # not the piece between the legs
    hem = hipz - .06 if ismale else hipz - .015; waist = hipz + .10
    # tights cover the body closely; loosen them, add hanging folds, open hems
    def cloth(off, loose, seed, hemz=None, cuff=None, up=False):
        def fn(i):
            p = P[i]; n = nrm[i]; a = arm[i] if isarm[i] else 0; k = off
            fold = nz3((p[0] * 1.0, p[1] * 1.0, p[2] * .55), 9, seed) * .6 + nz3((p[0], p[1], p[2] * .8), 19, seed) * .4
            if not isarm[i]:
                if hemz is not None: k += loose * float(ss(hemz + .30, hemz, p[2])); side = np.array([p[0], p[1] - chy * .5, 0]); side /= max(np.linalg.norm(side), 1e-3); n = n * .6 + side * .4
                if cuff is not None: k += loose * float(ss(kneez + .12, cuff, p[2])) * 1.0 + .008 * float(ss(.13, 0, abs(p[2] - kneez)))
            else: k += loose * .30 * float(ss(.05, .35, a)) + loose * .30 * float(ss(.55, .95, a))
            amp = (.010 + loose * .22) * (1 if not isarm[i] else .8); q = p + n * (k + amp * fold)
            if isarm[i]: q = q + np.array([0, 0, -loose * .35 * float(ss(.1, .4, a))])
            return q
        return fn
    shirt_f = tights & ((farm > .5) & (fat < sp['sleeve']) | (farm <= .5) & (fz > hem)) & (fz < neckz + .015) & tunic
    trous_f = tights & (farm <= .5) & (fz < waist) & (fz > ankz - .012)
    parts.append(('shirt', np.where(shirt_f)[0], cloth(.010, .020 if ismale else .028, 1, hemz=hem), lambda p, a, ia: max(float(ss(hem + .075, hem, p[2])) * (not ia), float(ss(sp['sleeve'] - .10, sp['sleeve'], a)) * ia, float(ss(neckz - .03, neckz + .02, p[2])) * .55 * (not ia))))
    parts.append(('trousers', np.where(trous_f)[0], cloth(.0065, .021 if ismale else .010, 2, cuff=ankz), lambda p, a, ia: max(float(ss(ankz + .11, ankz - .02, p[2])), .92 * float(ss(.075, .02, np.linalg.norm(np.array(p) - np.array(J['calf_l' if key != 'c' else 'calf_r'][0]) - (0, .06, .01)))))))
    if sp['over']:
        gap = .055 if key == 'a' else .035; ov = tights & ((farm > .5) & (fat < sp['osleeve']) | (farm <= .5) & (fz > hem - .035)) & (fz < neckz + .012) & tunic & ~((np.abs(fc[:, 0]) < gap + .035 * ss(neckz - .25, neckz, fz) + .03 * ss(hem + .2, hem, fz)) & (fc[:, 1] > chy + .02) & (farm <= .5))
        parts.append(('over', np.where(ov)[0], cloth(.024 if key == 'a' else .028, .026, 5, hemz=hem - .035), lambda p, a, ia: max(float(ss(hem + .05, hem - .04, p[2])) * (not ia), float(ss(sp['osleeve'] - .12, sp['osleeve'], a)) * ia, .9 * float(ss(.06, .015, np.linalg.norm(np.array(p) - np.array(J['lowerarm_r'][0]) + (0, .05, 0)))) * ia)))
    foot = fam('foot', 'ball') > .4; isb = FG == 'body'; ff = np.array([foot[f].all() or P[f][:, 2].max() < ankz + .055 for f in faces]); barefoot = key == 'b'
    shoe_f = isb & ff & ((fc[:, 0] < 0) if barefoot else True)
    parts.append(('shoes', np.where(shoe_f)[0], None, lambda p, a, ia: 0.))
    ec = [P[list(range(VG[k][0][0], VG[k][0][1] + 1))].mean(0) for k in ('helper-l-eye', 'helper-r-eye')]; em = (ec[0] + ec[1]) / 2; htop = P[body, 2].max(); hc = np.array([0, em[1] - .085, em[2] + .035])
    line = lambda c: em[2] + .052 - .085 * ss(em[1] - .055, em[1] - .125, c[:, 1]) - .022 * ss(em[1] - .12, em[1] - .16, c[:, 1])
    scalp = isb & (fz > line(fc)) & (np.array([W[f][:, bi['head']].mean() for f in faces]) > .6)
    if sp['top'] == 'beanie': scalp = isb & (fz > em[2] + .035 - .012 * ss(em[1] - .03, em[1] - .16, fc[:, 1])) & (np.array([W[f][:, bi['head']].mean() for f in faces]) > .6)
    ears = np.array([abs(c[0]) > .068 and c[2] < em[2] + .05 for c in fc]); scalp &= ~(ears & (np.abs(fc[:, 0]) > .073))
    hz = float(line(np.array([[0, em[1], 0]]))[0])
    parts.append(('cap', np.where(scalp)[0], (lambda i: P[i] + nrm[i] * ((.005 + .008 * float(ss(em[2] + .035, em[2] + .07, P[i][2])) if sp['top'] == 'beanie' else .0015 + .0045 * float(ss(-.002, .045, P[i][2] - float(line(P[i][None])[0])))) + (.004 if sp['top'] == 'beanie' else .004 * float(ss(.01, .05, P[i][2] - float(line(P[i][None])[0])))) * nz3(P[i], 26, 9)) + np.array([0, -.012, .018]) * float(ss(em[2] + .08, htop, P[i][2])) * (sp['top'] == 'beanie')), lambda p, a, ia: 0. if sp['top'] == 'beanie' else float(ss(.050, 0, p[2] - float(line(np.array([p]))[0])))))
    if 0: parts.append(('hair', np.where((FG == 'helper-hair') & ~((fc[:, 1] > em[1] - .052 + .02 * np.sin(fc[:, 0] * 90)) & (fz < em[2] + .075)))[0], lambda i: P[i] * np.array([.93, 1, 1]) + np.array([0, (em[1] - .08 - P[i][1]) * .08, 0]), lambda p, a, ia: float(ss(em[2] - .02, em[2] - .22, p[2]))))
    # ------------------------------------------------ assemble one mesh; hide the skin that is always covered
    cover = np.zeros(len(faces), bool); near_t = lambda c, a, ia: max([t(c, a, ia) for n, F, f, t in parts if n in ('shirt', 'trousers')])
    for i in np.where(isb)[0]:
        c = fc[i]; ia = farm[i] > .5
        if ia: cover[i] = fat[i] < max(sp['sleeve'], sp['osleeve']) - .16 and not (sp['osleeve'] and abs(fat[i] - .5) < .16)
        else: cover[i] = ankz + .15 < c[2] < neckz - .15 and np.linalg.norm(c - np.array(J['calf_l' if key != 'c' else 'calf_r'][0]) - (0, .0, .01)) > .15
    if sp['top'] == 'beanie': cover |= scalp & (fz > em[2] + .06)
    cover |= shoe_f
    order = [('skin', np.where(isb & ~cover)[0], lambda i: P[i] - nrm[i] * (.004 if (isarm[i] and .05 < arm[i] < max(sp['sleeve'], sp['osleeve'])) or (not isarm[i] and ankz < P[i][2] < neckz - .05) else 0), lambda p, a, ia: 0.), ('eye', np.where((FG == 'helper-l-eye') | (FG == 'helper-r-eye'))[0], lambda i: P[i], lambda p, a, ia: 0.), ('teeth', np.where((FG == 'helper-upper-teeth') | (FG == 'helper-lower-teeth') | (FG == 'helper-tongue'))[0], lambda i: P[i], lambda p, a, ia: 0.)] + parts
    objs = []
    for name, F, fn, tear in order:
        ids = sorted({k for f in F for k in faces[f]}); mp = {k: j for j, k in enumerate(ids)}; me = bpy.data.meshes.new(name); X = [P[i] if fn is None else fn(i) for i in ids]
        me.from_pydata([tuple(x) for x in X], [], [[mp[k] for k in faces[f]] for f in F]); me.validate()
        u = me.uv_layers.new(name='MH'); u.data.foreach_set('uv', np.array([UV[k] for f in F for k in fuv[f]], 'f').ravel()); me.uv_layers.new(name='UVMap'); me.uv_layers['UVMap'].data.foreach_set('uv', np.array([UV[k] for f in F for k in fuv[f]], 'f').ravel())
        a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); dat = []
        for i in ids:
            p = P[i]; de = min(np.linalg.norm((p - ec[0]) * (1, 1, 1.15)), np.linalg.norm((p - ec[1]) * (1, 1, 1.15))); sock = float(ss(.044, .013, de)) if name == 'skin' else 0; hand = float(ss(.9, 1.2, arm[i])) if isarm[i] else 0; dirt = max(hand, float(ss(.55, .02, p[2])), .0); dat += [tear(p, arm[i], bool(isarm[i])), dirt, sock, 1]
        a.data.foreach_set('color', dat); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); objs.append(o); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        for j, n in enumerate(bones):
            w = W[ids, j]; nzr = np.where(w > .004)[0]
            if len(nzr):
                vg = o.vertex_groups.new(name=n)
                for k in nzr: vg.add([int(k)], float(w[k]), 'REPLACE')
        o['part'] = name
        def mod(kind, **k):
            m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
        if name == 'shoes':
            # boots: foot + hulls round the toes and the heel, fused with a voxel remesh, then flattened to a sole
            src = [V(p) for p in (P[i] for i in ids)]; sw = W[ids].copy(); pieces = []
            for sg in ((-1,) if barefoot else (-1, 1)):
                pts = [p for p in src if p.x * sg > 0]; ymax = max(p.y for p in pts); ymin = min(p.y for p in pts)
                for sel in ([p for p in pts if p.y > ymax - .125], [p for p in pts if p.y < ymin + .085 and p.z < .10], [p for p in pts if p.z < .055], [p for p in pts if p.z > .06], [p for p in pts if p.y < ymin + .19 and p.z < .125]):
                    c = sum(sel, V()) / len(sel); bm = bmesh.new()
                    for p in sel: d = (p - c); d.z *= .6; bm.verts.new(p + d.normalized() * .010)
                    bmesh.ops.convex_hull(bm, input=bm.verts); t_ = bpy.data.meshes.new('t'); bm.to_mesh(t_); bm.free(); pieces.append(t_)
            bm = bmesh.new(); [bm.from_mesh(t_) for t_ in pieces]; me.clear_geometry(); bm.to_mesh(me); bm.free()
            mod('REMESH', mode='VOXEL', voxel_size=.007); mod('SMOOTH', factor=.6, iterations=7)
            for x in me.vertices: x.co.z = 0.0 if x.co.z < .018 else x.co.z
            mod('DECIMATE', ratio=min(1, (560 if not barefoot else 280) * 2 / max(sum(len(p.vertices) - 2 for p in me.polygons), 1))); arr = np.array([p[:] for p in src]); o.vertex_groups.clear(); VGs = {}
            for x in me.vertices:
                k = np.argsort(((arr - np.array(x.co)) ** 2).sum(1))[:6]; w_ = sw[k].mean(0)
                for j in np.where(w_ > .02)[0]: VGs.setdefault(j, o.vertex_groups.get(bones[j]) or o.vertex_groups.new(name=bones[j])).add([x.index], float(w_[j]), 'REPLACE')
            for nm in ('MH', 'UVMap'):
                if nm not in me.uv_layers: me.uv_layers.new(name=nm)
            if 'Mask' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Mask'])
            a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [0, .5, 0, 1] * len(me.vertices)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if name == 'skin': mod('DECIMATE', ratio=.31)
        if name == 'cap': mod('DECIMATE', ratio=.8)
        if name == 'teeth': mod('DECIMATE', ratio=.4)
        if name == 'eye': mod('DECIMATE', ratio=.6)
        if name in ('shirt', 'over', 'trousers'):
            bm = bmesh.new(); bm.from_mesh(me); ring_ = {x: [e.other_vert(x) for e in x.link_edges if e.is_boundary] for x in bm.verts if x.is_boundary}
            for _ in range(5):
                new = {x: x.co * .4 + (nb[0].co + nb[1].co) * .3 for x, nb in ring_.items() if len(nb) == 2}
                for x, c in new.items(): x.co = c
            bm.to_mesh(me); bm.free()
            if name != 'trousers':
                q = dr.points(me); t_ = np.array([not isarm[i] for i in ids]); q[t_] = dr.hull(q[t_], q[t_][:, 2], np.array([0., chy - .01]), hipz + .06, hipz + .20); me.vertices.foreach_set('co', q.astype('f').ravel()); me.update()
            o['ids'] = ids; continue
        if name == 'hair': mod('TRIANGULATE')
        me.calc_loop_triangles(); o['tris'] = len(me.loop_triangles)
    # ------------------------------------------------ the clothes fall over the body
    skin_ = dr.solid('_body', P, [f for f, b in zip(faces, isb) if b]); by = {o.name: o for o in objs}; sh = by['shoes'].copy(); sh.data = sh.data.copy(); S.collection.objects.link(sh); sh.modifiers.new('c', 'COLLISION'); sh.collision.thickness_outer = .004; under = [skin_, sh]; FINE = {}
    for name, top, kw in (('trousers', lambda p, a, ia: float(ss(waist - .035, waist - .005, p[2])), dict(extra=.07 if ismale else .035, gravity=.8)), ('shirt', lambda p, a, ia: float(ss(neckz - .035, neckz, p[2])) * (not ia), dict(extra=.05)), ('over', lambda p, a, ia: float(ss(neckz - .03, neckz, p[2])) * (not ia), dict(extra=.07, stiff=1.6))):
        if name not in by: continue
        o = by[name]; ids = list(o['ids']); FINE[name] = dr.drape(o, [top(P[i], arm[i], bool(isarm[i])) for i in ids], under, body=dr.tree(*under), gap=.0045 if name != 'over' else .006, **kw); sh = FINE[name].copy(); sh.data = sh.data.copy(); S.collection.objects.link(sh); sh.modifiers.new('c', 'COLLISION'); sh.collision.thickness_outer = .004; sh.collision.cloth_friction = 12; under = under + [sh]
    for x in under: bpy.data.objects.remove(x)
    for name in FINE: o = by[name]; bpy.context.view_layer.objects.active = o; m = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); o.data.calc_loop_triangles(); o['tris'] = len(o.data.loop_triangles); del o['ids']; del FINE[name]['ids']
    # ------------------------------------------------ collar, pockets, woollen brim, strands of hair
    def raw(name, vs, fs, pool, tear=None, dirt=0., uv=None):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in vs], [], fs)
        for nm in ('MH', 'UVMap'): me.uv_layers.new(name=nm); uv and me.uv_layers[nm].data.foreach_set('uv', np.array(uv, 'f').ravel())
        a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [x for i in range(len(vs)) for x in (tear[i] if tear else 0., dirt, 0., 1.)]); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); objs.append(o); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); arr = P[pool]; rows = []
        for i, p in enumerate(vs):
            k = np.argsort(((arr - np.array(p)) ** 2).sum(1))[:5]; w = W[pool[k]].mean(0); w[w < .03] = 0; w /= w.sum()
            for j in np.where(w > 0)[0]: (o.vertex_groups.get(bones[j]) or o.vertex_groups.new(name=bones[j])).add([i], float(w[j]), 'REPLACE')
        me.calc_loop_triangles(); o['tris'] = len(me.loop_triangles); return o
    trunk = np.where(~isarm[:13380])[0]; upper = trunk[P[trunk, 2] > hipz + .1]; headpool = np.where(W[:13380, bi['head']] > .5)[0]
    if sp['over']:
        c = dr.collar(by['over'], lambda p: p.z > neckz - .045); c and raw('collar', *c, upper); t_ = dr.tree(FINE['over'])
        
        for x in ((-.14, -.065),) if key == 'a' else ((-.145, -.065), (.065, .145)):
            for d_ in (0, .015, .03, .045):      # where the jacket hangs open, a bit further to the side
                c = dr.patch(t_, *(k + math.copysign(d_, k) for k in x), neckz - .24, neckz - .13, 1, round_=.008)
                if c and min(p.y for p in c[0]) > chy + .02: raw('pocket', *c, upper); break
    t_ = dr.tree(FINE['trousers'])
    for x in ((-.125, -.03), (.03, .125)): c = dr.patch(t_, *x, hipz - .10, hipz + .02, -1, round_=.012); c and raw('pocket2', *c, trunk)
    if sp['over']:      # under the jacket only the front of the shirt is ever seen
        bm = bmesh.new(); bm.from_mesh(by['shirt'].data); gone = [f for f in bm.faces if (c_ := f.calc_center_median()) and (abs(c_.x) > .20 or c_.y < chy - .02) and c_.z > hem + .12]; bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(by['shirt'].data); bm.free(); by['shirt'].data.calc_loop_triangles(); by['shirt']['tris'] = len(by['shirt'].data.loop_triangles)
    hb = dr.BVHTree.FromPolygons([V(p) for p in P[:13380]], [f for f, b in zip(faces, isb) if b]); cap_ = by['cap']; cb = dr.tree(cap_)
    if sp['top'] == 'beanie':
        n = 30; vs = []; fs = []; prof = ((-.004, .003), (-.006, .010), (.006, .0155), (.026, .0155), (.040, .012), (.042, .004))
        for dz, o_ in prof:
            for i in range(n):
                a = 2 * math.pi * i / n; d = V((math.sin(a), math.cos(a), 0)); z_ = em[2] + .040 - .016 * (1 - math.cos(a)) + dz; c = V((0, hc[1], z_)); h = hb.ray_cast(c + d * .3, -d, .3); vs.append(c + d * ((.3 - h[3] if h[0] else .09) + .006 + o_ + .0015 * math.sin(a * 5)))
        fs = [[j * n + (i + 1) % n, j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n] for j in range(len(prof) - 1) for i in range(n)]; raw('brim', vs, fs, headpool)
    else:
        long_ = sp['top'] == 'long'; pl = [p for p in cap_.data.polygons]; ww = [p.area * (1 + (3 if not long_ else 1.2) * float(ss(.05, .0, p.center.z - float(line(np.array([p.center]))[0])))) for p in pl]; ch = rnd.choices(pl, ww, k=150 if long_ else 130); rt = [p.center + V([rnd.uniform(-.006, .006) for _ in range(3)]) for p in ch]; no_ = [p.normal.copy() for p in ch]
        ln = [rnd.uniform(.17, .30) if long_ else rnd.uniform(.022, .045) for _ in ch]; part = lambda p, n: ((lambda d: d - n * (d.dot(n) - (.10 if long_ else .30)))(V((math.copysign(1.5 if p.y > em[1] - .09 else .55, p.x + .012), -.10 if p.y > em[1] - .09 else -.25, -1.)) if long_ else V((.25, .55 if p.y > em[1] - .06 else -.3, -.55))))
        vs, fs, uv_, al_ = dr.cards(rt, no_, ln, cb if not long_ else dr.tree(cap_, FINE['shirt']), part, rnd, .026 if long_ else .013, 5 if long_ else 2, 1.6 if long_ else .25); raw('strands', vs, fs, headpool if not long_ else np.concatenate([headpool, np.where(W[:13380, bi['neck_01']] > .5)[0]]), al_, uv=uv_)
    print(key, {o.name: o['tris'] for o in objs}, 'TOTAL', sum(o['tris'] for o in objs), flush=True)
    # ------------------------------------------------ materials (Cycles, baked afterwards)
    def img(n): i = bpy.data.images.load(D + '/textures/' + n); i.colorspace_settings.name = 'Non-Color'; return i
    class N:
        def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links; s.n.clear(); s.tc = s.n.new('ShaderNodeTexCoord'); a = s.n.new('ShaderNodeVertexColor'); a.layer_name = 'Mask'; sp_ = s.n.new('ShaderNodeSeparateColor'); s.l.new(a.outputs[0], sp_.inputs[0]); s.tear, s.dirt, s.sock = sp_.outputs[:3]
        def noise(s, sc, det=5, dist=0, st=(1, 1, 1), rough=.55): m = s.n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = st; s.l.new(s.tc.outputs['Object'], m.inputs[0]); t = s.n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; t.inputs['Distortion'].default_value = dist; t.inputs['Roughness'].default_value = rough; s.l.new(m.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
        def rng(s, x, a, b, c=0, d=1): r = s.n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP' if a < b else 'LINEAR'; s.set(r.inputs['Value'], x); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; r.inputs['To Min'].default_value = c; r.inputs['To Max'].default_value = d; return r.outputs[0]
        def set(s, sock, x):
            if isinstance(x, (int, float)): sock.default_value = x
            elif isinstance(x, tuple): sock.default_value = (*x, 1)
            else: s.l.new(x, sock)
        def math(s, op, a, b=0): m = s.n.new('ShaderNodeMath'); m.operation = op; m.use_clamp = False; s.set(m.inputs[0], a); s.set(m.inputs[1], b); return m.outputs[0]
        def mix(s, f, a, b, mode='MIX'): m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode; s.set(m.inputs[0], f); s.set(m.inputs[6], a); s.set(m.inputs[7], b); return m.outputs[2]
        def mask(s, f): t = s.n.new('ShaderNodeTexImage'); t.image = img(f); u = s.n.new('ShaderNodeUVMap'); u.uv_map = 'MH'; s.l.new(u.outputs[0], t.inputs[0]); b = s.n.new('ShaderNodeRGBToBW'); s.l.new(t.outputs[0], b.inputs[0]); return b.outputs[0]
        def ao(s, d, own=False): a = s.n.new('ShaderNodeAmbientOcclusion'); a.only_local = own; a.inputs['Distance'].default_value = d; a.samples = 8; return a.outputs['AO']
        def bump(s, h, st, d, prev=None): b = s.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = d; s.l.new(h, b.inputs['Height']); prev and s.l.new(prev, b.inputs['Normal']); return b.outputs[0]
        def done(s, col, rough, alpha=1., nrm=None):
            s.r = {}; 
            for k, x in (('color', col), ('rough', rough), ('alpha', alpha)): e = s.n.new('ShaderNodeEmission'); s.set(e.inputs[0], x if not isinstance(x, (int, float)) else (x, x, x)); s.r[k] = e.outputs[0]
            d = s.n.new('ShaderNodeBsdfDiffuse'); nrm and s.l.new(nrm, d.inputs['Normal']); s.r['nrm'] = d.outputs[0]; s.o = s.n.new('ShaderNodeOutputMaterial'); s.t = s.n.new('ShaderNodeTexImage'); return s
    mts = {}; DRY = (.040, .0065, .005); mouth = (0, float(P[headpool, 1].max() - .022), float(em[2] - .070)); bite = {'a': P[np.argmin(((P[:13380] - (J['neck_01'][0].x + .055, J['neck_01'][0].y + .02, neckz + .035)) ** 2).sum(1))], 'b': P[np.argmin(((P[:13380] - (-.05, J['neck_01'][0].y + .03, neckz + .03)) ** 2).sum(1))], 'c': P[np.argmin(((P[:13380] - (.060, em[1] + .005, em[2] - .045)) ** 2).sum(1))]}[key]
    def spot(m, at, r0, r1, st=(1, 1, 1)):
        x = m.n.new('ShaderNodeVectorMath'); x.operation = 'SUBTRACT'; m.l.new(m.tc.outputs['Object'], x.inputs[0]); x.inputs[1].default_value = tuple(at); y = m.n.new('ShaderNodeVectorMath'); y.operation = 'MULTIPLY'; m.l.new(x.outputs[0], y.inputs[0]); y.inputs[1].default_value = st; z_ = m.n.new('ShaderNodeVectorMath'); z_.operation = 'LENGTH'; m.l.new(y.outputs[0], z_.inputs[0]); return m.rng(z_.outputs['Value'], r1, r0)
    m = N('skin'); c = m.mix(m.rng(m.noise(9, 6), .35, .65), sp['skin'][0], sp['skin'][1]); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(17, 8, .6), .50, .68), .72), c, (.085, .042, .038)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(12, 7, 1.2), .54, .70), .6), c, (.105, .118, .058))
    vn = m.n.new('ShaderNodeTexVoronoi'); vn.feature = 'DISTANCE_TO_EDGE'; vn.inputs['Scale'].default_value = 26; ds = m.n.new('ShaderNodeVectorMath'); ds.operation = 'ADD'; m.l.new(m.tc.outputs['Object'], ds.inputs[0]); nt = m.n.new('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value = 20; sc_ = m.n.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs[3].default_value = .05; m.l.new(nt.outputs['Color'], sc_.inputs[0]); m.l.new(sc_.outputs[0], ds.inputs[1]); m.l.new(ds.outputs[0], vn.inputs['Vector'])
    c = m.mix(m.math('MULTIPLY', m.rng(vn.outputs['Distance'], .045, .0), m.math('MULTIPLY', m.rng(m.noise(6), .45, .58), .62)), c, (.055, .058, .072)); lips = m.mask('mpfb_lips.jpg'); lid = m.mask('mpfb_eyelids.jpg'); nail = m.mask('mpfb_fingernails.jpg')
    c = m.mix(m.math('MULTIPLY', m.sock, .93), c, (.034, .017, .017)); c = m.mix(m.math('MULTIPLY', lips, .85), c, (.052, .022, .022)); c = m.mix(m.math('MULTIPLY', nail, .7), c, (.09, .075, .05)); c = m.mix(m.math('MULTIPLY', m.mask('mpfb_inside-mouth.jpg'), .9), c, (.045, .014, .013))
    c = m.mix(m.math('MULTIPLY', m.rng(m.math('ADD', m.noise(14, 9), m.math('MULTIPLY', m.dirt, .34)), .56, .80), .72), c, (.050, .036, .024)); c = m.mix(1., c, m.mix(m.rng(m.ao(.035), .25, .95), (.34, .27, .25), (1., 1., 1.)), 'MULTIPLY')
    runs = m.math('MULTIPLY', spot(m, mouth, .016, .075, (1.15, .7, .62)), m.rng(m.noise(40, 6, .3, (1, 1, .22)), .36, .52)); c = m.mix(m.math('MULTIPLY', runs, .9), c, DRY); smear = m.math('MULTIPLY', m.rng(m.dirt, .55, .95), m.rng(m.noise(16, 7, .6), .50, .60)); c = m.mix(m.math('MULTIPLY', smear, .55), c, DRY)
    wd = m.math('ADD', spot(m, bite, .004, .040), m.math('MULTIPLY', m.math('SUBTRACT', m.noise(70, 5), .5), .9)); wound = m.rng(wd, .48, .62); c = m.mix(m.rng(wd, .22, .50), c, (.085, .016, .014)); c = m.mix(wound, c, m.mix(m.rng(m.noise(150, 4), .4, .6), (.022, .004, .004), (.12, .020, .016)))
    b = m.bump(wound, .9, -.006); b = m.bump(m.noise(45, 6, .8, (1, 1, 1.6)), .55, .0035, b); b = m.bump(m.noise(130, 4, .5), .35, .0014, b); b = m.bump(m.noise(420, 2), .35, .0009, b); mts['skin'] = m.done(c, m.mix(m.math('MAXIMUM', wound, runs), m.rng(m.noise(24), .35, .65, .46, .68), (.30, .30, .30)), 1., b)
    m = N('eye'); gm = m.n.new('ShaderNodeNewGeometry'); 
    def dist(cn): x = m.n.new('ShaderNodeVectorMath'); x.operation = 'DISTANCE'; m.l.new(m.tc.outputs['Object'], x.inputs[0]); x.inputs[1].default_value = tuple(cn); return x.outputs['Value']
    er = np.linalg.norm(P[list(range(VG['helper-l-eye'][0][0], VG['helper-l-eye'][0][1] + 1))] - ec[0], axis=1).max(); dd = m.math('MINIMUM', dist(ec[0] + (0, er, -.0005)), dist(ec[1] + (0, er, -.0005))); c = m.mix(m.rng(m.noise(160, 6, 2), .5, .68), (.50, .46, .38), (.34, .20, .15)); c = m.mix(m.rng(dd, .0072, .0060), c, (.30, .33, .30)); c = m.mix(m.rng(dd, .0030, .0022), c, (.10, .11, .11)); mts['eye'] = m.done(c, .16)
    m = N('teeth'); c = m.mix(m.rng(m.noise(90), .4, .65), (.26, .20, .11), (.09, .055, .03)); c = m.mix(m.rng(m.ao(.02), .1, .7), (.03, .012, .01), c); mts['teeth'] = m.done(c, .35)
    def tex(name, col, kind, seed, tear=True):
        m = N(name); w = m.noise(1.0, 1); sep = m.n.new('ShaderNodeSeparateXYZ'); m.l.new(m.tc.outputs['Object'], sep.inputs[0]); c = col
        if kind == 'plaid':
            def stripe(ax, per, wd, ph=0): return m.rng(m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('DIVIDE', sep.outputs[ax], per), 5.3 + ph)), .5)), wd + .02, wd)
            sum_ = m.math('ADD', sep.outputs[0], sep.outputs[1]); stx = m.rng(m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('ADD', m.math('DIVIDE', sum_, .085), 7)), .5)), .17, .15); c = m.mix(m.math('MULTIPLY', stx, .62), c, (.022, .020, .022)); c = m.mix(m.math('MULTIPLY', stripe(2, .085, .15), .62), c, (.022, .020, .022)); c = m.mix(m.math('MULTIPLY', stripe(2, .085, .012, .5), .5), c, (.34, .27, .17))
        c = m.mix(m.rng(m.noise(5, 8), .34, .66), m.mix(1., c, (.55, .55, .55), 'MULTIPLY'), m.mix(1., c, (1.5, 1.45, 1.35), 'MULTIPLY')); fade = m.rng(m.noise(26, 9), .55, .75); c = m.mix(m.math('MULTIPLY', fade, .45), c, tuple(min(1, k * 1.9 + .03) for k in col))
        gr = m.rng(m.math('ADD', m.noise(7, 10, .5), m.math('ADD', m.math('MULTIPLY', m.dirt, .30), m.math('MULTIPLY', m.tear, .22))), .52, .82); c = m.mix(m.math('MULTIPLY', gr, .85), c, (.052, .038, .025)); st = m.rng(m.noise(10, 5, 1.5), .63, .68); c = m.mix(m.math('MULTIPLY', st, .55), c, (.03, .023, .018))
        c = m.mix(m.math('MULTIPLY', m.math('MULTIPLY', spot(m, (.01, mouth[1] - .02, neckz - .13), .05, .24, (1.3, .6, .8)), m.rng(m.noise(13, 8, .8, (1, 1, .5)), .47, .58)), .85), c, tuple(k * 1.3 for k in DRY)) if name in ('shirt', 'over', 'collar') else c
        f1 = m.noise(9, 2, .5, (1, 1, .55)); f2 = m.noise(30, 5, .4, (.8, .8, 1.5)); crease = m.math('ABSOLUTE', m.math('SUBTRACT', f1, .5)); c = m.mix(m.rng(crease, .05, .0), c, m.mix(1., c, (.90, .90, .90), 'MULTIPLY')); c = m.mix(1., c, m.mix(m.rng(m.ao(.06, True), .15, .9), (.42, .40, .40), (1., 1., 1.)), 'MULTIPLY')
        b = m.bump(m.rng(crease, .0, .20), .15, .006); b = m.bump(f2, .30, .004, b); b = m.bump(m.noise(520, 1), .35, .0010, b)
        a = 1.
        if tear: a = m.math('GREATER_THAN', m.math('ADD', m.noise(24, 5, .5, (1.4, 1.4, .55)), .0), m.rng(m.tear, .25, 1.05, .10, .66))
        mts[name] = m.done(c, m.rng(m.noise(8), .3, .7, .82, .95), a, b)
    tex('shirt', sp['shirt'][0], sp['shirt'][1], 1); tex('trousers', sp['trousers'], 'plain', 2); sp['over'] and (tex('over', sp['over'][0], sp['over'][1], 3), tex('collar', sp['over'][0], sp['over'][1], 3, False), tex('pocket', tuple(k * .9 for k in sp['over'][0]), sp['over'][1], 3, False)); tex('pocket2', tuple(k * .85 for k in sp['trousers']), 'plain', 2, False)
    m = N('shoes'); so = m.n.new('ShaderNodeSeparateXYZ'); m.l.new(m.tc.outputs['Object'], so.inputs[0]); c = m.mix(m.rng(m.noise(18, 8), .4, .68), sp['shoes'], tuple(k * 2.2 for k in sp['shoes'])); c = m.mix(m.rng(so.outputs[2], .024, .019), c, (.016, .015, .014)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(11, 8), .45, .7), .8), c, (.075, .056, .036)); lx = m.math('ABSOLUTE', m.math('SUBTRACT', m.math('ABSOLUTE', so.outputs[0]), float(abs(J['foot_l'][0].x) + .008))); lace = m.math('MULTIPLY', m.math('MULTIPLY', m.rng(m.math('ABSOLUTE', m.math('SUBTRACT', m.math('FRACT', m.math('DIVIDE', so.outputs[2], .016)), .5)), .22, .12), m.rng(lx, .020, .015)), m.math('MULTIPLY', m.rng(so.outputs[2], .060, .075), m.rng(so.outputs[1], float(J['foot_l'][0].y + .02), float(J['foot_l'][0].y + .04)))); c = m.mix(m.math('MULTIPLY', lace, .7), c, (.085, .066, .045)); mts['shoes'] = m.done(c, .72, 1., m.bump(lace, .7, .003, m.bump(m.noise(40, 6, 1.), .6, .004, m.bump(m.rng(so.outputs[2], .019, .024), .8, .003))))
    def hair(name, cap):
        m = N(name); col = sp['hair']; card = name == 'strands'
        if card: u_ = m.n.new('ShaderNodeUVMap'); u_.uv_map = 'MH'; mp = m.n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (34, .7, 1); m.l.new(u_.outputs[0], mp.inputs[0]); nt_ = m.n.new('ShaderNodeTexNoise'); nt_.inputs['Scale'].default_value = 1.; nt_.inputs['Detail'].default_value = 3; m.l.new(mp.outputs[0], nt_.inputs['Vector']); strand = nt_.outputs['Fac']
        st = strand if card else m.noise(150, 3, .4, (1, 1, .09) if not cap else (1, .22, .5)); c = m.mix(m.rng(st, .35, .65), tuple(k * .45 for k in col), tuple(k * 1.7 for k in col)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(9), .5, .7), .6), c, (.05, .037, .024)); c = m.mix(1., c, m.mix(m.rng(m.ao(.05), .1, .9), (.4, .4, .4), (1., 1., 1.)), 'MULTIPLY')
        a = m.math('GREATER_THAN', strand, m.rng(m.tear, .0, 1., .40, .60)) if card else m.math('GREATER_THAN', m.noise(95, 4, .3, (1, 1, .10) if not cap else (1, .3, .45)), m.rng(m.tear, .0, 1., .36 if not cap else .22, .70 if not cap else .66)); mts[name] = m.done(c, .62, a, m.bump(st, .9, .004))
    if sp['top'] == 'beanie':
        m = N('cap'); so = m.n.new('ShaderNodeSeparateXYZ'); m.l.new(m.tc.outputs['Object'], so.inputs[0]); at = m.n.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; m.l.new(so.outputs[0], at.inputs[0]); m.l.new(m.math('SUBTRACT', so.outputs[1], float(hc[1])), at.inputs[1]); rib = m.math('SINE', m.math('MULTIPLY', at.outputs[0], 62.)); c = m.mix(m.rng(rib, -1, 1), (.030, .022, .018), (.095, .062, .040)); c = m.mix(m.math('MULTIPLY', m.rng(m.noise(16, 8), .48, .7), .7), c, (.06, .046, .032)); mts['cap'] = m.done(c, .95, 1., m.bump(m.noise(300, 2), .4, .001, m.bump(rib, .8, .003)))
    else: hair('cap', True)
    if sp['top'] != 'beanie': hair('strands', False)
    else: mts['brim'] = mts['cap']
    for o in objs: o.data.materials.clear(); o.data.materials.append(mts[o.name.split('.')[0]].m)
    for n_, o in FINE.items(): o.data.materials.clear(); o.data.materials.append(mts[n_].m)
    # ------------------------------------------------ one mesh, one atlas
    for o in objs:
        o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        k = {'skin': 1.5, 'eye': 1.6, 'teeth': .7, 'shirt': 1. if not sp['over'] else .75, 'over': 1., 'trousers': .8, 'shoes': .8, 'cap': 1.0, 'strands': .8, 'brim': 1., 'collar': 1., 'pocket': 1., 'pocket2': .8}[o.name.split('.')[0]]; nm = o.name.split('.')[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if nm not in ('skin', 'eye', 'strands'): bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        me = o.data; me.calc_loop_triangles(); uv = np.zeros(len(me.loops) * 2, 'f'); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); tl = np.array([t.loops[:] for t in me.loop_triangles]); a, b, c = uv[tl[:, 0]], uv[tl[:, 1]], uv[tl[:, 2]]; au = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2; ar = sum(t.area for t in me.loop_triangles); me.uv_layers['UVMap'].data.foreach_set('uv', (uv * k * math.sqrt(ar / au)).ravel())
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); O = objs[0]; O.name = 'Zombie'; O.data.name = 'Zombie'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.002, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); log('packed')
    S.render.engine = 'CYCLES'; S.cycles.use_denoising = False; S.world = bpy.data.worlds.new('w'); S.render.bake.use_pass_direct = False; dr.gpu(); lows = dr.garment_lows(O, FINE); uniq = {k: m for k, m in mts.items() if k != 'brim'}
    bake = lambda kind, pas, spp, data: dr.bake(O, lows, FINE, uniq, SIZE, kind, pas, spp, log)
    col = bake('EMIT', 'color', 16, 0); al = bake('EMIT', 'alpha', 4, 1)[..., :1]; ro = bake('EMIT', 'rough', 2, 1); no = bake('NORMAL', 'normal', 12, 1); [bpy.data.objects.remove(x) for x in [*lows.values(), *FINE.values()]]; bpy.ops.object.select_all(action='DESELECT'); O.select_set(True); bpy.context.view_layer.objects.active = O
    np.savez_compressed(os.path.join(HERE, 'build', 'zombie_%s.npz' % key), c=np.concatenate([col[..., :3], al], -1).astype('f2'), n=np.concatenate([no[..., :2], ro[..., :1]], -1).astype('f2'))
    O.data.uv_layers.remove(O.data.uv_layers['MH']); O.data.color_attributes.remove(O.data.color_attributes['Mask']); O.data.materials.clear(); O.data.materials.append(bpy.data.materials.new('zombie_' + key)); O.data.polygons.foreach_set('material_index', [0] * len(O.data.polygons))
    bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); md = O.modifiers.new('Armature', 'ARMATURE'); md.object = ao; O.parent = ao
    animate(ao, J, key); O.data.calc_loop_triangles(); log(key, 'tris', len(O.data.loop_triangles))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'build', 'zombie_%s.blend' % key))
    finish(ao, key)
# hitboxes in the game follow these names
GAME = {a + s: b + s for s in ('_l', '_r') for a, b in (('upperarm', 'arm'), ('lowerarm', 'forearm'), ('thigh', 'leg'), ('calf', 'shin'))}
def finish(ao, key):
    for a, b in GAME.items(): ao.data.bones[a].name = b
    bpy.ops.export_scene.gltf(filepath=os.path.join(MD, 'zombie_%s.glb' % key), export_format='GLB', export_yup=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='NONE', export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False, export_rest_position_armature=True)
def reanimate(key):
    """only new animations, from the saved .blend"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'build', 'zombie_%s.blend' % key)); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); ao = bpy.data.objects['Skeleton']
    for t in list(ao.animation_data.nla_tracks): ao.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    animate(ao, {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ao.data.bones}, key); bpy.ops.wm.save_mainfile(); finish(ao, key)
# ------------------------------------------------ animation
def animate(ao, J, key):
    B = {b.name: b.matrix_local.to_3x3() for b in ao.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}; names = [b.name for b in ao.data.bones]; hd = {n: J[n][0] for n in names}; rd = {n: (J[n][1] - J[n][0]).normalized() for n in names}
    fem = key == 'b'; heavy = key == 'c'; LT = (J['calf_l'][0] - J['thigh_l'][0]).length; LC = (J['foot_l'][0] - J['calf_l'][0]).length; HZ = hd['hips'].z; ANK = hd['foot_l'].z; rd = {**rd, 'thigh_l': (hd['calf_l'] - hd['thigh_l']).normalized(), 'thigh_r': (hd['calf_r'] - hd['thigh_r']).normalized(), 'calf_l': (hd['foot_l'] - hd['calf_l']).normalized(), 'calf_r': (hd['foot_r'] - hd['calf_r']).normalized()}
    for n in ('l', 'r'): rd['upperarm_' + n] = (hd['lowerarm_' + n] - hd['upperarm_' + n]).normalized(); rd['lowerarm_' + n] = (hd['hand_' + n] - hd['lowerarm_' + n]).normalized()
    E = lambda x=0, y=0, z=0: (Q((0, 0, 1), math.radians(z)) @ Q((0, 1, 0), math.radians(y)) @ Q((1, 0, 0), math.radians(x)))
    for n in names: ao.pose.bones[n].rotation_mode = 'QUATERNION'
    rng = random.Random(ord(key)); fj = {n: rng.uniform(.6, 1.3) for n in names}
    def solve(p):
        """p: hips offset/rot, bends per bone (degrees, armature axes), arm directions, ankle targets"""
        G = {}; pos = {}; R = {}
        def put(n, r): q = par[n]; R[n] = r; G[n] = (G[q] @ r) if q else r
        def place(n): q = par[n]; pos[n] = pos[q] + G[q] @ (hd[n] - hd[q]) if q else hd[n] + V(p['hips'][0])
        for n in names:
            q = par[n]; place(n); s = n[-1]
            if n == 'hips': put(n, E(*p['hips'][1]))
            elif n in ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r') and n in p:
                cur = G[q] @ rd[n]; tg = V(p[n]).normalized(); tg = (p['armspace'] @ tg) if 'armspace' in p else tg; g_ = cur.rotation_difference(tg) @ G[q]; 
                if n + '_roll' in p: g_ = Q(tg, math.radians(p[n + '_roll'])) @ g_
                put(n, G[q].inverted() @ g_)
            elif n.startswith('thigh') and 'foot_' + s in p:
                a = V(p['foot_' + s][0]); h = pos[n]; d = a - h; L = min(d.length, (LT + LC) * .998); u = d.normalized(); ca = max(-1, min(1, (LT * LT + L * L - LC * LC) / (2 * LT * L))); pole = V(p.get('pole_' + s, ((-.12 if s == 'l' else .12), 1, .1))); pole = (pole - u * pole.dot(u)).normalized(); k = h + u * LT * ca + pole * LT * math.sqrt(1 - ca * ca); a = h + u * L; p['_k' + s] = (k, a)
                put(n, G[q].inverted() @ ((G[q] @ rd[n]).rotation_difference((k - h).normalized()) @ G[q]))
            elif n.startswith('calf') and '_k' + s in p: k, a = p['_k' + s]; put(n, G[q].inverted() @ ((G[q] @ rd[n]).rotation_difference((a - k).normalized()) @ G[q]))
            elif n.startswith('foot') and n in p: put(n, G[q].inverted() @ E(*p[n][1]))
            elif n[:4] in ('inde', 'midd', 'ring', 'pink', 'thum'): 
                c = p.get('curl', 22) * fj[n] * (.6 if '_01' in n else 1.); ax = (G[q] @ rd[n]).cross(V((0, 0, 1))) if 0 else rd[n].cross(V((-1, 0, 0)) if s == 'l' else V((1, 0, 0))); ax = rd[n].cross(PALM[s]).normalized(); put(n, Q(ax, math.radians(c * (.45 if n[:4] == 'thum' else 1))))
            else: put(n, E(*p.get(n, (0, 0, 0))))
        return R
    PALM = {}
    for s in 'lr': a = hd['index_01_' + s] - hd['hand_' + s]; b = hd['pinky_01_' + s] - hd['hand_' + s]; n = a.cross(b).normalized(); PALM[s] = n if (n.x > 0) == (s == 'l') else -n
    def action(name, frames, fn, step=2):
        a = bpy.data.actions.new(name); ao.animation_data_create(); ao.animation_data.action = a; prev = {}
        for f in sorted(set(list(range(0, frames + 1, step)) + [frames])):
            p = fn(f / frames); R = solve(p)
            for n in names:
                pb = ao.pose.bones[n]; b = B[n]; q = (b.inverted() @ R[n].to_matrix() @ b).to_quaternion()
                if n in prev and prev[n].dot(q) < 0: q.negate()
                prev[n] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
                if n == 'hips': pb.location = b.inverted() @ V(p['hips'][0]); pb.keyframe_insert('location', frame=f)
        a.use_fake_user = True; tr = ao.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 0, a); tr.mute = True; ao.animation_data.action = None
    sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph)); FX = {'l': hd['foot_l'].x * .88, 'r': hd['foot_r'].x * .88}; FY = hd['foot_l'].y
    sl = {'a': (-15, 5, -4), 'b': (-13, -6, 5), 'c': (-20, 3, 3)}[key]; crouch = {'a': -.045, 'b': -.035, 'c': -.055}[key]
    def torso(p, t, amp, lean, k=1, ph=0):
        p['spine_01'] = (sl[0] * .45 + lean * .3 + amp * sn(t, 2 * k, .1 + ph), sl[1] * .5 + amp * 1.2 * sn(t, k, ph), sl[2] * .4 + amp * sn(t, k, .25 + ph)); p['spine_02'] = (sl[0] * .55 + lean * .35, sl[1] * .3 + amp * .6 * sn(t, k, ph), sl[2] * .4 + amp * .8 * sn(t, k, .25 + ph)); p['chest'] = (sl[0] * .75 + lean * .35, -sl[1] * .1, amp * 1.2 * sn(t, k, .3 + ph))
        hx = {'a': (16, 13, 6), 'b': (9, -17, -9), 'c': (24, 8, -5)}[key]; p['neck_01'] = (-sl[0] * .35 - lean * .3 + 2 * sn(t, 1, .4), hx[1] * .5, hx[2] * .5); p['head'] = (hx[0] - lean * .5 + 3 * amp * .3 * sn(t, 2, .5), hx[1] * .7 + 3 * sn(t, 1, .15), hx[2]); p['clavicle_l'] = (0, 7, -8); p['clavicle_r'] = (0, -9, 9)
    def hang(p, sw=0, out=.16, asym=0):
        p['upperarm_l'] = (-out, .10 + sw + asym, -1); p['lowerarm_l'] = (-out * .5 + .05, .42 + sw * 1.2 + asym * 2, -1); p['upperarm_r'] = (out, .10 - sw, -1); p['lowerarm_r'] = (out * .3 - .1, .30 - sw * .9, -1); p['hand_l'] = (6, 4, 0); p['hand_r'] = (10, -4, 0); p['lowerarm_l_roll'] = 35; p['lowerarm_r_roll'] = -35
    def idle(t):
        p = {'hips': ((.022 * sn(t), -.012 + .008 * sn(t, 1, .2), crouch + .006 * sn(t, 2)), (-3, 2.5 * sn(t, 1, .02), 3 * sn(t, 1, .3)))}; torso(p, t, 1.4, 0); hang(p, .03 * sn(t, 1, .4)); p['curl'] = 26 + 5 * sn(t, 1, .3); p['head'] = (p['head'][0] + 5 * sn(t, 1, .6), p['head'][1] + 6 * sn(t, 1, .35), p['head'][2] + 12 * sn(t, 1, .1))
        p['foot_l'] = ((FX['l'] - .01, FY + .10, ANK), (0, 0, 9)); p['foot_r'] = ((FX['r'] + .02, FY - .10, ANK), (0, 0, -16)); return p
    def gait(p, t, stride, lift, duty, drag=0, toe=1.):
        for s, ph in (('l', 0), ('r', .5)):
            u = (t + ph) % 1; dg = drag if s == 'r' else 0
            if u < duty: k = u / duty; y = stride * (.5 - k); h = 0; pit = 14 * toe * (1 - float(ss(0, .16, k))) - 26 * toe * float(ss(.70, 1, k)) * (1 - .3 * dg); h = .055 * float(ss(.70, 1, k)) * toe
            else: k = (u - duty) / (1 - duty); e = k * k * (3 - 2 * k); y = stride * (-.5 + e); h = lift * (1 - .75 * dg) * math.sin(math.pi * k) ** 1.0 + .055 * toe * (1 - k) ** 2; pit = -26 * toe * (1 - .3 * dg) * (1 - k) + 14 * toe * k * k
            p['foot_' + s] = ((FX[s] * (1 + .25 * dg) , FY + y + .02, ANK + h), (pit, 0, (8 if s == 'l' else -10) - 16 * dg)); p['pole_' + s] = ((-.10 if s == 'l' else .10 + .35 * dg), 1, .1)
    WALK, CHASE = (1.02, .46), (1.30, .30)
    def walk(t):
        p = {'hips': ((-.034 * sn(t, 1, .03), -.02, crouch - .012 + .016 * sn(t, 2, -.05)), (-5, 4.0 * sn(t, 1, .02), 7 * sn(t, 1, .27)))}; torso(p, t, 3.2, -4, 1, .5); hang(p, .16 * sn(t, 1, .5), .17, .10 if key != 'c' else .2); p['curl'] = 28; gait(p, t, .62 if not heavy else .54, .085, .62, .8 if key != 'b' else .35, .8); return p
    def reach(p, t, up=.0, k=1, j=.05):
        p['armspace'] = E(0, 0, 0); p['upperarm_l'] = (-.22, .92, -.42 + up + j * sn(t, k, .1)); p['lowerarm_l'] = (.06, 1, .02 + up + j * 1.6 * sn(t, k, .2)); p['upperarm_r'] = (.26, .88, -.52 + up + j * sn(t, k, .6)); p['lowerarm_r'] = (-.02, 1, -.16 + up + j * 1.6 * sn(t, k, .7)); p['hand_l'] = (8, 0, 0); p['hand_r'] = (14, 0, 0); p['curl'] = 30; p['lowerarm_l_roll'] = 20; p['lowerarm_r_roll'] = -20
    def chase(t):
        p = {'hips': ((-.022 * sn(t, 1, .03), .03, crouch - .035 + .028 * sn(t, 2, .10)), (-13, 4 * sn(t, 1, .02), 9 * sn(t, 1, .27)))}; torso(p, t, 3.6, -9, 1, .5); reach(p, t, 0, 1, .10); p['head'] = (p['head'][0] + 12, p['head'][1], p['head'][2]); gait(p, t, .92 if not heavy else .84, .17, .42, .25, 1.0); return p
    kf = lambda t, *K: next((a[1] + (b[1] - a[1]) * float(ss(a[0], b[0], t)) for a, b in zip(K, K[1:]) if t <= b[0]), K[-1][1])
    def attack(t):
        a = kf(t, (0, 0), (.28, -.6), (.48, 1), (.62, .9), (1, 0)); p = {'hips': ((0, .02 + .16 * max(a, 0) - .03 * min(a, 0) * -1, crouch - .05 * abs(a)), (-8 - 9 * a, 0, 10 * a))}; torso(p, t, .8, -5 - 15 * a); r = {}; reach(r, t, .0, 2, .03); w = kf(t, (0, 0), (.2, 1), (1, 1)) if t < .8 else kf(t, (.8, 1), (1, 0)); h = {}; hang(h); up = kf(t, (0, 0), (.28, .75), (.5, -.35), (1, 0)); w = kf(t, (0, 0), (.16, 1), (.78, 1), (1, 0))
        for n in ('upperarm_l', 'lowerarm_l', 'upperarm_r', 'lowerarm_r'): x = V(r[n]).normalized(); x.z += up * (1.1 if 'lower' in n else .8) * (1 if n[-1] == 'l' else .7); x.x *= 1 - .5 * max(a, 0); p[n] = tuple(V(h[n]).normalized().lerp(x.normalized(), w) + V((0, .05, 0)))
        p['lowerarm_l_roll'] = 25; p['lowerarm_r_roll'] = -25; p['hand_l'] = (18 * up, 0, 0); p['hand_r'] = (18 * up, 0, 0); p['curl'] = 26 + 26 * max(a, 0); p['head'] = (p['head'][0] + 14 * max(a, 0), p['head'][1] * .6, p['head'][2]); p['foot_l'] = ((FX['l'], FY + .10 + .20 * max(a, 0), ANK + .05 * math.sin(math.pi * min(max((t - .28) / .2, 0), 1))), (0, 0, 9)); p['foot_r'] = ((FX['r'], FY - .12, ANK + .04 * max(a, 0)), (-22 * max(a, 0), 0, -16)); return p
    def hit(t):
        a = kf(t, (0, 0), (.18, 1), (.45, .55), (1, 0)); p = idle(0); p['hips'] = ((.03 * a, -.10 * a, crouch - .05 * a), (-3 + 6 * a, 0, -10 * a)); p['spine_01'] = tuple(np.array(p['spine_01']) + (9 * a, 4 * a, -8 * a)); p['spine_02'] = tuple(np.array(p['spine_02']) + (9 * a, 4 * a, -9 * a)); p['chest'] = tuple(np.array(p['chest']) + (11 * a, 5 * a, -14 * a)); p['head'] = tuple(np.array(p['head']) + (-14 * a, -10 * a, 12 * a)); p['upperarm_l'] = (-.16 - .5 * a, .1 + .35 * a, -1 + .3 * a); p['lowerarm_l'] = (-.1 - .2 * a, .42 + .5 * a, -1 + .7 * a); p['upperarm_r'] = (.16 + .3 * a, .1 - .3 * a, -1); p['foot_r'] = ((FX['r'] + .02, FY - .10 - .12 * a, ANK), (0, 0, -16)); return p
    def die(t):
        # knees give way, then forward onto the chest
        kn = kf(t, (0, 0), (.36, 1), (1, 1)); fa = kf(t, (.0, 0), (.30, .05), (.66, 1), (1, 1)); bo = .035 * math.exp(-max(t - .66, 0) * 16) * math.sin(max(t - .66, 0) * 30) * (t > .66); kh = LC * .96 + .06; hz = HZ + crouch; tz = kh + LT * .72; z = hz + (tz - hz) * kn; z = z + (.135 - z) * fa + bo; y = .10 * kn + .46 * fa
        p = {'hips': ((.03 * fa, y, z - HZ), (-3 + 8 * kn * (1 - fa) - 82 * fa, 4 * fa, 8 * fa))}; torso(p, 0, 0, 4 * kn); 
        for n in ('spine_01', 'spine_02', 'chest'): p[n] = tuple(np.array(p[n]) * (1 - .9 * fa) + np.array((-6 * kn * (1 - fa) + 1.5 * fa, 0, 3 * fa)))
        p['neck_01'] = tuple(np.array(p['neck_01']) * (1 - fa) + np.array((6, 0, 14)) * fa); p['head'] = tuple(np.array(p['head']) * (1 - fa) + np.array((-16 * kn * (1 - fa) + 4 * fa, 8 * fa, 48 * fa))); h = {}; hang(h); e = {'upperarm_l': (-.75, .75, -.12), 'lowerarm_l': (.15, 1, -.06), 'upperarm_r': (.9, -.35, -.10), 'lowerarm_r': (.55, .75, -.07)}
        for n in e: p[n] = tuple(V(h[n]).normalized().lerp(V(e[n]).normalized(), fa) + V((0, .02, 0)))
        p['curl'] = 26; k_y = FY + .10
        for s, fy, sg in (('l', .10, -1), ('r', -.10, 1)):
            st = V((FX[s], FY + fy, ANK)); kn_ = V((FX[s] * 1.15, FY - .18 - .1 * (s == 'r'), ANK + .045)); en = V((FX[s] * (1.5 if s == 'l' else 1.2), y - (LT + LC) * (.97 if s == 'r' else .90), .075)); q = st.lerp(kn_, kn).lerp(en, fa); pitch = -78 * kn; p['foot_' + s] = (tuple(q), (pitch, 0, sg * -12)); p['pole_' + s] = (sg * (.12 + .5 * fa * (s == 'l')), 1 - fa, .1 - 1 * fa)
        return p
    def limp(t):
        # weight stays on the left leg; the right one is stiff and only dragged along
        d = max(0, sn(t, 1, .30)) ** .8; p = {'hips': ((-.055 + .035 * d, -.03, crouch - .030 - .045 * d), (-9, -5 + 13 * d, -9 + 12 * sn(t, 1, .27)))}; torso(p, t, 2.4, -7, 1, .5); p['spine_01'] = tuple(np.array(p['spine_01']) + (0, -6 * d, 0)); p['spine_02'] = tuple(np.array(p['spine_02']) + (0, -6 * d, 0)); hang(p, .12 * sn(t, 1, .5), .30, .05); p['upperarm_r'] = (.22, .12, -1); p['lowerarm_r'] = (-.10, .22, -1); p['curl'] = 32
        gait(p, t, .40, .075, .66, 1.25, .7); x, a = p['foot_r']; p['foot_r'] = ((x[0] + .035, x[1] - .07, max(x[2] - .02, ANK)), (a[0] * .4 - 6, 0, -34)); p['pole_r'] = (.8, 1, .1); return p
    def crawl(t):
        # on the belly, pulled forward by the arms, legs trail behind
        p = {'hips': ((.025 * sn(t), .03 * sn(t, 2, .1), .150 + .008 * sn(t, 2) - HZ), (-84, 7 * sn(t, 1, .05), 5 * sn(t, 1, .1)))}; torso(p, t, 0, 0)
        for n, k in (('spine_01', 5), ('spine_02', 8), ('chest', 9)): p[n] = (k + 1.5 * sn(t, 2, .2), 0, 5 * sn(t, 1, .1))
        p['neck_01'] = (18, 0, 0); p['head'] = (30 + 4 * sn(t, 2, .3), 9 * sn(t, 1, .2), 6 * sn(t, 1, .4)); p['curl'] = 30
        for s, ph, sg in (('l', 0, -1), ('r', .5, 1)):
            f = .5 + .5 * sn(t, 1, ph); lift = max(0, sn(t, 1, ph + .25)); p['upperarm_' + s] = (sg * (.75 - .45 * f), -.25 + 1.2 * f, -.42 + .16 * f + .30 * lift * f); p['lowerarm_' + s] = (sg * (.12 - .20 * (1 - f)), 1, -.10 - .10 * f + .22 * lift); p['hand_' + s] = (12, 0, 0); p['lowerarm_%s_roll' % s] = -sg * 20
            p['foot_' + s] = ((FX[s] * 1.5 + .03 * sn(t, 1, ph), -(LT + LC) * (.96 - .05 * max(0, sn(t, 1, ph + .1))) + hd['hips'].y, .085), (-80, 0, -sg * 14)); p['pole_' + s] = (sg * .5, 0, -1)
        return p
    action('limp', 48, limp); action('crawl', 60, crawl); action('idle', 120, idle, 4); action('walk', 48, walk); action('chase', 24, chase, 1); action('attack', 36, attack); action('hit', 16, hit); action('die', 48, die)
for k in WHICH: reanimate(k) if '--anim' in sys.argv else build(k)
