"""Check evaluated world geometry in an open Blender scene. See references/inspection.md."""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_tri_tri_2d


def number(value):
    if type(value) not in (float, int) or not math.isfinite(value):
        raise ValueError(f"Expected finite number, got {value!r}")
    return value


def vector(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Expected [x, y, z]")
    return Vector([number(v) for v in values])


def local_pair(first, second):
    # BVHs and projected points use float32. Recenter both meshes together
    # before conversion so a distant scene origin cannot erase small details.
    # The midpoint of the overlap (or gap) on each axis is independent of
    # face order. A remote island on one mesh cannot pull it past the other.
    bounds = []
    for vertices, faces in (first, second):
        points = [vertices[i] for i in {index for face in faces for index in face}]
        bounds.append([(min(p[i] for p in points), max(p[i] for p in points)) for i in range(3)])
    origin = tuple((max(lo1, lo2) + min(hi1, hi2)) / 2
                   for (lo1, hi1), (lo2, hi2) in zip(*bounds))
    for vertices, faces in (first, second):
        points = [tuple(x - y for x, y in zip(v, origin)) for v in vertices]
        yield points, faces, BVHTree.FromPolygons(points, faces, all_triangles=True)


def plane(points):
    center = tuple(sum(coords) / 3 for coords in zip(*points))
    radius = max(math.dist(p, center) for p in points)
    ux, uy, uz = (x - y for x, y in zip(points[1], points[0]))
    vx, vy, vz = (x - y for x, y in zip(points[2], points[0]))
    n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    length = math.hypot(*n)
    return center, radius, tuple(c / length for c in n) if length else None


def on_plane(points, origin, normal, tolerance):
    offsets = (math.fsum(normal[i] * (p[i] - origin[i]) for i in range(3)) for p in points)
    return all(abs(offset) <= tolerance for offset in offsets)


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
        center, radius, n = plane(a)
        if n is None:
            continue
        for _, _, index, _ in tree.find_nearest_range(center, radius * 1.000001):
            b = [vb[i] for i in fb[index]]
            _, other_radius, m = plane(b)
            tolerance = min(radius, other_radius) * 1e-7
            if m is None or not on_plane(b, a[0], n, tolerance) or not on_plane(a, b[0], m, tolerance):
                continue
            axis = max(range(3), key=lambda i: abs(n[i]) + abs(m[i]))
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
            # Blender's matrix-vector product rounds each world point to float32,
            # which can move vertices off a shared plane before the overlap test.
            rows = tuple(tuple(row) for row in part.matrix_world)[:3]
            vertices = [tuple(a*x + b*y + c*z + d for a, b, c, d in rows)
                        for x, y, z in (v.co for v in mesh.vertices)]
            faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        finally:
            part.to_mesh_clear()
        if not faces or any(not math.isfinite(c) for v in vertices for c in v):
            raise ValueError(f"{name} needs finite geometry with faces")
        return vertices, faces

    def distance(a, b):
        if a == b:
            raise ValueError("Use two different objects")
        left, right = local_pair(geometry(a), geometry(b))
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
