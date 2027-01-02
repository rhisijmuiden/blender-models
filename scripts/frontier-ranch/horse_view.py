"""Quick clay pictures of a field or a mesh, for judging the shape while working."""
import math, sys, os
import numpy as np, bpy
from mathutils import Vector


def scene(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'BLENDER_WORKBENCH'; S.render.resolution_x, S.render.resolution_y = w, h; S.render.film_transparent = False
    d = S.display.shading; d.light = 'MATCAP'; d.studio_light = 'basic_dark.exr' if False else d.studio_light; d.show_cavity = True; d.cavity_type = 'BOTH'; d.cavity_ridge_factor = 1.0; d.cavity_valley_factor = 1.0; d.curvature_ridge_factor = .6; d.curvature_valley_factor = .8; d.color_type = 'VERTEX'; S.display.render_aa = '8'; d.show_shadows = False
    S.world = bpy.data.worlds.new('w'); S.world.color = (.75, .75, .75); S.view_settings.view_transform = 'Standard'; return S


def add(name, X, F, colour=(.62, .60, .58), smooth=True, corner=None):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(X).tolist(), [], np.asarray(F).tolist()); me.polygons.foreach_set('use_smooth', np.full(len(F), smooth)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); c = np.ones((len(F) * 3, 4), 'f4'); c[:, :3] = colour if corner is None else np.repeat(corner, 3, 0); a.data.foreach_set('color', c.ravel()); return o


def shoot(path, centre, span, yaw, pitch=8):
    """orthographic; yaw 0 = from the front, 90 = from its left side; centre in x f z"""
    S = bpy.context.scene; a, p = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p))); cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam
    cd.type = 'ORTHO'; cd.ortho_scale = span; cam.location = Vector((centre[0], -centre[1], centre[2])) + d * 6; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); S.render.filepath = path; bpy.ops.render.render(write_still=True)


def sheet(files, out, cols):
    """several pictures in one"""
    P = []
    for f in files: im = bpy.data.images.load(f); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); P.append(a.reshape(h, w, 4)); bpy.data.images.remove(im)
    rows = [np.concatenate((P[i:i + cols] + [np.ones_like(P[0])] * cols)[:cols], 1) for i in range(0, len(P), cols)]; A = np.concatenate(rows[::-1], 0); im = bpy.data.images.new('s', A.shape[1], A.shape[0]); im.pixels.foreach_set(A.ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save()
    for f in files: os.remove(f)


VIEWS = {'all': [((0, .25, .95), 2.7, 90, 4), ((0, .25, .95), 2.7, 35, 10), ((0, .1, .95), 2.2, 0, 4), ((0, .1, .95), 2.7, 150, 14)], 'head': [((0, 1.17, 1.5), .75, 90, 0), ((0, 1.17, 1.5), .75, 40, 5), ((0, 1.2, 1.5), .75, 0, 0), ((0, 1.1, 1.5), .75, 130, 15)], 'legs': [((.1, .42, .5), 1.1, 90, 0), ((.1, .42, .5), 1.1, 10, 0), ((.1, -.65, .55), 1.2, 90, 0), ((.1, -.65, .55), 1.2, 200, 5)]}
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); arg = sys.argv[sys.argv.index('--') + 1:]; out, kind, step = arg[0], arg[1], float(arg[2]); which = arg[3:] or ['all']
    import horse_shape, horse_field
    for w in which:
        kw = dict(lo=(-.0125, .80, 1.10), hi=(.25, 1.46, 1.90)) if w == 'head' else {}
        s = horse_shape.build(kind, step=step * (.5 if w == 'head' else 1), **kw); P, F = horse_field.polygons(s.D, s.lo, s.h, True); print(w, s.D.shape, len(F)); scene(820, 760); add('h', P * (1, -1, 1), F[:, ::-1]); fs = []
        for i, v in enumerate(VIEWS[w]): f = f'{out}/_{i}.png'; shoot(f, *v); fs.append(f)
        sheet(fs, f'{out}/{kind}_{w}.png', 2)
