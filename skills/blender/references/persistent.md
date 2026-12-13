# Persistent Blender Python

Start a dedicated background process in the project directory. Keep stdin open in a terminal session you control. For an existing scene insert the working copy before `--python-exit-code`. Substitute the skill directory for `<skill-root>`.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python "<skill-root>/scripts/live.py"
```

At each READY prompt send one trusted Python file path followed by a newline, without shell quotes. Wait for APPLIED and the next READY before the next edit. Inspect the current state before an edit that depends on the previous result. Send `:quit` after saving. EOF also closes the process. For a noninteractive replay, feed the paths in order on stdin.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python "<skill-root>/scripts/live.py" <<'EDITS'
01-build.py
02-adjust.py
03-save.py
EDITS
```

Files share the scene and imported modules. Each file has fresh script globals. Import bpy and resolve objects by name each time. After removing an object, discard its handle immediately. For example, save and render a checkpoint with this edit.

```python
import bpy
from pathlib import Path

bpy.ops.wm.save_as_mainfile(filepath=str(Path("review-02.blend").resolve()))
preview = bpy.context.scene.copy()
try:
    preview.render.image_settings.file_format = "PNG"
    preview.render.filepath = str(Path("review-02.png").resolve())
    bpy.ops.render.render(scene=preview.name, write_still=True)
finally:
    bpy.data.scenes.remove(preview)
```

Keep the last verified save separate. An uncaught exception terminates this worker because an edit may already have changed the scene. Inspect any files it wrote. Restart from the last verified checkpoint and run only the remaining steps, or replay the sequence from clean inputs. The helper opens no service and never saves on exit.
