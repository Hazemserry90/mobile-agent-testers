"""Unique N-tester matrix planner for local parallel runs and GitHub Actions."""

from __future__ import annotations

import itertools
import random
from typing import Any

from .config import TestConfig
from .models import TesterAssignment


def build_tester_matrix(config: TestConfig) -> list[TesterAssignment]:
    """Generate N unique (device, locale, persona) assignments maximizing coverage."""
    if not config.devices or not config.locales or not config.personas:
        raise ValueError("Devices, locales, and personas must all be non-empty.")

    n = config.runner.num_testers
    rng = random.Random(config.runner.seed)

    # First pass: stratified round-robin to guarantee every device, locale, and persona appears early.
    all_combos = list(itertools.product(config.devices, config.locales, config.personas))
    rng.shuffle(all_combos)

    selected: list[tuple[Any, Any, Any]] = []
    seen_keys: set[tuple[str, str, str]] = set()
    used_devices: dict[str, int] = {d.id: 0 for d in config.devices}
    used_locales: dict[str, int] = {loc.code: 0 for loc in config.locales}
    used_personas: dict[str, int] = {p.id: 0 for p in config.personas}

    target_count = min(n, len(all_combos))
    while len(selected) < target_count:
        best_combo = None
        best_score = None
        for combo in all_combos:
            dev, loc, per = combo
            key = (dev.id, loc.code, per.id)
            if key in seen_keys:
                continue
            # Lower usage count wins; slightly favor matching RTL persona with RTL locale.
            rtl_bonus = -0.35 if (loc.rtl and "rtl_layout" in per.accessibility_needs) else 0.0
            score = (
                used_devices[dev.id] + used_locales[loc.code] + used_personas[per.id] + rtl_bonus,
                max(used_devices[dev.id], used_locales[loc.code], used_personas[per.id]),
            )
            if best_score is None or score < best_score:
                best_score = score
                best_combo = combo
        if best_combo is None:
            break
        dev, loc, per = best_combo
        key = (dev.id, loc.code, per.id)
        seen_keys.add(key)
        used_devices[dev.id] += 1
        used_locales[loc.code] += 1
        used_personas[per.id] += 1
        selected.append(best_combo)

    assignments: list[TesterAssignment] = []
    for idx, (dev, loc, per) in enumerate(selected, start=1):
        tester_id = f"tester-{idx:02d}-{dev.id}-{loc.code.lower()}"
        assignments.append(
            TesterAssignment(
                index=idx,
                tester_id=tester_id,
                device=dev,
                locale=loc,
                persona=per,
                goals=list(config.goals),
            )
        )
    return assignments


def to_github_actions_matrix(assignments: list[TesterAssignment]) -> dict[str, Any]:
    """Produce a JSON-serializable object for GitHub Actions `strategy.matrix`."""
    include: list[dict[str, Any]] = []
    for item in assignments:
        runner_os = "macos-latest" if item.device.platform.value == "ios" else "ubuntu-latest"
        include.append(
            {
                "index": item.index,
                "tester_id": item.tester_id,
                "runner_os": runner_os,
                "platform": item.device.platform.value,
                "device_id": item.device.id,
                "device_name": item.device.name,
                "locale": item.locale.code,
                "persona": item.persona.id,
            }
        )
    return {"include": include}
