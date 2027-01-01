"""Puts finished models on their places to check that they fit: blender -b -P preview.py -- out.png desk mixer mic [folder]"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, render
from mathutils import Matrix

out, desk, mixer, mic = sys.argv[sys.argv.index('--') + 1:][:4]
folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'assets', 'models', 'made')
kit.reset()


def load(key, at=Matrix()):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(folder, key + '.glb')); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if not o.parent:
            o.matrix_world = at @ o.matrix_world
    bpy.context.view_layer.update(); return {o.name.split('.')[0]: o for o in new}


d = load(desk); P = {k: v.matrix_world.copy() for k, v in d.items() if k[:5] in ('slot_', 'place')}
for slot, key in (('mixer', mixer), ('mic1', mic), ('mic2', mic), ('mic3', mic), ('screens', 'screens'), ('speaker_l', 'speaker'), ('speaker_r', 'speaker'), ('phone', 'phone'), ('camera', 'camera'), ('turntables', 'turntables')):
    load(key, P['slot_' + slot])
for k in ('host', 'guest1', 'guest2'):
    m = kit.Model(k); q = P['place_' + k].to_translation(); c = '#b82f80' if k == 'host' else '#1f6fc4'
    with m.at(q.x, q.y, 0, rz=180 if k == 'host' else 180):
        m.cyl(.14, .80, mat='matte', c='#2b3148', r2=.15, n=24); m.lathe([(.15, .8), (.19, 1.1), (.21, 1.36), (.12, 1.45), (.055, 1.48), (.055, 1.53)], mat='matte', c=c); m.ball(.115, 0, 0, 1.62, 'matte', '#eebf9b', sq=(1, 1, 1))
    m.build()
objs = [o for o in bpy.data.objects if o.type == 'MESH']; render.stage(objs, True); import numpy as np
pts = np.array([(x, y, z) for x in (-1.5, 1.5) for y in (-1, 1) for z in (0, 1.7)])
base = out[:-4]
render.shoot(base + '_guest.png', pts, 28, 38, 1400, 1000); render.shoot(base + '_host.png', pts, 205, 35, 1400, 1000); render.shoot(base + '_eye.png', pts, 180, 24, 1400, 1000, aim=(0, 0, 1.25), span=1.7); render.shoot(base + '_top.png', pts, 0, 89, 1400, 1000)
render.sheet(base + '.jpg', [base + q + '.png' for q in ('_guest', '_host', '_eye', '_top')], 2)
