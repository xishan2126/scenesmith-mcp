# Demo Workflow: Studio Product Render

**Skills used:** `scene-overview`, `product-studio-lighting`, `camera-framing-match`, `render-readiness-audit`

1. `scenesmith.ping` -> confirm Blender 5.2.1 LTS and protocol `v1.0`.
2. `scenesmith.get_scene_summary` + `scenesmith.inspect_object(name="HeroProduct")` -> confirm object bounds and origin.
3. `scenesmith.create_light` (3 area lights: Key at `[2.5, -2.5, 2.5]` energy `250`, Fill at `[-3.0, -2.0, 1.5]` energy `90`, Rim at `[0.0, 2.8, 2.2]` energy `180`).
4. `scenesmith.create_camera(name="ProductCam", lens=85.0, location=[0.0, -3.5, 1.2], target_object="HeroProduct", set_active=True)`.
5. `scenesmith.configure_render(engine="BLENDER_EEVEE", resolution_x=1920, resolution_y=1080, samples=64)`.
6. `scenesmith.validate_scene(profile="RENDER_READY")` -> confirm `status == "pass"`.
7. `scenesmith.render_scene(output_path="C:/path/to/render_preview.png")` -> review dry-run, confirm with `confirm_token`, and verify output `exists == true` and `size_bytes > 0`.
