"""Check evaluated world geometry in an open Blender scene. See references/inspection.md."""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_tri_tri_2d, normal


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"Expected finite number, got {value!r}")
    return value


def vector(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Expected [x, y, z]")
    return Vector([number(v) for v in values])


def coplanar_overlap(first, second):
    # BVHTree.overlap skips coplanar crossings. Query a sphere enclosing each
    # triangle of the smaller mesh, then project candidates along its dominant axis.
    (va, fa, _), (vb, fb, tree) = sorted((first, second), key=lambda mesh: len(mesh[1]))
    for axis in range(3):
        if (max(p[axis] for p in va) < min(p[axis] for p in vb)
                or max(p[axis] for p in vb) < min(p[axis] for p in va)):
            return False
    for face in fa:
        a = [va[i] for i in face]
        center = sum(a, Vector()) / 3
        radius = max((p - center).length for p in a)
        n = normal(*a)
        if not n.length_squared:
            continue
        axis = max(range(3), key=lambda i: abs(n[i]))
        for _, _, index, _ in tree.find_nearest_range(center, radius * 1.000001):
            b = [vb[i] for i in fb[index]]
            if any(abs(n.dot(p - a[0])) > radius * 1e-7 for p in b):
                continue
            projected = [Vector((p[(axis + 1) % 3], p[(axis + 2) % 3])) for p in a + b]
            if intersect_tri_tri_2d(*projected):
                return True
    return False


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
        return vertices, faces, BVHTree.FromPolygons(vertices, faces, all_triangles=True)

    def distance(a, b):
        if a == b:
            raise ValueError("Use two different objects")
        left, right = geometry(a), geometry(b)
        if left[2].overlap(right[2]):
            return 0.0
        gap = min(tree.find_nearest(vertices[i])[3]
                  for (vertices, faces, _), (_, _, tree) in ((left, right), (right, left))
                  for i in {index for face in faces for index in face})
        return 0.0 if gap and coplanar_overlap(left, right) else gap

    def measure(kind, args):
        if kind in ("contact", "clearance"):
            a, b = args
            return distance(a, b)
        if kind == "landmark":
            name, local, expected = args
            return (obj(name).matrix_world @ vector(local) - vector(expected)).length
        if kind == "bounds":
            name, side, axis, expected = args
            points, _, _ = geometry(name)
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
