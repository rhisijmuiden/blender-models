"""Cowboy on horseback and draft horse in harness for Longhorn Legacy: shape, mesh levels, skeleton, animations, textures, .glb.

    blender --background --python scripts/frontier-ranch/horse.py -- WORKFOLDER rider|draft [stage ...]

Stages, in order: field mesh rig paint export pictures (none given = all). Each stage keeps its result in
WORKFOLDER/rider or WORKFOLDER/draft, so a later stage can be run again on its own. WORKFOLDER must be an absolute path.
"""
import json, os, sys, time
import numpy as np, bpy
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import horse_shape as HS, rider_shape as RS, rider_parts as RP
from horse_field import V, Field, Grid, Skin, polygons, smooth
from horse_shape import HA, HN, head, head_coords
from horse_tris import Simplifier, clean, cut

LEVELS = {'': (20000, 4096), '-medium': (4500, 1024), '-low': (1200, 512), '-far': (350, 256)}            # triangles, texture size
SCALE = {'rider': 1., 'draft': 1.12}                                 # the draft horse is made larger at the end
HEAD_BOX = ((-.012, .82, 1.13), (.24, 1.46, 1.90))
SCULPTS = ('blanket', 'saddle', 'shirt', 'vest', 'legs', 'boots', 'gloves', 'face', 'bandana', 'stirrup', 'bedroll', 'holster')
unit = lambda n: n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
log = lambda *a: print(*a, flush=True)


# ------------------------------------------------------------------ field
def save_field(work, name, s): np.savez(f'{work}/field_{name}.npz', D=s.D.astype('f4'), lo=s.lo, h=s.h)
def load_field(work, name): q = np.load(f'{work}/field_{name}.npz'); return Grid(q['D'], q['lo'], q['h'], float(q['lo'][0]) <= 0)
def horse_skin(work): return Skin([load_field(work, 'body'), load_field(work, 'head')])


def field(work, kind, only=None):
    stock = 'stock' if kind == 'rider' else 'draft'
    if not only or 'body' in only: s = HS.build(stock, step=.003); save_field(work, 'body', s); log('body', s.D.shape); s = HS.build(stock, lo=HEAD_BOX[0], hi=HEAD_BOX[1], step=.0016); save_field(work, 'head', s); log('head', s.D.shape)
    if kind != 'rider': return
    hg = load_field(work, 'body')
    for n in SCULPTS:
        if only and n not in only: continue
        t = time.time(); s = RS.legs(hg, [hg, load_field(work, 'blanket'), load_field(work, 'saddle')]) if n == 'legs' else getattr(RS, n)(hg); save_field(work, n, s); log(n, s.D.shape, round(time.time() - t, 1))


# ------------------------------------------------------------------ mesh: sculpted parts
class Half:
    """triangles of one part with an island name per triangle"""
    def __init__(s, g, dense):
        P, F = polygons(g.D, g.lo, g.h, g.mirror); me = bpy.data.meshes.new('high'); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new('high', me); bpy.context.scene.collection.objects.link(o)
        if len(F) > dense: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = dense / len(F); m.use_collapse_triangulate = True
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(e.vertices); X = np.empty(n * 3, 'f4'); e.vertices.foreach_get('co', X); e.calc_loop_triangles(); T = np.empty(len(e.loop_triangles) * 3, 'i4'); e.loop_triangles.foreach_get('vertices', T); bpy.data.objects.remove(o)
        s.X = X.reshape(-1, 3).astype('f8'); s.F = T.reshape(-1, 3); s.names = ['']; s.L = np.zeros(len(s.F), 'i4')
        if g.mirror: s.split(lambda P: P[:, 0].copy(), None, ''); s.drop(s.sign < 0); s.X[np.abs(s.X[:, 0]) < 1e-5, 0] = 0

    def id(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def cen(s): return s.X[s.F].mean(1)
    def on(s, n): return s.L == s.id(n)

    def split(s, g, box, a, b=None):
        """cuts the faces for which box holds along g = 0; the positive side becomes island a, the other side b"""
        sel = np.arange(len(s.F)) if box is None else np.nonzero(box(s.cen()))[0]; X, F, L, q = cut(s.X, s.F, s.L, g(s.X), sel); L = np.where(q > 0, s.id(a), np.where(q < 0, s.id(b), L) if b is not None else L); s.X, s.F, u, s.L, s.sign = clean(X, F, L, q)
    def drop(s, m): s.X, s.F, u, s.L = clean(s.X, s.F[~m], s.L[~m])

    def simplify(s, target, imp=None, far=.08, least=4, keep=()):
        s.L = tidy(s.F, s.L, 30); s.drop(s.L < 0); imp = np.ones(len(s.X)) if imp is None else imp(s); far = np.full(len(s.X), far) if np.isscalar(far) else far(s)
        S = Simplifier(s.X, s.F, s.L, imp, length=2e-4, maxlen=far); T, k, _ = S.run(target); s.X, s.F, u, s.L = clean(s.X, T, s.L[k]); s.L = tidy(s.F, s.L, least); s.drop(s.L < 0)


def tidy(F, L, least):
    """scraps of an island go to the island they touch most; loose crumbs get -1"""
    L = L.copy(); E = {}
    for i, f in enumerate(F):
        for a, b in ((0, 1), (1, 2), (2, 0)): E.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append(i)
    nb = [[] for _ in F]
    for fs in E.values():
        if len(fs) == 2: nb[fs[0]].append(fs[1]); nb[fs[1]].append(fs[0])
    for _ in range(4):
        seen = np.zeros(len(F), bool); moved = 0
        for q in range(len(F)):
            if seen[q]: continue
            C = [q]; seen[q] = True; out = []
            for i in C:
                for j in nb[i]:
                    if L[j] != L[i]: out.append(L[j])
                    elif not seen[j]: seen[j] = True; C.append(j)
            if len(C) < least and out: L[C] = np.bincount(np.maximum(out, 0)).argmax(); moved += 1
            elif len(C) < max(8, least // 2) and not out: L[C] = -1
        if not moved: break
    return L


def horse_half(work, kind, skin):
    """right half of the horse: islands, then simplified"""
    TO, NE, HE, FO, HI, FT = HS.tables('stock' if kind == 'rider' else 'draft'); g = skin.g[0]; h = Half(g, 260000); h.X[:] = np.where((h.X[:, 1] > .87)[:, None], skin.project(h.X, far=.006), h.X); h.X[np.abs(h.X[:, 0]) < 1e-4, 0] = 0; log('  high', len(h.F)); line = lambda T, z, i=0: np.interp(z, [p[2] for p in T[::-1]], [p[i] for p in T[::-1]]); un = lambda c: h.L == 0
    h.split(lambda P: (P - head(0, .02, -.10)) @ unit(V(0, 1, -.10)), lambda c: (c[:, 1] > .84) & (c[:, 2] > 1.1), 'head')
    u, v, w = HS.ear_frame(); E = head(*HS.EAR['base']); EL = HS.EAR['length']; W = HS.EAR['width']
    h.split(lambda P: (P - E) @ u - .022, lambda c: h.on('head') & ((c - E) @ u > .0) & (np.linalg.norm(c - E - np.outer((c - E) @ u, u), axis=1) < .06), 'earb')
    def mid(P): q = P - E - u * EL * .5; a, c, e = q @ u, q @ v, q @ w; t = np.clip(a / EL + .5, 0, 1); c = c - .010 * np.sin(np.pi * t) + .016 * t ** 3; return e - ((1.05 - .55 * t) * c * c / W * .95 - .016 * (1 - t) - .004)
    h.split(mid, lambda c: h.on('earb'), 'earf', 'earb')
    h.split(lambda P: .72 - P[:, 2], lambda c: (np.abs(c[:, 1] - .40) < .16) & (c[:, 0] > .03) & (c[:, 2] < .79) & un(c), 'foreo'); h.split(lambda P: .80 + .30 * (P[:, 1] + .62) - P[:, 2], lambda c: (c[:, 1] < -.40) & (c[:, 0] > .03) & (c[:, 2] < .96) & un(c), 'hindo')
    for T, n, (x0, f0) in ((FO, 'fore', FT['fore']), (HI, 'hind', FT['hind'])):
        h.split(lambda P: P[:, 0] - line(T, P[:, 2]), lambda c: h.on(n + 'o'), n + 'o', n + 'i'); h.split(lambda P: .0035 - P[:, 2], lambda c: h.on(n + 'o') | h.on(n + 'i'), n + 's')
    c = h.cen(); h.drop((c[:, 1] < -.893) & (c[:, 0] < .035) & (c[:, 2] > 1.2))                             # the stump under the tail
    if kind == 'rider': b = load_field(work, 'blanket'); c = h.cen(); h.drop((np.abs(c[:, 1] + .035) < .30) & (c[:, 2] > 1.20) & (b.at(c) < .012))
    def imp(s):
        X = s.X; r = np.ones(len(X)); f, z = X[:, 1], X[:, 2]; leg = (z < .72) & (X[:, 0] > .03); r[leg] = 3.; r[leg & (z < .17)] = 6.; q = np.zeros(len(X), bool); q[s.F[np.isin(s.L, [s.id(n) for n in ('head', 'earf', 'earb')])]] = True; r[q] = 5.
        for c, e, k in ((head(*HS.EYE), .045, 30.), (head(.038, .52, -.01), .04, 16.), (head(.03, .53, -.08), .045, 10.)): r = np.maximum(r, k * np.exp(-((X - c) ** 2).sum(1) / e ** 2))
        return r
    def far(s): X = s.X; f, z = X[:, 1], X[:, 2]; r = np.full(len(X), .085); r[(z < .75)] = .05; r[z < .17] = .035; r[f > .93] = .035; r[(f > .5) & (f < .93)] = .06; return r
    h.simplify(4000 if kind == 'rider' else 5600, imp, far, 4); return h


SPLITS = {}
def sculpts(work):
    """the sculpted parts of the rider: name -> (half mesh, material, bone rule, mirrored)"""
    out = {}; G = {n: load_field(work, n) for n in SCULPTS}; body = load_field(work, 'body'); inside = lambda n, P, d=.004: G[n].at(P) < -d
    def box(n, P): g = G[n]; q = P.copy(); q[:, 0] = np.abs(q[:, 0]) if g.mirror else q[:, 0]; return np.all((q > g.lo) & (q < g.top), 1)
    # blanket: only the outside
    h = Half(G['blanket'], 24000); c = h.cen(); h.drop(body.at(c) < .0035); c = h.cen(); h.drop((G['saddle'].at(c) < -.006) & box('saddle', c)); h.simplify(260, far=.075); out['blanket'] = (h, 'blanket', 'spine2', True)
    h = Half(G['saddle'], 50000); c = h.cen(); h.drop((body.at(c) < .0130) & (c[:, 2] > 1.2)); hidden = lambda c: (G['legs'].at(c) < -.012) & box('legs', c); c = h.cen(); h.drop(hidden(c))
    h.split(lambda P: P[:, 2] - 1.592, lambda c: (c[:, 1] > .18) & (c[:, 0] < .06) & (c[:, 2] > 1.56), 'horn'); h.split(lambda P: -(P[:, 1] + .214 + .28 * (P[:, 2] - 1.566) + 1.9 * P[:, 0] ** 2 * -1), lambda c: (c[:, 1] < -.10) & (c[:, 2] > 1.47 - .0 * c[:, 0]) & (L0(h)), 'cantleback'); h.simplify(860, lambda s: np.where(s.X[:, 2] > 1.5, 2., 1.), .07); out['saddle'] = (h, 'saddle', 'spine2', True)
    d = unit(RS.ELBOW - RS.SHOULDER); arm = lambda P: np.minimum((P - RS.SHOULDER) @ unit(V(1, 0, -.35)) + .012, 9); h = Half(G['shirt'], 50000); c = h.cen(); cov = (G['vest'].at(c) < .010) & box('vest', c) & (c[:, 2] < 2.0); h.drop((c[:, 2] < 1.66) | (cov & (G['vest'].at(c) < .0045) & (c[:, 0] < .17)) | ((G['gloves'].at(c) < -.004) & box('gloves', c)) | ((c[:, 2] > 2.09) & (c[:, 0] < .055)))
    h.split(arm, lambda c: (c[:, 0] > .12), 'armo'); ax = lambda P: np.where((P[:, 1] < RS.ELBOW[1] + .01)[:, None], RS.SHOULDER + np.outer(np.clip((P - RS.SHOULDER) @ d, 0, .28), d), RS.ELBOW + np.outer(np.clip((P - RS.ELBOW) @ unit(RS.WRIST - RS.ELBOW), 0, .26), unit(RS.WRIST - RS.ELBOW))); h.split(lambda P: (P - ax(P)) @ unit(V(1, .1, .30)), lambda c: h.on('armo'), 'armo', 'armi'); h.simplify(540, far=.06); out['shirt'] = (h, 'shirt', 'torso', True)
    T = Field(G['vest'].lo, G['vest'].top - G['vest'].h * .5, G['vest'].h); RS.torso_loft(T, .012); tg = Grid(T.D, T.lo, T.h, True); h = Half(G['vest'], 24000); h.drop((tg.at(h.cen()) < -.0052)); h.simplify(330, far=.06); out['vest'] = (h, 'vest', 'torso', True)
    h = Half(G['legs'], 50000); c = h.cen(); h.drop(((G['saddle'].at(c) < .001) & box('saddle', c)) | (c[:, 2] > 1.69) | ((c[:, 2] < .835) & (np.abs(c[:, 0] - .376) < .047) & (np.abs(c[:, 1] - .078) < .052)) | (c[:, 2] < .812)); h.split(lambda P: RS.leg_side(P), lambda c: (c[:, 0] > .15), 'lego', 'legi'); h.simplify(560, far=.07); out['legs'] = (h, 'legs', 'leg', True)
    h = Half(G['boots'], 24000); h.drop(h.cen()[:, 2] > .885); h.split(lambda P: P[:, 0] - .381 - .035 * (P[:, 1] - .05), lambda c: c[:, 2] > .716, 'booto', 'booti'); h.simplify(300, far=.05); out['boots'] = (h, 'boot', 'boot', True)
    a, o, u = RS.hand_frame(); o = o * np.sign(o[0]); h = Half(G['gloves'], 30000); h.split(lambda P: (P - RS.HAND) @ o - .0, None, 'glove', 'glovei'); h.simplify(360, far=.05); out['gloves'] = (h, 'glove', 'hand', True)
    h = Half(G['face'], 50000); c = h.cen(); h.drop((c[:, 2] > 2.352) | (c[:, 2] < 2.075) | ((G['bandana'].at(c) < -.006) & box('bandana', c))); h.split(lambda P: P[:, 1] - .012 - .5 * (P[:, 2] - 2.26) * 0, lambda c: (np.abs(c[:, 2] - 2.262) > 9), 'x'); imp = lambda s: 1 + 7 * np.exp(-((s.X[:, 1] - .125) / .05) ** 2 - ((s.X[:, 2] - 2.25) / .06) ** 2) + 2 * (s.X[:, 1] > .05); h.simplify(600, imp, .035); out['face'] = (h, 'face', 'head_', True)
    h = Half(G['bandana'], 24000); c = h.cen(); sh = G['shirt']; h.drop((sh.at(c) < -.004) | ((G['face'].at(c) < .0) & box('face', c))); h.simplify(260, far=.05); out['bandana'] = (h, 'bandana', 'neck_', True)
    h = Half(G['stirrup'], 9000); h.split(lambda P: np.maximum(np.abs(P[:, 0] - .386) - .062 + .03 * smooth((P[:, 2] - .75) / .1), np.maximum(.716 - P[:, 2], P[:, 2] - .860)), None, 'stout', 'stin'); h.simplify(150, far=.09); out['stirrup'] = (h, 'stirrup', 'rider_foot', True)
    h = Half(G['bedroll'], 16000); c = h.cen(); h.split(lambda P: P[:, 2] - np.interp(P[:, 0], [0, .12, .2, .262, .302], [1.518, 1.509, 1.48, 1.436, 1.394]), None, 'top', 'bottom'); h.split(lambda P: (P[:, 0] - .262) * .8 - (P[:, 2] - 1.436) * .6 - .026, lambda c: c[:, 0] > .24, 'end'); h.simplify(210, far=.07); out['bedroll'] = (h, 'bedroll', 'spine2', True)
    h = Half(G['holster'], 9000); h.drop((G['legs'].at(h.cen()) < -.004)); h.split(lambda P: P[:, 2] - 1.642, None, 'grip', 'holster'); h.simplify(150, far=.05); h.X *= V(-1, 1, 1); h.F = h.F[:, ::-1]; out['holster'] = (h, 'holster', 'rider_hips', False); return out
def L0(h): return h.L == 0


def eye():
    """the part of the eyeball that can be seen"""
    c = head(*HS.EYE); ax = unit(V(1, .10, .05)); a = unit(np.cross(ax, V(0, 0, 1))); b = np.cross(ax, a); X, F = [c + ax * HS.EYE_R], []; er, es = 5, 14
    for i in range(1, er + 1):
        for j in range(es): ph = i / er * 1.16; an = 2 * np.pi * j / es; X.append(c + HS.EYE_R * (ax * np.cos(ph) + np.sin(ph) * (a * np.cos(an) + b * np.sin(an))))
    F = [(0, 1 + j, 1 + (j + 1) % es) for j in range(es)]
    for i in range(er - 1):
        for j in range(es): p, q = 1 + i * es + j, 1 + i * es + (j + 1) % es; F += [(p, p + es, q), (q, p + es, q + es)]
    X = np.array(X); F = np.array(F); return X, RP.outward(X, F, c), unit(X - c)


# ------------------------------------------------------------------ everything together
DENSITY = dict(head=1.45, earf=.9, earb=.9, fores=.3, hinds=.3, eye=2.2, face=2.1, hat_under=.6, hat_crown=1.15, hat_brim=1.1, fender_back=.35, wing_back=.5, glove=1.15, glovei=1., saddle=1.05, horn=1.2, legs=.9, hair=1., mane=.9, rope=.9, bandana=1.25, blinker_back=.6, tail=.9, stin=.6, bedroll=.8, collar=1.2)


def normals(X, F):
    """smooth normals; points in the same place count as one"""
    k, inv = np.unique(np.round(X, 5), axis=0, return_inverse=True); inv = inv.ravel(); q = X[F]; e = [q[:, (i + 1) % 3] - q[:, i] for i in range(3)]; n = np.cross(e[0], -e[2]); A = np.zeros((len(k), 3))
    for i in range(3): a = unit(e[i]); b = unit(-e[(i + 2) % 3]); w = np.arccos(np.clip((a * b).sum(1), -1, 1)); np.add.at(A, inv[F[:, i]], unit(n) * w[:, None])
    return unit(A[inv])


def mesh(work, kind):
    t0 = time.time(); tick = lambda *a: log(*a, round(time.time() - t0)); skin = horse_skin(work); P = []; rng = np.random.default_rng(4)
    def add(name, mat, rule, X, F, L, N, st=None, flow=None, half=True, piece=None, fine=None, wide=0.): P.append(dict(name=name, mat=mat, rule=rule, X=X, F=F, L=[f'{name}|{l}' for l in L], N=N, st=np.zeros((len(X), 2)) if st is None else st, flow=np.zeros((len(X), 3)) if flow is None else flow, half=half, piece=np.zeros(len(X)) if piece is None else piece, field=fine, wide=wide))
    h = horse_half(work, kind, skin); N = unit(skin.normal(h.X, 1.5)); m = h.X[:, 0] == 0; N[m, 0] = 0; add('horse', 'hide', 'horse', h.X, h.F, [h.names[i] or 'trunk' for i in h.L], unit(N), fine='horse'); tick('horse', len(h.F) * 2)
    X, F, N = eye(); add('eye', 'eye', 'head', X, F, ['eye'] * len(F), N)
    if kind == 'rider':
        for n, (h, mat, rule, half) in sculpts(work).items():
            g = load_field(work, n); q = h.X if half else h.X * V(-1, 1, 1); N = unit(g.normal(q, 1.5).astype('f8')) * (1 if half else V(-1, 1, 1)); m = h.X[:, 0] == 0; N[m, 0] = 0; add(n, mat, rule, h.X, h.F, [h.names[i] or n for i in h.L], unit(N), half=half, fine=n); tick(n, len(h.F) * (2 if half else 1))
    extra = RP.hair(skin, rng, kind != 'rider') + ([RP.hat(rng)] + RP.rider_tack(skin, rng, load_field(work, 'legs')) if kind == 'rider' else RP.harness(skin, rng)); total = {}
    for i, p in enumerate(extra): n = p['L'][0].split('.')[0].split('_')[0].strip("'"); X = p['X']; nm = normals(X, p['F']); nm = unit(nm + 1.8 * p['nn']) if 'nn' in p else nm; add(f'{n}{i}', p['mat'], p['rule'], X, p['F'], p['L'], nm, p['st'], p['flow'], False, p.get('piece'), wide=p.get('half', 0.)); total[n] = total.get(n, 0) + len(p['F'])
    tick('parts', total)
    # one list of triangles; the two halves share the points on the middle line
    X, F, L, N, S, D, M, R, K, Q, b = [], [], [], [], [], [], [], [], [], [], 0; names = []; mats = []; rules = []; fld = []
    idx = lambda l, v: l.index(v) if v in l else (l.append(v) or len(l) - 1)
    for p in P:
        for side in ((0, 1) if p['half'] else (0,)):
            x, f, n, d = (p['X'], p['F'], p['N'], p['flow']) if not side else (p['X'] * V(-1, 1, 1), p['F'][:, ::-1], p['N'] * V(-1, 1, 1), p['flow'] * V(-1, 1, 1)); to = np.arange(len(x)) + b
            if side: m = np.abs(x[:, 0]) < 1e-9; to[m] = to[m] - len(x)
            X.append(x); N.append(n); S.append(p['st']); D.append(d); F.append(to[f]); L.append(np.array([idx(names, l + ('~' if side else '')) for l in p['L']])); M.append(np.full(len(f), idx(mats, p['mat']))); R.append(np.full(len(x), idx(rules, p['rule']))); K.append(np.full(len(f), idx(fld, p['field'] or ''))); Q.append(np.stack([p['piece'], np.full(len(x), p['wide'])], 1)); b += len(x)
    X, F, L, N, S, D, M, R, K, Q = map(np.concatenate, (X, F, L, N, S, D, M, R, K, Q)); tick('all', len(F)); uv = unwrap(X, F, L, names); tick('unwrapped')
    u, inv = np.unique(F, return_inverse=True); inv = inv.reshape(-1, 3); full = dict(X=X[u], F=inv, L=L, N=N[u], S=S[u], D=D[u], M=M, R=R[u], K=K, Q=Q[u], UV=uv); np.savez(f'{work}/mesh.npz', names=names, mats=mats, rules=rules, fields=fld, **full); tick('full', len(F), len(u))


def unwrap(X, F, L, names):
    """flattens all islands in Blender; returns uv per corner"""
    import bmesh
    me = bpy.data.meshes.new('u'); me.from_pydata((X * V(1, -1, 1)).tolist(), [], F[:, ::-1].tolist()); o = bpy.data.objects.new('u', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or L[e.link_faces[0].index] != L[e.link_faces[1].index])
    bm.to_mesh(me); bm.free(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.001); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.minimize_stretch(iterations=60); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2)
    def dens(n): part, i = n.rstrip('~').split('|'); i = i.split('.')[0].rstrip("'"); return DENSITY.get(i, DENSITY.get(part, 1.))
    k = np.array([dens(names[i]) for i in L]); me.uv_layers.active.data.foreach_set('uv', (uv * k[:, None, None]).ravel().astype('f4')); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='ANY', scale=True, margin_method='FRACTION', margin=.0018, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers.active.data.foreach_get('uv', uv := np.empty(len(me.loops) * 2, 'f4')); bpy.data.objects.remove(o); return uv.reshape(-1, 3, 2).astype('f8')[:, ::-1]


if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:]; kind = arg[1]; work = f'{arg[0]}/{kind}'; stages = arg[2:] or ['field', 'mesh', 'levels', 'rig', 'paint', 'export', 'pictures']; os.makedirs(work, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    for st in stages:
        t = time.time(); log('==', st); st, _, only = st.partition(':')
        if st == 'field': field(work, kind, only.split(',') if only else None)
        elif st == 'mesh': mesh(work, kind)
        elif st == 'levels': import horse_levels; horse_levels.levels(work, kind)
        else: import horse_out; getattr(horse_out, st)(work, kind, only)
        log('== done', st, round(time.time() - t))
