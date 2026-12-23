# Render on the GPU

A missing GPU rarely raises an error. Print the device in use, then time one representative frame before starting a long render.

## Cycles

Turn the device on in the script, because `--factory-startup` ignores saved preferences.

```python
import bpy

prefs = bpy.context.preferences.addons["cycles"].preferences


def use_gpu():
    for backend in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue  # This build does not include the backend.
        prefs.get_devices()
        gpus = [device for device in prefs.devices if device.type == backend]
        if gpus:
            for device in prefs.devices:
                device.use = device in gpus
            bpy.context.scene.cycles.device = "GPU"
            return backend, [device.name for device in gpus]
    raise RuntimeError("Cycles found no GPU device")


print(use_gpu())
```

Set `scene.render.use_persistent_data = True` for animation, so unchanged data stays loaded between frames. The first frame can be much slower than the rest while kernels load.

If no GPU appears, run with `--debug-cycles` and read the first messages:

| Message | Meaning |
| --- | --- |
| `CUEW initialization failed` | The loader cannot find the NVIDIA driver library |
| `Neither precompiled kernels nor CUDA compiler was found` | The Blender build has no CUDA kernels. Some distribution packages leave them out. Use the official build |
| `OptiX initialization failed` | Use CUDA. This is expected under WSL |

## EEVEE

EEVEE uses whichever graphics device the system offers. After one render, check it:

```python
import gpu

print(gpu.platform.renderer_get(), gpu.platform.backend_type_get())
```

`llvmpipe` or `lavapipe` means software rendering. Integrated graphics on a machine with a discrete card is also slow.

Under WSL, Mesa reaches the Windows GPU through its OpenGL `d3d12` driver, so choose the OpenGL backend and name the card:

```sh
LD_LIBRARY_PATH=/usr/lib/wsl/lib GALLIUM_DRIVER=d3d12 \
  MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA \
  blender --gpu-backend opengl --background --factory-startup --python render.py
```

A managed installation may already set these. Check the reported device first.
