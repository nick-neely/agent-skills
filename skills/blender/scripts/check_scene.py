"""Check evaluated world geometry in an open Blender scene. See references/inspection.md."""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"Expected finite number, got {value!r}")
    return value


def vector(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Expected [x, y, z]")
    return Vector([number(v) for v in values])


def inspect_frame(scene, frame, checks):
    base = math.floor(number(frame))
    scene.frame_set(base, subframe=frame - base)
    actual = scene.frame_current + scene.frame_subframe
    if abs(actual - frame) > 0.0001:
        raise ValueError(f"Cannot evaluate frame {frame}, Blender selected {actual}")
    graph = bpy.context.evaluated_depsgraph_get()

    def obj(name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Expected a nonempty object name, got {name!r}")
        source = bpy.context.view_layer.objects[name]
        if not source.visible_get():
            raise ValueError(f"{name} is hidden in the active view layer at frame {frame}")
        return source.evaluated_get(graph)

    @lru_cache(None)
    def geometry(name):
        part = obj(name)
        mesh = part.to_mesh()
        if mesh is None:
            raise ValueError(f"{name} has no mesh")
        try:
            vertices = [part.matrix_world @ v.co for v in mesh.vertices]
            faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        finally:
            part.to_mesh_clear()
        if not faces or any(not math.isfinite(c) for v in vertices for c in v):
            raise ValueError(f"{name} needs finite geometry with faces")
        return vertices, BVHTree.FromPolygons(vertices, faces, all_triangles=True)

    def distance(a, b):
        if a == b:
            raise ValueError("Use two different objects")
        va, ta = geometry(a)
        vb, tb = geometry(b)
        if ta.overlap(tb):
            return 0.0
        return min(min(tree.find_nearest(v)[3] for v in points)
                   for tree, points in [(ta, vb), (tb, va)])

    def measure(kind, args):
        if kind in ("contact", "clearance"):
            a, b = args
            return distance(a, b)
        if kind == "landmark":
            name, local, expected = args
            return (obj(name).matrix_world @ vector(local) - vector(expected)).length
        if kind == "bounds":
            name, side, axis, expected = args
            points, _ = geometry(name)
            index = {"x": 0, "y": 1, "z": 2}[axis]
            extreme = {"min": min, "max": max}[side](p[index] for p in points)
            return abs(extreme - number(expected))
        raise ValueError(f"Unknown check {kind!r}")

    errors = 0
    for kind, *args, limit in checks:
        if number(limit) < 0 or (kind == "clearance" and limit == 0):
            raise ValueError("Use a nonnegative tolerance or positive clearance")
        value = number(measure(kind, args))
        ok = value >= limit if kind == "clearance" else value <= limit
        errors += int(not ok)
        print(json.dumps(dict(frame=frame, check=kind, args=args,
                              measured=value, limit=limit, passed=ok)))
    return errors


def main():
    path, = sys.argv[sys.argv.index("--") + 1:]
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    scene = bpy.context.scene
    checks = spec["checks"]
    frames = spec.get("frames", [scene.frame_current + scene.frame_subframe])
    if set(spec) - {"frames", "checks"} or not all(isinstance(v, list) and v for v in (checks, frames)):
        raise ValueError("Expected nonempty checks and optional nonempty frames")
    errors = sum(inspect_frame(scene, frame, checks) for frame in frames)
    if errors:
        raise RuntimeError(f"{errors} geometry checks failed")


if __name__ == "__main__":
    main()
