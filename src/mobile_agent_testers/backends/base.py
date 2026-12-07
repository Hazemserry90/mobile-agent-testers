"""Base interface and shared prompting/JSON parsing for pluggable AI agent backends."""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..models import BoundingBox, Severity, TesterAssignment, UIAction


@dataclass(slots=True)
class FindingDraft:
    severity: Severity
    category: str
    screen: str
    summary: str
    steps_to_reproduce: list[str]
    bbox: BoundingBox | None = None
    overflow_px: int | None = None


@dataclass(slots=True)
class AgentTurnDecision:
    screen_name: str
    action: UIAction
    findings: list[FindingDraft] = field(default_factory=list)
    notes: str = ""


SYSTEM_PROMPT = """You are an autonomous QA user-persona testing a mobile app from screenshots and UI hierarchy.
Stay strictly in character as the assigned user persona (age, tech comfort, accessibility needs, language).
Inspect every screenshot carefully for:
- layout_overflow (text/dialog/buttons overflowing or clipping outside containers or screen edges)
- broken_navigation (back button loops, unresponsive tabs, wrong screen)
- crash (blank screen, error dialog, app closed)
- untranslated (hardcoded English strings when testing another language)
- truncated (important labels cut off with ellipsis or chopped words)
- accessibility (tiny tap targets, low contrast, large-font overlap, missing RTL mirroring)
- ux (confusing copy, unclear hierarchy)
- dead_end (unreachable next step, disabled button with no explanation)

Return ONLY a valid JSON object matching this exact schema:
{
  "screen_name": "short screen identifier",
  "notes": "1-sentence in-character observation",
  "action": {
    "kind": "tap|type|scroll|back|navigate|wait|done",
    "target": "visible label, id, or x,y coordinate",
    "value": "text to type or scroll direction",
    "reason": "why this persona takes this action"
  },
  "findings": [
    {
      "severity": "BLOCKER|MAJOR|MINOR",
      "category": "layout_overflow|broken_navigation|crash|untranslated|truncated|accessibility|ux|dead_end",
      "screen": "screen name",
      "summary": "concise description, e.g. text message dialog overflows by 149px",
      "overflow_px": 149,
      "steps_to_reproduce": ["Step 1...", "Step 2..."],
      "bbox": {"x": 0.05, "y": 0.30, "width": 0.90, "height": 0.18, "normalized": true}
    }
  ]
}"""


def build_user_prompt(
    assignment: TesterAssignment,
    *,
    ui_hierarchy: str,
    step_index: int,
    history: list[dict[str, Any]],
) -> str:
    goals_text = "\n".join(f"- {g}" for g in assignment.goals)
    recent_history = json.dumps(history[-6:], ensure_ascii=False)
    hierarchy_snippet = ui_hierarchy[:6000] if ui_hierarchy else "(not available)"
    return (
        f"Persona: {assignment.persona.summary}\n"
        f"Habits: {assignment.persona.habits}\n"
        f"Font scale: {assignment.persona.font_scale}x\n"
        f"Device: {assignment.device.name} ({assignment.device.platform.value} {assignment.device.os_version}, "
        f"{assignment.device.width_px}x{assignment.device.height_px}px, {assignment.device.form_factor})\n"
        f"Locale: {assignment.locale.name} ({assignment.locale.code}, RTL={assignment.locale.rtl})\n"
        f"Current step: {step_index}\n"
        f"Goals:\n{goals_text}\n\n"
        f"Recent actions: {recent_history}\n\n"
        f"UI hierarchy snippet:\n{hierarchy_snippet}\n\n"
        "Analyze the attached screenshot and return JSON only."
    )


def parse_agent_json(raw_text: str, default_screen: str = "unknown") -> AgentTurnDecision:
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    elif "{" in cleaned and "}" in cleaned:
        cleaned = cleaned[cleaned.find("{") : cleaned.rfind("}") + 1]

    payload = json.loads(cleaned)
    act_raw = payload.get("action") or {}
    action = UIAction(
        kind=str(act_raw.get("kind", "done")).lower(),
        target=str(act_raw.get("target", "")),
        value=str(act_raw.get("value", "")),
        reason=str(act_raw.get("reason", "")),
    )

    findings: list[FindingDraft] = []
    for item in payload.get("findings") or []:
        sev_raw = str(item.get("severity", "MINOR")).upper()
        severity = Severity[sev_raw] if sev_raw in Severity.__members__ else Severity.MINOR
        bbox_raw = item.get("bbox")
        bbox = None
        if isinstance(bbox_raw, dict):
            bbox = BoundingBox(
                x=float(bbox_raw.get("x", 0.08)),
                y=float(bbox_raw.get("y", 0.25)),
                width=float(bbox_raw.get("width", 0.84)),
                height=float(bbox_raw.get("height", 0.16)),
                normalized=bool(bbox_raw.get("normalized", True)),
            )
        overflow_px = item.get("overflow_px")
        findings.append(
            FindingDraft(
                severity=severity,
                category=str(item.get("category", "ux")),
                screen=str(item.get("screen", payload.get("screen_name", default_screen))),
                summary=str(item.get("summary", "Visual or functional defect detected")),
                steps_to_reproduce=[str(s) for s in (item.get("steps_to_reproduce") or [])],
                bbox=bbox,
                overflow_px=int(overflow_px) if overflow_px is not None else None,
            )
        )

    return AgentTurnDecision(
        screen_name=str(payload.get("screen_name", default_screen)),
        action=action,
        findings=findings,
        notes=str(payload.get("notes", "")),
    )


class AgentBackend(ABC):
    """Pluggable interface for vision-capable AI testing backends."""

    name: str = "base"

    @abstractmethod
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
        """Inspect current screen state and return next action + any findings."""
