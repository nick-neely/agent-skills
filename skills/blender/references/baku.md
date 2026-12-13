# Live edits with Baku

Check `ba --version` and `ba --help`. Baku runs its own Blender engine. Check the session version against the delivery target before investing in edits. Use stock Python when compatibility requires it.

In a POSIX shell, create an isolated session for this job. Keep these environment values for later calls. Use a short local path for the runtime directory.

```sh
export BAKU_RUNTIME_DIR="$(mktemp -d)"
export BAKU_SESSION=edit
ba session.info
ba session.open --path "$PWD/work.blend"
ba scene.inspect
```

For a new scene use `ba session.reset` in place of opening the working copy. Open the starting file once. Resolve objects from the current scene in each JavaScript program. Local variables and old object handles cannot reliably cross calls, resets or removals. Use the installed CLI's help and schema for available operations.

The live scene persists between calls. To checkpoint and preview an edit, adapt this example to the current objects and use fresh absolute paths in the working directory.

```js
const base = D.objects.get("Base");
base.location.x = 0.25;
await ba.session.save({path: "<project>/revision-02.blend"});
await ba.render.frame({
  path: "<project>/review-02.png", engine: "CYCLES", device: "CPU",
  file_format: "PNG", samples: 4, width: 640, height: 480
});
```

```sh
ba script --root "$PWD" --module_paths "$PWD" - < 02-adjust.js
```

Check the changed objects and inspect any preview you rely on. Save a checkpoint before risky edits. On error inspect the response, current state and any files already written. Restore the last verified save if needed. Retain edits in order when the workflow requires replay.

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
