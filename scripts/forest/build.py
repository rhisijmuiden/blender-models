"""Builds the models of the forest collection with their pictures.
pip install bpy==5.3.1 numpy pillow ; python build.py [model ...]      without names: all of them
TEXTURES=<folder> keeps the sheets of foliage.py, which take a few minutes, for the next time."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [HERE, os.path.join(HERE, "..", "shared")]

import bpy
import numpy as np
from PIL import Image

import glb
import nature
import preview

MODELS = {
    "spruce-full": ("spruce_0", "Spruce, full", "Spruce of 14 m with branches almost to the ground.", ["tree"]),
    "spruce-slender": ("spruce_1", "Spruce, slender", "Narrow spruce of 15 m with open places between its branches.", ["tree"]),
    "spruce-wide": ("spruce_2", "Spruce, wide", "Broad spruce of 14 m.", ["tree"]),
    "spruce-young": ("sapling", "Spruce, young", "Young spruce, a little taller than a person.", ["tree"]),
    "birch": ("birch_0", "Birch", "Birch of 12 m with a white stem and thin, rising limbs.", ["tree"]),
    "birch-tall": ("birch_1", "Birch, tall", "Leaning birch of 14 m.", ["tree"]),
    "birch-low": ("birch_far", "Birch, low detail", "Birch of a few dozen triangles, for trees further away.", ["tree", "low-poly"]),
    "scots-pine": ("pine_0", "Scots pine", "Pine of 15 m with a bare stem and a loose crown of needle tufts.", ["tree"]),
    "scots-pine-tall": ("pine_1", "Scots pine, tall", "Pine of 16 m with a high, open crown.", ["tree"]),
    "scots-pine-low": ("pine_far", "Scots pine, low detail", "Pine of a few dozen triangles, for trees further away.", ["tree", "low-poly"]),
    "dead-tree": ("dead_0", "Dead tree", "Grey stem without bark, with broken branches.", ["tree", "dead"]),
    "leafy-bush": ("bush", "Leafy bush", "Bush of about a metre with separate twigs.", ["plant"]),
    "fern": ("fern", "Fern", "Ten fronds in a funnel.", ["plant"]),
    "bilberries": ("berries", "Bilberries", "Low carpet of bilberry with ripe berries.", ["plant", "fruit"]),
    "reeds": ("reeds", "Reeds", "Clump of reeds and bulrushes for the water's edge.", ["plant", "water"]),
    "mushrooms": ("mushrooms", "Mushrooms", "Four brown mushrooms of different ages.", ["fungus"]),
    "broken-stump": ("stump", "Broken stump", "Old stump with roots, splintered on one side.", ["wood", "dead"]),
    "mossy-log": ("log", "Old log with bracket fungus", "Stem that blew over long ago, sunk into the ground.", ["wood", "dead"]),
    "boulder-round": ("boulder_0", "Boulder, round", "Worn boulder of two metres.", ["rock"]),
    "boulder-broken": ("boulder_1", "Boulder, broken", "Boulder of two metres with flat breaks.", ["rock"]),
    "boulder-flat": ("boulder_2", "Boulder, flat", "Low boulder of two metres.", ["rock"]),
}


def plain_colours(o):
    """The games read all kinds of things from the colour of a point. For everybody else it is only light and shade."""
    me = o.data
    c = np.zeros(len(me.vertices) * 4, "f")
    me.color_attributes["Colour"].data.foreach_get("color", c)
    c = c.reshape(-1, 4)
    names = [m.name for m in me.materials]
    if "wood" in names:                    # a sawn end is a material of its own
        me.materials.append(bpy.data.materials.get("cut") or bpy.data.materials.new("cut"))
        for p in me.polygons:
            if names[p.material_index] == "wood" and min(c[v][0] for v in p.vertices) > .5:
                p.material_index = len(names)
    out = np.ones_like(c)
    for p in me.polygons:
        what = me.materials[p.material_index].name
        for v in p.vertices:
            r, g, b, _ = c[v]
            light = .35 + .65 * r if what in ("needles", "leaves") else g
            out[v, :3] = (r, g, b) if what == "plant" else light
    me.color_attributes["Colour"].data.foreach_set("color", out.ravel())


def dress(g, t):
    sheet = lambda n, mode: np.asarray(Image.open(os.path.join(t, n)).convert(mode).resize((1024, 1024), Image.LANCZOS))
    bark = np.asarray(Image.open(os.path.join(t, "bark.png")))
    slope = bark.astype("f") / 255 * 2 - 1
    slope[..., 2] = 1
    slope /= np.linalg.norm(slope, axis=-1, keepdims=True)
    slope = ((slope * .5 + .5) * 255 + .5).astype("u1")
    high = bark[..., 2:3].astype("f") / 255

    def stem(key, low, top):
        c = glb.srgb(np.array(low) + (np.array(top) - np.array(low)) * high)
        return glb.pbr(g, g.image(key, (np.clip(c, 0, 1) * 255 + .5).astype("u1")), n=g.image("bark_normal", slope, "JPEG", 94), rough=.95)
    for i, m in enumerate(g.j["materials"]):
        what = m["name"]
        if what in ("needles", "leaves"):
            n = "conifer" if what == "needles" else "leaves"
            x = glb.pbr(g, g.image(n, sheet(n + ".png", "RGBA"), "PNG"), n=g.image(n + "_normal", sheet(n + "_n.png", "RGB"), "JPEG", 92), f=(1, 1, 1), rough=.75, alphaMode="MASK", alphaCutoff=.4, doubleSided=True)
        elif what in ("bark", "wood"):
            x = stem("bark", (.030, .021, .015), (.235, .170, .125))
        elif what == "birch":
            x = stem("birch", (.10, .09, .08), (.72, .70, .65))
        elif what == "deadwood":
            x = stem("deadwood", (.14, .125, .11), (.40, .38, .35))
        elif what == "cut":
            x = glb.pbr(g, f=(.27, .19, .11), rough=.9)
        elif what == "rock":
            x = glb.pbr(g, f=(.24, .225, .20), rough=.92)
        else:
            x = glb.pbr(g, rough=.7, doubleSided=True)
        x["name"] = what.capitalize()
        g.j["materials"][i] = x


def build(key, t):
    made, name, text, tags = MODELS[key]
    nature.build()
    keep = bpy.data.objects[made]
    for o in [o for o in bpy.data.objects if o != keep]:
        bpy.data.objects.remove(o)
    plain_colours(keep)
    if made.startswith("boulder"):         # in the game it turns around its middle, here it stands on the floor
        keep.data.transform(nature.Matrix.Translation((0, 0, -min(v.co.z for v in keep.data.vertices))))
    keep.name = keep.data.name = "".join(w.capitalize() for w in key.split("-"))
    out = os.path.join(ROOT, "models", "forest", key)
    os.makedirs(out, exist_ok=True)
    raw = os.path.join(t, "raw.glb")
    bpy.ops.export_scene.gltf(filepath=raw, export_format="GLB", export_yup=True, export_image_format="NONE", export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True, export_animations=False)
    g = glb.Glb(raw)
    dress(g, t)
    g.save(os.path.join(out, key + ".glb"))
    with open(os.path.join(out, "model.json"), "w") as f:
        json.dump(dict(name=name, description=text, tags=["forest"] + tags, project="Goldfield Architect", script="scripts/forest/build.py"), f, indent=2)
        f.write("\n")
    preview.render(os.path.join(out, key + ".glb"), os.path.join(out, key + ".png"), yaw=-35)
    print("BUILT", key, flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        t = os.environ.get("TEXTURES", t)
        if not os.path.exists(os.path.join(t, "leaves_n.png")):
            subprocess.run([sys.executable, os.path.join(HERE, "foliage.py"), t], check=True)
        nature.bark(os.path.join(t, "bark.png"))
        for k in sys.argv[1:] or MODELS:
            build(k, t)
