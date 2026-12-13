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

Save the changes you need before closing this job's session with `ba session.shutdown`. When passing a scene to stock Blender, check version warnings, materials, drivers and animation there. If the target cannot reproduce the result, apply the intended changes to a copy of the original using the target's native API.
