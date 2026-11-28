"""Pydantic v2 input schemas and canonical tool metadata for SceneSmith MCP."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EmptyArgs(_StrictModel):
    pass


class ListObjectsArgs(_StrictModel):
    type_filter: Literal["MESH", "CAMERA", "LIGHT", "CURVE", "EMPTY", "ARMATURE", "FONT"] | None = None
    collection: str | None = Field(default=None, max_length=64)
    name_contains: str | None = Field(default=None, max_length=64)
    selected_only: bool = False
    offset: int = Field(default=0, ge=0, le=10000)
    limit: int = Field(default=50, ge=1, le=200)


class ObjectNameArgs(_StrictModel):
    name: str = Field(min_length=1, max_length=64)


class CreatePrimitiveArgs(_StrictModel):
    primitive_type: Literal["CUBE", "UV_SPHERE", "ICO_SPHERE", "CYLINDER", "CONE", "PLANE", "TORUS"] = "CUBE"
    name: str | None = Field(default=None, min_length=1, max_length=64)
    size: float = Field(default=2.0, ge=0.001, le=1000.0)
    segments: int = Field(default=24, ge=3, le=128)
    location: list[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0], min_length=3, max_length=3)
    rotation_deg: list[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0], min_length=3, max_length=3)
    scale: list[float] = Field(default_factory=lambda: [1.0, 1.0, 1.0], min_length=3, max_length=3)
    collection: str | None = Field(default=None, min_length=1, max_length=64)


class DuplicateObjectArgs(_StrictModel):
    name: str = Field(min_length=1, max_length=64)
    new_name: str | None = Field(default=None, min_length=1, max_length=64)
    linked: bool = False
    offset: list[float] = Field(default_factory=lambda: [0.0, 0.0, 0.0], min_length=3, max_length=3)


class RenameObjectsArgs(_StrictModel):
    mapping: dict[str, str] = Field(min_length=1, max_length=100)
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class TransformObjectArgs(_StrictModel):
    name: str = Field(min_length=1, max_length=64)
    mode: Literal["SET", "OFFSET"] = "SET"
    space: Literal["WORLD", "LOCAL"] = "WORLD"
    location: list[float] | None = Field(default=None, min_length=3, max_length=3)
    rotation_deg: list[float] | None = Field(default=None, min_length=3, max_length=3)
    scale: list[float] | None = Field(default=None, min_length=3, max_length=3)


class OrganizeCollectionsArgs(_StrictModel):
    moves: dict[str, str] = Field(min_length=1, max_length=200)
    create_missing: bool = True
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class DeleteObjectsArgs(_StrictModel):
    names: list[str] = Field(min_length=1, max_length=100)
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class AddModifierArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    modifier_type: Literal[
        "BEVEL", "SUBSURF", "SOLIDIFY", "ARRAY", "MIRROR", "WEIGHTED_NORMAL", "BOOLEAN", "DECIMATE", "TRIANGULATE"
    ]
    modifier_name: str | None = Field(default=None, min_length=1, max_length=64)
    params: dict[str, Any] = Field(default_factory=dict)


class ConfigureModifierArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    modifier_name: str = Field(min_length=1, max_length=64)
    params: dict[str, Any] = Field(min_length=1)


class ApplyModifierArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    modifier_name: str = Field(min_length=1, max_length=64)
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class MeshNameArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)


class RecalculateNormalsArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    inside: bool = False


class MergeVerticesArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    distance: float = Field(default=0.0001, ge=0.0, le=1.0)
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class UnwrapUVsArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    mode: Literal["ANGLE_BASED", "CONFORMAL", "SMART_PROJECT", "CUBE_PROJECT"] = "SMART_PROJECT"
    island_margin: float = Field(default=0.02, ge=0.0, le=0.25)
    angle_limit_deg: float = Field(default=66.0, ge=1.0, le=89.0)
    cube_size: float = Field(default=1.0, ge=0.01, le=100.0)
    uv_layer: str | None = Field(default=None, min_length=1, max_length=64)


class PackUVsArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    margin: float = Field(default=0.02, ge=0.0, le=0.25)
    rotate: bool = True
    uv_layer: str | None = Field(default=None, min_length=1, max_length=64)


class AuditUVsArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    uv_layer: str | None = Field(default=None, min_length=1, max_length=64)


class CreateMaterialArgs(_StrictModel):
    name: str = Field(min_length=1, max_length=64)
    preset: Literal["PRINCIPLED", "METAL", "GLASS", "PLASTIC", "FABRIC", "TOON", "EMISSION"] = "PRINCIPLED"
    base_color: list[float] | None = Field(default=None, min_length=3, max_length=4)


class AssignMaterialArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    material_name: str = Field(min_length=1, max_length=64)
    slot_index: int = Field(default=0, ge=0, le=32)


class ConfigurePrincipledArgs(_StrictModel):
    material_name: str = Field(min_length=1, max_length=64)
    params: dict[str, Any] = Field(min_length=1)


class ConnectTextureArgs(_StrictModel):
    material_name: str = Field(min_length=1, max_length=64)
    image_path: str = Field(min_length=1, max_length=512)
    role: Literal["BASE_COLOR", "ROUGHNESS", "METALLIC", "NORMAL", "EMISSION", "ALPHA"] = "BASE_COLOR"
    colorspace: str | None = Field(default=None, max_length=64)


class InspectNodeTreeArgs(_StrictModel):
    target_type: Literal["MATERIAL", "GEOMETRY_MODIFIER", "NODE_GROUP"] = "MATERIAL"
    target_name: str = Field(min_length=1, max_length=64)
    modifier_name: str | None = Field(default=None, min_length=1, max_length=64)


class CreateNodeGroupArgs(_StrictModel):
    template: Literal["PBR_COLOR_VARIANT", "SIMPLE_SCATTER_GN", "CURVE_TUBE_GN", "PROCEDURAL_GRID_GN"]
    name: str | None = Field(default=None, min_length=1, max_length=64)
    attach_to_object: str | None = Field(default=None, min_length=1, max_length=64)


class CreateCameraArgs(_StrictModel):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    camera_type: Literal["PERSP", "ORTHO"] = "PERSP"
    lens: float = Field(default=50.0, ge=5.0, le=500.0)
    ortho_scale: float = Field(default=6.0, ge=0.1, le=1000.0)
    location: list[float] = Field(default_factory=lambda: [4.0, -4.0, 3.0], min_length=3, max_length=3)
    target_location: list[float] | None = Field(default=None, min_length=3, max_length=3)
    target_object: str | None = Field(default=None, min_length=1, max_length=64)
    rotation_deg: list[float] | None = Field(default=None, min_length=3, max_length=3)
    set_active: bool = True
    use_dof: bool = False
    fstop: float = Field(default=2.8, ge=0.5, le=64.0)
    focus_distance: float | None = Field(default=None, ge=0.05, le=10000.0)
    add_track_constraint: bool = False
    collection: str | None = Field(default=None, min_length=1, max_length=64)


class CreateLightArgs(_StrictModel):
    light_type: Literal["POINT", "SUN", "SPOT", "AREA"] = "AREA"
    name: str | None = Field(default=None, min_length=1, max_length=64)
    energy: float = Field(default=100.0, ge=0.0, le=100000.0)
    color: list[float] = Field(default_factory=lambda: [1.0, 1.0, 1.0], min_length=3, max_length=3)
    size: float = Field(default=1.0, ge=0.0, le=100.0)
    angle_deg: float = Field(default=1.0, ge=0.1, le=45.0)
    location: list[float] = Field(default_factory=lambda: [3.0, -3.0, 4.0], min_length=3, max_length=3)
    target_location: list[float] | None = Field(default=None, min_length=3, max_length=3)
    rotation_deg: list[float] | None = Field(default=None, min_length=3, max_length=3)
    collection: str | None = Field(default=None, min_length=1, max_length=64)


class SetActiveCameraArgs(_StrictModel):
    camera_name: str = Field(min_length=1, max_length=64)


class ConfigureRenderArgs(_StrictModel):
    engine: str | None = Field(default=None, max_length=32)
    resolution_x: int | None = Field(default=None, ge=64, le=8192)
    resolution_y: int | None = Field(default=None, ge=64, le=8192)
    resolution_percentage: int | None = Field(default=None, ge=10, le=200)
    samples: int | None = Field(default=None, ge=1, le=4096)
    use_denoising: bool | None = None
    film_transparent: bool | None = None
    view_transform: str | None = Field(default=None, max_length=64)
    look: str | None = Field(default=None, max_length=64)
    exposure: float | None = Field(default=None, ge=-10.0, le=10.0)
    file_format: Literal["PNG", "JPEG", "OPEN_EXR", "TIFF"] | None = None
    color_mode: Literal["BW", "RGB", "RGBA"] | None = None
    output_path: str | None = Field(default=None, min_length=1, max_length=512)


class RenderSceneArgs(_StrictModel):
    output_path: str | None = Field(default=None, min_length=1, max_length=512)
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class KeyframePoint(_StrictModel):
    model_config = ConfigDict(extra="forbid")
    frame: int = Field(ge=-10000, le=100000)
    value: list[float] = Field(min_length=3, max_length=3)


class SetKeyframesArgs(_StrictModel):
    object_name: str = Field(min_length=1, max_length=64)
    channel: Literal["location", "rotation_euler", "scale"] = "location"
    keyframes: list[KeyframePoint] = Field(min_length=1, max_length=100)
    interpolation: Literal["BEZIER", "LINEAR", "CONSTANT"] = "BEZIER"


class SetFrameRangeArgs(_StrictModel):
    frame_start: int = Field(ge=0, le=100000)
    frame_end: int = Field(ge=1, le=100000)
    frame_step: int = Field(default=1, ge=1, le=100)
    frame_current: int | None = Field(default=None, ge=0, le=100000)
    fps: int | None = Field(default=None, ge=1, le=240)

    @field_validator("frame_end")
    @classmethod
    def _check_end(cls, v: int, info: Any) -> int:
        start = info.data.get("frame_start", 0)
        if v <= start:
            raise ValueError("frame_end must be greater than frame_start")
        return v


class ExportAssetArgs(_StrictModel):
    format: Literal["GLB", "GLTF", "FBX", "STL", "USD"] = "GLB"
    filepath: str = Field(min_length=1, max_length=512)
    object_names: list[str] | None = Field(default=None, min_length=1, max_length=200)
    apply_modifiers: bool = True
    global_scale: float = Field(default=1.0, ge=0.001, le=1000.0)
    overwrite: bool = False
    preview_only: bool = False
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class SaveCheckpointArgs(_StrictModel):
    filepath: str = Field(min_length=1, max_length=512)
    overwrite: bool = False
    confirm_token: str | None = Field(default=None, min_length=8, max_length=128)


class ValidateSceneArgs(_StrictModel):
    profile: Literal["GENERAL", "GAME_EXPORT", "PRINT_3D", "RENDER_READY", "HANDOFF"] = "GENERAL"


TOOL_CATALOG: tuple[str, ...] = (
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
)
