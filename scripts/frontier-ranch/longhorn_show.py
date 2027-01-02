"""Presentation renders of the finished longhorn .glb files, with the fur as real hairs on the skin.

    blender --background --python scripts/frontier-ranch/longhorn_show.py -- WORKFOLDER OUTFOLDER [picture ...]

Pictures: three-quarter head coats walk graze above (none = all) and plain (the bare .glb without hairs).
WORKFOLDER is the folder that longhorn.py used; both paths absolute. Nothing is written in the repository.
"""
import math, os, sys
import numpy as np, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(os.path.dirname(HERE))
import longhorn as main, longhorn_paint as paint
from longhorn_shape import V
arg = sys.argv[sys.argv.index('--') + 1:]; WORK, OUT = arg[:2]; WANT = arg[2:] or ['three-quarter', 'head', 'coats', 'walk', 'graze', 'above']; QUICK = os.environ.get('LONGHORN_QUICK') == '1'
unit = paint.unit; rng = np.random.default_rng(7); no = paint.Noise()


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    S.cycles.device = 'GPU'; S.cycles.samples = 48 if QUICK else 220; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles_curves.shape = 'RIBBONS'; S.cycles.max_bounces = 6; S.cycles.transparent_max_bounces = 8
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.15; S.render.image_settings.file_format = 'PNG'; S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.resolution_percentage = 50 if QUICK else 100; return S


def light(S, side=-62, height=19):
    """low warm sun; side = degrees from the viewing side of the cow's nose"""
    a, e = math.radians(side), math.radians(height); d = Vector((math.sin(a) * math.cos(e) * -1, -math.cos(a) * math.cos(e), math.sin(e)))
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.2; l.angle = .012; l.color = (1, .80, .58); o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky'); S.world = w; t = w.node_tree; b = t.nodes['Background']; g = t.nodes.new('ShaderNodeTexGradient'); c = t.nodes.new('ShaderNodeTexCoord'); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, math.radians(90), 0); r = t.nodes.new('ShaderNodeValToRGB')
    t.links.new(c.outputs['Generated'], m.inputs[0]); t.links.new(m.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], r.inputs[0]); e_ = r.color_ramp.elements; e_[0].position = 0.; e_[0].color = (.80, .62, .44, 1); e_[1].position = .55; e_[1].color = (.20, .36, .66, 1); k = r.color_ramp.elements.new(.12); k.color = (.62, .62, .62, 1); t.links.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = .85


def curves(name, P, radius, colour, rough=.5, spec=.35):
    """P: hairs x points x 3; radius hairs x points; colour per hair (linear)"""
    n, k = P.shape[:2]; h = bpy.data.hair_curves.new(name); h.add_curves([k] * n); h.points.foreach_get('position', np.empty(n * k * 3, 'f4')); h.attributes['position'].data.foreach_set('vector', P.astype('f4').ravel())
    a = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', radius.astype('f4').ravel()); c = h.attributes.new('tint', 'FLOAT_COLOR', 'CURVE'); q = np.ones((n, 4), 'f4'); q[:, :3] = colour; c.data.foreach_set('color', q.ravel())
    m = bpy.data.materials.new(name); t = m.node_tree; b = t.nodes['Principled BSDF']; v = t.nodes.new('ShaderNodeAttribute'); v.attribute_name = 'tint'; v.attribute_type = 'GEOMETRY'; t.links.new(v.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    h.materials.append(m); o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); return o


def ground(S, view, look, near=2.6, count=420000):
    """dry earth with grass: dense where the camera looks"""
    n = 220; xs = np.linspace(-1, 1, n); g = np.sign(xs) * np.abs(xs) ** 2.2 * 60; X, Y = np.meshgrid(g, g); P = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], 1); hgt = lambda P: .035 * no.fbm(P * V(1, 1, 0), 3., 3) * np.clip((np.hypot(P[:, 0], P[:, 1]) - 1.6) / 2.5, 0, 1) + .9 * np.clip((np.hypot(P[:, 0], P[:, 1]) - 22) / 30, 0, 1) * (1 + no.fbm(P * V(1, 1, 0), 24., 2, True))
    P[:, 2] = hgt(P); I = np.arange(n * n).reshape(n, n); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); me = bpy.data.meshes.new('earth'); me.from_pydata(P.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); o = bpy.data.objects.new('earth', me); S.collection.objects.link(o)
    m = bpy.data.materials.new('earth'); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .95; c = t.nodes.new('ShaderNodeTexCoord'); prev = None
    def noise(scale, detail): q = t.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; t.links.new(c.outputs['Object'], q.inputs['Vector']); return q
    r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[0].color = (.155, .098, .055, 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (.36, .255, .145, 1); t.links.new(noise(1.7, 9).outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color']); bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .02; bu.inputs['Strength'].default_value = .7; t.links.new(noise(38, 8).outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal']); me.materials.append(m)
    N = count // (4 if QUICK else 1); d = Vector(look) - Vector(view); d.z = 0; L = d.length; d.normalize(); s = Vector((d.y, -d.x, 0)); u = rng.random(N) ** 1.9 * 34 + .6; w = (rng.random(N) * 2 - 1) * (u * .42 + .5); C = np.outer(u, np.array(d)) + np.outer(w, np.array(s)) + np.array(view) * V(1, 1, 0)
    dens = no.fbm(C, 1.1, 3) + .5 * no.fbm(C, .22, 2, True); keep = dens + rng.random(N) * 1.6 > .55; C = C[keep]; dens = dens[keep]; n = len(C); ln = (.03 + .17 * rng.random(n) ** 2.2) * np.clip(.75 + .35 * dens, .35, 1.8); az = rng.random(n) * 2 * np.pi; lean = .15 + .55 * rng.random(n); dr = np.stack([np.cos(az), np.sin(az), 0 * az], 1); C[:, 2] = hgt(C) - .004; tt = np.linspace(0, 1, 4)
    P = C[:, None] + (V(0, 0, 1) * np.sin(tt * 1.2)[None, :, None] * ln[:, None, None]) + dr[:, None] * (tt ** 2)[None, :, None] * (ln * lean)[:, None, None]; far = np.clip(u[keep] / 7, 1, 4); R = (.0011 + .0009 * rng.random(n))[:, None] * (1 - .85 * tt)[None] * far[:, None]
    k = rng.random(n)[:, None]; col = V(.50, .37, .17) * k + V(.27, .20, .09) * (1 - k); gr = (rng.random(n) < .16)[:, None]; col = np.where(gr, V(.16, .19, .07), col) * (.8 + .4 * rng.random(n))[:, None]; curves('grass', P, R, col, .6, .25)


PIX = {}
def picture(path):
    if path not in PIX:
        im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); PIX[path] = a.reshape(h, w, 4)[..., :3].copy(); bpy.data.images.remove(im)
    return PIX[path]


def cow(coat='', at=(0, 0), turn=0., clip=None, frame=0., hairs=900000, fur=True):
    """brings in one .glb, poses it and grows hairs on the posed skin"""
    before = set(bpy.data.objects); acts = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/models/frontier-ranch/longhorn-cow{coat}/longhorn-cow{coat}.glb'); new = [o for o in bpy.data.objects if o not in before]; o = next(x for x in new if x.type == 'MESH' and x.find_armature()); arm = o.find_armature(); S = bpy.context.scene
    for x in new:
        if x.type == 'MESH' and x is not o: bpy.data.objects.remove(x)
    acts = {a.name.split('.')[0]: a for a in bpy.data.actions if a not in acts}; arm.animation_data_create()
    for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
    if clip:
        arm.animation_data.action = acts[clip]; arm.animation_data.action_slot = acts[clip].slots[0]; S.frame_set(int(frame), subframe=frame % 1)
    else:
        arm.animation_data.action = None
        for b in arm.pose.bones: b.matrix_basis.identity()
    arm.location = (at[0], at[1], 0); arm.rotation_mode = 'XYZ'; arm.rotation_euler = (0, 0, math.radians(turn)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); rest = o.data; rest.calc_loop_triangles()
    nv = len(me.vertices); get = lambda m: (lambda a: (m.vertices.foreach_get('co', a), a.reshape(-1, 3).astype('f8'))[1])(np.empty(nv * 3, 'f4')); mw = np.array(o.matrix_world); X = get(me) @ mw[:3, :3].T + mw[:3, 3]; X0 = get(rest); nt = len(me.loop_triangles); T = np.empty(nt * 3, 'i4'); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); LT = np.empty(nt * 3, 'i4'); me.loop_triangles.foreach_get('loops', LT); LT = LT.reshape(-1, 3)
    uv = np.empty(len(me.loops) * 2, 'f4'); rest.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[LT]
    base = o.matrix_world.inverted() @ arm.matrix_world if False else None
    for m in {s.material for s in o.material_slots}:                                   # the vertex colour is fur length, not colour
        t_ = m.node_tree; p_ = next(x for x in t_.nodes if x.type == 'BSDF_PRINCIPLED'); i_ = next(x for x in t_.nodes if x.type == 'TEX_IMAGE' and x.image.colorspace_settings.name == 'sRGB'); t_.links.new(i_.outputs['Color'], p_.inputs['Base Color'])
    # bake the pose: the render then needs no skeleton
    bm = bpy.data.meshes.new_from_object(ev); bo = bpy.data.objects.new('cow' + coat, bm); bo.matrix_world = o.matrix_world.copy(); S.collection.objects.link(bo); o.hide_render = True
    if fur:
        M = main.load_mesh(WORK)['']; key = {tuple(np.round(M['X'][t].mean(0), 4)): int(l) for t, l in zip(M['T'], M['L'])}; L = np.array([key.get(tuple(np.round(X0[t].mean(0), 4)), -1) for t in T]); print('cow', coat, 'triangles without island', int((L < 0).sum())); C_ = M['X'][M['T']].mean(1)
        for i in np.nonzero(L < 0)[0]: L[i] = M['L'][((C_ - X0[T[i]].mean(0)) ** 2).sum(1).argmin()]
        e1, e2 = X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]; cr = np.cross(e1, e2); area = np.linalg.norm(cr, axis=1) / 2; f1, f2 = X0[T[:, 1]] - X0[T[:, 0]], X0[T[:, 2]] - X0[T[:, 0]]
        vn = np.zeros_like(X); [np.add.at(vn, T[:, i], cr) for i in range(3)]; vn = unit(vn); vn0 = np.zeros_like(X0); c0 = np.cross(f1, f2); [np.add.at(vn0, T[:, i], c0) for i in range(3)]; vn0 = unit(vn0); w = area * np.where(np.isin(L, (paint.HEAD, paint.EARF, paint.EARB)), 2.4, np.where(L == paint.TAIL, 2.5, 1.)) * ~np.isin(L, (paint.HORN, paint.EYE, paint.LASH, paint.FSOLE, paint.HSOLE))
        n = hairs // (4 if QUICK else 1); t = rng.choice(nt, n, p=w / w.sum()); r = np.sqrt(rng.random(n)); q = rng.random(n); B = np.stack([1 - r, r * (1 - q), r * q], 1)[..., None]; P = (X[T[t]] * B).sum(1); P0 = (X0[T[t]] * B).sum(1); N = unit((vn[T[t]] * B).sum(1)); N0 = unit((vn0[T[t]] * B).sum(1)); U = (uv[t] * B).sum(1); l = L[t]; fl = V(1, -1, 1)
        m = paint.zone(P0 * fl, l); length = paint.fur_length(m); D0 = paint.blocks(lambda s: paint.flow(P0[s] * fl, N0[s] * fl, l[s], no), n) * fl
        # hair direction from the rest pose to the posed skin, per triangle
        a, b = f1[t], f2[t]; aa, ab, bb = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1); da, db = (D0 * a).sum(1), (D0 * b).sum(1); dt = np.maximum(aa * bb - ab * ab, 1e-14); D = unit(e1[t] * ((bb * da - ab * db) / dt)[:, None] + e2[t] * ((aa * db - ab * da) / dt)[:, None]); D = unit(D - N * (D * N).sum(1)[:, None])
        tex = picture(f'{WORK}/colour{coat}.jpg'); h_, w_ = tex.shape[:2]; col = tex[np.clip((U[:, 1] * h_).astype(int), 0, h_ - 1), np.clip((U[:, 0] * w_).astype(int), 0, w_ - 1)]; col = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4) * (.86 + .34 * rng.random(n))[:, None]
        k = length > .03; P, N, D, col, length, P0, l = P[k], N[k], D[k], col[k], length[k], P0[k], l[k]; m = {a: (b[k] if np.ndim(b) else b) for a, b in m.items()}; n = len(P); long = np.maximum(m['switch'] * 4.2, m['poll'] * 1.0); ln = (.0035 + .0085 * length * (1 + long)) * (.65 + .6 * rng.random(n)); side = np.cross(N, D); wild = rng.normal(0, .13, n); D = unit(D + side * wild[:, None]); up = .34 + .16 * rng.random(n); tt = np.linspace(0, 1, 4); drop = m['switch'][:, None] * V(0, 0, -1)
        H = P[:, None] - N[:, None] * .0006 + (D[:, None] + drop[:, None] * .6) * (tt ** .9 * 1.)[None, :, None] * ln[:, None, None] + N[:, None] * (np.sin(tt * 2.1) * .85)[None, :, None] * (ln * up * np.where(m['switch'] > .5, .5, 1))[:, None, None]
        R = np.repeat((.00017 * (.7 + .6 * rng.random(n)))[:, None], 4, 1) * np.array([1, .95, .7, .12])[None]; curves('fur' + coat, H, R, col, .46, .30)
    return bo


def camera(S, at, look, lens=85, width=None, stop=None, focus=None):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; o.location = at; o.rotation_euler = (Vector(at) - Vector(look)).to_track_quat('Z', 'Y').to_euler(); c.lens = lens; c.clip_start = .02; c.clip_end = 300
    if stop: c.dof.use_dof = True; c.dof.aperture_fstop = stop; c.dof.focus_distance = (Vector(at) - Vector(focus or look)).length


def shoot(S, name):
    S.render.filepath = f'{OUT}/{name}.png'
    for k in ('date', 'time', 'render_time', 'frame', 'camera', 'scene', 'filename', 'memory', 'hostname'): setattr(S.render, 'use_stamp_' + k, False)
    try: bpy.ops.render.render(write_still=True)
    except RuntimeError as e: print('again after', e); bpy.ops.render.render(write_still=True)
    print('picture', name, flush=True)


for what in WANT:
    S = start(); light(S)
    if what in ('three-quarter', 'plain'):
        at, look = (4.9, -5.3, 1.55), (-.02, -.10, .90); cow('', clip='idle', frame=20, hairs=1500000, fur=what != 'plain'); ground(S, at, look); camera(S, at, look, 72, stop=8, focus=(.3, -.7, 1.1)); shoot(S, 'longhorn-' + what)
    elif what == 'head':
        at, look = (2.35, -2.25, 1.40), (.06, -.93, 1.30); cow('', clip='idle', frame=62, hairs=2600000); ground(S, at, look); camera(S, at, look, 64, stop=5.6, focus=(.11, -1.0, 1.27)); shoot(S, 'longhorn-head')
    elif what == 'above':
        at, look = (4.0, -4.2, 5.6), (0, -.05, .62); cow('', clip='walk', frame=9, hairs=1300000); ground(S, (.6 * 4, -.6 * 4.2, 0), look); camera(S, at, look, 68); shoot(S, 'longhorn-above')
    elif what == 'graze':
        at, look = (5.2, -3.9, 1.3), (0, -.10, .70); cow('', clip='graze', frame=8, hairs=1300000); ground(S, at, look); camera(S, at, look, 85, stop=8, focus=(.2, -.5, .6)); shoot(S, 'longhorn-graze')
    elif what == 'coats':
        at, look = (1.2, -13, 2.3), (.12, 0, .98)
        for i, c in enumerate(('-speckled', '-brindle', '', '-black-pied', '-dun')): cow(c, at=(-4.3 + 2.15 * i, .10 * abs(i - 2)), turn=50 + 2 * i, clip='idle', frame=(10, 47, 92, 130, 165)[i], hairs=620000)
        ground(S, at, look); camera(S, at, look, 42); shoot(S, 'longhorn-coats')
    elif what == 'walk':
        at, look = (17, -1.5, 1.7), (0, -.15, .86)
        for i in range(4): cow('', at=(0, -4.15 + 2.77 * i), clip='walk', frame=i * 10.5, hairs=620000)
        ground(S, at, look, count=520000); camera(S, at, look, 53); shoot(S, 'longhorn-walk')
