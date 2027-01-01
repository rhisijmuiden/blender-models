"""Builds the models of the wilderness collection with their pictures.
pip install bpy==5.3.1 numpy scipy pillow ; python build.py [model ...]      without names: all of them"""
import sys, os, math, json, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'shared')]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
import nature, fort, glb, materials, preview
from mathutils import Matrix
TURN = Matrix.Rotation(math.pi, 4, 'Z')        # everything is built facing +Y, the front must be -Y
PINE = 16.0                                    # the pines are built 1 unit high


def pine(i, lod): return lambda: [(nature.make_pines()[i * 2 + lod], 'Pine', Matrix.Scale(PINE, 4))]
def prop(i, name): return lambda: [(nature.props()[i], name, Matrix())]
def bush(i, name): return lambda: [(nature.bushes()[i], name, Matrix())]


def whole_fort(far):
    def f():
        fort.FAR = far; F = fort.Fort; out = []
        pal = fort.palisade(); a, b = fort.huts(); tw = F(75); tw.plain = {**F.plain, 'log': 'plank', 'steel': 'plank'}; [fort.tower(tw, *t) for t in fort.TOWERS]; y = fort.yard()
        for n, m in (('Palisade', pal), ('HutsWest', a), ('HutsEast', b), ('Towers', tw), ('Yard', y)): out.append((m.obj(n), n, Matrix()))
        if not far:
            for i, o in enumerate(fort.boulders()[0]): bpy.context.view_layer.update(); out.append((o, 'Rock%d' % (i + 1), o.matrix_world.copy()))
        for n, sg, x in (('GateLeft', 1, 1.02), ('GateRight', -1, 5.78)): out.append((fort.leaf(sg).obj(n), n, Matrix(), (x, 23.4, 0)))
        fort.FAR = False; return out
    return f


def part(make, name, seed, turn=0.):
    def f(): m = fort.Fort(seed); make(m); return [(m.obj(name), name, Matrix.Rotation(turn, 4, 'Z'))]
    return f


W = 'Quiet Ridge'
MODELS = {
    'pine-full': (pine(0, 0), 'Pine, full', 'Pine of 16 m with branches almost to the ground.', ['tree', 'forest']),
    'pine-full-low': (pine(0, 1), 'Pine, full, low detail', 'Light version of the full pine, for trees further away.', ['tree', 'forest', 'low-poly']),
    'pine-tall': (pine(1, 0), 'Pine, tall', 'Pine of 16 m with a bare lower trunk and a few dead branches.', ['tree', 'forest']),
    'pine-tall-low': (pine(1, 1), 'Pine, tall, low detail', 'Light version of the tall pine, for trees further away.', ['tree', 'forest', 'low-poly']),
    'pine-wide': (pine(2, 0), 'Pine, wide', 'Dense, wide pine of 16 m.', ['tree', 'forest']),
    'pine-wide-low': (pine(2, 1), 'Pine, wide, low detail', 'Light version of the wide pine, for trees further away.', ['tree', 'forest', 'low-poly']),
    'bush-round': (bush(0, 'Bush'), 'Bush, round', 'Leafy bush to hide behind.', ['plant', 'forest', 'cover']),
    'bush-low': (bush(1, 'Bush'), 'Bush, low', 'Low, wide leafy bush.', ['plant', 'forest', 'cover']),
    'bush-tall': (bush(2, 'Bush'), 'Bush, tall', 'Leafy bush higher than a person.', ['plant', 'forest', 'cover']),
    'tall-grass': (bush(3, 'Grass'), 'Tall grass', 'Patch of dry grass up to the waist.', ['plant', 'field', 'cover']),
    'tall-grass-wide': (bush(4, 'Grass'), 'Tall grass, wide', 'Wider and slightly lower patch of dry grass.', ['plant', 'field', 'cover']),
    'undergrowth': (prop(5, 'Undergrowth'), 'Undergrowth', 'Small ground plant of pine-like twigs.', ['plant', 'forest']),
    'rock-rough': (prop(0, 'Rock'), 'Rock, rough', 'Boulder of about two metres.', ['rock', 'terrain']),
    'rock-high': (prop(1, 'Rock'), 'Rock, high', 'Higher boulder with flat faces.', ['rock', 'terrain']),
    'rock-long': (prop(2, 'Rock'), 'Rock, long', 'Long, low boulder.', ['rock', 'terrain']),
    'rock-slab': (prop(3, 'Rock'), 'Rock slab', 'Large flat rock to lie on, such as a lookout.', ['rock', 'terrain']),
    'fallen-log': (prop(4, 'Log'), 'Fallen log', 'Sawn trunk of five metres on the ground.', ['wood', 'forest', 'cover']),
    'treehouse': (lambda: [(nature.treehouse(), 'Treehouse', Matrix())], 'Treehouse', 'Cabin with an open deck, bunk, lantern and ladder, eight metres up in a pine.', ['building', 'wood', 'forest']),
    'range-target': (lambda: [(nature.target(), 'Target', Matrix())], 'Range target', 'Steel silhouette target in a wooden frame.', ['shooting', 'target']),
    'survivor-fort': (whole_fort(False), 'Survivor fort', 'Palisade with huts, sheds, two watchtowers, a truck and a yard. The gate leaves GateLeft and GateRight turn on their hinges.', ['building', 'wood', 'fort', 'post-apocalyptic']),
    'survivor-fort-low': (whole_fort(True), 'Survivor fort, low detail', 'Light version of the survivor fort, for seeing it from far away.', ['building', 'wood', 'fort', 'post-apocalyptic', 'low-poly']),
    'watchtower': (part(lambda m: fort.tower(m, 0, 0, 8., 1), 'Watchtower', 75), 'Watchtower', 'Wooden watchtower with a roof and a ladder, platform at eight metres.', ['building', 'wood', 'fort']),
    'watchtower-high': (part(lambda m: fort.tower(m, 0, 0, 12., 1), 'Watchtower', 75), 'Watchtower, high', 'Wooden watchtower with a roof and a ladder, platform at twelve metres.', ['building', 'wood', 'fort']),
    'abandoned-truck': (part(lambda m: fort.truck(m, 0, 0, 0), 'Truck', 64, math.pi / 2), 'Abandoned truck', 'Old truck with a canvas cover, left behind for years.', ['vehicle', 'post-apocalyptic']),
}


def build(key):
    make, name, text, tags = MODELS[key]
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='io_scene_gltf2'); nature.S = S = bpy.context.scene
    parts = make(); keep = []
    for o, n, m, *pos in parts:
        o.matrix_world = Matrix(); o.data.transform(TURN @ m); o.location = TURN @ nature.V(pos[0]) if pos else (0, 0, 0); keep.append(o)
    if len(parts) == 1:      # origin on the floor in the middle; parts that go into the ground stay below it
        v = [p.co for p in keep[0].data.vertices]
        if key.startswith(('rock', 'fallen', 'abandoned')): keep[0].data.transform(Matrix.Translation([-(min(p[i] for p in v) + max(p[i] for p in v)) / 2 for i in (0, 1)] + [-min(p[2] for p in v) if key.startswith('rock') else 0]))
    for o in [o for o in bpy.data.objects if o not in keep]: bpy.data.objects.remove(o)
    for o, p in zip(keep, parts): o.name = '_' + p[1]
    for o, p in zip(keep, parts):
        o.name = o.data.name = p[1]
        for k in list(o.keys()): del o[k]
    out = os.path.join(ROOT, 'models', 'wilderness', key); os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        raw = os.path.join(t, 'raw.glb'); bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', export_yup=True, export_image_format='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_apply=True)
        g = glb.Glb(raw); materials.fix(g); g.save(os.path.join(out, key + '.glb'))
    json.dump(dict(name=name, description=text, tags=tags, project=W, script='scripts/wilderness/build.py'), open(os.path.join(out, 'model.json'), 'w'), indent=2); open(os.path.join(out, 'model.json'), 'a').write('\n')
    preview.render(os.path.join(out, key + '.glb'), os.path.join(out, key + '.png'), threads=int(os.environ.get('THREADS', 0)), yaw=-35)
    print('BUILT', key, flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t:
        materials.T = os.environ.get('TEXTURES', t) + '/'
        if 'TEXTURES' not in os.environ: subprocess.run([sys.executable, os.path.join(HERE, 'textures.py'), t], check=True)
        for k in sys.argv[1:] or MODELS: build(k)
