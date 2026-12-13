import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";

const scripts = fileURLToPath(new URL("../skills/blender/scripts/", import.meta.url));

test("Blender replays live edits, finds a subframe collision and stops on errors", (t) => {
  const cwd = mkdtempSync(join(tmpdir(), "blender test "));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  const write = (name, text) => writeFileSync(join(cwd, name), text);
  function run(args, input = "") {
    const proc = spawnSync("blender", [
      "--background", "--factory-startup", "--disable-autoexec",
      "--python-exit-code", "1", ...args,
    ], { cwd, input, encoding: "utf8", timeout: 60_000 });
    if (proc.error) throw proc.error;
    return proc;
  }

  if (spawnSync("blender", ["--version"]).error?.code === "ENOENT") {
    return t.skip("Blender CLI unavailable");
  }
  const live = ["--python", join(scripts, "live.py")];
  write("make.py", `import bpy
part = bpy.data.objects["Cube"]
part.name = "Base"
part.location.z = 1
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 3))
bpy.context.object.name = "Top"
`);
  write("add motion.py", `import bpy
from pathlib import Path
assert "part" not in globals()
bpy.ops.mesh.primitive_cube_add(location=(-4, 0, 1))
part = bpy.context.object
part.name = "Carriage"
part.keyframe_insert(data_path="location", frame=1)
part.location.x = 4
part.keyframe_insert(data_path="location", frame=2)
def triangle(name, points, faces=((0, 1, 2),)):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj

triangle("Up", [(-2, -1, 0), (2, -1, 0), (0, 2, 0)])
triangle("Down", [(-2, 1, 0), (2, 1, 0), (0, -2, 0)])
triangle("Loose", [(-2, -1, 2), (2, -1, 2), (0, 2, 2), (0, 0, 0)])
def tilted(x, y):
    return (-9*x - y, 7*x - 4*y, 10*x + 9*y)

triangle("TiltA", [tilted(0, 0), tilted(10, 0), tilted(0, 10)])
triangle("TiltB", [tilted(-20, 2), tilted(20, 2), tilted(20, 6)])
for obj in [
    triangle("A", [(0, 0, 0), (10, 0, 0), (0, 10, 0)]),
    triangle("B", [(-20, 2, 0), (20, 2, 0), (20, 6, 0)]),
    triangle("C", [(0, 0, 0), (10, 0, 0), (0, 10, 0)]),
    triangle("BB", [(-20, 2, 2e-6), (20, 2, 2e-6), (20, 6, 2e-6)]),
    triangle("Offset", [(-20, 2, 3), (20, 2, 3), (20, 6, 3)]),
]:
    obj.rotation_euler = (0.3, 0.5, 0.7)
    obj.location = (10, 20, 30)
for name in ("A", "B"):
    obj = bpy.data.objects[name].copy()
    obj.name = "Far" + name
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler = (0.25, 0.75, 0.9)
    obj.location = (200000, 200000, 20000)
    obj.scale = (1/1024,) * 3
probe = bpy.data.objects["FarA"].copy()
probe.name = "Probe"
probe.location = (0, 0, 0)
bpy.context.collection.objects.link(probe)
remote = [(0, 1e9, 0), (4096, 1e9, 0), (0, 1e9 + 4096, 0)]
for order, faces in [("First", [(3, 4, 5), (0, 1, 2)]), ("Last", [(0, 1, 2), (3, 4, 5)])]:
    for label, z in [("Cross", 0), ("Gap", 10.24)]:
        obj = triangle(label + order, [(-20, 2, z), (20, 2, z), (20, 6, z)] + remote, faces)
        obj.rotation_euler = probe.rotation_euler
        obj.scale = probe.scale
bpy.ops.wm.save_as_mainfile(filepath=str(Path("case.blend").resolve()))
`);
  const built = run(live, "make.py\nadd motion.py\n:quit\n");
  assert.equal(built.status, 0, built.stdout + built.stderr);

  function inspect(frames) {
    write("spec.json", JSON.stringify({ frames, checks: [
      ["bounds", "Base", "min", "z", 0, 0.001],
      ["contact", "Base", "Top", 0.001],
      ["landmark", "Top", [0, 0, -1], [0, 0, 2], 0.001],
      ["clearance", "Base", "Carriage", 0.1],
    ] }));
    return run(["case.blend", "--python", join(scripts, "check_scene.py"), "--", "spec.json"]);
  }
  write("exit.py", "raise SystemExit(0)");
  const early = run(live, "exit.py\nmake.py\n");
  assert.equal(early.status, 1);
  assert.match(early.stdout + early.stderr, /Edit exited before completion: .*exit.py/);
  assert.doesNotMatch(early.stdout, /APPLIED .*make/);

  write("surface.json", JSON.stringify({ checks: [
    ["clearance", "Up", "Down", 0.5],
    ["contact", "Up", "Loose", 0.001],
    ["clearance", "TiltA", "TiltB", 1],
    ["clearance", "TiltB", "TiltA", 1],
    ["clearance", "A", "B", 1],
    ["clearance", "B", "A", 1],
    ["clearance", "A", "Offset", 1],
    ["clearance", "Offset", "A", 1],
    ["clearance", "FarA", "FarB", 0.0001],
    ["clearance", "FarB", "FarA", 0.0001],
    ...["A", "C"].flatMap(name => [
      ["clearance", name, "BB", 1e-6],
      ["clearance", "BB", name, 1e-6],
    ]),
  ] }));
  const surface = run(["case.blend", "--python", join(scripts, "check_scene.py"), "--",
    "surface.json"]);
  assert.equal(surface.status, 1);
  const gaps = surface.stdout.split("\n").filter(line => line.startsWith("{")).map(line => JSON.parse(line));
  assert.deepEqual(gaps.slice(0, 6).map(row => [row.measured, row.passed]),
    [[0, false], [2, false], [0, false], [0, false], [0, false], [0, false]]);
  assert.deepEqual(gaps.slice(6).map(row => row.passed),
    [true, true, false, false, true, true, true, true]);
  assert.equal(new Set(gaps.slice(10).map(row => row.measured)).size, 1);

  write("order.json", JSON.stringify({ checks: ["First", "Last"].flatMap(order => [
    ["clearance", "Probe", "Cross" + order, 0.0001],
    ["clearance", "Cross" + order, "Probe", 0.0001],
    ["clearance", "Probe", "Gap" + order, 0.009],
    ["clearance", "Gap" + order, "Probe", 0.009],
  ]) }));
  const ordered = run(["case.blend", "--python", join(scripts, "check_scene.py"), "--", "order.json"]);
  const results = ordered.stdout.split("\n").filter(line => line.startsWith("{")).map(line => JSON.parse(line));
  assert.deepEqual(results.map(row => row.passed), [false, false, true, true, false, false, true, true]);
  assert.equal(ordered.status, 1);

  const clamped = inspect([2000000]);
  assert.equal(clamped.status, 1);
  assert.match(clamped.stdout + clamped.stderr, /Cannot evaluate frame/);
  const clear = inspect([1, 2]);
  assert.equal(clear.status, 0, clear.stdout + clear.stderr);
  const blocked = inspect([1, 1.5, 2]);
  assert.equal(blocked.status, 1);
  const rows = blocked.stdout.split("\n").filter(line => line.startsWith("{")).map(line => JSON.parse(line));
  assert.equal(rows.length, 12);
  assert.deepEqual(rows.filter(row => !row.passed).map(row => [row.frame, row.check]), [[1.5, "clearance"]]);

  write("spec.json", JSON.stringify({ checks: [["landmark", 0, [0, 0, 0], [0, 0, 0], 100]] }));
  const malformed = run(["case.blend", "--python", join(scripts, "check_scene.py"), "--", "spec.json"]);
  assert.equal(malformed.status, 1);
  assert.match(malformed.stdout + malformed.stderr, /nonempty object name/);

  write("spec.json", JSON.stringify({
    frames: [1, 2], checks: [["bounds", "Carriage", "min", "x", -5, 0.001]],
  }));
  const hidden = run(["case.blend", "--python-expr",
    "import bpy; bpy.context.scene.frame_set(1); bpy.data.objects['Carriage'].hide_viewport = True",
    "--python", join(scripts, "check_scene.py"), "--", "spec.json"]);
  assert.equal(hidden.status, 1);
  assert.match(hidden.stdout + hidden.stderr, /Carriage.*hidden/);

  write("fail.py", "raise ValueError('abort live edits')\n");
  const failed = run(live, "make.py\nfail.py\nadd motion.py\n");
  assert.equal(failed.status, 1);
  assert.match(failed.stdout + failed.stderr, /abort live edits/);
  assert.doesNotMatch(failed.stdout, /APPLIED .*add motion/);
});
