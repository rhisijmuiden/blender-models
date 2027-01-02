"""Supply wagon of a cattle drive: bed with load, low canvas on bows, chuck box with its table down, tongue for two horses."""
import math
import numpy as np
from timber import V, Z, move, turn, unit
RF, RB, TRACK, YF, YB, FL = .54, .67, .80, -1.18, 1.04, .98      # wheel radii, half the track, axles, floor of the bed


def wagon(k):
    X, L0, L1, HW = V(1, 0, 0), -1.62, 1.62, .54; br = lambda a=.72, b=.98: k.tone(a, b)
    for side, sx in (('l', 1), ('r', -1)):       # left and right as the driver sees them; the front is -Y, so left is +X
        for nm, r, y in (('front', RF, YF), ('back', RB, YB)): k.own(f'wheel-{nm}-{side}', (sx * TRACK, y, r)); k.wheel(r, (sx * TRACK, y, r), (sx, 0, 0), 12 if nm == 'front' else 14, .052, .095, tone=(.92, .80, .70))
    k.body()
    # running gear
    for r, y in ((RF, YF), (RB, YB)):
        k.beam((-TRACK + .12, y, r), (TRACK - .12, y, r), .11, .12, Z, 'brown', nails=False); k.beam((-.62, y, FL - .10), (.62, y, FL - .10), .11, .13, Z, 'brown', nails=False); k.lathe([(.034, -.10), (.030, .12)], 8, axis=(1, 0, 0), c=(TRACK - .03, y, r)); k.lathe([(.034, -.12), (.034, .10)], 8, axis=(1, 0, 0), c=(-TRACK + .03, y, r))
        z0, z1 = r + .05, FL - .16
        for s in (-.33, 0, .33): k.beam((s, y, z0), (s, y, z1 + .02), .09 if s else .14, .09, (0, -1, 0), 'brown', seg=1, nails=False)
        k.strap([(-.50, y - .062, r - .02), (.50, y - .062, r - .02)], .05, (0, -1, 0))
    k.pole((0, YF + .1, RF + .10), (0, YB, RB + .02), .045, .04, seg=8); [k.pole((s * .30, YB, RB + .03), (0, YB - .85, RB - .01), .03, .03, seg=7, rings=1) for s in (-1, 1)]; k.lathe([(.26, 0), (.27, .012), (.27, .03), (.24, .04)], 16, axis=Z, c=(0, YF, FL - .19))
    # tongue, double tree, yoke
    T0, T1 = V(0, YF - .02, RF + .06), V(0, -4.42, .74); k.beam(T0, V(0, -3.0, .66), .085, .10, Z, 'brown', nails=False, bev=.016, ends=False); k.pole(V(0, -2.95, .66), T1, .046, .034, seg=10, band='pole', tone=(.92, .72, .55)); k.lathe([(.049, 0), (.049, .30)], 10, axis=T1 - V(0, -3, .66), c=T1 - unit(T1 - V(0, -3, .66)) * .32); k.tube([T1 + V(0, .10, .03), T1 + V(0, .05, .10), T1 + V(0, -.02, .10), T1 + V(0, -.04, .05)], .010, 6)
    for s in (-1, 1): k.pole((s * .32, YF + .05, RF + .06), (s * .05, YF - .85, RF + .075), .034, .03, seg=7, rings=1, tone=(.85, .68, .52)); k.strap([(s * .055, YF - .92, RF + .08), (s * .055, YF - .60, RF + .08)], .05, (s, 0, 0))
    yd = -2.02; zt = .705; k.beam((-.58, yd, zt), (.58, yd, zt), .09, .05, Z, 'brown', nails=False, bev=.014); k.tube([(0, yd, zt - .08), (0, yd, zt + .07)], .014, 6); k.cap(np.array([(math.cos(a) * .03, yd + math.sin(a) * .03, zt + .07) for a in np.linspace(0, 6.283, 7)]), Z, 1., 'soot')
    for s in (-1, 1):
        k.pole((s * .55 - .40, yd - .13, zt), (s * .55 + .40, yd - .13, zt), .030, .030, seg=8, bend=.0, tone=(.9, .7, .52)); k.tube([(s * .55, yd, zt - .03), (s * .55, yd - .05, zt - .035), (s * .55, yd - .10, zt - .03)], .009, 6)
        for e in (-1, 1): x = s * .55 + e * .40; k.lathe([(.033, -.02), (.035, 0), (.033, .02)], 8, axis=X, c=(x - e * .02, yd - .13, zt)); k.tube([(x, yd - .12, zt), (x + e * .025, yd - .16, zt), (x + e * .01, yd - .21, zt - .01), (x - e * .02, yd - .18, zt - .01)], .007, 5); k.rope(V(x, yd - .2, zt - .01), V(x - e * .03, yd - .55, zt - .28), -.04, .010)        # slack end of the traces
    yy = -4.34; k.pole((-.52, yy, .70), (.52, yy, .70), .030, .030, seg=8, bend=0, tone=(.9, .7, .52)); [k.lathe([(.026, -.006), (.045, 0), (.026, .006)], 8, axis=X, c=(s * .50, yy, .70)) for s in (-1, 1)]; k.strap([(0, yy - .035, .735), (0, yy + .035, .735)], .05, Z)
    # bed
    n = 7
    for i in range(n): k.board((-HW + (i + .5) * 2 * HW / n, L0, FL), (-HW + (i + .5) * 2 * HW / n, L1, FL), 2 * HW / n - .005, .03, Z, 'brown', back=True)
    for y in (-1.45, -.7, 0, .55, 1.45): k.beam((-HW - .05, y, FL - .035), (HW + .05, y, FL - .035), .07, .05, -Z, 'brown', seg=1, nails=False)
    Hs = .42
    for s in (-1, 1):
        for i in range(2): z = FL + .03 + (i + .5) * .20; k.board((s * (HW + .012), L0, z), (s * (HW + .012), L1, z), .194, .026, (s, 0, 0), 'paint', tone=V(.24, .36, .34) * k.u(.9, 1.05), back=True, bow=.012, strip=(0, 2)[i], cuts=(.6, 1.9, 2.5))
        k.beam((s * (HW + .02), L0 - .02, FL + Hs + .035), (s * (HW + .02), L1, FL + Hs + .035), .065, .035, Z, 'brown')
        for y in (-1.5, -.78, .02, .80, 1.5): k.board((s * (HW + .045), y, FL - .06), (s * (HW + .045), y, FL + Hs + .02), .07, .035, (s, 0, 0), 'brown', seg=1, tone=br(), nails=False, back=True); k.strap([(s * (HW + .062), y, FL - .05), (s * (HW + .062), y, FL + Hs)], .025, (s, 0, 0)); [k.nail((s * (HW + .066), y, FL + z), (s, 0, 0), .011, .007) for z in (.06, .22, .37)]
    for y, d in ((L0, -1), (L1, 1)):
        for i in range(2): z = FL + .03 + (i + .5) * .20; k.board((-HW, y, z), (HW, y, z), .194, .026, (0, d, 0), 'paint', tone=V(.24, .36, .34) * k.u(.9, 1.05), back=True, seg=1)
        [k.board((s * .36, y + d * .025, FL - .03), (s * .36, y + d * .025, FL + .44), .06, .03, (0, d, 0), 'brown', seg=1, nails=False) for s in (-1, 1)]
    # seat on leaf springs, foot board, brake
    sy = -1.30; sz = FL + .68
    for i in range(2): k.board((-.56, sy - .09 + i * .18, sz), (.56, sy - .09 + i * .18, sz), .17, .03, Z, 'grey', back=True, tone=br(.85, 1))
    k.board((-.56, sy + .19, sz + .16), (.56, sy + .20, sz + .16), .20, .026, (0, -1, .12), 'grey', back=True, tone=br(.85, 1)); [k.strap([(s * .50, sy + .10, sz + .02), (s * .50, sy + .175, sz + .03), (s * .50, sy + .18, sz + .24)], .035, (0, 0, 1) if 0 else V(0, -.7, .7)) for s in (-1, 1)]
    for s in (-1, 1):
        for o, dz in ((0, 0), (.0, .16)): k.strap([(s * .50, sy - .30 + .6 * t, FL + .475 + (.085 - .085 * math.sin(math.pi * t) if not dz else .085 + .075 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 7)], .045, Z, .010)
        k.beam((s * .50, sy - .18, sz - .03), (s * .50, sy + .18, sz - .03), .05, .04, -Z, 'brown', seg=1, nails=False)
    k.board((-.52, L0 - .28, FL + .18), (.52, L0 - .28, FL + .18), .19, .025, V(0, .55, .8), 'grey', back=True); k.board((-.52, L0 - .14, FL + .05), (.52, L0 - .14, FL + .05), .19, .025, V(0, .55, .8), 'grey', back=True); [k.strap([(s * .44, L0 - .02, FL - .02), (s * .44, L0 - .20, FL + .07), (s * .44, L0 - .36, FL + .25)], .04, V(0, -.5, -.8), .008) for s in (-1, 1)]
    x = -HW - .12; k.tube([(x, -.62, FL - .30), (x, -.70, FL + .1), (x - .01, -.86, FL + .72), (x - .01, -.88, FL + .80)], .016, 7); k.strap([(x + .03, -.9 + .05 * i, FL + .42 + .012 * i) for i in range(8)], .04, (-1, 0, 0), .008); k.beam((-TRACK - .02, .30, .56), (TRACK + .02, .30, .56), .07, .08, Z, 'brown', seg=1, nails=False); [k.board((s * TRACK, .335, .46), (s * TRACK, .335, .68), .07, .06, (0, 1, 0), 'brown', seg=1, nails=False, back=True) for s in (-1, 1)]; k.tube([(x, -.62, FL - .30), (x + .03, .28, .60)], .010, 5)
    # bows and low canvas over the back two thirds
    ys = [-.62, .0, .55, 1.08, 1.56]; zs = FL + Hs + .05; HH = .78; arch = lambda a, q=1., y=0: V(math.copysign(abs(math.cos(a)) ** .62, math.cos(a)) * (HW + .062) * q, y, zs + math.sin(a) ** .82 * HH * q)
    for y in ys + [-1.02]:
        if y == -1.02: continue
        k.strap([arch(a, .935, y) for a in np.linspace(0, math.pi, 7 if k.low else 15)], .045, [unit(V(math.cos(a), 0, math.sin(a))) for a in np.linspace(0, math.pi, 7 if k.low else 15)], .014, .9, 'pole')
    yr = np.unique(np.concatenate([np.linspace(a, b, 3 if k.low else 6) for a, b in zip([-.70] + ys[1:-1], ys[1:-1] + [1.66])])); ar = np.linspace(-.10, math.pi + .10, 9 if k.low else 25); P = []
    for y in yr:
        d = min(abs(y - b) for b in ys); sg = 1 - .05 * min(1, d / .27) ** 1.3 + .012; r = []
        for a in ar: p = arch(min(max(a, 0), math.pi), 1 - (1 - sg) * min(1, .1 + 1.4 * max(0, math.sin(a))), y); e = max(0, -a, a - math.pi); w = .012 * math.sin(y * 23 + a * 2) * (1 - math.sin(min(max(a, 0), math.pi))) ; p[0] += math.copysign(w, p[0]); p[0] += math.copysign(min(e, .05) * .5, math.cos(a)); p[2] -= e * 1.5 + .025 * abs(math.sin(y * 5.6)) * (e > 0); r.append(p)
        P.append(r)
    P = np.array(P); tn = np.array([[V(1, 1, 1) * (.90 - .16 * max(0, 1 - min(abs(y - b) for b in ys) / .05)) for a in ar] for y in yr]); k.canvas(P, tn, (0, 0, 1))
    for y in ys[:-1] + [1.5]:
        for s in (-1, 1): k.rope((s * (HW + .088), y + .12, zs - .12), (s * (HW + .07), y + .05, FL + .03), 0, .007, 4, 4)
    for yend, d in ((-.70, -1), (1.66, 1)): k.tube([arch(a, 1.015, yend) for a in np.linspace(0, math.pi, 7 if k.low else 17)], .016, 6, 'canvas', .8, False)
    # load: in front of the canvas and under it
    k.barrel(-.24, -.86, FL + .015, .62, .19, .235); k.sack(.24, -.98, FL + .02, .58, .36, .2, 8, patch='sack'); k.sack(.22, -.96, FL + .20, .56, .36, .2, -6, patch='sack2'); k.crate(.20, -.50, FL + .02, .52, .40, .42, 3); k.sack(.20, -.50, FL + .45, .50, .36, .17, 86); k.sack(-.24, -.38, FL + .015, .62, .34, .24, 88, True); k.barrel(-.22, .12, FL + .015, .74, .22, .27); k.crate(.26, .12, FL + .02, .44, .55, .40, 0); k.crate(.26, .10, FL + .43, .40, .46, .30, 7, True); k.sack(-.10, .75, FL + .02, .9, .5, .3, 4); k.sack(.1, .8, FL + .3, .8, .5, .25, 90); k.bedroll(0, -.58, FL + .60, .72, .10, 4, 'wool2')
    # chuck box at the back: cupboard with drawers, table let down on a leg
    y0, y1, w, z0, z1 = 1.66, 2.10, .52, FL - .02, FL + .86; cb = lambda: k.tone(.78, 1.)
    for s in (-1, 1): [k.board((s * w, y0 + (i + .5) * .147, z0), (s * w, y0 + (i + .5) * .147, z1 - i * .035), .145, .024, (s, 0, 0), 'brown', tone=cb(), back=True, seg=1, nails=False) for i in range(3)]
    for i in range(3): k.board((-w - .03, y0 + (i + .5) * .165, z1 + .015 - i * .036), (w + .03, y0 + (i + .5) * .165, z1 + .015 - i * .036), .17, .022, V(0, .22, 1), 'grey', tone=cb(), back=True); 
    for zz in (z0, z0 + .24, z0 + .52): [k.board((-w, y0 + (i + .5) * .22, zz + .012), (w, y0 + (i + .5) * .22, zz + .012), .218, .024, Z, 'brown', tone=cb(), back=True, seg=1, nails=False) for i in range(2)]
    for i in range(4): k.board((-w, y0 + .01, z0 + (i + .5) * .21), (w, y0 + .01, z0 + (i + .5) * .21), .208, .02, (0, 1, 0), 'brown', tone=.5, seg=1, back=True)
    for a, b, xs in ((z0 + .024, z0 + .24, (-.17, .17)), (z0 + .264, z0 + .52, (0,)), (z0 + .544, z1 - .09, (-.26, .05))): [k.board((x, y0 + .22, a), (x, y0 + .22, b), .42, .02, X, 'brown', tone=cb() * .8, back=True, seg=1, nails=False) for x in xs]
    for x in (-.345, 0, .345): k.board((x - .155, y1 - .02, z0 + .125), (x + .155, y1 - .02, z0 + .125), .185, .02, (0, 1, 0), 'brown', tone=cb(), seg=1, nails=False); k.lathe([(.007, 0), (.016, .018), (.014, .03), (.001, .034)], 8, axis=(0, 1, 0), c=(x, y1 - .01, z0 + .13))
    tz = z0 + .262; [k.board((-w, y1 + .03 + (i + .5) * .165, tz - .004 * i), (w, y1 + .03 + (i + .5) * .165, tz - .004 * i), .162, .024, Z, 'grey', tone=cb(), back=True) for i in range(4)]; [k.board((s * .36, y1 + .04, tz - .03), (s * .36, y1 + .67, tz - .04), .07, .03, -Z, 'brown', seg=1, back=True) for s in (-1, 1)]; k.pole((.0, y1 + .60, 0), (0, y1 + .60, tz - .02), .026, .024, seg=7)
    for s in (-1, 1): k.tube([(s * (w - .01), y1 - .03, z1 - .16), (s * (w - .01), y1 + .2, z0 + .58), (s * (w - .01), y1 + .55, tz + .02)], .005, 4, 'iron')
    def pot(x, y, z, r=.1, h=.14, tone=1.): k.lathe([(.001, 0), (r * .8, .004), (r, h * .3), (r * .96, h * .8), (r * 1.06, h), (r * 1.06, h), (r * .9, h * .96), (r * .84, h * .3), (.001, h * .25)], 12, patch='soot', c=(x, y, z), tone=tone)
    pot(-.27, y0 + .24, z0 + .288); pot(-.10, y0 + .28, z0 + .288, .075, .10); k.sack(.15, y0 + .22, z0 + .288, .22, .17, .15, 0, True); k.sack(.36, y0 + .22, z0 + .288, .20, .16, .15, 30, True); pot(-.20, y1 + .30, tz + .012, .125, .13); k.lathe([(.001, .0), (.035, 0), (.04, .07), (.04, .07), (.036, .07), (.03, .01)], 9, patch='tin', c=(.18, y1 + .22, tz + .012)); k.lathe([(.001, .0), (.035, 0), (.04, .07), (.04, .07), (.036, .07), (.03, .01)], 9, patch='tin', c=(.30, y1 + .36, tz + .012)); [k.lathe([(.03, 0), (.032, .10), (.015, .13), (.015, .16), (.001, .16)], 8, patch='tin', c=(x, y0 + .24, z0 + .565), tone=t) for x, t in ((-.42, .8), (-.34, (.9, .6, .4)), (-.10, (.5, .7, .5)), (.16, 1.))]; k.sack(.35, y0 + .2, z0 + .565, .17, .24, .13, 10)
    # on the flanks: water barrel with tap, tool box, bucket, rope, lantern, pans, shovel
    bx, by, bz = HW + .34, -.15, FL - .38; k.barrel(bx, by, bz, .74, .215, .265, kind='grey'); [k.beam((HW - .05, by + o, bz - .03), (bx + .24, by + o, bz - .03), .08, .05, Z, 'brown', seg=1, nails=False) for o in (-.15, .15)]; [k.strap([(HW + .07, by + o, FL), (HW + .07, by + o, bz - .06)], .05, X, .012) for o in (-.15, .15)]; [k.strap([(bx + .22, by + o, bz - .05), (bx + .235, by + o, bz + .02)], .05, X, .01) for o in (-.15, .15)]; [k.tube([(bx + .27 * math.cos(a), by + .27 * math.sin(a), bz + zz) for a in np.linspace(-2.2, 2.2, 5 if k.low else 11)], .008, 4, 'rope') for zz in (.33, .42)]; k.tube([(bx + .20, by + .03, bz + .09), (bx + .30, by + .03, bz + .09), (bx + .31, by + .03, bz + .05)], .012, 6)
    k.crate(-HW - .24, .10, FL - .12, .30, .62, .34, 0, kind='grey'); k.strap([(-HW - .40, .10, FL + .05), (-HW - .40, .10, FL + .15)], .05, (-1, 0, 0), .01); [k.beam((-HW + .05, o, FL - .15), (-HW - .40, o, FL - .15), .06, .05, Z, 'brown', seg=1, nails=False) for o in (-.12, .32)]
    with k.push(move(-.28, YB + .28, FL - .44)): k.lathe([(.095, 0), (.12, .20), (.12, .20), (.11, .20), (.088, .02), (.001, .015)], 12, patch='tin', tone=.7); k.tube([(-.12, 0, .19), (-.08, 0, .30), (0, 0, .34), (.08, 0, .30), (.12, 0, .19)], .005, 4); k.rope((0, 0, .34), (0, 0, .42), 0, .006, 3)
    for j in range(5): k.tube([(HW + .085 + .012 * (j % 2), .78 + (.15 + .006 * j) * math.cos(a), FL + .16 + (.17 + .006 * j) * math.sin(a)) for a in np.linspace(0, 6.283, 8 if k.low else 15)], .010, 4, 'rope', k.u(.8, 1), False) if not (k.low and j > 1) else None
    k.lantern(HW + .11, 1.60, FL + .18); k.pole((-HW - .09, .62, FL + .30), (-HW - .10, 1.60, FL + .24), .016, .016, seg=6, rings=1, tone=(.9, .72, .55)); k.sheet_shovel((-HW - .10, .62, FL + .30)) if hasattr(k, 'sheet_shovel') else k.strap([(-HW - .09, .66, FL + .30), (-HW - .10, .50, FL + .305), (-HW - .08, .36, FL + .30)], .20, (-1, 0, 0), .004, .9); k.tube([(-HW - .05, 1.15, FL + .10), (-HW - .07, 1.15, FL + .14)], .006, 4)
    with k.push(move(-HW - .075, 1.16, FL + .17), turn('Y', -90)): k.lathe([(.001, 0), (.11, 0), (.145, .035), (.145, .035), (.135, .035), (.105, .008), (.001, .008)], 12, patch='soot')
    return dict(wheels={f'wheel-{n}-{s}': dict(radius=r, axle=[sx * TRACK, r, -y]) for n, r, y in (('front', RF, YF), ('back', RB, YB)) for s, sx in (('l', 1), ('r', -1))}, wheel_axis='x', wheel_note='the wheels turn about their own x axis; positions in glb axes, +z is the front', horses=dict(x=[-.55, .55], z=3.25, note='middle of each horse; the pole runs between them, trace hooks at z 2.2, neck yoke at z 4.34 and height 0.70'))


MODELS = {'supply-wagon': dict(make=wagon, seed=5, title='Supply wagon', text='Supply wagon of a cattle drive with loaded bed, low canvas, water barrel and a chuck box with its table down; tongue for two horses, four wheels that turn.', tags=['wagon', 'chuck wagon', 'supply', 'western', 'ranch', 'vehicle'], dust=.5, yaw=-48, pitch=14,
    views=dict(front=((-4.6, -4.6, 1.7), (0, -.5, .95), 48), back=((3.4, 4.3, 1.75), (0, .9, 1.05), 42), top=((4.5, -4.5, 4.6), (0, -.6, .8), 42), close=((-1.9, -1.9, 1.6), (-.3, -.5, 1.1), 50)))}
