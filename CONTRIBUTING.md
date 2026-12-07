# Contributing to mobile-agent-testers

Contributions are welcome! The codebase is intentionally modular so adding new AI backends, device farm drivers, or persona/device presets takes a single file.

## Adding a New AI Agent Backend
1. Create a new module in `src/mobile_agent_testers/backends/` subclassing `AgentBackend` (`backends/base.py`).
2. Implement `async def decide(...) -> AgentTurnDecision` using the shared `build_user_prompt` and `parse_agent_json` helpers.
3. Register it in `BACKEND_REGISTRY` inside `src/mobile_agent_testers/backends/__init__.py`.

## Adding a New Device Driver / Cloud Farm
1. Create a new module in `src/mobile_agent_testers/drivers/` subclassing `DeviceDriver` (`drivers/base.py`).
2. Implement `start()`, `capture(step_index)`, `perform(action)`, and `stop()`.
3. Register it in `DRIVER_REGISTRY` inside `src/mobile_agent_testers/drivers/__init__.py`.

## Running Tests Locally

```bash
pip install -e ".[dev]"
pytest -v
mobile-agent-testers demo -n 20 -o demo-results
```

Please make sure `pytest -v` passes before opening a pull request.
