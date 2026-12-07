"""Cross-device finding deduplication and clustering."""

from __future__ import annotations

import hashlib
import re
from collections import defaultdict

from .models import DeduplicatedFinding, Finding


def _canonicalize_summary(text: str) -> str:
    lowered = text.lower().strip()
    lowered = re.sub(r"\b\d+(?:\.\d+)?\s*(?:px|dp|sp|x|%)\b", "<n>", lowered)
    lowered = re.sub(r"'[^']+'", "'<str>'", lowered)
    lowered = re.sub(r"[^a-z0-9<>\s]+", " ", lowered)
    return re.sub(r"\s+", " ", lowered).strip()


def finding_fingerprint(finding: Finding) -> str:
    canonical = f"{finding.screen.lower().strip()}|{finding.category.lower().strip()}|{_canonicalize_summary(finding.summary)}"
    return hashlib.sha1(canonical.encode("utf-8")).hexdigest()[:12]


def deduplicate_findings(findings: list[Finding]) -> list[DeduplicatedFinding]:
    """Merge identical findings hit across multiple testers, preserving highest severity."""
    groups: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        groups[finding_fingerprint(finding)].append(finding)

    merged: list[DeduplicatedFinding] = []
    for idx, (fp, items) in enumerate(groups.items(), start=1):
        items_sorted = sorted(items, key=lambda f: (-f.severity.rank, -(f.overflow_px or 0), f.device_name))
        primary = items_sorted[0]

        devices = list(dict.fromkeys(f.device_name for f in items_sorted))
        locales = list(dict.fromkeys(f.locale_name for f in items_sorted))
        personas = list(dict.fromkeys(f.persona_name for f in items_sorted))
        evidence = [
            {
                "finding_id": f.id,
                "severity": f.severity.value,
                "device": f.device_name,
                "os_version": f.os_version,
                "locale": f.locale_name,
                "locale_code": f.locale_code,
                "persona": f.persona_summary,
                "summary": f.summary,
                "one_liner": f.one_liner,
                "screenshot": f.annotated_screenshot_path or f.screenshot_path,
            }
            for f in items_sorted
        ]

        merged.append(
            DeduplicatedFinding(
                id=f"BUG-{idx:03d}",
                fingerprint=fp,
                severity=primary.severity,
                category=primary.category,
                screen=primary.screen,
                summary=primary.summary,
                affected_devices=devices,
                affected_locales=locales,
                affected_personas=personas,
                occurrence_count=len(items_sorted),
                steps_to_reproduce=primary.steps_to_reproduce,
                primary_screenshot=primary.annotated_screenshot_path or primary.screenshot_path,
                evidence=evidence,
            )
        )

    merged.sort(key=lambda b: (-b.severity.rank, -b.occurrence_count, b.screen, b.id))
    for i, item in enumerate(merged, start=1):
        item.id = f"BUG-{i:03d}"
    return merged
