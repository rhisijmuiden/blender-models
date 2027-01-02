"""Skeleton, skin weights and the looping animations of horse and rider."""
import numpy as np, bpy
from mathutils import Matrix
import horse_shape as HS, rider_shape as RS
from horse_field import V, smooth
from horse_shape import head, head_coords

FPS = 30
pt = lambda x, f, z: V(x, -f, z)                                     # shape coordinates -> Blender
unit = lambda v: v / np.maximum(np.linalg.norm(v), 1e-12)
TAILLINE = [(0, -.800, 1.372), (0, -.905, 1.345), (0, -.964, 1.190), (0, -.979, .985), (0, -.977, .760), (0, -.958, .480)]
LIMB = {'front': [(.100, .300, 1.400), (.142, .550, 1.080), (.126, .350, .905), (.120, .405, .490), (.120, .400, .172), (.120, .446, .092), (.120, .530, .012)], 'hind': [(.112, -.570, 1.190), (.150, -.440, .930), (.126, -.752, .585), (.124, -.728, .182), (.124, -.684, .092), (.124, -.600, .012)]}
FRONT, HIND = ('scapula', 'upperarm', 'forearm', 'cannon_front', 'pastern_front', 'hoof_front'), ('thigh', 'shin', 'cannon_hind', 'pastern_hind', 'hoof_hind')


def bones(kind):
    hp = lambda x, h, d: tuple(head(x, h, d)); ue = HS.ear_frame()[0]; eb = head(*HS.EAR['base']); B = []; add = lambda n, p, a, b: B.append((n, p, pt(*a), pt(*b)))
    add('root', None, (0, 0, 0), (0, .25, 0)); add('hips', 'root', (0, -.58, 1.28), (0, -.36, 1.30)); add('spine1', 'hips', (0, -.36, 1.30), (0, -.16, 1.27)); add('spine2', 'spine1', (0, -.16, 1.27), (0, .16, 1.25)); add('chest', 'spine2', (0, .16, 1.25), (0, .42, 1.20)); add('belly', 'spine1', (0, -.10, .98), (0, -.10, .84))
    add('neck1', 'chest', (0, .42, 1.20), (0, .58, 1.315)); add('neck2', 'neck1', (0, .58, 1.315), (0, .76, 1.450)); add('neck3', 'neck2', (0, .76, 1.450), (0, .955, 1.595)); add('head', 'neck3', (0, .955, 1.595), hp(0, .54, -.05)); add('jaw', 'head', hp(0, .12, -.12), hp(0, .53, -.10))
    for s, n in ((1, 'l'), (-1, 'r')): m = lambda p: (p[0] * s, p[1], p[2]); add('ear_' + n, 'head', m(eb + ue * .01), m(eb + ue * .16))
    for i in range(5): add(f'tail{i + 1}', f'tail{i}' if i else 'hips', TAILLINE[i], TAILLINE[i + 1])
    for s, n in ((1, 'l'), (-1, 'r')):
        m = lambda p: (p[0] * s, p[1], p[2])
        for (names, top), q in (((FRONT, 'chest'), LIMB['front']), ((HIND, 'hips'), LIMB['hind'])):
            for i, k in enumerate(names): add(f'{k}_{n}', f'{names[i - 1]}_{n}' if i else top, m(q[i]), m(q[i + 1]))
    if kind == 'rider':
        add('rider_hips', 'spine2', RS.SEAT, (0, -.028, 1.700)); add('rider_spine', 'rider_hips', (0, -.028, 1.700), (0, -.022, 1.860)); add('rider_chest', 'rider_spine', (0, -.022, 1.860), RS.NECK0); add('rider_neck', 'rider_chest', RS.NECK0, RS.HEAD0); add('rider_head', 'rider_neck', RS.HEAD0, (0, .025, 2.40))
        for s, n in ((1, 'l'), (-1, 'r')):
            m = lambda p: (p[0] * s, p[1], p[2])
            for names, top, q in ((('upperarm', 'forearm', 'hand'), 'rider_chest', (RS.SHOULDER, RS.ELBOW, RS.WRIST, RS.HAND + RS.HAND - RS.WRIST)), (('thigh', 'shin', 'foot'), 'rider_hips', (RS.HIP, RS.KNEE, RS.ANKLE, RS.BALL))):
                for i, k in enumerate(names): add(f'rider_{k}_{n}', f'rider_{names[i - 1]}_{n}' if i else top, m(q[i]), m(q[i + 1]))
    return B


def setup(kind):
    global BONES, ORDER, PARENT, H, E, IX, KIND
    KIND = kind; BONES = bones(kind); ORDER = [b[0] for b in BONES]; PARENT = {b[0]: b[1] for b in BONES}; H = {b[0]: b[2] for b in BONES}; E = {b[0]: b[3] for b in BONES}; IX = {n: i for i, n in enumerate(ORDER)}


def armature(scale):
    a = bpy.data.armatures.new('Skeleton'); o = bpy.data.objects.new('Skeleton', a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in BONES: b = a.edit_bones.new(n); b.head = h * scale; b.tail = t * scale; b.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return o


# ---------------------------------------------------------------- weights
def joint(P, J, a, b, w, skew=0.):
    """0 on the side of the bone that comes from a, 1 on the side that goes to b, blended over +-w round the joint J"""
    J, a, b = V(*J), V(*a), V(*b); n = unit(unit(J - a) + unit(b - J)); return smooth(((P - J) @ n + w + skew) / (2 * w))


def chain(W, names, Q, P, m, widths):
    """spreads the mask m over the bones of a limb. Q = joints"""
    rest = m.copy()
    for i, n in enumerate(names):
        if i == len(names) - 1: W[:, IX[n]] += rest; break
        t = joint(P, Q[i + 1], Q[i], Q[i + 2], widths[i]); W[:, IX[n]] += rest * (1 - t); rest = rest * t


def spine(P):
    """weights along back and neck"""
    x, f, z = P.T; W = np.zeros((len(P), len(ORDER))); line = np.interp(f, [.30, .44, .58, .76, .92, .98], [1.24, 1.20, 1.315, 1.45, 1.57, 1.62]); up = smooth((f - .34) / .16); g = f + .78 * up * (z - line) * np.where(z > line, .85, 1.); g = np.where(f < .30, f, g)
    C = [('hips', -.48), ('spine1', -.24), ('spine2', .02), ('chest', .27), ('neck1', .53), ('neck2', .70), ('neck3', .87), ('head', 1.02)]
    for i, (n, c) in enumerate(C):
        v = np.ones(len(P))
        if i: v = v * smooth((g - C[i - 1][1]) / (c - C[i - 1][1]))
        if i < len(C) - 1: v = v * (1 - smooth((g - c) / (C[i + 1][1] - c)))
        W[:, IX[n]] = v
    return W


def mirrored(Q, s): return [(q[0] * s, q[1], q[2]) for q in Q]


def horse_weights(P, L, names, F):
    """trunk by its place along the back, legs along their bones, then evened out over the skin"""
    x, f, z = P.T; ax = np.abs(x); W = np.zeros((len(P), len(ORDER))); isl = np.zeros(len(P), 'i4') - 1; isl[F.ravel()] = np.repeat(L, 3); nm = np.array([n.split('|')[1].rstrip('~') for n in names] + ['none']); I = nm[isl]
    fo, hi = np.isin(I, ['foreo', 'forei', 'fores']), np.isin(I, ['hindo', 'hindi', 'hinds'])
    mf = smooth((f - .11) / .24) * smooth((.72 - .10 * smooth((z - 1.05) / .25) - f) / .17) * smooth((ax - .010) / .11) * smooth((1.44 - z) / .20); mf = mf * (1 - .85 * smooth((.94 - z) / .14) * smooth((.34 - f) / .10) * (ax < .10)); mf = np.maximum(mf, fo * 1.)
    low = smooth((.90 - z) / .12) * smooth((ax - .03) / .05) * smooth((.17 - np.abs(f - .395)) / .05); mf = np.maximum(mf, low)
    mh = smooth((-.27 - f) / .30) * smooth((ax - .008) / .12) * smooth((1.44 - z) / .22); mh = np.maximum(mh, hi * 1.); mh = np.maximum(mh, smooth((.98 - z) / .14) * smooth((ax - .035) / .05) * (f < -.42))
    for s, n in ((1, 'l'), (-1, 'r')):
        k = x * s > 0; chain(W, [f'{b}_{n}' for b in FRONT], mirrored(LIMB['front'], s), P, mf * k, (.13, .055, .040, .022, .012)); chain(W, [f'{b}_{n}' for b in HIND], mirrored(LIMB['hind'], s), P, mh * k, (.085, .040, .022, .012))
    hx, h, d = head_coords(P); hd = np.isin(I, ['head', 'earf', 'earb', 'eye']); W = W + spine(P) * np.clip(1 - W.sum(1), 0, 1)[:, None]
    stiff = hd * smooth((h - .30 * np.clip(-d, 0, .3) + .045) / .075)
    b = .55 * np.exp(-((f + .06) / .20) ** 2 - ((z - .88) / .14) ** 2) * (1 - np.clip(mf + mh, 0, 1)) * ~hd; W *= (1 - b)[:, None]; W[:, IX['belly']] += b
    k, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True); inv = inv.ravel(); T = inv[F]; e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]; ln = 1 / np.maximum(np.linalg.norm(k[e[:, 0]] - k[e[:, 1]], axis=1), .006); first = np.zeros(len(k), 'i4'); first[inv] = np.arange(len(P)); w = W[first]; zz = k[:, 2]
    soft = smooth((zz - .74) / .20) * (1 - stiff[first]) * np.where(np.isin(I[first], ['earf', 'earb']), 0, 1)
    for _ in range(16):
        A = np.zeros_like(w); c = np.zeros(len(w)); np.add.at(A, e[:, 0], w[e[:, 1]] * ln[:, None]); np.add.at(A, e[:, 1], w[e[:, 0]] * ln[:, None]); np.add.at(c, e[:, 0], ln); np.add.at(c, e[:, 1], ln); w = w + (A / np.maximum(c, 1e-9)[:, None] - w) * (soft * .6)[:, None]
    W = w[inv]

    def put(m, n): W[:] = W * (1 - m)[:, None]; W[:, IX[n]] += m
    put(stiff, 'head'); jw = hd * np.where(h > .44, smooth((-.0770 - d + .0012) / .0024), smooth((-.0770 - d + .030) / .07)) * smooth((h - .12) / .17) * (np.abs(d) < .3); put(jw * (stiff > .9) * ~np.isin(I, ['eye']), 'jaw')
    dock = smooth((-.815 - f) / .05) * (ax < .05) * (z > 1.25) * ~np.isin(I, ['hindo', 'hindi']); dock = dock * smooth((.050 - ax) / .012); put(dock, 'tail1')
    u = HS.ear_frame()[0]; eb = head(*HS.EAR['base']); A = np.abs(P) * V(1, 0, 0) + P * V(0, 1, 1) - eb; t = A @ u; ear = (np.isin(I, ['earf', 'earb']) | (hd & (t > .0) & (np.linalg.norm(A - np.outer(t, u), axis=1) < .035))) * smooth((t + .004) / .045); put(ear * (x > 0), 'ear_l'); put(ear * (x < 0), 'ear_r'); return W


def torso(P, arms=True):
    x, f, z = P.T; W = np.zeros((len(P), len(ORDER))); C = [('rider_hips', 1.62), ('rider_spine', 1.755), ('rider_chest', 1.90), ('rider_neck', 2.13)]
    for i, (n, c) in enumerate(C):
        v = np.ones(len(P))
        if i: v = v * smooth((z - C[i - 1][1] - (.13 if i == 3 else 0)) / (c - C[i - 1][1] - (.13 if i == 3 else 0)))
        if i < 3: q = C[i + 1][1]; l = c + (.13 if i == 2 else 0); v = v * (1 - smooth((z - l) / (q - l)))
        W[:, IX[n]] = v
    if arms:
        for s, n in ((1, 'l'), (-1, 'r')):
            A = P * V(s, 1, 1); d = unit(RS.ELBOW - RS.SHOULDER); a = smooth(((A - RS.SHOULDER) @ unit(d + V(.9, 0, 0)) + .045) / .11) * (A[:, 0] > .09); e = joint(A, RS.ELBOW, RS.SHOULDER, RS.WRIST, .038); W *= (1 - a)[:, None]; W[:, IX['rider_upperarm_' + n]] += a * (1 - e); W[:, IX['rider_forearm_' + n]] += a * e
    return W


def legs(P, boot=False):
    x, f, z = P.T; W = np.zeros((len(P), len(ORDER)))
    for s, n in ((1, 'l'), (-1, 'r')):
        A = P * V(s, 1, 1); k = (A[:, 0] > 0) * 1.; d = unit(RS.KNEE - RS.HIP); a = k * smooth(((A - RS.HIP) @ d + .015) / .13); e = joint(A, RS.KNEE, RS.HIP, RS.ANKLE, .050); g = joint(A, RS.ANKLE, RS.KNEE, RS.ANKLE + V(0, .02, -.1), .030) if boot else 0
        W[:, IX['rider_hips']] += k * (1 - a); W[:, IX['rider_thigh_' + n]] += a * (1 - e); W[:, IX['rider_shin_' + n]] += a * e * (1 - g); W[:, IX['rider_foot_' + n]] += a * e * g
    W[x == 0, IX['rider_hips']] = 1; return W


def weights(M, names, rules):
    P = M['X']; W = np.zeros((len(P), len(ORDER))); r = M['R']; R = np.array(rules)[r]; fl = [f for f in range(len(M['F']))]; x, f, z = P.T; hp = np.isin(R, ['horse']); ft = hp[M['F'][:, 0]]
    u, inv = np.unique(M['F'][ft], return_inverse=True); HW = horse_weights(P[u], M['L'][ft], names, inv.reshape(-1, 3)); W[u] = HW; one = lambda m, n, w=1.: W.__setitem__((np.nonzero(m)[0], IX[n]), w if np.isscalar(w) else w[m])
    near = np.isin(R, ['near', 'mane', 'trace'])
    if near.any():
        i = np.nonzero(near)[0]; src = P[u]
        for a in range(0, len(i), 400):
            j = i[a:a + 400]; d = np.sqrt(((P[j][:, None] - src[None]) ** 2).sum(2)); k = np.argsort(d, 1)[:, :8]; w = 1 / (np.take_along_axis(d, k, 1) + .01) ** 2; W[j] = (HW[k] * w[:, :, None]).sum(1) / w.sum(1)[:, None]
    for n in ('head', 'spine2', 'rider_head', 'rider_hips'):
        if n in IX: one(R == n, n)
    t = np.array([q[2] for q in TAILLINE]); m = R == 'tail'
    if m.any():
        c = np.ones(len(P)); s = np.where(z > 1.30, np.clip(-(f + .80) / .12, 0, 1), np.interp(-z, -np.array(TAILLINE)[1:, 2], [1, 2, 3, 4, 5]))
        for i in range(5): w = (1 if i == 0 else smooth((s - i + .28) / .56)) * (1 if i == 4 else 1 - smooth((s - i - 1 + .28) / .56)); W[m, IX[f'tail{i + 1}']] = w[m] if not np.isscalar(w) else w
        st = smooth((-.775 - f) / .05); W[m] *= st[m][:, None]; W[m, IX['hips']] += (1 - st)[m]
    one(R == 'kit', 'chest'); m = R == 'trace'; q = smooth((f - .24) / .16); W[m] *= (1 - q[m])[:, None]; W[m, IX['chest']] += q[m]          # a wooden frame does not bend with the neck
    m = R == 'line'; q = smooth((1.34 - f) / .80); one(m, 'head', 1 - q); one(m, 'chest', q)
    if KIND == 'rider':
        for n, fn in (('torso', lambda p: torso(p)), ('leg', legs), ('boot', lambda p: legs(p, True))):
            m = R == n; W[m] = fn(P[m])
        m = R == 'neck_'; a = torso(P[m], False); W[m] = a; m = R == 'head_'; k = smooth((z - 2.115) / .060); one(m, 'rider_head', k); W[m, IX['rider_neck']] = (1 - k)[m]
        for s, n in ((1, 'l'), (-1, 'r')):
            A = P * V(s, 1, 1); m = (R == 'hand') & (x * s > 0); k = joint(A, RS.WRIST, RS.ELBOW, RS.HAND, .028, .0); one(m, 'rider_hand_' + n, k); one(m, 'rider_forearm_' + n, 1 - k); m = (R == 'rider_foot') & (x * s > 0); one(m, 'rider_foot_' + n); m = (R == 'fender') & (x * s > 0); k = smooth((1.25 - z) / .34); one(m, 'rider_foot_' + n, k); one(m, 'spine2', 1 - k)
        m = R == 'rein'; q = np.clip((1.335 - f) / (1.335 - .36), 0, 1); one(m, 'head', 1 - q); one(m, 'rider_hand_l', q)
        b = .80 * np.sin(np.pi * np.clip((q - .08) / .74, 0, 1)) ** .8; W[m] *= (1 - b[m])[:, None]; k = smooth((q - .25) / .30); k2 = smooth((q - .48) / .24); W[m, IX['neck3']] += (b * (1 - k))[m]; W[m, IX['neck2']] += (b * k * (1 - k2))[m]; W[m, IX['neck1']] += (b * k * k2)[m]; m = R == 'bight'; q = smooth((x + .045) / .09); one(m, 'rider_hand_l', q); one(m, 'rider_hand_r', 1 - q); m = R == 'tailrein'; q = smooth((1.78 - z) / .30); one(m, 'rider_hand_r', 1 - q); one(m, 'spine2', q)
    hoof = np.isin(R, ['horse'])
    for w_, q in (('front', LIMB['front']), ('hind', LIMB['hind'])):
        for s, n in ((1, 'l'), (-1, 'r')):
            m = hoof & (x * s > .02) & (np.abs(f - q[-2][1]) < .2) & (z < .11); k = smooth((.104 - z) / .016); W[m] *= (1 - k[m])[:, None]; W[m, IX[f'hoof_{w_}_{n}']] += k[m]
    return four(W)


def four(W):
    """at most four bones; taking off the fifth weight first lets a bone fade out instead of dropping out"""
    W = np.maximum(W - np.sort(W, 1)[:, -5:-4], 0); k = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, k, 0, 1); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); W = np.maximum(W - .004, 0); bad = W.sum(1) < 1e-6; W[bad, IX['spine2']] = 1; return W / W.sum(1, keepdims=True)


# ---------------------------------------------------------------- motion
rad = np.radians
def Rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])           # + = nose down, foot backwards
def Ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])           # + = left side down
def Rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])           # + = nose to the left
yz = lambda v: v[1:]
ang = lambda v: np.arctan2(v[1], v[0])
def r2(a, v): c, s = np.cos(a), np.sin(a); return V(c * v[0] - s * v[1], s * v[0] + c * v[1])
cos2 = lambda t: np.cos(2 * np.pi * t); sin2 = lambda t: np.sin(2 * np.pi * t)
turned = lambda a: Rz(a[2]) @ Ry(a[1]) @ Rx(a[0])


class Pose:
    def __init__(s): s.R = {}; s.h = {}; s.scale = {}
    def set(s, n, R, h=None): s.R[n] = R; s.h[n] = s.at(PARENT[n], H[n]) if h is None else h
    def turn(s, n, R=np.eye(3), move=None): p = PARENT[n]; s.set(n, (s.R[p] if p else np.eye(3)) @ R, (s.at(p, H[n]) if p else H[n]) + (0 if move is None else move))
    def at(s, n, p): return s.R[n] @ (p - H[n]) + s.h[n]


def rock(p, pivot, R): return pivot + R @ (p - pivot)


def foreleg(P, n, C, hoof, past, knee, swing, slide=0.):
    """C = place of the coronet, angles of hoof and pastern in the world, bend of the knee; slide = drop of the chest between the shoulders"""
    P.turn('scapula_' + n, Rx(swing), V(0, 0, slide)); S = P.at('scapula_' + n, H['upperarm_' + n]); F = C + Rx(past) @ (H['pastern_front_' + n] - H['hoof_front_' + n]); up, lo, ca = 'upperarm_' + n, 'forearm_' + n, 'cannon_front_' + n
    a = yz(H[lo] - H[up]); b1 = yz(H[ca] - H[lo]); b2 = yz(H['pastern_front_' + n] - H[ca]); b = b1 + r2(knee, b2); xr = H['pastern_front_' + n][0] - H[up][0]; psi = 0.
    for _ in range(5):
        d = Ry(-psi) @ (F - S); D = np.hypot(d[1], d[2]); la, lb = np.hypot(*a), np.hypot(*b); g0 = ang(b) - ang(a); g0 = (g0 + np.pi) % (2 * np.pi) - np.pi; g = np.sign(g0) * np.arccos(np.clip((D * D - la * la - lb * lb) / (2 * la * lb), -1, 1)); dl = g - g0
        v = a + r2(dl, b); th = ang(V(d[1], d[2])) - ang(v); psi += np.arctan2(xr - d[0], -d[2])
    Q = Ry(psi); P.set(up, Q @ Rx(th)); P.set(lo, Q @ Rx(th + dl)); P.set(ca, Q @ Rx(th + dl + knee)); P.set('pastern_front_' + n, Rx(past)); P.set('hoof_front_' + n, Rx(hoof)); return abs(D - np.hypot(*v))


def hindleg(P, n, C, hoof, past):
    """knee and hock bend together, as they do in a horse"""
    t, s, c, p = 'thigh_' + n, 'shin_' + n, 'cannon_hind_' + n, 'pastern_hind_' + n; S = P.at('hips', H[t]); F = C + Rx(past) @ (H[p] - H['hoof_hind_' + n]); a, b, e = yz(H[s] - H[t]), yz(H[c] - H[s]), yz(H[p] - H[c]); xr = H[p][0] - H[t][0]; psi = 0.; f = lambda q: a + r2(q, b) + r2(-.06 * q, e)
    for _ in range(5):
        d = Ry(-psi) @ (F - S); D = np.hypot(d[1], d[2]); lo, hi = -.50, 1.6
        for _ in range(22):
            m = (lo + hi) / 2
            if np.hypot(*f(m)) > D: lo = m
            else: hi = m
        q = (lo + hi) / 2; v = f(q); th = ang(V(d[1], d[2])) - ang(v); psi += np.arctan2(xr - d[0], -d[2])
    Q = Ry(psi); P.set(t, Q @ Rx(th)); P.set(s, Q @ Rx(th + q)); P.set(c, Q @ Rx(th - .06 * q)); P.set(p, Rx(past)); P.set('hoof_hind_' + n, Rx(hoof)); return abs(D - np.hypot(*v))


def keys(u, K):
    """smooth curve through (time, value) points"""
    K = np.array(K, 'f8'); i = int(np.clip(np.searchsorted(K[:, 0], u, 'right') - 1, 0, len(K) - 2)); t = (u - K[i, 0]) / (K[i + 1, 0] - K[i, 0]); return K[i, 1] + (K[i + 1, 1] - K[i, 1]) * smooth(t)


WALK = dict(seconds=1.2, stride=1.56, duty=.62, mid=(-.010, -.030), narrow=.014, lift=(.085, .060), heel=32, roll=.12, load=(13, 11), fore=((0, 32), (.28, 60), (.62, 18), (.86, -6), (1, 0)), hind=((0, 32), (.28, 46), (.62, 16), (.86, -6), (1, 0)), pf=((0, 24), (.30, 70), (.65, 20), (.88, -5), (1, 0)), ph=((0, 24), (.30, 50), (.65, 18), (.88, -5), (1, 0)), knee=((0, 7), (.38, 62), (.78, 10), (1, 0)))
RUN = dict(seconds=.70, stride=2.40, duty=.345, mid=(-.060, -.060), narrow=.040, lift=(.190, .150), heel=42, roll=.11, load=(26, 22), fore=((0, 42), (.26, 96), (.60, 40), (.86, -8), (1, 0)), hind=((0, 42), (.26, 82), (.60, 30), (.86, -8), (1, 0)), pf=((0, 32), (.30, 112), (.62, 44), (.88, -6), (1, 0)), ph=((0, 32), (.30, 86), (.62, 30), (.88, -6), (1, 0)), knee=((0, 8), (.42, 96), (.78, 16), (1, 0)))


def step(p, n, front, g):
    """foot at part p of its own cycle -> coronet place, hoof, pastern and knee angles, distance from its middle place"""
    i = 0 if front else 1; b = ('hoof_front_' if front else 'hoof_hind_') + n; C0 = H[b].copy(); toe = V(C0[0], C0[1] - .088, 0.); narrow = V(-np.sign(C0[0]) * g['narrow'], 0, 0); mid = g['mid'][i]; S, D = g['stride'], g['duty']; sweep = S * D; roll, lift = g['roll'], rad(g['heel']); ground = lambda q: V(0, mid - sweep / 2 + S * q, 0) + narrow
    if p < D:
        r = lift * smooth((p - D + roll) / roll) if p > D - roll else 0.; C = rock(C0, toe, Rx(r)) + ground(p); load = np.sin(np.pi * np.clip(p / (D - .04), 0, 1)) ** .8; return C, r, -rad(g['load'][i]) * load + r * .75, rad(g['knee'][0][1]) * smooth((p - D + .09) / .09) if front else 0, ground(p)[1] - mid
    u = (p - D) / (1 - D); A = rock(C0, toe, Rx(lift)) + ground(D); Z = C0 + ground(0); v = S * (1 - D) * (1 if D > .5 else .40); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
    C = A * h00 + Z * h01 + V(0, v, 0) * (h10 + h11); C[2] = A[2] * (1 - smooth(u / .75)) + Z[2] * smooth(u / .75) + g['lift'][i] * np.sin(np.pi * u ** .9) ** 1.5
    return C, rad(keys(u, g['fore' if front else 'hind'])), rad(keys(u, g['pf' if front else 'ph'])), rad(keys(u, g['knee'])) if front else 0, C[1] - C0[1] - mid


def body(P, hips, move, chest, neck, headr, reach=0.):
    """hips and chest as turns in the world; the back shares the difference, the neck has its own turn"""
    P.set('root', np.eye(3), H['root']); P.set('hips', turned(hips), H['hips'] + move); d = (np.array(chest) - hips) / 3
    for i, n in enumerate(('spine1', 'spine2', 'chest')): P.set(n, turned(np.array(hips) + d * (i + 1)))
    P.turn('belly'); c = np.array(neck); P.turn('neck1', turned(c * .34)); P.turn('neck2', turned(c * .34)); P.turn('neck3', turned(c * .32)); P.turn('head', turned(headr)); P.turn('jaw'); P.turn('ear_l'); P.turn('ear_r')
    for i in range(5): P.turn(f'tail{i + 1}')


def ears(P, l, r):
    """(forward/back, outwards) per ear in degrees"""
    for n, s, (a, b) in (('ear_l', 1, l), ('ear_r', -1, r)): P.turn(n, Rx(rad(a)) @ Rz(-s * rad(b)) @ Ry(s * rad(b * .4)))


def tail(P, side, back=lambda i: 0.):
    for i in range(5): P.turn(f'tail{i + 1}', Ry(rad(side(i))) @ Rx(rad(back(i))))


# ---- the rider ----
def basis(a, b):
    """axes of a bent limb: along a, in the plane of a and b"""
    x = unit(a); n = np.cross(a, b); n = unit(n); return np.stack([x, np.cross(n, x), n], 1)


def two(P, up, lo, end, target, out=None):
    """upper and lower bone so that the joint `end` reaches the target; the elbow or knee keeps its side. Returns what is missing"""
    p = PARENT[up]; S = P.at(p, H[up]); a, b = H[lo] - H[up], H[end] - H[lo]; la, lb = np.linalg.norm(a), np.linalg.norm(b); d = target - S; D = np.linalg.norm(d); u = d / D; full = (la + lb) * .9995; miss = max(D - full, 0); D = min(D, full)
    c = H[end] - H[up]; e = a - unit(c) * (a @ unit(c)); e = P.R[p] @ unit(e) if out is None else out; e = unit(e - u * (e @ u)); k = (la * la - lb * lb + D * D) / (2 * D); q = S + u * k + e * np.sqrt(max(la * la - k * k, 1e-9)); B0, B1 = basis(a, b), basis(q - S, S + u * D - q); P.set(up, B1 @ B0.T)
    F0 = np.stack([unit(b), np.cross(B0[:, 2], unit(b)), B0[:, 2]], 1); w = unit(S + u * D - q); F1 = np.stack([w, np.cross(B1[:, 2], w), B1[:, 2]], 1); P.set(lo, F1 @ F0.T); return miss


def rider(P, hips, chest, neck, look, seat=V(0, 0, 0), hands=V(0, 0, 0), swing=0., heel=0.):
    """everything as turns in the world; hands = move of the hands against the saddle, swing = lower legs backwards"""
    if KIND != 'rider': return 0
    P.set('rider_hips', turned(hips), P.at('spine2', H['rider_hips']) + seat); m = (np.array(hips) + chest) / 2; P.set('rider_spine', turned(m)); P.set('rider_chest', turned(chest)); P.set('rider_neck', turned((np.array(chest) + neck) / 2)); P.set('rider_head', turned(look)); miss = 0
    for s, n in ((1, 'l'), (-1, 'r')):
        rest = H['rider_hand_' + n]; lift = V(.0, -.012, .020) if n == 'l' else V(-.045, .035, -.022); w = P.at('spine2', rest) + hands + lift; miss = max(miss, two(P, 'rider_upperarm_' + n, 'rider_forearm_' + n, 'rider_hand_' + n, w)); P.set('rider_hand_' + n, P.R['spine2'] @ Rx(rad(-4)) @ Rz(rad(-6 * s)))
        a = P.at('spine2', H['rider_foot_' + n]) + V(0, swing * 1., abs(swing) * .15); miss = max(miss, two(P, 'rider_thigh_' + n, 'rider_shin_' + n, 'rider_foot_' + n, a)); P.set('rider_foot_' + n, turned((rad(-4) + heel, 0, rad(7 * s))))
    return miss


def walk(t):
    P = Pose(); g = WALK; hips = (rad(.6) - .012 * cos2(2 * (t - .07)), rad(2.2) * cos2(t - .81), rad(-3.0) * cos2(t)); chest = (hips[0] * .6, rad(1.5) * cos2(t - .06), rad(-2.0) * cos2(t - .25)); nod = rad(3.2) * cos2(2 * (t - .36))
    body(P, hips, V(.012 * cos2(t - .31), 0, -.022 + .009 * cos2(2 * (t - .32))), chest, (rad(9) + nod, -chest[1], -chest[2] * .8), (rad(-3) - nod * .5, 0, -chest[2] * .2)); err = 0; P.turn('belly', move=V(.006 * sin2(t - .1), 0, .004 * cos2(2 * t - .2)))
    for n, front, o in (('l', False, 0.), ('l', True, .25), ('r', False, .5), ('r', True, .75)):
        C, r, past, knee, off = step((t - o) % 1, n, front, g); err = max(err, foreleg(P, n, C, r, past, knee, rad(12) * off / (g['stride'] * g['duty'] / 2)) if front else hindleg(P, n, C, r, past))
    ears(P, (4 * sin2(2 * t), 3 * cos2(2 * t)), (4 * sin2(2 * t + .1), 3 * cos2(2 * t + .1))); tail(P, lambda i: (1.8 + 1.5 * i ** .8) * sin2(t - .07 * i + .2), lambda i: (-2 if i < 2 else 1) + 1.2 * cos2(2 * t - .1 * i))
    w = cos2(2 * (t - .30)); miss = rider(P, (rad(1.5) * w, hips[1] * .55, hips[2] * .5), (rad(2) - rad(1.6) * w, -hips[1] * .25, chest[2] * .3), (rad(1), 0, 0), (rad(3) - rad(.8) * w, -hips[1] * .15, rad(2.0) * sin2(t)), V(-.006 * cos2(t - .31), .010 * w, 0), V(0, -.022 * cos2(2 * (t - .36)), -.006 * w), .012 * cos2(2 * t)); return P, err, miss


def run(t):
    """easy canter on the left lead: right hind, left hind with right fore, left fore, and a moment in the air"""
    P = Pose(); g = RUN; pitch = rad(1.0) + rad(3.6) * cos2(t - .47); rise = .030 * cos2(t - .87); hips = (pitch + rad(4) * cos2(t - .87), rad(1.2) * cos2(t - .2), rad(2.0)); chest = (pitch * .92, rad(1.0) * cos2(t - .3), rad(1.0)); nod = rad(7.0) * cos2(t - .53)
    lever = V(0, 0, 0) + (np.eye(3) - turned((pitch, 0, 0))) @ (V(0, .0, 1.27) - H['hips']); body(P, hips, V(0, 0, -.052 + rise) + lever, chest, (rad(13) + nod - pitch * .4, 0, rad(-1.5)), (rad(-9) - nod * .55, 0, rad(-.5))); err = 0; P.turn('belly', move=V(0, .008 * cos2(t - .4), .007 * cos2(t - .2)))
    for n, front, o in (('r', False, 0.), ('l', False, .17), ('r', True, .21), ('l', True, .41)):
        C, r, past, knee, off = step((t - o) % 1, n, front, g); err = max(err, foreleg(P, n, C, r, past, knee, rad(17) * np.clip(off / (g['stride'] * g['duty'] / 2), -1.1, 1.1)) if front else hindleg(P, n, C, r, past))
    ears(P, (12 + 3 * sin2(t), 2), (12 + 3 * sin2(t + .1), 2)); tail(P, lambda i: 2.0 * sin2(t - .08 * i), lambda i: (16, 12, 4, -3, -4)[i] + (4 + 1.3 * i) * cos2(t - .25 - .10 * i))
    w = cos2(t - .47); miss = rider(P, (pitch * .55 + rad(2.5) * cos2(t - .05), 0, rad(.5)), (rad(7) + rad(2.5) * cos2(t - .55), 0, 0), (rad(4), 0, 0), (rad(3) + rad(1.2) * w, 0, 0), V(0, -.006 * w, .010 + .014 * cos2(t - .95)), V(0, -.050 * cos2(t - .53) - .03, .020 - .012 * w), .022 * cos2(t - .2), rad(-2)); return P, err, miss


def bump(t, at, w): d = (t - at + .5) % 1 - .5; return np.exp(-(d / w) ** 2)
def flick(t, at, i, a): return a * ((.25 + .30 * i) * (bump(t, at + .012 * i, .030) - .75 * bump(t, at + .065 + .012 * i, .034)))


def stand(P, offs, slide=0., rest=None):
    """feet on fixed places; `rest` = the hind foot that stands on its toe"""
    err = 0
    for n, front, (dy, dx) in offs:
        b = ('hoof_front_' if front else 'hoof_hind_') + n; r = rad(26) if rest == n and not front else 0.; C = (rock(H[b], V(H[b][0], H[b][1] - .088, 0), Rx(r)) if r else H[b]) + V(dx, dy, 0); err = max(err, foreleg(P, n, C, 0., rad(-4), 0., rad(12) * dy / .39, slide) if front else hindleg(P, n, C, r, rad(-3) + r * .6))
    return err


LIPS = pt(*head(0, .555, -.085)); WITHERS = pt(0, .34, 1.482); CREST = {'neck1': pt(0, .43, 1.482), 'neck2': pt(0, .585, 1.555), 'neck3': pt(0, .74, 1.640), 'head': pt(0, .945, 1.700)}


def lowered_neck(P, lips, face, turns, places, swing, sag=.03):
    """puts the muzzle on a place and lays the top line of the neck nearly straight between withers and nape"""
    hd = lips - face @ (LIPS - H['head']); nape = hd + face @ (CREST['head'] - H['head']); a = P.at('chest', WITHERS); line = nape - a; out = unit(np.cross(V(1, 0, 0), line)); out = out * np.sign(out[2])
    for n, r, u in zip(('neck1', 'neck2', 'neck3'), turns, places): R = Rz(rad(swing * u)) @ Rx(rad(r)); P.set(n, R, a + line * u + out * sag * 4 * u * (1 - u) - R @ (CREST[n] - H[n]))
    P.set('head', face, hd); return np.linalg.norm(line)


def graze(t):
    """six seconds with the head low; under the rider it only sniffs at the grass and keeps the reins"""
    b = (t * 6) % 1; bite = np.sin(np.pi * np.clip(b / .55, 0, 1)) ** 2; tug = np.exp(-((b - .68) / .10) ** 2); sh = sin2(t); arc = sin2(t - .12); low = KIND != 'rider'; P = Pose(); br = np.sin(2 * np.pi * 2 * t)
    if low:
        hips = (rad(2.5), rad(1.0) * sh, rad(.6) * sh); body(P, hips, V(.012 * sh, 0, -.020), (rad(7), rad(.8) * sh, rad(.9) * arc), (0, 0, 0), (0, 0, 0)); face = Rz(rad(8) * arc) @ Ry(rad(3) * arc) @ Rx(rad(16 - 4 * tug + 2 * bite)); lips = pt(.10 * arc + .012 * sh, 1.13 - .03 * tug, .055 + .02 * tug + .006 * (1 - bite)); ln = lowered_neck(P, lips, face, (26, 62, 70), (.12, .42, .74), 7 * arc); slide = .03
    else: body(P, (rad(.8), rad(1.0) * sh, rad(.5) * sh), V(.010 * sh, 0, -.010), (rad(2.0), rad(.6) * sh, rad(.5) * sh), (rad(47 + 1.2 * br - 1.5 * tug), rad(-.5) * sh, rad(5) * arc), (rad(2 + 2.5 * bite - 3 * tug), rad(1.5) * arc, rad(3) * arc)); slide = 0.
    P.turn('jaw', Rx(rad(3.4) * bite) @ Rz(rad(2.0) * np.sin(2 * np.pi * b))); P.turn('ear_l'); P.turn('ear_r'); P.turn('belly'); P.scale['belly'] = 1 + .018 * br; err = stand(P, (('l', True, (-.12, .0)), ('r', True, (.09, .0)), ('l', False, (.05, .0)), ('r', False, (-.05, .0))), slide)
    ears(P, (4 + 16 * bump(t, .30, .03), 4 + 14 * bump(t, .33, .03)), (4 + 15 * bump(t, .74, .03), 4 + 12 * bump(t, .77, .03))); tail(P, lambda i: 2.0 * sin2(2 * t - .08 * i) + flick(t, .38, i, 30) - flick(t, .80, i, 26), lambda i: -2 if i < 2 else 0)
    miss = rider(P, (rad(1), rad(.8) * sh, 0), (rad(4) - rad(.6) * br, rad(-.5) * sh, rad(3) * sin2(t - .1)), (rad(5), 0, rad(6) * sin2(t - .1)), (rad(9 - 3 * sin2(t + .1)), 0, rad(20) * sin2(t - .12)), V(0, 0, 0), V(0, -.075, -.010 + .004 * br)); return P, err, miss


def idle(t):
    """six seconds: two breaths, a look aside, ears and tail; one hind foot rests on its toe"""
    P = Pose(); sh = sin2(t); br = np.sin(2 * np.pi * 2 * t); look = sin2(t - .2); hips = (rad(.3), rad(-2.2) + rad(.8) * sh, rad(.5) * sh); chest = (rad(.3) - rad(.35) * br, rad(.5) * sh, rad(.4) * sh)
    body(P, hips, V(.016 + .010 * sh, 0, -.014), chest, (rad(6 + 1.8 * sin2(t + .1) + .7 * br), rad(-.5) * sh, rad(4.0) * look), (rad(-3 - 1.5 * sin2(t + .05)), rad(1.5) * look, rad(3.5) * look)); ch = 2 * np.pi * 5 * t; P.turn('jaw', Rx(rad(.6) * (1 - np.cos(ch)) * bump(t, .62, .12))); P.turn('belly', move=V(0, 0, -.003 * br)); P.scale['belly'] = 1 + .024 * br
    err = stand(P, (('l', True, (-.02, 0)), ('r', True, (.03, 0)), ('l', False, (.02, 0)), ('r', False, (-.075, 0))), rest='r')
    ears(P, (4 * sin2(t) + 20 * bump(t, .22, .03) - 12 * bump(t, .29, .03), 3 + 14 * bump(t, .24, .03)), (-4 * sin2(t + .2) + 18 * bump(t, .63, .03), 3 + 12 * bump(t, .65, .03) + 10 * bump(t, .84, .03))); tail(P, lambda i: 2.2 * sin2(t - .05 * i) + flick(t, .50, i, 30), lambda i: -2 if i < 2 else 0)
    miss = rider(P, (rad(.5), rad(1.2) + rad(.6) * sh, rad(1.5) * look), (rad(2.5) - rad(.8) * br, rad(-.8) * sh, rad(7) * look), (rad(2), 0, rad(16) * look), (rad(1 + 2.5 * sin2(t + .1)), rad(1.5) * look, rad(34) * sin2(t - .2 + .03 * sin2(2 * t))), V(0, 0, .0), V(0, .004 * look, .004 * br)); return P, err, miss


CLIPS = {'idle': (idle, 6.0), 'graze': (graze, 6.0), 'walk': (walk, WALK['seconds']), 'run': (run, RUN['seconds'])}


def matrices(P, rest, scale):
    out = {}; M = {}
    for n in ORDER: A = np.eye(4); A[:3, :3] = P.R[n] @ rest[n][:3, :3]; A[:3, 3] = P.h[n] * scale; M[n] = A; p = PARENT[n]; out[n] = np.linalg.inv(M[p] @ np.linalg.inv(rest[p]) @ rest[n]) @ A if p else np.linalg.inv(rest[n]) @ A
    return out


def animate(arm, scale):
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}; arm.animation_data_create(); info = {}
    for name, (fn, sec) in CLIPS.items():
        act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data.action = act; N = int(round(sec * FPS)); worst = [0, 0]; last = {}; lowest = 9
        for i in range(N + 1):
            P, err, miss = fn((i % N) / N); worst = [max(worst[0], err), max(worst[1], miss)]; L = matrices(P, rest, scale); moves = ('hips', 'belly', 'neck1', 'neck2', 'neck3', 'head', 'rider_hips')
            for n in ORDER[1:]:
                pb = arm.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; M = Matrix(L[n].tolist()); q = M.to_quaternion()
                if n in last and q.dot(last[n]) < 0: q.negate()
                last[n] = q.copy(); pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i)
                if n in moves or n.startswith('scapula'): pb.location = M.to_translation(); pb.keyframe_insert('location', frame=i)
                if n == 'belly': k = P.scale.get(n, 1.); pb.scale = (k, k ** .4, k); pb.keyframe_insert('scale', frame=i)
        for lay in act.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves: fc.keyframe_points.foreach_set('interpolation', np.ones(len(fc.keyframe_points), 'i4')); fc.update()
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = N; act.use_cyclic = True; info[name] = dict(seconds=round(N / FPS, 3), frames=N, legs_miss_mm=round(worst[0] * 1000, 1), rider_miss_mm=round(worst[1] * 1000, 1)); print(name, info[name], flush=True)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    return info
