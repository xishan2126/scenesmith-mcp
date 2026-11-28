"""Typed material creation, assignment, Principled BSDF config, and texture linking."""

from __future__ import annotations

from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ._helpers import check_not_busy, get_object, push_undo
from .paths import validate_local_path

MATERIAL_PRESETS = {"PRINCIPLED", "METAL", "GLASS", "PLASTIC", "FABRIC", "TOON", "EMISSION"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tga", ".exr", ".tif", ".tiff", ".webp", ".bmp"}

PRINCIPLED_ALLOWLIST: dict[str, tuple[str, str]] = {
    "base_color": ("Base Color", "color4"),
    "metallic": ("Metallic", "float01"),
    "roughness": ("Roughness", "float01"),
    "ior": ("IOR", "ior"),
    "alpha": ("Alpha", "float01"),
    "specular_ior_level": ("Specular IOR Level", "float01"),
    "transmission_weight": ("Transmission Weight", "float01"),
    "coat_weight": ("Coat Weight", "float01"),
    "coat_roughness": ("Coat Roughness", "float01"),
    "sheen_weight": ("Sheen Weight", "float01"),
    "emission_color": ("Emission Color", "color4"),
    "emission_strength": ("Emission Strength", "nonneg"),
}

TEXTURE_ROLES: dict[str, tuple[str, str]] = {
    "BASE_COLOR": ("Base Color", "sRGB"),
    "ROUGHNESS": ("Roughness", "Non-Color"),
    "METALLIC": ("Metallic", "Non-Color"),
    "NORMAL": ("Normal", "Non-Color"),
    "EMISSION": ("Emission Color", "sRGB"),
    "ALPHA": ("Alpha", "Non-Color"),
}


def _ensure_node_tree(mat: bpy.types.Material) -> bpy.types.NodeTree:
    if getattr(mat, "node_tree", None) is None and hasattr(mat, "use_nodes"):
        mat.use_nodes = True
    assert mat.node_tree is not None
    return mat.node_tree


def _find_principled(nt: bpy.types.NodeTree) -> bpy.types.Node:
    for node in nt.nodes:
        if node.type == "BSDF_PRINCIPLED":
            return node
    node = nt.nodes.new("ShaderNodeBsdfPrincipled")
    output = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
    if output is None:
        output = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(node.outputs["BSDF"], output.inputs["Surface"])
    return node


def _set_input(node: bpy.types.Node, socket_name: str, value: Any) -> None:
    sock = node.inputs.get(socket_name)
    if sock is None:
        raise BridgeProtocolError("NOT_SUPPORTED", f"Socket '{socket_name}' not present on node '{node.name}'.")
    sock.default_value = value


def _validate_color4(val: Any) -> tuple[float, float, float, float]:
    if not isinstance(val, list) or len(val) not in (3, 4):
        raise BridgeProtocolError("VALIDATION_ERROR", "Color must be an [R, G, B] or [R, G, B, A] list.")
    nums = [max(0.0, min(1.0, float(c))) for c in val]
    if len(nums) == 3:
        nums.append(1.0)
    return (nums[0], nums[1], nums[2], nums[3])


def op_create_material(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    name = str(args.get("name", "")).strip()
    if not name or len(name) > 64:
        raise BridgeProtocolError("VALIDATION_ERROR", "Material name must be 1 to 64 characters.")
    preset = str(args.get("preset", "PRINCIPLED")).upper()
    if preset not in MATERIAL_PRESETS:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported material preset '{preset}'. Allowed: {sorted(MATERIAL_PRESETS)}.",
        )

    mat = bpy.data.materials.new(name=name)
    nt = _ensure_node_tree(mat)
    bsdf = _find_principled(nt)

    base_color = _validate_color4(args["base_color"]) if "base_color" in args else None

    if preset == "METAL":
        _set_input(bsdf, "Metallic", 1.0)
        _set_input(bsdf, "Roughness", 0.25)
        _set_input(bsdf, "Base Color", base_color or (0.75, 0.77, 0.8, 1.0))
    elif preset == "GLASS":
        _set_input(bsdf, "Transmission Weight", 1.0)
        _set_input(bsdf, "Roughness", 0.05)
        _set_input(bsdf, "IOR", 1.52)
        _set_input(bsdf, "Base Color", base_color or (0.95, 0.98, 1.0, 1.0))
    elif preset == "PLASTIC":
        _set_input(bsdf, "Metallic", 0.0)
        _set_input(bsdf, "Roughness", 0.35)
        _set_input(bsdf, "Coat Weight", 0.3)
        _set_input(bsdf, "Base Color", base_color or (0.2, 0.45, 0.8, 1.0))
    elif preset == "FABRIC":
        _set_input(bsdf, "Metallic", 0.0)
        _set_input(bsdf, "Roughness", 0.85)
        _set_input(bsdf, "Sheen Weight", 0.6)
        _set_input(bsdf, "Base Color", base_color or (0.35, 0.3, 0.28, 1.0))
    elif preset == "EMISSION":
        _set_input(bsdf, "Emission Color", base_color or (1.0, 0.85, 0.6, 1.0))
        _set_input(bsdf, "Emission Strength", 5.0)
    elif preset == "TOON":
        # Stylized cel-like setup using ShaderToRGB -> ColorRamp
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        diffuse = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.12, 0.14, 0.2, 1.0)
        ramp.color_ramp.elements[1].position = 0.45
        ramp.color_ramp.elements[1].color = base_color or (0.85, 0.4, 0.25, 1.0)
        nt.links.new(diffuse.outputs["BSDF"], s2rgb.inputs["Shader"])
        nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], out.inputs["Surface"])
    else:
        if base_color:
            _set_input(bsdf, "Base Color", base_color)

    undo_ok = push_undo(f"Create material {mat.name}")
    return {
        "created": True,
        "material_name": mat.name,
        "preset": preset,
        "undo_available": undo_ok,
    }


def op_assign_material(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    obj = get_object(args.get("object_name", ""))
    mat_name = args.get("material_name", "")
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Material '{mat_name}' was not found.")
    if not hasattr(obj.data, "materials"):
        raise BridgeProtocolError("VALIDATION_ERROR", f"Object '{obj.name}' does not support material slots.")

    slot_index = int(args.get("slot_index", 0))
    if slot_index < 0 or slot_index > 32:
        raise BridgeProtocolError("VALIDATION_ERROR", "slot_index must be between 0 and 32.")

    while len(obj.data.materials) <= slot_index:
        obj.data.materials.append(None)
    obj.data.materials[slot_index] = mat

    undo_ok = push_undo(f"Assign material {mat.name} to {obj.name}")
    return {
        "assigned": True,
        "object_name": obj.name,
        "material_name": mat.name,
        "slot_index": slot_index,
        "undo_available": undo_ok,
    }


def op_configure_principled(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    mat_name = args.get("material_name", "")
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Material '{mat_name}' not found.")
    params = args.get("params")
    if not isinstance(params, dict) or not params:
        raise BridgeProtocolError("VALIDATION_ERROR", "Provide a non-empty 'params' dict.")

    nt = _ensure_node_tree(mat)
    bsdf = _find_principled(nt)
    updated: dict[str, Any] = {}

    for key, val in params.items():
        if key not in PRINCIPLED_ALLOWLIST:
            raise BridgeProtocolError(
                "VALIDATION_ERROR",
                f"Parameter '{key}' is not allowlisted for Principled BSDF.",
            )
        socket_name, kind = PRINCIPLED_ALLOWLIST[key]
        if kind == "color4":
            parsed = _validate_color4(val)
            _set_input(bsdf, socket_name, parsed)
            updated[key] = list(parsed)
        elif kind == "float01":
            fval = float(val)
            if not (0.0 <= fval <= 1.0):
                raise BridgeProtocolError("VALIDATION_ERROR", f"'{key}' must be in [0.0, 1.0].")
            _set_input(bsdf, socket_name, fval)
            updated[key] = fval
        elif kind == "ior":
            fval = float(val)
            if not (1.0 <= fval <= 3.0):
                raise BridgeProtocolError("VALIDATION_ERROR", "'ior' must be in [1.0, 3.0].")
            _set_input(bsdf, socket_name, fval)
            updated[key] = fval
        elif kind == "nonneg":
            fval = float(val)
            if not (0.0 <= fval <= 1000.0):
                raise BridgeProtocolError("VALIDATION_ERROR", f"'{key}' must be in [0.0, 1000.0].")
            _set_input(bsdf, socket_name, fval)
            updated[key] = fval

    undo_ok = push_undo(f"Configure material {mat.name}")
    return {"material_name": mat.name, "updated": updated, "undo_available": undo_ok}


def op_connect_texture(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    mat_name = args.get("material_name", "")
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Material '{mat_name}' not found.")

    role = str(args.get("role", "BASE_COLOR")).upper()
    if role not in TEXTURE_ROLES:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported texture role '{role}'. Allowed: {sorted(TEXTURE_ROLES)}.",
        )

    img_path = validate_local_path(
        args.get("image_path", ""),
        must_exist=True,
        allowed_extensions=IMAGE_EXTENSIONS,
    )
    target_socket, default_cs = TEXTURE_ROLES[role]
    colorspace = str(args.get("colorspace") or default_cs)

    img = bpy.data.images.load(str(img_path), check_existing=True)
    try:
        img.colorspace_settings.name = colorspace
    except Exception as exc:
        raise BridgeProtocolError("VALIDATION_ERROR", f"Invalid colorspace '{colorspace}': {exc}") from exc

    nt = _ensure_node_tree(mat)
    bsdf = _find_principled(nt)
    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.image = img
    tex_node.label = role

    if role == "NORMAL":
        norm_map = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex_node.outputs["Color"], norm_map.inputs["Color"])
        nt.links.new(norm_map.outputs["Normal"], bsdf.inputs[target_socket])
    elif role == "ALPHA":
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs[target_socket])
    else:
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs[target_socket])

    undo_ok = push_undo(f"Connect {role} texture on {mat.name}")
    return {
        "connected": True,
        "material_name": mat.name,
        "role": role,
        "image_name": img.name,
        "filepath": str(img_path),
        "colorspace": img.colorspace_settings.name,
        "undo_available": undo_ok,
    }
