# Live edits with Baku

Check `ba --version`. Baku runs its own Blender engine with no Python. A Python driver expression evaluates to 0 there, and `scene.validate` reports it as `invalid_driver` with `python_blocked`. Check the session version against the delivery target before investing in edits. Use stock Python when compatibility or a Python driver requires it.

`ba describe <command>` gives a command's parameters, defaults and result fields, and `--full` adds every example. `ba guide` covers specialized work such as fluids, hair, sculpting and film editing.

## Start an isolated session

In a POSIX shell, create an isolated session for this job. Keep these environment values for later calls. Use a short local path for the runtime directory.

```sh
export BAKU_RUNTIME_DIR="$(mktemp -d)"
export BAKU_SESSION=edit
ba session.info
ba session.open --path "$PWD/work.blend"
ba scene.inspect
```

For a new scene use `ba session.reset` in place of opening the working copy. Open the starting file once. Resolve objects from the current scene in each JavaScript program. Local variables and old object handles cannot reliably cross calls, resets or removals.

`session.info` reports `gpu.enabled`. Without a GPU, preview with Cycles on the CPU. The `workbench`, `wireframe` and EEVEE preview presets need a working GPU backend.

## One round per script

The live scene persists between calls. Make each edit one `ba script` call. `--post` saves a new .blend copy, renders a preview and appends a log record after the edit succeeds, all in the same call. Relative post paths resolve under `--root`. Use fresh names each round, because an existing output is refused.

```js
// 02-adjust.js
const base = D.objects.get("Base");
base.location.x = 0.25;
return base.location.x;
```

```sh
ba script --root "$PWD" --module_paths "$PWD" 02-adjust.js --post '{
  "save": "revision-02.blend",
  "preview": {"path": "review-02.png", "engine": "CYCLES", "device": "CPU",
              "samples": 4, "width": 640, "height": 480},
  "log": {"path": "rounds.jsonl", "entry": {"round": 2, "change": "Base x to 0.25"}}}'
```

Check the returned result and inspect the preview you rely on. A failed program rolls the scene back, along with files written through `fs` and `image.save`. If a post step fails, the edit and completed steps stand and `post.error` names the failed step. Save a checkpoint before risky edits. Restore the last verified save if needed. Retain edits in order when the workflow requires replay.

To try a change without keeping it, add `--rollback`. The program runs, returns its measurements, and the scene is restored even on success. It allows in-memory edits and read-only checks such as `scene.overlaps`, `scene.validate` and `camera.project`. Renders, saves and `spatial` commands are refused.

## Measure and review

These checks use exact triangle tests on evaluated meshes. Prefer them to sampled distances when a Baku session is open. Read sign conventions and units from `ba describe`.

| Question | Command |
| --- | --- |
| Do two parts touch, float or cross? | `ba.spatial.clearance({a, b})` gives `state` (`INTERSECTING`, `CONTACT`, `NEAR_GAP` or `DISJOINT`) and `gap_mm` |
| What does a wall, opening or pipe look like in section? | `ba.spatial.section({object, axis, value})` or a tilted `plane` gives loops with holes, area and perimeter |
| Is a point inside a closed part? | `ba.bulk.mesh_distance({object, positions})` gives signed distances, negative inside |
| Does a subject rest on its support? Does a light reach it? | `scene.validate` with `targets: [{subject, support}, {subject, light}]` |
| What clips, is buried or has bad UVs across a shot? | `ba lint --frames 1:48 --step 2`, adding `--near-gap-mm 5` for hovering props |
| How does it read from several angles? | `render.contact_sheet` with `views: [{label, location, target}]`, without adding cameras |
| What will it cost in real time? | `ba.export.glb({path, objects})` gives exported triangles, vertices, degenerate triangles and non-manifold edges |

For a revision, run `ba lint --save-baseline before.json` before editing. Afterward run `ba lint --baseline before.json` on the same frames. It lists only new or worse findings. Lint findings are advisory. Confirm intent before reshaping, because a weld or mirror may be deliberate. Bake simulations before a frame sweep.

## Compare lighting in one session

For a CPU preview with a render thread budget, set Blender's thread count in the live scene. This controls rendering only. Use a separate process limit if the whole job must be capped.

Save this as `light.js`. Substitute a light in the active scene and a fresh absolute output path. Keep the camera and preview settings fixed. Switch to fixed mode before reading the stored count because automatic mode reports the detected thread count.

```js
const light = C.scene.objects.get("Key");
const r = C.scene.render;
const mode = r.threads_mode;
r.threads_mode = "FIXED";
const count = r.threads;
try {
  r.threads = 3;
  light.data.energy = 15;
  await ba.render.frame({
    path: "<project>/light-01.png", engine: "CYCLES", device: "CPU",
    file_format: "PNG", samples: 4, width: 320, height: 240
  });
  return [r.threads_mode, r.threads, light.data.energy];
} finally {
  r.threads = count;
  r.threads_mode = mode;
}
```

Run `ba script --root "$PWD" --module_paths "$PWD" - < light.js` and check for `["FIXED", 3, 15]`. Inspect the image, change the energy to 50 and the filename to `light-02.png`, then rerun without reopening the scene. Compare the previews. Each pass restores the thread settings and leaves the light edited.

## Finish

Save the changes you need before closing this job's session with `ba session.shutdown`. When passing a scene to stock Blender, check version warnings, materials, drivers and animation there. If the target cannot reproduce the result, apply the intended changes to a copy of the original using the target's native API.
