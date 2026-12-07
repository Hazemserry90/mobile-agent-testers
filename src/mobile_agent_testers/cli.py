"""Command-line interface for mobile-agent-testers."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from .config import apply_subset_filters, load_config
from .deduplicator import deduplicate_findings
from .matrix import build_tester_matrix, to_github_actions_matrix
from .presets import DEVICE_PRESETS, LOCALE_PRESETS, PERSONA_PRESETS
from .reporters import (
    load_tester_results,
    write_html_dashboard,
    write_json_report,
    write_markdown_report,
)
from .runner import run_all_testers, run_single_tester


def _split_csv(value: str | None) -> list[str] | None:
    if not value:
        return None
    return [part.strip() for part in value.split(",") if part.strip()]


def _add_filter_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("-c", "--config", help="Path to YAML config file (optional; uses defaults if omitted).")
    parser.add_argument("-n", "--count", type=int, help="Number of parallel testers to run (default: 20).")
    parser.add_argument("--devices", help="Comma-separated subset of device preset IDs or names.")
    parser.add_argument("--locales", help="Comma-separated subset of locale codes or names (e.g. sv-SE,de-DE,ar-SA).")
    parser.add_argument("--personas", help="Comma-separated subset of persona preset IDs or names.")
    parser.add_argument("--platform", choices=["android", "ios"], help="Filter to Android or iOS devices only.")
    parser.add_argument("--backend", choices=["gemini", "anthropic", "claude-cli", "demo"], help="Override AI backend.")
    parser.add_argument("--driver", choices=["maestro", "demo"], help="Override device driver.")
    parser.add_argument("-o", "--output", help="Output directory for screenshots and reports.")


def _cmd_plan(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    apply_subset_filters(
        cfg,
        num_testers=args.count,
        device_ids=_split_csv(args.devices),
        locale_codes=_split_csv(args.locales),
        persona_ids=_split_csv(args.personas),
        platform=args.platform,
        backend=args.backend,
        driver=args.driver,
        output_dir=args.output,
    )
    assignments = build_tester_matrix(cfg)
    if args.github_matrix:
        print(json.dumps(to_github_actions_matrix(assignments)))
        return 0
    for item in assignments:
        rtl = " [RTL]" if item.locale.rtl else ""
        print(
            f"#{item.index:02d}  {item.tester_id:38s} | {item.device.name:24s} ({item.device.platform.value}) | "
            f"{item.locale.name}{rtl:6s} | {item.persona.summary}"
        )
    return 0


def _cmd_run(args: argparse.Namespace) -> int:
    cfg = load_config(args.config)
    apply_subset_filters(
        cfg,
        num_testers=args.count,
        device_ids=_split_csv(args.devices),
        locale_codes=_split_csv(args.locales),
        persona_ids=_split_csv(args.personas),
        platform=args.platform,
        backend=args.backend,
        driver=args.driver,
        output_dir=args.output,
    )
    assignments = build_tester_matrix(cfg)
    output_dir = Path(cfg.runner.output_dir)

    if args.tester_index is not None:
        match = [a for a in assignments if a.index == args.tester_index]
        if not match:
            raise SystemExit(f"Tester index {args.tester_index} out of range (1..{len(assignments)})")
        result = asyncio.run(run_single_tester(cfg, match[0], output_dir, device_serial=args.device_serial or ""))
        print(
            f"[{result.tester_id}] status={result.status} steps={result.steps_taken} "
            f"findings={len(result.findings)} ({result.duration_seconds:.1f}s)"
        )
        return 0

    results = asyncio.run(run_all_testers(cfg, assignments, output_dir))
    all_findings = [f for r in results for f in r.findings]
    deduped = deduplicate_findings(all_findings)

    json_path = write_json_report(output_dir / "report.json", app_name=cfg.app.name, results=results, deduplicated=deduped)
    md_path = write_markdown_report(output_dir / "report.md", app_name=cfg.app.name, results=results, deduplicated=deduped)
    html_path = write_html_dashboard(output_dir / "dashboard.html", app_name=cfg.app.name, results=results, deduplicated=deduped)

    print(f"Completed {len(results)} testers -> {len(deduped)} unique bugs (from {len(all_findings)} raw findings).")
    print(f"  Dashboard : {html_path}")
    print(f"  Markdown  : {md_path}")
    print(f"  JSON      : {json_path}")
    for bug in deduped[:6]:
        print(f"  - {bug.one_liner}")
    return 0


def _cmd_aggregate(args: argparse.Namespace) -> int:
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output or input_dir)
    results = load_tester_results(input_dir)
    if not results:
        raise SystemExit(f"No tester result.json files found under {input_dir}")
    all_findings = [f for r in results for f in r.findings]
    deduped = deduplicate_findings(all_findings)

    json_path = write_json_report(output_dir / "report.json", app_name=args.app_name, results=results, deduplicated=deduped)
    md_path = write_markdown_report(output_dir / "report.md", app_name=args.app_name, results=results, deduplicated=deduped)
    html_path = write_html_dashboard(output_dir / "dashboard.html", app_name=args.app_name, results=results, deduplicated=deduped)

    print(f"Aggregated {len(results)} testers -> {len(deduped)} unique bugs (from {len(all_findings)} raw findings).")
    print(f"  Dashboard : {html_path}")
    print(f"  Markdown  : {md_path}")
    print(f"  JSON      : {json_path}")
    return 0


def _cmd_presets(_args: argparse.Namespace) -> int:
    print("Devices:")
    for d in DEVICE_PRESETS.values():
        print(f"  - {d.id:22s} {d.name:28s} ({d.platform.value}, {d.os_version}, {d.width_px}x{d.height_px})")
    print("\nLocales:")
    for loc in LOCALE_PRESETS.values():
        rtl = "RTL" if loc.rtl else "LTR"
        print(f"  - {loc.code:8s} {loc.name:18s} ({rtl}, text expansion {loc.text_expansion:.2f}x)")
    print("\nPersonas:")
    for p in PERSONA_PRESETS.values():
        print(f"  - {p.id:20s} {p.summary}")
    return 0


def _cmd_demo(args: argparse.Namespace) -> int:
    args.config = args.config or None
    args.backend = "demo"
    args.driver = "demo"
    args.output = args.output or "demo-results"
    args.tester_index = None
    args.device_serial = ""
    return _cmd_run(args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mobile-agent-testers",
        description="Test any mobile app with parallel AI user-persona agents across devices and languages.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_plan = sub.add_parser("plan", help="Preview tester matrix or emit GitHub Actions matrix JSON.")
    _add_filter_args(p_plan)
    p_plan.add_argument("--github-matrix", action="store_true", help="Emit JSON for GitHub Actions strategy.matrix.")
    p_plan.set_defaults(func=_cmd_plan)

    p_run = sub.add_parser("run", help="Execute testers and generate reports + live HTML dashboard.")
    _add_filter_args(p_run)
    p_run.add_argument("--tester-index", type=int, help="Run only one 1-based tester shard (for CI matrix jobs).")
    p_run.add_argument("--device-serial", help="Optional adb serial or iOS simulator UDID for Maestro.")
    p_run.set_defaults(func=_cmd_run)

    p_agg = sub.add_parser("aggregate", help="Merge per-tester result.json files into deduplicated reports.")
    p_agg.add_argument("input_dir", help="Directory containing per-tester result.json artifacts.")
    p_agg.add_argument("-o", "--output", help="Output directory (defaults to input_dir).")
    p_agg.add_argument("--app-name", default="Mobile App", help="App display name for reports.")
    p_agg.set_defaults(func=_cmd_aggregate)

    p_presets = sub.add_parser("presets", help="List built-in device, locale, and persona presets.")
    p_presets.set_defaults(func=_cmd_presets)

    p_demo = sub.add_parser("demo", help="Run a zero-emulator 20-tester demo against the sample Flutter app.")
    _add_filter_args(p_demo)
    p_demo.set_defaults(func=_cmd_demo)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
