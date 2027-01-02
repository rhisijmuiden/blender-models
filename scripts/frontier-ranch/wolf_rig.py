"""Skeleton, skin weights and the four looping animations of the wolf."""
import numpy as np, bpy
from mathutils import Matrix
import wolf_shape as shape
from wolf_shape import V, head, head_coords, smooth
from wolf_paint import HEAD, EARF, EARB, FOREO, FOREI, HINDO, HINDI, FSOLE, HSOLE, TAIL, EYE

FPS = 30
pt = lambda x, f, z: V(x, -f, z)                                     # shape coordinates -> Blender
SPINE = [('hips', (0, -.33, .69)), ('spine1', (0, -.20, .70)), ('spine2', (0, -.05, .70)), ('chest', (0, .09, .69)), ('neck1', (0, .265, .670)), ('neck2', (0, .335, .716)), ('neck3', (0, .395, .768)), ('head', (0, .452, .828))]
FORE = [(.055, .205, .765), (.080, .318, .560), (.074, .190, .435), (.068, .214, .165), (.069, .243, .034), (.069, .295, .012)]
HIND = [(.066, -.335, .640), (.085, -.258, .447), (.069, -.450, .252), (.068, -.412, .034), (.068, -.363, .012)]
TAILS = [(0, -.420, .692), (0, -.478, .645), (0, -.515, .550), (0, -.533, .455), (0, -.535, .365), (0, -.518, .250)]
FRONT, BACK = ('scapula', 'upperarm', 'forearm', 'pastern_front', 'paw_front'), ('thigh', 'shin', 'pastern_hind', 'paw_hind')


def _bones():
    hp = lambda x, h, d: tuple(head(x, h, d)); B = []; add = lambda n, p, a, b: B.append((n, p, pt(*a), pt(*b))); add('root', None, (0, 0, 0), (0, .2, 0))
    for i, (n, a) in enumerate(SPINE): add(n, SPINE[i - 1][0] if i else 'root', a, SPINE[i + 1][1] if i + 1 < len(SPINE) else hp(0, .25, -.05))
    add('belly', 'spine2', (0, -.02, .53), (0, -.02, .43)); add('jaw', 'head', hp(0, .060, -.070), hp(0, .25, -.082)); eb = head(*shape.EAR['base']); ue = shape.ear_frame()[0]
    for s, n in ((1, 'l'), (-1, 'r')): m = lambda p: (p[0] * s, p[1], p[2]); add('ear_' + n, 'head', m(eb + ue * .012), m(eb + ue * .10))
    for i in range(5): add(f'tail{i + 1}', f'tail{i}' if i else 'hips', TAILS[i], TAILS[i + 1])
    for names, J, top in ((FRONT, FORE, 'chest'), (BACK, HIND, 'hips')):
        for s, n in ((1, 'l'), (-1, 'r')):
            for i, k in enumerate(names): a, b = J[i], J[i + 1]; add(f'{k}_{n}', top if i == 0 else f'{names[i - 1]}_{n}', (a[0] * s, a[1], a[2]), (b[0] * s, b[1], b[2]))
    return B
BONES = _bones(); ORDER = [b[0] for b in BONES]; PARENT = {b[0]: b[1] for b in BONES}; H = {b[0]: b[2] for b in BONES}; E = {b[0]: b[3] for b in BONES}


def armature():
    a = bpy.data.armatures.new('Skeleton'); o = bpy.data.objects.new('Skeleton', a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in BONES: b = a.edit_bones.new(n); b.head = h; b.tail = t; b.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); return o


# ---------------------------------------------------------------- weights
def chain(P, cuts):
    """shares along a chain of bones. cuts: per joint a point (f, z), a direction along the chain and the width of the blend"""
    Q = P[:, 1:]; v = [smooth(((Q - np.array(J)) @ (np.array(A) / np.linalg.norm(A))) / w + .5) for J, A, w in cuts]; out = []; on = np.ones(len(P))
    for c in v: out.append(on * (1 - c)); on = on * c
    return out + [on]


def weights(M):
    """vertices x bones for the full mesh, at most four per vertex"""
    X, T = M['X'], M['T']; P = X * V(1, -1, 1); x, f, z = P.T; ax = np.abs(x); A = np.stack([ax, f, z], 1); hx, h, d = head_coords(P); N = len(ORDER); ix = {n: i for i, n in enumerate(ORDER)}; at = lambda *l: np.isin(np.arange(len(X)), T[np.isin(M['L'], l)])
    eye, tl = at(EYE), at(TAIL); legf, legh = at(FOREO, FOREI, FSOLE), at(HINDO, HINDI, HSOLE) & (z < .405); ears = at(EARF, EARB)
    # the trunk follows the back and the neck
    C = chain(A, [((-.20, .70), (1, 0), .17), ((-.05, .70), (1, 0), .17), ((.09, .69), (1, 0), .17), ((.290, .670), (.88, .48), .14), ((.345, .716), (.78, .62), .12), ((.400, .768), (.78, .62), .11), ((.446, .822), (.86, .50), .09)]); W = np.zeros((len(X), N))
    for (n, _), w in zip(SPINE, C): W[:, ix[n]] = w
    wither = smooth((.27 - f) / .09) * smooth((z - .66) / .08) * smooth((f - .0) / .05); b = W[:, [ix[n] for n in ('neck1', 'neck2', 'neck3')]].sum(1) * wither; W[:, [ix[n] for n in ('neck1', 'neck2', 'neck3')]] *= (1 - wither)[:, None]; W[:, ix['chest']] += b
    # legs pull on the skin round shoulder and thigh
    lowf = smooth((.50 - z) / .07) * smooth((ax - .018) / .028) * smooth((f - .135) / .04) * smooth((.33 - f) / .04); mf = smooth((f - .085) / .11) * smooth((.415 - f) / .11) * smooth((ax - .012) / .055) * smooth((.815 - z) / .13) * (.55 + .45 * smooth((.70 - z) / .12)) * smooth((z - .38) / .1); mf = np.maximum(np.maximum(mf, lowf), legf)
    lowh = smooth((.56 - z) / .09) * smooth((ax - .012) / .030) * smooth((-.19 - f) / .06); mh = smooth((-.175 - f) / .15) * smooth((ax - .008) / .060) * smooth((.765 - z) / .14); mh = np.maximum(np.maximum(mh, lowh), legh); mh = mh * ~tl; mf = mf * ~(at(HEAD) | ears | eye)
    rest = np.clip(1 - np.maximum(mf, mh), 0, 1); W *= rest[:, None]
    F = chain(A, [((.285, .575), (.05, -1), .13), ((.196, .440), (-.25, -.97), .085), ((.214, .165), (.05, -1), .050), ((.246, .036), (.75, -.66), .034)]); B = chain(A, [((-.262, .440), (-.28, -.96), .11), ((-.452, .252), (-.45, -.89), .050), ((-.409, .036), (.75, -.66), .032)])
    for s, n in ((1, 'l'), (-1, 'r')):
        side = (x * s > 0)
        for names, w, m in ((FRONT, F, mf), (BACK, B, mh)):
            for k, q in zip(names, w): W[:, ix[f'{k}_{n}']] += np.where(side, q * m, 0)
    # tail
    t = chain(A, [((a[1], a[2]), (b[1] - c[1], b[2] - c[2]), .060) for c, a, b in zip(TAILS[:-2], TAILS[1:-1], TAILS[2:])]); base = smooth((-.405 - f) / .05) * smooth((.045 - ax) / .025) * smooth((z - .655) / .03); m = np.maximum(tl.astype('f8'), base * .8); W *= (1 - m)[:, None]
    for i in range(5): W[:, ix[f'tail{i + 1}']] += t[i] * m
    # smooth over the skin
    e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); ln = 1 / np.maximum(np.linalg.norm(X[e[:, 0]] - X[e[:, 1]], axis=1), .002)

    def soften(W, soft, times):
        for _ in range(times):
            S = np.zeros_like(W); k = np.zeros(len(X)); np.add.at(S, e[:, 0], W[e[:, 1]] * ln[:, None]); np.add.at(S, e[:, 1], W[e[:, 0]] * ln[:, None]); np.add.at(k, e[:, 0], ln); np.add.at(k, e[:, 1], ln); S = S / np.maximum(k, 1e-9)[:, None]; W = W * (1 - soft[:, None] * .6) + S * soft[:, None] * .6
        return W

    def four(W):
        """at most four bones. Taking off the fifth weight first lets a bone fade out instead of dropping out, which would dent the skin"""
        W = np.maximum(W - np.sort(W, 1)[:, -5:-4], 0); k = np.argsort(W, 1)[:, :-4]; np.put_along_axis(W, k, 0, 1); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); W = np.maximum(W - .004, 0); W[W.sum(1) < 1e-6, ix['chest']] = 1; return W / W.sum(1, keepdims=True)
    stiff = (at(HEAD) | ears) * smooth((h + .010 - .25 * np.clip(-.10 - d, 0, .2)) / .045); soft = smooth((z - .10) / .2) * (1 - stiff) * np.where(tl, .3, 1); W = soften(W / np.maximum(W.sum(1, keepdims=True), 1e-9), soft, 14)

    def put(mask, name): m = np.clip(mask, 0, 1)[:, None]; W[:] = W * (1 - m); W[:, ix[name]] += m[:, 0]
    put(stiff, 'head'); ml = np.interp(h, [.06, .142, .156, .18, .21, .24, .264, .279], [-.070, -.0885, -.0900, -.0885, -.0850, -.0800, -.0735, -.0690]); put(at(HEAD) * stiff * np.where(h > .150, smooth((ml - d + .0012) / .0024), smooth((ml - d + .016) / .032)) * smooth((h - .055) / .09), 'jaw')
    u, v, w = shape.ear_frame(); q = shape.size1(A) - shape.head1(*shape.EAR['base']); t = q @ u; ear = np.maximum(ears, (np.abs(q @ v) < .05) & (np.abs(q @ w) < .03) & at(HEAD)) * smooth((t - .008) / .030); put(ear * (x > 0), 'ear_l'); put(ear * (x < 0), 'ear_r'); put(eye, 'head')
    b = .6 * np.exp(-((f + .01) / .14) ** 2 - ((z - .50) / .10) ** 2) * (1 - np.maximum(mf, mh)) * (1 - stiff); W = W * (1 - b[:, None]); W[:, ix['belly']] += b
    for _ in range(5): W = soften(four(W), soft * ~tl, 2)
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
def bump(t, at, w): d = (t - at + .5) % 1 - .5; return np.exp(-(d / w) ** 2)


def loop(u, K):
    """smooth closed curve through (time, value) points, time 0..1"""
    K = np.array(K, 'f8'); n = len(K); t = np.r_[K[-1, 0] - 1, K[:, 0], K[0, 0] + 1, K[1, 0] + 1]; y = np.r_[K[-1, 1], K[:, 1], K[0, 1], K[1, 1]]; u = u % 1
    if u < K[0, 0]: u += 1
    i = int(np.searchsorted(t, u, 'right') - 1); i = min(max(i, 1), n); s = (u - t[i]) / (t[i + 1] - t[i]); m = [0, 0]
    for k, j in enumerate((i, i + 1)):
        a = y[j] - y[j - 1]; jn = j + 1 if j + 1 < len(y) else 2; b = (y[jn] - y[j]); ta = t[j] - t[j - 1]; tb = (t[j + 1] - t[j]) if j + 1 < len(t) else K[1, 0] - K[0, 0]; a, b = a / ta, b / tb; m[k] = 0 if a * b <= 0 else 2 * a * b / (a + b)         # never overshoots
    D = t[i + 1] - t[i]; return y[i] * (2 * s ** 3 - 3 * s * s + 1) + D * m[0] * (s ** 3 - 2 * s * s + s) + y[i + 1] * (-2 * s ** 3 + 3 * s * s) + D * m[1] * (s ** 3 - s * s)


class Pose:
    def __init__(s): s.R = {}; s.h = {}; s.scale = {}

    def set(s, n, R, h=None): s.R[n] = R; s.h[n] = s.at(PARENT[n], H[n]) if h is None else h
    def turn(s, n, R=np.eye(3), move=None): p = PARENT[n]; s.set(n, (s.R[p] if p else np.eye(3)) @ R, (s.at(p, H[n]) if p else H[n]) + (0 if move is None else move))
    def at(s, n, p): return s.R[n] @ (p - H[n]) + s.h[n]


def rock(p, pivot, R): return pivot + R @ (p - pivot)


def limb(P, n, names, S, C, paw, past):
    """puts the ball of the foot on C. paw and past = turns of paw and pastern in the world; the two long bones follow"""
    up, lo, ps, pw = (f'{k}_{n}' for k in names); F = C + Rx(past) @ (H[ps] - H[pw]); a, b = yz(H[lo] - H[up]), yz(H[ps] - H[lo]); la, lb = np.hypot(*a), np.hypot(*b); g0 = (ang(b) - ang(a) + np.pi) % (2 * np.pi) - np.pi; psi = 0.; xr = H[ps][0] - H[up][0]
    for _ in range(6):
        d = Ry(-psi) @ (F - S); D = np.hypot(d[1], d[2]); g = np.sign(g0) * np.arccos(np.clip((D * D - la * la - lb * lb) / (2 * la * lb), -1, 1)); dl = g - g0; v = a + r2(dl, b); th = ang(V(d[1], d[2])) - ang(v); psi += np.arctan2(xr - d[0], -d[2])
    Q = Ry(psi); th = (th + np.pi) % (2 * np.pi) - np.pi; P.set(up, Q @ Rx(th)); P.set(lo, Q @ Rx(th + dl)); P.set(ps, Rx(past)); P.set(pw, Rx(paw)); return max(D - la - lb, abs(la - lb) - D, 0), np.degrees(np.arccos(np.clip((la * la + lb * lb - D * D) / (2 * la * lb), -1, 1)))


def foreleg(P, n, C, paw, past, swing, slide=0.): P.turn('scapula_' + n, Rx(swing), V(0, 0, slide)); return limb(P, n, FRONT[1:], P.at('scapula_' + n, H['upperarm_' + n]), C, paw, past)
def hindleg(P, n, C, paw, past): return limb(P, n, BACK, P.at('hips', H['thigh_' + n]), C, paw, past)


WALK = dict(stride=.96, seconds=1.0, duty=.60)                            # metres and seconds per cycle, part of the cycle on the ground
RUN = dict(stride=2.55, seconds=.5, duty=.245)
IDLE, GRAZE = 5.0, 5.0
# per gait and leg: middle of the step in front of the rest place; roll = last part of the step in which the heel rises; then curves over the swing (0..1)
GAIT = {
    'walk_front': dict(mid=.005, roll=.17, rise=34, load=(-13, 24), lift=[(0, 0), (.45, .052), (.80, .022), (1, 0)], past=[(0, 50), (.35, 96), (.72, 12), (1, -13)], paw=[(0, 34), (.35, 88), (.75, 8), (1, 0)], bow=.0),
    'walk_hind': dict(mid=.015, roll=.17, rise=34, load=(-11, 15), lift=[(0, 0), (.45, .038), (.80, .018), (1, 0)], past=[(0, 40), (.38, 44), (.78, 2), (1, -11)], paw=[(0, 34), (.35, 58), (.78, 2), (1, 0)], bow=.0),
    'run_front': dict(mid=.045, roll=.30, rise=44, load=(-20, 34), lift=[(0, 0), (.30, .150), (.62, .170), (.86, .075), (1, 0)], past=[(0, 62), (.25, 122), (.55, 104), (.84, 8), (1, -20)], paw=[(0, 44), (.25, 120), (.55, 100), (.84, 6), (1, 0)], bow=.0),
    'run_hind': dict(mid=.020, roll=.30, rise=46, load=(-14, 26), lift=[(0, 0), (.30, .115), (.62, .100), (.88, .035), (1, 0)], past=[(0, 56), (.30, 72), (.66, 28), (.90, -10), (1, -14)], paw=[(0, 46), (.30, 88), (.66, 40), (.90, 2), (1, 0)], bow=.0)}


def keys(u, K):
    """smooth curve through (time, value) points, open ends"""
    K = np.array(K, 'f8'); i = int(np.clip(np.searchsorted(K[:, 0], u, 'right') - 1, 0, len(K) - 2)); D = np.diff(K[:, 1]) / np.diff(K[:, 0]); m = np.r_[D[0], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(D[:-1], D[1:])], D[-1]]; w = K[i + 1, 0] - K[i, 0]; s = (u - K[i, 0]) / w
    return K[i, 1] * (2 * s ** 3 - 3 * s * s + 1) + w * m[i] * (s ** 3 - 2 * s * s + s) + K[i + 1, 1] * (-2 * s ** 3 + 3 * s * s) + w * m[i + 1] * (s ** 3 - s * s)


def step(p, n, front, gait, kind, width=.012):
    """foot at part p of its own cycle -> ball of the foot, turns of paw and pastern, place relative to the middle of the step"""
    g = GAIT[f'{kind}_{"front" if front else "hind"}']; C0 = H[('paw_front_' if front else 'paw_hind_') + n].copy(); toe = V(C0[0], C0[1] - .054, .003); inward = -np.sign(C0[0]) * width; stride, duty = gait['stride'], gait['duty']; sweep = stride * duty; ground = lambda q: V(inward, -g['mid'] - sweep / 2 + stride * q, 0)
    if p < duty:
        q = p / duty; r = rad(g['rise']) * smooth((q - 1 + g['roll']) / g['roll']); C = rock(C0, toe, Rx(r)) + ground(p); past = rad(g['load'][0] + (g['load'][1] - g['load'][0]) * q) + (rad(g['past'][0][1] - g['load'][1])) * smooth((q - 1 + g['roll'] * 1.25) / (g['roll'] * 1.25)) ** 1.3; return C, r, past, ground(p)[1] + g['mid']
    u = (p - duty) / (1 - duty); a = rock(C0, toe, Rx(rad(g['rise']))) + ground(duty); z = C0 + ground(0); v = stride * (1 - duty); h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u; k = .55
    C = a * h00 + z * h01 + V(0, v * k, 0) * (h10 + h11); C[2] = a[2] * (1 - smooth(u / .8)) + z[2] * smooth(u / .8) + keys(u, g['lift']); return C, rad(keys(u, g['paw'])), rad(keys(u, g['past'])), C[1] - C0[1] + g['mid']


R3 = lambda a: Rz(rad(a[2])) @ Ry(rad(a[1])) @ Rx(rad(a[0]))             # degrees: nose down, left side down, nose to the left
def body(P, hips, move, chest, neck, headr, along=(.30, .36, .34)):
    """hips and chest as turns in the world; the back shares the difference, the neck its own turn"""
    P.set('root', np.eye(3), H['root']); P.set('hips', R3(hips), H['hips'] + move); d = (np.array(chest, 'f8') - hips) / 3
    for i, n in enumerate(('spine1', 'spine2', 'chest')): P.set(n, R3(np.array(hips) + d * (i + 1)))
    P.turn('belly'); c = np.array(neck, 'f8')
    for n, w in zip(('neck1', 'neck2', 'neck3'), along): P.turn(n, R3(c * w))
    P.turn('head', R3(headr)); P.turn('jaw'); P.turn('ear_l'); P.turn('ear_r')
    for i in range(5): P.turn(f'tail{i + 1}')


def ears(P, l, r):
    """(turned outwards, laid back) per ear in degrees"""
    for n, s, (a, b) in (('ear_l', 1, l), ('ear_r', -1, r)): P.turn(n, Rz(s * rad(a)) @ Rx(rad(-b)))


def tail(P, side, back):
    """per bone: swing to the side, lifted backwards, in degrees"""
    for i in range(5): P.turn(f'tail{i + 1}', Ry(rad(side(i))) @ Rx(rad(back(i))))


REPORT = {}
def note(kind, leg, e): REPORT.setdefault(kind, {}).setdefault(leg, []).append(e)


def walk(t):
    """prowling: low head, shoulders rolling, back level"""
    P = Pose(); hips = (.8 - .8 * cos2(2 * (t - .05)), 3.0 * cos2(t - .80), -4.0 * cos2(t)); chest = (2.0 + .8 * cos2(2 * (t - .30)), 2.2 * cos2(t - .06), 3.2 * cos2(t - .25) * -1); nod = 2.2 * cos2(2 * (t - .36))
    body(P, hips, V(.008 * cos2(t - .31), 0, -.030 + .005 * cos2(2 * (t - .30))), chest, (25 + nod, -chest[1] * .8, -chest[2] * .9), (-14 - nod * .8, 0, -chest[2] * .1)); err = 0
    for n, front, o in (('l', False, 0.), ('l', True, .22), ('r', False, .5), ('r', True, .72)):
        C, r, past, off = step((t - o) % 1, n, front, WALK, 'walk'); e = foreleg(P, n, C, r, past, rad(15) * off / .29, .010 * abs(cos2((t - o) / 1))) if front else hindleg(P, n, C, r, past); err = max(err, e[0]); note('walk', n + ('f' if front else 'h'), e[1])
    ears(P, (4 + 3 * sin2(t), 4 + 3 * cos2(2 * t)), (4 - 3 * sin2(t), 4 + 3 * cos2(2 * t))); tail(P, lambda i: (1.2 + 1.5 * i) * sin2(t - .09 * i + .2), lambda i: (4 if i == 0 else 1) + 1.2 * cos2(2 * t - .12 * i)); return P, err


def run(t):
    """gallop: hind feet, stretched flight, front feet, gathered flight"""
    P = Pose(); g = cos2(t - .87); up = cos2(2 * (t - .40)); hips = (-4 - 15 * g, 2.0 * cos2(t - .2), 2.5 * cos2(t - .1)); chest = (3 + 11 * g - 3 * sin2(t - .40), 2.0 * cos2(t - .6), -2.0 * cos2(t - .1)); nod = 5 * cos2(t - .62)
    body(P, hips, V(0, .012 * g, -.050 + .020 * up + .016 * g), chest, (22 - chest[0] * .7 + nod, -chest[1] * .8, -chest[2] * .8), (-12 - chest[0] * .25 - nod * .7, 0, 0)); err = 0
    for n, front, o in (('l', False, 0.), ('r', False, .09), ('l', True, .43), ('r', True, .54)):
        C, r, past, off = step((t - o) % 1, n, front, RUN, 'run', .020); e = foreleg(P, n, C, r, past, rad(21) * np.clip(off / .32, -1.2, 1.2), 0.) if front else hindleg(P, n, C, r, past); err = max(err, e[0]); note('run', n + ('f' if front else 'h'), e[1])
    P.turn('jaw', Rx(rad(7 + 1.5 * g))); ears(P, (16, 38 + 5 * sin2(t)), (16, 38 + 5 * cos2(t))); tail(P, lambda i: (1.0 + 1.2 * i) * sin2(t - .1 * i), lambda i: [30, 13, 7, 3, 0][i] + (4 + 2.2 * i) * cos2(t - .55 - .10 * i)); return P, err


def stand(P, offs, slide=0., kind='stand'):
    err = 0
    for n, front, (dy, dx) in offs:
        C = H[('paw_front_' if front else 'paw_hind_') + n] + V(dx, dy, 0); e = foreleg(P, n, C, 0., rad(dy * 60), rad(15) * dy / .29, slide) if front else hindleg(P, n, C, 0., rad(dy * 40)); err = max(err, e[0]); note(kind, n + ('f' if front else 'h'), e[1])
    return err


def idle(t):
    """five seconds: breathing, a long look to the left and a short one to the right, ears turning ahead of the head"""
    P = Pose(); sh = sin2(t - .05); br = np.sin(2 * np.pi * 3 * t); look = loop(t, [(.0, 0), (.13, 28), (.40, 31), (.53, -3), (.64, -24), (.80, -22), (.93, 0)]); lift = loop(t, [(.0, 0), (.15, 3), (.40, 1), (.66, 5), (.80, 4), (.95, 0)]); hips = (.4, 1.2 * sh, .6 * sh); chest = (.4 - .35 * br, .7 * sh, .6 * sh + look * .05)
    body(P, hips, V(.010 * sh, 0, -.008), chest, (2 - lift * .8 + .5 * br, -.6 * sh, look * .50), (-2 + lift * .5, look * .10, look * .42)); P.scale['belly'] = 1 + .035 * br; err = stand(P, (('l', True, (-.018, 0)), ('r', True, (.022, 0)), ('l', False, (.045, 0)), ('r', False, (-.030, 0))))
    el = loop(t, [(.0, 4), (.07, 30), (.20, 6), (.30, 38), (.38, 6), (.60, 2), (.76, 20), (.86, 4)]); er = loop(t, [(.0, 4), (.16, 30), (.27, 8), (.52, 5), (.58, 34), (.70, 6), (.88, 26), (.95, 6)]); fl = 14 * bump(t, .47, .016); ears(P, (el, 2 + el * .15 + fl), (er, 2 + er * .15))
    tail(P, lambda i: (.9 + .9 * i) * (sin2(t - .05 * i) + .8 * sin2(2 * t - .08 * i + .3) * (.4 + .6 * bump(t, .6, .2))), lambda i: .6 * np.sin(2 * np.pi * 3 * t - .5 * i) * .4 - (2 if i == 0 else 0)); return P, err


NOSE = pt(*head(0, .282, -.055))
def graze(t):
    """five seconds with the nose at the ground: sniffing along a slow arc, three times a bite"""
    P = Pose(); arc = sin2(t - .08); sn = np.sin(2 * np.pi * 12 * t); br = np.sin(2 * np.pi * 4 * t); bite = sum(bump(t, a, .030) for a in (.30, .40, .50)); tug = bump(t, .56, .03); hips = (5, 1.2 * sin2(t), .8 * sin2(t)); chest = (19 - 1.0 * tug, .8 * sin2(t), 2.0 * arc); want = .020 + .006 * (1 - arc * arc) + .014 * tug - .010 * bite + .0015 * sn; lo, hi = 20., 130.
    for _ in range(22):                                                        # the neck goes down until the nose is at its height
        m = (lo + hi) / 2; body(P, hips, V(.010 * sin2(t), -.012, -.034), chest, (m, 0, 13 * arc), (38 - m + 5 * bite - 4 * tug, 5 * arc, 9 * sin2(t - .02)), (.42, .32, .26))
        if P.at('head', NOSE)[2] > want: lo = m
        else: hi = m
    P.turn('jaw', Rx(rad(11 * bite * (.5 + .5 * np.sin(2 * np.pi * 14 * t)) + 3 * bite))); P.turn('belly'); P.scale['belly'] = 1 + .025 * br
    err = stand(P, (('l', True, (-.060, .0)), ('r', True, (.050, .0)), ('l', False, (.040, .0)), ('r', False, (-.045, .0))), .045, 'graze'); tw = bump(t, .72, .03) + bump(t, .80, .03)
    ears(P, (10 + 26 * bump(t, .18, .05), 14 + 6 * bite), (10 + 30 * tw, 14 + 6 * bite)); tail(P, lambda i: (1.0 + 1.1 * i) * (sin2(t - .06 * i) + .5 * sin2(3 * t - .1 * i)), lambda i: -5 if i == 0 else 0); return P, err


CLIPS = {'idle': (idle, IDLE), 'graze': (graze, GRAZE), 'walk': (walk, WALK['seconds']), 'run': (run, RUN['seconds'])}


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
                if n in ('hips', 'belly') or n.startswith('scapula'): pb.location = loc; pb.keyframe_insert('location', frame=i); 
                if n == 'belly': k = P.scale.get(n, 1.); pb.scale = (k, k ** .4, k); pb.keyframe_insert('scale', frame=i)
        for lay in act.layers:
            for st in lay.strips:
                for bag in st.channelbags:
                    for fc in bag.fcurves: fc.keyframe_points.foreach_set('interpolation', np.ones(len(fc.keyframe_points), 'i4')); fc.update()
        act.use_frame_range = True; act.frame_start = 0; act.frame_end = N; act.use_cyclic = True; info[name] = dict(seconds=sec, frames=N, reach_error_mm=round(worst * 1000, 1)); print(name, info[name], flush=True)
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis.identity()
    return info
