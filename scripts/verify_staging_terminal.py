#!/usr/bin/env python3
"""Invoke Hermes terminal_tool under the blank staging profile."""
from __future__ import annotations

import json
from tools.terminal_tool import terminal_tool  # pyright: ignore[reportMissingImports]

raw = terminal_tool(
    command="python3 scripts/container_boundary_probe.py",
    timeout=120,
    task_id="reasoning-coach-phase0",
    session_id="reasoning-coach-phase0",
)
result = json.loads(raw)
print(json.dumps(result, ensure_ascii=False, sort_keys=True))
raise SystemExit(0 if result.get("exit_code") == 0 and not result.get("error") else 1)
