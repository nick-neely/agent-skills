---
name: blender
description: Build 3D models from a brief or reference, revise .blend scenes, animate mechanisms, render views and inspect geometry in Blender. Use for Blender Python or Baku workflows.
compatibility: Requires a local Blender CLI with bpy. Optional Baku CLI (ba) 0.7.4 or later for live JavaScript edits. Persistent Python needs an interactive process or an ordered script list.
---

# Blender

Substitute this file's directory for `<skill-root>`. Follow the project's asset layout and build process. Preserve the original scene and external assets. Keep scratch renders and checkpoints out of published assets.

## 1. Define the target

Start with the intended use. Take the target version, units, axes, formats and performance limits from the brief and project. For each edit, identify the affected parts, what must stay fixed and a view or measurement that would expose a mistake. Check a background prop at its viewing distance and a working joint across its range of motion.

For a reference match, fix the camera projection, framing and scale before fitting the outline. Reserve another view or a known dimension for checking depth. For distinct concepts, vary proportions, construction or a defining feature and compare silhouettes under one camera. For a coordinated set, keep scale, materials and level of detail consistent.

## 2. Choose the shortest reliable loop

Honor the requested runtime and prefer an existing project workflow that meets the target. Check `blender --version` for stock Blender. The examples use a POSIX shell. Substitute the executable path if needed.

- **Baku CLI** is a good first choice for rapid visual exploration when its bundled Blender version fits, JavaScript can drive the edits and the scene needs no Python drivers. If the project already has Baku scripts, try them on a working copy before translating them. For a new design, try one small edit and preview in the same session before committing to a longer loop. Read [Baku](references/baku.md) for isolated sessions, edit rounds, probes and exact checks.
- **Persistent Blender Python** keeps the same live feedback loop when you need native bpy or a specific Blender version. Favor it when successive edits would repeat expensive setup. Read [persistent Python](references/persistent.md) for a private process and replay.
- **Fresh Blender Python** is the default for complete builds, repeatable batches and isolated revisions when loading and rebuilding are cheap.

If an optional runtime is unavailable, use fresh Python when it satisfies the request. To edit an existing scene, insert the input .blend path after the startup flags and before `--python build.py`.

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python build.py
```

Before rendering animation or many frames, confirm the renderer uses the GPU. `--factory-startup` drops saved device preferences, and Cycles then renders on the CPU without an error. For EEVEE, a software renderer or integrated graphics is just as quiet. Read [GPU rendering](references/gpu.md) for the setup script and checks.

Run only trusted scripts. Disabling embedded auto-execution still permits explicit scripts. If a blocked driver affects the result, identify the dependency. Rerun with `--enable-autoexec` only for a trusted file, otherwise flag the limitation.

## 3. Build and inspect in context

For new geometry, establish the major masses, support surfaces and pivots first. Give moving groups stable names and local origins. Include trim, fasteners and attached props. For repeated geometry, link objects sharing one mesh, then copy the data before an independent vertex or material edit. Update the dependency graph before measuring.

Inspect the work yourself. Use the scene, a viewport or a low-cost render to judge silhouette, materials and detail at the intended scale. Choose extra views for specific risks. Expose hidden joins from behind, check expressions at thumbnail size, look past glass at an angle or view a stream from two angles to check its exit direction, path and landing.

For batches, run shared checks across the set. Inspect representative examples together in the destination scene or a shared test scene, then investigate outliers and high-impact assets individually. When placing game props, check scale, origins and collisions.

For real-time assets, follow the project's performance budget. If none is given, compare similar assets at the intended screen size and repetition count. Check evaluated or exported triangles after modifiers, including visible copies in the scene total. Baku's [export stats](references/baku.md#measure-and-review) also count degenerate triangles and non-manifold edges. Simplify detail that disappears at gameplay distance and verify the silhouette again. For close-up renders, keep geometry that improves contours, highlights or shadows.

## 4. Verify the result

- For assemblies, dimensional matches, openings or suspected clipping, follow [structural inspection](references/inspection.md). The [scene checker](scripts/check_scene.py) tests named bounds, contacts, clearances and local landmarks across frames. In a Baku session, use its [exact measurements and lint](references/baku.md#measure-and-review).
- For motion, constraints or timing edits, follow [animation](references/animation.md). Verify intermediate poses and the intended effect.
- For revisions, compare affected views under matching conditions. In Baku, a [lint baseline](references/baku.md#measure-and-review) lists only new or worse findings. Check protected geometry, camera, lighting and materials separately. When rigid placement must be exact, undo the intended transform on evaluated world vertices and compare against the baseline within tolerance.

Test the result where it will be used. Reopen a .blend in the target Blender with automatic scripts disabled and check dependencies and appearance. For exports or integrated assets, verify the import or placement in the receiving application when available. For a procedural deliverable, replay from clean inputs in a separate output directory. Investigate discrepancies and repeat affected checks after repairs.

## 5. Deliver what the task calls for

Complete the requested files or in-project changes. Include previews, source scripts or rebuild instructions when requested or useful for review, reuse or maintenance. Keep routine inspection internal. Ask for review when the user wants it or a decision needs their judgment. Surface consequential assumptions, unresolved deviations and gaps in verification.
