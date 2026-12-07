"""Deterministic offline demo backend for testing the sample Flutter app without API keys."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..models import BoundingBox, Severity, TesterAssignment, UIAction
from .base import AgentBackend, AgentTurnDecision, FindingDraft


class DemoHeuristicBackend(AgentBackend):
    """Inspects rendered sample-app screen geometry, locale expansion, RTL, and persona traits."""

    name = "demo"

    SCREEN_FLOW = ["onboarding", "messages", "settings", "checkout"]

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
        screen = str(metadata.get("screen", "onboarding"))
        defects: dict[str, bool] = metadata.get("defects") or {}
        findings: list[FindingDraft] = []
        dev = assignment.device
        loc = assignment.locale
        per = assignment.persona
        is_compact = dev.form_factor == "small_phone" or dev.logical_width <= 380

        if screen == "onboarding":
            if defects.get("cta_fixed_height", True) and per.font_scale >= 1.3 and is_compact:
                findings.append(
                    FindingDraft(
                        severity=Severity.MAJOR,
                        category="accessibility",
                        screen="Onboarding",
                        summary=f"primary 'Continue' CTA clipped under large {per.font_scale:.1f}x font scaling",
                        steps_to_reproduce=[
                            f"Launch app on {dev.name} ({dev.os_version}) with font scale {per.font_scale:.1f}x.",
                            "Observe the bottom CTA button on the Welcome screen.",
                        ],
                        bbox=BoundingBox(0.08, 0.80, 0.84, 0.14),
                    )
                )
            if defects.get("consent_truncated", True) and loc.code in {"de-DE", "fi-FI", "sv-SE"} and loc.text_expansion >= 1.28:
                findings.append(
                    FindingDraft(
                        severity=Severity.MINOR,
                        category="truncated",
                        screen="Onboarding",
                        summary="privacy consent subtitle truncates mid-word on welcome card",
                        steps_to_reproduce=[
                            f"Set device language to {loc.name} ({loc.code}).",
                            "Open the Welcome screen and inspect the consent caption.",
                        ],
                        bbox=BoundingBox(0.08, 0.56, 0.84, 0.12),
                    )
                )

        elif screen == "messages":
            overflow_px = int(metadata.get("dialog_overflow_px", 0))
            if defects.get("dialog_row_overflow", True) and overflow_px > 0:
                findings.append(
                    FindingDraft(
                        severity=Severity.BLOCKER,
                        category="layout_overflow",
                        screen="Messages Dialog",
                        summary=f"text message dialog overflows by {overflow_px}px",
                        overflow_px=overflow_px,
                        steps_to_reproduce=[
                            f"Switch language to {loc.name} ({loc.code}) on {dev.name}.",
                            "Complete onboarding and open the Messages tab.",
                            "Tap 'Quick Reply' to open the text message dialog.",
                        ],
                        bbox=BoundingBox(0.06, 0.34, 0.92, 0.28),
                    )
                )
            if defects.get("rtl_icon_overlap", True) and loc.rtl:
                findings.append(
                    FindingDraft(
                        severity=Severity.MAJOR,
                        category="accessibility",
                        screen="Messages Dialog",
                        summary="RTL send icon overlaps Arabic/Hebrew reply input field",
                        steps_to_reproduce=[
                            f"Set device locale to {loc.name} ({loc.code}, RTL).",
                            "Open Messages and tap the reply input box.",
                        ],
                        bbox=BoundingBox(0.06, 0.72, 0.30, 0.10),
                    )
                )

        elif screen == "settings":
            if defects.get("untranslated_notif", True) and loc.code != "en-US":
                findings.append(
                    FindingDraft(
                        severity=Severity.MINOR,
                        category="untranslated",
                        screen="Settings",
                        summary="untranslated English label 'Notification Preferences' shown in Settings",
                        steps_to_reproduce=[
                            f"Set device locale to {loc.name} ({loc.code}).",
                            "Navigate to Settings and inspect section headers.",
                        ],
                        bbox=BoundingBox(0.08, 0.24, 0.80, 0.10),
                    )
                )
            if defects.get("tiny_back_target", True) and (per.tech_comfort == "low" or "one_handed" in per.accessibility_needs):
                findings.append(
                    FindingDraft(
                        severity=Severity.MAJOR,
                        category="accessibility",
                        screen="Settings",
                        summary="back icon tap target is 28x28dp (below 48dp minimum) with no label",
                        steps_to_reproduce=[
                            f"Open Settings as {per.name} ({per.age}).",
                            "Attempt to tap the unlabeled top-corner back arrow.",
                        ],
                        bbox=BoundingBox(0.03, 0.06, 0.16, 0.08),
                    )
                )

        elif screen == "checkout":
            if defects.get("checkout_dead_end", True) and (is_compact or per.tech_comfort == "power_user"):
                findings.append(
                    FindingDraft(
                        severity=Severity.BLOCKER,
                        category="dead_end",
                        screen="Upgrade Checkout",
                        summary="promo code 'Apply' triggers unhandled state and disables 'Pay Now' permanently",
                        steps_to_reproduce=[
                            "Navigate to Settings -> Upgrade to Pro.",
                            "Leave promo code blank or tap Apply, then attempt to tap 'Pay Now'.",
                        ],
                        bbox=BoundingBox(0.08, 0.62, 0.84, 0.18),
                    )
                )
            if defects.get("tablet_unconstrained", True) and dev.form_factor == "tablet":
                findings.append(
                    FindingDraft(
                        severity=Severity.MINOR,
                        category="ux",
                        screen="Upgrade Checkout",
                        summary="plan comparison cards stretch full tablet width without max-width constraint",
                        steps_to_reproduce=[
                            f"Open Upgrade Checkout on {dev.name} ({dev.width_px}x{dev.height_px}px).",
                            "Inspect horizontal card spacing.",
                        ],
                        bbox=BoundingBox(0.05, 0.22, 0.90, 0.34),
                    )
                )

        current_idx = self.SCREEN_FLOW.index(screen) if screen in self.SCREEN_FLOW else len(self.SCREEN_FLOW)
        if current_idx + 1 < len(self.SCREEN_FLOW):
            next_screen = self.SCREEN_FLOW[current_idx + 1]
            action = UIAction(
                kind="navigate",
                target=next_screen,
                reason=f"{per.name} continues core flow to {next_screen}",
            )
        else:
            action = UIAction(
                kind="done",
                reason=f"{per.name} finished exploring all core screens",
            )

        return AgentTurnDecision(
            screen_name=screen,
            action=action,
            findings=findings,
            notes=f"{per.name} inspected {screen} on {dev.name} ({loc.name}).",
        )
