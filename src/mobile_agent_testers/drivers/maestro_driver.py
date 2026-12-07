"""Unified Android + iOS device driver powered by Maestro CLI."""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path

import yaml

from ..models import Platform, TesterAssignment, UIAction
from .base import DeviceDriver, ScreenState


class MaestroDriver(DeviceDriver):
    """Drives Android emulators and iOS simulators uniformly via Maestro CLI.

    OS-level locale, RTL, and accessibility font scale are applied via lightweight
    `adb` (Android) or `xcrun simctl` (iOS) calls before Maestro launches the app.
    """

    name = "maestro"

    def __init__(
        self,
        assignment: TesterAssignment,
        work_dir: Path,
        app_id: str,
        *,
        binary_path: str = "",
        device_serial: str = "",
    ) -> None:
        super().__init__(assignment, work_dir, app_id)
        self.binary_path = binary_path
        self.device_serial = device_serial
        self.flows_dir = work_dir / "maestro_flows"
        self.flows_dir.mkdir(parents=True, exist_ok=True)

    async def _run(self, *args: str, check: bool = True) -> str:
        proc = await asyncio.create_subprocess_exec(
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await proc.communicate()
        out = stdout.decode("utf-8", errors="replace")
        err = stderr.decode("utf-8", errors="replace")
        if check and proc.returncode != 0:
            raise RuntimeError(f"Command failed ({' '.join(args)}): {err.strip() or out.strip()}")
        return out

    def _maestro_cmd(self, *subargs: str) -> list[str]:
        maestro_bin = shutil.which("maestro") or "maestro"
        cmd = [maestro_bin]
        if self.device_serial:
            cmd.extend(["--device", self.device_serial])
        cmd.extend(subargs)
        return cmd

    def _write_flow(self, name: str, steps: list[dict | str]) -> Path:
        flow_path = self.flows_dir / f"{name}.yaml"
        header = yaml.safe_dump({"appId": self.app_id}, sort_keys=False)
        body = yaml.safe_dump(steps, sort_keys=False, allow_unicode=True)
        flow_path.write_text(f"{header}---\n{body}", encoding="utf-8")
        return flow_path

    async def _configure_android_environment(self) -> None:
        adb = shutil.which("adb")
        if not adb:
            return
        prefix = [adb] + (["-s", self.device_serial] if self.device_serial else [])
        loc = self.assignment.locale
        per = self.assignment.persona
        await self._run(*prefix, "shell", "settings", "put", "system", "font_scale", f"{per.font_scale:.2f}", check=False)
        await self._run(*prefix, "shell", "setprop", "persist.sys.locale", loc.code, check=False)
        if loc.rtl:
            await self._run(*prefix, "shell", "settings", "put", "global", "debug.force_rtl", "1", check=False)
        if self.binary_path and Path(self.binary_path).is_file():
            await self._run(*prefix, "install", "-r", self.binary_path, check=True)

    async def _configure_ios_environment(self) -> None:
        xcrun = shutil.which("xcrun")
        if not xcrun:
            return
        target = self.device_serial or "booted"
        loc = self.assignment.locale
        lang = loc.code.split("-")[0]
        await self._run(
            xcrun, "simctl", "spawn", target, "defaults", "write",
            "Apple Global Domain", "AppleLanguages", "-array", lang,
            check=False,
        )
        await self._run(
            xcrun, "simctl", "spawn", target, "defaults", "write",
            "Apple Global Domain", "AppleLocale", "-string", loc.code.replace("-", "_"),
            check=False,
        )
        if self.binary_path and Path(self.binary_path).exists():
            await self._run(xcrun, "simctl", "install", target, self.binary_path, check=True)

    async def start(self) -> None:
        if not shutil.which("maestro"):
            raise RuntimeError(
                "Maestro CLI (`maestro`) is not installed. Install it via:\n"
                "  curl -Ls 'https://get.maestro.mobile.dev' | bash\n"
                "Or run with `--driver demo --backend demo` for the zero-emulator demo."
            )
        if self.assignment.device.platform == Platform.ANDROID:
            await self._configure_android_environment()
        else:
            await self._configure_ios_environment()

        flow = self._write_flow("00_launch", [{"launchApp": {"clearState": True}}])
        await self._run(*self._maestro_cmd("test", str(flow)))

    async def capture(self, step_index: int) -> ScreenState:
        shot_base = self.screenshots_dir / f"step_{step_index:02d}"
        shot_path = shot_base.with_suffix(".png")
        flow = self._write_flow(f"capture_{step_index:02d}", [{"takeScreenshot": str(shot_base)}])
        await self._run(*self._maestro_cmd("test", str(flow)), check=False)

        if not shot_path.is_file():
            if self.assignment.device.platform == Platform.ANDROID and shutil.which("adb"):
                adb = shutil.which("adb") or "adb"
                prefix = [adb] + (["-s", self.device_serial] if self.device_serial else [])
                proc = await asyncio.create_subprocess_exec(
                    *prefix, "exec-out", "screencap", "-p",
                    stdout=asyncio.subprocess.PIPE,
                )
                raw_png, _ = await proc.communicate()
                shot_path.write_bytes(raw_png)
            elif shutil.which("xcrun"):
                target = self.device_serial or "booted"
                await self._run("xcrun", "simctl", "io", target, "screenshot", str(shot_path), check=False)

        hierarchy = await self._run(*self._maestro_cmd("hierarchy"), check=False)
        return ScreenState(
            screen_name=f"step_{step_index:02d}",
            screenshot_path=shot_path,
            ui_hierarchy=hierarchy,
            metadata={"driver": "maestro"},
        )

    async def perform(self, action: UIAction) -> None:
        steps: list[dict | str] = []
        if action.kind == "tap":
            if "," in action.target:
                parts = [p.strip() for p in action.target.split(",", 1)]
                steps.append({"tapOn": {"point": f"{parts[0]},{parts[1]}"}})
            else:
                steps.append({"tapOn": action.target})
        elif action.kind == "type":
            if action.target:
                steps.append({"tapOn": action.target})
            steps.append({"inputText": action.value})
        elif action.kind == "scroll":
            direction = action.value.upper() if action.value else "DOWN"
            if direction not in {"UP", "DOWN", "LEFT", "RIGHT"}:
                direction = "DOWN"
            steps.append({"swipe": {"direction": direction}})
        elif action.kind == "back":
            steps.append("back")
        elif action.kind == "wait":
            steps.append({"extendedWaitUntil": {"visible": action.target or ".*", "timeout": 3000}})
        else:
            return

        flow = self._write_flow(f"act_{action.kind}", steps)
        await self._run(*self._maestro_cmd("test", str(flow)), check=False)

    async def stop(self) -> None:
        if shutil.which("maestro"):
            flow = self._write_flow("99_stop", ["stopApp"])
            await self._run(*self._maestro_cmd("test", str(flow)), check=False)
