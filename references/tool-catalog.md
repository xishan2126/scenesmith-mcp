# SceneSmith MCP — Tool, Resource & Prompt Catalog

This document is the canonical reference for all **39 typed MCP tools**, **5 read-only resources**, and **4 prompts** exposed by `scenesmith-mcp`.

> **Note:** The 94 Agent Skills in `.agents/skills/` compose these 39 typed tools. Never invent tools outside this catalog.

## 1. Connection & Scene Inspection (7 tools)

| Tool Name | Bridge Operation | Mutates | Confirmation Required | Summary |
|---|---|---|---|---|
| `scenesmith.ping` | `ping` | No | No | Verify bridge connectivity, add-on status, protocol version, and Blender version. |
| `scenesmith.get_capabilities` | `get_capabilities` | No | No | Return supported operations, category toggles, limits, and Blender-version features. |
| `scenesmith.get_scene_summary` | `get_scene_summary` | No | No | Return scene name, object/collection counts, active camera, engine, frame range, units, and warnings. |
| `scenesmith.list_objects` | `list_objects` | No | No | Return paginated, filterable object summaries (`type_filter`, `collection`, `name_contains`, `selected_only`). |
| `scenesmith.inspect_object` | `inspect_object` | No | No | Return transforms, dimensions, origin/data type, modifiers, materials, visibility, and mesh stats. |
| `scenesmith.inspect_collections` | `inspect_collections` | No | No | Return collection hierarchy, visibility flags, and object membership. |
| `scenesmith.get_project_dependencies` | `get_project_dependencies` | No | No | Report external image, font, cache, and library paths + missing status without reading binary file bytes. |

## 2. Scene & Object Operations (9 tools)

| Tool Name | Bridge Operation | Mutates | Confirmation Required | Summary |
|---|---|---|---|---|
| `scenesmith.create_primitive` | `create_primitive` | Yes | No | Create a validated primitive (`CUBE`, `UV_SPHERE`, `ICO_SPHERE`, `CYLINDER`, `CONE`, `PLANE`, `TORUS`) with explicit dimensions, name, and collection. |
| `scenesmith.duplicate_object` | `duplicate_object` | Yes | No | Duplicate an object with explicit `linked` data choice, new name, and optional offset. |
| `scenesmith.rename_objects` | `rename_objects` | Yes | Yes (dry-run -> `confirm_token`) | Rename a bounded list of objects using an explicit deterministic mapping. |
| `scenesmith.transform_object` | `transform_object` | Yes | No | Set or offset location, rotation (degrees), and scale in `WORLD` or `LOCAL` space. |
| `scenesmith.organize_collections` | `organize_collections` | Yes | Yes (dry-run -> `confirm_token`) | Create collections and move objects using a previewable mapping. |
| `scenesmith.delete_objects` | `delete_objects` | Yes | Yes (dry-run -> `confirm_token`) | Delete named objects only after dry-run impact preview and state-bound confirmation token. |
| `scenesmith.add_modifier` | `add_modifier` | Yes | No | Add an allowlisted modifier (`BEVEL`, `SUBSURF`, `SOLIDIFY`, `ARRAY`, `MIRROR`, `WEIGHTED_NORMAL`, `BOOLEAN`, `DECIMATE`, `TRIANGULATE`) with typed parameters. |
| `scenesmith.configure_modifier` | `configure_modifier` | Yes | No | Update allowlisted typed parameters on an existing modifier without arbitrary property access. |
| `scenesmith.apply_modifier` | `apply_modifier` | Yes | Yes (dry-run -> `confirm_token`) | Apply a named modifier only after impact preview and state-bound confirmation token. |

## 3. Mesh & UV Operations (6 tools)

| Tool Name | Bridge Operation | Mutates | Confirmation Required | Summary |
|---|---|---|---|---|
| `scenesmith.audit_mesh` | `audit_mesh` | No | No | Report non-manifold edges, loose vertices/edges, degenerate faces, ngons, tris/quads, and disconnected islands. |
| `scenesmith.recalculate_normals` | `recalculate_normals` | Yes | No | Recalculate face normals (`outside` or `inside`) on a mesh object and return before/after summary. |
| `scenesmith.merge_vertices` | `merge_vertices` | Yes | Yes (dry-run -> `confirm_token`) | Merge vertices by distance threshold; dry-run reports exact vertex reduction before commit. |
| `scenesmith.unwrap_uvs` | `unwrap_uvs` | Yes | No | Unwrap UVs using supported modes (`ANGLE_BASED`, `CONFORMAL`, `SMART_PROJECT`, `CUBE_PROJECT`) with margin/angle options. |
| `scenesmith.pack_uvs` | `pack_uvs` | Yes | No | Pack UV islands with explicit margin, rotation allowance, and target UV layer checks. |
| `scenesmith.audit_uvs` | `audit_uvs` | No | No | Audit UV layers for missing UVs, out-of-0-1-bounds coordinates, island overlap, and texel-density variation. |

## 4. Materials & Nodes (6 tools)

| Tool Name | Bridge Operation | Mutates | Confirmation Required | Summary |
|---|---|---|---|---|
| `scenesmith.create_material` | `create_material` | Yes | No | Create a named material using supported presets (`PRINCIPLED`, `METAL`, `GLASS`, `PLASTIC`, `FABRIC`, `TOON`, `EMISSION`). |
| `scenesmith.assign_material` | `assign_material` | Yes | No | Assign an existing material to an object's material slot. |
| `scenesmith.configure_principled` | `configure_principled` | Yes | No | Configure allowlisted Principled BSDF inputs (`base_color`, `metallic`, `roughness`, `ior`, `alpha`, `transmission_weight`, `coat_weight`, `coat_roughness`, `emission_color`, `emission_strength`, `specular_ior_level`). |
| `scenesmith.connect_texture` | `connect_texture` | Yes | No | Connect a validated local image texture to a supported shader role (`BASE_COLOR`, `ROUGHNESS`, `METALLIC`, `NORMAL`, `EMISSION`, `ALPHA`) with explicit color space. |
| `scenesmith.inspect_node_tree` | `inspect_node_tree` | No | No | Summarize shader or geometry node tree nodes, links, exposed group inputs, and missing/disconnected outputs. |
| `scenesmith.create_node_group` | `create_node_group` | Yes | No | Create one of the supported reusable node-group templates (`PBR_COLOR_VARIANT`, `SIMPLE_SCATTER_GN`, `CURVE_TUBE_GN`, `PROCEDURAL_GRID_GN`). |

## 5. Camera, Lighting, Render & Output (11 tools)

| Tool Name | Bridge Operation | Mutates | Confirmation Required | Summary |
|---|---|---|---|---|
| `scenesmith.create_camera` | `create_camera` | Yes | No | Create a camera with focal length, lens/clip/DOF bounds, optional `Track To` target, and optional activation. |
| `scenesmith.create_light` | `create_light` | Yes | No | Create a light (`POINT`, `SUN`, `SPOT`, `AREA`) with bounded power, size/angle, color, and transform. |
| `scenesmith.set_active_camera` | `set_active_camera` | Yes | No | Validate and set the active scene camera. |
| `scenesmith.configure_render` | `configure_render` | Yes | No | Set allowlisted render engine, resolution, percentage, samples, denoiser, film transparency, view transform, look, and output format/path. |
| `scenesmith.render_scene` | `render_scene` | Yes | Yes (dry-run -> `confirm_token`) | Preview render cost/output path and execute a user-approved still render, verifying output file creation. |
| `scenesmith.get_render_status` | `get_render_status` | No | No | Return last render status, output file existence/size verification, and active render settings. |
| `scenesmith.set_keyframes` | `set_keyframes` | Yes | No | Insert keyframes on an object for bounded supported channels (`location`, `rotation_euler`, `scale`) and interpolation mode. |
| `scenesmith.set_frame_range` | `set_frame_range` | Yes | No | Set scene `frame_start`, `frame_end`, `frame_step`, and optional `fps` within validated limits. |
| `scenesmith.export_asset` | `export_asset` | Yes | Conditional (required if target file exists or batch > 1) | Preview and export `GLTF`/`GLB`, `FBX`, `STL`, or `USD` with validated path, axis/scale options, and post-export file verification. |
| `scenesmith.save_checkpoint` | `save_checkpoint` | Yes | Conditional (required only if `overwrite=True`) | Save a versioned `.blend` checkpoint (`_v001`, `_v002`, ...) to a validated local path; never silently overwrites. |
| `scenesmith.validate_scene` | `validate_scene` | No | No | Run configurable preflight checks (`GENERAL`, `GAME_EXPORT`, `PRINT_3D`, `RENDER_READY`, `HANDOFF`) returning pass/warn/fail findings. |

## 6. MCP Resources (5 read-only URIs)

- `scenesmith://scene/summary`
- `scenesmith://scene/objects`
- `scenesmith://scene/render-settings`
- `scenesmith://project/dependencies`
- `scenesmith://capabilities`

## 7. MCP Prompts (4 templates)

- `plan_product_render`
- `audit_asset_for_game_engine`
- `prepare_model_for_3d_print`
- `prepare_scene_for_handoff`
