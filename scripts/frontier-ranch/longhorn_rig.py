"""Skeleton, skin weights and the three looping animations of the longhorn."""
import numpy as np, bpy
from mathutils import Matrix
import longhorn_shape as shape
from longhorn_shape import V, head, smooth
from longhorn_paint import HEAD, EARF, EARB, TAIL, HORN, EYE, LASH, zone, head_coords

FPS = 30
pt = lambda x, f, z: V(x, -f, z)                                     # shape coordinates -> Blender
def _bones():
    hp = lambda x, h, d: tuple(head(x, h, d)); ue = shape.ear_frame()[0]; eb = head(*shape.EAR['base']); B = []
    add = lambda n, p, a, b: B.append((n, p, pt(*a), pt(*b)))
    add('root', None, (0, 0, 0), (0, .25, 0)); add('hips', 'root', (0, -.60, 1.16), (0, -.36, 1.17)); add('spine1', 'hips', (0, -.36, 1.17), (0, -.08, 1.15)); add('spine2', 'spine1', (0, -.08, 1.15), (0, .20, 1.13)); add('chest', 'spine2', (0, .20, 1.13), (0, .44, 1.09)); add('belly', 'spine1', (0, -.08, .84), (0, -.08, .62))
    add('neck1', 'chest', (0, .44, 1.09), (0, .58, 1.12)); add('neck2', 'neck1', (0, .58, 1.12), (0, .71, 1.20)); add('neck3', 'neck2', (0, .71, 1.20), (0, .83, 1.315)); add('head', 'neck3', (0, .83, 1.315), hp(0, .44, -.03)); add('jaw', 'head', hp(0, .11, -.10), hp(0, .44, -.095))
    for s, n in ((1, 'l'), (-1, 'r')):
        m = lambda p: (p[0] * s, p[1], p[2]); add('ear_' + n, 'head', m(eb + ue * .015), m(eb + ue * .20))
    T = [(0, -.895, 1.275), (0, -.962, 1.215), (0, -.986, 1.07), (0, -.994, .90), (0, -.997, .72), (0, -1.004, .52), (0, -.994, .30)]
    for i in range(6): add(f'tail{i + 1}', f'tail{i}' if i else 'hips', T[i], T[i + 1])
    for s, n in ((1, 'l'), (-1, 'r')):
        m = lambda *p: (p[0] * s, p[1], p[2])
        F = [m(.115, .35, 1.26), m(.158, .560, .945), m(.133, .362, .795), m(.115, .405, .435), m(.115, .393, .150), m(.115, .415, .080), m(.115, .500, .012)]
        for i, (k, p) in enumerate((('scapula', 'chest'), ('upperarm', 'scapula_' + n), ('forearm', 'upperarm_' + n), ('cannon_front', 'forearm_' + n), ('pastern_front', 'cannon_front_' + n), ('hoof_front', 'pastern_front_' + n))): add(f'{k}_{n}', p if i == 0 else p, F[i], F[i + 1])
    for s, n in ((1, 'l'), (-1, 'r')):
        m = lambda *p: (p[0] * s, p[1], p[2])
        F = [m(.125, -.630, 1.08), m(.152, -.465, .800), m(.119, -.785, .545), m(.117, -.735, .150), m(.117, -.708, .080), m(.117, -.620, .012)]
        for i, (k, p) in enumerate((('thigh', 'hips'), ('shin', 'thigh_' + n), ('cannon_hind', 'shin_' + n), ('pastern_hind', 'cannon_hind_' + n), ('hoof_hind', 'pastern_hind_' + n))): add(f'{k}_{n}', p, F[i], F[i + 1])
    return B
BONES = _bones(); ORDER = [b[0] for b in BONES]; PARENT = {b[0]: b[1] for b in BONES}; H = {b[0]: b[2] for b in BONES}; E = {b[0]: b[3] for b in BONES}


def armature():
    a = bpy.data.armatures.new('Skeleton'); o = bpy.data.objects.new('Skeleton', a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in BONES: b = a.edit_bones.new(n); b.head = h; b.tail = t; b.parent = a.edit_bones[p] if p else None; b.use_deform = n not in ('root', 'belly')
    bpy.ops.object.mode_set(mode='OBJECT'); return o


# ---------------------------------------------------------------- weights
def m0_udder(P, L): x, f, z = P.T; return (L == 0) * smooth((1.35 - np.sqrt((x / .120) ** 2 + ((f + .475) / .15) ** 2 + ((z - .610) / .09) ** 2)) / .4)


def weights(M, arm):
    """vertices x bones for the full mesh, at most four per vertex"""
    L = np.zeros(len(M['X']), 'i4'); L[M['T'].ravel()] = np.repeat(M['L'], 3); X = M['X']; P = X * V(1, -1, 1); skin = ~np.isin(M['L'], (HORN, EYE, LASH)); T = M['T'][skin]; u, inv = np.unique(T, return_inverse=True)
    me = bpy.data.meshes.new('w'); me.from_pydata(X[u].tolist(), [], inv.reshape(-1, 3).tolist()); o = bpy.data.objects.new('w', me); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    N = len(ORDER); W = np.zeros((len(X), N)); names = [g.name for g in o.vertex_groups]
    for v in me.vertices:
        for g in v.groups: W[u[v.index], ORDER.index(names[g.group])] = g.weight
    bpy.data.objects.remove(o); ix = {n: i for i, n in enumerate(ORDER)}; x, f, z = P.T; hx, h, d = head_coords(P); none = (W.sum(1) < 1e-4); print('vertices without heat weight', int((none & np.isin(np.arange(len(X)), u)).sum()))
    # left never pulls on right
    for n in ORDER:
        if n.endswith('_l'): W[x < -.015, ix[n]] = 0
        if n.endswith('_r'): W[x > .015, ix[n]] = 0
    # legs only pull on the skin round shoulder and thigh; the rest of the trunk follows the back and the neck by its place along them
    trunk = (L == 0) | np.isin(L, (HEAD,)); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); ax_ = np.abs(x); fore = [ix[n] for n in ORDER if n.split('_')[0] in ('scapula', 'upperarm', 'forearm') or n.startswith('cannon_front')]; hind = [ix[n] for n in ORDER if n.split('_')[0] in ('thigh', 'shin') or n.startswith('cannon_hind')]
    top = smooth((1.35 - z) / .20); mf = smooth((f - .05) / .28) * smooth((.66 - .10 * smooth((z - .95) / .2) - f) / .21) * smooth((ax_ - .005) / .11) * top * (1 - .9 * smooth((.86 - z) / .22) * smooth((.40 - f) / .22)); mh = smooth((-.14 - f) / .34) * smooth((ax_ - .01) / .12) * (1 - .8 * m0_udder(P, L)) * top
    arm_ = smooth((1.11 - z) / .30); low = smooth((.77 - z) / .17) * smooth((f - .20) / .14); d1 = -((f + .465) * .32 + (z - .80) * .255) / .41; sh = smooth((d1 - .03) / .17) * smooth((.86 - z) / .17); W[trunk] = 0
    for s, n in ((1, 'l'), (-1, 'r')):
        k = trunk * (x * s > 0)
        for b, w in ((f'scapula_{n}', mf * (1 - arm_)), (f'upperarm_{n}', mf * arm_ * (1 - low)), (f'forearm_{n}', mf * low), (f'thigh_{n}', mh * (1 - sh)), (f'shin_{n}', mh * sh)): W[:, ix[b]] = np.where(k, w, W[:, ix[b]])
    limb = np.zeros(len(ORDER), bool); limb[fore + hind] = True; line = np.interp(f, [.3, .44, .58, .71, .83, .9], [1.10, 1.09, 1.12, 1.20, 1.315, 1.38]); g = f + np.where(z > line, .55, .88 * (1 - smooth((f - .68) / .20))) * smooth((f - .35) / .2) * (z - line) - .17 * smooth((ax_ - .07) / .13) * smooth((f - .35) / .2) * smooth((1.30 - z) / .15)
    C = [('hips', -.44), ('spine1', -.20), ('spine2', .08), ('chest', .28), ('neck1', .50), ('neck2', .655), ('neck3', .79), ('head', .92)]; B = np.zeros_like(W)
    for i, (n, c) in enumerate(C):
        v = np.ones(len(X))
        if i: v = v * smooth((g - C[i - 1][1]) / (c - C[i - 1][1]))
        if i < len(C) - 1: v = v * (1 - smooth((g - c) / (C[i + 1][1] - c)))
        B[:, ix[n]] = v
    # the throat spans from the breast to the jaw: the bones in between lie along the top of the neck and would swing it into the breast
    s_ = smooth((f - .53) / .34) ** 1.15; q_ = (smooth((line - z - .03) / .15) * smooth((f - .46) / .10))[:, None]; G = np.zeros_like(W); G[:, ix['chest']] = 1 - s_; G[:, ix['neck3']] = s_ * (1 - smooth((f - .79) / .07)); G[:, ix['head']] = s_ * smooth((f - .79) / .07); B = B * (1 - q_) + G * q_
    tail0 = smooth((-.86 - f) / .07) * smooth((z - 1.20) / .05) * smooth((.06 - ax_) / .03); B *= (1 - tail0)[:, None]; B[:, ix['tail1']] += tail0
    rest = 1 - W[:, limb].sum(1); W = np.where(trunk[:, None], np.where(limb[None], W, 0) + B * np.clip(rest, 0, 1)[:, None], W)
    # smooth over the skin: soft folds at shoulder, groin and neck
    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); ln = 1 / np.maximum(np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1), .004); S = np.maximum(W.sum(1, keepdims=True), 1e-9); W = W / S
    on = np.isin(L, (HEAD, EARF, EARB)); stiff = on * smooth((f - .785 - .03 * smooth((z - 1.28) / .1) - .40 * np.clip(1.17 - z, 0, .3)) / .075)
    soft = smooth((z - .50) / .25) * np.where(L == HEAD, 1 - stiff, 1) * (1 - np.isin(L, (EARF, EARB, TAIL))) * .85 + .15 * (z > .16)

    def soften(W, soft, times):
        for _ in range(times):
            A = np.zeros_like(W); k = np.zeros(len(X)); np.add.at(A, e[:, 0], W[e[:, 1]] * ln[:, None]); np.add.at(A, e[:, 1], W[e[:, 0]] * ln[:, None]); np.add.at(k, e[:, 0], ln); np.add.at(k, e[:, 1], ln); A = A / np.maximum(k, 1e-9)[:, None]; W = W * (1 - soft[:, None] * .6) + A * soft[:, None] * .6
        return W

    def four(W):
        """at most four bones. Taking off the fifth weight first lets a bone fade out instead of dropping out, which would dent the skin"""
        W = np.maximum(W - np.sort(W, 1)[:, -5:-4], 0); k = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, k, 0, 1); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); W = np.maximum(W - .004, 0); W[W.sum(1) < 1e-6, ix['chest']] = 1; return W / W.sum(1, keepdims=True)
    W = soften(W, soft, 20); W = soften(W, soft * (L != HEAD) * smooth((f - .36) / .10) * smooth((1.24 - z) / .1), 34)

    def put(mask, names_w):
        m = np.clip(mask, 0, 1)[:, None]; R = np.zeros_like(W)
        for n, w in names_w: R[:, ix[n]] += w
        W[:] = W * (1 - m) + R * m
    # head stays stiff; the neck flows into it behind the jaw and under the ears
    put(stiff, [('head', 1.)])
    mouth = -.069; below = np.where(h > .345, smooth((mouth - d + .0012) / .0024), smooth((mouth - d + .035) / .07)); jw = on * below * smooth((h - .09) / .17); jw *= 1 - .0 * hx; put(jw * (stiff > .99) + jw * stiff * (stiff <= .99), [('jaw', 1.)])
    uu, vv, ww = shape.ear_frame(); eb = head(*shape.EAR['base']); t = (np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - eb) @ uu; ear = (np.isin(L, (EARF, EARB)) | (on & (t > .02) & (np.linalg.norm(np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - eb - np.outer(t, uu), axis=1) < .035))) * smooth((t - .012) / .05)
    put(ear * (x > 0), [('ear_l', 1.)]); put(ear * (x < 0), [('ear_r', 1.)]); put(np.isin(L, (HORN, EYE, LASH)), [('head', 1.)])
    m = zone(P, L)
    for s, n in ((1, 'l'), (-1, 'r')):
        side = x * s > 0
        for w, fc in (('front', .41), ('hind', -.71)): put(side * (np.abs(f - fc) < .2) * smooth((.088 - z) / .016) * (np.abs(x) > .03) * (L != TAIL), [(f'hoof_{w}_{n}', 1.)])
    # the tail follows its own bones, blended along its length
    tl = L == TAIL; J = [H[f'tail{i + 1}'][2] for i in range(6)]; c = np.zeros((len(X), 6))
    for i in range(6): up = 1 if i == 0 else smooth((J[i] + .03 - z) / .06); dn = 0 if i == 5 else smooth((J[i + 1] + .03 - z) / .06); c[:, i] = up * (1 - dn)
    put(tl.astype('f8'), [(f'tail{i + 1}', c[:, i] / np.maximum(c.sum(1), 1e-9)) for i in range(6)])
    b = .55 * (1 - smooth(mh / .25)) * np.exp(-((f + .02) / .20) ** 2 - ((z - .80) / .19) ** 2) * (1 - m['limb']) * (L == 0); W = W * (1 - b[:, None]); W[:, ix['belly']] += b
    calm = soft * (L == 0) * smooth((.76 - f) / .06) * (1 - .9 * m0_udder(P, L))
    for _ in range(6): W = soften(four(W), calm, 3)
    return four(W)


# ---------------------------------------------------------------- motion
rad = np.radians
unit = lambda v: v / np.linalg.norm(v)
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])           # + = nose down, foot backwards
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])           # + = left side down
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])           # + = nose to the left
yz = lambda v: v[1:]
ang = lambda v: np.arctan2(v[1], v[0])
def r2(a, v): c, s = np.cos(a), np.sin(a); return V(c * v[0] - s * v[1], s * v[0] + c * v[1])
cos2 = lambda t: np.cos(2 * np.pi * t); sin2 = lambda t: np.sin(2 * np.pi * t)


class Pose:
    def __init__(s): s.R = {}; s.h = {}; s.scale = {}

    def set(s, n, R, h=None): s.R[n] = R; s.h[n] = s.at(PARENT[n], H[n]) if h is None else h
    def turn(s, n, R=np.eye(3), move=None): p = PARENT[n]; s.set(n, (s.R[p] if p else np.eye(3)) @ R, (s.at(p, H[n]) if p else H[n]) + (0 if move is None else move))
    def at(s, n, p): return s.R[n] @ (p - H[n]) + s.h[n]


def rock(p, pivot, R): return pivot + R @ (p - pivot)


def foreleg(P, n, C, hoof, past, knee, swing, slide=0.):
    """C = place of the coronet, angles of hoof and pastern in the world, bend of the knee;
    slide = how far the chest hangs down between the shoulder blades"""
    P.turn('scapula_' + n, Rx(swing), V(0, 0, slide)); S = P.at('scapula_' + n, H['upperarm_' + n]); F = C + Rx(past) @ (H['pastern_front_' + n] - H['hoof_front_' + n]); up, lo, ca = 'upperarm_' + n, 'forearm_' + n, 'cannon_front_' + n
    a = yz(H[lo] - H[up]); b1 = yz(H[ca] - H[lo]); b2 = yz(H['pastern_front_' + n] - H[ca]); b = b1 + r2(knee, b2); xr = H['pastern_front_' + n][0] - H[up][0]; psi = 0.
    for _ in range(5):
        d = Ry(-psi) @ (F - S); D = np.hypot(d[1], d[2]); la, lb = np.hypot(*a), np.hypot(*b); cg = np.clip((D * D - la * la - lb * lb) / (2 * la * lb), -1, 1); g0 = ang(b) - ang(a); g0 = (g0 + np.pi) % (2 * np.pi) - np.pi; g = np.sign(g0) * np.arccos(cg); dl = (g - g0)
        v = a + r2(dl, b); th = ang(V(d[1], d[2])) - ang(v); psi += np.arctan2(-(d[0] - xr), -d[2]) * -1 if False else np.arctan2(xr - d[0], -d[2])
    Q = Ry(psi); P.set(up, Q @ Rx(th)); P.set(lo, Q @ Rx(th + dl)); P.set(ca, Q @ Rx(th + dl + knee)); P.set('pastern_front_' + n, Rx(past)); P.set('hoof_front_' + n, Rx(hoof)); return abs(D - np.hypot(*v))


def hindleg(P, n, C, hoof, past):
    t, s, c, p = 'thigh_' + n, 'shin_' + n, 'cannon_hind_' + n, 'pastern_hind_' + n; S = P.at('hips', H[t]); F = C + Rx(past) @ (H[p] - H['hoof_hind_' + n]); a, b, e = yz(H[s] - H[t]), yz(H[c] - H[s]), yz(H[p] - H[c]); xr = H[p][0] - H[t][0]; psi = 0.; f = lambda q: a + r2(q, b) + r2(-.08 * q, e)
    for _ in range(5):
        d = Ry(-psi) @ (F - S); D = np.hypot(d[1], d[2]); lo, hi = -.55, 1.5
        for _ in range(20):
            m = (lo + hi) / 2
            if np.hypot(*f(m)) > D: lo = m
            else: hi = m
        q = (lo + hi) / 2; v = f(q); th = ang(V(d[1], d[2])) - ang(v); psi += np.arctan2(xr - d[0], -d[2])
    Q = Ry(psi); P.set(t, Q @ Rx(th)); P.set(s, Q @ Rx(th + q)); P.set(c, Q @ Rx(th - .08 * q)); P.set(p, Rx(past)); P.set('hoof_hind_' + n, Rx(hoof)); return abs(D - np.hypot(*v))


STRIDE, WALK, DUTY = 1.26, 1.4, .63                                        # metres per cycle, seconds per cycle, part of the cycle on the ground
GRAZE, IDLE = 6.0, 6.0


def keys(u, K):
    """smooth curve through (time, value) points"""
    K = np.array(K); i = int(np.clip(np.searchsorted(K[:, 0], u, 'right') - 1, 0, len(K) - 2)); t = (u - K[i, 0]) / (K[i + 1, 0] - K[i, 0]); return K[i, 1] + (K[i + 1, 1] - K[i, 1]) * smooth(t)


def step(p, n, front):
    """foot at part p of its own cycle -> coronet place, hoof, pastern and knee angles, swing of the shoulder"""
    b = ('hoof_front_' if front else 'hoof_hind_') + n; C0 = H[b].copy(); toe = V(C0[0], C0[1] - .088, 0.); narrow = V(-np.sign(C0[0]) * .016, 0, 0); mid = -.015 if front else -.045; sweep = STRIDE * DUTY
    roll = .13; lift = rad(34); ground = lambda q: V(0, mid - sweep / 2 + STRIDE * q, 0) + narrow
    if p < DUTY:
        r = lift * smooth((p - DUTY + roll) / roll) if p > DUTY - roll else 0.; C = rock(C0, toe, Rx(r)) + ground(p); load = np.sin(np.pi * np.clip(p / (DUTY - .04), 0, 1)) ** .8; past = -rad(13 if front else 11) * load + r * .75; knee = rad(7) * smooth((p - DUTY + .09) / .09) if front else 0; return C, r, past, knee, ground(p)[1] - mid
    u = (p - DUTY) / (1 - DUTY); A = rock(C0, toe, Rx(lift)) + ground(DUTY); Z = C0 + ground(0) + V(0, 0, 0); v = STRIDE * (1 - DUTY); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
    C = A * h00 + Z * h01 + V(0, v, 0) * (h10 + h11); C[2] = A[2] * (1 - smooth(u / .75)) + Z[2] * smooth(u / .75) + (.085 if front else .060) * np.sin(np.pi * u ** .9) ** 1.5
    r = rad(keys(u, [(0, 34), (.28, 62 if front else 48), (.62, 20), (.86, -7), (1, 0)])); past = rad(keys(u, [(0, 25.5), (.30, 74 if front else 52), (.65, 22), (.88, -5), (1, 0)])); knee = rad(keys(u, [(0, 7), (.38, 66), (.78, 12), (1, 0)])) if front else 0; return C, r, past, knee, C[1] - C0[1] - mid


def body(P, hips, move, chest, neck, headr, reach=0.):
    """hips and chest as turns in the world; the back shares the difference, the neck its own turn"""
    P.set('root', np.eye(3), H['root']); R = lambda a: Rz(a[2]) @ Ry(a[1]) @ Rx(a[0]); P.set('hips', R(hips), H['hips'] + move); d = (np.array(chest) - hips) / 3
    for i, n in enumerate(('spine1', 'spine2', 'chest')): P.set(n, R(np.array(hips) + d * (i + 1)))
    P.turn('belly'); c = np.array(neck)
    ext = lambda n: P.R[PARENT[n]] @ (H[n] - H[PARENT[n]]) / np.linalg.norm(H[n] - H[PARENT[n]]) * reach        # a stretched neck
    P.turn('neck1', R(c * .30)); P.turn('neck2', R(c * .36), ext('neck2')); P.turn('neck3', R(c * .34), ext('neck3')); P.turn('head', R(headr), ext('head')); P.turn('jaw'); P.turn('ear_l'); P.turn('ear_r')
    for i in range(6): P.turn(f'tail{i + 1}')


def ears(P, l, r):
    """(forward/back, up/down) per ear in degrees"""
    for n, s, (a, b) in (('ear_l', 1, l), ('ear_r', -1, r)): P.turn(n, Rz(-s * rad(a)) @ Ry(s * rad(b)))


def tail(P, side, back=lambda i: 0.):
    for i in range(6): P.turn(f'tail{i + 1}', Ry(rad(side(i))) @ Rx(rad(back(i))))


def walk(t):
    P = Pose(); hips = (rad(.5) - .010 * cos2(2 * (t - .07)) + .008 * cos2(2 * (t - .32)), rad(2.0) * cos2(t - .81), rad(-3.0) * cos2(t)); chest = (hips[0], rad(1.6) * cos2(t - .06), rad(-2.4) * cos2(t - .25)); nod = rad(2.6) * cos2(2 * (t - .36))
    body(P, hips, V(.011 * cos2(t - .31), 0, -.030 + .007 * cos2(2 * (t - .32))), chest, (rad(20) + nod, -chest[1], -chest[2] * .8), (rad(-9) - nod * .55, 0, -chest[2] * .2)); err = 0
    P.turn('belly', move=V(.007 * sin2(t - .1), 0, .005 * cos2(2 * t - .2))); P.turn('jaw', Rx(rad(.0)))
    for n, front, o in (('l', False, 0.), ('l', True, .25), ('r', False, .5), ('r', True, .75)):
        C, r, past, knee, off = step((t - o) % 1, n, front)
        err = max(err, foreleg(P, n, C, r, past, knee, rad(13) * off / (STRIDE * DUTY / 2)) if front else hindleg(P, n, C, r, past))
    ears(P, (3 * sin2(2 * t), 4 * cos2(2 * t - .1)), (3 * sin2(2 * t + .1), 4 * cos2(2 * t))); tail(P, lambda i: (1.5 + 1.6 * i ** .8) * sin2(t - .07 * i + .2), lambda i: -1 + .9 * cos2(2 * t - .1 * i)); return P, err


def bump(t, at, w): d = (t - at + .5) % 1 - .5; return np.exp(-(d / w) ** 2)
def flick(t, at, i, a): return a * ((.25 + .30 * i) * (bump(t, at + .012 * i, .030) - .75 * bump(t, at + .065 + .012 * i, .034)))


def stand(P, offs, slide=0.):
    err = 0
    for n, front, (dy, dx) in offs:
        b = ('hoof_front_' if front else 'hoof_hind_') + n; C = H[b] + V(dx, dy, 0); err = max(err, foreleg(P, n, C, 0., rad(-5), 0., rad(13) * dy / .39, slide) if front else hindleg(P, n, C, 0., rad(-4)))
    return err


LIPS = pt(*head(0, .490, -.085))
# points on the top line of the neck: where it leaves the withers, one per neck bone, the nape
WITHERS, CREST = pt(0, .36, 1.346), {'neck1': pt(0, .47, 1.347), 'neck2': pt(0, .60, 1.337), 'neck3': pt(0, .715, 1.378), 'head': pt(0, .80, 1.445)}


def lowered_neck(P, lips, face, turns, along, swing, sag=.03):
    """Puts the muzzle on a place and lays the top line of the neck nearly straight between withers and nape.
    face = turn of the head, turns = nose-down turn per neck bone, along = their places on that line (0..1)"""
    hd = lips - face @ (LIPS - H['head']); nape = hd + face @ (CREST['head'] - H['head']); a = P.at('chest', WITHERS); line = nape - a; out = unit(np.cross(V(1, 0, 0), line)); out = out * np.sign(out[2])
    for n, r, u in zip(('neck1', 'neck2', 'neck3'), turns, along):
        R = Rz(rad(swing * u)) @ Rx(rad(r)); P.set(n, R, a + line * u + out * sag * 4 * u * (1 - u) - R @ (CREST[n] - H[n]))
    P.set('head', face, hd)


def graze(t):
    """six seconds: six bites along a slow arc, a tug at every bite"""
    b = (t * 6) % 1; bite = np.sin(np.pi * np.clip(b / .55, 0, 1)) ** 2; tug = np.exp(-((b - .68) / .10) ** 2); sh = sin2(t); arc = sin2(t - .12)
    P = Pose(); hips = (rad(4.5), rad(1.2) * sh, rad(.6) * sh); chest = (rad(8.5), rad(1.0) * sh, rad(1.0) * arc); body(P, hips, V(.014 * sh, -.03, -.030), chest, (0, 0, 0), (0, 0, 0))
    pitch = rad(1 - 5 * tug + 2 * bite); face = Rz(rad(9) * arc + rad(1) * np.sin(2 * np.pi * b)) @ Ry(rad(3) * arc) @ Rx(pitch)
    lips = pt(.12 * arc + .014 * sh, 1.06 - .03 * tug, .045 + .025 * tug + .006 * (1 - bite)); lowered_neck(P, lips, face, GRAZE_TURN, GRAZE_ALONG, 8 * arc)
    P.turn('jaw', Rx(rad(3.6) * bite) @ Rz(rad(2.0) * np.sin(2 * np.pi * b))); P.turn('ear_l'); P.turn('ear_r'); br = np.sin(2 * np.pi * 2 * t); P.turn('belly'); P.scale['belly'] = 1 + .020 * br
    err = stand(P, (('l', True, (-.13, .0)), ('r', True, (.10, .0)), ('l', False, (.07, .0)), ('r', False, (-.06, .0))), slide=.020)
    ears(P, (6 + 16 * bump(t, .30, .03), 10 - 14 * bump(t, .33, .03)), (6 + 15 * bump(t, .74, .03), 10 - 12 * bump(t, .77, .03))); tail(P, lambda i: 2.0 * sin2(2 * t - .08 * i) + flick(t, .38, i, 34) - flick(t, .80, i, 30), lambda i: -3 if i == 0 else 0); return P, err
GRAZE_TURN, GRAZE_ALONG = (8, 34, 46), (.16, .46, .77)


def idle(t):
    """six seconds: two breaths, seven chews, a look aside, ears and tail"""
    P = Pose(); sh = sin2(t); br = np.sin(2 * np.pi * 2 * t); look = sin2(t - .2); hips = (rad(.3), rad(1.0) * sh, rad(.5) * sh); chest = (rad(.3) - rad(.35) * br, rad(.6) * sh, rad(.4) * sh)
    body(P, hips, V(.012 * sh, 0, -.008), chest, (rad(7 + 1.6 * sin2(t + .1) + .7 * br), rad(-.6) * sh, rad(3.5) * look), (rad(-5 - 1.5 * sin2(t + .05)), rad(1.5) * look, rad(3) * look)); ch = 2 * np.pi * 7 * t
    P.turn('jaw', Rz(rad(3.2) * np.sin(ch)) @ Rx(rad(.9) * (1 - np.cos(ch + .5)))); P.turn('belly', move=V(0, 0, -.004 * br)); P.scale['belly'] = 1 + .028 * br; err = stand(P, (('l', True, (-.02, 0)), ('r', True, (.03, 0)), ('l', False, (-.03, 0)), ('r', False, (.05, 0))))
    ears(P, (4 * sin2(t) + 22 * bump(t, .22, .025) - 12 * bump(t, .27, .025), 5 * sin2(t + .3) - 9 * bump(t, .24, .03)), (-4 * sin2(t + .2) + 20 * bump(t, .63, .025), 4 * sin2(t) - 10 * bump(t, .65, .03) + 8 * bump(t, .70, .03))); tail(P, lambda i: 2.6 * sin2(t - .05 * i) + flick(t, .50, i, 32)); return P, err


CLIPS = {'walk': (walk, WALK), 'graze': (graze, GRAZE), 'idle': (idle, IDLE)}


def matrices(P, rest):
    out = {}; M = {}
    for n in ORDER:
        A = np.eye(4); A[:3, :3] = P.R[n] @ rest[n][:3, :3]; A[:3, 3] = P.h[n]; M[n] = A; p = PARENT[n]; L = np.linalg.inv(M[p] @ np.linalg.inv(rest[p]) @ rest[n]) @ A if p else np.linalg.inv(rest[n]) @ A; out[n] = L
    return out


def animate(arm):
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}; arm.animation_data_create(); info = {}
    for name, (fn, sec) in CLIPS.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data.action = act; N = int(round(sec * FPS)); worst = 0; last = {}
        for i in range(N + 1):
            P, err = fn((i % N) / N); worst = max(worst, err); L = matrices(P, rest)
            for n in ORDER[1:]:
                pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; M = Matrix(L[n].tolist()); q = M.to_quaternion()
                if n in last and q.dot(last[n]) < 0: q.negate()
                last[n] = q.copy(); pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i); loc = M.to_translation()
                if n in ('hips', 'belly', 'neck1', 'neck2', 'neck3', 'head') or n.startswith('scapula'): pb.location = loc; pb.keyframe_insert('location', frame=i); 
                if n == 'belly': k = P.scale.get(n, 1.); pb.scale = (k, k ** .4, k); pb.keyframe_insert('scale', frame=i)
        for lay in act.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves: fc.keyframe_points.foreach_set('interpolation', np.ones(len(fc.keyframe_points), 'i4')); fc.update()
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = N; act.use_cyclic = True; info[name] = dict(seconds=sec, frames=N, reach_error_mm=round(worst * 1000, 1)); print(name, info[name], flush=True)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    return info
