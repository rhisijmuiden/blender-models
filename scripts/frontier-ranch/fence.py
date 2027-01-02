"""Pole and split rail fence in pieces of three metres that chain along X, a gate of the same length and a loose post."""
import math
import numpy as np
from timber import V, Z, move, turn
X, Y = V(1, 0, 0), V(0, 1, 0); L = 3.


def post(k, x=0., h=1.42, lean=0., r=.085): k.pole((x, 0, -.35), (x + lean, k.u(-.02, .02), h), r, r * .86, seg=9, rings=4, tip=.05, knob=.10, bend=.012)
def lash(k, x, z, r=.098):
    if k.low: return
    for o in (-.012, .012): k.tube([(x + r * math.cos(a), -.03 + (r + .035) * math.sin(a), z + o + .035 * math.cos(a)) for a in np.linspace(0, 6.283, 8)], .009, 3, 'rope', .8, False)


def rail_piece(which):
    """rails lie before the post; the left end sits high, the right end low, so that the rails of two pieces cross on a post"""
    def f(k):
        post(k, 0, 1.42 + (.06, -.04, .02)[which], (.015, -.02, .03)[which]); zs = (.36, .76, 1.14)
        for i, z in enumerate(zs):
            a, b = V(-.16 + k.u(-.04, .03), -.125, z + .048), V(L + .15 + k.u(-.04, .04), -.125, z - .048); r = .050 + k.u(-.004, .006); sp = (.28, .34, 0., .3)[(i + which) % 4]
            if which == 2 and i == 1 : # a rail that broke and hangs on the ground
                m = V(1.62, -.14, z - .10); k.pole(a, m, r, r * .9, seg=7, rings=3, split=.3, caps=(True, True)); k.pole(V(1.30, -.20, .03), b, r * .85, r, seg=7, rings=3, split=.3)
            else: k.pole(a, b, r, r * .88, seg=7, rings=4, split=sp, bend=(.010, .014, .018)[which])
        if which == 1: k.pole((1.5, -.01, -.3), (1.47, -.01, 1.22), .05, .045, seg=7, rings=2)
        lash(k, .0, .78); lash(k, .01, 1.16)
        return dict(pitch=3.0, note='origin at the foot of the left post; the next piece starts at x = 3.0, close the row with fence-post. The rails reach 15 cm past both ends and cross on the post.')
    return f


def gate(k):
    post(k, 0, 1.62, 0, .10); k.strap([(.0, -.10, 1.22), (.10, -.10, 1.22)], .05, -Y, .01); k.strap([(.0, -.10, .36), (.10, -.10, .36)], .05, -Y, .01); k.own('leaf', (.12, -.10, 0)); a, b, y = .15, 2.84, -.10
    for z in (.30, .58, .86, 1.20): k.board((a, y, z), (b, y, z + .0), .12, .03, -Y, 'grey', back=True, bow=.008, rag=.015)
    for x in (a + .06, b - .06): k.board((x, y - .032, .22), (x, y - .032, 1.34 if x < 1 else 1.28), .12, .032, -Y, 'grey', back=True, seg=1)
    k.board((a + .10, y + .03, .32), (b - .10, y + .03, 1.18), .10, .026, Y, 'grey', back=True, nails=False); k.board((1.5, y - .03, .24), (1.5, y - .03, 1.26), .10, .028, -Y, 'grey', back=True, seg=1)
    for z in (.36, 1.22): k.strap([(.10, y - .052, z), (.70, y - .052, z)], .045, -Y, .007); k.lathe([(.020, -.05), (.020, .05)], 7, c=(.115, y - .01, z)); [k.nail((.25 + .16 * j, y - .058, z), -Y, .010, .006) for j in range(3)]
    if not k.low: k.tube([(b - .03, y - .03 + .02 * math.cos(t), .86 + .06 * math.sin(t)) for t in np.linspace(0, 6.283, 9)], .007, 4, caps=False); k.rope((b - .03, y - .05, .82), (b - .05, y - .06, .45), 0, .009, 4)
    k.body(); return dict(pitch=3.0, leaf='object leaf turns about y at its origin, rotation 0 is closed', note='origin at the foot of the hinge post; the post of the next piece at x = 3.0 (or fence-post) takes the latch')


def single(k): post(k, 0, 1.5, .01, .09); lash(k, 0, .78); lash(k, .01, 1.16); return dict(note='closes a row of fence pieces and stands at corners')


T = ['fence', 'rail', 'ranch', 'western', 'modular']; S = (2048, 1024, 1024)
def e(f, seed, title, text, v): return dict(make=f, seed=seed, size=S, title=title, text=text, tags=T, dust=.6, yaw=-28, pitch=14, views={'front': v})
v = ((-.6, -3.6, 1.6), (1.5, 0, .65), 52)
MODELS = {'fence-rail-a': e(rail_piece(0), 3, 'Rail fence A', 'Split rail fence, piece of three metres that chains along x.', v), 'fence-rail-b': e(rail_piece(1), 8, 'Rail fence B', 'Split rail fence with a middle stake, piece of three metres.', v),
          'fence-rail-c': e(rail_piece(2), 14, 'Rail fence C', 'Split rail fence with a broken rail, piece of three metres.', v), 'fence-gate': e(gate, 5, 'Fence gate', 'Plank gate of three metres in the rail fence, with a leaf that turns.', v), 'fence-post': e(single, 6, 'Fence post', 'Loose post that closes a row of rail fence.', ((-.9, -1.9, 1.5), (0, 0, .7), 45))}
