# mobile-agent-testers

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Maestro CLI](https://img.shields.io/badge/Automation-Maestro%20CLI-purple.svg)](https://maestro.mobile.dev/)
[![GitHub Actions](https://img.shields.io/badge/CI-GitHub%20Actions%20Matrix-2088FF.svg)](.github/workflows/mobile-agent-testers.yml)

**Test any mobile app (Flutter, React Native, or Native Android/iOS) using 20 parallel AI user-persona agents — each on a different phone, screen size, OS version, language (long-text German/Swedish/Finnish & RTL Arabic/Hebrew), and accessibility font scale.**

Stop shipping clipped dialogs in German, broken Arabic RTL icons, or unusable `1.4x` accessibility font layouts.

---

## What It Does

- **20 Unique Parallel Testers:** Generates unique `(device × locale × persona)` assignments across compact phones (`iPhone SE`, `Moto G Play`), flagships (`Pixel 8 Pro`, `iPhone 16 Pro Max`, `Galaxy S24 Ultra`), and tablets (`iPad mini`, `Pixel Tablet`).
- **Real User Personas:** Tests in character — e.g. *Anna (68, low tech comfort, 1.4x large font)*, *Fatima (42, Arabic RTL)*, *Malik (31, power user)*, *Priya (36, screen reader)*.
- **Unified Android + iOS Automation:** Powered by **Maestro CLI** with OS-level locale, RTL, and font-scale provisioning.
- **Pluggable Vision AI Backends:** Works out of the box with **Google Gemini (2.5 Flash/Pro)**, **Claude Pro/Max CLI**, **Anthropic API**, and a zero-key **Demo** backend.
- **Annotated Screenshots & Deduplication:** Draws severity bounding boxes (`BLOCKER` / `MAJOR` / `MINOR`) directly onto screenshots and merges identical bugs across devices:
  ```text
  BLOCKER · iPhone SE, iPad mini, Pixel 4a · Swedish, German, Finnish: text message dialog overflows by 149px
  ```
- **Single-File Live HTML Dashboard + Markdown & JSON Reports:** Generates a self-contained `dashboard.html` with a 20-phone grid, Ink Dark / Warm Paper theme toggle, and real-time filters by severity, device, language, and search.
- **Runs Free on GitHub Actions:** Dynamic 3-stage matrix workflow (`plan` → `test-device` [N parallel jobs] → `aggregate` Step Summary + artifact upload).

---

## Quickstart

### 1. Try the 20-Tester Demo in 30 Seconds (Zero Emulators / Zero API Keys)

```bash
git clone https://github.com/Hazemserry90/mobile-agent-testers.git
cd mobile-agent-testers
pip install -e ".[dev]"

mobile-agent-testers demo -c config.example.yaml -n 20 -o demo-results
```

Open `demo-results/dashboard.html` in your browser to explore the 20-phone grid, annotated screenshots, and filterable bug list.

### 2. One-Command Setup for Real Apps (Maestro + Gemini / Claude)

```bash
chmod +x setup.sh
./setup.sh
```

`setup.sh` installs dependencies, optionally installs **Maestro CLI**, and configures authentication:
1. **Claude Pro/Max subscription** (`claude-cli`)
2. **Anthropic API key** (`anthropic`)
3. **Google Gemini API key** (`gemini`)

### 3. Run Against Your Own App (or a Targeted Subset)

```bash
# Preview your unique 20-tester matrix
mobile-agent-testers plan -c config.example.yaml -n 20

# Run full fleet with Gemini + Maestro
mobile-agent-testers run -c config.example.yaml --backend gemini --driver maestro

# Run a targeted subset (compact phones + Swedish & Arabic RTL)
mobile-agent-testers run -c config.example.yaml -n 4 \
  --devices iphone-se,budget-android-small \
  --locales sv-SE,ar-SA \
  --personas anna-senior,fatima-rtl
```

### 4. GitHub Actions Free-Runner Matrix

Add `GEMINI_API_KEY` (or `ANTHROPIC_API_KEY` / `CLAUDE_CODE_OAUTH_TOKEN`) to **Repository Settings → Secrets → Actions**, then trigger **Actions → Mobile Agent Testers → Run workflow**.

---

## Modular Architecture

```text
src/mobile_agent_testers/
├── cli.py              # plan, run, aggregate, presets, demo
├── config.py           # YAML loader + CLI subset filters
├── matrix.py           # Unique N-tester planner + GitHub Actions matrix JSON
├── runner.py           # Autonomous screenshot -> vision -> action loop
├── annotator.py        # Pillow severity bounding-box renderer
├── deduplicator.py     # Cross-device bug clustering & merging
├── backends/           # Pluggable AI backends (gemini, anthropic, claude-cli, demo)
├── drivers/            # Pluggable device drivers (maestro, demo)
└── reporters/          # report.md, report.json, single-file dashboard.html
```

See [CONTRIBUTING.md](CONTRIBUTING.md) to add OpenAI, Ollama, BrowserStack, or Firebase Test Lab plugins.

---

## Built With This Tool

`mobile-agent-testers` was built to QA **[PanelVerse](https://saulicious5.gumroad.com/l/panelverse)** — a store-ready native **Android (Kotlin) + iOS (SwiftUI)** comic, manga & PDF reader with HTTPS OPDS 1.2 (Komga/Kavita/Calibre), Firebase sync, and OWASP security hardening.

---

## License

MIT — see [LICENSE](LICENSE).
