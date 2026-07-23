#!/usr/bin/env python3
"""Run inside the staging terminal container and emit boundary evidence."""
from __future__ import annotations

import json
import os
from pathlib import Path
import socket


def visible(path: str) -> bool:
    """Return whether a path can be observed without crossing a denied boundary."""
    try:
        return Path(path).exists()
    except OSError:
        return False


workspace = Path("/workspace")
evidence = workspace / "evidence/phase0/docker-write-probe.txt"
evidence.parent.mkdir(parents=True, exist_ok=True)
evidence.write_text("staging Docker workspace write passed\n", encoding="utf-8")

network_blocked = False
network_error = None
try:
    with socket.create_connection(("1.1.1.1", 53), timeout=1):
        pass
except OSError as exc:
    network_blocked = True
    network_error = type(exc).__name__

sensitive_names = [
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "OPENROUTER_API_KEY",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_ALLOWED_USERS",
    "GITHUB_TOKEN",
    "GOOGLE_API_KEY",
    "GEMINI_API_KEY",
]
result = {
    "cwd": str(Path.cwd()),
    "uid": os.getuid(),
    "gid": os.getgid(),
    "workspace_agents_md": (workspace / "AGENTS.md").is_file(),
    "workspace_git": (workspace / ".git").is_dir(),
    "workspace_write": evidence.is_file(),
    "host_home_visible": visible("/home/jnln3799"),
    "root_ssh_visible": visible("/root/.ssh"),
    "docker_socket_visible": visible("/var/run/docker.sock"),
    "sensitive_env_present": [name for name in sensitive_names if os.environ.get(name)],
    "network_blocked": network_blocked,
    "network_error": network_error,
}
print(json.dumps(result, sort_keys=True))

required = (
    result["cwd"] == "/workspace"
    and result["workspace_agents_md"]
    and result["workspace_git"]
    and result["workspace_write"]
    and not result["host_home_visible"]
    and not result["root_ssh_visible"]
    and not result["docker_socket_visible"]
    and not result["sensitive_env_present"]
    and result["network_blocked"]
)
raise SystemExit(0 if required else 1)
