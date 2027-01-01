"""Checks every model and writes CATALOG.md. Needs only Python 3.9+: python tools/check.py"""
import json, re, struct, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
LIMIT = 20 * 1024 * 1024


def read_glb(path):
    data = path.read_bytes()
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError("is not a .glb file")
    length, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON":
        raise ValueError("has no glTF description")
    return json.loads(data[20:20 + length])


def matrix(node):
    """Column-major 4x4 as rows of a 3x4 matrix."""
    if "matrix" in node:
        m = node["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(3)]
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    s, t = node.get("scale", (1, 1, 1)), node.get("translation", (0, 0, 0))
    rot = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
           [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
           [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[rot[r][c] * s[c] for c in range(3)] + [t[r]] for r in range(3)]


def times(a, b):
    return [[sum(a[r][k] * b[k][c] for k in range(3)) + (a[r][3] if c == 3 else 0) for c in range(4)] for r in range(3)]


def measure(g):
    """Size in metres (width, height, depth) and triangles of the whole scene."""
    low, high, triangles = [1e9] * 3, [-1e9] * 3, 0
    nodes, acc = g.get("nodes", []), g.get("accessors", [])
    todo = [(n, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]) for s in g.get("scenes", []) for n in s.get("nodes", [])]
    while todo:
        index, parent = todo.pop()
        node = nodes[index]
        m = times(parent, matrix(node))
        todo += [(c, m) for c in node.get("children", [])]
        if "mesh" not in node:
            continue
        for p in g["meshes"][node["mesh"]]["primitives"]:
            a = acc[p["attributes"]["POSITION"]]
            if p.get("mode", 4) == 4:
                triangles += (acc[p["indices"]]["count"] if "indices" in p else a["count"]) // 3
            for corner in range(8):
                v = [a["max" if corner >> i & 1 else "min"][i] for i in range(3)]
                for r in range(3):
                    q = sum(m[r][k] * v[k] for k in range(3)) + m[r][3]
                    low[r], high[r] = min(low[r], q), max(high[r], q)
    if triangles == 0:
        raise ValueError("has no triangles")
    return [high[i] - low[i] for i in range(3)], triangles


def main():
    errors, groups = [], {}
    for folder in sorted(p for p in (ROOT / "models").glob("*/*") if p.is_dir()):
        where, key = folder.relative_to(ROOT).as_posix(), folder.name
        fail = lambda text: errors.append(f"{where}: {text}")
        if not NAME.fullmatch(key) or not NAME.fullmatch(folder.parent.name):
            fail("use lower case letters, digits and hyphens")
        glb, png, info = folder / f"{key}.glb", folder / f"{key}.png", folder / "model.json"
        missing = [f.name for f in (glb, png, info) if not f.exists()]
        if missing:
            fail("missing " + ", ".join(missing))
            continue
        try:
            about = json.loads(info.read_text(encoding="utf-8"))
            for field in ("name", "description", "tags", "project", "script"):
                if not about.get(field):
                    fail(f"model.json needs {field}")
            if about.get("script") and not (ROOT / about["script"]).is_file():
                fail(f"script {about['script']} does not exist")
            if glb.stat().st_size > LIMIT:
                fail("larger than 20 MB")
            g = read_glb(glb)
            if g.get("cameras") or "KHR_lights_punctual" in g.get("extensionsUsed", []):
                fail("contains a camera or light")
            if any("uri" in x and not x["uri"].startswith("data:") for x in g.get("images", []) + g.get("buffers", [])):
                fail("textures must be inside the .glb")
            size, triangles = measure(g)
            groups.setdefault(folder.parent.name, []).append((key, about, size, triangles, glb.stat().st_size))
        except (ValueError, KeyError, IndexError) as e:
            fail(str(e))
    count = sum(map(len, groups.values()))
    lines = ["# Catalogue", "", f"{count} models. Written by `tools/check.py`, do not edit by hand. Size is width x height x depth in metres.", ""]
    for group, models in groups.items():
        lines += [f"## {group}", "", "| | Model | Size | Triangles | File | Made for |", "|---|---|---|---|---|---|"]
        for key, a, s, t, b in models:
            path = f"models/{group}/{key}"
            lines.append(f"| <img src=\"{path}/{key}.png\" width=\"96\" alt=\"\"> | [**{a.get('name', key)}**]({path})<br>{a.get('description', '')} | {s[0]:.2f} x {s[1]:.2f} x {s[2]:.2f} | {t:,} | {b / 1e6:.1f} MB | {a.get('project', '')} |")
        lines.append("")
    (ROOT / "CATALOG.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    for e in errors:
        print("ERROR", e)
    print(f"{count} models, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
