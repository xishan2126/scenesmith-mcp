# Demo Workflow: Game Asset glTF/GLB Export

**Skills used:** `object-inspector`, `topology-repair`, `uv-island-packing`, `export-gltf`, `delivery-package-validation`

1. `scenesmith.ping` -> confirm bridge connection.
2. `scenesmith.inspect_object(name="Crate_01")` -> check scale `[1, 1, 1]` and active modifiers.
3. `scenesmith.audit_mesh(object_name="Crate_01")` -> verify zero non-manifold edges or degenerate faces.
4. `scenesmith.unwrap_uvs(object_name="Crate_01", mode="SMART_PROJECT")` + `scenesmith.pack_uvs(object_name="Crate_01", margin=0.02)` + `scenesmith.audit_uvs(object_name="Crate_01")`.
5. `scenesmith.validate_scene(profile="GAME_EXPORT")` -> confirm `status == "pass"`.
6. `scenesmith.save_checkpoint(filepath="C:/path/to/crate_checkpoint.blend")` -> versioned `_v001.blend`.
7. `scenesmith.export_asset(format="GLB", filepath="C:/path/to/crate.glb", object_names=["Crate_01"])` -> verify `exported == true` and `size_bytes > 0`.
