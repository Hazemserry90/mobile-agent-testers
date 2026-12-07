"""Markdown report generator for pull requests, GitHub Actions summaries, and archives."""

from __future__ import annotations

from pathlib import Path

from ..models import DeduplicatedFinding, Severity, TesterRunResult


def write_markdown_report(
    output_path: Path,
    *,
    app_name: str,
    results: list[TesterRunResult],
    deduplicated: list[DeduplicatedFinding],
) -> Path:
    blockers = sum(1 for b in deduplicated if b.severity == Severity.BLOCKER)
    majors = sum(1 for b in deduplicated if b.severity == Severity.MAJOR)
    minors = sum(1 for b in deduplicated if b.severity == Severity.MINOR)
    raw_total = sum(len(r.findings) for r in results)

    lines: list[str] = [
        f"# Mobile Agent Testers Report — {app_name}",
        "",
        "## Executive Summary",
        "",
        "| Metric | Value |",
        "| :--- | ---: |",
        f"| Parallel AI Testers | {len(results)} |",
        f"| Unique Bugs (Deduplicated) | {len(deduplicated)} *(merged from {raw_total} raw findings)* |",
        f"| BLOCKER | {blockers} |",
        f"| MAJOR | {majors} |",
        f"| MINOR | {minors} |",
        "",
        "## Deduplicated Findings",
        "",
    ]

    if not deduplicated:
        lines.append("No issues found across all tested devices, locales, and personas.")
    else:
        for bug in deduplicated:
            lines.extend(
                [
                    f"### {bug.id} — {bug.one_liner}",
                    "",
                    f"- **Severity:** `{bug.severity.value}`",
                    f"- **Category:** `{bug.category}` · **Screen:** `{bug.screen}`",
                    f"- **Affected Devices ({len(bug.affected_devices)}):** {', '.join(bug.affected_devices)}",
                    f"- **Affected Languages ({len(bug.affected_locales)}):** {', '.join(bug.affected_locales)}",
                    f"- **Personas:** {', '.join(bug.affected_personas)}",
                    f"- **Occurrences Merged:** {bug.occurrence_count}",
                    "- **Steps to Reproduce:**",
                ]
            )
            for idx, step in enumerate(bug.steps_to_reproduce, start=1):
                lines.append(f"  {idx}. {step}")
            if bug.primary_screenshot:
                lines.append(f"- **Annotated Screenshot:** `{bug.primary_screenshot}`")
            lines.append("")

    lines.extend(
        [
            "## Device & Persona Coverage",
            "",
            "| # | Device | OS | Locale | Persona | Status | Steps | Findings |",
            "| ---: | :--- | :--- | :--- | :--- | :--- | ---: | ---: |",
        ]
    )
    for r in results:
        rtl_tag = " (RTL)" if r.locale.rtl else ""
        lines.append(
            f"| {r.index} | {r.device.name} | {r.device.os_version} | "
            f"{r.locale.name}{rtl_tag} | {r.persona.name}, {r.persona.age} | "
            f"`{r.status}` | {r.steps_taken} | {len(r.findings)} |"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path
