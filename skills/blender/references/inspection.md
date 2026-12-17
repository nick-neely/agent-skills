# Structural inspection

Use the scene's intended units and tolerances. For furniture, expose the frame and sample the upholstery seam across its width. For hinges, measure pin span and bearing depth as well as contact. For a room, trace usable aisle width and check support through intermediate parts. For an opening, probe the center and rings of rays across the required passage. Check for lids, coplanar faces and unexpected first hits.

## Check named parts across poses

For repeatable measurements of named objects in a saved scene, write a project-specific JSON file. This example expects a resting base, a supporting rim and a clearance from the case throughout three poses. Replace each row with a requirement from the brief.

```json
{
  "frames": [1, 6.5, 12],
  "checks": [
    ["bounds", "Base", "min", "z", 0, 0.0001],
    ["contact", "Top", "Rim", 0.001],
    ["clearance", "Lever", "Case", 0.002],
    ["landmark", "Hinge", [0, 0, 0], [0, 0, 0.25], 0.0001]
  ]
}
```

```sh
blender --background --factory-startup --disable-autoexec work.blend \
  --python-exit-code 1 --python "<skill-root>/scripts/check_scene.py" -- checks.json
```

Each check runs at every listed frame, including subframes. Omit frames for the saved pose. Use separate specs when targets vary by frame. The helper measures viewport geometry in Blender units. It requires nonempty object names and rejects hidden objects because Blender can skip their animation updates. For hidden parts, enable visibility in a diagnostic copy and check that the geometry matches the intended pose. Convert physical distances using the scene unit scale. It prints one JSON result per measurement among Blender's logs. Missing objects, malformed checks and failed limits give a nonzero exit.

| Check | Measured value | Pass |
| --- | --- | --- |
| bounds | Absolute error from an expected world min or max on x, y or z | At most the last number |
| landmark | Distance from a local point transformed by the object's world matrix to an expected world point | At most the last number |
| contact | Sampled surface distance between two meshes | At most the last number |
| clearance | Same distance | At least the last number |

Use a local landmark at an actual outlet or axle. A rotated taper can shift the center of a world-aligned bounding box even under perfect rigid motion. For deforming geometry, measure evaluated vertices directly.

## Interpret and repair

A triangle crossing counts as zero distance. For coplanar crossings the helper projects triangles when each lies within 1e-7 times the smaller triangle radius of the other’s plane. Otherwise it samples face vertices against the opposing surfaces in both directions. Edge-to-edge gaps can be smaller. If both meshes span distances many orders of magnitude larger than the gap, isolate the relevant faces on diagnostic copies to avoid losing precision in Blender’s spatial index. One touch can hide deep penetration or a floating seam. A fully enclosed part can have positive surface distance. Inspect sections and use containment or signed distances where these matter. A Baku session measures these exactly; see [Baku](baku.md#measure-and-review). Realize instances on a diagnostic copy when object meshes omit them.

Trace suspect parts to a grounded support through real contacts. Check names against the scene before reshaping anything. For moving assemblies, include every possible obstacle, exempting only designed contacts. Generate additional pairs or use a scene-specific sweep. A short list of named pairs cannot establish a clear path.

For consequential checks, try a known-good pose and a deliberately displaced joint or mid-motion obstruction on a disposable copy. Verify the checker distinguishes them. Use the affected part, measured deviation, tolerance and frame to locate the fault. Recheck the repaired seam and the end that was supposed to stay fixed.
