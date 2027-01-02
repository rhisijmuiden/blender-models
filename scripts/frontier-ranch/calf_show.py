"""Contact sheet of the finished calf, straight from the .glb files (without the fur of the game shader).

    blender --background --python scripts/frontier-ranch/calf_show.py -- WORKFOLDER [panel ...]

Writes WORKFOLDER/calf-sheet.png. With panel names only those are rendered again; the others are taken from the last run.
"""
import json, math, os, struct, sys
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
arg = sys.argv[sys.argv.index('--') + 1:]; WORK = arg[0]; WANT = arg[1:]; W, H = 800, 600


def start(ground=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        S.cycles.device = 'GPU'
    except TypeError: pass
    S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = W, H; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35; S.render.image_settings.file_format = 'PNG'
    for turn, lift, power, angle, col in ((52, 42, 3.6, .02, (1, .92, .80)), (-60, 30, .8, .8, (.8, .9, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.angle = angle; l.color = col; o = bpy.data.objects.new('s', l); S.collection.objects.link(o); t, e = math.radians(turn), math.radians(lift); o.rotation_euler = Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); S.world = w; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.62, .74, .92, 1); b.inputs[1].default_value = .7
    bpy.ops.mesh.primitive_plane_add(size=400); m = bpy.data.materials.new('earth'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.34, .27, .15, 1); b.inputs['Roughness'].default_value = .95; bpy.context.object.data.materials.append(m); return S


def animal(name, at=(0, 0), turn=0., clip=None, frame=0.):
    """one .glb without its vertex colour (fur length), which viewers would multiply into the colour"""
    b = open(f'{ROOT}/models/frontier-ranch/{name}/{name}.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n])
    for m in j['meshes']:
        for p in m['primitives']: p['attributes'].pop('COLOR_0', None)
    J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4); f = f'{WORK}/show.glb'; open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(J) + len(b) - 20 - n) + struct.pack('<II', len(J), 0x4E4F534A) + J + b[20 + n:])
    before, acts = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]; arm = next(o for o in new if o.type == 'ARMATURE'); acts = {a.name.split('.')[0].split('_')[0]: a for a in bpy.data.actions if a not in acts}; arm.animation_data_create()
    for o in new:
        if o.type == 'MESH' and not o.find_armature(): bpy.data.objects.remove(o)
    for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
    arm.animation_data.action = None
    for q in arm.pose.bones: q.matrix_basis.identity()
    if clip: arm.animation_data.action = acts[clip]; arm.animation_data.action_slot = acts[clip].slots[0]; bpy.context.scene.frame_set(int(frame), subframe=frame % 1)
    arm.location = (at[0], at[1], 0); arm.rotation_mode = 'XYZ'; arm.rotation_euler = (0, 0, math.radians(turn)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in new:                                                                     # keep the pose: the next animal moves the clock
        try: o.type
        except ReferenceError: continue
        if o.type == 'MESH' and o.find_armature(): ev = o.evaluated_get(dg); q = bpy.data.objects.new(name, bpy.data.meshes.new_from_object(ev)); q.matrix_world = ev.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); o.hide_render = True


def camera(S, at, look, ortho=None, lens=70):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = at; o.rotation_euler = (Vector(at) - Vector(look)).to_track_quat('Z', 'Y').to_euler(); c.clip_start = .02; c.clip_end = 500; c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho


C = 'longhorn-calf'
def strip(S, clip, N):
    for i in range(4): animal(C, at=(0, -1.95 + 1.3 * i), clip=clip, frame=i * N / 4)
    camera(S, (14, -2.2, 2.0), (0, 0, .42), 5.3)


PANELS = {
    'side': lambda S: (animal(C), camera(S, (6, .1, .75), (0, .0, .45), 1.45)),
    'front': lambda S: (animal(C), camera(S, (0, -6, .8), (0, 0, .46), 1.45)),
    'quarter': lambda S: (animal(C, clip='idle', frame=20), camera(S, (2.6, -3.4, 1.25), (0, -.05, .45), lens=100)),
    'behind': lambda S: (animal(C, clip='idle', frame=70), camera(S, (2.9, 3.2, 1.5), (0, .0, .43), lens=100)),
    'head': lambda S: (animal(C, clip='idle', frame=4), camera(S, (1.5, -2.1, 1.05), (.02, -.48, .78), lens=150)),
    'cow': lambda S: (animal('longhorn-cow', at=(-.9, .1)), animal(C, at=(.35, -.35)), camera(S, (7.5, -6.5, 1.9), (-.25, -.05, .78), lens=92)),
    'coats': lambda S: ([animal(C + c, at=(-1.7 + .85 * i, 0), turn=40, clip='idle', frame=(5, 47, 92, 130, 165)[i]) for i, c in enumerate(('-speckled', '-brindle', '', '-black-pied', '-dun'))], camera(S, (.4, -9, 1.6), (.05, 0, .42), lens=72)),
    'graze': lambda S: (animal(C, clip='graze', frame=12), camera(S, (3.4, -2.6, 1.1), (0, -.1, .36), lens=100)),
    'levels': lambda S: ([animal(C + c, at=(-1.5 + 1.0 * i, 0), turn=45, ) for i, c in enumerate(('', '-medium', '-low', '-far'))], camera(S, (.4, -9, 1.6), (.05, 0, .42), lens=78)),
    'walk': lambda S: strip(S, 'walk', 30), 'run': lambda S: strip(S, 'run', 15),
    'play-30m': lambda S: (animal(C + '-medium', at=(.6, 0), turn=70, clip='walk', frame=5), animal(C + '-speckled', at=(3.6, 2), turn=-60, clip='run', frame=4), animal(C + '-low', at=(-5, 3), turn=130, clip='graze', frame=4), animal('longhorn-cow-medium', at=(-1.9, .6), turn=75, clip='walk', frame=9), camera(S, (0, -24, 18), (-.3, 0, .3), lens=100))}


def main():
    order = ['side', 'front', 'quarter', 'behind', 'head', 'graze', 'cow', 'coats', 'levels', 'walk', 'run', 'play-30m']
    for k in order:
        f = f'{WORK}/panel_{k}.png'
        if (WANT and k not in WANT) and os.path.exists(f): continue
        S = start(); PANELS[k](S); S.render.filepath = f; bpy.ops.render.render(write_still=True); print('panel', k, flush=True)
    cols = 4; rows = -(-len(order) // cols); O = np.ones((rows * H, cols * W, 4), 'f4')
    for i, k in enumerate(order):
        im = bpy.data.images.load(f'{WORK}/panel_{k}.png'); A = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(A); r, c = divmod(i, cols); O[(rows - 1 - r) * H:(rows - r) * H, c * W:(c + 1) * W] = A.reshape(H, W, 4); bpy.data.images.remove(im)
    im = bpy.data.images.new('o', cols * W, rows * H); im.pixels.foreach_set(O.ravel()); im.filepath_raw = f'{WORK}/calf-sheet.png'; im.file_format = 'PNG'; im.save()


if __name__ == '__main__': main()
