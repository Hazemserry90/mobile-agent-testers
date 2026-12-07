"""Core typed data models for mobile-agent-testers."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    BLOCKER = "BLOCKER"
    MAJOR = "MAJOR"
    MINOR = "MINOR"

    @property
    def rank(self) -> int:
        return {
            Severity.BLOCKER: 3,
            Severity.MAJOR: 2,
            Severity.MINOR: 1,
        }[self]


class Platform(str, Enum):
    ANDROID = "android"
    IOS = "ios"


@dataclass(slots=True)
class DeviceProfile:
    id: str
    name: str
    platform: Platform
    os_version: str
    width_px: int
    height_px: int
    density_dpi: int
    form_factor: str = "phone"  # phone | tablet | small_phone | foldable
    avd_device: str = ""  # Android AVD hardware profile (e.g. pixel_8)
    simctl_device: str = ""  # iOS Simulator device name (e.g. iPhone SE (3rd generation))

    @property
    def logical_width(self) -> int:
        scale = max(1.0, self.density_dpi / 160.0)
        return int(round(self.width_px / scale))

    @property
    def logical_height(self) -> int:
        scale = max(1.0, self.density_dpi / 160.0)
        return int(round(self.height_px / scale))

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["platform"] = self.platform.value
        return data


@dataclass(slots=True)
class LocaleProfile:
    code: str  # e.g. "sv-SE", "de-DE", "ar-SA"
    name: str  # e.g. "Swedish", "German", "Arabic"
    rtl: bool = False
    text_expansion: float = 1.0  # >1.0 for German/Swedish/Finnish long-text languages

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Persona:
    id: str
    name: str
    age: int
    tech_comfort: str  # low | medium | high | power_user
    font_scale: float = 1.0  # 1.0 normal, 1.3-1.5 large accessibility font
    accessibility_needs: list[str] = field(default_factory=list)
    habits: str = ""

    @property
    def summary(self) -> str:
        needs = ", ".join(self.accessibility_needs) if self.accessibility_needs else "standard"
        return f"{self.name}, {self.age}, {self.tech_comfort} tech comfort ({needs})"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class BoundingBox:
    """Normalized [0..1] or pixel coordinates for marking an issue on a screenshot."""

    x: float
    y: float
    width: float
    height: float
    normalized: bool = True

    def to_pixels(self, img_w: int, img_h: int) -> tuple[int, int, int, int]:
        if self.normalized:
            x1 = int(max(0, min(img_w - 1, self.x * img_w)))
            y1 = int(max(0, min(img_h - 1, self.y * img_h)))
            x2 = int(max(x1 + 4, min(img_w - 1, (self.x + self.width) * img_w)))
            y2 = int(max(y1 + 4, min(img_h - 1, (self.y + self.height) * img_h)))
            return (x1, y1, x2, y2)
        x1 = int(max(0, min(img_w - 1, self.x)))
        y1 = int(max(0, min(img_h - 1, self.y)))
        x2 = int(max(x1 + 4, min(img_w - 1, self.x + self.width)))
        y2 = int(max(y1 + 4, min(img_h - 1, self.y + self.height)))
        return (x1, y1, x2, y2)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class UIAction:
    kind: str  # tap | type | scroll | back | navigate | wait | done
    target: str = ""  # element text/id or "x,y"
    value: str = ""  # text to type or scroll direction ("down" | "up")
    reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class Finding:
    id: str
    severity: Severity
    category: str  # layout_overflow | broken_navigation | crash | untranslated | truncated | accessibility | ux | dead_end
    screen: str
    summary: str  # concise issue description without prefix
    device_name: str
    device_id: str
    platform: str
    os_version: str
    locale_code: str
    locale_name: str
    persona_name: str
    persona_summary: str
    steps_to_reproduce: list[str]
    screenshot_path: str = ""
    annotated_screenshot_path: str = ""
    bbox: BoundingBox | None = None
    overflow_px: int | None = None

    @property
    def one_liner(self) -> str:
        return f"{self.severity.value} · {self.device_name} · {self.locale_name}: {self.summary}"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["severity"] = self.severity.value
        data["one_liner"] = self.one_liner
        return data


@dataclass(slots=True)
class DeduplicatedFinding:
    id: str
    fingerprint: str
    severity: Severity
    category: str
    screen: str
    summary: str
    affected_devices: list[str]
    affected_locales: list[str]
    affected_personas: list[str]
    occurrence_count: int
    steps_to_reproduce: list[str]
    primary_screenshot: str
    evidence: list[dict[str, Any]] = field(default_factory=list)

    @property
    def one_liner(self) -> str:
        if len(self.affected_devices) == 1 and len(self.affected_locales) == 1:
            return f"{self.severity.value} · {self.affected_devices[0]} · {self.affected_locales[0]}: {self.summary}"
        devices_label = ", ".join(self.affected_devices[:3])
        if len(self.affected_devices) > 3:
            devices_label += f" (+{len(self.affected_devices) - 3} more)"
        locales_label = ", ".join(self.affected_locales[:3])
        if len(self.affected_locales) > 3:
            locales_label += f" (+{len(self.affected_locales) - 3} more)"
        return f"{self.severity.value} · {devices_label} · {locales_label}: {self.summary}"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["severity"] = self.severity.value
        data["one_liner"] = self.one_liner
        return data


@dataclass(slots=True)
class TesterAssignment:
    index: int
    tester_id: str
    device: DeviceProfile
    locale: LocaleProfile
    persona: Persona
    goals: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "tester_id": self.tester_id,
            "device": self.device.to_dict(),
            "locale": self.locale.to_dict(),
            "persona": self.persona.to_dict(),
            "goals": list(self.goals),
        }


@dataclass(slots=True)
class TesterRunResult:
    tester_id: str
    index: int
    device: DeviceProfile
    locale: LocaleProfile
    persona: Persona
    status: str  # passed | issues_found | crashed | error
    steps_taken: int
    duration_seconds: float
    latest_screenshot: str
    findings: list[Finding] = field(default_factory=list)
    action_log: list[dict[str, Any]] = field(default_factory=list)
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "tester_id": self.tester_id,
            "index": self.index,
            "device": self.device.to_dict(),
            "locale": self.locale.to_dict(),
            "persona": self.persona.to_dict(),
            "status": self.status,
            "steps_taken": self.steps_taken,
            "duration_seconds": round(self.duration_seconds, 2),
            "latest_screenshot": self.latest_screenshot,
            "findings": [f.to_dict() for f in self.findings],
            "action_log": self.action_log,
            "error_message": self.error_message,
        }
