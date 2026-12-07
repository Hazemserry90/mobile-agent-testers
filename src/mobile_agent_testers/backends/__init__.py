"""Registry for pluggable AI agent backends."""

from __future__ import annotations

from .anthropic_api import AnthropicApiBackend
from .base import AgentBackend
from .claude_cli import ClaudeCliBackend
from .demo_heuristic import DemoHeuristicBackend
from .gemini_api import GeminiApiBackend

BACKEND_REGISTRY: dict[str, type[AgentBackend]] = {
    "gemini": GeminiApiBackend,
    "anthropic": AnthropicApiBackend,
    "claude-cli": ClaudeCliBackend,
    "demo": DemoHeuristicBackend,
}


def create_backend(name: str, model: str = "") -> AgentBackend:
    key = name.strip().lower()
    if key not in BACKEND_REGISTRY:
        raise ValueError(f"Unknown backend {name!r}. Available: {sorted(BACKEND_REGISTRY)}")
    cls = BACKEND_REGISTRY[key]
    if key == "demo":
        return DemoHeuristicBackend()
    return cls(model=model)  # type: ignore[call-arg]
