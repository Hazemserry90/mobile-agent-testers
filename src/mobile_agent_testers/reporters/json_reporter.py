"""JSON report writer and result loader for GitHub Actions aggregation."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..models import (
    BoundingBox,
    DeduplicatedFinding,
    DeviceProfile,
    Finding,
    LocaleProfile,
    Persona,
    Platform,
    Severity,
    TesterRunResult,
)


def load_tester_results(results_root: Path) -> list[TesterRunResult]:
    """Load all per-tester `result.json` files from a local or GitHub Actions artifact directory."""
    loaded: list[TesterRunResult] = []
    for res_file in sorted(results_root.rglob("result.json")):
        raw = json.loads(res_file.read_text(encoding="utf-8"))
        dev_raw = raw["device"]
        loc_raw = raw["locale"]
        per_raw = raw["persona"]
        device = DeviceProfile(
            id=dev_raw["id"],
            name=dev_raw["name"],
            platform=Platform(dev_raw["platform"]),
            os_version=dev_raw["os_version"],
            width_px=int(dev_raw["width_px"]),
            height_px=int(dev_raw["height_px"]),
            density_dpi=int(dev_raw["density_dpi"]),
            form_factor=dev_raw.get("form_factor", "phone"),
            avd_device=dev_raw.get("avd_device", ""),
            simctl_device=dev_raw.get("simctl_device", ""),
        )
        locale = LocaleProfile(
            code=loc_raw["code"],
            name=loc_raw["name"],
            rtl=bool(loc_raw.get("rtl", False)),
            text_expansion=float(loc_raw.get("text_expansion", 1.0)),
        )
        persona = Persona(
            id=per_raw["id"],
            name=per_raw["name"],
            age=int(per_raw["age"]),
            tech_comfort=per_raw["tech_comfort"],
            font_scale=float(per_raw.get("font_scale", 1.0)),
            accessibility_needs=list(per_raw.get("accessibility_needs", [])),
            habits=per_raw.get("habits", ""),
        )
        findings: list[Finding] = []
        for f in raw.get("findings", []):
            bbox_raw = f.get("bbox")
            bbox = (
                BoundingBox(
                    x=float(bbox_raw["x"]),
                    y=float(bbox_raw["y"]),
                    width=float(bbox_raw["width"]),
                    height=float(bbox_raw["height"]),
                    normalized=bool(bbox_raw.get("normalized", True)),
                )
                if isinstance(bbox_raw, dict)
                else None
            )
            findings.append(
                Finding(
                    id=f["id"],
                    severity=Severity(f["severity"]),
                    category=f["category"],
                    screen=f["screen"],
                    summary=f["summary"],
                    device_name=f["device_name"],
                    device_id=f["device_id"],
                    platform=f["platform"],
                    os_version=f["os_version"],
                    locale_code=f["locale_code"],
                    locale_name=f["locale_name"],
                    persona_name=f["persona_name"],
                    persona_summary=f["persona_summary"],
                    steps_to_reproduce=list(f.get("steps_to_reproduce", [])),
                    screenshot_path=f.get("screenshot_path", ""),
                    annotated_screenshot_path=f.get("annotated_screenshot_path", ""),
                    bbox=bbox,
                    overflow_px=f.get("overflow_px"),
                )
            )
        loaded.append(
            TesterRunResult(
                tester_id=raw["tester_id"],
                index=int(raw["index"]),
                device=device,
                locale=locale,
                persona=persona,
                status=raw["status"],
                steps_taken=int(raw.get("steps_taken", 0)),
                duration_seconds=float(raw.get("duration_seconds", 0.0)),
                latest_screenshot=raw.get("latest_screenshot", ""),
                findings=findings,
                action_log=list(raw.get("action_log", [])),
                error_message=raw.get("error_message", ""),
            )
        )
    return sorted(loaded, key=lambda r: r.index)


def build_report_payload(
    *,
    app_name: str,
    results: list[TesterRunResult],
    deduplicated: list[DeduplicatedFinding],
) -> dict[str, Any]:
    counts = {
        "BLOCKER": sum(1 for b in deduplicated if b.severity == Severity.BLOCKER),
        "MAJOR": sum(1 for b in deduplicated if b.severity == Severity.MAJOR),
        "MINOR": sum(1 for b in deduplicated if b.severity == Severity.MINOR),
    }
    raw_findings_count = sum(len(r.findings) for r in results)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "app_name": app_name,
        "summary": {
            "total_testers": len(results),
            "passed_testers": sum(1 for r in results if r.status == "passed"),
            "testers_with_issues": sum(1 for r in results if r.status in {"issues_found", "crashed"}),
            "error_testers": sum(1 for r in results if r.status == "error"),
            "raw_findings": raw_findings_count,
            "unique_findings": len(deduplicated),
            "severity_counts": counts,
        },
        "findings": [b.to_dict() for b in deduplicated],
        "testers": [r.to_dict() for r in results],
    }


def write_json_report(
    output_path: Path,
    *,
    app_name: str,
    results: list[TesterRunResult],
    deduplicated: list[DeduplicatedFinding],
) -> Path:
    payload = build_report_payload(app_name=app_name, results=results, deduplicated=deduplicated)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path
