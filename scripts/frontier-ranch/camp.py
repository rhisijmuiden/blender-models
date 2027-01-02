"""Camp on the cattle trail: ridge tent, place for a fire, bedrolls."""
import math
import numpy as np
from timber import V, Z, move, turn, unit, lump
X, Y = V(1, 0, 0), V(0, 1, 0)


def tent(k):
    hw, hl, H = 1.25, 1.55, 1.95; n, m = (5, 4) if k.low else (13, 8); ys = np.linspace(-hl, hl, n); ts = np.linspace(0, 1, m)
    for y in (-hl + .05, hl - .05): k.pole((0, y, -.1), (0, y, H + .10), .034, .03, seg=8, rings=4, tip=.03)
    k.pole((0, -hl - .22, H - .05), (0, hl + .2, H - .05), .034, .030, seg=8, rings=2, bend=0)
    def side(s, q=0.): return np.array([[(s * (.015 + hw * t ** 1.05 - .0 + .035 * math.sin(math.pi * t) * -1 - .02 * math.sin(y * 9 + t * 4) * t), y * (1 + .03 * t), (H + .045) * (1 - t) + .02 - .085 * math.sin(math.pi * t) * (1 - .55 * abs(y) / hl) - .03 * abs(math.sin((y + hl) / (2 * hl) * 3 * math.pi)) * 0 + .05 * t * (1 - abs(math.cos((y + hl) / (2 * hl) * 4 * math.pi))) * (t > .9)) for t in ts] for y in ys])
    for s in (-1, 1): k.canvas(side(s), .95, (s, 0, .6), u0=.1 if s > 0 else .55)
    # back wall and the two flaps in front, one tied back
    def tri(s, y, a, b, curl=0.): return np.array([[(s * (a + (b - a) * u) * (hw - .02) * t, y + curl * (1 - u) * t * .7 + .018 * math.sin(u * 7 + t * 5), (H + .02) * (1 - t) + .02 - .0) for u in np.linspace(0, 1, 2 if k.low else 6)] for t in np.linspace(.03, 1, 3 if k.low else 9)])
    for s in (-1, 1): k.canvas(tri(s, hl - .02, 0., 1.), .85, Y, u0=.3, turn_=True)
    k.canvas(tri(-1, -hl + .03, .12, 1.0, -.10), .92, -Y, u0=.3, turn_=True); k.canvas(tri(1, -hl + .03, .66, 1.0, -.30), .9, V(-.3, -1, 0), u0=.62, turn_=True); k.tube([(.62, -hl - .12, .95), (.72, -hl - .03, .93), (.70, -hl + .06, .97)], .012, 5, 'rope')
    for s in (-1, 1):       # pegs and lines
        for y in np.linspace(-hl, hl, 4): p = V(s * (hw + .0), y * 1.03, .03); q = V(s * (hw + .16), y * 1.06, .0); k.rope(p, q + Z * .05, 0, .007, 3); k.pole(q - Z * .1 - X * s * .03, q + Z * .12 + X * s * .03, .016, .013, seg=6, rings=1, bend=0)
    for d in (-1, 1): q = V(.05 * d, d * (hl + 1.25), 0); k.rope((0, d * (hl + .17), H + .01), q + Z * .07, .03, .010, 8); k.pole(q - Z * .12 - Y * d * .04, q + Z * .18 + Y * d * .05, .022, .018, seg=7, rings=1, bend=0)
    P = np.array([[(x, y, .018 + .012 * lump(V(x, y, 0) * 3, 2)) for x in np.linspace(-hw + .12, hw - .12, 7)] for y in np.linspace(-hl + .05, hl - .1, 8)]); k.canvas(P, .55, Z, both=False)
    k.bedroll(-.62, .95, .03, .8, .12, 4, 'wool'); blanket(k, .58, .1, .03, .75, 1.9, 'wool2', 0); k.crate(-.62, -.25, .02, .5, .36, .32, 82); k.lantern(-.62, -.25, .35, .02); k.sack(-.60, .42, .02, .5, .36, .2, 80)
    return dict(entrance='-Y in Blender, +z in glb')


def blanket(k, x, y, z, w, l, patch, yaw=0., folds=1., pillow=True):
    with k.push(move(x, y, z), turn('Z', yaw)):
        n, m = (5, 3) if k.low else (17, 9); p = k.patch(patch, .03); sd = k.u(0, 30); P = np.array([[(w * (u - .5) * (1 + .05 * math.sin(v * 5 + sd)), l * (v - .5) + .02 * math.sin(u * 6 + sd), .035 + folds * (.045 * math.sin(math.pi * u) ** .6 * (.6 + .4 * math.sin(v * 7 + sd)) + .018 * lump(V(u * 9, v * 14, sd), 1)) * min(1, 6 * min(v, 1 - v) + .1) - .033 * (u in (0., 1.))) for u in np.linspace(0, 1, m)] for v in np.linspace(0, 1, n)]); k.grid(P, [[(p[0] + (p[2] - p[0]) * abs(u * 2 - 1), p[1] + (p[3] - p[1]) * abs(v * 4 % 2 - 1)) for u in np.linspace(0, 1, m)] for v in np.linspace(0, 1, n)], .9, Z)
        if pillow: k.sack(0, l / 2 - .22, .03, .30, w * .8, .15, 0, patch='curtain') if 0 else k.sack(0, l / 2 - .16, .04, w * .78, .32, .15, 0, patch='curtain')


def fire(k):
    n = 11
    for i in range(n): a = 6.283 * i / n + k.u(-.1, .1); r = k.u(.43, .49); s = k.u(.17, .27); k.stone((math.cos(a) * r, math.sin(a) * r, s * .26), (s * 1.2, s * .9, s * .85), .16, .62, [(2, -1)], res=4, rot=math.degrees(a) + 90 + k.u(-20, 20), tone=k.tone(.55, .95, .06))
    an = np.linspace(0, 6.283, 8 if k.low else 21); rs = (0.001, .14, .28, .42, .60) if not k.low else (.001, .3, .6); p = k.patch('ash'); k.grid([[(r * math.cos(a) * (1 + .1 * math.sin(3 * a) * (r > .5)), r * math.sin(a), max(.004, .055 * (1 - (r / .45) ** 2) + .012 * math.sin(5 * a + r * 20) * (r < .5))) for a in an] for r in rs], [[((p[0] + p[2]) / 2 + (p[2] - p[0]) * .48 * r / .6 * math.cos(a), (p[1] + p[3]) / 2 + (p[3] - p[1]) * .48 * r / .6 * math.sin(a)) for a in an] for r in rs], .9, Z)
    for i in range(6): a = 6.283 * i / 6 + k.u(-.25, .25); d = V(math.cos(a), math.sin(a), 0); p, q = d * k.u(.36, .52) + Z * k.u(.05, .09), d * -.02 + Z * k.u(.15, .22); f = k.u(.30, .45); k.pole(p, p + (q - p) * (f + .03), .042, .040, seg=8, rings=2, bend=0, tone=V(.72, .62, .54)); k.pole(p + (q - p) * f, q, .046, .030, seg=8, rings=2, bend=0, tone=V(.13, .115, .11), knob=.12)
    k.pole((.75, .25, .05), (1.15, -.30, .055), .055, .05, seg=8); k.pole((.82, .32, .045), (1.24, -.18, .05), .045, .04, seg=8, split=.3); k.pole((.92, .02, .13), (1.10, .02, .13), .04, .035, seg=8, split=.3)
    top = V(0, 0, 1.42)
    for a in (.6, 2.7, 4.8): d = V(math.cos(a), math.sin(a), 0); k.pole(d * .74 - Z * .04, top - d * .09 + Z * .08, .024, .017, seg=7, rings=3, bend=.008)
    for z in (-.03, 0, .03): k.tube([top + V(.045 * math.cos(a), .045 * math.sin(a), z + .01 * math.sin(a)) for a in np.linspace(0, 6.283, 9)], .010, 4, 'rope', .7, False)
    kz = .52; [k.tube([(.014 * math.cos(a) * (j % 2), .014 * math.cos(a) * (1 - j % 2), kz + .40 + j * .034 + .022 * math.sin(a)) for a in np.linspace(0, 6.283, 7)], .004, 3, caps=False) for j in range(0, 15)]
    with k.push(move(0, 0, kz)):      # kettle
        k.lathe([(.001, 0), (.09, .004), (.125, .04), (.132, .09), (.11, .15), (.075, .175), (.075, .175), (.082, .182), (.05, .198), (.012, .205), (.010, .215), (.018, .225), (.001, .235)], 16, patch='soot', tone=(1, .96, .9)); k.tube([(.115, 0, .06), (.17, 0, .10), (.20, 0, .165), (.235, 0, .185)], .019, 8, tone=.5); k.tube([(0, -.105, .15), (0, -.12, .24), (0, -.06, .34), (0, 0, .375), (0, .06, .34), (0, .12, .24), (0, .105, .15)], .007, 5, tone=.6)
    with k.push(move(-.62, .50, 0)): k.lathe([(.001, .0), (.038, 0), (.042, .075), (.042, .075), (.038, .075), (.034, .01), (.001, .008)], 10, patch='tin'); k.tube([(.04, 0, .06), (.07, 0, .055), (.07, 0, .025), (.04, 0, .018)], .004, 4)
    k.empties['fire'] = V(0, 0, .12); return dict(fire='empty object "fire": middle of the flames, 12 cm above the ground', fire_position=[0, .12, 0], fire_radius=.28)


def rolls(k):
    blanket(k, -.55, 0, .012, .82, 1.95, 'wool', 4); P = np.array([[(-.55 + (u - .5) * 1.02, (v - .5) * 2.15, .008 + .010 * abs(math.sin(u * 9 + v * 5))) for u in np.linspace(0, 1, 7)] for v in np.linspace(0, 1, 10)]); k.canvas(P, .8, Z, both=False); k.bedroll(.55, .35, 0, .88, .145, 12, 'wool2'); k.bedroll(.48, -.15, 0, .84, .13, -8, 'wool')
    with k.push(move(.60, -.72, 0), turn('Z', 20)):       # saddle bags and hat-sized odds and ends
        for s in (-1, 1): k.sack(s * .17, 0, 0, .30, .26, .15, 90, patch='leather'); k.strap([(s * .17, -.16, .10), (s * .17, -.05, .155), (s * .17, .08, .15)], .03, [(0, -.8, .6), (0, 0, 1), (0, .2, 1)], .005, V(.5, .3, .2), 'canvas')
        k.strap([(-.17, .02, .158), (0, .02, .11), (.17, .02, .158)], .16, Z, .008, V(.34, .18, .10), 'canvas')
    k.lathe([(.001, .0), (.038, 0), (.042, .075), (.042, .075), (.038, .075), (.034, .01), (.001, .008)], 10, patch='tin', c=(.02, .55, 0)); return {}


S = (2048, 2048, 1024); T = ['camp', 'western', 'trail', 'outdoor']
MODELS = {'camp-tent': dict(make=tent, seed=3, size=S, title='Camp tent', text='Canvas ridge tent on poles with lines and pegs, one flap open, bed and crate inside.', tags=T + ['tent', 'canvas'], dust=.55, yaw=-35, pitch=14, views=dict(front=((-2.7, -4.6, 1.65), (0, 0, .85), 48), side=((4.2, -2.4, 2.1), (0, 0, .8), 48))),
          'campfire': dict(make=fire, seed=9, size=S, title='Campfire', text='Ring of stones with charred logs, kettle on a tripod and spare wood. The flames belong in the game.', tags=T + ['fire', 'kettle', 'tripod'], dust=.35, yaw=-30, pitch=20, views=dict(front=((-1.5, -2.3, 1.5), (.1, 0, .5), 45))),
          'bedrolls': dict(make=rolls, seed=4, size=S, title='Bedrolls', text='One blanket spread on canvas, two rolled ones, saddle bags and a tin cup.', tags=T + ['bedroll', 'blanket', 'sleeping'], dust=.35, yaw=-30, pitch=28, views=dict(front=((-1.6, -2.4, 1.6), (0, 0, .1), 45)))}
