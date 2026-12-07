"""Autonomous per-tester execution loop and parallel local orchestrator."""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path
from typing import Any

from .annotator import annotate_finding_screenshot
from .backends import create_backend
from .config import TestConfig
from .drivers import create_driver
from .models import Finding, Platform, Severity, TesterAssignment, TesterRunResult


async def run_single_tester(
    config: TestConfig,
    assignment: TesterAssignment,
    output_dir: Path,
    *,
    device_serial: str = "",
) -> TesterRunResult:
    """Run one autonomous AI tester from launch through exploration and artifact capture."""
    started = time.perf_counter()
    tester_dir = output_dir / "testers" / assignment.tester_id
    tester_dir.mkdir(parents=True, exist_ok=True)
    status_file = tester_dir / "live_status.json"

    binary_path = (
        config.app.android_apk
        if assignment.device.platform == Platform.ANDROID
        else config.app.ios_app
    )
    driver = create_driver(
        config.runner.driver,
        assignment=assignment,
        work_dir=tester_dir,
        app_id=config.app.app_id,
        app_path=config.app.path,
        binary_path=binary_path,
        device_serial=device_serial,
    )
    backend = create_backend(config.runner.backend, model=config.runner.model)

    findings: list[Finding] = []
    action_log: list[dict[str, Any]] = []
    latest_screenshot = ""
    status = "passed"
    error_message = ""
    steps_taken = 0

    def _write_live_state(state_label: str) -> None:
        payload = {
            "tester_id": assignment.tester_id,
            "index": assignment.index,
            "device": assignment.device.name,
            "platform": assignment.device.platform.value,
            "locale": assignment.locale.name,
            "persona": assignment.persona.summary,
            "status": state_label,
            "steps_taken": steps_taken,
            "findings_count": len(findings),
            "latest_screenshot": latest_screenshot,
        }
        status_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    try:
        _write_live_state("starting")
        await driver.start()

        for step in range(1, config.runner.max_steps_per_tester + 1):
            steps_taken = step
            state = await driver.capture(step)
            latest_screenshot = str(state.screenshot_path.relative_to(output_dir)).replace("\\", "/")
            _write_live_state("running")

            decision = await backend.decide(
                assignment=assignment,
                screenshot_path=state.screenshot_path,
                ui_hierarchy=state.ui_hierarchy,
                metadata=state.metadata,
                step_index=step,
                history=action_log,
            )

            for idx, draft in enumerate(decision.findings, start=1):
                finding_id = f"{assignment.tester_id}-s{step:02d}-f{idx:02d}"
                annotated_path = tester_dir / "screenshots" / f"annotated_{finding_id}.png"
                annotate_finding_screenshot(
                    source_path=state.screenshot_path,
                    output_path=annotated_path,
                    severity=draft.severity,
                    label=f"{draft.severity.value}: {draft.summary}",
                    bbox=draft.bbox,
                )
                rel_raw = str(state.screenshot_path.relative_to(output_dir)).replace("\\", "/")
                rel_ann = str(annotated_path.relative_to(output_dir)).replace("\\", "/")
                findings.append(
                    Finding(
                        id=finding_id,
                        severity=draft.severity,
                        category=draft.category,
                        screen=draft.screen or decision.screen_name,
                        summary=draft.summary,
                        device_name=assignment.device.name,
                        device_id=assignment.device.id,
                        platform=assignment.device.platform.value,
                        os_version=assignment.device.os_version,
                        locale_code=assignment.locale.code,
                        locale_name=assignment.locale.name,
                        persona_name=assignment.persona.name,
                        persona_summary=assignment.persona.summary,
                        steps_to_reproduce=draft.steps_to_reproduce
                        or [f"Explore {decision.screen_name} as {assignment.persona.name}."],
                        screenshot_path=rel_raw,
                        annotated_screenshot_path=rel_ann,
                        bbox=draft.bbox,
                        overflow_px=draft.overflow_px,
                    )
                )

            action_log.append(
                {
                    "step": step,
                    "screen": decision.screen_name,
                    "action": decision.action.to_dict(),
                    "notes": decision.notes,
                    "findings_on_step": len(decision.findings),
                }
            )
            if decision.action.kind == "done":
                break
            await driver.perform(decision.action)

        if any(f.severity == Severity.BLOCKER and f.category == "crash" for f in findings):
            status = "crashed"
        elif findings:
            status = "issues_found"
        else:
            status = "passed"
    except Exception as exc:  # noqa: BLE001
        status = "error"
        error_message = str(exc)
    finally:
        await driver.stop()
        _write_live_state(status)

    result = TesterRunResult(
        tester_id=assignment.tester_id,
        index=assignment.index,
        device=assignment.device,
        locale=assignment.locale,
        persona=assignment.persona,
        status=status,
        steps_taken=steps_taken,
        duration_seconds=time.perf_counter() - started,
        latest_screenshot=latest_screenshot,
        findings=findings,
        action_log=action_log,
        error_message=error_message,
    )
    (tester_dir / "result.json").write_text(
        json.dumps(result.to_dict(), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return result


async def run_all_testers(
    config: TestConfig,
    assignments: list[TesterAssignment],
    output_dir: Path,
) -> list[TesterRunResult]:
    """Execute N testers concurrently up to `config.runner.parallel_workers`."""
    output_dir.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(max(1, config.runner.parallel_workers))

    async def _bounded(item: TesterAssignment) -> TesterRunResult:
        async with sem:
            return await run_single_tester(config, item, output_dir)

    results = await asyncio.gather(*(_bounded(a) for a in assignments))
    return sorted(results, key=lambda r: r.index)
