"""Quick grey pictures of the calf straight from a coarse distance field, to judge its shape before the slow stages.

    blender --background --python scripts/frontier-ranch/calf_view.py -- WORKFOLDER [step] [view ...]
    blender --background --python scripts/frontier-ranch/calf_view.py -- WORKFOLDER motion [clip ...]

The second form needs the stages mesh and rig: a strip of frames per clip, and a measurement of the feet on the ground.
"""
import math, os, sys
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import calf_shape as shape
arg = sys.argv[sys.argv.index('--') + 1:]; WORK = arg[0]; MOTION = len(arg) > 1 and arg[1] == 'motion'; STEP = float(arg[1]) if len(arg) > 1 and not MOTION else .004; WANT = arg[2:]
# name: from, look at, width of the picture in metres
VIEWS = {'side': ((5, -.1, .47), (0, -.1, .47), 1.35), 'front': ((0, -5, .5), (0, 0, .47), 1.1), 'quarter': ((3.4, -3.6, 1.6), (0, -.06, .45), 1.25), 'back': ((2.4, 4, 1.5), (0, .0, .45), 1.25), 'top': ((0.01, 0, 6), (0, -.1, .4), 1.35),
         'head': ((2.2, -2.3, 1.1), (.02, -.52, .78), .42), 'face': ((.0, -3, 1.7), (.0, -.52, .79), .42), 'headside': ((3, -.50, .80), (0, -.50, .78), .42), 'foreleg': ((3, -1.4, .4), (.06, -.2, .2), .52), 'hindleg': ((3, .3, .4), (.06, .29, .22), .56)}


def main():
    import openvdb
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
    def solid(name, lo, hi, step):
        s = shape.build(lo, hi, step) if lo else shape.build(step=step); D = s.D; n0 = int(round(-s.lo[0] / s.h)); g = openvdb.FloatGrid(); g.copyFromArray(np.ascontiguousarray(np.concatenate([D[n0 + 1:][::-1], D[n0:]], 0))); P, T, Q = g.convertToPolygons(0., 0.)
        P = np.asarray(P, 'f8') * s.h; P[:, 0] -= (D.shape[0] - n0 - 1) * s.h; P[:, 1] += s.lo[1]; P[:, 2] += s.lo[2]; P[:, 1] *= -1; me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], np.asarray(Q).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(Q)); o = bpy.data.objects.new(name, me); S.collection.objects.link(o)
        for sx in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=shape.EYE_R, location=shape.head(*shape.EYE) * np.array([sx, -1, 1])); e = bpy.context.object; e.color = (.03, .02, .02, 1); e.parent = o; e.name = name + 'eye'
        o.color = (.62, .42, .30, 1); return [o] + list(o.children)
    want = WANT or list(VIEWS); near = [v for v in want if v.startswith(('head', 'face'))]; sets = {}
    if len(near) < len(want): sets['body'] = solid('body', None, None, STEP)
    if near: sets['head'] = solid('head', (-4 * STEP / 2, .32, .60), (.205, .70, .95), STEP / 2)
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'OBJECT'; S.display.shading.show_cavity = True; S.display.shading.show_shadows = True; S.render.resolution_x = S.render.resolution_y = 700; w = bpy.data.worlds.new('w'); w.color = (.8, .8, .8); S.world = w; S.view_settings.view_transform = 'Standard'
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.type = 'ORTHO'; pics = []
    for v in want:
        a, b, wide = VIEWS[v]; cam.location = a; cam.rotation_euler = (Vector(a) - Vector(b)).to_track_quat('Z', 'Y').to_euler(); cd.ortho_scale = wide
        for k, obs in sets.items():
            for o in obs: o.hide_render = (k == 'head') != (v in near)
        S.render.filepath = f'{WORK}/view_{v}.png'; S.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); A = np.empty(700 * 700 * 4, 'f4'); im.pixels.foreach_get(A); pics.append(A.reshape(700, 700, 4)); bpy.data.images.remove(im); os.remove(S.render.filepath)
    cols = min(len(pics), 5); rows = -(-len(pics) // cols); O = np.ones((rows * 700, cols * 700, 4), 'f4')
    for i, A in enumerate(pics): r, c = divmod(i, cols); O[(rows - 1 - r) * 700:(rows - r) * 700, c * 700:(c + 1) * 700] = A
    im = bpy.data.images.new('o', cols * 700, rows * 700); im.pixels.foreach_set(O.ravel()); im.filepath_raw = f'{WORK}/view.png'; im.file_format = 'PNG'; im.save()


def look(S, size):
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.light = 'STUDIO'; S.display.shading.color_type = 'OBJECT'; S.display.shading.show_cavity = True; S.render.resolution_x, S.render.resolution_y = size; w = bpy.data.worlds.new('w'); w.color = (.8, .8, .8); S.world = w; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'PNG'
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam; cd.type = 'ORTHO'; return cam


EYEPOS = (3.6, -2.6, 1.1)
def motion():
    import calf_out as out, calf_rig as R
    ms = out.load_mesh(WORK); arm = out.open_rig(WORK); o = out.skinned('Calf', ms[''], WORK, arm); o.color = (.62, .42, .30, 1); S = bpy.context.scene; W, Ht = 420, 380; cam = look(S, (W, Ht)); cam.data.ortho_scale = 1.25; rows = []
    for clip in WANT or list(R.CLIPS):
        act = bpy.data.actions[clip]; arm.animation_data.action = act; arm.animation_data.action_slot = act.slots[0]; N = int(act.frame_end); n = 8; row = []
        # the feet: per frame the lowest point of every hoof, and how far a hoof on the ground moves against the ground
        d = ms['']; X = d['X']; hoof = {k: np.nonzero((X[:, 2] < .045) & ((X[:, 1] > 0) == (k[1] == 'h')) & ((X[:, 0] > 0) == (k[0] == 'l')) & (np.abs(X[:, 0]) > .03))[0] for k in ('lf', 'rf', 'lh', 'rh')}; rec = {k: [] for k in hoof}; stride = {'walk': R.WALK, 'run': R.RUN}.get(clip, dict(stride=0))['stride']
        for f in range(N + 1):
            S.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); A = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', A); A = A.reshape(-1, 3)
            for k, ix in hoof.items(): q = A[ix]; t = ix[X[ix, 1] < np.percentile(X[ix, 1], 30)]; sole = ix[X[ix, 2] < .0030]; rec[k].append((q[:, 2].min(), A[t][:, 1].mean(), A[sole][:, 2].max(), A[sole][:, 1].mean()))
            if f == 0: first = A.copy()
            last = A.copy(); ev.to_mesh_clear()
        for k, r in rec.items():
            r = np.array(r); on = (r[:-1, 2] < .0035) & (r[1:, 2] < .0035); v = np.diff(r[:, 3]) - stride / N; print(clip, k, 'lowest %.1f mm' % (r[:, 0].min() * 1000), 'frames flat on the ground', int(on.sum()), 'largest slip per frame %.1f mm' % (np.abs(v[on]).max() * 1000 if on.any() else 0))
        print(clip, 'loop gap %.2f mm' % (np.abs(first - last).max() * 1000))
        for i in range(n):
            f = i * N / n; S.frame_set(int(f), subframe=f % 1); a, b = (Vector(EYEPOS), Vector((0, -.08, .45))); cam.location = a; cam.rotation_euler = (a - b).to_track_quat('Z', 'Y').to_euler(); S.render.filepath = f'{WORK}/f.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(S.render.filepath); A = np.empty(W * Ht * 4, 'f4'); im.pixels.foreach_get(A); row.append(A.reshape(Ht, W, 4)); bpy.data.images.remove(im)
        rows += [np.concatenate(row[:4], 1), np.concatenate(row[4:], 1)]
    O = np.concatenate(rows[::-1], 0); im = bpy.data.images.new('o', O.shape[1], O.shape[0]); im.pixels.foreach_set(O.ravel()); im.filepath_raw = f'{WORK}/motion.png'; im.file_format = 'PNG'; im.save()


if __name__ == '__main__': motion() if MOTION else main()
