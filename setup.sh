#!/usr/bin/env bash
set -euo pipefail

echo "=================================================="
echo "  mobile-agent-testers — Interactive Setup"
echo "=================================================="
echo ""

# 1. Python virtual environment & package install
PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

if [ ! -d ".venv" ]; then
  echo "[1/3] Creating Python virtual environment (.venv)..."
  "$PYTHON_BIN" -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate 2>/dev/null || source .venv/Scripts/activate
echo "[1/3] Installing mobile-agent-testers and dependencies..."
pip install --quiet --upgrade pip
pip install --quiet -e ".[dev]"

# 2. Optional Maestro CLI installation for real Android/iOS runs
echo ""
if command -v maestro >/dev/null 2>&1; then
  echo "[2/3] Maestro CLI already installed: $(maestro --version 2>/dev/null || echo 'found')"
else
  read -r -p "[2/3] Install Maestro CLI for Android/iOS emulator automation? [Y/n]: " install_maestro
  install_maestro="${install_maestro:-Y}"
  if [[ "$install_maestro" =~ ^[Yy]$ ]]; then
    curl -Ls "https://get.maestro.mobile.dev" | bash
    export PATH="$PATH:$HOME/.maestro/bin"
  else
    echo "      Skipped Maestro (you can still run the zero-emulator demo with: mobile-agent-testers demo)"
  fi
fi

# 3. AI Authentication Selection
echo ""
echo "[3/3] How would you like to authenticate your AI tester agents?"
echo "  1) Claude Pro/Max subscription (Claude CLI OAuth)"
echo "  2) Anthropic API key (pay per token)"
echo "  3) Google Gemini API key (Gemini 2.5 Flash/Pro vision)"
echo ""
read -r -p "Choose an option [1/2/3] (default 3): " auth_choice
auth_choice="${auth_choice:-3}"

ENV_FILE=".env"
touch "$ENV_FILE"

case "$auth_choice" in
  1)
    echo "Configuring Claude Pro/Max subscription (backend: claude-cli)..."
    if ! command -v claude >/dev/null 2>&1; then
      echo "Claude CLI not found. Install it with: npm install -g @anthropic-ai/claude-code"
      echo "Then run: claude login"
    else
      claude login || true
    fi
    {
      echo "MAT_BACKEND=claude-cli"
    } > "$ENV_FILE"
    echo "Saved .env (MAT_BACKEND=claude-cli)."
    echo "For GitHub Actions, run: claude setup-token && gh secret set CLAUDE_CODE_OAUTH_TOKEN"
    ;;
  2)
    read -r -s -p "Enter your ANTHROPIC_API_KEY: " api_key
    echo ""
    {
      echo "MAT_BACKEND=anthropic"
      echo "ANTHROPIC_API_KEY=${api_key}"
    } > "$ENV_FILE"
    echo "Saved .env (MAT_BACKEND=anthropic)."
    echo "For GitHub Actions, run: gh secret set ANTHROPIC_API_KEY"
    ;;
  3)
    read -r -s -p "Enter your GEMINI_API_KEY: " api_key
    echo ""
    {
      echo "MAT_BACKEND=gemini"
      echo "GEMINI_API_KEY=${api_key}"
    } > "$ENV_FILE"
    echo "Saved .env (MAT_BACKEND=gemini)."
    echo "For GitHub Actions, run: gh secret set GEMINI_API_KEY"
    ;;
  *)
    echo "Invalid option: $auth_choice"
    exit 1
    ;;
esac

echo ""
echo "Setup complete! Try the 20-tester demo right now:"
echo "  mobile-agent-testers demo"
echo "Then open demo-results/dashboard.html in your browser."
