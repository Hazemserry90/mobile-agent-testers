"""Anthropic Messages API vision backend (pay-per-token via ANTHROPIC_API_KEY)."""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any

import httpx

from ..models import TesterAssignment
from .base import SYSTEM_PROMPT, AgentBackend, AgentTurnDecision, build_user_prompt, parse_agent_json


class AnthropicApiBackend(AgentBackend):
    name = "anthropic"

    def __init__(self, model: str = "", api_key: str | None = None, timeout: float = 60.0) -> None:
        self.model = model or os.getenv("MAT_ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY", "")
        self.timeout = timeout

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
        if not self.api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Run ./setup.sh or export ANTHROPIC_API_KEY."
            )

        image_b64 = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")
        prompt = build_user_prompt(
            assignment,
            ui_hierarchy=ui_hierarchy,
            step_index=step_index,
            history=history,
        )

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 1400,
            "system": SYSTEM_PROMPT,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": image_b64,
                            },
                        },
                        {"type": "text", "text": prompt},
                    ],
                }
            ],
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        raw_text = "".join(
            block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"
        )
        return parse_agent_json(raw_text, default_screen=str(metadata.get("screen", "unknown")))
