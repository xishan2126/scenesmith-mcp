# SceneSmith MCP — Blender Version Matrix

| Blender Version | Status | Notes |
|---|---|---|
| **5.2.1 LTS** | **Tested & Supported** | Extension validated (`blender --command extension validate`), built (`extension build`), and tested via `blender --background` integration tests. Uses `BLENDER_EEVEE` engine identifier, Principled BSDF v2 socket names (`Transmission Weight`, `Coat Weight`, `Emission Color`), and `bpy.ops.wm.stl_export` / `bpy.ops.wm.usd_export` / `bpy.ops.export_scene.gltf` / `bpy.ops.export_scene.fbx`. |
| **5.1.x** | Compatibility Target (Untested) | Compatible API surface expected; Blender Lab MCP can coexist independently on a separate setup. |
| **4.5 LTS** | Compatibility Target (Untested) | Uses `BLENDER_EEVEE_NEXT`; `blender_manifest.toml` currently pins `blender_version_min = "5.2.0"` until 4.5 LTS is directly tested in CI. |
| **4.2 LTS** | Compatibility Target (Untested) | Introduced `blender_manifest.toml` extensions; `blender_version_min` will only be lowered to `4.2.0` after CI tests verify 4.2 LTS. |

## API Adaptation Notes (4.x vs 5.x)

- **EEVEE Engine Identifier:** `BLENDER_EEVEE_NEXT` in Blender 4.2–4.4 vs `BLENDER_EEVEE` in Blender 5.x. `operations/rendering.py` inspects the `RenderSettings.engine` enum dynamically rather than hardcoding a single blind string.
- **Material `use_nodes`:** Deprecated for removal in Blender 6.0; `operations/materials.py` safely checks `if getattr(mat, "node_tree", None) is None and hasattr(mat, "use_nodes"): mat.use_nodes = True` to minimize deprecation warnings while remaining compatible.
- **STL Export:** Prefers `bpy.ops.wm.stl_export` (Blender 4.1+/5.x C++ exporter) with fallback to `bpy.ops.export_mesh.stl` when present.
