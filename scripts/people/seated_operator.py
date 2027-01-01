"""Models the operator who sits in the machines and writes the .glb.

Run with Blender 5.3 or the bpy package: blender --background --python seated_operator.py [-- other.glb]
The origin lies on the floor under the hips; in the game +Z is forward, which is -Y here. The bones are posed by the game.
"""
import os
import sys

import bpy
import bmesh                          # comes with bpy, so after it
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "models", "people", "seated-operator", "seated-operator.glb")


FLOOR = .41         # from the soles to the hips; the origin lies on the floor, the sizes below count from the hips


def at(x, up, ahead):
    return Vector((x, -ahead, up + FLOOR))


# name, parent, head, tail: (left, up, ahead) in metres
BONES = [
    ("spine", None, (0, .06, -.06), (0, .28, -.09)),
    ("chest", "spine", (0, .28, -.09), (0, .50, -.10)),
    ("head", "chest", (0, .56, -.085), (0, .82, -.07)),
]
for side, s in (("L", 1), ("R", -1)):
    BONES += [
        (f"arm.{side}", "chest", (s * .185, .47, -.10), (s * .245, .235, -.04)),
        (f"fore.{side}", f"arm.{side}", (s * .245, .235, -.04), (s * .265, .29, .20)),
        (f"hand.{side}", f"fore.{side}", (s * .265, .29, .20), (s * .265, .305, .29)),
        (f"leg.{side}", None, (s * .095, .05, 0), (s * .15, .09, .44)),
        (f"shin.{side}", f"leg.{side}", (s * .15, .09, .44), (s * .15, -.33, .53)),
    ]

# skeleton of the body: points with their thickness across and in depth, then what joins what
POINTS = {
    "pelvis": ((0, .03, -.03), .165, .125), "belly": ((0, .16, -.06), .155, .125), "ribs": ((0, .31, -.09), .175, .130),
    "chest": ((0, .43, -.10), .165, .115), "collar": ((0, .505, -.10), .085, .080), "neck": ((0, .58, -.088), .055, .058), "nape": ((0, .66, -.078), .052, .056),
}
JOINS = [("pelvis", "belly"), ("belly", "ribs"), ("ribs", "chest"), ("chest", "collar"), ("collar", "neck"), ("neck", "nape")]
for side, s in (("L", 1), ("R", -1)):
    POINTS.update({
        f"shoulder{side}": ((s * .175, .46, -.10), .074, .076), f"upper{side}": ((s * .215, .35, -.07), .058, .060),
        f"elbow{side}": ((s * .245, .235, -.04), .049, .049), f"fore{side}": ((s * .256, .262, .08), .045, .045),
        f"wrist{side}": ((s * .265, .29, .20), .031, .034),
        f"hip{side}": ((s * .095, .035, .03), .096, .094), f"thigh{side}": ((s * .125, .075, .24), .083, .083),
        f"knee{side}": ((s * .15, .09, .44), .066, .066), f"calf{side}": ((s * .15, -.08, .475), .062, .066),
        f"ankle{side}": ((s * .15, -.31, .525), .046, .048),
    })
    JOINS += [("chest", f"shoulder{side}"), (f"shoulder{side}", f"upper{side}"), (f"upper{side}", f"elbow{side}"), (f"elbow{side}", f"fore{side}"), (f"fore{side}", f"wrist{side}"),
              ("pelvis", f"hip{side}"), (f"hip{side}", f"thigh{side}"), (f"thigh{side}", f"knee{side}"), (f"knee{side}", f"calf{side}"), (f"calf{side}", f"ankle{side}")]

ORANGE, NAVY, TROUSERS, SKIN = (.90, .22, .03), (.035, .05, .10), (.045, .055, .075), (.50, .25, .15)
STRIPE, GLOVE, BOOT, HELMET, DARK, HAIR = (.80, .80, .68), (.36, .22, .10), (.05, .03, .02), (.86, .86, .83), (.015, .015, .018), (.06, .035, .02)


def body():
    names = list(POINTS)
    mesh = bpy.data.meshes.new("body")
    mesh.from_pydata([at(*POINTS[n][0]) for n in names], [(names.index(a), names.index(b)) for a, b in JOINS], [])
    thing = bpy.data.objects.new("body", mesh)
    bpy.context.collection.objects.link(thing)
    skin = thing.modifiers.new("skin", "SKIN")
    skin.use_smooth_shade = True
    for i, n in enumerate(names):
        v = mesh.skin_vertices[0].data[i]
        v.radius = POINTS[n][1:]
        v.use_root = n == "pelvis"
    smooth = thing.modifiers.new("smooth", "SUBSURF")
    smooth.levels = smooth.render_levels = 1
    settle(thing)

    # clean edges where one cloth ends and the next begins
    cuts = [((0, up, 0), (0, 1, 0)) for up in (.105, .165, .210, .535)] + [((0, 0, ahead), (0, 0, 1)) for ahead in (.035, .165)]
    cuts += [((s * x, 0, 0), (1, 0, 0)) for s in (1, -1) for x in (.080, .122)] + [((s * .172, .47, 0), (s, -.28, 0)) for s in (1, -1)]
    mesh = bmesh.new()
    mesh.from_mesh(thing.data)
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])       # bent faces are not always cut all the way
    for where, normal in cuts:
        bmesh.ops.bisect_plane(mesh, geom=mesh.verts[:] + mesh.edges[:] + mesh.faces[:], dist=1e-5, plane_co=at(*where), plane_no=at(*normal) - at(0, 0, 0))
    bmesh.ops.triangulate(mesh, faces=mesh.faces[:])
    mesh.to_mesh(thing.data)
    mesh.free()

    def colour(p):
        x, up, ahead = abs(p.x), p.z - FLOOR, -p.y
        if ahead > .165 and x > .2 and up > .2:
            return GLOVE
        if up < .105 or ahead > .035 and up < .165:
            return TROUSERS
        if x - .172 > .28 * (up - .47) and (x > .172 or up > .2 and x > .165):
            return NAVY
        if up > .535:
            return SKIN
        if .165 < up < .210 or up > .165 and .080 < x < .122:
            return STRIPE
        return ORANGE
    paint(thing, colour)
    return thing


def settle(thing):
    """Turns what the modifiers make into the mesh itself."""
    made = bpy.data.meshes.new_from_object(thing.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    thing.modifiers.clear()
    thing.data = made


def paint(thing, colour):
    """One colour for every face."""
    layer = thing.data.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
    for face in thing.data.polygons:
        for i in face.loop_indices:
            layer.data[i].color = [*colour(thing.matrix_world @ face.center), 1]


def ball(name, where, size, colour, cut=None, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=rings, radius=1, location=(0, 0, 0))
    thing = bpy.context.object
    thing.name = name
    for v in thing.data.vertices:
        if cut is not None and v.co.z < cut:
            v.co.z = cut
        v.co = Vector((v.co.x * size[0], v.co.y * size[2], v.co.z * size[1])) + at(*where)
    return finish(thing, colour)


def box(name, where, size, colour, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    thing = bpy.context.object
    thing.name = name
    for v in thing.data.vertices:
        v.co = Vector((v.co.x * size[0], v.co.y * size[2], v.co.z * size[1])) + at(*where)
    b = thing.modifiers.new("bevel", "BEVEL")
    b.width = bevel
    b.segments = 2
    settle(thing)
    return finish(thing, colour)


def finish(thing, colour):
    for p in thing.data.polygons:
        p.use_smooth = True
    paint(thing, colour if callable(colour) else lambda p: colour)
    return thing


def head():
    def face(p):
        up = p.z - FLOOR
        if up > .74 and -p.y < -.01 or -p.y < -.115 and up > .66:
            return HAIR
        return SKIN
    out = [
        ball("skull", (0, .705, -.075), (.078, .112, .096), face),
        ball("jaw", (0, .655, -.045), (.058, .058, .070), SKIN),
        ball("nose", (0, .700, .022), (.014, .020, .018), SKIN, rings=8),
        box("glasses", (0, .728, .002), (.140, .034, .050), DARK, .014),
        ball("shell", (0, .745, -.078), (.108, .098, .128), HELMET, cut=-.02),
        ball("brim", (0, .748, -.040), (.110, .010, .140), HELMET, rings=8),
        box("ridge", (0, .840, -.085), (.030, .016, .150), HELMET, .007),
    ]
    for s in (1, -1):
        out.append(ball("ear", (s * .079, .700, -.085), (.014, .026, .020), SKIN, rings=8))
        out.append(ball("muff", (s * .094, .708, -.085), (.022, .042, .034), DARK, rings=8))
    return out


def fists():
    out = {}
    for side, s in (("L", 1), ("R", -1)):
        out[f"hand.{side}"] = [
            ball("palm", (s * .265, .298, .245), (.036, .042, .050), GLOVE, rings=8),
            ball("fingers", (s * .262, .285, .280), (.034, .036, .030), GLOVE, rings=8),
            ball("thumb", (s * .240, .322, .262), (.015, .017, .036), GLOVE, rings=8),
        ]
        out[f"shin.{side}"] = [
            box("sole", (s * .155, -.395, .585), (.100, .030, .290), DARK, .012),
            ball("boot", (s * .155, -.360, .590), (.052, .050, .140), BOOT, cut=-.5, rings=8),
            ball("shaft", (s * .150, -.320, .530), (.058, .075, .064), BOOT, rings=8),
        ]
    return out


def bind(thing, bone):
    thing.vertex_groups.new(name=bone).add(range(len(thing.data.vertices)), 1, "REPLACE")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = bpy.data.objects.new("rig", bpy.data.armatures.new("rig"))
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    for name, parent, a, b in BONES:
        bone = rig.data.edit_bones.new(name)
        bone.head, bone.tail = at(*a), at(*b)
        if parent:
            bone.parent = rig.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode="OBJECT")

    flesh = body()
    bpy.ops.object.select_all(action="DESELECT")
    flesh.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    bare = sum(1 for v in flesh.data.vertices if not v.groups)
    if bare:
        sys.exit(f"{bare} points of the body hang on no bone")

    loose = []
    for thing in head():
        bind(thing, "head")
        loose.append(thing)
    for bone, things in fists().items():
        for thing in things:
            bind(thing, bone)
            loose.append(thing)
    bpy.ops.object.select_all(action="DESELECT")
    for thing in loose:
        thing.select_set(True)
    flesh.select_set(True)
    bpy.context.view_layer.objects.active = flesh
    bpy.ops.object.join()
    flesh.name = flesh.data.name = "operator"
    skin = bpy.data.materials.new("operator")
    skin.use_nodes = True
    shade = skin.node_tree.nodes["Principled BSDF"]
    shade.inputs["Roughness"].default_value = .85
    paint_node = skin.node_tree.nodes.new("ShaderNodeVertexColor")
    paint_node.layer_name = "Color"
    skin.node_tree.links.new(paint_node.outputs["Color"], shade.inputs["Base Color"])
    flesh.data.materials.clear()
    flesh.data.materials.append(skin)
    print("triangles", sum(len(p.vertices) - 2 for p in flesh.data.polygons))
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False, export_yup=True)


main()
