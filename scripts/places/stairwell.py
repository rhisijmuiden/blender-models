"""The glass tower with stairs and a lift that stands against a building with more than one floor.

    blender -b -P tools/models/outdoor/stairwell.py

Pieces that stack: one per floor (3.2 m, as StationView.LevelH), one with a street door, a roof and an open landing. The building is at z = 0, the tower sticks out to +z.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import Build, COLORS

COLORS['glass'] = (.55, .7, .75)
W, D, H = 1.6, 3.3, 3.2   # half the width, depth, height of a floor
LAND, TURN = 1.15, 2.6    # where the stairs begin, and the landing halfway


def rail(b, pts, h=.95):
    b.tube([(x, y + h, z) for x, y, z in pts], .022, 'metal', 6)
    for x, y, z in pts: b.tube([(x, y, z), (x, y + h, z)], .016, 'metal', 6)


def frame(b, h, door=False):
    """Posts, bars and panes round three sides."""
    for x in (-W, W):
        for z in (.06, D): b.box(x - .06, 0, z - .06, x + .06, h, z + .06, 'darkmetal')
        for z in (D / 3, D * 2 / 3): b.box(x - .03, 0, z - .03, x + .03, h, z + .03, 'darkmetal')
        for y in (.04, 1.05, h - .08): b.box(x - .035, y, .06, x + .035, y + .05, D, 'darkmetal')
        b.box(x - .01, .09, .1, x + .01, h - .08, D - .05, 'glass')
    gap = (-.52, .52) if door else None
    for x in (-W / 3 if not door else -.55, W / 3 if not door else .55): b.box(x - .03, 0, D - .03, x + .03, h, D + .03, 'darkmetal')
    for y in (.04, 1.05, h - .08):
        for a, c in (((-W, gap[0]), (gap[1], W)) if door and y < 2 else ((-W, W),)): b.box(a, y, D - .035, c, y + .05, D + .035, 'darkmetal')
    for a, c in (((-W, gap[0]), (gap[1], W)) if door else ((-W, W),)): b.box(a + .05, .09, D - .01, c - .05, h - .08, D + .01, 'glass')
    if door:
        b.box(-.52, 2.2, D - .035, .52, 2.28, D + .035, 'darkmetal'); b.box(-.5, 2.28, D - .01, .5, h - .08, D + .01, 'glass')
        for s in (-1, 1): b.box(0 if s > 0 else -.5, .05, D - .01, .5 if s > 0 else 0, 2.18, D + .01, 'glass'); b.box(s * .01, .03, D - .025, s * .05, 2.2, D + .025, 'metal'); b.tube([(s * .1, .8, D + .05), (s * .1, 1.5, D + .05)], .016, 'chrome', 8)
        b.box(-1.0, 2.45, D, 1.0, 2.55, D + .9, 'darkmetal'); b.box(-.9, -.1, D, .9, .02, D + .7, 'concrete')


def slab(b, y):
    """Floor in front of the door: the stairs and the lift go through the rest."""
    b.box(-W, y - .2, 0, W, y, LAND, 'concrete'); b.box(-W - .07, y - .2, D - .06, W + .07, y, D + .07, 'darkmetal')
    for x in (-W, W): b.box(x - .07, y - .2, 0, x + .07, y, D, 'darkmetal')


def stairs(b):
    n = 9; rise = H / 2 / n; run = (TURN - LAND) / n
    for i in range(n):
        z = LAND + run * i; y = rise * (i + 1); b.box(-1.5, y - .05, z, -.82, y, z + run + .03, 'deck')
        z = TURN - run * i; y = H / 2 + rise * (i + 1); b.box(-.78, y - .05, z - run - .03, -.1, y, z, 'deck')
    b.box(-1.5, H / 2 - .1, TURN, -.1, H / 2, D - .07, 'concrete')
    for x, a, c in ((-1.5, 0, 1), (-.82, 0, 1), (-.78, 1, 2), (-.1, 1, 2)):
        p = ((x, a * H / 2, LAND), (x, H / 2, TURN)) if a == 0 else ((x, H / 2, TURN), (x, H, LAND)); b.tube([(q[0], q[1] - .06, q[2]) for q in p], .045, 'darkmetal', 6)
    rail(b, [(-.8, .05, LAND), (-.8, H / 4, (LAND + TURN) / 2), (-.8, H / 2, TURN)]); rail(b, [(-.1, H / 2, TURN), (-.1, H * .75, (LAND + TURN) / 2), (-.1, H, LAND)])


def lift(b, car):
    x0, x1, z0, z1 = .2, 1.45, LAND + .02, 2.55
    for x in (x0, x1):
        for z in (z0, z1): b.box(x - .03, 0, z - .03, x + .03, H, z + .03, 'metal')
    b.box(x0, 2.15, z0 - .03, x1, 2.3, z0 + .03, 'metal'); m = (x0 + x1) / 2
    for a, c in ((x0 + .04, m - .01), (m + .01, x1 - .04)): b.box(a, .02, z0 - .02, c, 2.15, z0 + .01, 'chrome')
    b.box(x0 - .16, 1.0, z0 - .03, x0 - .06, 1.25, z0, 'darkmetal'); b.box(x0 - .125, 1.1, z0 - .035, x0 - .095, 1.13, z0 - .03, 'lampglass')
    for x in (x0 + .12, x1 - .12): b.box(x - .02, 0, z1 - .08, x + .02, H, z1 - .04, 'darkmetal')
    if car:
        b.box(x0 + .06, .0, z0 + .08, x1 - .06, .08, z1 - .12, 'darkmetal'); b.box(x0 + .06, 2.2, z0 + .08, x1 - .06, 2.32, z1 - .12, 'darkmetal'); b.box(x0 + .1, .08, z1 - .16, x1 - .1, 2.2, z1 - .13, 'paint')
        b.box(x0 + .3, 2.17, z0 + .3, x1 - .3, 2.2, z1 - .4, 'lampglass')
    for x in (m - .04, m + .04): b.tube([(x, 2.3 if car else 0, 1.9), (x, H, 1.9)], .008, 'darkmetal', 4)


def piece(name, door=False):
    b = Build(60); slab(b, 0); frame(b, H - .2, door); stairs(b); lift(b, door); b.box(-.9, H - .26, .3, .9, H - .22, .42, 'lampglass')
    if door: b.box(-W, -.12, 0, W, 0, D, 'concrete')
    b.save(name)


def top():
    """A flat roof with the housing of the lift."""
    b = Build(61); b.box(-W - .16, -.2, 0, W + .16, .06, D + .18, 'darkmetal'); b.box(-W - .05, .06, .02, W + .05, .12, D + .06, 'stone', 'd')
    b.box(.1, .12, 1.0, 1.55, 1.0, 2.7, 'corrugated', 'd'); b.box(.02, 1.0, .92, 1.63, 1.08, 2.78, 'darkmetal')
    for i in range(5): y = .35 + i * .1; b.box(.5, y, 2.7, 1.15, y + .04, 2.74, 'darkmetal')
    b.save('stairwell_top')


def low():
    """Landing with a rail: the floor you look at, where the building stands behind it."""
    b = Build(62); slab(b, 0); b.box(-W, -.2, LAND, W, 0, D, 'concrete')
    for x in (-W, W): b.box(x - .01, .08, .08, x + .01, .95, D - .05, 'glass'); b.box(x - .03, .95, 0, x + .03, 1.0, D, 'darkmetal')
    b.box(-W, .08, D - .01, W, .95, D + .01, 'glass'); b.box(-W, .95, D - .03, W, 1.0, D + .03, 'darkmetal')
    for x in (-W, 0, W): b.box(x - .03, 0, D - .03, x + .03, 1.0, D + .03, 'darkmetal')
    b.box(.2, 0, LAND + .02, 1.45, .95, 2.55, 'metal'); b.box(.28, .95, LAND + .1, 1.37, .96, 2.47, 'darkmetal')
    b.save('stairwell_low')


piece('stairwell'); piece('stairwell_door', True); top(); low()
