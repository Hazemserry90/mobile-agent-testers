"""Google Gemini vision backend using the Gemini REST API (GEMINI_API_KEY)."""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any

import httpx

from ..models import TesterAssignment
from .base import SYSTEM_PROMPT, AgentBackend, AgentTurnDecision, build_user_prompt, parse_agent_json


class GeminiApiBackend(AgentBackend):
    name = "gemini"

    def __init__(self, model: str = "", api_key: str | None = None, timeout: float = 60.0) -> None:
        self.model = model or os.getenv("MAT_GEMINI_MODEL", "gemini-2.5-flash")
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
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
                "GEMINI_API_KEY is not set. Run ./setup.sh or export GEMINI_API_KEY to use the Gemini backend."
            )

        image_b64 = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")
        prompt = build_user_prompt(
            assignment,
            ui_hierarchy=ui_hierarchy,
            step_index=step_index,
            history=history,
        )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt},
                        {"inlineData": {"mimeType": "image/png", "data": image_b64}},
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            },
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(url, params={"key": self.api_key}, json=payload)
            response.raise_for_status()
            data = response.json()

        candidates = data.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        raw_text = "".join(p.get("text", "") for p in parts)
        return parse_agent_json(raw_text, default_screen=str(metadata.get("screen", "unknown")))
