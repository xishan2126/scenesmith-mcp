"""Node tree inspection and reusable shader/geometry node-group templates."""

from __future__ import annotations

from typing import Any

import bpy

from ..bridge.protocol import BridgeProtocolError
from ._helpers import check_not_busy, get_object, push_undo

NODE_GROUP_TEMPLATES = {
    "PBR_COLOR_VARIANT",
    "SIMPLE_SCATTER_GN",
    "CURVE_TUBE_GN",
    "PROCEDURAL_GRID_GN",
}


def op_inspect_node_tree(args: dict[str, Any]) -> dict[str, Any]:
    target_type = str(args.get("target_type", "MATERIAL")).upper()
    target_name = str(args.get("target_name", ""))

    if target_type == "MATERIAL":
        mat = bpy.data.materials.get(target_name)
        if mat is None:
            raise BridgeProtocolError("VALIDATION_ERROR", f"Material '{target_name}' not found.")
        nt = getattr(mat, "node_tree", None)
        if nt is None:
            return {"target_type": "MATERIAL", "target_name": mat.name, "has_node_tree": False, "nodes": [], "links": []}
    elif target_type == "GEOMETRY_MODIFIER":
        obj = get_object(target_name)
        mod_name = args.get("modifier_name")
        mod = obj.modifiers.get(mod_name) if mod_name else next((m for m in obj.modifiers if m.type == "NODES"), None)
        if mod is None or mod.type != "NODES" or mod.node_group is None:
            raise BridgeProtocolError("VALIDATION_ERROR", f"No Geometry Nodes modifier with node_group found on '{obj.name}'.")
        nt = mod.node_group
    elif target_type == "NODE_GROUP":
        nt = bpy.data.node_groups.get(target_name)
        if nt is None:
            raise BridgeProtocolError("VALIDATION_ERROR", f"Node group '{target_name}' not found.")
    else:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            "target_type must be 'MATERIAL', 'GEOMETRY_MODIFIER', or 'NODE_GROUP'.",
        )

    nodes = [
        {
            "name": n.name,
            "type": n.type,
            "label": n.label or None,
            "unlinked_inputs": [i.name for i in n.inputs if not i.is_linked],
        }
        for n in nt.nodes
    ]
    links = [
        {
            "from_node": link.from_node.name,
            "from_socket": link.from_socket.name,
            "to_node": link.to_node.name,
            "to_socket": link.to_socket.name,
        }
        for link in nt.links
    ]
    outputs_connected = any(
        link.to_node.type in {"OUTPUT_MATERIAL", "GROUP_OUTPUT"} for link in nt.links
    )
    return {
        "target_type": target_type,
        "target_name": target_name,
        "tree_name": nt.name,
        "has_node_tree": True,
        "node_count": len(nodes),
        "link_count": len(links),
        "output_connected": outputs_connected,
        "nodes": nodes[:100],
        "links": links[:150],
    }


def op_create_node_group(args: dict[str, Any]) -> dict[str, Any]:
    check_not_busy()
    template = str(args.get("template", "")).upper()
    if template not in NODE_GROUP_TEMPLATES:
        raise BridgeProtocolError(
            "VALIDATION_ERROR",
            f"Unsupported node-group template '{template}'. Allowed: {sorted(NODE_GROUP_TEMPLATES)}.",
        )
    name = str(args.get("name") or f"SM_{template.title()}")[:64]

    if template == "PBR_COLOR_VARIANT":
        ng = bpy.data.node_groups.new(name=name, type="ShaderNodeTree")
        ng.interface.new_socket(name="Tint", in_out="INPUT", socket_type="NodeSocketColor")
        ng.interface.new_socket(name="Mix Factor", in_out="INPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket(name="Roughness", in_out="INPUT", socket_type="NodeSocketFloat")
        ng.interface.new_socket(name="BSDF", in_out="OUTPUT", socket_type="NodeSocketShader")

        gin = ng.nodes.new("NodeGroupInput")
        gout = ng.nodes.new("NodeGroupOutput")
        bsdf = ng.nodes.new("ShaderNodeBsdfPrincipled")
        mix = ng.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        ng.links.new(gin.outputs["Mix Factor"], mix.inputs["Factor"])
        ng.links.new(gin.outputs["Tint"], mix.inputs["B"])
        ng.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        ng.links.new(gin.outputs["Roughness"], bsdf.inputs["Roughness"])
        ng.links.new(bsdf.outputs["BSDF"], gout.inputs["BSDF"])
    else:
        ng = bpy.data.node_groups.new(name=name, type="GeometryNodeTree")
        ng.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        gin = ng.nodes.new("NodeGroupInput")
        gout = ng.nodes.new("NodeGroupOutput")

        if template == "SIMPLE_SCATTER_GN":
            ng.interface.new_socket(name="Density", in_out="INPUT", socket_type="NodeSocketFloat")
            ng.interface.new_socket(name="Seed", in_out="INPUT", socket_type="NodeSocketInt")
            distrib = ng.nodes.new("GeometryNodeDistributePointsOnFaces")
            inst = ng.nodes.new("GeometryNodeInstanceOnPoints")
            cube = ng.nodes.new("GeometryNodeMeshCube")
            cube.inputs["Size"].default_value = (0.15, 0.15, 0.15)
            join = ng.nodes.new("GeometryNodeJoinGeometry")
            ng.links.new(gin.outputs["Geometry"], distrib.inputs["Mesh"])
            ng.links.new(gin.outputs["Density"], distrib.inputs["Density"])
            ng.links.new(gin.outputs["Seed"], distrib.inputs["Seed"])
            ng.links.new(distrib.outputs["Points"], inst.inputs["Points"])
            ng.links.new(cube.outputs["Mesh"], inst.inputs["Instance"])
            ng.links.new(gin.outputs["Geometry"], join.inputs["Geometry"])
            ng.links.new(inst.outputs["Instances"], join.inputs["Geometry"])
            ng.links.new(join.outputs["Geometry"], gout.inputs["Geometry"])
        elif template == "CURVE_TUBE_GN":
            ng.interface.new_socket(name="Radius", in_out="INPUT", socket_type="NodeSocketFloat")
            c2m = ng.nodes.new("GeometryNodeCurveToMesh")
            circle = ng.nodes.new("GeometryNodeCurvePrimitiveCircle")
            circle.inputs["Resolution"].default_value = 16
            ng.links.new(gin.outputs["Radius"], circle.inputs["Radius"])
            ng.links.new(gin.outputs["Geometry"], c2m.inputs["Curve"])
            ng.links.new(circle.outputs["Curve"], c2m.inputs["Profile Curve"])
            ng.links.new(c2m.outputs["Mesh"], gout.inputs["Geometry"])
        elif template == "PROCEDURAL_GRID_GN":
            ng.interface.new_socket(name="Size X", in_out="INPUT", socket_type="NodeSocketFloat")
            ng.interface.new_socket(name="Size Y", in_out="INPUT", socket_type="NodeSocketFloat")
            ng.interface.new_socket(name="Vertices X", in_out="INPUT", socket_type="NodeSocketInt")
            ng.interface.new_socket(name="Vertices Y", in_out="INPUT", socket_type="NodeSocketInt")
            grid = ng.nodes.new("GeometryNodeMeshGrid")
            ng.links.new(gin.outputs["Size X"], grid.inputs["Size X"])
            ng.links.new(gin.outputs["Size Y"], grid.inputs["Size Y"])
            ng.links.new(gin.outputs["Vertices X"], grid.inputs["Vertices X"])
            ng.links.new(gin.outputs["Vertices Y"], grid.inputs["Vertices Y"])
            ng.links.new(grid.outputs["Mesh"], gout.inputs["Geometry"])

    attach_to = args.get("attach_to_object")
    attached_modifier = None
    if attach_to and ng.bl_idname == "GeometryNodeTree":
        obj = get_object(attach_to)
        mod = obj.modifiers.new(name=ng.name, type="NODES")
        mod.node_group = ng
        attached_modifier = mod.name

    undo_ok = push_undo(f"Create node group {ng.name}")
    return {
        "created": True,
        "node_group_name": ng.name,
        "template": template,
        "tree_type": ng.bl_idname,
        "attached_modifier": attached_modifier,
        "undo_available": undo_ok,
    }
