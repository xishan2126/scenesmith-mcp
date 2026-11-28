# SceneSmith MCP — Antigravity Agent Instructions

You are working with **SceneSmith MCP**, a third-party Blender extension, local MCP stdio server, and 94-skill library.

## Core Operating Rules

1. **Discover skills on demand:**
   - All 94 skills live under `.agents/skills/<skill-name>/SKILL.md`.
   - Load only the 1–3 skills whose `description` matches the user's request. Never load all 94 skills into context at once.
2. **Verify connection and capabilities first:**
   - Start any Blender session workflow with `scenesmith.ping` and `scenesmith.get_capabilities`.
   - If Blender is closed or the bridge is stopped, instruct the user to start the SceneSmith bridge inside Blender (`3D View -> Sidebar (N) -> SceneSmith -> Start Bridge`).
3. **Inspect before mutating:**
   - Call `scenesmith.get_scene_summary`, `scenesmith.list_objects`, `scenesmith.inspect_object`, or `scenesmith.inspect_collections` before assuming units, object names, selection, render settings, or file paths.
4. **Never bypass typed tools:**
   - Use only the 39 documented `scenesmith.*` MCP tools. Never attempt to run raw Python, `exec`, `eval`, or shell scripts inside Blender.
   - When a workflow step is unsupported by v1 tools (e.g., manual sculpting, weight painting, physics cache baking, armature IK pole tweaking), state clearly that it is unsupported/manual and guide the user cleanly.
5. **Dry-run and confirm destructive changes:**
   - Operations such as `scenesmith.delete_objects`, `scenesmith.apply_modifier`, `scenesmith.merge_vertices`, `scenesmith.rename_objects`, `scenesmith.organize_collections`, and overwriting exports require reviewing the dry-run summary and obtaining user confirmation before passing `confirm_token`.
6. **Verify every output:**
   - Never claim a render, export, checkpoint save, bake, or audit succeeded without inspecting the tool's returned status and output validation fields.
