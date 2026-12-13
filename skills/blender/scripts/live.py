"""Run trusted edit files on Blender's main thread, one path per stdin line."""
from pathlib import Path
import runpy
import sys

import bpy

if not bpy.app.background:
    raise RuntimeError("Start a separate background Blender process")

while True:
    print("READY", flush=True)
    line = sys.stdin.readline()
    if not line or line.strip() == ":quit":
        break
    line = line.rstrip("\r\n")
    if line.strip():
        path = Path(line).resolve(strict=True)
        try:
            runpy.run_path(str(path), run_name="__main__")
        except SystemExit as exc:
            raise RuntimeError(f"Edit exited before completion: {path}") from exc
        bpy.context.view_layer.update()
        print(f"APPLIED {path}", flush=True)
