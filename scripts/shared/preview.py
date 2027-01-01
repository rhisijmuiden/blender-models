"""Preview picture of a .glb: python render.py model.glb picture.png [size] [yaw] [pitch]"""
import sys, math, bpy
from mathutils import Vector


def render(glb, png, size=512, yaw=35, pitch=18, samples=48, threads=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    bpy.ops.import_scene.gltf(filepath=glb)
    S = bpy.context.scene
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in S.objects if o.type == 'MESH' and not any(c.name == 'glTF_not_exported' for c in o.users_collection) for v in o.data.vertices]
    a = math.radians(yaw); p = math.radians(pitch)
    d = Vector((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))      # the front is -Y
    q = d.to_track_quat('Z', 'Y'); right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    R = [(v.dot(right), v.dot(up), v.dot(d)) for v in pts[::max(1, len(pts) // 60000)]]
    lo = [min(r[i] for r in R) for i in range(3)]; hi = [max(r[i] for r in R) for i in range(3)]
    span = max(hi[0] - lo[0], hi[1] - lo[1]); mid = [(l + h) / 2 for l, h in zip(lo, hi)]
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); S.collection.objects.link(cam); S.camera = cam
    cd.type = 'ORTHO'; cd.ortho_scale = span * 1.06; depth = hi[2] - lo[2]; cd.clip_end = 20 * (span + depth); cd.clip_start = span * .001
    cam.location = right * mid[0] + up * mid[1] + d * (hi[2] + span); cam.rotation_euler = q.to_euler()
    for turn, lift, power, angle in ((-40, 50, 3.6, .25), (70, 25, 1.5, .6), (170, 35, 2.5, .3)):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = power; l.angle = angle; o = bpy.data.objects.new('s', l); S.collection.objects.link(o)
        t, e = a + math.radians(turn), math.radians(lift); o.rotation_euler = Vector((math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.75, .85, 1, 1); b.inputs[1].default_value = .55
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 32; S.render.film_transparent = True
    if threads: S.render.threads_mode = 'FIXED'; S.render.threads = threads
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .6
    S.render.resolution_x = S.render.resolution_y = size; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = png
    for k in ('date', 'time', 'render_time', 'frame', 'camera', 'scene', 'filename', 'memory', 'hostname'): setattr(S.render, 'use_stamp_' + k, False)      # nothing about this computer in the picture
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    render(sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]))
