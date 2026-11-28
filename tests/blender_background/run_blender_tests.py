"""Headless Blender 5.2 integration test suite executed via `blender --background`."""

from __future__ import annotations

import json
import os
import socket
import sys
import tempfile
import time
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "addon"))

import scenesmith_mcp  # noqa: E402
from scenesmith_mcp.bridge import get_bridge_status, start_bridge  # noqa: E402
from scenesmith_mcp.bridge.auth import read_connection_descriptor  # noqa: E402
from scenesmith_mcp.bridge.protocol import PROTOCOL_VERSION, BridgeProtocolError, encode_message  # noqa: E402
from scenesmith_mcp.bridge.timer import _STATE  # noqa: E402
from scenesmith_mcp.operations import dispatch_operation  # noqa: E402


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def run_all_tests() -> None:
    with tempfile.TemporaryDirectory(prefix="scenesmith_blender_test_") as tmp:
        tmp_dir = Path(tmp)
        os.environ["SCENESMITH_CONFIG_DIR"] = str(tmp_dir / "cfg")

        # 1. Clean register / unregister / re-register idempotency
        scenesmith_mcp.register()
        scenesmith_mcp.unregister()
        scenesmith_mcp.register()

        # 2. Start bridge and test real loopback socket polling on main thread
        status = start_bridge()
        assert_true(status["running"] is True, "Bridge should be running")
        desc = read_connection_descriptor()
        assert_true(desc is not None and desc["port"] == status["port"], "Descriptor mismatch")

        with socket.create_connection((desc["host"], desc["port"]), timeout=3.0) as sock:
            req = encode_message(
                {
                    "protocol_version": PROTOCOL_VERSION,
                    "request_id": "blender-bg-ping",
                    "token": desc["token"],
                    "operation": "ping",
                    "args": {},
                    "timestamp": time.time(),
                }
            )
            sock.sendall(req)
            for _ in range(10):
                _STATE.server.poll_once(dispatch_operation)
                time.sleep(0.01)
            resp = json.loads(sock.recv(8192).decode("utf-8").strip())
            assert_true(resp["ok"] is True and resp["result"]["ok"] is True, f"Ping failed: {resp}")

        # 3. Verify empty scene summary + capabilities
        caps = dispatch_operation("get_capabilities", {})
        assert_true(caps["arbitrary_python_execution"] is False, "Arbitrary execution must be false")
        assert_true(len(caps["supported_operations"]) == 39, f"Expected 39 ops, got {len(caps['supported_operations'])}")

        # Security: unknown/eval operation rejected
        try:
            dispatch_operation("exec_python", {"code": "print(1)"})
            raise AssertionError("Unknown operation should fail")
        except BridgeProtocolError as exc:
            assert_true(exc.code == "UNKNOWN_OPERATION", f"Unexpected error code: {exc.code}")

        # 4. Reset to clean empty factory scene and test full workflow
        bpy.ops.wm.read_factory_settings(use_empty=True)

        empty_summary = dispatch_operation("get_scene_summary", {})
        assert_true(empty_summary["object_count"] == 0, "Expected empty scene")

        # Create primitives
        cube = dispatch_operation(
            "create_primitive",
            {"primitive_type": "CUBE", "name": "HeroCube", "size": 2.0, "location": [0.0, 0.0, 1.0]},
        )
        assert_true(cube["name"] == "HeroCube" and cube["vertices"] == 8, f"Unexpected cube: {cube}")

        torus = dispatch_operation(
            "create_primitive",
            {"primitive_type": "TORUS", "name": "AccentTorus", "size": 1.5, "collection": "Props"},
        )
        assert_true(torus["collection"] == "Props", "Expected Props collection")

        # Duplicate & transform
        dup = dispatch_operation("duplicate_object", {"name": "HeroCube", "new_name": "HeroCube_Dup", "offset": [3.0, 0.0, 0.0]})
        assert_true(dup["name"] == "HeroCube_Dup", "Duplicate failed")
        tr = dispatch_operation("transform_object", {"name": "HeroCube_Dup", "mode": "OFFSET", "location": [0.0, 1.0, 0.0]})
        assert_true(abs(tr["location"][1] - 1.0) < 1e-4, f"Transform offset failed: {tr}")

        # Modifiers: add, configure, dry-run apply -> confirm
        mod = dispatch_operation(
            "add_modifier",
            {"object_name": "HeroCube", "modifier_type": "BEVEL", "params": {"width": 0.05, "segments": 2}},
        )
        dispatch_operation(
            "configure_modifier",
            {"object_name": "HeroCube", "modifier_name": mod["modifier_name"], "params": {"segments": 3}},
        )
        apply_dry = dispatch_operation(
            "apply_modifier",
            {"object_name": "HeroCube", "modifier_name": mod["modifier_name"]},
        )
        assert_true(apply_dry["requires_confirmation"] is True, "apply_modifier must dry-run")
        apply_ok = dispatch_operation(
            "apply_modifier",
            {
                "object_name": "HeroCube",
                "modifier_name": mod["modifier_name"],
                "confirm_token": apply_dry["confirm_token"],
            },
        )
        assert_true(apply_ok["applied"] is True and apply_ok["after_vertices"] > 8, "Bevel apply failed")

        # Mesh audit, normals, merge vertices (dry-run -> confirm)
        mesh_audit = dispatch_operation("audit_mesh", {"object_name": "HeroCube"})
        assert_true(mesh_audit["watertight"] is True, f"HeroCube should be watertight: {mesh_audit}")
        dispatch_operation("recalculate_normals", {"object_name": "HeroCube"})
        merge_dry = dispatch_operation("merge_vertices", {"object_name": "HeroCube", "distance": 0.0001})
        assert_true(merge_dry["requires_confirmation"] is True, "merge_vertices must dry-run")
        dispatch_operation(
            "merge_vertices",
            {"object_name": "HeroCube", "distance": 0.0001, "confirm_token": merge_dry["confirm_token"]},
        )

        # UVs: unwrap, pack, audit
        dispatch_operation("unwrap_uvs", {"object_name": "HeroCube", "mode": "SMART_PROJECT"})
        dispatch_operation("pack_uvs", {"object_name": "HeroCube", "margin": 0.02})
        uv_audit = dispatch_operation("audit_uvs", {"object_name": "HeroCube"})
        assert_true(uv_audit["has_uvs"] is True and uv_audit["out_of_unit_tile_loops"] == 0, f"UV audit failed: {uv_audit}")

        # Materials & Node Groups
        dispatch_operation("create_material", {"name": "BrushedMetal", "preset": "METAL", "base_color": [0.8, 0.82, 0.85]})
        dispatch_operation("configure_principled", {"material_name": "BrushedMetal", "params": {"roughness": 0.2}})
        dispatch_operation("assign_material", {"object_name": "HeroCube", "material_name": "BrushedMetal"})
        nt_info = dispatch_operation("inspect_node_tree", {"target_type": "MATERIAL", "target_name": "BrushedMetal"})
        assert_true(nt_info["output_connected"] is True, "Material output should be connected")

        gn = dispatch_operation("create_node_group", {"template": "SIMPLE_SCATTER_GN", "attach_to_object": "AccentTorus"})
        assert_true(gn["attached_modifier"] is not None, "GN should attach modifier")

        # Camera, light, render config, animation, and still render
        cam = dispatch_operation(
            "create_camera",
            {"name": "MainCam", "location": [4.0, -4.0, 3.0], "target_object": "HeroCube", "set_active": True},
        )
        assert_true(cam["is_active_camera"] is True, "Camera should be active")
        dispatch_operation("set_active_camera", {"camera_name": "MainCam"})
        dispatch_operation("create_light", {"light_type": "AREA", "name": "KeyLight", "energy": 200.0})
        dispatch_operation(
            "configure_render",
            {"engine": "BLENDER_EEVEE", "resolution_x": 128, "resolution_y": 96, "samples": 2},
        )
        render_out = tmp_dir / "preview.png"
        render_dry = dispatch_operation("render_scene", {"output_path": str(render_out)})
        assert_true(render_dry["requires_confirmation"] is True, "render_scene must dry-run")
        render_res = dispatch_operation(
            "render_scene",
            {"output_path": str(render_out), "confirm_token": render_dry["confirm_token"]},
        )
        assert_true(render_res["exists"] is True and render_res["size_bytes"] > 0, f"Render failed: {render_res}")
        rstat = dispatch_operation("get_render_status", {})
        assert_true(rstat["status"] == "COMPLETED" and rstat["exists"] is True, f"Render status mismatch: {rstat}")

        dispatch_operation("set_frame_range", {"frame_start": 1, "frame_end": 24, "fps": 24})
        kf = dispatch_operation(
            "set_keyframes",
            {
                "object_name": "HeroCube",
                "channel": "rotation_euler",
                "keyframes": [{"frame": 1, "value": [0.0, 0.0, 0.0]}, {"frame": 24, "value": [0.0, 0.0, 360.0]}],
                "interpolation": "LINEAR",
            },
        )
        assert_true(kf["frames"] == [1, 24], "Keyframes mismatch")

        # Scene validations: GAME_EXPORT detects missing UVs first, then passes after unwrapping
        val_game_before = dispatch_operation("validate_scene", {"profile": "GAME_EXPORT"})
        assert_true(val_game_before["status"] == "fail", f"Expected GAME_EXPORT fail before UV unwrap: {val_game_before}")

        dispatch_operation("unwrap_uvs", {"object_name": "AccentTorus", "mode": "SMART_PROJECT"})
        dispatch_operation("unwrap_uvs", {"object_name": "HeroCube_Dup", "mode": "SMART_PROJECT"})
        val_game = dispatch_operation("validate_scene", {"profile": "GAME_EXPORT"})
        assert_true(val_game["status"] in {"pass", "warn"}, f"GAME_EXPORT validation failed: {val_game}")
        val_render = dispatch_operation("validate_scene", {"profile": "RENDER_READY"})
        assert_true(val_render["status"] in {"pass", "warn"}, f"RENDER_READY validation failed: {val_render}")

        # Checkpoint & Exports (GLB + STL)
        ckpt_path = tmp_dir / "checkpoint.blend"
        ckpt = dispatch_operation("save_checkpoint", {"filepath": str(ckpt_path)})
        assert_true(ckpt["saved"] is True and Path(ckpt["filepath"]).is_file(), "Checkpoint missing")

        glb_path = tmp_dir / "hero_cube.glb"
        glb = dispatch_operation(
            "export_asset",
            {"format": "GLB", "filepath": str(glb_path), "object_names": ["HeroCube"]},
        )
        assert_true(glb["exported"] is True and glb["size_bytes"] > 0, f"GLB export failed: {glb}")

        stl_path = tmp_dir / "hero_cube.stl"
        stl = dispatch_operation(
            "export_asset",
            {"format": "STL", "filepath": str(stl_path), "object_names": ["HeroCube"]},
        )
        assert_true(stl["exported"] is True and stl["size_bytes"] > 0, f"STL export failed: {stl}")

        # Stale confirmation token detection when scene changes before commit
        del_dry = dispatch_operation("delete_objects", {"names": ["HeroCube_Dup"]})
        dispatch_operation("transform_object", {"name": "HeroCube_Dup", "mode": "OFFSET", "location": [1.0, 0.0, 0.0]})
        try:
            dispatch_operation("delete_objects", {"names": ["HeroCube_Dup"], "confirm_token": del_dry["confirm_token"]})
            raise AssertionError("Stale confirm_token should fail with SCENE_STATE_CHANGED")
        except BridgeProtocolError as exc:
            assert_true(exc.code == "SCENE_STATE_CHANGED", f"Expected SCENE_STATE_CHANGED, got {exc.code}")

        # Fresh delete dry-run & commit
        del_dry2 = dispatch_operation("delete_objects", {"names": ["HeroCube_Dup"]})
        del_ok = dispatch_operation("delete_objects", {"names": ["HeroCube_Dup"], "confirm_token": del_dry2["confirm_token"]})
        assert_true(del_ok["count"] == 1, "Expected 1 deleted object")

        # Clean unregister stops bridge & removes descriptor
        scenesmith_mcp.unregister()
        assert_true(get_bridge_status()["running"] is False, "Bridge should stop on unregister")
        assert_true(not (tmp_dir / "cfg" / "bridge_connection.json").exists(), "Descriptor should be removed")

    print("BLENDER_5_2_BACKGROUND_TESTS_PASSED")


if __name__ == "__main__":
    run_all_tests()
