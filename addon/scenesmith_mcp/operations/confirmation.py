"""Short-lived, single-use, state-bound confirmation tokens for destructive ops."""

from __future__ import annotations

import hashlib
import json
import secrets
import time
from dataclasses import dataclass
from typing import Any

from ..bridge.protocol import BridgeProtocolError

CONFIRMATION_TTL_SECONDS = 120.0


def canonical_args_hash(operation: str, args: dict[str, Any]) -> str:
    """Compute a deterministic hash of operation + arguments excluding confirm_token."""
    filtered = {k: v for k, v in args.items() if k != "confirm_token"}
    serialized = json.dumps(
        {"operation": operation, "args": filtered},
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def compute_scene_fingerprint() -> str:
    """Compute a lightweight fingerprint of current Blender scene objects and file."""
    try:
        import bpy  # type: ignore

        scene = bpy.context.scene
        items = []
        for obj in sorted(bpy.data.objects, key=lambda o: o.name):
            mods = [f"{m.name}:{m.type}" for m in obj.modifiers]
            items.append(
                {
                    "name": obj.name,
                    "type": obj.type,
                    "loc": [round(float(v), 5) for v in obj.location],
                    "mods": mods,
                }
            )
        payload = {
            "filepath": bpy.data.filepath or "",
            "scene": scene.name if scene else "",
            "objects": items,
        }
        raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()
    except Exception:
        return "standalone-test-fingerprint"


@dataclass(slots=True)
class PendingConfirmation:
    token: str
    operation: str
    args_hash: str
    session_id: str
    scene_fingerprint: str
    created_at: float
    expires_at: float


class ConfirmationManager:
    """In-memory single-use confirmation token store bound to scene state."""

    def __init__(self, ttl_seconds: float = CONFIRMATION_TTL_SECONDS, max_pending: int = 64) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_pending = max_pending
        self._pending: dict[str, PendingConfirmation] = {}

    def clear(self) -> None:
        self._pending.clear()

    def _prune_expired(self, now: float) -> None:
        expired = [tok for tok, item in self._pending.items() if now >= item.expires_at]
        for tok in expired:
            del self._pending[tok]

    def issue(
        self,
        *,
        operation: str,
        args: dict[str, Any],
        session_id: str,
        scene_fingerprint: str | None = None,
        now: float | None = None,
    ) -> dict[str, Any]:
        """Issue a new single-use confirmation token for a dry-run preview."""
        current = time.time() if now is None else now
        self._prune_expired(current)

        if len(self._pending) >= self.max_pending:
            oldest_key = min(self._pending, key=lambda k: self._pending[k].created_at)
            del self._pending[oldest_key]

        token = secrets.token_urlsafe(24)
        fp = scene_fingerprint if scene_fingerprint is not None else compute_scene_fingerprint()
        record = PendingConfirmation(
            token=token,
            operation=operation,
            args_hash=canonical_args_hash(operation, args),
            session_id=session_id,
            scene_fingerprint=fp,
            created_at=current,
            expires_at=current + self.ttl_seconds,
        )
        self._pending[token] = record
        return {
            "confirm_token": token,
            "expires_in_seconds": int(self.ttl_seconds),
        }

    def consume(
        self,
        *,
        token: str,
        operation: str,
        args: dict[str, Any],
        session_id: str,
        scene_fingerprint: str | None = None,
        now: float | None = None,
    ) -> None:
        """Validate and consume a confirmation token, raising on any mismatch."""
        current = time.time() if now is None else now
        self._prune_expired(current)

        record = self._pending.pop(token, None)
        if record is None:
            raise BridgeProtocolError(
                "CONFIRMATION_INVALID",
                "Confirmation token is missing, expired, or already used. Re-run dry-run preview.",
            )

        if record.session_id != session_id:
            raise BridgeProtocolError(
                "CONFIRMATION_INVALID",
                "Confirmation token belongs to a different bridge session.",
            )

        if record.operation != operation or record.args_hash != canonical_args_hash(operation, args):
            raise BridgeProtocolError(
                "CONFIRMATION_INVALID",
                "Confirmation token does not match the requested operation or arguments.",
            )

        current_fp = scene_fingerprint if scene_fingerprint is not None else compute_scene_fingerprint()
        if record.scene_fingerprint != current_fp:
            raise BridgeProtocolError(
                "SCENE_STATE_CHANGED",
                "The Blender scene changed since the dry-run preview. Re-run dry-run before committing.",
            )


confirmation_manager = ConfirmationManager()
