# SceneSmith MCP — Safety Policy for Agent Skills

All 94 skills in `.agents/skills/` follow these mandatory safety and rollback rules:

1. **Inspect before editing:** Always query scene summary, object details, or dependency reports before creating, transforming, deleting, or exporting data.
2. **No arbitrary execution:** Never ask the user or attempt to run raw Python, `eval`, `exec`, `compile`, or shell commands inside Blender.
3. **Dry-run destructive/overwriting operations:** `delete_objects`, `apply_modifier`, `merge_vertices`, `rename_objects`, `organize_collections`, `render_scene`, and overwriting `export_asset`/`save_checkpoint` calls return a dry-run preview with a short-lived, single-use `confirm_token` bound to the current scene state. Present the impact summary and obtain confirmation before committing.
4. **Path hygiene:** Only read/write user-approved local paths. Reject traversal, UNC shares, and device paths. Prefer versioned checkpoints (`save_checkpoint`) before risky edits.
5. **Honest capability boundaries:** If a task requires interactive viewport work (sculpting, weight painting, manual seam painting) or unimplemented automation (baking fluid/cloth caches, complex rig IK pole editing), explicitly state the manual steps or `not_supported` boundary instead of fabricating completion.
6. **Verify outputs:** Re-inspect modified objects, audit reports, render status, or exported file sizes/paths after execution before reporting success.
