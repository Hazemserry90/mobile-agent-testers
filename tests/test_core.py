"""Unit and end-to-end tests for mobile-agent-testers."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from PIL import Image

from mobile_agent_testers.annotator import annotate_finding_screenshot
from mobile_agent_testers.backends.base import parse_agent_json
from mobile_agent_testers.config import apply_subset_filters, load_config
from mobile_agent_testers.deduplicator import deduplicate_findings
from mobile_agent_testers.matrix import build_tester_matrix, to_github_actions_matrix
from mobile_agent_testers.models import BoundingBox, Finding, Severity
from mobile_agent_testers.reporters import (
    load_tester_results,
    write_html_dashboard,
    write_json_report,
    write_markdown_report,
)
from mobile_agent_testers.runner import run_all_testers


def test_matrix_generates_20_unique_combinations() -> None:
    cfg = load_config()
    assignments = build_tester_matrix(cfg)
    assert len(assignments) == 20
    combos = {(a.device.id, a.locale.code, a.persona.id) for a in assignments}
    assert len(combos) == 20
    gha = to_github_actions_matrix(assignments)
    assert len(gha["include"]) == 20
    assert any(item["runner_os"] == "macos-latest" for item in gha["include"])
    assert any(item["runner_os"] == "ubuntu-latest" for item in gha["include"])


def test_subset_filters_narrow_matrix() -> None:
    cfg = load_config()
    apply_subset_filters(
        cfg,
        num_testers=4,
        device_ids=["iphone-se", "pixel-8"],
        locale_codes=["sv-SE", "ar-SA"],
        persona_ids=["anna-senior", "malik-power"],
    )
    assignments = build_tester_matrix(cfg)
    assert len(assignments) == 4
    assert all(a.device.id in {"iphone-se", "pixel-8"} for a in assignments)
    assert all(a.locale.code in {"sv-SE", "ar-SA"} for a in assignments)


def test_deduplicator_merges_same_bug_across_devices() -> None:
    f1 = Finding(
        id="t1-f1",
        severity=Severity.BLOCKER,
        category="layout_overflow",
        screen="Messages Dialog",
        summary="text message dialog overflows by 149px",
        device_name="iPhone SE",
        device_id="iphone-se",
        platform="ios",
        os_version="iOS 17.5",
        locale_code="sv-SE",
        locale_name="Swedish",
        persona_name="Anna",
        persona_summary="Anna, 68",
        steps_to_reproduce=["Open Messages", "Tap Quick Reply"],
        overflow_px=149,
    )
    f2 = Finding(
        id="t2-f1",
        severity=Severity.MAJOR,
        category="layout_overflow",
        screen="Messages Dialog",
        summary="text message dialog overflows by 112px",
        device_name="Moto G Play (Small Android)",
        device_id="budget-android-small",
        platform="android",
        os_version="Android 12",
        locale_code="de-DE",
        locale_name="German",
        persona_name="Liisa",
        persona_summary="Liisa, 54",
        steps_to_reproduce=["Open Messages", "Tap Quick Reply"],
        overflow_px=112,
    )
    merged = deduplicate_findings([f1, f2])
    assert len(merged) == 1
    assert merged[0].severity == Severity.BLOCKER
    assert merged[0].occurrence_count == 2
    assert set(merged[0].affected_devices) == {"iPhone SE", "Moto G Play (Small Android)"}
    assert set(merged[0].affected_locales) == {"Swedish", "German"}


def test_annotator_writes_valid_png(tmp_path: Path) -> None:
    src = tmp_path / "raw.png"
    out = tmp_path / "annotated.png"
    Image.new("RGB", (360, 640), (20, 24, 34)).save(src)
    annotate_finding_screenshot(
        source_path=src,
        output_path=out,
        severity=Severity.BLOCKER,
        label="BLOCKER: text message dialog overflows by 149px",
        bbox=BoundingBox(0.06, 0.34, 0.88, 0.25),
    )
    assert out.is_file()
    with Image.open(out) as img:
        assert img.size == (360, 640)


def test_parse_agent_json_handles_fenced_response() -> None:
    raw = """```json
    {
      "screen_name": "Messages Dialog",
      "notes": "Dialog overflows on Swedish",
      "action": {"kind": "tap", "target": "Cancel", "value": "", "reason": "Dismiss dialog"},
      "findings": [
        {
          "severity": "BLOCKER",
          "category": "layout_overflow",
          "screen": "Messages Dialog",
          "summary": "text message dialog overflows by 149px",
          "overflow_px": 149,
          "steps_to_reproduce": ["Open Messages", "Tap Quick Reply"],
          "bbox": {"x": 0.05, "y": 0.35, "width": 0.9, "height": 0.2, "normalized": true}
        }
      ]
    }
    ```"""
    decision = parse_agent_json(raw)
    assert decision.screen_name == "Messages Dialog"
    assert decision.action.kind == "tap"
    assert len(decision.findings) == 1
    assert decision.findings[0].severity == Severity.BLOCKER


def test_end_to_end_demo_run_and_aggregation(tmp_path: Path) -> None:
    cfg = load_config()
    cfg.app.path = ""  # Exercise buggy demo baseline for deduplication & reporting checks
    apply_subset_filters(cfg, num_testers=6, backend="demo", driver="demo", output_dir=str(tmp_path))
    assignments = build_tester_matrix(cfg)
    results = asyncio.run(run_all_testers(cfg, assignments, tmp_path))
    assert len(results) == 6

    reloaded = load_tester_results(tmp_path)
    assert len(reloaded) == 6

    all_findings = [f for r in reloaded for f in r.findings]
    assert len(all_findings) > 0
    deduped = deduplicate_findings(all_findings)
    assert len(deduped) < len(all_findings)  # deduplication actually merged duplicates

    json_path = write_json_report(tmp_path / "report.json", app_name=cfg.app.name, results=reloaded, deduplicated=deduped)
    md_path = write_markdown_report(tmp_path / "report.md", app_name=cfg.app.name, results=reloaded, deduplicated=deduped)
    html_path = write_html_dashboard(tmp_path / "dashboard.html", app_name=cfg.app.name, results=reloaded, deduplicated=deduped)

    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert data["summary"]["total_testers"] == 6
    assert "Deduplicated Findings" in md_path.read_text(encoding="utf-8")
    assert "Parallel Tester Fleet" in html_path.read_text(encoding="utf-8")


def test_fixed_sample_flutter_app_passes_all_20_testers_clean(tmp_path: Path) -> None:
    cfg = load_config("config.example.yaml")
    apply_subset_filters(cfg, num_testers=20, backend="demo", driver="demo", output_dir=str(tmp_path))
    assignments = build_tester_matrix(cfg)
    results = asyncio.run(run_all_testers(cfg, assignments, tmp_path))
    assert len(results) == 20
    assert all(r.status == "passed" for r in results)
    assert sum(len(r.findings) for r in results) == 0
