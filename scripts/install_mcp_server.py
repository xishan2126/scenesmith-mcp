"""Install the SceneSmith MCP local stdio server and emit sample MCP config."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER_DIR = ROOT / "mcp-server"


def main() -> int:
    cmd = [sys.executable, "-m", "pip", "install", "-e", str(SERVER_DIR)]
    print("Running:", " ".join(cmd))
    proc = subprocess.run(cmd, check=False)
    if proc.returncode != 0:
        return proc.returncode

    config = {
        "mcpServers": {
            "scenesmith": {
                "command": sys.executable,
                "args": ["-m", "scenesmith_mcp.server"],
            }
        }
    }
    print("\nAdd this to your MCP client configuration (no secrets required):")
    print(json.dumps(config, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
