# SceneSmith MCP

A security-conscious, third-party Blender extension, local stdio MCP server, and **94-skill Agent Skills library** for structured, inspectable 3D workflows.

> **Third-Party Disclaimer:** SceneSmith MCP is an independent open-source project. It is **not** affiliated with, endorsed by, or an official product of Blender or the Blender Foundation.

## Features

- **39 Typed MCP Tools** (`scenesmith.*`) covering scene inspection, objects, modifiers, meshes, UVs, materials, node trees, cameras, lighting, rendering, animation, validation, checkpoints, and exports.
- **5 Read-Only MCP Resources** (`scenesmith://*`) and **4 Workflow Prompts**.
- **94 Focused Agent Skills** in `.agents/skills/` for Antigravity automatic discovery, each mapping to tested typed tools or honest manual/preflight fallbacks.
- **Authenticated Loopback Bridge (`127.0.0.1`)** using an ephemeral port, per-session random bearer token, bounded JSON frames, and `bpy.app.timers` main-thread execution (zero `bpy` calls from background threads).
- **Dry-Run & Confirmation Tokens:** Deletions, modifier applies, vertex merges, renames, collection reorganizations, renders, and file overwrites require dry-run preview and a state-bound `confirm_token`.

## Benefits

- **Safe by Default:** Zero `eval`, `exec`, shell execution, or arbitrary Python traversal—every action maps to an allowlisted, Pydantic-validated handler.
- **Main-Thread Blender Stability:** Loopback socket I/O is polled by `bpy.app.timers` on Blender's main thread with per-tick work limits, avoiding unsafe background-thread `bpy` calls.
- **Local Privacy & Zero Telemetry:** No cloud accounts, external API calls, or binary file uploads; `get_project_dependencies` returns path/status metadata only, and logs redact bearer tokens.
- **Granular Capability Gates:** Toggle `allow_modeling`, `allow_rendering`, `allow_export`, and `allow_destructive` directly in add-on preferences at any time.
- **State-Bound Protection:** 120-second single-use confirmation tokens bind to the active session, exact arguments, and current scene fingerprint (`SCENE_STATE_CHANGED` rejects stale commits).
- **Predictable Workflows:** 94 Agent Skills teach AI assistants to inspect before mutating, validate parameter ranges, verify outputs on disk, and give honest manual Blender UI instructions for unsupported steps.

## Use Cases

- **Game Asset Preparation:** Audit topology and non-unit scale, unwrap and pack UVs, check `GAME_EXPORT` preflight, and export verified `.glb`/`.gltf` or `.fbx` files.
- **Product Visualization & Lookdev:** Build primitive blockouts, dial calibrated `METAL`/`GLASS`/`PLASTIC`/`FABRIC` Principled shaders and `PBR_COLOR_VARIANT` colorways, configure 3-point/studio lighting, set up `AgX` or transparent `PNG` renders, and verify outputs.
- **3D Printing & Fabrication:** Verify watertight manifoldness (`0` non-manifold edges) and outward normals via `audit_mesh` + `PRINT_3D` preflight before exporting `.stl`.
- **Scene Hygiene & Handoff:** Organize collections, standardize object naming, check external texture/font/library paths, and save versioned `.blend` checkpoints (`_v001`, `_v002`, ...) without overwriting work.
- **Physics, Animation & Rig Preflight:** Catch scale mismatches, paper-thin effectors, missing frames, or unsaved relative cache paths before manual baking, rigging, or sequence renders.

| User Group | Primary Value |
|---|---|
| **Indie Game Developers** | Fast blockouts, UV/manifold audits, `GAME_EXPORT` checks, and verified `GLB`/`FBX` exports. |
| **Product & E-Commerce Artists** | Studio lighting rigs, multi-camera layouts, shader variants, transparent `PNG` cutouts, and `AgX` lookdev. |
| **3D Printing & Makers** | Automated watertight manifold audits, normal repair, and verified `STL` output. |
| **Technical Artists & Studios** | Strict schema boundaries, Outliner/naming hygiene, dependency audits, and zero arbitrary script execution. |
| **Educators & Learners** | Repeatable step-by-step workflows with explicit parameter ranges, failure modes, and manual fallback guidance. |

## What It Does / Does Not Do

- **Does:** Inspect scenes, build/transform primitives, manage modifiers, audit meshes/UVs, unwrap/pack UVs, configure Principled materials & textures, set cameras/lights/keyframes, run preflight audits, save versioned `.blend` checkpoints, render approved stills, and export `GLB`/`GLTF`/`FBX`/`STL`/`USD`.
- **Does Not:** Execute arbitrary Python (`eval`/`exec`), run shell commands inside Blender, bind to `0.0.0.0`, upload `.blend` files or renders to cloud services, or automate interactive sculpt brushes / weight painting / heavy fluid-cloth cache bakes.

## Tested Blender Versions

- **Blender 5.2.1 LTS** (Windows): Tested via `blender --command extension validate`, `extension build`, and `blender --background` integration tests.
- `blender_manifest.toml` sets `blender_version_min = "5.2.0"` until 4.2 LTS / 4.5 LTS are directly verified in CI (see [blender-version-matrix.md](references/blender-version-matrix.md)).

## Installation

### 1. Install the Blender Extension
1. Build or download `dist/scenesmith_mcp-0.1.0.zip` (`python scripts/build_extension.py`).
2. In Blender (`5.2+`), open **Edit -> Preferences -> Get Extensions -> Install from Disk** and select the `.zip`.
3. Enable **SceneSmith MCP**.
4. Open the 3D Viewport sidebar (`N` key) -> **SceneSmith** tab -> click **Start Bridge**.

### 2. Install the Local MCP Server
```bash
python -m venv .venv
# Activate your venv, then:
python scripts/install_mcp_server.py
```

### 3. Configure Your MCP Client (Antigravity / stdio)
See [examples/example_mcp_config.json](examples/example_mcp_config.json):
```json
{
  "mcpServers": {
    "scenesmith": {
      "command": "python",
      "args": ["-m", "scenesmith_mcp.server"]
    }
  }
}
```

### 4. First Connection Check (Read-Only)
1. Call `scenesmith.ping` to confirm Blender version and protocol `1.0`.
2. Call `scenesmith.get_capabilities` and `scenesmith.get_scene_summary`.
3. Follow the complete [Step-by-Step Tutorial](TUTORIAL.md), [examples/sample_scene_checklist.md](examples/sample_scene_checklist.md), and [examples/demo_workflows/](examples/demo_workflows/).

## 94-Skill Catalogue

- **Project & Scene Intelligence (1–8):** `scene-overview`, `selection-inspector`, `object-inspector`, `collection-organizer`, `scene-cleanup-audit`, `naming-and-organization`, `units-and-scale`, `asset-dependency-audit`
- **Modeling & Mesh Construction (9–24):** `brief-to-blockout`, `primitive-assembly`, `procedural-mesh-from-spec`, `edit-mode-mesh-operations`, `bevel-hard-surface`, `boolean-modeling`, `subdivision-ready-model`, `weighted-normal-finish`, `mirror-symmetry`, `array-and-repeat`, `curve-based-modeling`, `text-layout-to-geometry`, `modular-kit-builder`, `retopology-plan`, `topology-repair`, `normal-repair`
- **UV Mapping & Texture Preparation (25–34):** `uv-unwrap-plan`, `uv-seam-planning`, `uv-island-packing`, `texel-density-audit`, `uv-overlap-audit`, `uv-checker-audit`, `texture-image-assignment`, `texture-bake-preflight`, `texture-bake-workflow`, `udim-layout-setup`
- **Materials & Shading (35–46):** `principled-material-builder`, `pbr-material-setup`, `procedural-material-builder`, `metal-material`, `glass-material`, `plastic-material`, `fabric-material`, `stylized-toon-material`, `material-variation-system`, `shader-node-debug`, `material-slot-cleanup`, `material-preview-audit`
- **Lighting, Cameras & Composition (47–56):** `three-point-lighting`, `product-studio-lighting`, `outdoor-lighting`, `hdri-environment-setup`, `camera-framing-match`, `orthographic-layout`, `depth-of-field-setup`, `turntable-camera-rig`, `multi-camera-layout`, `composition-audit`
- **Geometry Nodes & Procedural Systems (57–64):** `geometry-node-scatter`, `procedural-array`, `geometry-node-instancing`, `parametric-pattern-builder`, `curve-sweep-generator`, `procedural-terrain`, `procedural-foliage`, `geometry-node-debug`
- **Animation & Rigging (65–75):** `object-keyframe-animation`, `animation-easing-polish`, `looping-animation`, `turntable-animation`, `camera-animation`, `constraint-rig-setup`, `armature-blockout`, `weight-paint-audit`, `ik-control-setup`, `shape-key-setup`, `animation-preview-audit`
- **Physics & Simulation (76–81):** `rigid-body-setup`, `cloth-sim-preflight`, `fluid-sim-preflight`, `particle-system-setup`, `collision-and-domain-audit`, `simulation-cache-management`
- **Rendering & Compositing (82–89):** `render-engine-configuration`, `render-sample-optimization`, `denoising-quality-check`, `color-management-match`, `render-pass-setup`, `compositor-look-development`, `transparent-background-render`, `render-readiness-audit`
- **Export & Delivery (90–94):** `export-gltf`, `export-fbx`, `export-stl`, `export-usd`, `delivery-package-validation`

## Security & Privacy

See [SECURITY.md](SECURITY.md) and [ARCHITECTURE.md](ARCHITECTURE.md). No telemetry, no remote listeners, no arbitrary code execution, and strict stdout/stderr separation.

## Development & Tests

```bash
ruff check addon mcp-server scripts tests
python scripts/validate_skills.py
python scripts/validate_tool_catalog.py
pytest
```

## License

GPL-3.0-or-later — see [LICENSE](LICENSE).
