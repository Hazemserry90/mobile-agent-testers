"""Base interface for pluggable mobile device automation drivers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..models import TesterAssignment, UIAction


@dataclass(slots=True)
class ScreenState:
    screen_name: str
    screenshot_path: Path
    ui_hierarchy: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class DeviceDriver(ABC):
    """Pluggable interface for driving Android/iOS emulators, Maestro, or cloud device farms."""

    name: str = "base"

    def __init__(self, assignment: TesterAssignment, work_dir: Path, app_id: str) -> None:
        self.assignment = assignment
        self.work_dir = work_dir
        self.app_id = app_id
        self.screenshots_dir = work_dir / "screenshots"
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    async def start(self) -> None:
        """Provision device locale/font-scale and launch the app under test."""

    @abstractmethod
    async def capture(self, step_index: int) -> ScreenState:
        """Capture a PNG screenshot and UI hierarchy snapshot."""

    @abstractmethod
    async def perform(self, action: UIAction) -> None:
        """Execute a UI action (tap, type, scroll, back, navigate, wait)."""

    @abstractmethod
    async def stop(self) -> None:
        """Clean up emulator/simulator session resources."""
