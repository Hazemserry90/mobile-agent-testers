"""Single-file self-contained live HTML dashboard generator (aligned with DESIGN.md)."""

from __future__ import annotations

import json
from pathlib import Path

from ..models import DeduplicatedFinding, TesterRunResult
from .json_reporter import build_report_payload


def write_html_dashboard(
    output_path: Path,
    *,
    app_name: str,
    results: list[TesterRunResult],
    deduplicated: list[DeduplicatedFinding],
) -> Path:
    payload = build_report_payload(app_name=app_name, results=results, deduplicated=deduplicated)
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>mobile-agent-testers · {app_name}</title>
  <style>
    /* ── DESIGN.md Tokens: Ink Dark & Warm Paper ───────────────────────────── */
    :root {{
      --bg: #121212;
      --surface: #1B1A18;
      --surface-elevated: #24221F;
      --border: #33302C;
      --border-strong: #4A4640;
      --fg: #F2EEE6;
      --fg-muted: #A8A298;
      --accent: #D93A2B;
      --accent-hover: #C42E20;
      --accent-text: #F46B5E;
      --on-accent: #FFFFFF;
      --status-pass: #34D399;
      --status-major: #FBBF24;
      --status-blocker: #F87171;
      --status-minor: #60A5FA;
      --focus-ring: #F46B5E;
      --scrim: rgba(12, 11, 10, 0.84);

      --font-display: 'Newsreader', Georgia, 'Times New Roman', serif;
      --font-sans: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
      --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;

      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 16px;

      --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);
      --ease-out-snappy: cubic-bezier(0.22, 1, 0.36, 1);
      --ease-in-subtle: cubic-bezier(0.4, 0, 1, 1);
      --dur-press: 120ms;
      --dur-ui: 180ms;
      --dur-modal: 260ms;
    }}
    [data-theme="paper"] {{
      --bg: #F1ECE1;
      --surface: #FFFAF0;
      --surface-elevated: #E8E1D5;
      --border: #CFC7B9;
      --border-strong: #9E9688;
      --fg: #141311;
      --fg-muted: #565149;
      --accent: #C42E20;
      --accent-hover: #A62418;
      --accent-text: #B5281B;
      --on-accent: #FFFFFF;
      --status-pass: #15803D;
      --status-major: #B45309;
      --status-blocker: #B91C1C;
      --status-minor: #1D4ED8;
      --focus-ring: #C42E20;
      --scrim: rgba(20, 19, 17, 0.78);
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: var(--font-sans);
      font-size: 15px;
      background: var(--bg);
      color: var(--fg);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      transition: background-color var(--dur-ui) var(--ease-out-snappy), color var(--dur-ui) var(--ease-out-snappy);
    }}
    :focus-visible {{ outline: 2px solid var(--focus-ring); outline-offset: 2px; border-radius: 4px; }}
    .mono {{ font-family: var(--font-mono); font-variant-numeric: tabular-nums; }}

    header {{
      padding: 18px 28px;
      border-bottom: 1px solid var(--border);
      background: var(--surface);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }}
    header h1 {{
      margin: 0;
      font-family: var(--font-display);
      font-size: 1.45rem;
      font-weight: 600;
      letter-spacing: -0.02em;
    }}
    header .sub {{ color: var(--fg-muted); font-size: 0.85rem; }}
    .theme-btn {{
      min-height: 44px;
      padding: 0 14px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-strong);
      background: var(--bg);
      color: var(--fg);
      font-family: var(--font-sans);
      font-size: 13px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      transition: background-color var(--dur-ui) var(--ease-out-snappy),
                  border-color var(--dur-ui) var(--ease-out-snappy),
                  transform var(--dur-press) var(--ease-out-snappy);
    }}
    .theme-btn:hover {{ background: var(--surface-elevated); }}
    .theme-btn:active {{ transform: scale(0.98); }}

    main {{ max-width: 1360px; margin: 0 auto; padding: 28px 28px 64px; }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 14px;
      margin-bottom: 32px;
    }}
    .kpi {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 16px 18px;
    }}
    .kpi .label {{
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--fg-muted);
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }}
    .kpi .val {{
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 1.85rem;
      font-weight: 700;
      margin-top: 4px;
    }}
    .kpi.blocker .val {{ color: var(--status-blocker); }}
    .kpi.major .val {{ color: var(--status-major); }}
    .kpi.minor .val {{ color: var(--status-minor); }}
    .kpi.pass .val {{ color: var(--status-pass); }}

    h2 {{
      margin: 32px 0 14px;
      font-family: var(--font-display);
      font-size: 1.4rem;
      font-weight: 600;
      letter-spacing: -0.015em;
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .phone-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(224px, 1fr));
      gap: 16px;
    }}
    .phone-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: border-color var(--dur-ui) var(--ease-out-snappy);
    }}
    .phone-card:hover {{ border-color: var(--border-strong); }}
    .phone-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; }}
    .phone-name {{ font-weight: 600; font-size: 0.92rem; }}
    .phone-meta {{ font-size: 12px; color: var(--fg-muted); }}
    .phone-screen {{
      background: var(--bg);
      border-radius: var(--radius-md);
      overflow: hidden;
      border: 1px solid var(--border);
      aspect-ratio: 9 / 16;
      max-height: 248px;
      width: 100%;
      padding: 0;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
    }}
    .phone-screen img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

    .badge {{
      display: inline-flex;
      align-items: center;
      padding: 2px 8px;
      border-radius: var(--radius-sm);
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 600;
      letter-spacing: 0.03em;
      text-transform: uppercase;
      border: 1px solid var(--border);
    }}
    .b-BLOCKER, .b-crashed {{ color: var(--status-blocker); border-color: var(--status-blocker); }}
    .b-MAJOR, .b-issues_found {{ color: var(--status-major); border-color: var(--status-major); }}
    .b-MINOR {{ color: var(--status-minor); border-color: var(--status-minor); }}
    .b-passed {{ color: var(--status-pass); border-color: var(--status-pass); }}
    .b-error {{ color: var(--fg-muted); border-color: var(--border-strong); }}

    .filters {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 16px;
      background: var(--surface);
      padding: 12px 14px;
      border-radius: var(--radius-lg);
      border: 1px solid var(--border);
    }}
    .filters select, .filters input {{
      min-height: 44px;
      background: var(--bg);
      color: var(--fg);
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-md);
      padding: 0 12px;
      font-family: var(--font-sans);
      font-size: 14px;
    }}
    .filters input {{ flex: 1; min-width: 220px; }}

    .bug-list {{ display: flex; flex-direction: column; gap: 14px; }}
    .bug-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 18px;
      display: grid;
      grid-template-columns: 1fr 220px;
      gap: 18px;
      align-items: start;
      transition: border-color var(--dur-ui) var(--ease-out-snappy);
    }}
    .bug-card:hover {{ border-color: var(--border-strong); }}
    @media (max-width: 760px) {{ .bug-card {{ grid-template-columns: 1fr; }} }}
    .bug-title {{ font-size: 1rem; font-weight: 700; margin: 8px 0; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 8px 0; }}
    .chip {{
      background: var(--surface-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 2px 8px;
      font-size: 12px;
      color: var(--fg-muted);
    }}
    .bug-thumb-btn {{
      padding: 0; border: 0; background: transparent; width: 100%; cursor: pointer;
    }}
    .bug-thumb {{
      width: 100%;
      border-radius: var(--radius-md);
      border: 1px solid var(--border);
      display: block;
    }}
    ol.steps {{ margin: 8px 0 0 18px; padding: 0; color: var(--fg-muted); font-size: 14px; max-width: 62ch; }}

    .modal {{
      position: fixed;
      inset: 0;
      background: var(--scrim);
      backdrop-filter: blur(4px);
      z-index: 999;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
      opacity: 0;
      pointer-events: none;
      transition: opacity 160ms var(--ease-in-subtle);
    }}
    .modal.open {{
      opacity: 1;
      pointer-events: auto;
      transition: opacity var(--dur-modal) var(--ease-out-expo);
    }}
    .modal-inner {{
      position: relative;
      transform: scale(0.97) translateY(8px);
      transition: transform var(--dur-modal) var(--ease-out-expo);
    }}
    .modal.open .modal-inner {{ transform: scale(1) translateY(0); }}
    .modal img {{
      max-width: 90vw;
      max-height: 84vh;
      border-radius: var(--radius-lg);
      border: 1px solid var(--border-strong);
      display: block;
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
    }}
    .modal-close {{
      position: absolute;
      top: -16px;
      right: -16px;
      width: 44px;
      height: 44px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--fg);
      display: grid;
      place-items: center;
      cursor: pointer;
    }}

    @media (prefers-reduced-motion: reduce) {{
      *, *::before, *::after {{
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>mobile-agent-testers · <span id="appName"></span></h1>
      <div class="sub mono" id="generatedAt"></div>
    </div>
    <button id="themeToggle" type="button" class="theme-btn" aria-label="Switch between Ink Dark and Warm Paper theme">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <circle cx="12" cy="12" r="4"></circle>
        <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"></path>
      </svg>
      <span id="themeLabel">Warm Paper</span>
    </button>
  </header>

  <main>
    <section class="kpis" id="kpis" aria-label="Test run summary"></section>

    <h2>Deduplicated Bug List (<span id="bugCount" class="mono" aria-live="polite">0</span>)</h2>
    <div class="filters" role="search" aria-label="Filter bugs">
      <select id="fSeverity" aria-label="Filter by severity">
        <option value="">All Severities</option>
        <option value="BLOCKER">BLOCKER</option>
        <option value="MAJOR">MAJOR</option>
        <option value="MINOR">MINOR</option>
      </select>
      <select id="fDevice" aria-label="Filter by device"><option value="">All Devices</option></select>
      <select id="fLocale" aria-label="Filter by language"><option value="">All Languages</option></select>
      <input id="fSearch" type="search" aria-label="Search bugs" placeholder="Filter by screen, category, or description..." />
    </div>
    <section class="bug-list" id="bugList"></section>

    <h2>Parallel Tester Fleet (<span id="fleetCount" class="mono">0</span> Phones)</h2>
    <section class="phone-grid" id="phoneGrid"></section>
  </main>

  <div class="modal" id="lightbox" role="dialog" aria-modal="true" aria-label="Screenshot preview">
    <div class="modal-inner">
      <button id="closeModal" type="button" class="modal-close" aria-label="Close screenshot preview">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
      </button>
      <img id="lightboxImg" alt="Annotated screenshot preview" />
    </div>
  </div>

  <script>
    const REPORT = {data_json};
    const root = document.documentElement;
    if (localStorage.getItem("mat_theme") === "paper") root.setAttribute("data-theme", "paper");
    function syncThemeLabel() {{
      document.getElementById("themeLabel").textContent = root.getAttribute("data-theme") === "paper" ? "Ink Dark" : "Warm Paper";
    }}
    syncThemeLabel();
    document.getElementById("themeToggle").addEventListener("click", () => {{
      const next = root.getAttribute("data-theme") === "paper" ? "ink" : "paper";
      if (next === "paper") root.setAttribute("data-theme", "paper");
      else root.removeAttribute("data-theme");
      localStorage.setItem("mat_theme", next);
      syncThemeLabel();
    }});

    document.getElementById("appName").textContent = REPORT.app_name;
    document.getElementById("generatedAt").textContent = "Generated " + new Date(REPORT.generated_at).toLocaleString();

    const s = REPORT.summary;
    const kpiItems = [
      ["Testers", s.total_testers, ""],
      ["Unique Bugs", s.unique_findings, ""],
      ["Blockers", s.severity_counts.BLOCKER, "blocker"],
      ["Majors", s.severity_counts.MAJOR, "major"],
      ["Minors", s.severity_counts.MINOR, "minor"],
      ["Passed Clean", s.passed_testers, "pass"],
    ];
    document.getElementById("kpis").innerHTML = kpiItems.map(([label, val, cls]) =>
      `<div class="kpi ${{cls}}"><div class="label">${{label}}</div><div class="val">${{val}}</div></div>`
    ).join("");

    const allDevices = [...new Set(REPORT.testers.map(t => t.device.name))].sort();
    const allLocales = [...new Set(REPORT.testers.map(t => t.locale.name))].sort();
    const fDevice = document.getElementById("fDevice");
    const fLocale = document.getElementById("fLocale");
    allDevices.forEach(d => fDevice.add(new Option(d, d)));
    allLocales.forEach(l => fLocale.add(new Option(l, l)));

    let lastFocused = null;
    const modal = document.getElementById("lightbox");
    const closeBtn = document.getElementById("closeModal");
    function openLightbox(src, altText) {{
      if (!src) return;
      lastFocused = document.activeElement;
      const img = document.getElementById("lightboxImg");
      img.src = src;
      img.alt = altText || "Annotated screenshot preview";
      modal.classList.add("open");
      closeBtn.focus();
    }}
    function closeLightbox() {{
      modal.classList.remove("open");
      if (lastFocused && typeof lastFocused.focus === "function") lastFocused.focus();
    }}
    closeBtn.addEventListener("click", closeLightbox);
    modal.addEventListener("click", (e) => {{ if (e.target === modal) closeLightbox(); }});
    document.addEventListener("keydown", (e) => {{ if (e.key === "Escape" && modal.classList.contains("open")) closeLightbox(); }});

    function renderBugs() {{
      const sev = document.getElementById("fSeverity").value;
      const dev = fDevice.value;
      const loc = fLocale.value;
      const q = document.getElementById("fSearch").value.trim().toLowerCase();

      const filtered = REPORT.findings.filter(b => {{
        if (sev && b.severity !== sev) return false;
        if (dev && !b.affected_devices.includes(dev)) return false;
        if (loc && !b.affected_locales.includes(loc)) return false;
        if (q && !(b.one_liner + " " + b.screen + " " + b.category).toLowerCase().includes(q)) return false;
        return true;
      }});

      document.getElementById("bugCount").textContent = filtered.length;
      const container = document.getElementById("bugList");
      if (!filtered.length) {{
        container.innerHTML = `<div class="kpi">No matching bugs for the selected filters.</div>`;
        return;
      }}
      container.innerHTML = filtered.map(b => `
        <article class="bug-card">
          <div>
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
              <span class="badge b-${{b.severity}}">${{b.severity}}</span>
              <span class="chip mono">${{b.id}}</span>
              <span class="chip">${{b.category}}</span>
              <span class="chip">${{b.screen}}</span>
              <span class="chip mono">${{b.occurrence_count}}x hit</span>
            </div>
            <div class="bug-title">${{b.one_liner}}</div>
            <div class="chips">
              ${{b.affected_devices.map(d => `<span class="chip">${{d}}</span>`).join("")}}
              ${{b.affected_locales.map(l => `<span class="chip">${{l}}</span>`).join("")}}
            </div>
            <ol class="steps">${{b.steps_to_reproduce.map(st => `<li>${{st}}</li>`).join("")}}</ol>
          </div>
          <div>
            ${{b.primary_screenshot ? `<button type="button" class="bug-thumb-btn" onclick="openLightbox('${{b.primary_screenshot}}', '${{b.id}}')" aria-label="Zoom annotated screenshot for ${{b.id}}"><img class="bug-thumb" src="${{b.primary_screenshot}}" alt="${{b.id}}" /></button>` : ""}}
          </div>
        </article>
      `).join("");
    }}

    function renderFleet() {{
      document.getElementById("fleetCount").textContent = REPORT.testers.length;
      document.getElementById("phoneGrid").innerHTML = REPORT.testers.map(t => `
        <article class="phone-card">
          <div class="phone-top">
            <span class="phone-name mono">#${{t.index}} ${{t.device.name}}</span>
            <span class="badge b-${{t.status}}">${{t.status.replace("_", " ")}}</span>
          </div>
          <div class="phone-meta">${{t.device.os_version}} · ${{t.locale.name}}${{t.locale.rtl ? " (RTL)" : ""}}</div>
          <div class="phone-meta">${{t.persona.name}}, ${{t.persona.age}} · ${{t.persona.font_scale}}x font</div>
          <button type="button" class="phone-screen" onclick="openLightbox('${{t.latest_screenshot}}', '${{t.device.name}} screenshot')" aria-label="Inspect latest screenshot for ${{t.device.name}}">
            ${{t.latest_screenshot ? `<img src="${{t.latest_screenshot}}" alt="${{t.tester_id}}" />` : `<span class="phone-meta">No screenshot</span>`}}
          </button>
          <div class="phone-meta mono">Steps: ${{t.steps_taken}} · Findings: ${{t.findings.length}} · ${{t.duration_seconds}}s</div>
        </article>
      `).join("");
    }}

    ["fSeverity", "fDevice", "fLocale", "fSearch"].forEach(id =>
      document.getElementById(id).addEventListener("input", renderBugs)
    );
    renderBugs();
    renderFleet();
  </script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
    return output_path
