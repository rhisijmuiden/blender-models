"""Pictures of the lorry models and whole models with plain materials (see lorry.py)."""
import bpy, math, os
from mathutils import Vector
from meshkit import Kit


def whole(L, what):
    """A complete vehicle as one list of (name, kit)."""
    k = Kit()
    if what in ('tractor', 'artic-box', 'artic-curtain', 'artic-reefer'):
        t, d = L.tractor(); k.add(t); k.add(d)
        for s in (1, -1):
            k.add(L.unit(L.wheel('front')), (s * 1.04, .5, L.WHEELBASE), mirror=s < 0, scale=.5); k.add(L.unit(L.wheel('drive')), (s * 1.04, .5, 0), mirror=s < 0, scale=.5)
    if what.startswith('artic') or what.startswith('trailer'):
        t, d = L.curtain_trailer() if 'curtain' in what else L.box_trailer(); k.add(t); k.add(d); k.add(L.static_wheels())
        if 'curtain' not in what:
            for s in (-1, 1): k.add(L.door(s), (s * 1.33, 2.605, L.T_REAR - .04))
        if 'reefer' in what: k.add(L.reefer())
    if what == 'shunter': s, l = L.shunter(); k.add(s); k.add(l, (0, 1.05, .9))
    return k


def stage(res, samples=48):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e: print('CPU', e)
    sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
    grad = nt.nodes.new('ShaderNodeTexGradient'); ramp = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, math.radians(90), 0); nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector']); nt.links.new(grad.outputs[1], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (.25, .45, .8, 1); ramp.color_ramp.elements[1].color = (.9, .93, 1, 1); nt.links.new(ramp.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = .8
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.2; l.angle = .03; o = bpy.data.objects.new('sun', l); o.rotation_euler = (math.radians(48), 0, math.radians(38)); sc.collection.objects.link(o)


def shoot(path, at, dist, yaw, pitch, lens=50):
    """Vehicle frame: yaw 0 looks at the front, 90 at the left side."""
    sc = bpy.context.scene; at = Vector((at[0], -at[2], at[1])); y, p = math.radians(yaw), math.radians(pitch)
    pos = at + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * dist
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); c.data.lens = lens; c.location = pos; c.rotation_euler = (at - pos).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(c); sc.camera = c
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)


VIEWS = {'front': ('artic-reefer', (0, 1.9, 4), 9.5, 38, 7), 'close': ('artic-reefer', (.5, 1.5, 4.9), 4.6, 30, 8), 'side': ('artic-box', (0, 2, -3), 24, 90, 5), 'cabside': ('artic-box', (0, 1.9, 2.6), 9, 80, 8),
         'back': ('artic-box', (0, 2, -11), 9, 145, 8), 'top': ('artic-curtain', (0, 2, 0), 16, 50, 35), 'under': ('artic-box', (0, 1, -6), 7, 110, 3), 'shunter': ('shunter', (0, 1.6, 2), 9, 40, 14), 'shunter2': ('shunter', (0, 1.6, 1), 9, 150, 20)}


def preview(L, out, which):
    os.makedirs(out, exist_ok=True); made = {}; stage((1400, 900))
    bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.data.materials.new('ground'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12, .12, .125, 1); bpy.context.object.data.materials.append(g)
    for v in which or VIEWS:
        what, *cam = VIEWS[v]
        if what not in made:
            k = whole(L, what); print('WHOLE', what, k.tris()); made[what] = k.build(what, share=True)
            bpy.data.materials['paint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .02, .03, 1)
        for n, o in made.items(): o.hide_render = n != what
        shoot(os.path.join(out, v + '.png'), *cam)


def share(L, out, which):
    """Whole vehicles for the shared model library: glb + a transparent picture. Neutral paint, no signs."""
    bpy.context.scene.render.film_transparent = True; stage((1024, 640), 96)
    for what in which or ['tractor', 'artic-box', 'artic-reefer', 'artic-curtain', 'trailer-box', 'trailer-curtain', 'shunter']:
        k = whole(L, what); ob = k.build(what, share=True); del ob['noao']
        zs = [v.co.y for v in ob.data.vertices]; mid = (min(zs) + max(zs)) / 2
        for v in ob.data.vertices: v.co.y -= mid
        d = os.path.join(out, 'lorry-' + what); os.makedirs(d, exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.gltf(filepath=os.path.join(d, f'lorry-{what}.glb'), export_format='GLB', use_selection=True, export_apply=False, export_extras=False)
        ln = max(zs) - min(zs); shoot(os.path.join(d, f'lorry-{what}.png'), (0, 1.9, 0), ln * .95 + 9, 48, 12)
        print('SHARE', what, k.tris()); bpy.data.objects.remove(ob)
