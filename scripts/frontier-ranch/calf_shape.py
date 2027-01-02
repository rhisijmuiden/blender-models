"""Body shape of a longhorn calf of two to four weeks as one smooth distance field (numpy only).

Built with the field tools of the cow, but with its own proportions: long legs with big joints, a short
shallow body with a tucked belly, a short neck, a domed forehead, a short muzzle, large ears, no horns.
Coordinates: x to the side, f forward (Blender -Y), z up, in metres. Only the half x >= 0 is computed.
"""
import numpy as np
from longhorn_shape import V, unit, spline, smooth, Field, frame, rot

# ---- the head has its own frame: h from the poll to the nose, d out of the forehead ----
TILT = np.radians(46.)
POLL = V(0, .436, .862)
HA = V(0, np.cos(TILT), -np.sin(TILT))
HN = V(0, np.sin(TILT), np.cos(TILT))
EYE_R = .0190
EYE = (.0492, .0800, -.0015)                     # x, h, d of the eyeball
LID = (.0285, .0100)                             # almond of the opening: radius and offset of its two arcs, in cow size
EK = EYE_R / .0245                               # eye details: size against those of the cow
MK, MH = .595, .229                               # mouth and nose: size against the cow, h of the front of the lips


def head(x, h, d):
    """head coordinates -> world (x, f, z)"""
    return V(x, 0, 0) + POLL + HA * h + HN * d


def muzzle(x, h, d):
    """a place on the muzzle of the cow -> the same place on the calf (head coordinates)"""
    return x * MK, MH + (h - .505) * MK, d * MK


# f top bottom half-width height-of-width upper lower
TORSO = [(-.370, .698, .622, .038, .655, 2.0, 2), (-.345, .724, .585, .058, .655, 1.9, 2), (-.295, .743, .552, .072, .645, 1.9, 2.1), (-.235, .753, .530, .079, .635, 1.95, 2.1),
         (-.175, .751, .515, .084, .622, 1.9, 2.1), (-.110, .741, .498, .089, .605, 1.75, 2.1), (-.045, .734, .480, .092, .588, 1.7, 2.1), (.030, .733, .468, .092, .575, 1.65, 2.1), (.110, .739, .461, .085, .570, 1.6, 2.1),
         (.180, .750, .461, .070, .575, 1.5, 2.1), (.235, .744, .470, .058, .585, 1.5, 2), (.275, .718, .490, .046, .595, 1.7, 2), (.300, .690, .520, .032, .600, 2, 2)]
# h top bottom half-width height-of-width upper lower
HEAD = [(-.026, .012, -.054, .034, -.018, 2.1, 2), (.006, .027, -.074, .050, -.012, 2.2, 2), (.036, .0335, -.088, .0580, -.008, 2.4, 1.9), (.068, .0325, -.095, .0590, -.008, 2.5, 1.8),
        (.098, .0250, -.092, .0520, -.010, 2.4, 1.8), (.125, .0180, -.083, .0445, -.014, 2.4, 1.9), (.151, .0155, -.0735, .0405, -.018, 2.4, 2), (.176, .0150, -.0670, .0395, -.020, 2.45, 2.1), (.198, .0120, -.0630, .0390, -.021, 2.45, 2.2), (.214, .0040, -.0560, .0330, -.022, 2.2, 2.2)]

FORE = [(.066, .225, .505, .028, .050), (.067, .212, .462, .029, .044), (.065, .208, .410, .0240, .0350), (.063, .210, .355, .0185, .0255), (.061, .211, .300, .0165, .0200), (.060, .213, .268, .0235, .0240), (.060, .212, .243, .0220, .0232),
        (.060, .206, .212, .0148, .0180), (.060, .203, .165, .0124, .0162), (.060, .201, .115, .0145, .0178), (.060, .202, .088, .0202, .0212), (.060, .2105, .062, .0180, .0186), (.060, .216, .044, .0188, .0200)]
HIND = [(.055, -.260, .630, .036, .072), (.064, -.230, .555, .038, .070), (.067, -.223, .490, .033, .056), (.066, -.243, .430, .0250, .0400), (.064, -.275, .375, .0195, .0280), (.062, -.303, .330, .0205, .0265), (.061, -.311, .297, .0222, .0278),
        (.061, -.308, .260, .0165, .0222), (.061, -.304, .200, .0132, .0182), (.061, -.300, .145, .0132, .0180), (.061, -.296, .110, .0160, .0200), (.061, -.293, .086, .0205, .0224), (.061, -.283, .060, .0184, .0192), (.061, -.276, .043, .0192, .0206)]
FOOT = {'fore': (.060, .212), 'hind': (.061, -.283)}                 # middle of the hoof at the coronet
HOOF = .60                                                           # size of the hoof against that of the cow
TAIL = [(0, -.325, .724, .016, .013), (0, -.365, .716, .0150, .0135), (0, -.391, .684, .0120, .0120), (0, -.402, .630, .0092, .0092), (0, -.406, .560, .0078, .0078), (0, -.408, .490, .0070, .0070), (0, -.409, .430, .0066, .0066)]
SWITCH = [(0, -.409, .445, .0070, .0070), (0, -.410, .415, .0110, .0116), (0, -.411, .385, .0138, .0146), (0, -.410, .355, .0125, .0132), (0, -.408, .328, .0070, .0076), (0, -.406, .312, .0020, .0020)]
EAR = dict(base=(.0470, .020, -.020), dir=(.97, -.13, -.15), face=(.10, .86, -.25), length=.148, width=.0390)


def ear_frame():
    u = unit(V(*EAR['dir'])); w = V(*EAR['face']); w = unit(w - u * (w @ u)); return u, np.cross(w, u), w


def build(lo=(-.0096, -.435, -.0096), hi=(.218, .640, .945), step=.004):
    s = Field(lo, hi, step); HR = np.array([[1, 0, 0], HA, HN])
    H = lambda x, h, d: tuple(head(x, h, d)); M = lambda x, h, d: H(*muzzle(x, h, d))
    # ------------------------------------------------ trunk
    s.sections('f', TORSO, lambda F, Z: (F, Z), (-1, -.43, .40), (.16, .36, .80), .012)
    s.loft([(0, .170, .620, .058, .118), (0, .240, .655, .052, .100), (0, .300, .702, .045, .081), (0, .350, .752, .041, .067), (0, .392, .796, .039, .058), (0, .425, .826, .037, .046)], k=.026, n=16)
    s.loft([(0, .398, .722, .012, .018), (0, .364, .664, .015, .026), (0, .326, .602, .019, .032), (0, .284, .538, .022, .030), (0, .225, .485, .018, .018)], k=.030)     # a little loose skin under the neck
    s.ell((0, .268, .538), (.044, .050, .060), k=.038)                                        # brisket
    # ------------------------------------------------ hindquarters
    s.loft([(.040, -.193, .736, .012, .012), (.063, -.203, .728, .014, .014), (.0740, -.215, .712, .0175, .0165), (.0735, -.237, .697, .016, .015), (.070, -.280, .678, .013, .013)], side=(0, 1, 0), k=.045)     # hip bone
    s.ell((.030, -.285, .700), (.040, .075, .034), k=.030)                                     # rump
    s.ell((.043, -.361, .668), (.0155, .020, .022), k=.030)                                    # pin
    s.ell((.053, -.263, .600), (.038, .078, .105), frame((0, .28, 1)), k=.034)                 # thigh
    s.loft([(.042, -.341, .648, .024, .025), (.050, -.333, .585, .027, .029), (.057, -.317, .515, .0250, .029), (.061, -.302, .445, .0185, .023), (.062, -.303, .405, .012, .016)], k=.025)   # back of the thigh
    s.ell((.072, -.175, .492), (.022, .035, .048), frame((0, -.25, 1)), k=.034)                # stifle
    s.loft(HIND, k=.022)
    s.loft([(.065, -.315, .440, .010, .012), (.063, -.331, .390, .0066, .0098), (.062, -.341, .350, .0086, .0098), (.0615, -.333, .322, .0100, .0125)], k=.010)     # tendon and point of the hock
    s.ell((.063, -.315, .385), (.0068, .020, .046), k=.012); s.ell((.063, -.283, .455), (.019, .034, .042), k=.028)
    # ------------------------------------------------ shoulder and front legs
    s.ell((.056, .235, .618), (.023, .056, .112), frame((-.10, -.42, 1)), k=.028)               # shoulder blade
    s.ell((.065, .200, .518), (.025, .054, .058), frame((0, .5, 1)), k=.028)                    # triceps
    s.ell((.055, .285, .550), (.0205, .0245, .042), frame((0, .4, 1)), k=.046)                  # point of the shoulder
    s.loft(FORE, k=.022)
    s.ell((.065, .166, .456), (.0120, .0155, .019), k=.017)                                     # elbow
    # ------------------------------------------------ tail
    s.loft(TAIL, k=.016); s.loft(SWITCH, k=.007)
    b = s.box((-.05, -.440, .30), (.05, -.380, .44))                                            # locks in the tuft
    if b is not None:
        sl, X, F, Z = b; w = np.arctan2(X, F + .410 + .003 * np.sin(Z * 38)); m = smooth((.43 - Z) / .05)
        s.D[sl] += (m * (.0016 * np.cos(6 * w + 3 * np.sin(Z * 31)) + .0010 * np.cos(11 * w - Z * 54))).astype('f4')
    # ------------------------------------------------ head
    place = lambda F, Z: ((F - POLL[1]) * HA[1] + (Z - POLL[2]) * HA[2], (F - POLL[1]) * HN[1] + (Z - POLL[2]) * HN[2])
    c = head(0, .10, -.03); s.sections('h', HEAD, place, c - .20, c + .20, .020)
    s.ell(H(0, .044, .013), (.042, .044, .022), HR, k=.022)                                     # domed forehead
    s.ell(H(.036, .074, -.046), (.0155, .038, .034), HR, k=.022)                                # cheek muscle
    s.ell(H(.026, .062, -.078), (.0120, .027, .0125), HR, k=.018)                               # jaw angle
    s.ell(H(0, -.002, .002), (.034, .024, .022), HR, k=.024)                                    # poll
    s.ell(H(.031, .012, .022), (.0095, .0095, .0080), HR, k=.016)                               # horn bud, only a bump under the hair
    s.ell(H(0, .195, -.016), (.0395, .034, .031), HR, k=.018)
    s.ell(M(.032, .462, -.014), (.0200, .0200, .0205), HR, k=.014)                               # muzzle pads
    s.ell(M(.015, .450, -.089), (.0240, .0260, .0130), HR, k=.012)                              # chin
    s.ell(M(.034, .36, -.055), (.0125, .032, .018), HR, k=.016)                                 # lip muscle
    # ears
    u, v, w = ear_frame(); E = head(*EAR['base']); L = EAR['length']
    s.loft([tuple(E - u * .010) + (.0150, .0150), tuple(E + u * .018) + (.0132, .0132), tuple(E + u * .035) + (.0105, .0100)], side=tuple(v), k=.014)
    b = s.local(E + u * L * .5, np.array([u, v, w]), L * .72)
    if b is not None:
        sl, (a, c, e) = b; t = a / L + .5; tc = np.clip(t, 0, 1)
        half = EAR['width'] * np.clip(np.sin(np.pi * np.clip(tc * .86 + .14, 0, 1) ** .92), 0, 1) ** .72 + .0005
        thick = .0046 - .0016 * tc; q = np.sqrt(np.maximum(1 - (c / half) ** 2, 0)); d = np.abs(e - ear_curve(c, tc)) - thick * (.45 + .55 * q)
        side = np.abs(c) - half; end = np.maximum(t - 1, .07 - t) * L; d = np.maximum(d, np.maximum(side, end)); s._smin(sl, (d * .8).astype('f4'), .008)
    # eye: raised orbit, ball, almond opening between two lids
    ex, eh, ed = EYE; k = EK
    s.ell(H(ex - .006 * k, eh - .004 * k, ed + .002 * k), (.026 * k, .040 * k, .034 * k), HR, k=.018)
    s.ell(H(ex - .016 * k, eh - .026 * k, ed + .026 * k), (.021 * k, .030 * k, .013 * k), HR, k=.018)     # brow
    b = s.local(head(ex, eh, ed), HR, .05 * k); r1, off = (q * k for q in LID)
    if b is not None:
        sl, (a, c, e) = b; r = np.sqrt(a * a + c * c + e * e); shell = r - (EYE_R + .0036 * k)          # lids hug the ball
        s._smin(sl, np.maximum(shell, -a - .004 * k).astype('f4'), .006 * k)
        e2 = e + c * .08; almond = np.maximum(np.sqrt(c * c + (e2 + off) ** 2) - r1, np.sqrt(c * c + (e2 - off) ** 2) - r1)
        s._smax(sl, -np.maximum(almond, .004 * k - a).astype('f4'), .0022 * k)                          # opening
        s._smax(sl, -(r - EYE_R * .985).astype('f4'), .0015 * k)                                       # room for the ball
    rim = lambda sg: [tuple(head(ex, eh, ed) + np.array([1, 0, 0]) * np.sqrt(max((EYE_R + .004 * k) ** 2 - q * q - z * z, 0)) + HA * q + HN * z) for q in np.linspace(-.0235 * k, .0235 * k, 7) for z in [sg * (np.sqrt(max(r1 * r1 - q * q, 0)) - off + .0025 * k) - q * .08]]
    s.stroke(rim(1), .0036 * k, .0036 * k); s.stroke(rim(-1), .0032 * k, .0026 * k)                     # lid edges
    cr = lambda x, h, d: H(ex + (x - .0900) * k, eh + h * k, ed + d * k)
    s.stroke([cr(.094, -.030, .002), cr(.098, -.018, .022), cr(.097, .002, .027), cr(.092, .022, .017)], .0032 * k, -.0016 * k)      # crease over the eye
    s.stroke([cr(.094, -.022, -.020), cr(.096, .0, -.026), cr(.089, .022, -.019)], .003 * k, -.0012 * k)
    # nostril: a comma with a raised rim, open to the front and side
    R = lambda *r: tuple(q * MK for q in r); g = lambda p, *r: M(*p) + R(*r)
    s.ell(M(.0451, .468, .004), R(.022, .025, .021), HR, k=.009)
    s.loft([g((.0253, .499, -.008), .0065, .0085), g((.0374, .496, .002), .0090, .0115), g((.0506, .485, .010), .0088, .0110), g((.0611, .470, .013), .0060, .0075), g((.0671, .456, .009), .0025, .0040)], side=tuple(HA), k=.0035, op='cut')
    s.loft([g((.0374, .496, .000), .0085, .0095), g((.0330, .470, -.004), .007, .008), g((.0308, .452, -.010), .004, .004)], side=tuple(HN), k=.0045, op='cut')
    # mouth
    mouth = [(.0, .505, -.068), (.026, .498, -.068), (.049, .477, -.069), (.062, .447, -.070), (.066, .412, -.071), (.066, .398, -.0705), (.0665, .386, -.068)]
    s.loft([M(*p) + R(.012 if i < 5 else .007, .0017) for i, p in enumerate(mouth)], side=(1, 0, 0), k=.0038, op='cut', n=8)
    s.stroke([M(x * 1.02, h, d + .010) for x, h, d in mouth], .0044, .0010); s.stroke([M(x * .98, h, d - .010) for x, h, d in mouth], .0044, .0009)
    s.stroke([M(.0, .515, -.01), M(.0, .510, -.035), M(0, .508, -.055)], .0020, -.0019)            # groove in the upper lip
    # ------------------------------------------------ bones and hollows of the head, softer than on a cow
    s.stroke([H(.052, .096, -.018), H(.046, .115, -.022), H(.040, .134, -.024), H(.035, .150, -.025)], .0075, .0016)     # cheekbone
    s.brush(H(.046, .118, -.048), (.018, .022, .016), -.0022, HR); s.brush(H(.036, .138, -.002), (.018, .024, .013), -.0018, HR)
    s.brush(H(.055, .048, -.020), (.016, .014, .012), -.0024, HR); s.brush(H(0, .108, .024), (.026, .022, .014), -.0018, HR)     # the dip between forehead and nose
    for i in range(3): s.stroke([M(.050, .362 + i * .020, -.046), M(.043, .376 + i * .020, -.018), M(.032, .384 + i * .020, .008)], .0025, -.0004)
    # ------------------------------------------------ body: bones, hollows, muscles
    B = s.brush; S = s.stroke
    on = lambda pts: [(s.skin(f, z, .07), f, z) for f, z in pts]                                                   # a line over the skin
    at = lambda f, z: on([(f, z)])[0]
    B(at(-.153, .668), (.030, .046, .042), -.0062); B(at(-.170, .590), (.028, .040, .045), -.0042)                 # hollow in front of the hip
    B((.055, -.300, .726), (.028, .066, .026), -.0040); B((.028, -.345, .706), (.016, .026, .026), -.0045)         # between hook and pin, beside the tail head
    B((.054, -.05, .712), (.022, .150, .017), -.0030)                                                              # beside the spine
    for f in np.arange(-.255, .18, .034): B((0, f, .743), (.008, .0105, .019), .0010)                               # spine
    S(on([(-.20, .695), (-.115, .686), (-.06, .680)]), .010, .0010)                                                 # ends of the loin bones
    for i, f in enumerate(np.linspace(.095, -.110, 8)):                                                            # ribs
        S(on([(f + .018, .665), (f + .004, .610), (f - .016, .552), (f - .032, .505)]), .0076, (.0002 + .0008 * smooth(i / 6)) * (1 + .3 * np.sin(i * 2.3)))
    S(on([(.128, .680), (.132, .605), (.124, .535), (.110, .485)]), .018, -.0038)                                  # behind the shoulder
    S(on([(.178, .722), (.208, .670), (.243, .608), (.276, .552)]), .0085, .0026)                                  # spine of the shoulder blade
    S(on([(.148, .695), (.174, .628), (.204, .565)]), .0145, -.0020); S(on([(.246, .675), (.270, .618), (.286, .580)]), .011, -.0019)
    S(on([(.262, .524), (.222, .500), (.172, .482)]), .0085, -.0016)
    S(on([(.305, .560), (.338, .620), (.372, .680), (.398, .722)]), .011, -.0017)                                  # jugular groove
    S(on([(.275, .672), (.325, .722), (.378, .782)]), .016, .0026)                                                 # neck muscle
    for i in range(3): S(on([(.315 + i * .026, .695 + i * .018), (.332 + i * .024, .645 + i * .022), (.345 + i * .020, .600 + i * .030)]), .0060, -.0006)
    # thigh and leg
    S(on([(-.275, .672), (-.287, .600), (-.297, .530), (-.295, .495)]), .0088, -.0024)                             # between the thigh muscles
    S(on([(-.197, .690), (-.197, .620), (-.183, .552)]), .017, .0016)                                              # front edge of the thigh
    S(on([(-.145, .535), (-.137, .512)]) + [(.050, -.130, .492)], .013, .0050)                                     # flank fold
    S(on([(-.223, .480), (-.245, .428), (-.270, .378)]), .0055, -.0016); S(on([(-.257, .478), (-.281, .420), (-.301, .372)]), .0052, -.0017)
    S([(.078, -.310, .415), (.0735, -.317, .378), (.0725, -.320, .345)], .0060, -.0018)                            # in front of the tendon
    B((.079, -.299, .305), (.011, .017, .018), .0024); B((.045, -.299, .305), (.011, .017, .018), .0024); B((.061, -.279, .306), (.016, .007, .022), .0022)      # bony hock
    for name, f0 in (('fore', .207), ('hind', -.295)):
        x = FOOT[name][0]; b0 = f0 - .008
        for sx in (-1, 1): S([(x + sx * .0140, b0, .212), (x + sx * .0135, b0 - .002, .165), (x + sx * .0150, b0 - .003, .116)], .0032, -.0017)        # tendon groove
    S(on([(.206, .425), (.207, .370), (.211, .318)]), .0058, -.0018); S(on([(.226, .435), (.226, .375), (.225, .325)]), .007, .0016)
    B((.060, .234, .262), (.016, .008, .021), .0026); B((.078, .212, .258), (.008, .014, .018), .0018); B((.042, .212, .258), (.008, .014, .018), .0018)     # big flat knee
    S([(.074, .234, .281), (.060, .238, .284), (.046, .234, .281)], .0032, -.0008); S([(.074, .231, .237), (.060, .235, .235), (.046, .231, .237)], .0032, -.0008)
    B((.060, .188, .262), (.013, .008, .018), .0024)
    S([(0, -.09, .493), (0, -.05, .482), (0, -.01, .474)], .008, .0022)                                            # navel fold
    # dewclaws, pasterns, hooves
    k = HOOF
    for name, (x, f) in FOOT.items():
        for sx in (-1, 1):
            s.ell((x + sx * .0110, f - .0235, .067), (.0056, .0068, .0095), frame((0, -.35, 1)), k=.008)
            S([(x + sx * .018, f + .014, .077), (x + sx * .020, f - .003, .073), (x + sx * .0165, f - .019, .070)], .0036, -.0008)
        b = s.box((x - .09 * k, f - .11 * k, -.02), (x + .09 * k, f + .16 * k, .13 * k))
        if b is None: continue
        sl, X, F, Z = b; both = None
        for sx in (-1, 1):
            t = np.clip((.078 * k - Z) / (.078 * k), -.3, 1.1); cf = f + k * (.006 + t * .030); rl = k * (.0395 + .0170 * t); rx = k * (.0235 + .0050 * t); cx = x + sx * k * (.0262 + .0035 * t)
            a = (X - cx) / rx; c = (F - cf) / rl; a = a * (1 + .24 * np.clip(c, -1, 1.2))                       # narrower toe
            g_ = np.sqrt(a * a + c * c) + 1e-5; d = (g_ - 1) * np.minimum(rx, rl) * .95
            cap = Z - (.066 * k + .30 * np.clip(F - f, -.06 * k, .03 * k)); q = np.maximum(.028 * k - np.abs(d - cap), 0) / (.028 * k); d = np.maximum(d, cap) + q * q * .007 * k; d = np.maximum(d, -Z)
            both = d if both is None else np.minimum(both, d)
        s._smin(sl, both.astype('f4'), .014 * k)
        s.ell((x, f + .050 * k, .070 * k), (.0035 * k, .030 * k, .022 * k), k=.010 * k, op='cut')                  # cleft between the claws
        s.ell((x, f - .040 * k, .040 * k), (.0035 * k, .022 * k, .030 * k), k=.008 * k, op='cut')
    z = s.ax[2]; s.D = np.maximum(s.D, -z[None, None, :])                                                         # nothing under the floor
    return s


def ear_curve(c, tc):
    """how far the blade of the ear bends out of its flat plane: a cup, tip bent forward"""
    k = EAR['width']; return .30 * (c / k) ** 2 * k * (1.35 - tc) + .011 * tc ** 2 - .004
