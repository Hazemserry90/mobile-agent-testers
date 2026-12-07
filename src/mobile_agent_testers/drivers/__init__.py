"""Registry for pluggable mobile device automation drivers."""

from __future__ import annotations

from pathlib import Path

from ..models import TesterAssignment
from .base import DeviceDriver
from .maestro_driver import MaestroDriver
from .sample_app_driver import SampleAppDriver

DRIVER_REGISTRY: dict[str, type[DeviceDriver]] = {
    "maestro": MaestroDriver,
    "demo": SampleAppDriver,
}


def create_driver(
    name: str,
    *,
    assignment: TesterAssignment,
    work_dir: Path,
    app_id: str,
    app_path: str = "",
    binary_path: str = "",
    device_serial: str = "",
) -> DeviceDriver:
    key = name.strip().lower()
    if key not in DRIVER_REGISTRY:
        raise ValueError(f"Unknown driver {name!r}. Available: {sorted(DRIVER_REGISTRY)}")
    if key == "maestro":
        return MaestroDriver(
            assignment=assignment,
            work_dir=work_dir,
            app_id=app_id,
            binary_path=binary_path,
            device_serial=device_serial,
        )
    return SampleAppDriver(assignment=assignment, work_dir=work_dir, app_id=app_id, app_path=app_path)
