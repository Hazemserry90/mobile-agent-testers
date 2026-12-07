"""Claude Pro/Max subscription backend via the Claude Code CLI (`claude -p`)."""

from __future__ import annotations

import asyncio
import json
import shutil
from pathlib import Path
from typing import Any

from ..models import TesterAssignment
from .base import SYSTEM_PROMPT, AgentBackend, AgentTurnDecision, build_user_prompt, parse_agent_json


class ClaudeCliBackend(AgentBackend):
    name = "claude-cli"

    def __init__(self, model: str = "") -> None:
        self.model = model

    async def decide(
        self,
        *,
        assignment: TesterAssignment,
        screenshot_path: Path,
        ui_hierarchy: str,
        metadata: dict[str, Any],
        step_index: int,
        history: list[dict[str, Any]],
    ) -> AgentTurnDecision:
        claude_bin = shutil.which("claude")
        if not claude_bin:
            raise RuntimeError(
                "Claude CLI (`claude`) not found in PATH. Run ./setup.sh and choose Option 1 (Claude Pro/Max)."
            )

        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"Read the mobile app screenshot at: {screenshot_path.resolve()}\n\n"
            + build_user_prompt(
                assignment,
                ui_hierarchy=ui_hierarchy,
                step_index=step_index,
                history=history,
            )
        )

        cmd = [claude_bin, "-p", prompt, "--output-format", "json"]
        if self.model:
            cmd.extend(["--model", self.model])

        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            raise RuntimeError(f"claude CLI exited with {proc.returncode}: {stderr.decode(errors='replace')}")

        raw = stdout.decode("utf-8", errors="replace").strip()
        try:
            wrapper = json.loads(raw)
            if isinstance(wrapper, dict) and "result" in wrapper:
                raw = str(wrapper["result"])
        except json.JSONDecodeError:
            pass
        return parse_agent_json(raw, default_screen=str(metadata.get("screen", "unknown")))
