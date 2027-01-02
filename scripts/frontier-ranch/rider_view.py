"""Clay pictures of the separate fields, for judging them while working."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import horse_shape, rider_shape as R, horse_view as W, horse_field as H
arg = sys.argv[sys.argv.index('--') + 1:]; out = arg[0]; f = f'{out}/h003.npz'
if not os.path.exists(f) or 'new' in arg: s = horse_shape.build('stock', step=.003); np.savez(f, D=s.D, lo=s.lo, h=s.h)
q = np.load(f); hg = H.Grid(q['D'], q['lo'], q['h'], True); g = lambda s: H.Grid(s.D, s.lo, s.h, True)
S = {}; S['blanket'] = R.blanket(hg); S['saddle'] = R.saddle(hg); print('tack', flush=True)
for n in ('shirt', 'vest', 'boots', 'gloves', 'face', 'bandana', 'stirrup', 'bedroll', 'holster'): S[n] = getattr(R, n)(hg); print(n, S[n].D.shape, flush=True)
S['legs'] = R.legs(hg, [hg, g(S['blanket']), g(S['saddle'])])
C = dict(blanket=(.5, .15, .12), saddle=(.35, .2, .1), shirt=(.55, .55, .5), vest=(.2, .2, .22), boots=(.15, .1, .08), gloves=(.6, .45, .25), face=(.75, .5, .4), bandana=(.6, .1, .1), stirrup=(.4, .3, .2), bedroll=(.4, .4, .45), holster=(.3, .18, .1), legs=(.42, .30, .2))
W.scene(820, 760); P, F = H.polygons(hg.D, hg.lo, hg.h, True); W.add('h', P * (1, -1, 1), F[:, ::-1], (.5, .36, .25))
for n, s in S.items():
    P, F = H.polygons(s.D, s.lo, s.h, True); W.add(n, P * (1, -1, 1), F[:, ::-1], C[n])
    if s.lo[0] > 0 and n != 'holster': W.add(n, P * (-1, -1, 1), F, C[n])
V = {'r_all': [((0, .2, 1.25), 2.7, 90, 4), ((0, .15, 1.3), 2.6, 35, 10), ((0, .1, 1.3), 2.5, 0, 4), ((0, .1, 1.3), 2.6, 150, 12)], 'r_body': [((0, .1, 1.9), 1.15, 90, 0), ((0, .1, 1.9), 1.15, 40, 8), ((0, .1, 1.9), 1.15, 5, 0), ((0, .0, 1.9), 1.15, 160, 10)], 'r_leg': [((0, .05, 1.2), 1.1, 90, 0), ((.2, .05, 1.2), 1.1, 20, 0), ((.0, .05, 1.5), 1., 60, 35), ((.1, .0, 1.3), 1.1, 150, 10)], 'r_face': [((0, .08, 2.25), .38, 90, 0), ((0, .1, 2.25), .38, 35, 0), ((0, .1, 2.25), .38, 0, 0), ((.03, .31, 1.75), .3, 45, 20)]}
for n, vs in V.items():
    fs = []
    for i, v in enumerate(vs): p = f'{out}/_{i}.png'; W.shoot(p, *v); fs.append(p)
    W.sheet(fs, f'{out}/{n}.png', 2)
