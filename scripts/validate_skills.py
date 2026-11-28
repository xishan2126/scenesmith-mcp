"""Validate all 94 SceneSmith Agent Skills under .agents/skills/."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".agents" / "skills"

EXPECTED_SKILLS: tuple[str, ...] = (
    # 1-8 Project & Scene Intelligence
    "scene-overview",
    "selection-inspector",
    "object-inspector",
    "collection-organizer",
    "scene-cleanup-audit",
    "naming-and-organization",
    "units-and-scale",
    "asset-dependency-audit",
    # 9-24 Modeling & Mesh Construction
    "brief-to-blockout",
    "primitive-assembly",
    "procedural-mesh-from-spec",
    "edit-mode-mesh-operations",
    "bevel-hard-surface",
    "boolean-modeling",
    "subdivision-ready-model",
    "weighted-normal-finish",
    "mirror-symmetry",
    "array-and-repeat",
    "curve-based-modeling",
    "text-layout-to-geometry",
    "modular-kit-builder",
    "retopology-plan",
    "topology-repair",
    "normal-repair",
    # 25-34 UV Mapping & Texture Preparation
    "uv-unwrap-plan",
    "uv-seam-planning",
    "uv-island-packing",
    "texel-density-audit",
    "uv-overlap-audit",
    "uv-checker-audit",
    "texture-image-assignment",
    "texture-bake-preflight",
    "texture-bake-workflow",
    "udim-layout-setup",
    # 35-46 Materials & Shading
    "principled-material-builder",
    "pbr-material-setup",
    "procedural-material-builder",
    "metal-material",
    "glass-material",
    "plastic-material",
    "fabric-material",
    "stylized-toon-material",
    "material-variation-system",
    "shader-node-debug",
    "material-slot-cleanup",
    "material-preview-audit",
    # 47-56 Lighting, Cameras & Composition
    "three-point-lighting",
    "product-studio-lighting",
    "outdoor-lighting",
    "hdri-environment-setup",
    "camera-framing-match",
    "orthographic-layout",
    "depth-of-field-setup",
    "turntable-camera-rig",
    "multi-camera-layout",
    "composition-audit",
    # 57-64 Geometry Nodes & Procedural Systems
    "geometry-node-scatter",
    "procedural-array",
    "geometry-node-instancing",
    "parametric-pattern-builder",
    "curve-sweep-generator",
    "procedural-terrain",
    "procedural-foliage",
    "geometry-node-debug",
    # 65-75 Animation & Rigging
    "object-keyframe-animation",
    "animation-easing-polish",
    "looping-animation",
    "turntable-animation",
    "camera-animation",
    "constraint-rig-setup",
    "armature-blockout",
    "weight-paint-audit",
    "ik-control-setup",
    "shape-key-setup",
    "animation-preview-audit",
    # 76-81 Physics & Simulation
    "rigid-body-setup",
    "cloth-sim-preflight",
    "fluid-sim-preflight",
    "particle-system-setup",
    "collision-and-domain-audit",
    "simulation-cache-management",
    # 82-89 Rendering & Compositing
    "render-engine-configuration",
    "render-sample-optimization",
    "denoising-quality-check",
    "color-management-match",
    "render-pass-setup",
    "compositor-look-development",
    "transparent-background-render",
    "render-readiness-audit",
    # 90-94 Export & Delivery
    "export-gltf",
    "export-fbx",
    "export-stl",
    "export-usd",
    "delivery-package-validation",
)

KNOWN_TOOLS: set[str] = {
    "scenesmith.ping",
    "scenesmith.get_capabilities",
    "scenesmith.get_scene_summary",
    "scenesmith.list_objects",
    "scenesmith.inspect_object",
    "scenesmith.inspect_collections",
    "scenesmith.get_project_dependencies",
    "scenesmith.create_primitive",
    "scenesmith.duplicate_object",
    "scenesmith.rename_objects",
    "scenesmith.transform_object",
    "scenesmith.organize_collections",
    "scenesmith.delete_objects",
    "scenesmith.add_modifier",
    "scenesmith.configure_modifier",
    "scenesmith.apply_modifier",
    "scenesmith.audit_mesh",
    "scenesmith.recalculate_normals",
    "scenesmith.merge_vertices",
    "scenesmith.unwrap_uvs",
    "scenesmith.pack_uvs",
    "scenesmith.audit_uvs",
    "scenesmith.create_material",
    "scenesmith.assign_material",
    "scenesmith.configure_principled",
    "scenesmith.connect_texture",
    "scenesmith.inspect_node_tree",
    "scenesmith.create_node_group",
    "scenesmith.create_camera",
    "scenesmith.create_light",
    "scenesmith.set_active_camera",
    "scenesmith.configure_render",
    "scenesmith.render_scene",
    "scenesmith.get_render_status",
    "scenesmith.set_keyframes",
    "scenesmith.set_frame_range",
    "scenesmith.export_asset",
    "scenesmith.save_checkpoint",
    "scenesmith.validate_scene",
}

REQUIRED_SECTIONS = (
    "## When to use",
    "## Required inputs",
    "## Workflow",
    "## Tool mapping",
    "## Safety and rollback",
    "## Validation checklist",
    "## Example request",
)

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOOL_REF_RE = re.compile(r"\bscenesmith\.[a-z0-9_]+\b")
UNSAFE_RE = re.compile(
    r"(run arbitrary python|execute arbitrary python|subprocess\.|os\.system|bpy\.ops\..*exec\(|eval\()",
    re.IGNORECASE,
)


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("Missing opening YAML frontmatter '---'")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError("Missing closing YAML frontmatter '---'")
    raw_yaml = parts[0][4:]
    body = parts[1]
    data = yaml.safe_load(raw_yaml)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must parse to a YAML mapping")
    return data, body


def validate_all() -> list[str]:
    errors: list[str] = []
    if not SKILLS_DIR.is_dir():
        return [f"Missing skills directory: {SKILLS_DIR}"]

    dirs = sorted(p.name for p in SKILLS_DIR.iterdir() if p.is_dir())
    if len(dirs) != 94:
        errors.append(f"Expected exactly 94 skill directories, found {len(dirs)}.")

    missing = set(EXPECTED_SKILLS) - set(dirs)
    extra = set(dirs) - set(EXPECTED_SKILLS)
    if missing:
        errors.append(f"Missing expected skill directories: {sorted(missing)}")
    if extra:
        errors.append(f"Unexpected extra skill directories: {sorted(extra)}")

    seen_names: set[str] = set()
    bodies: dict[str, str] = {}

    for skill_dir_name in dirs:
        skill_path = SKILLS_DIR / skill_dir_name / "SKILL.md"
        if not skill_path.is_file():
            errors.append(f"[{skill_dir_name}] Missing SKILL.md")
            continue

        content = skill_path.read_text(encoding="utf-8")
        try:
            fm, body = parse_frontmatter(content)
        except Exception as exc:
            errors.append(f"[{skill_dir_name}] Frontmatter parse error: {exc}")
            continue

        name = fm.get("name")
        desc = fm.get("description")
        if not isinstance(name, str) or not KEBAB_RE.match(name) or len(name) > 64:
            errors.append(f"[{skill_dir_name}] Invalid skill name '{name}'.")
        elif name != skill_dir_name:
            errors.append(f"[{skill_dir_name}] Frontmatter name '{name}' does not match directory name.")
        elif name in seen_names:
            errors.append(f"[{skill_dir_name}] Duplicate skill name '{name}'.")
        else:
            seen_names.add(name)

        if not isinstance(desc, str) or len(desc.strip()) < 20 or len(desc) > 1024:
            errors.append(f"[{skill_dir_name}] Description must be 20..1024 characters.")

        for section in REQUIRED_SECTIONS:
            if section not in body:
                errors.append(f"[{skill_dir_name}] Missing required section '{section}'.")

        words = body.split()
        if len(words) < 160:
            errors.append(f"[{skill_dir_name}] Body too short ({len(words)} words; expected >= 160).")

        referenced_tools = set(TOOL_REF_RE.findall(body))
        unknown_tools = referenced_tools - KNOWN_TOOLS
        if unknown_tools:
            errors.append(f"[{skill_dir_name}] References unknown tools: {sorted(unknown_tools)}")

        if not referenced_tools and "manual" not in body.lower() and "not_supported" not in body.lower():
            errors.append(f"[{skill_dir_name}] Must reference at least one SceneSmith tool or manual/not_supported fallback.")

        if UNSAFE_RE.search(body):
            errors.append(f"[{skill_dir_name}] Contains unsafe execution instruction.")

        normalized_body = re.sub(r"\s+", " ", body.strip())
        if normalized_body in bodies:
            errors.append(f"[{skill_dir_name}] Duplicate body identical to '{bodies[normalized_body]}'.")
        else:
            bodies[normalized_body] = skill_dir_name

    return errors


def main() -> int:
    errors = validate_all()
    if errors:
        print(f"Skill validation FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("OK: All 94 SceneSmith Agent Skills validated successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
