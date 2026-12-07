"""YAML configuration loader, preset resolution, and CLI subset filtering."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .models import DeviceProfile, LocaleProfile, Persona, Platform
from .presets import DEVICE_PRESETS, LOCALE_PRESETS, PERSONA_PRESETS


@dataclass(slots=True)
class AppConfig:
    name: str = "Sample App"
    framework: str = "flutter"  # flutter | react-native | native
    path: str = "examples/sample-flutter-app"
    app_id: str = "com.example.panelchat"
    build_command: str = ""
    android_apk: str = ""
    ios_app: str = ""


@dataclass(slots=True)
class RunnerConfig:
    num_testers: int = 20
    max_steps_per_tester: int = 8
    parallel_workers: int = 4
    backend: str = "gemini"  # gemini | anthropic | claude-cli | demo
    model: str = ""
    driver: str = "maestro"  # maestro | demo
    output_dir: str = "mat-results"
    seed: int = 42


@dataclass(slots=True)
class TestConfig:
    app: AppConfig = field(default_factory=AppConfig)
    runner: RunnerConfig = field(default_factory=RunnerConfig)
    devices: list[DeviceProfile] = field(default_factory=list)
    locales: list[LocaleProfile] = field(default_factory=list)
    personas: list[Persona] = field(default_factory=list)
    goals: list[str] = field(default_factory=list)


def _resolve_devices(raw: list[Any] | None) -> list[DeviceProfile]:
    if not raw:
        return list(DEVICE_PRESETS.values())
    resolved: list[DeviceProfile] = []
    for item in raw:
        if isinstance(item, str):
            if item not in DEVICE_PRESETS:
                raise ValueError(f"Unknown device preset: {item!r}. Available: {sorted(DEVICE_PRESETS)}")
            resolved.append(DEVICE_PRESETS[item])
        elif isinstance(item, dict):
            base = DEVICE_PRESETS.get(item.get("preset", ""))
            platform = Platform(item.get("platform", base.platform.value if base else "android"))
            resolved.append(
                DeviceProfile(
                    id=item["id"],
                    name=item.get("name", item["id"]),
                    platform=platform,
                    os_version=item.get("os_version", base.os_version if base else "Android 14"),
                    width_px=int(item.get("width_px", base.width_px if base else 1080)),
                    height_px=int(item.get("height_px", base.height_px if base else 2400)),
                    density_dpi=int(item.get("density_dpi", base.density_dpi if base else 420)),
                    form_factor=item.get("form_factor", base.form_factor if base else "phone"),
                    avd_device=item.get("avd_device", base.avd_device if base else "pixel_8"),
                    simctl_device=item.get("simctl_device", base.simctl_device if base else "iPhone 15"),
                )
            )
        else:
            raise ValueError(f"Invalid device entry: {item!r}")
    return resolved


def _resolve_locales(raw: list[Any] | None) -> list[LocaleProfile]:
    if not raw:
        return list(LOCALE_PRESETS.values())
    resolved: list[LocaleProfile] = []
    for item in raw:
        if isinstance(item, str):
            if item not in LOCALE_PRESETS:
                raise ValueError(f"Unknown locale preset: {item!r}. Available: {sorted(LOCALE_PRESETS)}")
            resolved.append(LOCALE_PRESETS[item])
        elif isinstance(item, dict):
            code = item["code"]
            base = LOCALE_PRESETS.get(code)
            resolved.append(
                LocaleProfile(
                    code=code,
                    name=item.get("name", base.name if base else code),
                    rtl=bool(item.get("rtl", base.rtl if base else False)),
                    text_expansion=float(item.get("text_expansion", base.text_expansion if base else 1.0)),
                )
            )
        else:
            raise ValueError(f"Invalid locale entry: {item!r}")
    return resolved


def _resolve_personas(raw: list[Any] | None) -> list[Persona]:
    if not raw:
        return list(PERSONA_PRESETS.values())
    resolved: list[Persona] = []
    for item in raw:
        if isinstance(item, str):
            if item not in PERSONA_PRESETS:
                raise ValueError(f"Unknown persona preset: {item!r}. Available: {sorted(PERSONA_PRESETS)}")
            resolved.append(PERSONA_PRESETS[item])
        elif isinstance(item, dict):
            resolved.append(
                Persona(
                    id=item["id"],
                    name=item["name"],
                    age=int(item.get("age", 30)),
                    tech_comfort=item.get("tech_comfort", "medium"),
                    font_scale=float(item.get("font_scale", 1.0)),
                    accessibility_needs=list(item.get("accessibility_needs", [])),
                    habits=item.get("habits", ""),
                )
            )
        else:
            raise ValueError(f"Invalid persona entry: {item!r}")
    return resolved


def load_config(path: str | Path | None = None) -> TestConfig:
    data: dict[str, Any] = {}
    if path is not None:
        cfg_path = Path(path)
        if not cfg_path.is_file():
            raise FileNotFoundError(f"Config file not found: {cfg_path}")
        data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}

    app_raw = data.get("app", {})
    runner_raw = data.get("runner", {})
    app = AppConfig(
        name=app_raw.get("name", "Sample App"),
        framework=app_raw.get("framework", "flutter"),
        path=app_raw.get("path", "examples/sample-flutter-app"),
        app_id=app_raw.get("app_id", "com.example.panelchat"),
        build_command=app_raw.get("build_command", ""),
        android_apk=app_raw.get("android_apk", ""),
        ios_app=app_raw.get("ios_app", ""),
    )
    runner = RunnerConfig(
        num_testers=int(runner_raw.get("num_testers", data.get("num_testers", 20))),
        max_steps_per_tester=int(runner_raw.get("max_steps_per_tester", 8)),
        parallel_workers=int(runner_raw.get("parallel_workers", 4)),
        backend=runner_raw.get("backend", "gemini"),
        model=runner_raw.get("model", ""),
        driver=runner_raw.get("driver", "maestro"),
        output_dir=runner_raw.get("output_dir", "mat-results"),
        seed=int(runner_raw.get("seed", 42)),
    )
    goals = list(
        data.get(
            "goals",
            [
                "Complete onboarding and sign in",
                "Open a message conversation and send a reply",
                "Navigate to Settings, change language/preferences, and return cleanly",
                "Complete the upgrade/checkout flow without dead ends",
            ],
        )
    )
    return TestConfig(
        app=app,
        runner=runner,
        devices=_resolve_devices(data.get("devices")),
        locales=_resolve_locales(data.get("locales")),
        personas=_resolve_personas(data.get("personas")),
        goals=goals,
    )


def apply_subset_filters(
    config: TestConfig,
    *,
    num_testers: int | None = None,
    device_ids: list[str] | None = None,
    locale_codes: list[str] | None = None,
    persona_ids: list[str] | None = None,
    platform: str | None = None,
    backend: str | None = None,
    driver: str | None = None,
    output_dir: str | None = None,
) -> TestConfig:
    if device_ids:
        wanted = {d.strip().lower() for d in device_ids if d.strip()}
        config.devices = [d for d in config.devices if d.id.lower() in wanted or d.name.lower() in wanted]
        if not config.devices:
            raise ValueError(f"No configured devices match filter: {sorted(wanted)}")
    if platform:
        plat = Platform(platform.lower())
        config.devices = [d for d in config.devices if d.platform == plat]
        if not config.devices:
            raise ValueError(f"No configured devices match platform: {platform}")
    if locale_codes:
        wanted = {c.strip().lower() for c in locale_codes if c.strip()}
        config.locales = [
            loc for loc in config.locales if loc.code.lower() in wanted or loc.name.lower() in wanted
        ]
        if not config.locales:
            raise ValueError(f"No configured locales match filter: {sorted(wanted)}")
    if persona_ids:
        wanted = {p.strip().lower() for p in persona_ids if p.strip()}
        config.personas = [
            p for p in config.personas if p.id.lower() in wanted or p.name.lower() in wanted
        ]
        if not config.personas:
            raise ValueError(f"No configured personas match filter: {sorted(wanted)}")
    if num_testers is not None:
        config.runner.num_testers = max(1, num_testers)
    if backend:
        config.runner.backend = backend
    if driver:
        config.runner.driver = driver
    if output_dir:
        config.runner.output_dir = output_dir
    return config
