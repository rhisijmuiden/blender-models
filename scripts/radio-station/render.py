"""Pictures of the model in the scene: the 256 x 256 icon and larger views to check the work."""
import bpy, math, os
import numpy as np
from mathutils import Vector


def _gpu(sc, samples):
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            p.compute_device_type = kind; p.get_devices()
            if any(d.type == kind for d in p.devices):
                for d in p.devices:
                    d.use = d.type == kind
                sc.cycles.device = 'GPU'; return
        except Exception:
            pass


def _light(name, loc, aim, energy, size, colour):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = colour
    o = bpy.data.objects.new(name, d); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)


def bounds(objs):
    P = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])


def _points(objs):
    P = []
    for o in objs:
        if o.type == 'MESH':
            a = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a)
            P.append(a.reshape(-1, 3)[:: max(1, len(a) // 9000)] + np.array(o.location))
    return np.concatenate(P)


def stage(objs, floor):
    sc = bpy.context.scene; bpy.context.view_layer.update(); lo, hi = bounds(objs); mid = (lo + hi) / 2; r = max((hi - lo).length / 2, .05)
    w = bpy.data.worlds.new('w'); sc.world = w
    if not w.node_tree:
        w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.62, .68, .80, 1); bg.inputs[1].default_value = .42
    k = r * r
    _light('key', mid + Vector((-1.9, -2.3, 2.9)) * r, mid, 165 * k, 1.5 * r, (1, .87, .70))
    _light('fill', mid + Vector((3.0, -1.5, 1.1)) * r, mid, 55 * k, 2.6 * r, (.66, .80, 1))
    _light('rim', mid + Vector((1.3, 2.9, 2.5)) * r, mid, 140 * k, 1.2 * r, (.80, .90, 1))
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60 * r, location=(mid.x, mid.y, lo.z - .0005)); m = bpy.data.materials.new('floor')
        if not m.node_tree:
            m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.16, .18, .22, 1); b.inputs['Roughness'].default_value = .7
        bpy.context.object.data.materials.append(m)
    c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); sc.collection.objects.link(cam); sc.camera = cam
    return mid, r


def shoot(path, pts, yaw, pitch, w, h, lens=60, samples=40, transparent=False, aim=None, span=None, fill=.94):
    """Camera at yaw (0 = front, positive = to the right) and pitch degrees; frames all points, or 'span' metres around 'aim'."""
    sc = bpy.context.scene; cam = sc.camera; cam.data.lens = lens; cam.data.sensor_width = 36; cam.data.clip_start = .005
    a, b = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    q = (-d).to_track_quat('-Z', 'Y'); R = np.array(q.to_matrix()); t = 36 / lens / 2; tx, ty = (t, t * h / w) if w >= h else (t * w / h, t)
    if aim is None:
        L = pts @ R; x, y, z = L.T; best = None; cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
        for _ in range(6):
            dist = (z + np.maximum(np.abs(x - cx) / tx, np.abs(y - cy) / ty) / fill).max(); s = dist - z
            u, v = (x - cx) / s, (y - cy) / s; cx += (u.max() + u.min()) / 2 * (dist - z.mean()); cy += (v.max() + v.min()) / 2 * (dist - z.mean())
        loc = R @ np.array((cx, cy, dist))
    else:
        loc = np.array(aim) + np.array(d) * (span / 2 / min(tx, ty))
    cam.location = loc; cam.rotation_euler = q.to_euler()
    _gpu(sc, samples); sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100; sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.view_settings.view_transform = 'Standard'
    sc.render.use_persistent_data = True; sc.render.filepath = path; bpy.ops.render.render(write_still=True)


def icon(path, objs, view):
    stage(objs, False); yaw, pitch = view
    shoot(path, _points(objs), yaw, pitch, 256, 256, 70, 48, True)


def shots(folder, key, objs, view, close=None):
    """a = 3/4 view, b = from above like in the game, c = close-up or the back."""
    stage(objs, True); p = _points(objs); f = lambda q: os.path.join(folder, key + '_' + q + '.png')
    shoot(f('a'), p, view[0], view[1], 800, 640); shoot(f('b'), p, 35, 52, 800, 640)
    if close:
        x, y, z, span, yaw, pitch = close; shoot(f('c'), p, yaw, pitch, 800, 640, aim=(x, y, z), span=span)
    else:
        shoot(f('c'), p, 180 - view[0] * .8, 25, 800, 640)


def sheet(path, files, cols):
    """Puts pictures of the same size side by side."""
    A = []
    for q in files:
        im = bpy.data.images.load(q); a = np.zeros(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); A.append(a.reshape(im.size[1], im.size[0], 4)[::-1]); bpy.data.images.remove(im)
    h, w = A[0].shape[:2]; rows = -(-len(A) // cols); S = np.ones((rows * h, cols * w, 4), np.float32) * .1
    for i, a in enumerate(A):
        S[i // cols * h:(i // cols + 1) * h, i % cols * w:(i % cols + 1) * w] = a
    im = bpy.data.images.new('s', cols * w, rows * h); im.pixels.foreach_set(S[::-1].ravel()); im.filepath_raw = path
    im.file_format = 'JPEG'; im.save(quality=88)
