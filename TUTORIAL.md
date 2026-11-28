# SceneSmith MCP — Step-by-Step Tutorial

This tutorial walks you from a fresh checkout to running real AI-assisted Blender workflows using **SceneSmith MCP** (third-party Blender Extension + local MCP `stdio` server + **94 Agent Skills**).

> **Third-Party Disclaimer:** SceneSmith MCP is an independent open-source project and is **not** affiliated with, endorsed by, or an official product of Blender or the Blender Foundation.

---

## Prerequisites

- **Blender:** `5.2.1 LTS` (tested & supported; `blender_version_min = "5.2.0"`).
- **Python:** `3.11+` (`3.13` tested) for the separate MCP `stdio` server.
- **MCP Client:** Google Antigravity, Claude Code, or any MCP host supporting `stdio` servers and/or `.agents/skills/`.

---

## Step 1: Build and Install the Blender Extension

1. **Build the extension ZIP** (or use a release archive `dist/scenesmith_mcp-0.1.0.zip`):
   ```bash
   python scripts/build_extension.py
   ```
   This validates `addon/scenesmith_mcp/blender_manifest.toml` via Blender's extension CLI and writes `dist/scenesmith_mcp-0.1.0.zip`.

2. **Install into Blender:**
   - Open **Blender 5.2+**.
   - Go to **Edit -> Preferences -> Get Extensions -> Install from Disk** (or the top-right dropdown `v` -> **Install from Disk...**).
   - Select `dist/scenesmith_mcp-0.1.0.zip` and enable **SceneSmith MCP**.
   - Review the declared permissions in the extension card:
     - `network`: localhost-only loopback bridge (`127.0.0.1`)
     - `files`: read/write user-selected textures, exports, renders, checkpoints, and local bridge config
     - `clipboard`: copy safe MCP client configuration snippets (never includes secret tokens)

3. **Configure optional safety gates (Preferences):**
   In **Preferences -> Add-ons / Extensions -> SceneSmith MCP**, you can toggle individual capability gates at any time:
   - `Allow Modeling & Scene Edits`
   - `Allow Render Configuration & Execution`
   - `Allow File Exports & Checkpoints`
   - `Allow Confirmed Destructive Operations`

4. **Start the local bridge inside Blender:**
   - Press `N` in the **3D Viewport** to open the sidebar.
   - Click the **SceneSmith** tab.
   - Click **Start Bridge**.
   - Blender binds a non-blocking TCP socket to `127.0.0.1:<ephemeral_port>` and writes a per-session bearer token descriptor (`bridge_connection.json`) into your Blender extension user directory.

---

## Step 2: Install the Local MCP Server & Connect Your Client

1. **Install the MCP server into a Python virtual environment** (separate from Blender's bundled Python):
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   # source .venv/bin/activate

   python scripts/install_mcp_server.py
   ```
   *(If you use `uv`, run `uv venv` and `uv pip install -e ./mcp-server`.)*

2. **Add the MCP server to your client config** (see [examples/example_mcp_config.json](examples/example_mcp_config.json)):
   ```json
   {
     "mcpServers": {
       "scenesmith": {
         "command": "/absolute/path/to/.venv/Scripts/python.exe",
         "args": ["-m", "scenesmith_mcp.server"]
       }
     }
   }
   ```
   > **Tip:** You can also click **Copy MCP Config** in SceneSmith's Blender Preferences to copy the config snippet without secrets, then point `"command"` to your `.venv` Python executable.

3. **Enable Agent Skills discovery:**
   - If you open this repository directly in Antigravity, `.agents/skills/` (all **94 skills**) and [AGENTS.md](AGENTS.md) are discovered automatically.
   - To copy the 94 skills into a different Blender project workspace:
     ```bash
     python scripts/install_skills.py /path/to/your-project/.agents/skills
     ```

---

## Step 3: Run Your First Read-Only Check

Before editing any scene, verify the connection with read-only tools. Try prompting your agent:

> *"Check if Blender is connected via SceneSmith, inspect its capabilities, and summarize the current scene."*

Behind the scenes, the agent calls:
1. `scenesmith.ping` -> returns `ok: true`, `protocol_version: "1.0"`, and `blender_version: "5.2.1"`.
2. `scenesmith.get_capabilities` -> returns all 39 supported operations, active category gates, available render engines (`BLENDER_EEVEE`, `CYCLES`), exporter support, and explicit `unsupported_areas`.
3. `scenesmith.get_scene_summary` -> returns object counts, active camera, resolution, units, and warnings (for example, missing camera or unapplied non-unit scale).

---

## Step 4: End-to-End Walkthrough — Create, Shade, Light, and Render a Prop

Try this prompt in Antigravity (it triggers `brief-to-blockout`, `bevel-hard-surface`, `metal-material`, `product-studio-lighting`, `camera-framing-match`, and `render-readiness-audit`):

> *"Create a beveled brushed-steel pedestal block (`HeroPedestal`, 2 m cube) at the origin, unwrap its UVs, give it a satin steel material, light it with a studio 3-point setup, frame it with an 85 mm camera, validate `RENDER_READY`, and render a 1280x720 preview PNG."*

Here is the exact typed workflow SceneSmith executes:

1. **Create & Bevel Geometry:**
   - `scenesmith.create_primitive(primitive_type="CUBE", name="HeroPedestal", size=2.0, location=[0, 0, 1.0])`
   - `scenesmith.add_modifier(object_name="HeroPedestal", modifier_type="BEVEL", params={"width": 0.05, "segments": 3})`
2. **Dry-Run & Confirm Modifier Apply:**
   - `scenesmith.apply_modifier(object_name="HeroPedestal", modifier_name="Bevel")` returns `requires_confirmation: true` and a short-lived `confirm_token`.
   - After your confirmation, `scenesmith.apply_modifier(..., confirm_token="...")` bakes the bevel cleanly.
3. **Unwrap & Audit UVs:**
   - `scenesmith.unwrap_uvs(object_name="HeroPedestal", mode="SMART_PROJECT")`
   - `scenesmith.pack_uvs(object_name="HeroPedestal", margin=0.02)`
   - `scenesmith.audit_uvs(object_name="HeroPedestal")` confirms UV layer presence and zero out-of-tile loops.
4. **Create & Assign Material:**
   - `scenesmith.create_material(name="Mat_Steel_Satin", preset="METAL", base_color=[0.72, 0.74, 0.77])`
   - `scenesmith.configure_principled(material_name="Mat_Steel_Satin", params={"roughness": 0.28})`
   - `scenesmith.assign_material(object_name="HeroPedestal", material_name="Mat_Steel_Satin")`
   - `scenesmith.inspect_node_tree(target_type="MATERIAL", target_name="Mat_Steel_Satin")` verifies `output_connected: true`.
5. **Studio Lighting & Camera:**
   - `scenesmith.create_light(light_type="AREA", name="KeyLight", location=[3.5, -3.5, 4.0], energy=350.0)`
   - `scenesmith.create_light(light_type="AREA", name="FillLight", location=[-4.0, -2.5, 2.5], energy=120.0)`
   - `scenesmith.create_light(light_type="AREA", name="RimLight", location=[0.0, 4.0, 3.5], energy=220.0)`
   - `scenesmith.create_camera(name="HeroCam", location=[4.5, -4.5, 2.8], lens=85.0, target_object="HeroPedestal", set_active=True)`
6. **Preflight, Approved Render & Verification:**
   - `scenesmith.configure_render(engine="BLENDER_EEVEE", resolution_x=1280, resolution_y=720, samples=32, view_transform="AgX")`
   - `scenesmith.validate_scene(profile="RENDER_READY")` confirms `status: "pass"`.
   - `scenesmith.render_scene(output_path="C:/path/to/hero_preview.png")` returns a dry-run cost summary + `confirm_token`.
   - After your confirmation, `scenesmith.render_scene(..., confirm_token="...")` renders the still, and `scenesmith.get_render_status()` verifies `exists: true` and `size_bytes > 0`.
7. **Save a Versioned Checkpoint:**
   - `scenesmith.save_checkpoint(filepath="C:/path/to/hero_pedestal.blend")` writes `hero_pedestal_v001.blend` without overwriting existing files.

---

## Step 5: Exporting for Game Engines (`GLB` / `FBX`) or 3D Printing (`STL`)

### Game Asset Export (`export-gltf` / `export-fbx`)
1. `scenesmith.inspect_object(name="HeroPedestal")` — verify `[1, 1, 1]` scale.
2. `scenesmith.audit_mesh(object_name="HeroPedestal")` — check topology stats and non-manifold count.
3. `scenesmith.validate_scene(profile="GAME_EXPORT")` — verify every mesh has UVs and clean slots.
4. `scenesmith.export_asset(format="GLB", filepath="C:/path/to/hero_pedestal.glb", object_names=["HeroPedestal"])` — confirm `exported: true` and `size_bytes > 0`.

### 3D Print Export (`export-stl`)
1. `scenesmith.audit_mesh(object_name="HeroPedestal")` — confirm `watertight: true` (`non_manifold_edges: 0`).
2. `scenesmith.recalculate_normals(object_name="HeroPedestal", inside=False)` — ensure outward normals.
3. `scenesmith.validate_scene(profile="PRINT_3D")` — confirm `status: "pass"`.
4. `scenesmith.export_asset(format="STL", filepath="C:/path/to/hero_pedestal.stl", object_names=["HeroPedestal"])` — confirm `.stl` output size.

---

## Step 6: How Safety & Confirmation Tokens Work

SceneSmith enforces two-phase confirmation for destructive or overwriting actions (`delete_objects`, `apply_modifier`, `merge_vertices`, `rename_objects`, `organize_collections`, `render_scene`, and overwriting `export_asset` / `save_checkpoint` calls):

1. First call (without `confirm_token`) returns `requires_confirmation: true`, an `impact_summary`, and a 120-second single-use `confirm_token`.
2. That token is cryptographically bound to the exact operation, arguments, active bridge session, **and current scene state fingerprint**.
3. If you manually move, rename, add, or delete objects in Blender before confirming, SceneSmith rejects the stale token with `SCENE_STATE_CHANGED` so the agent must re-preview before committing.

---

## Step 7: Using the 94 Agent Skills (Including Manual Fallbacks)

- Skills under `.agents/skills/` cover 10 domains: Scene Intelligence (`1–8`), Modeling (`9–24`), UVs (`25–34`), Materials (`35–46`), Lighting & Cameras (`47–56`), Geometry Nodes (`57–64`), Animation & Rigging (`65–75`), Physics (`76–81`), Rendering & Compositing (`82–89`), and Export & Delivery (`90–94`).
- For workflows outside v0.1.0 automation (such as interactive sculpting strokes, weight painting, or Mantaflow fluid/cloth cache baking), skills prepare watertight/scaled geometry, collections, frame ranges, and `.blend` checkpoints via typed tools, and then provide explicit manual Blender UI instructions rather than fabricating completion.

---

## Troubleshooting

| Error Code | Cause | Fix |
|---|---|---|
| `BRIDGE_NOT_RUNNING` | Blender is closed, extension is disabled, or **Start Bridge** has not been clicked | Open Blender -> `N` panel -> **SceneSmith** -> click **Start Bridge** |
| `AUTH_FAILED` | Stale `bridge_connection.json` or mismatched session token | Stop and restart the bridge in Blender; re-run `scenesmith.ping` |
| `CATEGORY_DISABLED` | A gate (`allow_modeling`, `allow_rendering`, `allow_export`, `allow_destructive`) is unchecked | Enable the needed category in **Preferences -> SceneSmith MCP** |
| `SCENE_STATE_CHANGED` | Scene changed between dry-run preview and `confirm_token` commit | Re-run the dry-run call to get a fresh `confirm_token` |
| `PATH_REJECTED` | Relative traversal (`..`), UNC share, reserved OS device name, or disallowed extension | Provide an explicit local absolute path with the expected extension |

When finished, click **Stop Bridge** in the `SceneSmith` sidebar panel (closing Blender or disabling the extension also unregisters timers and deletes `bridge_connection.json` automatically).
