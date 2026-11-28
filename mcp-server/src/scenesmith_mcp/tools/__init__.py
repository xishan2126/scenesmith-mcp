"""Registration of all 39 typed SceneSmith MCP tools."""

from __future__ import annotations

from typing import Any, Literal

from mcp.server.mcpserver import MCPServer
from pydantic import ValidationError

from ..bridge_client import BlenderBridgeClient, BridgeClientError
from ..schemas import (
    AddModifierArgs,
    ApplyModifierArgs,
    AssignMaterialArgs,
    AuditUVsArgs,
    ConfigureModifierArgs,
    ConfigurePrincipledArgs,
    ConfigureRenderArgs,
    ConnectTextureArgs,
    CreateCameraArgs,
    CreateLightArgs,
    CreateMaterialArgs,
    CreateNodeGroupArgs,
    CreatePrimitiveArgs,
    DeleteObjectsArgs,
    DuplicateObjectArgs,
    ExportAssetArgs,
    InspectNodeTreeArgs,
    ListObjectsArgs,
    MergeVerticesArgs,
    MeshNameArgs,
    ObjectNameArgs,
    OrganizeCollectionsArgs,
    PackUVsArgs,
    RecalculateNormalsArgs,
    RenameObjectsArgs,
    RenderSceneArgs,
    SaveCheckpointArgs,
    SetActiveCameraArgs,
    SetFrameRangeArgs,
    SetKeyframesArgs,
    TransformObjectArgs,
    UnwrapUVsArgs,
    ValidateSceneArgs,
)


async def _run_op(
    client: BlenderBridgeClient,
    operation: str,
    schema_cls: type | None,
    raw_args: dict[str, Any],
    *,
    timeout: float | None = None,
) -> dict[str, Any]:
    try:
        if schema_cls is not None:
            validated = schema_cls.model_validate(raw_args)
            payload = validated.model_dump(exclude_none=True)
        else:
            payload = raw_args
        return await client.call(operation, payload, timeout=timeout)
    except ValidationError as exc:
        return {
            "ok": False,
            "error": {
                "code": "SCHEMA_VALIDATION_ERROR",
                "message": "Invalid tool arguments.",
                "details": exc.errors(include_url=False),
            },
        }
    except BridgeClientError as exc:
        return exc.to_dict()


def register_tools(server: MCPServer, client: BlenderBridgeClient) -> None:
    """Register all 39 typed SceneSmith tools onto the MCPServer."""

    @server.tool(name="scenesmith.ping")
    async def ping() -> dict[str, Any]:
        """Verify bridge connectivity, add-on status, protocol version, and Blender version."""
        return await _run_op(client, "ping", None, {})

    @server.tool(name="scenesmith.get_capabilities")
    async def get_capabilities() -> dict[str, Any]:
        """Return supported operations, category gates, render engines, and unsupported areas."""
        return await _run_op(client, "get_capabilities", None, {})

    @server.tool(name="scenesmith.get_scene_summary")
    async def get_scene_summary() -> dict[str, Any]:
        """Return scene name, object/collection counts, camera, render engine, frame range, units, and warnings."""
        return await _run_op(client, "get_scene_summary", None, {})

    @server.tool(name="scenesmith.list_objects")
    async def list_objects(
        type_filter: Literal["MESH", "CAMERA", "LIGHT", "CURVE", "EMPTY", "ARMATURE", "FONT"] | None = None,
        collection: str | None = None,
        name_contains: str | None = None,
        selected_only: bool = False,
        offset: int = 0,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Return a paginated, filterable object summary from the active Blender scene."""
        return await _run_op(
            client,
            "list_objects",
            ListObjectsArgs,
            {
                "type_filter": type_filter,
                "collection": collection,
                "name_contains": name_contains,
                "selected_only": selected_only,
                "offset": offset,
                "limit": limit,
            },
        )

    @server.tool(name="scenesmith.inspect_object")
    async def inspect_object(name: str) -> dict[str, Any]:
        """Return transforms, dimensions, data type, modifiers, materials, visibility, and mesh stats."""
        return await _run_op(client, "inspect_object", ObjectNameArgs, {"name": name})

    @server.tool(name="scenesmith.inspect_collections")
    async def inspect_collections() -> dict[str, Any]:
        """Return collection hierarchy and object membership."""
        return await _run_op(client, "inspect_collections", None, {})

    @server.tool(name="scenesmith.get_project_dependencies")
    async def get_project_dependencies() -> dict[str, Any]:
        """Return external image, font, and library path references without uploading file contents."""
        return await _run_op(client, "get_project_dependencies", None, {})

    @server.tool(name="scenesmith.create_primitive")
    async def create_primitive(
        primitive_type: Literal["CUBE", "UV_SPHERE", "ICO_SPHERE", "CYLINDER", "CONE", "PLANE", "TORUS"] = "CUBE",
        name: str | None = None,
        size: float = 2.0,
        segments: int = 24,
        location: list[float] | None = None,
        rotation_deg: list[float] | None = None,
        scale: list[float] | None = None,
        collection: str | None = None,
    ) -> dict[str, Any]:
        """Create a validated mesh primitive with explicit dimensions, name, and collection."""
        raw: dict[str, Any] = {
            "primitive_type": primitive_type,
            "size": size,
            "segments": segments,
        }
        if name is not None:
            raw["name"] = name
        if location is not None:
            raw["location"] = location
        if rotation_deg is not None:
            raw["rotation_deg"] = rotation_deg
        if scale is not None:
            raw["scale"] = scale
        if collection is not None:
            raw["collection"] = collection
        return await _run_op(client, "create_primitive", CreatePrimitiveArgs, raw)

    @server.tool(name="scenesmith.duplicate_object")
    async def duplicate_object(
        name: str,
        new_name: str | None = None,
        linked: bool = False,
        offset: list[float] | None = None,
    ) -> dict[str, Any]:
        """Duplicate an object with explicit linked/unlinked data choice and optional offset."""
        raw: dict[str, Any] = {"name": name, "linked": linked}
        if new_name is not None:
            raw["new_name"] = new_name
        if offset is not None:
            raw["offset"] = offset
        return await _run_op(client, "duplicate_object", DuplicateObjectArgs, raw)

    @server.tool(name="scenesmith.rename_objects")
    async def rename_objects(mapping: dict[str, str], confirm_token: str | None = None) -> dict[str, Any]:
        """Rename a bounded list of objects using a deterministic mapping (dry-run then confirm_token)."""
        return await _run_op(
            client,
            "rename_objects",
            RenameObjectsArgs,
            {"mapping": mapping, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.transform_object")
    async def transform_object(
        name: str,
        mode: Literal["SET", "OFFSET"] = "SET",
        space: Literal["WORLD", "LOCAL"] = "WORLD",
        location: list[float] | None = None,
        rotation_deg: list[float] | None = None,
        scale: list[float] | None = None,
    ) -> dict[str, Any]:
        """Set or offset location, rotation (degrees), and scale in WORLD or LOCAL coordinate space."""
        return await _run_op(
            client,
            "transform_object",
            TransformObjectArgs,
            {
                "name": name,
                "mode": mode,
                "space": space,
                "location": location,
                "rotation_deg": rotation_deg,
                "scale": scale,
            },
        )

    @server.tool(name="scenesmith.organize_collections")
    async def organize_collections(
        moves: dict[str, str],
        create_missing: bool = True,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Move objects into collections using a previewable mapping (dry-run then confirm_token)."""
        return await _run_op(
            client,
            "organize_collections",
            OrganizeCollectionsArgs,
            {"moves": moves, "create_missing": create_missing, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.delete_objects")
    async def delete_objects(names: list[str], confirm_token: str | None = None) -> dict[str, Any]:
        """Delete objects only after dry-run preview and state-bound confirmation token."""
        return await _run_op(
            client,
            "delete_objects",
            DeleteObjectsArgs,
            {"names": names, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.add_modifier")
    async def add_modifier(
        object_name: str,
        modifier_type: Literal[
            "BEVEL", "SUBSURF", "SOLIDIFY", "ARRAY", "MIRROR", "WEIGHTED_NORMAL", "BOOLEAN", "DECIMATE", "TRIANGULATE"
        ],
        modifier_name: str | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Add an allowlisted modifier with validated typed parameters."""
        return await _run_op(
            client,
            "add_modifier",
            AddModifierArgs,
            {
                "object_name": object_name,
                "modifier_type": modifier_type,
                "modifier_name": modifier_name,
                "params": params or {},
            },
        )

    @server.tool(name="scenesmith.configure_modifier")
    async def configure_modifier(
        object_name: str,
        modifier_name: str,
        params: dict[str, Any],
    ) -> dict[str, Any]:
        """Update allowlisted typed parameters on an existing modifier."""
        return await _run_op(
            client,
            "configure_modifier",
            ConfigureModifierArgs,
            {"object_name": object_name, "modifier_name": modifier_name, "params": params},
        )

    @server.tool(name="scenesmith.apply_modifier")
    async def apply_modifier(
        object_name: str,
        modifier_name: str,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Apply a named modifier only after impact preview and confirmation token."""
        return await _run_op(
            client,
            "apply_modifier",
            ApplyModifierArgs,
            {"object_name": object_name, "modifier_name": modifier_name, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.audit_mesh")
    async def audit_mesh(object_name: str) -> dict[str, Any]:
        """Report non-manifold edges, degenerates, disconnected islands, and topology stats."""
        return await _run_op(client, "audit_mesh", MeshNameArgs, {"object_name": object_name})

    @server.tool(name="scenesmith.recalculate_normals")
    async def recalculate_normals(object_name: str, inside: bool = False) -> dict[str, Any]:
        """Recalculate face normals on a mesh object and return face count summary."""
        return await _run_op(
            client,
            "recalculate_normals",
            RecalculateNormalsArgs,
            {"object_name": object_name, "inside": inside},
        )

    @server.tool(name="scenesmith.merge_vertices")
    async def merge_vertices(
        object_name: str,
        distance: float = 0.0001,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Merge vertices by distance threshold; dry-run reports merge count before commit."""
        return await _run_op(
            client,
            "merge_vertices",
            MergeVerticesArgs,
            {"object_name": object_name, "distance": distance, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.unwrap_uvs")
    async def unwrap_uvs(
        object_name: str,
        mode: Literal["ANGLE_BASED", "CONFORMAL", "SMART_PROJECT", "CUBE_PROJECT"] = "SMART_PROJECT",
        island_margin: float = 0.02,
        angle_limit_deg: float = 66.0,
        cube_size: float = 1.0,
        uv_layer: str | None = None,
    ) -> dict[str, Any]:
        """Unwrap object UVs using a supported unwrap mode and margin settings."""
        return await _run_op(
            client,
            "unwrap_uvs",
            UnwrapUVsArgs,
            {
                "object_name": object_name,
                "mode": mode,
                "island_margin": island_margin,
                "angle_limit_deg": angle_limit_deg,
                "cube_size": cube_size,
                "uv_layer": uv_layer,
            },
        )

    @server.tool(name="scenesmith.pack_uvs")
    async def pack_uvs(
        object_name: str,
        margin: float = 0.02,
        rotate: bool = True,
        uv_layer: str | None = None,
    ) -> dict[str, Any]:
        """Pack UV islands into the unit tile with explicit margin and rotation options."""
        return await _run_op(
            client,
            "pack_uvs",
            PackUVsArgs,
            {"object_name": object_name, "margin": margin, "rotate": rotate, "uv_layer": uv_layer},
        )

    @server.tool(name="scenesmith.audit_uvs")
    async def audit_uvs(object_name: str, uv_layer: str | None = None) -> dict[str, Any]:
        """Audit UV layers for missing UVs, out-of-bounds loops, overlaps, and density variation."""
        return await _run_op(
            client,
            "audit_uvs",
            AuditUVsArgs,
            {"object_name": object_name, "uv_layer": uv_layer},
        )

    @server.tool(name="scenesmith.create_material")
    async def create_material(
        name: str,
        preset: Literal["PRINCIPLED", "METAL", "GLASS", "PLASTIC", "FABRIC", "TOON", "EMISSION"] = "PRINCIPLED",
        base_color: list[float] | None = None,
    ) -> dict[str, Any]:
        """Create a named material using a supported shader preset."""
        return await _run_op(
            client,
            "create_material",
            CreateMaterialArgs,
            {"name": name, "preset": preset, "base_color": base_color},
        )

    @server.tool(name="scenesmith.assign_material")
    async def assign_material(
        object_name: str,
        material_name: str,
        slot_index: int = 0,
    ) -> dict[str, Any]:
        """Assign an existing material to an object's material slot."""
        return await _run_op(
            client,
            "assign_material",
            AssignMaterialArgs,
            {"object_name": object_name, "material_name": material_name, "slot_index": slot_index},
        )

    @server.tool(name="scenesmith.configure_principled")
    async def configure_principled(material_name: str, params: dict[str, Any]) -> dict[str, Any]:
        """Configure allowlisted Principled BSDF parameters on an existing material."""
        return await _run_op(
            client,
            "configure_principled",
            ConfigurePrincipledArgs,
            {"material_name": material_name, "params": params},
        )

    @server.tool(name="scenesmith.connect_texture")
    async def connect_texture(
        material_name: str,
        image_path: str,
        role: Literal["BASE_COLOR", "ROUGHNESS", "METALLIC", "NORMAL", "EMISSION", "ALPHA"] = "BASE_COLOR",
        colorspace: str | None = None,
    ) -> dict[str, Any]:
        """Connect a validated local image file to a material shader role with color-space handling."""
        return await _run_op(
            client,
            "connect_texture",
            ConnectTextureArgs,
            {
                "material_name": material_name,
                "image_path": image_path,
                "role": role,
                "colorspace": colorspace,
            },
        )

    @server.tool(name="scenesmith.inspect_node_tree")
    async def inspect_node_tree(
        target_name: str,
        target_type: Literal["MATERIAL", "GEOMETRY_MODIFIER", "NODE_GROUP"] = "MATERIAL",
        modifier_name: str | None = None,
    ) -> dict[str, Any]:
        """Return a safe summary of shader or geometry node tree nodes, links, and output status."""
        return await _run_op(
            client,
            "inspect_node_tree",
            InspectNodeTreeArgs,
            {"target_type": target_type, "target_name": target_name, "modifier_name": modifier_name},
        )

    @server.tool(name="scenesmith.create_node_group")
    async def create_node_group(
        template: Literal["PBR_COLOR_VARIANT", "SIMPLE_SCATTER_GN", "CURVE_TUBE_GN", "PROCEDURAL_GRID_GN"],
        name: str | None = None,
        attach_to_object: str | None = None,
    ) -> dict[str, Any]:
        """Create a supported reusable shader or Geometry Nodes node-group template."""
        return await _run_op(
            client,
            "create_node_group",
            CreateNodeGroupArgs,
            {"template": template, "name": name, "attach_to_object": attach_to_object},
        )

    @server.tool(name="scenesmith.create_camera")
    async def create_camera(
        name: str | None = None,
        camera_type: Literal["PERSP", "ORTHO"] = "PERSP",
        lens: float = 50.0,
        ortho_scale: float = 6.0,
        location: list[float] | None = None,
        target_location: list[float] | None = None,
        target_object: str | None = None,
        rotation_deg: list[float] | None = None,
        set_active: bool = True,
        use_dof: bool = False,
        fstop: float = 2.8,
        focus_distance: float | None = None,
        add_track_constraint: bool = False,
        collection: str | None = None,
    ) -> dict[str, Any]:
        """Create and frame a camera from bounded lens/DOF settings and optional target."""
        raw: dict[str, Any] = {
            "camera_type": camera_type,
            "lens": lens,
            "ortho_scale": ortho_scale,
            "set_active": set_active,
            "use_dof": use_dof,
            "fstop": fstop,
            "add_track_constraint": add_track_constraint,
        }
        for key, val in [
            ("name", name),
            ("location", location),
            ("target_location", target_location),
            ("target_object", target_object),
            ("rotation_deg", rotation_deg),
            ("focus_distance", focus_distance),
            ("collection", collection),
        ]:
            if val is not None:
                raw[key] = val
        return await _run_op(client, "create_camera", CreateCameraArgs, raw)

    @server.tool(name="scenesmith.create_light")
    async def create_light(
        light_type: Literal["POINT", "SUN", "SPOT", "AREA"] = "AREA",
        name: str | None = None,
        energy: float = 100.0,
        color: list[float] | None = None,
        size: float = 1.0,
        angle_deg: float = 1.0,
        location: list[float] | None = None,
        target_location: list[float] | None = None,
        rotation_deg: list[float] | None = None,
        collection: str | None = None,
    ) -> dict[str, Any]:
        """Create a supported light type with bounded energy, size/angle, color, and transform."""
        raw: dict[str, Any] = {
            "light_type": light_type,
            "energy": energy,
            "size": size,
            "angle_deg": angle_deg,
        }
        for key, val in [
            ("name", name),
            ("color", color),
            ("location", location),
            ("target_location", target_location),
            ("rotation_deg", rotation_deg),
            ("collection", collection),
        ]:
            if val is not None:
                raw[key] = val
        return await _run_op(client, "create_light", CreateLightArgs, raw)

    @server.tool(name="scenesmith.set_active_camera")
    async def set_active_camera(camera_name: str) -> dict[str, Any]:
        """Set the active scene camera after validating the target camera object."""
        return await _run_op(client, "set_active_camera", SetActiveCameraArgs, {"camera_name": camera_name})

    @server.tool(name="scenesmith.configure_render")
    async def configure_render(
        engine: str | None = None,
        resolution_x: int | None = None,
        resolution_y: int | None = None,
        resolution_percentage: int | None = None,
        samples: int | None = None,
        use_denoising: bool | None = None,
        film_transparent: bool | None = None,
        view_transform: str | None = None,
        look: str | None = None,
        exposure: float | None = None,
        file_format: Literal["PNG", "JPEG", "OPEN_EXR", "TIFF"] | None = None,
        color_mode: Literal["BW", "RGB", "RGBA"] | None = None,
        output_path: str | None = None,
    ) -> dict[str, Any]:
        """Set allowlisted render engine, resolution, samples, color management, and output settings."""
        raw = {
            k: v
            for k, v in {
                "engine": engine,
                "resolution_x": resolution_x,
                "resolution_y": resolution_y,
                "resolution_percentage": resolution_percentage,
                "samples": samples,
                "use_denoising": use_denoising,
                "film_transparent": film_transparent,
                "view_transform": view_transform,
                "look": look,
                "exposure": exposure,
                "file_format": file_format,
                "color_mode": color_mode,
                "output_path": output_path,
            }.items()
            if v is not None
        }
        return await _run_op(client, "configure_render", ConfigureRenderArgs, raw)

    @server.tool(name="scenesmith.render_scene")
    async def render_scene(
        output_path: str | None = None,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Preview render settings/cost and run a confirmed still render with output verification."""
        return await _run_op(
            client,
            "render_scene",
            RenderSceneArgs,
            {"output_path": output_path, "confirm_token": confirm_token},
            timeout=120.0,
        )

    @server.tool(name="scenesmith.get_render_status")
    async def get_render_status() -> dict[str, Any]:
        """Return last render status, output file existence/size verification, and active settings."""
        return await _run_op(client, "get_render_status", None, {})

    @server.tool(name="scenesmith.set_keyframes")
    async def set_keyframes(
        object_name: str,
        keyframes: list[dict[str, Any]],
        channel: Literal["location", "rotation_euler", "scale"] = "location",
        interpolation: Literal["BEZIER", "LINEAR", "CONSTANT"] = "BEZIER",
    ) -> dict[str, Any]:
        """Create keyframes for a bounded set of supported transform channels."""
        return await _run_op(
            client,
            "set_keyframes",
            SetKeyframesArgs,
            {
                "object_name": object_name,
                "channel": channel,
                "keyframes": keyframes,
                "interpolation": interpolation,
            },
        )

    @server.tool(name="scenesmith.set_frame_range")
    async def set_frame_range(
        frame_start: int,
        frame_end: int,
        frame_step: int = 1,
        frame_current: int | None = None,
        fps: int | None = None,
    ) -> dict[str, Any]:
        """Set validated scene frame_start, frame_end, frame_step, and optional fps."""
        return await _run_op(
            client,
            "set_frame_range",
            SetFrameRangeArgs,
            {
                "frame_start": frame_start,
                "frame_end": frame_end,
                "frame_step": frame_step,
                "frame_current": frame_current,
                "fps": fps,
            },
        )

    @server.tool(name="scenesmith.export_asset")
    async def export_asset(
        filepath: str,
        format: Literal["GLB", "GLTF", "FBX", "STL", "USD"] = "GLB",
        object_names: list[str] | None = None,
        apply_modifiers: bool = True,
        global_scale: float = 1.0,
        overwrite: bool = False,
        preview_only: bool = False,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Preview and export GLB/GLTF/FBX/STL/USD with validated local path and post-export verification."""
        return await _run_op(
            client,
            "export_asset",
            ExportAssetArgs,
            {
                "format": format,
                "filepath": filepath,
                "object_names": object_names,
                "apply_modifiers": apply_modifiers,
                "global_scale": global_scale,
                "overwrite": overwrite,
                "preview_only": preview_only,
                "confirm_token": confirm_token,
            },
            timeout=60.0,
        )

    @server.tool(name="scenesmith.save_checkpoint")
    async def save_checkpoint(
        filepath: str,
        overwrite: bool = False,
        confirm_token: str | None = None,
    ) -> dict[str, Any]:
        """Save a versioned .blend checkpoint to a validated local path without silent overwrites."""
        return await _run_op(
            client,
            "save_checkpoint",
            SaveCheckpointArgs,
            {"filepath": filepath, "overwrite": overwrite, "confirm_token": confirm_token},
        )

    @server.tool(name="scenesmith.validate_scene")
    async def validate_scene(
        profile: Literal["GENERAL", "GAME_EXPORT", "PRINT_3D", "RENDER_READY", "HANDOFF"] = "GENERAL",
    ) -> dict[str, Any]:
        """Run a configurable preflight check returning pass/warn/fail findings."""
        return await _run_op(client, "validate_scene", ValidateSceneArgs, {"profile": profile})
