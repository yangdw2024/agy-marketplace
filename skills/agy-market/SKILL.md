---
name: agy-market
slug: agy-market
version: 1.2.1
displayName: AGY Market — Plugins + Agent CLIs Meta-Skill
summary: "Discover, inspect, verify, and install yangdw2024 Antigravity 2.0 plugins and zero-schema-tax Agent CLIs (omni-desktop, local-browser-mcp, gp-cli, hpc-web-copilot) via agy_market.py --json."
description: "Meta-skill and CLI hub discovery tool for yangdw2024's Antigravity 2.0 Plugins + Agent CLIs ecosystem. Use when an AI agent needs to search available desktop, browser, HPC, or quantum chemistry plugins/CLIs, run environment doctor checks, or install plugins and companion CLIs cleanly."
tags: [marketplace, cli-hub, antigravity, discovery, installer, plugins]
license: MIT
homepage: https://github.com/yangdw2024/agy-marketplace
---

# AGY Market Meta-Skill (`v1.2.1`)

Discover and install both **Antigravity 2.0 Sidecar/MCP Plugins** (`marketplace.json`) and **Zero-Schema-Tax Agent CLIs** (`clis.json`). Run the bundled `scripts/agy_market.py` directly from this skill directory (works offline inside the `agy-marketplace` repo or standalone via GitHub raw catalog fallback):

```bash
# Search plugins and companion CLIs
python scripts/agy_market.py search --json
python scripts/agy_market.py search browser --kind cli --json

# Inspect full metadata, commands, and install recipes
python scripts/agy_market.py info omni-desktop --json
python scripts/agy_market.py info agy-quantchem-suite --json

# Check local tooling (agy / npm / pip) and installed plugins/CLIs
python scripts/agy_market.py doctor --json

# Preview or install plugin + companion CLI
python scripts/agy_market.py install agy-omni-desktop --mode all --dry-run --json
python scripts/agy_market.py install agy-omni-desktop --mode all --json
```

## Available Ecosystem Entries

| Plugin | Agent CLI (`--json`) | Domain |
| :--- | :--- | :--- |
| `agy-local-browser` | `local-browser-mcp` | Real Chrome/Edge/Brave CDP, Site Adapters, Two-Stage QR Handoff, OAuth 2.1 Gateway |
| `agy-omni-desktop` | `omni-desktop` (+ REPL) | Windows UIA Tree Diffs, Background PrintWindow, Dual OCR, Demo Studio Preview Protocol |
| `agy-hpc-copilot` | `hpc-web-copilot` | University Web HPC Portals (KKVIEW/AC/OnDemand) & SSH Slurm/SGE/PBS Copilot |
| `agy-quantchem-suite` | `gp-cli` / `quantchem` (+ REPL) | Gaussian 16 Campaign Scan, Auditor, Auto-Healer, SI Bundler, Multiwfn/VMD Hub |
