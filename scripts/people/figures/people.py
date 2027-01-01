"""Living people: two masked guards and two survivors, rigged, clothed and baked, from the CC0 MakeHuman/MPFB base mesh.
Used by build.py. python people.py <mpfb2 data dir> [ga gb sa sb] [--size 2048] [--anim]     (data dir: see README.md)
Same skeleton, bone names and facing as the walkers of zombies.py. --anim: only new animations from the saved .blend."""
import sys, os, math, json, gzip, random, time
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix, Quaternion as Q, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import drape as dr
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]; WHICH = [a for a in sys.argv[2:] if a in ('ga', 'gb', 'sa', 'sb')] or ['ga', 'gb', 'sa', 'sb']; SIZE = int(sys.argv[sys.argv.index('--size') + 1]) if '--size' in sys.argv else 2048
FILE = {'ga': 'guard_a', 'gb': 'guard_b', 'sa': 'survivor_a', 'sb': 'survivor_b'}
MD = os.path.join(HERE, 'build', 'assets', 'models'); os.makedirs(MD, exist_ok=True); T0 = time.time()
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
NAME = {'pelvis': 'hips', 'spine_03': 'chest'}; UM = 'universal-male-'; UF = 'universal-female-'
# colours are linear. jacket: closed front with hood; open: worn open over the shirt; vest: open, no sleeves
SPEC = {
 'ga': dict(macro=[('caucasian-male-young', .8), ('caucasian-male-old', .2), (UM + 'young-averagemuscle-averageweight', .8), (UM + 'old-averagemuscle-averageweight', .2)], female=False, height=1.81, over=((.040, .043, .042), 'plain', 'jacket'), shirt=(.03, .03, .03), kind='plain', trousers=(.060, .056, .044), shoes=(.022, .019, .017), skin=(.33, .195, .135), hair=(.03, .02, .013), top='beanie', cap=(.028, .027, .028), mask=(.050, .036, .030), gloves=(.030, .027, .024), iris=(.055, .085, .10)),
 'gb': dict(macro=[('caucasian-male-old', .35), ('african-male-young', .45), ('caucasian-male-young', .2), (UM + 'young-averagemuscle-averageweight', .5), (UM + 'young-maxmuscle-averageweight', .25), (UM + 'old-averagemuscle-maxweight', .25)], female=False, height=1.85, over=((.070, .046, .030), 'canvas', 'jacket'), shirt=(.03, .03, .03), kind='plain', trousers=(.030, .033, .037), shoes=(.040, .028, .019), skin=(.19, .102, .066), hair=(.02, .015, .012), top='hood', cap=(.070, .046, .030), mask=(.026, .028, .030), gloves=(.050, .036, .024), iris=(.09, .045, .02)),
 'sa': dict(macro=[('caucasian-female-young', .8), ('asian-female-young', .2), (UF + 'young-averagemuscle-averageweight', .8), (UF + 'young-averagemuscle-minweight', .2)], female=True, height=1.70, over=((.20, .245, .20), 'quilt', 'vest'), shirt=(.62, .52, .40), kind='knit', trousers=(.10, .15, .22), shoes=(.13, .070, .038), skin=(.43, .265, .195), hair=(.155, .078, .038), top='long', iris=(.06, .085, .045)),
 'sb': dict(macro=[('caucasian-male-old', .62), ('caucasian-male-young', .38), (UM + 'old-averagemuscle-averageweight', .7), (UM + 'young-averagemuscle-averageweight', .3)], female=False, height=1.78, over=((.42, .315, .20), 'canvas', 'open'), shirt=(.50, .56, .60), kind='plaid', trousers=(.24, .205, .155), shoes=(.085, .050, .030), skin=(.36, .215, .150), hair=(.165, .145, .128), top='hair', iris=(.06, .10, .13)),
}
def build(key):
    sp = SPEC[key]; guard = key[0] == 'g'; ismale = not sp['female']; style = sp['over'][2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); S = bpy.context.scene; v = CO.copy()
    for n, w in sp['macro']: target(v, 'macrodetails/' + n, w)
    ex = 'expression/units/caucasian/'
    for n, w in ((ex + 'eye-left-closure', .12), (ex + 'eye-right-closure', .12), (ex + 'mouth-corner-puller', .22 if key == 'sa' else .10), (ex + 'eyebrows-left-down', .25 if ismale else 0), (ex + 'eyebrows-right-down', .25 if ismale else 0), ('head/head-oval', .35 if key == 'sa' else 0), ('head/head-square', .3 if ismale else 0)): target(v, n, w)
    body = np.arange(13380); z0 = v[body, 1].min(); s = sp['height'] / (v[body, 1].max() - z0) * .99
    P = np.stack([-v[:, 0] * s, v[:, 2] * s, (v[:, 1] - z0) * s + .014], -1)      # Blender axes, facing +Y, left = -X
    def jc(cube): return P[[i for a, b in VG[cube] for i in range(a, b + 1)] if isinstance(VG[cube][0], list) else VG[cube]].mean(0)
    # ------------------------------------------------ armature
    ad = bpy.data.armatures.new('Skeleton'); ao = bpy.data.objects.new('Skeleton', ad); S.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT'); J = {}
    def pt(d): return V(jc(d['cube_name'])) if d['strategy'] == 'CUBE' else V((0, 0, 0))
    RB = RIG['bones'] if 'bones' in RIG else RIG
    for n, b in RB.items():
        if n == 'Root': continue
        e = ad.edit_bones.new(NAME.get(n, n)); e.head = pt(b['head']); e.tail = pt(b['tail']); e.roll = 0; J[NAME.get(n, n)] = (e.head.copy(), e.tail.copy())
    for n, b in RB.items():
        if n != 'Root' and b['parent'] != 'Root': ad.edit_bones[NAME.get(n, n)].parent = ad.edit_bones[NAME.get(b['parent'], b['parent'])]
    bpy.ops.object.mode_set(mode='OBJECT')
    bones = [b.name for b in ad.bones]; bi = {n: i for i, n in enumerate(bones)}; W = np.zeros((len(P), len(bones)), 'f')
    for n, L in WJ.items():
        if not L: continue
        if n == 'Root': n = 'pelvis'
        a = np.array(L, float); np.add.at(W, (a[:, 0].astype(int), bi[NAME.get(n, n)]), a[:, 1])
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6); fam = lambda *k: W[:, [i for n, i in bi.items() if any(n.startswith(x) for x in k)]].sum(1); FING = ('index', 'middle', 'ring', 'pinky', 'thumb')
    # ------------------------------------------------ regions along the limbs
    def along(a, b): a, b = np.array(a), np.array(b); return ((P - a) @ (b - a)) / ((b - a) @ (b - a))
    arm = np.zeros(len(P))        # 0 shoulder .. .5 elbow .. 1 wrist
    for sd in 'lr':
        ua, la = J['upperarm_' + sd], J['lowerarm_' + sd]; m = fam('upperarm_' + sd, 'lowerarm_' + sd, 'hand_' + sd, *[f + '_0%d_%s' % (i, sd) for f in FING for i in (1, 2, 3)]) > .5
        t = np.where(fam('lowerarm_' + sd, 'hand_' + sd, *FING) > .5, .5 + .5 * along(*la), .5 * np.clip(along(*ua), 0, 1)); arm = np.where(m, np.clip(t, 0, 1.4), arm)
    isarm = fam('upperarm', 'lowerarm', 'hand', *FING) > .5; hipz = J['thigh_l'][0].z; kneez = J['calf_l'][0].z; ankz = J['foot_l'][0].z; neckz = J['neck_01'][0].z; chy = J['chest'][0].y; nrm = np.zeros_like(P)
    for f in faces:
        n = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])
        for k in f: nrm[k] += n
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    fc = np.array([P[f].mean(0) for f in faces]); farm = np.array([isarm[f].mean() for f in faces]); fat = np.array([arm[f].mean() for f in faces]); fz = fc[:, 2]; hw = np.array([W[f][:, bi['head']].mean() for f in faces])
    nz3 = lambda p, k, sd=0: noise.noise(V(p) * k + V((sd, sd * 1.7, 0)))
    ec = [P[list(range(VG[k][0][0], VG[k][0][1] + 1))].mean(0) for k in ('helper-l-eye', 'helper-r-eye')]; em = (ec[0] + ec[1]) / 2; htop = P[body, 2].max(); isb = FG == 'body'
    parts = []; tights = FG == 'helper-tights'; hem = hipz - (.035 if style == 'jacket' else .035 if ismale else .0); waist = hipz + .10; SL = .985
    def cloth(off, loose, seed, hemz=None, cuff=None, fold_=1.):
        """tights cover the body closely; loosen them, add hanging folds, open hems"""
        def fn(i):
            p = P[i]; n = nrm[i]; a = arm[i] if isarm[i] else 0; k = off; fold = nz3((p[0], p[1], p[2] * .55), 9, seed) * .6 + nz3((p[0], p[1], p[2] * .8), 19, seed) * .4
            if not isarm[i]:
                if hemz is not None: k += loose * float(ss(hemz + .30, hemz, p[2])); side = np.array([p[0], p[1] - chy * .5, 0]); side /= max(np.linalg.norm(side), 1e-3); n = n * .6 + side * .4
                if cuff is not None: k += loose * float(ss(kneez + .12, cuff + .1, p[2])) * .8 + .006 * float(ss(.13, 0, abs(p[2] - kneez))); fold += .8 * float(ss(cuff + .16, cuff, p[2])) * math.sin(p[2] * 170)
            else: k += loose * .5 * float(ss(.05, .35, a)) + loose * .3 * float(ss(.55, .85, a)) - loose * .35 * float(ss(.88, 1., a)); fold += .5 * float(ss(.75, .92, a)) * math.sin(a * 75) + .5 * float(ss(.12, 0, abs(a - .5))) * math.sin(a * 90)
            q = p + n * (k + (.007 + loose * .16) * fold_ * fold)
            if isarm[i]: q = q + np.array([0, 0, -loose * .25 * float(ss(.1, .4, a))])
            return q
        return fn
    no = lambda p, a, ia: 0.; fnz = np.array([np.mean([nrm[k][2] for k in f]) for f in faces]); tunic = ~((farm <= .5) & (fz < hipz + .03) & (fnz < -.45))      # not the piece between the legs
    shirt_f = tights & ((farm > .5) & (fat < SL) | (farm <= .5) & (fz > hem + .03)) & (fz < neckz + .02) & tunic; shirt_f &= ~((style == 'open') & (farm > .5) & (fat < .85)); trous_f = tights & (farm <= .5) & (fz < waist) & (fz > ankz - .01)
    if style != 'jacket': parts.append(('shirt', np.where(shirt_f)[0], cloth(.010 if sp['kind'] != 'knit' else .014, .014 if ismale else .012, 1, hemz=hem), no))
    parts.append(('trousers', np.where(trous_f)[0], cloth(.0065, .020 if ismale else .008, 2, cuff=ankz), no))
    if style == 'jacket': ov = tights & ((farm > .5) & (fat < SL) | (farm <= .5) & (fz > hem)) & (fz < neckz + .035)
    else: ov = tights & ((farm > .5) & (fat < (SL - .06 if style == 'open' else .04)) | (farm <= .5) & (fz > hem - .02)) & (fz < neckz + .02) & ~((np.abs(fc[:, 0]) < .042 + .03 * ss(neckz - .22, neckz, fz) + .025 * ss(hem + .22, hem, fz)) & (fc[:, 1] > chy + .02) & (farm <= .5))
    ov &= tunic; parts.append(('over', np.where(ov)[0], cloth(.022 if style == 'jacket' else .024, .024 if ismale else .016, 5, hemz=hem - .02, fold_=.7 if style == 'vest' else 1.), no))
    foot = fam('foot', 'ball') > .4; ff = np.array([foot[f].all() or P[f][:, 2].max() < ankz + .075 for f in faces]); shoe_f = isb & ff; parts.append(('shoes', np.where(shoe_f)[0], None, no))
    line = lambda c: em[2] + .055 - .088 * ss(em[1] - .055, em[1] - .125, c[:, 1]) - .022 * ss(em[1] - .12, em[1] - .16, c[:, 1])
    scalp = isb & (fz > line(fc)) & (hw > .6); ears = np.array([abs(c[0]) > .068 and c[2] < em[2] + .05 for c in fc]); scalp &= ~(ears & (np.abs(fc[:, 0]) > .073))
    # ------------------------------------------------ assemble; hide the skin that is always covered
    cover = np.zeros(len(faces), bool)
    for i in np.where(isb)[0]:
        if farm[i] > .5: cover[i] = fat[i] < SL - .12
        else: cover[i] = ankz + .05 < fz[i] < neckz - (.12 if style != 'jacket' else .03)
    cover |= shoe_f
    hy_ = em[1] - .085
    if guard: cover |= isb & (fz > em[2] + .062) & ((fc[:, 1] < em[1] - .10) | (key == 'ga')) | isb & (key == 'ga') & (fz > em[2] - .012) & (fc[:, 1] < hy_ - .035) | isb & (fz < em[2] - .055) & (farm <= .5)
    glove = np.where(isarm, ss(.95, .99, arm), 0) if guard else np.zeros(len(P))
    order = [('skin', np.where(isb & ~cover)[0], lambda i: P[i] - nrm[i] * (.004 if isarm[i] and arm[i] < SL else 0) + nrm[i] * .0025 * glove[i], no), ('eye', np.where((FG == 'helper-l-eye') | (FG == 'helper-r-eye'))[0], lambda i: P[i], no)] + parts; objs = []
    def finish_obj(name, me, ids=None, X=None):
        o = bpy.data.objects.new(name, me); S.collection.objects.link(o); objs.append(o); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o['part'] = name; return o
    def mod(o, kind, **k):
        m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    def weigh(o, rows):
        """rows: per vertex {bone: weight}"""
        for i, r in enumerate(rows):
            for n, w in r.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], float(w), 'REPLACE')
    def near_weights(pts, pool, k=5):
        arr = P[pool]; out = []
        for p in pts:
            i = np.argsort(((arr - np.array(p)) ** 2).sum(1))[:k]; w = W[pool[i]].mean(0); w[w < .03] = 0; w /= w.sum(); out.append({bones[j]: w[j] for j in np.where(w > 0)[0]})
        return out
    def raw(name, vs, fs, rows, mask=(0, 0, 0)):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in vs], [], fs); me.validate()
        for nm in ('MH', 'UVMap'): me.uv_layers.new(name=nm)
        a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [*mask, 1] * len(me.vertices)); o = finish_obj(name, me); weigh(o, rows); return o
    for name, F, fn, tear in order:
        ids = sorted({k for f in F for k in faces[f]}); mp = {k: j for j, k in enumerate(ids)}; me = bpy.data.meshes.new(name); X = [P[i] if fn is None else fn(i) for i in ids]
        me.from_pydata([tuple(x) for x in X], [], [[mp[k] for k in faces[f]] for f in F]); me.validate()
        for nm in ('MH', 'UVMap'): me.uv_layers.new(name=nm); me.uv_layers[nm].data.foreach_set('uv', np.array([UV[k] for f in F for k in fuv[f]], 'f').ravel())
        a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); dat = []
        for i in ids: p = P[i]; de = min(np.linalg.norm((p - ec[0]) * (1, 1, 1.25)), np.linalg.norm((p - ec[1]) * (1, 1, 1.25))); dat += [tear(p, arm[i], bool(isarm[i])), float(glove[i]) if name == 'skin' else float(ss(.45, .02, p[2])), float(ss(.030, .012, de)) if name == 'skin' else 0, 1]
        a.data.foreach_set('color', dat); o = finish_obj(name, me)
        for j, n in enumerate(bones):
            w = W[ids, j]; nzr = np.where(w > .004)[0]
            if len(nzr):
                vg = o.vertex_groups.new(name=n)
                for k in nzr: vg.add([int(k)], float(w[k]), 'REPLACE')
        if name in ('shirt', 'over', 'trousers', 'cap', 'hair'):      # the cut runs along whole faces: even out the edge
            bm = bmesh.new(); bm.from_mesh(me); ring_ = {x: [e.other_vert(x) for e in x.link_edges if e.is_boundary] for x in bm.verts if x.is_boundary}
            for _ in range(7):
                new = {x: x.co * .4 + (nb[0].co + nb[1].co) * .3 for x, nb in ring_.items() if len(nb) == 2}
                for x, c in new.items(): x.co = c
            bm.to_mesh(me); bm.free()
        if name == 'shoes':
            src = [V(p) for p in (P[i] for i in ids)]; sw = W[ids].copy(); pieces = []          # boots: hulls round toes, heel and ankle, fused, with a flat sole
            for sg in (-1, 1):
                pts = [p for p in src if p.x * sg > 0]; ymax = max(p.y for p in pts); ymin = min(p.y for p in pts)
                for sel in ([p for p in pts if p.y > ymax - .125], [p for p in pts if p.y < ymin + .085 and p.z < .10], [p for p in pts if p.z < .055], [p for p in pts if p.z > .055], [p for p in pts if p.y < ymin + .19 and p.z < .125]):
                    c = sum(sel, V()) / len(sel); bm = bmesh.new()
                    for p in sel: d = (p - c); d.z *= .6; bm.verts.new(p + d.normalized() * .011)
                    bmesh.ops.convex_hull(bm, input=bm.verts); t_ = bpy.data.meshes.new('t'); bm.to_mesh(t_); bm.free(); pieces.append(t_)
            bm = bmesh.new(); [bm.from_mesh(t_) for t_ in pieces]; me.clear_geometry(); bm.to_mesh(me); bm.free(); mod(o, 'REMESH', mode='VOXEL', voxel_size=.007); mod(o, 'SMOOTH', factor=.6, iterations=6)
            for x in me.vertices: x.co.z = 0.0 if x.co.z < .018 else x.co.z
            mod(o, 'DECIMATE', ratio=min(1, 1250 / max(sum(len(p.vertices) - 2 for p in me.polygons), 1))); arr = np.array([p[:] for p in src]); o.vertex_groups.clear(); rows = []
            for x in me.vertices:
                k = np.argsort(((arr - np.array(x.co)) ** 2).sum(1))[:6]; w_ = sw[k].mean(0); rows.append({bones[j]: w_[j] for j in np.where(w_ > .02)[0]})
            weigh(o, rows)
            for nm in ('MH', 'UVMap'):
                if nm not in me.uv_layers: me.uv_layers.new(name=nm)
            if 'Mask' in me.color_attributes: me.color_attributes.remove(me.color_attributes['Mask'])
            a = me.color_attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [0, .5, 0, 1] * len(me.vertices)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if name == 'skin': mod(o, 'DECIMATE', ratio=(.36 if guard else .335 if key == 'sb' else .37))
        if name == 'cap': mod(o, 'DECIMATE', ratio=.7)
        if name == 'eye': mod(o, 'DECIMATE', ratio=.6)
        if name in ('shirt', 'over', 'trousers'):
            if name == 'over' and ismale:      # the body splits into legs here: the last part of the jacket hangs straight down
                bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); src_ = list(ids); k_ = bm.verts.layers.int.new('src'); [x.__setitem__(k_, i) for i, x in enumerate(bm.verts)]; low_ = lambda x: not isarm[ids[x[k_]]] and P[ids[x[k_]]][2] < hem + .045; E_ = [e for e in bm.edges if e.is_boundary and all(low_(x) for x in e.verts) and abs((e.verts[0].co - e.verts[1].co).normalized().z) < .75]
                for _ in range(3):
                    r_ = bmesh.ops.extrude_edge_only(bm, edges=E_)['geom']; nv = [x for x in r_ if isinstance(x, bmesh.types.BMVert)]; E_ = [e for e in r_ if isinstance(e, bmesh.types.BMEdge) and e.is_boundary and all(x in set(nv) for x in e.verts)]
                    for x in nv: x.co.z -= .030
                bm.verts.index_update(); ids = [src_[x[k_]] for x in bm.verts]; bm.verts.layers.int.remove(k_); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            if name != 'trousers': q = dr.points(me); t_ = np.array([not isarm[i] for i in ids]); q[t_] = dr.hull(q[t_], q[t_][:, 2], np.array([0., chy - .01]), hipz + .06, hipz + .20); me.vertices.foreach_set('co', q.astype('f').ravel()); me.update()
            o['ids'] = ids
        elif name == 'hair': mod(o, 'TRIANGULATE')
        if name == 'shirt' and style != 'jacket':        # what the jacket hides
            pass
    # ------------------------------------------------ the clothes fall over the body
    by = {o.name: o for o in objs}; skin_ = dr.solid('_body', P, [f for f, b in zip(faces, isb) if b]); sh = by['shoes'].copy(); sh.data = sh.data.copy(); S.collection.objects.link(sh); sh.modifiers.new('c', 'COLLISION'); sh.collision.thickness_outer = .004; under = [skin_, sh]; FINE = {}
    cuff_ = lambda a: float(ss(SL - .07, SL - .02, a)) if style != 'vest' else 0.
    for name, top, kw in (('trousers', lambda p, a, ia: float(ss(waist - .035, waist - .005, p[2])), dict(extra=.07 if ismale else .035, gravity=.8, stiff=1.3)), ('shirt', lambda p, a, ia: cuff_(a) if ia else float(ss(neckz - .035, neckz, p[2])), dict(extra=.045)), ('over', lambda p, a, ia: cuff_(a) if ia else float(ss(neckz - .03, neckz, p[2])), dict(extra={'jacket': .075, 'vest': .02, 'open': .06}[style], stiff={'jacket': 1.8, 'vest': 4., 'open': 1.6}[style]))):
        if name not in by: continue
        o = by[name]; ids = list(o['ids']); FINE[name] = dr.drape(o, [top(P[i], arm[i], bool(isarm[i])) for i in ids], under, body=dr.tree(*under), gap=.0045 if name != 'over' else .007, **kw); sh = FINE[name].copy(); sh.data = sh.data.copy(); S.collection.objects.link(sh); sh.modifiers.new('c', 'COLLISION'); sh.collision.thickness_outer = .004; sh.collision.cloth_friction = 12; under = under + [sh]
    for x in under: bpy.data.objects.remove(x)
    for name in FINE: o = by[name]; mod(o, 'TRIANGULATE'); del o['ids']; del FINE[name]['ids']
    # ------------------------------------------------ extra pieces: measured around the body with rays
    vis = [f for f in np.where(isb)[0]]; bvh_b = BVHTree.FromPolygons([V(p) for p in P], [faces[f] for f in vis if farm[f] <= .3]); ovo = next(o for o in objs if o.name == 'over'); ovr = [e for e in objs if e.name in ('over', 'trousers')]
    def tree(os_): vs, fs = [], []; [(fs.extend([[k + len(vs) for k in p.vertices] for p in o.data.polygons]), vs.extend([x.co.copy() for x in o.data.vertices])) for o in os_]; return BVHTree.FromPolygons(vs, fs)
    ov_ = [f for f in np.where(ov)[0] if farm[f] <= .5]; all_ = sorted({k for f in np.where(ov)[0] for k in faces[f]}); amp_ = {k: j for j, k in enumerate(all_)}; bvh_c = BVHTree.FromPolygons([x.co.copy() for x in ovo.data.vertices], [[amp_[k] for k in faces[f]] for f in ov_])      # torso of the jacket, without the sleeves
    def ring(bvh, c, ang, r0=.42, fall=.004):
        d = V((math.sin(ang), math.cos(ang), 0)); h = bvh.ray_cast(V(c) + d * r0, -d, r0); return (r0 - h[3]) if h[0] is not None else fall
    def wrap(name, zs, cen, off, bvh, n=28, smooth=2, arc=None, fold=lambda a, j: 0, pool=None, close=False, most=9):
        """tube around the body. zs: heights, cen(z): axis, off(a, j): distance to the skin; a = 0 is the front"""
        R = np.array([[ring(bvh, cen(z), 6.28318 * i / n) for i in range(n)] for z in zs])
        for _ in range(smooth): R = np.maximum(R, (np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 2); R[1:-1] = np.maximum(R[1:-1], (R[:-2] + R[2:]) / 2)
        R = np.minimum(R, most); vs = []; fs = []; angs = [6.28318 * i / n for i in range(n)]
        for j, z in enumerate(zs):
            for i, a in enumerate(angs): c = V(cen(z)); e = (a + math.pi) % 6.28318 - math.pi; o_ = off(e, j); dz = 0 if not isinstance(o_, tuple) else o_[1]; o_ = o_ if not isinstance(o_, tuple) else o_[0]; vs.append(c + V((math.sin(a), math.cos(a), 0)) * (R[j, i] + o_ + fold(e, j)) + V((0, 0, dz)))
        for j in range(len(zs) - 1):
            for i in range(n):
                e = (angs[i] + math.pi) % 6.28318 - math.pi
                if arc and not arc(e, j): continue
                k = (i + 1) % n; fs.append([j * n + k, j * n + i, (j + 1) * n + i, (j + 1) * n + k])
        if close: vs.append(sum(vs[-n:], V()) / n + V((0, 0, .002))); fs += [[(len(zs) - 1) * n + (i + 1) % n, (len(zs) - 1) * n + i, len(vs) - 1] for i in range(n)]
        pool = pool if pool is not None else np.where(~isarm[:13380])[0]; o = raw(name, vs, fs, near_weights(vs, pool)); mod(o, 'TRIANGULATE'); return o
    hy = em[1] - .085; hc = lambda z: V((0, hy - .012 * float(ss(em[2] - .06, neckz, z)) - .010, z)); headpool = np.where((fam('head', 'neck_01', 'chest', 'spine') > .6)[:13380])[0]
    if guard:
        top = em[2] - .026; bot = neckz - .015; zs = [bot + (top - bot) * i / 9 for i in range(10)]
        wrap('mask', zs, hc, lambda a, j: ((.008 + .010 * float(ss(4, 0, j)) + (.003 if j < 9 else -.002)), (-.034 * float(ss(1.0, 2.2, abs(a))) if j > 6 else 0)), bvh_b, 30, 3, fold=lambda a, j: .0045 * math.sin(a * 3 + j * 1.9) * (1 if j < 6 else .4) + .003 * math.sin(j * 2.6 + a * 2), pool=headpool)
        if sp['top'] == 'beanie':
            z1 = em[2] + .028; zs = [z1 + (htop + .008 - z1) * t for t in (0, .02, .21, .24, .45, .68, .85, .95, .99)]
            wrap('cap', zs, lambda z: V((0, hy, z)), lambda a, j: ((.007, .0165, .0165, .010, .009, .009, .008, .007, .006)[j], -.058 * float(ss(.9, 2.2, abs(a))) * (1, .97, .64, .58, .2, 0, 0, 0, 0)[j]), bvh_b, 30, 2, pool=headpool, close=True)
        else:
            # hood: a tube that leans back, open at the face
            z1 = neckz - .02; T_ = (0, .12, .24, .36, .48, .58, .67, .75, .82, .88, .93, .97, .995); n = 26; vs = []; fs = []; R_ = []
            for t in T_: z = z1 + (htop + .034 - z1) * t; c = V((0, hy - .016, z)); R_.append([ring(bvh_b, c, 6.28318 * i / 36) for i in range(36)])
            R_ = np.array(R_)
            for _ in range(3): R_ = np.maximum(R_, (np.roll(R_, 1, 1) + np.roll(R_, -1, 1)) / 2); R_[1:-1] = np.maximum(R_[1:-1], (R_[:-2] + R_[2:]) / 2)
            R_ = np.minimum(R_, .118); ra = np.arange(37) * 6.28318 / 36
            for jj, t in enumerate(T_):
                z = z1 + (htop + .034 - z1) * t; c = V((0, hy - .016, z)); am = (.34 + .52 * float(ss(0, .34, t))) * math.sqrt(max(0., 1 - (t / .885) ** 5)) if t < .885 else 0.; row = np.append(R_[jj], R_[jj][0])
                for q in range(n + 1):
                    a = am + (6.28318 - 2 * am) * q / n; e = min(q, n - q); rim = (0, .010, .012, .006)[e] if e < 4 and am > 0 else .004; back = abs((a + math.pi) % 6.28318 - math.pi); rr = float(np.interp(a, ra, row)) + .018 + rim + .028 * float(ss(1.3, 2.7, back)) * (1 - float(ss(.75, 1, t))) + .012 * float(ss(.2, 0, t)) + .005 * math.sin(a * 5 + t * 9) * (1 - t); rr *= 1 if t < .9 else (.86, .60, .22)[jj - 10]
                    vs.append(c + V((math.sin(a), math.cos(a), 0)) * rr)
            for jj in range(len(T_) - 1): fs += [[jj * (n + 1) + q + 1, jj * (n + 1) + q, (jj + 1) * (n + 1) + q, (jj + 1) * (n + 1) + q + 1] for q in range(n)]
            vs.append(sum(vs[-n - 1:], V()) / (n + 1) + V((0, 0, .002))); k0 = (len(T_) - 1) * (n + 1); fs += [[k0 + q + 1, k0 + q, len(vs) - 1] for q in range(n)]
            o = raw('cap', vs, fs, near_weights(vs, headpool)); mod(o, 'WELD', merge_threshold=.0004); mod(o, 'TRIANGULATE')
    if not guard:                # hair: a shell from a drawn hairline to the crown, thin at the edge
        fem_ = key == 'sa'; cz = em[2] + .015; n = 44; T_ = (0, .05, .13, .24, .38, .54, .72, .88); hl = lambda b: float(np.interp(b, (0, .45, .80, 1.02, 1.16, 1.34, 1.80, 2.02, 2.35, 3.15), [em[2] + v for v in ((.066, .062, .046, .016, -.012, .020, .012, -.030, -.062, -.070) if fem_ else (.068, .066, .054, .028, .006, .016, .012, -.022, -.050, -.058))])); az = [6.28318 * i / n for i in range(n)]; vs = []; fs = []; c = V((0, hy, cz)); grid = []
        for a in az:
            b = abs((a + math.pi) % 6.28318 - math.pi); z = hl(b); lo = math.atan2(z - cz, ring(bvh_b, V((0, hy, z)), a)); row = []
            for t in T_:
                f_ = lo + (math.pi / 2 - lo) * t; d = V((math.sin(a) * math.cos(f_), math.cos(a) * math.cos(f_), math.sin(f_))); h = bvh_b.ray_cast(c + d * .4, -d, .4); row.append((.4 - h[3]) if h[0] is not None else .1)
            grid.append(row)
        g_ = np.array(grid)
        for _ in range(12): g_ = np.minimum(g_, (np.roll(g_, 3, 0) + np.roll(g_, -3, 0)) / 2 + .0035)      # the ears do not lift the hair
        for i, a in enumerate(az):
            b = abs((a + math.pi) % 6.28318 - math.pi); z = hl(b); lo = math.atan2(z - cz, ring(bvh_b, V((0, hy, z)), a))
            for j, t in enumerate(T_): f_ = lo + (math.pi / 2 - lo) * t; d = V((math.sin(a) * math.cos(f_), math.cos(a) * math.cos(f_), math.sin(f_))); vs.append(c + d * (g_[i, j] + (-.003, .0045, .0105, .0135, .0150, .0155, .0155, .0155)[j] * (.95 if fem_ else .85) + (.0016 * math.sin(a * 7 + j * 1.3) + .0012 * math.sin(a * 13 - j * 2)) * min(1, j / 2)))
        m_ = len(T_); fs = [[((i + 1) % n) * m_ + j, i * m_ + j, i * m_ + j + 1, ((i + 1) % n) * m_ + j + 1] for i in range(n) for j in range(m_ - 1)]; vs.append(sum((vs[i * m_ + m_ - 1] for i in range(n)), V()) / n + V((0, 0, .003))); fs += [[((i + 1) % n) * m_ + m_ - 1, i * m_ + m_ - 1, len(vs) - 1] for i in range(n)]
        o = raw('cap', vs, fs, near_weights(vs, headpool)); a_ = o.data.color_attributes['Mask'].data
        for i in range(n):
            for j in range(m_): a_[i * m_ + j].color = ((.95, .55, .12, 0, 0, 0, 0, 0)[j], 0, 0, 1)
        mod(o, 'TRIANGULATE')
        if fem_:                 # tied back, low on the head
            z = em[2] + .004; st = V((0, hy, z)) + V((0, -1, 0)) * (ring(bvh_b, V((0, hy, z)), math.pi) + .008); nk = V((0, hy, neckz + .01)) + V((0, -1, 0)) * (ring(bvh_b, V((0, hy, neckz + .01)), math.pi) + .030)
            path = [st + V((0, .012, .002)), st + V((0, -.010, .004)), st + V((0, -.030, -.004)), st + V((0, -.044, -.030)), st + V((.003, -.040, -.066)), nk.lerp(st, .28) + V((.005, -.014, 0)), nk + V((.007, -.008, -.02)), nk + V((.010, -.016, -.060)), nk + V((.012, -.018, -.085))]; rad = (.013, .0125, .020, .024, .025, .023, .019, .012, .003); vs = []; fs = []; k_ = 10
            for i, (p, r_) in enumerate(zip(path, rad)):
                t_ = (path[min(i + 1, 8)] - path[max(i - 1, 0)]).normalized(); u_ = V((1, 0, 0)); w_ = t_.cross(u_).normalized()
                for q in range(k_): e = 6.28318 * q / k_; vs.append(p + (u_ * math.cos(e) * 1.05 + w_ * math.sin(e) * .85) * r_ * (1 + .06 * math.sin(e * 3 + i)))
            fs = [[i * k_ + q, i * k_ + (q + 1) % k_, (i + 1) * k_ + (q + 1) % k_, (i + 1) * k_ + q] for i in range(8) for q in range(k_)]; o = raw('hair', vs, fs, [{'head': 1 - .5 * min(1, max(0, (i // k_ - 4) / 4)), 'neck_01': .5 * min(1, max(0, (i // k_ - 4) / 4))} for i in range(len(vs))]); a_ = o.data.color_attributes['Mask'].data
            for i in range(len(vs)): a_[i].color = ((0, 0, 0, 0, 0, 0, .1, .6, 1)[i // k_], 0, 0, 1)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); mod(o, 'TRIANGULATE')
    if style != 'vest':          # collar standing up around the neck
        zs = [neckz - .012, neckz + .022, neckz + .052] if guard else [neckz + .012, neckz + .034, neckz + .052]; wrap('collar', zs, lambda z: V((0, J['neck_01'][0].y + (.012 if guard else .004), z)), lambda a, j: (.034, .034, .041)[j] if guard else (.014, .011, .013)[j], bvh_b, 26, 3, arc=(None if guard else lambda a, j: abs(a) > .42), pool=headpool, most=(.106 if guard else .080))
    bz = hipz + .075; wrap('gear', [bz - .022, bz + .022], lambda z: V((0, J['hips'][0].y, z)), lambda a, j: .004, tree([next(o for o in objs if o.name == 'trousers')]) if style != 'jacket' else bvh_c, 30, 2, pool=np.where((fam('hips', 'spine_01') > .7)[:13380])[0])
    def box(c, sx, sy, sz, yaw, bone, bev=.010, pitch=0, seg=2):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(x, 'co', V((x.co.x * sx, x.co.y * sy, x.co.z * sz))) for x in bm.verts]; bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=seg, affect='EDGES'); R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X'); vs = [V(c) + R @ x.co for x in bm.verts]; idx = {x: i for i, x in enumerate(bm.verts)}; fs = [[idx[x] for x in f.verts] for f in bm.faces]; bm.free(); return raw('gear', vs, fs, [{bone: 1.}] * len(vs))
    def on(ang, z, bvh, lift, c=None): d = V((math.sin(ang), math.cos(ang), 0)); c = c or V((0, J['chest'][0].y, z)); return c + d * (ring(bvh, c, ang) + lift)
    if guard:
        for a in (-.42, -.02, .40): p = on(a, hipz + .235, bvh_c, .016); box(p, .078, .036, .135, -a * .8, 'spine_02', .012); q = Matrix.Rotation(-a * .8, 3, 'Z'); box(p + q @ V((0, .006, .042)), .083, .040, .058, -a * .8, 'spine_02', .008, 0, 1); box(p + q @ V((0, .027, .020)), .020, .006, .030, -a * .8, 'spine_02', .002, 0, 1)
        for a in (1.35, -1.75): p = on(a, bz - .03, bvh_c, .02, V((0, J['hips'][0].y, bz - .03))); box(p, .095, .045, .12, -a, 'hips', .014); box(p + Matrix.Rotation(-a, 3, 'Z') @ V((0, .006, .036)), .100, .050, .052, -a, 'hips', .008, 0, 1)
        for sg in (-1, 1):                                       # shoulder straps of the chest rig, following the jacket down to its belt
            vs = []; fs = []; n = 13; lo_ = hipz + .245; way = []
            for i in range(n): an = math.pi * i / (n - 1); way.append((sg * (.075 + .02 * math.sin(an)), J['chest'][0].y + .02 + math.cos(an) * .20, neckz - .20 + math.sin(an) * .24, neckz - .22))
            hi_ = neckz - .20; down = [hi_ + (lo_ - hi_) * k / 3 for k in (1, 2, 3)]; way = [(sg * .075, J['chest'][0].y + .30, z, z) for z in down[::-1]] + way + [(sg * .075, J['chest'][0].y - .30, z, z) for z in down]
            for x, y, z, cz_ in way:
                c = V((x, J['chest'][0].y + .01, cz_)); d = (V((x, y, z)) - c).normalized(); h = bvh_c.ray_cast(c + d * .5, -d, .5); q = (h[0] if h[0] is not None else c + d * .15) + d * .006; vs += [q + V((-.019, 0, 0)), q + V((.019, 0, 0))]
            for i in range(len(way) - 1): fs.append([i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1])
            o = raw('gear', vs, fs, near_weights(vs, np.where((fam('chest', 'spine', 'clavicle') > .7)[:13380])[0])); mod(o, 'SOLIDIFY', thickness=.004, offset=0)
        zb = hipz + .235; wrap('gear', [zb - .02, zb + .02], lambda z: V((0, J['chest'][0].y, z)), lambda a, j: .007, bvh_c, 30, 2, pool=np.where((fam('spine') > .7)[:13380])[0])
    if guard:                     # pockets on the thighs
        t_ = dr.tree(FINE['trousers'])
        for sg, sd in ((-1, 'l'), (1, 'r')):
            z = hipz - .27; y = J['thigh_' + sd][0].y - .01; h = t_.ray_cast(V((sg * .6, y, z)), V((-sg, 0, 0)), .6)
            if h[0] is not None: box(h[0] + V((sg * .006, 0, 0)), .125, .024, .155, math.pi / 2, 'thigh_' + sd, .009, 0, 1); box(h[0] + V((sg * .010, 0, .058)), .132, .028, .050, math.pi / 2, 'thigh_' + sd, .007, 0, 1)
    if key == 'gb':               # rucksack with a lid, side pockets and a rolled blanket
        y = on(math.pi, neckz - .20, bvh_c, 0).y; p = V((0, y - .070, neckz - .235)); box(p, .27, .14, .34, 0, 'chest', .040); box(p + V((0, -.006, .150)), .285, .165, .075, 0, 'chest', .030); box(p + V((0, -.082, -.060)), .19, .05, .17, 0, 'chest', .020); box(p + V((0, -.086, .005)), .20, .052, .045, 0, 'chest', .010, 0, 1)
        for sg in (-1, 1): box(p + V((sg * .150, .0, -.07)), .050, .10, .15, 0, 'chest', .018); box(p + V((sg * .062, -.098, .040)), .020, .010, .20, 0, 'chest', .002, 0, 1)
        n = 12; vs = []; fs = []; L_ = (-.205, -.200, -.10, -.09, .09, .10, .200, .205); c = p + V((0, -.006, .232))
        for j, x in enumerate(L_): r_ = (.030, .052, .052, .047, .047, .052, .052, .030)[j]; vs += [c + V((x, r_ * math.cos(6.28318 * i / n), r_ * .92 * math.sin(6.28318 * i / n))) for i in range(n)]
        fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(L_) - 1) for i in range(n)] + [list(range(n))[::-1], list(range((len(L_) - 1) * n, len(L_) * n))]; raw('roll', vs, fs, [{'chest': 1.}] * len(vs))
    if key == 'sb':               # tool pouch
        p = on(1.45, bz - .05, bvh_c, .018, V((0, J['hips'][0].y, bz - .05))); box(p, .11, .05, .13, -1.45, 'hips', .012)
    # one object per material
    for nm in {o.name.split('.')[0] for o in objs}:
        same = [o for o in objs if o.name.split('.')[0] == nm]
        if len(same) > 1:
            bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in same]; bpy.context.view_layer.objects.active = same[0]; bpy.ops.object.join(); objs = [o for o in objs if o not in same[1:]]
    for o in objs: o.data.calc_loop_triangles(); o['tris'] = len(o.data.loop_triangles)
    print(key, {o.name: o['tris'] for o in objs}, 'TOTAL', sum(o['tris'] for o in objs), flush=True)
    # ------------------------------------------------ materials (Cycles, baked afterwards)
    def img(n): i = bpy.data.images.load(D + '/textures/' + n); i.colorspace_settings.name = 'Non-Color'; return i
    class N:
        def __init__(s, name): s.own = name in ('over', 'shirt', 'trousers'); s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links; s.n.clear(); s.tc = s.n.new('ShaderNodeTexCoord'); a = s.n.new('ShaderNodeVertexColor'); a.layer_name = 'Mask'; sp_ = s.n.new('ShaderNodeSeparateColor'); s.l.new(a.outputs[0], sp_.inputs[0]); s.tear, s.dirt, s.sock = sp_.outputs[:3]; z = s.n.new('ShaderNodeSeparateXYZ'); s.l.new(s.tc.outputs['Object'], z.inputs[0]); s.x, s.y, s.z = z.outputs
        def noise(s, sc, det=5, dist=0, st=(1, 1, 1), rough=.55): m = s.n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = st; s.l.new(s.tc.outputs['Object'], m.inputs[0]); t = s.n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; t.inputs['Distortion'].default_value = dist; t.inputs['Roughness'].default_value = rough; s.l.new(m.outputs[0], t.inputs['Vector']); return t.outputs['Fac']
        def rng(s, x, a, b, c=0, d=1): r = s.n.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP' if a < b else 'LINEAR'; s.set(r.inputs['Value'], x); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; r.inputs['To Min'].default_value = c; r.inputs['To Max'].default_value = d; return r.outputs[0]
        def set(s, sock, x):
            if isinstance(x, (int, float)): sock.default_value = x
            elif isinstance(x, tuple): sock.default_value = (*x, 1)
            else: s.l.new(x, sock)
        def math(s, op, a, b=0): m = s.n.new('ShaderNodeMath'); m.operation = op; m.use_clamp = False; s.set(m.inputs[0], a); s.set(m.inputs[1], b); return m.outputs[0]
        def mul(s, *a):
            r = a[0]
            for b in a[1:]: r = s.math('MULTIPLY', r, b)
            return r
        def add(s, a, b): return s.math('ADD', a, b)
        def off(s, a, b): return s.math('ABSOLUTE', s.math('SUBTRACT', a, b))
        def mix(s, f, a, b, mode='MIX'): m = s.n.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode; s.set(m.inputs[0], f); s.set(m.inputs[6], a); s.set(m.inputs[7], b); return m.outputs[2]
        def mask(s, f): t = s.n.new('ShaderNodeTexImage'); t.image = img(f); u = s.n.new('ShaderNodeUVMap'); u.uv_map = 'MH'; s.l.new(u.outputs[0], t.inputs[0]); b = s.n.new('ShaderNodeRGBToBW'); s.l.new(t.outputs[0], b.inputs[0]); return b.outputs[0]
        def ao(s, d): a = s.n.new('ShaderNodeAmbientOcclusion'); a.only_local = s.own; a.inputs['Distance'].default_value = d; a.samples = 8; return a.outputs['AO']
        def bump(s, h, st, d, prev=None): b = s.n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = d; s.l.new(h, b.inputs['Height']); prev and s.l.new(prev, b.inputs['Normal']); return b.outputs[0]
        def shade(s, c, d, lo): return s.mix(1., c, s.mix(s.rng(s.ao(d), .15, .95), lo, (1., 1., 1.)), 'MULTIPLY')
        def done(s, col, rough, alpha=1., nrm=None):
            s.r = {}
            for k, x in (('color', col), ('rough', rough), ('alpha', alpha)): e = s.n.new('ShaderNodeEmission'); s.set(e.inputs[0], x if not isinstance(x, (int, float)) else (x, x, x)); s.r[k] = e.outputs[0]
            d = s.n.new('ShaderNodeBsdfDiffuse'); nrm and s.l.new(nrm, d.inputs['Normal']); s.r['nrm'] = d.outputs[0]; s.o = s.n.new('ShaderNodeOutputMaterial'); s.t = s.n.new('ShaderNodeTexImage'); return s
    mts = {}; tint = lambda c, k: tuple(min(1, x * y) for x, y in zip(c, k)) if isinstance(k, tuple) else tuple(min(1, x * k) for x in c); sk = sp['skin']
    # skin: even base, warmer where the blood is near (nose, cheeks, ears, knuckles), pores, brows, lashes, stubble
    m = N('skin'); ax = m.math('ABSOLUTE', m.x); face = m.rng(m.y, float(em[1] - .06), float(em[1] - .02)); c = m.mix(m.rng(m.noise(7, 5), .35, .65), tint(sk, .90), tint(sk, 1.10)); c = m.mix(m.mul(m.rng(m.noise(60, 6), .45, .7), .20), c, tint(sk, (.86, .70, .66)))
    def spot(x, z, rx, rz): return m.rng(m.add(m.math('POWER', m.math('DIVIDE', m.math('SUBTRACT', ax, x), rx), 2), m.math('POWER', m.math('DIVIDE', m.math('SUBTRACT', m.z, z), rz), 2)), 1., .0)
    red = m.math('MAXIMUM', m.mul(spot(.038, float(em[2] - .040), .028, .024), .60), m.mul(spot(0., float(em[2] - .040), .017, .020), .75)); c = m.mix(m.mul(red, face, .55), c, tint(sk, (1.06, .62, .56))); c = m.mix(m.mul(m.mask('mpfb_ears.jpg'), .45), c, tint(sk, (1.05, .66, .58)))
    c = m.mix(m.mul(m.sock, .34), c, tint(sk, (.66, .50, .50))); c = m.mix(m.mul(m.mask('mpfb_lips.jpg'), .5 if ismale else .8), c, tint(sk, (.86, .46, .46)) if ismale else tint(sk, (.92, .42, .42))); c = m.mix(m.mul(m.mask('mpfb_fingernails.jpg'), .6), c, tint(sk, (1.12, 1.0, .98))); c = m.mix(m.mul(m.mask('mpfb_inside-mouth.jpg'), .9), c, (.12, .03, .03))
    lash = m.mask('mpfb_eyelids.jpg'); edge = m.rng(m.off(lash, .5), .28, .05); c = m.mix(m.mul(edge, m.sock, .85), c, (.025, .016, .012))
    if ismale:                  # stubble, or a short grey beard
        jaw = m.mul(m.rng(m.z, float(em[2] - .036), float(em[2] - .060)), face, m.rng(m.z, float(neckz + .035), float(neckz + .06))); lipz = m.math('SUBTRACT', 1., m.rng(m.mask('mpfb_lips.jpg'), .1, .4)); cheek = m.rng(m.add(m.mul(ax, 1.1), m.mul(m.math('SUBTRACT', m.z, float(em[2])), 1.)), .012, -.024); hairs = m.rng(m.noise(420, 2, 0, (1, 1, .45)), .42, .60); beard = m.mul(jaw, lipz, cheek)
        c = m.mix(m.mul(beard, m.add(m.mul(hairs, .5), .30 if key != 'sb' else .42)), c, (.17, .135, .11) if key == 'sb' else tuple(k * 1.2 + .01 for k in sp['hair']))
    else: beard = 0.; hairs = m.noise(400, 2)
    if key != 'ga':
        yl = m.math('SUBTRACT', m.math('SUBTRACT', float(em[2] + .055), m.mul(m.rng(m.y, float(em[1] - .125), float(em[1] - .055), 1, 0), .088)), m.mul(m.rng(m.y, float(em[1] - .16), float(em[1] - .12), 1, 0), .022)); hl = m.rng(m.add(m.math('SUBTRACT', m.z, yl), m.mul(m.math('SUBTRACT', m.noise(120, 4, 0, (1, 1, .3)), .5), .030)), -.012, .010); hl = m.mul(hl, m.math('SUBTRACT', 1., m.mask('mpfb_ears.jpg'))); c = m.mix(m.mul(hl, .92), c, m.mix(m.rng(m.noise(260, 3, 0, (1, .35, .6)), .3, .7), tint(sp['hair'], .55), tint(sp['hair'], 1.2)))
    bx = m.math('SUBTRACT', ax, float(abs(ec[0][0]))); arch = m.math('SUBTRACT', float(em[2] + (.0205 if ismale else .0235)), m.mul(m.math('POWER', m.math('SUBTRACT', bx, .006), 2), 9.)); th = m.rng(m.math('ABSOLUTE', m.math('SUBTRACT', bx, -.001)), .012, .026, .0040 if ismale else .0030, .0010); brow = m.mul(m.rng(m.math('DIVIDE', m.off(m.z, arch), th), 1.25, .55), m.rng(m.math('ABSOLUTE', bx), .027, .022), face); bh = m.rng(m.noise(300, 3, 0, (.25, 1, 1)), .30, .55); c = m.mix(m.mul(brow, m.add(m.mul(bh, .45), .5)), c, tuple(k * .75 for k in sp['hair']))
    c = m.mix(m.mul(m.rng(m.add(m.noise(9, 7), m.mul(m.rng(m.z, 1.2, .8), .25)), .62, .85), .22), c, (.09, .065, .045)); c = m.shade(c, .03, (.55, .42, .38)); b = m.bump(m.noise(38, 4), .15, .002); b = m.bump(m.noise(620, 2), .28, .0006, b); b = m.bump(brow, .3, .0015, b); ro = m.rng(m.noise(30), .35, .65, .44, .60)
    if guard: gn = m.noise(90, 4); c = m.mix(m.rng(m.dirt, .35, .65), c, m.shade(m.mix(m.rng(m.noise(22, 6), .4, .7), sp['gloves'], tint(sp['gloves'], 2.2)), .02, (.4, .4, .4))); b = m.bump(m.mul(gn, m.dirt), .5, .002, b); ro = m.mix(m.dirt, ro, (.74, .74, .74))
    mts['skin'] = m.done(c, ro, 1., b)
    m = N('eye'); er = np.linalg.norm(P[list(range(VG['helper-l-eye'][0][0], VG['helper-l-eye'][0][1] + 1))] - ec[0], axis=1).max()
    def dist(cn): x = m.n.new('ShaderNodeVectorMath'); x.operation = 'DISTANCE'; m.l.new(m.tc.outputs['Object'], x.inputs[0]); x.inputs[1].default_value = tuple(cn); return x.outputs['Value']
    dd = m.math('MINIMUM', dist(ec[0] + (0, er, 0)), dist(ec[1] + (0, er, 0))); c = m.mix(m.mul(m.rng(m.noise(150, 6, 2), .55, .72), .4), (.62, .58, .53), (.52, .33, .28)); ir = sp['iris']; c = m.mix(m.rng(dd, .0072, .0064), c, m.mix(m.rng(m.noise(420, 2), .35, .65), tint(ir, .7), tint(ir, 1.6))); c = m.mix(m.mul(m.rng(m.off(dd, .0066), .0012, .0), .8), c, tint(ir, .2)); c = m.mix(m.rng(dd, .0031, .0025), c, (.006, .006, .006)); c = m.mix(m.rng(m.z, float(em[2] + .001), float(em[2] + .009), 0, .55), c, (.03, .02, .02)); mts['eye'] = m.done(c, .08)
    def tex(name, col, kind, seed):
        m = N(name); c = col; h2 = None
        if kind == 'plaid':
            def stripe(co_, per, wd, ph=0): return m.rng(m.off(m.math('FRACT', m.add(m.math('DIVIDE', co_, per), 5.3 + ph)), .5), wd + .02, wd)
            sm = m.add(m.x, m.y); dk = (.10, .14, .20); c = m.mix(m.mul(stripe(sm, .062, .14), .55), c, dk); c = m.mix(m.mul(stripe(m.z, .062, .14), .55), c, dk); c = m.mix(m.mul(stripe(m.z, .062, .02, .5), .5), c, (.42, .16, .11)); c = m.mix(m.mul(stripe(sm, .062, .02, .5), .5), c, (.42, .16, .11))
        if kind == 'knit':       # ribs and rows of wool
            rows = m.math('SINE', m.mul(m.z, 620.)); w = m.math('SINE', m.mul(m.math('ARCTAN2', m.x, m.math('SUBTRACT', m.y, float(chy))), 120.)); h2 = m.add(m.mul(rows, .3), m.mul(w, .5)); c = m.mix(m.rng(h2, -.6, .5), tint(c, .72), c)
        if kind == 'quilt': h2 = m.rng(m.off(m.math('FRACT', m.math('DIVIDE', m.z, .075)), .5), .5, .36); c = m.mix(h2, tint(c, .62), c)
        c = m.mix(m.rng(m.noise(5, 8), .34, .66), m.mix(1., c, (.74, .74, .74), 'MULTIPLY'), m.mix(1., c, (1.22, 1.2, 1.16), 'MULTIPLY')); c = m.mix(m.mul(m.rng(m.noise(24, 9), .55, .75), .28), c, tuple(min(1, k * 1.6 + .02) for k in col))
        gr = m.rng(m.add(m.noise(7, 9, .5), m.mul(m.dirt, .26)), .60, .88); c = m.mix(m.mul(gr, .62), c, (.10, .075, .050) if not guard else (.055, .042, .030))
        f1 = m.noise(8, 2, .5, (1, 1, .5)); f2 = m.noise(26, 4, .4, (.8, .8, 1.5)); crease = m.off(f1, .5); b = m.bump(m.rng(crease, .0, .20), .15, .006); b = m.bump(f2, .25, .0035, b); weave = m.noise(520, 1); b = m.bump(weave, .25, .0008, b)
        if h2 is not None: b = m.bump(h2, .5, .003 if kind == 'knit' else .012, b)
        seam = None
        if name in ('over', 'trousers', 'shirt') and kind != 'knit':       # seams on the sides and shoulders, zip and pocket lines
            L_ = []
            if name == 'over' and style == 'jacket': fr = m.rng(m.y, chy + .03, chy + .05); L_.append(m.mul(m.rng(m.off(m.x, .0), .0075, .0045), fr)); [L_.append(m.mul(m.rng(m.off(m.z, zz), .0035, .0015), m.rng(m.off(ax_, .105), .062, .058), fr)) for zz in (float(neckz - .115), float(hipz + .10)) for ax_ in (m.math('ABSOLUTE', m.x),)]
            if name == 'over' and style == 'open': ax_ = m.math('ABSOLUTE', m.x); fr = m.rng(m.y, chy + .02, chy + .04); [L_.append(m.mul(m.rng(m.off(m.z, zz), .004, .002), m.rng(m.off(ax_, .13), .050, .046), fr)) for zz in (float(neckz - .13), float(neckz - .25), float(hipz + .09))]
            if name == 'trousers': ax_ = m.math('ABSOLUTE', m.x); L_.append(m.mul(m.rng(m.off(m.y, float(J['thigh_l'][0].y - .005)), .003, .001), m.rng(ax_, .11, .13))); L_.append(m.mul(m.rng(m.off(m.z, float(kneez + .20)), .0035, .0015), m.rng(ax_, .13, .15))) if ismale else None
            if L_:
                seam = L_[0]
                for x in L_[1:]: seam = m.math('MAXIMUM', seam, x)
                c = m.mix(m.mul(seam, .55), c, tint(col, .35)); b = m.bump(seam, .8, -.003, b)
        c = m.mix(m.rng(crease, .05, .0), c, m.mix(1., c, (.90, .90, .90), 'MULTIPLY')); c = m.shade(c, .06, (.45, .42, .42)); mts[name] = m.done(c, m.rng(m.noise(8), .3, .7, .80, .94), 1., b)
    if style != 'jacket': tex('shirt', sp['shirt'], sp['kind'], 1)
    tex('trousers', sp['trousers'], 'plain', 2); tex('over', sp['over'][0], sp['over'][1], 3)
    if any(o.name == 'collar' for o in objs): tex('collar', tint(sp['over'][0], .9), 'plain', 4)
    m = N('gear'); gc = (.055, .050, .038) if guard else (.13, .075, .040); c = m.mix(m.rng(m.noise(20, 7), .4, .68), gc, tint(gc, 1.9)); c = m.shade(c, .025, (.4, .4, .4)); mts['gear'] = m.done(c, .82, 1., m.bump(m.noise(400, 1), .3, .001, m.bump(m.noise(30, 4), .3, .003)))
    if any(o.name == 'roll' for o in objs): m = N('roll'); an = m.math('ARCTAN2', m.math('SUBTRACT', m.z, float(neckz - .003)), m.y); c = m.mix(m.rng(m.off(m.math('FRACT', m.math('DIVIDE', m.x, .05)), .5), .14, .10), (.105, .088, .062), (.060, .032, .026)); c = m.mix(m.mul(m.rng(m.noise(14, 8), .45, .7), .5), c, (.055, .045, .033)); c = m.shade(c, .03, (.4, .4, .4)); mts['roll'] = m.done(c, .95, 1., m.bump(m.noise(300, 2), .5, .0015, m.bump(m.noise(22, 4, .4, (2.5, 1, 1)), .5, .006)))
    m = N('shoes'); c = m.mix(m.rng(m.noise(18, 8), .4, .68), sp['shoes'], tint(sp['shoes'], 1.9)); c = m.mix(m.rng(m.z, .026, .021), c, (.018, .017, .016)); c = m.mix(m.mul(m.rng(m.noise(11, 8), .5, .75), .55), c, (.10, .078, .052)); lace = m.mul(m.rng(m.off(m.math('FRACT', m.math('DIVIDE', m.z, .016)), .5), .22, .12), m.rng(m.off(m.math('ABSOLUTE', m.x), float(abs(J['foot_l'][0].x) + .008)), .020, .015), m.rng(m.z, .060, .075), m.rng(m.y, float(J['foot_l'][0].y + .02), float(J['foot_l'][0].y + .04))); c = m.mix(m.mul(lace, .7), c, (.09, .07, .05)); c = m.shade(c, .03, (.45, .42, .4)); mts['shoes'] = m.done(c, .62, 1., m.bump(m.noise(40, 6, 1.), .4, .003, m.bump(lace, .6, .003, m.bump(m.rng(m.z, .021, .026), .8, .003))))
    def wool(name, col, rib):
        m = N(name); at = m.math('ARCTAN2', m.x, m.math('SUBTRACT', m.y, float(hy))); r_ = m.math('SINE', m.mul(at, rib)) if rib else m.math('SINE', m.mul(m.z, 700.)); c = m.mix(m.rng(r_, -1, 1), tint(col, .55), tint(col, 1.5)); c = m.mix(m.mul(m.rng(m.noise(16, 8), .5, .75), .4), c, tint(col, 2.2)); c = m.shade(c, .03, (.4, .4, .4)); mts[name] = m.done(c, .95, 1., m.bump(m.noise(300, 2), .4, .001, m.bump(r_, .6, .002, m.bump(m.noise(14, 3, .6, (1, 1, 2)), .5, .008))))
    if guard: wool('mask', sp['mask'], 0); wool('cap', sp['cap'], 74.) if sp['top'] == 'beanie' else tex('cap', sp['cap'], 'plain', 7)
    def hair(name, cap):
        m = N(name); col = sp['hair']; st = m.noise(170 if not cap else 330, 3, .3, (1, 1, .07) if not cap else ((1, .35, .6) if key == 'sb' else (1, .10, .7))); c = m.mix(m.rng(st, .30, .70), tint(col, .45 if key != 'sb' else .66), tint(col, 1.75 if key != 'sb' else 1.36)); c = m.mix(m.mul(m.rng(m.noise(10), .5, .7), .35), c, tint(col, 1.3)); c = m.shade(c, .05, (.42, .40, .40))
        a = m.math('GREATER_THAN', m.noise(100, 4, .3, (1, 1, .08) if not cap else (1, .3, .45)), m.rng(m.tear, .0, 1., .26 if not cap else .0, .66 if not cap else .60)); mts[name] = m.done(c, .52, a, m.bump(st, .8, .003))
    if sp['top'] in ('hair', 'long'): hair('cap', True)
    if sp['top'] == 'long': hair('hair', False)
    for o in objs: o.data.materials.clear(); o.data.materials.append(mts[o.name.split('.')[0]].m)
    for n_, o in FINE.items(): o.data.materials.clear(); o.data.materials.append(mts[n_].m)
    # ------------------------------------------------ one mesh, one atlas; the face gets the most texture
    for o in objs:
        o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; nm = o.name.split('.')[0]
        k = {'skin': 2.3 if not guard else 2.0, 'eye': 2.6, 'shirt': .85, 'over': 1., 'trousers': .8, 'shoes': .85, 'cap': 1.1, 'hair': 1.0, 'mask': 1.4, 'collar': 1., 'gear': .85, 'roll': .7}[nm]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        if nm not in ('skin', 'eye'): bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=0)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        me = o.data; me.calc_loop_triangles(); uv = np.zeros(len(me.loops) * 2, 'f'); me.uv_layers['UVMap'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); tl = np.array([t.loops[:] for t in me.loop_triangles]); a, b, c = uv[tl[:, 0]], uv[tl[:, 1]], uv[tl[:, 2]]; au = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])).sum() / 2; ar = sum(t.area for t in me.loop_triangles); me.uv_layers['UVMap'].data.foreach_set('uv', (uv * k * math.sqrt(ar / au)).ravel())
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); O = objs[0]; O.name = 'Person'; O.data.name = 'Person'
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.002, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); log('packed')
    S.render.engine = 'CYCLES'; S.cycles.use_denoising = False; S.world = bpy.data.worlds.new('w'); S.render.bake.use_pass_direct = False; dr.gpu(); lows = dr.garment_lows(O, FINE); bake = lambda kind, pas, spp: dr.bake(O, lows, FINE, mts, SIZE, kind, pas, spp, log)
    col = bake('EMIT', 'color', 16); al = bake('EMIT', 'alpha', 4)[..., :1]; ro = bake('EMIT', 'rough', 2); nr = bake('NORMAL', 'normal', 12); [bpy.data.objects.remove(x) for x in [*lows.values(), *FINE.values()]]; bpy.ops.object.select_all(action='DESELECT'); O.select_set(True); bpy.context.view_layer.objects.active = O
    np.savez_compressed(os.path.join(HERE, 'build', FILE[key] + '.npz'), c=np.concatenate([col[..., :3], al], -1).astype('f2'), n=np.concatenate([nr[..., :2], ro[..., :1]], -1).astype('f2'))
    O.data.uv_layers.remove(O.data.uv_layers['MH']); O.data.color_attributes.remove(O.data.color_attributes['Mask']); O.data.materials.clear(); O.data.materials.append(bpy.data.materials.new(FILE[key])); O.data.polygons.foreach_set('material_index', [0] * len(O.data.polygons))
    bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); md = O.modifiers.new('Armature', 'ARMATURE'); md.object = ao; O.parent = ao
    animate(ao, key); O.data.calc_loop_triangles(); log(key, 'tris', len(O.data.loop_triangles)); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'build', FILE[key] + '.blend')); finish(ao, key)
GAME = {a + s: b + s for s in ('_l', '_r') for a, b in (('upperarm', 'arm'), ('lowerarm', 'forearm'), ('thigh', 'leg'), ('calf', 'shin'))}
def finish(ao, key):
    for a, b in GAME.items(): ao.data.bones[a].name = b
    ao.data.pose_position = 'POSE'; bpy.ops.export_scene.gltf(filepath=os.path.join(MD, FILE[key] + '.glb'), export_format='GLB', export_yup=True, export_animations=True, export_animation_mode='ACTIONS', export_image_format='NONE', export_vertex_color='NAME', export_vertex_color_name='Color', export_active_vertex_color_when_no_material=False, export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False, export_rest_position_armature=True)
def reanimate(key):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'build', FILE[key] + '.blend')); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); ao = bpy.data.objects['Skeleton']
    for n in ('Weapon', 'Muzzle'):
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    for t in list(ao.animation_data.nla_tracks): ao.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    animate(ao, key); bpy.ops.wm.save_mainfile(); finish(ao, key)
# ------------------------------------------------ simple rifle, muzzle along +Y, origin at the grip
def rifle():
    me = bpy.data.meshes.new('Weapon'); bm = bmesh.new(); cl = bm.loops.layers.float_color.new('Color'); W_, M_, K_ = (.20, .095, .045, 1), (.055, .055, .058, 1), (.028, .027, .026, 1); q = random.Random(4)
    def paint(fs, c):
        for f in fs:
            k = q.uniform(.85, 1.15)
            for l in f.loops: l[cl] = (c[0] * k, c[1] * k, c[2] * k, 1)
            f.smooth = False
    def tube(y0, y1, z, r, c, seg=8, r1=None):
        a = [bm.verts.new((r * math.cos(6.2832 * i / seg), y0, z + r * math.sin(6.2832 * i / seg))) for i in range(seg)]; r1 = r1 or r; b = [bm.verts.new((r1 * math.cos(6.2832 * i / seg), y1, z + r1 * math.sin(6.2832 * i / seg))) for i in range(seg)]; F = [bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg])) for i in range(seg)] + [bm.faces.new(a), bm.faces.new(b[::-1])]; paint(F, c); [setattr(f, 'smooth', True) for f in F[:seg]]
    def prism(prof, w, c, x=0, bev=.004):
        """side profile (y, z), w wide"""
        t = bmesh.new(); f = t.faces.new([t.verts.new((-w / 2, y, z)) for y, z in prof]); r = bmesh.ops.extrude_face_region(t, geom=[f]); bmesh.ops.translate(t, vec=(w, 0, 0), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(t, faces=t.faces); bev and bmesh.ops.bevel(t, geom=list(t.edges), offset=bev, segments=1, affect='EDGES'); m = {}
        for v in t.verts: m[v] = bm.verts.new(v.co + V((x, 0, 0)))
        F = [bm.faces.new([m[v] for v in f.verts]) for f in t.faces]; paint(F, c); t.free()
    prism([(-.37, -.075), (-.37, .045), (-.12, .055), (-.02, .045), (.02, .02), (-.03, -.005), (-.14, -.01)], .036, W_, bev=.009)      # stock
    prism([(-.045, -.10), (.0, -.105), (.045, .01), (-.02, .02)], .030, W_, bev=.008)                                                 # grip
    prism([(-.06, .035), (-.06, .078), (.0, .088), (.21, .088), (.23, .075), (.23, .022), (.02, .018)], .040, M_)                      # receiver
    prism([(.215, .024), (.215, .070), (.47, .064), (.47, .034), (.36, .022)], .044, W_, bev=.009)                                    # fore-end
    tube(.22, .72, .060, .0095, M_); tube(.70, .78, .060, .014, K_); tube(.47, .60, .040, .006, M_, 6); prism([(.10, .02), (.165, .02), (.185, -.115), (.135, -.13), (.115, -.06)], .024, K_)    # barrel, gas tube, magazine
    prism([(.055, .015), (.10, .015), (.095, -.022), (.05, -.022)], .008, K_, bev=0); prism([(.665, .065), (.685, .065), (.68, .112), (.672, .112)], .006, K_, bev=0); prism([(.16, .085), (.20, .085), (.20, .108), (.165, .104)], .022, K_, bev=0); tube(.02, .11, .07, .006, M_, 6); prism([(.05, .062), (.065, .062), (.065, .074), (.05, .074)], .03, M_, .030, 0)
    a, b = V((.021, .40, .03)), V((.021, -.30, -.02)); prev = None                                                                       # sling
    for i in range(11):
        t = i / 10; p = a.lerp(b, t) - V((0, 0, .20 * 4 * t * (1 - t) * .6)); vs = [bm.verts.new(p + V((e, 0, 0))) for e in (-.0, .004)] ; u = [bm.verts.new(p + V((e, 0, .022))) for e in (-.0, .004)]
        if prev: paint([bm.faces.new((prev[0][1], vs[1], u[1], prev[1][1])), bm.faces.new((vs[0], prev[0][0], prev[1][0], u[0]))], (.06, .055, .04, 1))
        prev = (vs, u)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.color_attributes.active_color = me.color_attributes['Color']; me.materials.append(bpy.data.materials.get('gun') or bpy.data.materials.new('gun')); o = bpy.data.objects.new('Weapon', me); bpy.context.scene.collection.objects.link(o); mz = bpy.data.objects.new('Muzzle', None); bpy.context.scene.collection.objects.link(mz); mz.parent = o; mz.location = (0, .79, .060); return o
# ------------------------------------------------ animation
SHORT = []
def animate(ao, key):
    J = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in ao.data.bones}; B = {b.name: b.matrix_local.to_3x3() for b in ao.data.bones}; par = {b.name: b.parent.name if b.parent else None for b in ao.data.bones}; names = [b.name for b in ao.data.bones]; hd = {n: J[n][0] for n in names}; rd = {n: (J[n][1] - J[n][0]).normalized() for n in names}; fem = key == 'sa'
    LT = (hd['calf_l'] - hd['thigh_l']).length; LC = (hd['foot_l'] - hd['calf_l']).length; LU = (hd['lowerarm_l'] - hd['upperarm_l']).length; LF = (hd['hand_l'] - hd['lowerarm_l']).length; HZ = hd['hips'].z; ANK = hd['foot_l'].z; H_ = HZ / .96
    for n in 'lr': rd['thigh_' + n] = (hd['calf_' + n] - hd['thigh_' + n]).normalized(); rd['calf_' + n] = (hd['foot_' + n] - hd['calf_' + n]).normalized(); rd['upperarm_' + n] = (hd['lowerarm_' + n] - hd['upperarm_' + n]).normalized(); rd['lowerarm_' + n] = (hd['hand_' + n] - hd['lowerarm_' + n]).normalized()
    E = lambda x=0, y=0, z=0: (Q((0, 0, 1), math.radians(z)) @ Q((0, 1, 0), math.radians(y)) @ Q((1, 0, 0), math.radians(x))); D3 = lambda a, b, c: Matrix((a, b, c)).transposed()
    for n in names: ao.pose.bones[n].rotation_mode = 'QUATERNION'
    rng = random.Random(3); fj = {n: rng.uniform(.9, 1.1) for n in names}; PALM = {}; HD = {}
    for s in 'lr': a = hd['index_01_' + s] - hd['hand_' + s]; b = hd['pinky_01_' + s] - hd['hand_' + s]; n = a.cross(b).normalized(); PALM[s] = n if (n.x > 0) == (s == 'l') else -n; HD[s] = (hd['middle_01_' + s] - hd['hand_' + s]).normalized(); PALM[s] = (PALM[s] - HD[s] * PALM[s].dot(HD[s])).normalized()
    # how the right hand holds the rifle, in the rest pose: barrel along the hand, tipped towards the thumb
    th = (hd['index_01_r'] - hd['pinky_01_r']); th = (th - HD['r'] * th.dot(HD['r'])).normalized(); tip = math.radians(28); fwd = (HD['r'] * math.cos(tip) + th * math.sin(tip)).normalized(); up = (th * math.cos(tip) - HD['r'] * math.sin(tip)).normalized(); side = fwd.cross(up).normalized(); W0 = D3(side, fwd, up); G0 = hd['hand_r'] + HD['r'] * .075 + PALM['r'] * .030; GL_ = HD['l'] * .080 + PALM['l'] * .030
    ao.data.pose_position = 'REST'; w = rifle(); w.parent = ao; w.parent_type = 'BONE'; w.parent_bone = 'hand_r'; bpy.context.view_layer.update(); w.matrix_world = ao.matrix_world @ (Matrix.Translation(G0 + up * .035) @ W0.to_4x4()); ao.data.pose_position = 'POSE'
    def ik(p, G, q, n, s, target, pole, l0, l1, kk):
        h = p['_pos'][n]; d = target - h; d.length > l0 + l1 + .01 and n.startswith('upper') and SHORT.append(round(d.length - l0 - l1, 3)); L = max(min(d.length, (l0 + l1) * .998), abs(l0 - l1) + .02); u = d.normalized(); ca = max(-1, min(1, (l0 * l0 + L * L - l1 * l1) / (2 * l0 * L))); pole = V(pole); pole = (pole - u * pole.dot(u)).normalized(); k = h + u * l0 * ca + pole * l0 * math.sqrt(1 - ca * ca); p[kk] = (k, h + u * L); return G[q].inverted() @ ((G[q] @ rd[n]).rotation_difference((k - h).normalized()) @ G[q])
    def solve(p):
        """p: hips offset and turn, bends per bone (degrees, armature axes), arm directions or `gun` (grip, forward, up), ankle targets"""
        G = {}; pos = {}; R = {}; p['_pos'] = pos; HG = {}; WR = {}
        def put(n, r): q = par[n]; R[n] = r; G[n] = (G[q] @ r) if q else r
        def place(n): q = par[n]; pos[n] = pos[q] + G[q] @ (hd[n] - hd[q]) if q else hd[n] + V(p['hips'][0])
        def frames():
            """hand targets that follow from the rifle; the chest is known by now"""
            C, base = (G['chest'], pos['chest']) if p.get('gunspace', 'chest') == 'chest' else (Q(), V())
            if 'gun' in p:
                g_, f_, u_ = p['gun']; g_ = base + C @ V(g_); f_ = (C @ V(f_)).normalized(); u_ = C @ V(u_); u_ = (u_ - f_ * u_.dot(f_)).normalized(); M_ = D3(f_.cross(u_), f_, u_); HG['r'] = (M_ @ W0.inverted()).to_quaternion(); WR['r'] = g_ - HG['r'] @ (G0 - hd['hand_r'])
                if p.get('support', 1): sp_ = g_ + f_ * p.get('fore', .30) - u_ * .004 - f_.cross(u_) * .012; hdir = (f_ * .55 + f_.cross(u_) * .75 + u_ * .16).normalized(); pn = u_ + f_.cross(u_) * .10; pn = (pn - hdir * pn.dot(hdir)).normalized(); HG['l'] = (D3(pn, hdir, pn.cross(hdir)) @ D3(PALM['l'], HD['l'], PALM['l'].cross(HD['l'])).inverted()).to_quaternion(); WR['l'] = sp_ - HG['l'] @ GL_
            for s in 'lr':
                if 'wrist_' + s in p: WR[s] = V(p['wrist_' + s]) if p.get('gunspace') == 'world' or p.get('wristspace') == 'world' else base + C @ V(p['wrist_' + s])
        for n in names:
            q = par[n]; place(n); s = n[-1]
            if n == 'hips': put(n, E(*p['hips'][1])); continue
            if n.startswith('upperarm') and not HG and not WR: frames()
            if n.startswith('upperarm') and s in WR: put(n, ik(p, G, q, n, s, WR[s], p.get('elbow_' + s, (-.8 if s == 'l' else .8, -.25, -1)), LU, LF, '_a' + s))
            elif n.startswith('lowerarm') and s in WR: k, a = p['_a' + s]; r = (G[q] @ rd[n]).rotation_difference((a - k).normalized()) @ G[q]; put(n, G[q].inverted() @ r)
            elif n.startswith('hand') and s in HG: put(n, G[q].inverted() @ HG[s])
            elif n in ('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r') and n in p:
                cur = G[q] @ rd[n]; tg = V(p[n]).normalized(); g_ = cur.rotation_difference(tg) @ G[q]
                if n + '_roll' in p: g_ = Q(tg, math.radians(p[n + '_roll'])) @ g_
                put(n, G[q].inverted() @ g_)
            elif n.startswith('thigh') and 'foot_' + s in p: put(n, ik(p, G, q, n, s, V(p['foot_' + s][0]), p.get('pole_' + s, ((-.12 if s == 'l' else .12), 1, .1)), LT, LC, '_k' + s))
            elif n.startswith('calf') and '_k' + s in p: k, a = p['_k' + s]; put(n, G[q].inverted() @ ((G[q] @ rd[n]).rotation_difference((a - k).normalized()) @ G[q]))
            elif n.startswith('foot') and n in p: put(n, G[q].inverted() @ E(*p[n][1]))
            elif n[:4] in ('inde', 'midd', 'ring', 'pink', 'thum'):
                c = p.get('curl_' + s, p.get('curl', 22)) * fj[n] * (.75 if '_01' in n else 1.); c *= .55 if n[:4] == 'inde' and s == 'r' and 'gun' in p else 1; ax = rd[n].cross(PALM[s]).normalized(); put(n, Q(ax, math.radians(c * (.45 if n[:4] == 'thum' else 1))))
            else: put(n, E(*p.get(n, (0, 0, 0))))
        return R
    def action(name, frames, fn, step=2):
        SHORT.clear()
        a = bpy.data.actions.new(name); ao.animation_data_create(); ao.animation_data.action = a; prev = {}
        for f in sorted(set(list(range(0, frames + 1, step)) + [frames])):
            p = fn(f / frames); R = solve(p)
            for n in names:
                pb = ao.pose.bones[n]; b = B[n]; q = (b.inverted() @ R[n].to_matrix() @ b).to_quaternion()
                if n in prev and prev[n].dot(q) < 0: q.negate()
                prev[n] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
                if n == 'hips': pb.location = b.inverted() @ V(p['hips'][0]); pb.keyframe_insert('location', frame=f)
        SHORT and print('   ', name, 'arm too short by', max(SHORT), 'in', len(SHORT)); a.use_fake_user = True; tr = ao.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, a); tr.mute = True; ao.animation_data.action = None
    sn = lambda t, k=1, ph=0: math.sin(2 * math.pi * (k * t + ph)); FX = {'l': hd['foot_l'].x * (.80 if not fem else .72), 'r': hd['foot_r'].x * (.80 if not fem else .72)}; FY = hd['foot_l'].y; kf = lambda t, *K: next((a[1] + (b[1] - a[1]) * float(ss(a[0], b[0], t)) for a, b in zip(K, K[1:]) if t <= b[0]), K[-1][1]); mixv = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
    def torso(p, bend=0, twist=0, breath=0, side=0):
        p['spine_01'] = (-bend * .30, side * .4, twist * .25); p['spine_02'] = (-bend * .35 + breath * .5, side * .3, twist * .35); p['chest'] = (-bend * .35 + breath, side * .3, twist * .40); p['neck_01'] = (bend * .30 - breath * .5, -side * .4, -twist * .3); p['head'] = (bend * .45 - breath * .5, -side * .5, -twist * .5)
    # rifle positions relative to the chest bone (which sits between the shoulder blades)
    CH = hd['chest']; low = dict(gun=((.150, .165, -.150), (-.74, .55, -.24), (-.18, .30, .93))); ready = dict(gun=((.125, .17, -.13), (-.50, .72, .28), (-.35, -.2, .92)))
    def carry(p, t, k=1.): g_, f_, u_ = low['gun']; p['gun'] = (tuple(V(g_) + V((.004 * sn(t, 1, .1), 0, .007 * k * sn(t, 2, .15)))), f_, u_); p['fore'] = .30; p['curl_r'] = 48; p['curl_l'] = 58; p['elbow_r'] = (.85, -.55, -1); p['elbow_l'] = (-.8, -.2, -1)
    def stand(p, wide=1., turn=0): p['foot_l'] = ((FX['l'] * wide - .01, FY + .06, ANK), (0, 0, 10)); p['foot_r'] = ((FX['r'] * wide + .02, FY - .07, ANK), (0, 0, -18))
    def idle(t):
        sw = sn(t, 1, .05); p = {'hips': ((.016 * sw + .012, -.008, -.012 + .002 * sn(t, 2)), (0, 1.6 * sw, -4 + 1.2 * sn(t, 1, .3)))}; torso(p, 3, 5, .9 * sn(t, 3, .1), -1.2 * sw); carry(p, t, .5); p['head'] = (p['head'][0] - 1 + 1.5 * sn(t, 2, .2), p['head'][1], p['head'][2] + 9 * sn(t, 1, .12)); stand(p); return p
    def look_around(t):
        a = kf(t, (0, 0), (.16, 1), (.34, 1), (.52, -1), (.72, -1), (.90, 0), (1, 0)); up_ = kf(t, (0, 0), (.40, 0), (.55, 1), (.70, 1), (.88, 0), (1, 0)); p = {'hips': ((.012 - .02 * a, -.008, -.014), (0, -1.5 * a, -4 + 9 * a))}; torso(p, 2 - 3 * up_, 5 + 24 * a, .8 * sn(t, 3)); carry(p, t, .5); p['head'] = (p['head'][0] + 3 * up_, 3 * a, p['head'][2] + 40 * a); p['neck_01'] = (p['neck_01'][0], 0, p['neck_01'][2] + 14 * a); stand(p); return p
    def gait(p, t, stride, lift, duty, toe=1., fwd_=.0):
        for s, ph in (('l', 0), ('r', .5)):
            u = (t + ph) % 1
            if u < duty: k = u / duty; y = stride * (.5 - k); h = .055 * float(ss(.62, 1, k)) * toe; pit = 16 * toe * (1 - float(ss(0, .16, k))) - 32 * toe * float(ss(.60, 1, k))
            else: k = (u - duty) / (1 - duty); e = k * k * (3 - 2 * k); y = stride * (-.5 + e); h = lift * math.sin(math.pi * k) + .055 * toe * (1 - k) ** 2; pit = -32 * toe * (1 - k) ** 1.4 + 16 * toe * k * k
            p['foot_' + s] = ((FX[s] * .72, FY + y + .01 + fwd_, ANK + h), (pit, 0, 5 if s == 'l' else -6)); p['pole_' + s] = ((-.06 if s == 'l' else .06), 1, .1)
    def walk(t): p = {'hips': ((-.018 * sn(t, 1, .03), 0, -.022 + .013 * sn(t, 2, -.05)), (-2, 2.8 * sn(t, 1, .02), 6 * sn(t, 1, .27)))}; torso(p, 4, 4 - 9 * sn(t, 1, .27), .3); carry(p, t, 1.4); gait(p, t, .74 * H_, .075, .60); return p
    def run(t):
        p = {'hips': ((-.014 * sn(t, 1, .03), .04, -.055 + .030 * sn(t, 2, .10)), (-9, 3 * sn(t, 1, .02), 9 * sn(t, 1, .27)))}; torso(p, 13, 4 - 15 * sn(t, 1, .27), .3); g_, f_, u_ = ready['gun']; p['gun'] = (tuple(V(g_) + V((.012 * sn(t, 1, .2), 0, .016 * sn(t, 2, .2)))), f_, u_); p['curl_r'] = 48; p['curl_l'] = 46; p['fore'] = .29; p['elbow_r'] = (.9, -.6, -1); gait(p, t, 1.16 * H_, .22, .38, 1.15, -.03); p['head'] = (p['head'][0] + 6, 0, p['head'][2]); return p
    def aim(t, kick=0):
        p = {'hips': ((.0, -.03 * kick, -.030), (-3 + 1.2 * kick, 0, -30))}; torso(p, 7 - 3.5 * kick, 6, .5 * sn(t, 1)); p['gunspace'] = 'world'; s_ = V((.105, CH.y + .245 - .035 * kick, CH.z + .155 * H_ + .003 * sn(t, 1))); p['gun'] = (tuple(s_), (-.02, 1, .012 + .035 * kick), (0, 0, 1)); p['fore'] = .27; p['curl_r'] = 48; p['curl_l'] = 48; p['elbow_r'] = (1, -.35, -.75); p['elbow_l'] = (-.45, .1, -1); p['clavicle_r'] = (0, -10, 14); p['clavicle_l'] = (0, 6, -10)
        p['head'] = (3, 10, 18); p['neck_01'] = (-2, 7, 10); p['foot_l'] = ((FX['l'] * 1.05 - .02, FY + .17, ANK), (0, 0, 2)); p['foot_r'] = ((FX['r'] * 1.3 + .03, FY - .20, ANK), (0, 0, -42)); p['pole_r'] = (.5, 1, .1); return p
    def shoot(t): return aim(0, kf(t, (0, 0), (.10, 1), (.35, .35), (1, 0)))
    def hit(t):
        a = kf(t, (0, 0), (.18, 1), (.45, .55), (1, 0)); p = idle(0); p['hips'] = ((.03 * a, -.08 * a, -.012 - .06 * a), (5 * a, 0, -4 - 12 * a)); torso(p, 3 + 20 * a, 5 - 22 * a, 0, 6 * a); p['head'] = (p['head'][0] - 16 * a, -8 * a, p['head'][2] + 10 * a); g_, f_, u_ = low['gun']; p['gun'] = (tuple(V(g_) + V((.0, -.02, .0)) * a), mixv(f_, (-.6, .55, -.45), a), u_); p['foot_r'] = ((FX['r'] + .02, FY - .07 - .13 * a, ANK), (0, 0, -18)); return p
    def seat(p, t, hz, back): p['hips'] = ((0, -back, hz - HZ + .002 * sn(t, 2)), (6, 0, 0))
    def idle_sit(t):
        # on a log 0.43 m high that stands just behind the origin; elbows near the knees, rifle over the thighs
        sw = sn(t, 1, .1); p = {}; seat(p, t, .545, .34); torso(p, 24, 3 * sw, 1.0 * sn(t, 3)); p['head'] = (p['head'][0] - 7 + 3 * sn(t, 1, .3), 0, 14 * sn(t, 1, .1)); p['gunspace'] = 'world'; p['gun'] = ((.17, .09, .70), (-.96, .25, .10), (0, .45, .9)); p['fore'] = .28; p['curl_r'] = 46; p['curl_l'] = 44; p['elbow_r'] = (1, -.6, -.5); p['elbow_l'] = (-1, -.6, -.5)
        for s, sg in (('l', -1), ('r', 1)): p['foot_' + s] = ((sg * (.15 if s == 'l' else .17), .17 + (.05 if s == 'l' else -.02), ANK), (0, 0, -sg * 12)); p['pole_' + s] = (sg * .30, 1, .8)
        return p
    def down_base(t):
        """on the ground: right leg stretched out and hurt, left knee up, leaning back on the left hand"""
        p = {'hips': ((0, -.12, .115 - HZ), (22, 0, 6))}; torso(p, -2, 6, 1.6 * sn(t, 4), -3); p['gunspace'] = 'world'; p['foot_r'] = ((.20, FY + .62 * H_, ANK * .72), (32, 0, -34)); p['pole_r'] = (.45, .2, 1); p['foot_l'] = ((-.16, FY + .24 * H_, ANK), (0, 0, 14)); p['pole_l'] = (-.30, .5, 1); p['curl_l'] = 14; p['wrist_l'] = (-.34, -.43, .075); p['elbow_l'] = (-1, -.6, .2); p['hand_l'] = (60, 0, 0); p['support'] = 0
        p['gun'] = ((.33, .06, .185), (.10, 1, -.17), (1, -.1, .12)); p['curl_r'] = 44; p['elbow_r'] = (1, -.5, .2); return p
    def down_idle(t): p = down_base(t); p['head'] = (-10 + 5 * sn(t, 2, .2), 5 * sn(t), 16 * sn(t, 1, .15)); p['neck_01'] = (-6, 0, 6 * sn(t, 1, .1)); return p
    def down_call(t):
        p = down_base(t); a = kf(t, (0, .75), (.15, 1), (.85, 1), (1, .75)); wv = sn(t, 3); torso(p, -10, 8 + 3 * wv, 0, 5); p['gunspace'] = 'world'; p['wrist_l'] = (-.29 + .15 * wv, -.20, .93 * H_ + .02 * a); p['elbow_l'] = (-1, -.2, .1); p['hand_l'] = (0, 24 * wv, 0); p['curl_l'] = 9; p['head'] = (12, 4 * wv, 10); p['neck_01'] = (6, 0, 6); return p
    def die(t):
        # legs give way, he turns and falls on his back; the rifle stays in the right hand and ends flat on the ground
        kn = kf(t, (0, 0), (.34, 1), (1, 1)); fa = kf(t, (0, 0), (.22, .04), (.62, 1), (1, 1)); bo = .030 * math.exp(-max(t - .62, 0) * 14) * math.sin(max(t - .62, 0) * 26) * (t > .62); z = -.012 + (.42 - HZ) * kn; z = z + ((.115 - HZ) - z) * fa + bo; p = {'hips': ((.05 * fa, -.10 * kn - .30 * fa, z), (-4 * kn * (1 - fa) + 86 * fa, 0, -4 + 26 * fa))}
        torso(p, 3 + 20 * kn * (1 - fa) - 4 * fa, 5 * (1 - fa) + 8 * fa, 0, 6 * kn * (1 - fa)); p['neck_01'] = (-8 * kn * (1 - fa) + 4 * fa, 0, 10 * fa); p['head'] = (-14 * kn * (1 - fa) + 6 * fa, 6 * fa, 38 * fa); g_, f_, u_ = low['gun']; p['gunspace'] = 'world'; yo = Q((0, 0, 1), math.radians(-4)); st = CH + V(p['hips'][0]) + V(g_) + V((0, .05, -.03)) * kn; en = V((.46, -.60 - .12, .040)); k = float(ss(.18, .60, t)); p['gun'] = (tuple(st.lerp(en, k) + V((0, 0, .16 * math.sin(math.pi * k)))), mixv(f_, (.55, .84, .0), k), mixv(u_, (.84, -.55, .10), k)); p['support'] = 1 if t < .10 else 0; p['elbow_r'] = (1, -.4, -.4 + .5 * fa); p['curl_r'] = 48 - 10 * fa
        if t >= .10: a0 = V((CH.x - .10, CH.y + .30, CH.z - .28)) + V(p['hips'][0]) * .9; p['wrist_l'] = tuple(a0.lerp(V((-.52, -1.05, .055)), fa) + V((-.18, .05, .10)) * math.sin(math.pi * fa)); p['elbow_l'] = (-1, .1, -.6 + .7 * fa); p['curl_l'] = 46 - 22 * fa; p['hand_l'] = (0, 0, 0)
        yb = p['hips'][0][1]
        for s, fy, sg in (('l', .06, -1), ('r', -.07, 1)): st = V((FX[s], FY + fy, ANK)); en = V((sg * (.17 if s == 'l' else .30), yb + (LT + LC) * (.985 if s == 'r' else .80), ANK * .80)); p['foot_' + s] = (tuple(st.lerp(en, fa) + V((0, 0, .05 * math.sin(math.pi * fa)))), (38 * fa, 0, -sg * (14 + 34 * fa))); p['pole_' + s] = (sg * (.12 + .6 * fa), 1 - .6 * fa, .1 + .9 * fa)
        return p
    for a in (('idle', 150, idle, 5), ('idle_sit', 180, idle_sit, 6), ('walk', 32, walk), ('run', 20, run, 1), ('aim', 90, aim, 6), ('shoot', 14, shoot, 1), ('hit', 16, hit), ('die', 42, die), ('look_around', 150, look_around, 3), ('down_idle', 120, down_idle, 4), ('down_call', 60, down_call)): action(*a)
for k in WHICH: reanimate(k) if '--anim' in sys.argv else build(k)
