# `yangdw2024/agy-marketplace` — Antigravity 2.0 Plugin Marketplace

Official community Antigravity 2.0 plugin marketplace catalog (`marketplace.json`) by **yangdw2024**, verified with `agy plugin validate marketplace.json --strict`.

## Included Plugins (4)

| Plugin | Version | Category | Repository |
| :--- | :---: | :--- | :--- |
| **`agy-local-browser`** | `0.11.0` | Real Browser CDP & Multi-Client OAuth 2.1 Gateway (Gemini / ChatGPT / Claude) | [yangdw2024/local-browser-mcp](https://github.com/yangdw2024/local-browser-mcp) |
| **`agy-omni-desktop`** | `0.4.1` | Windows Desktop Automation (COM UIA Diff, PrintWindow, Dual OCR, Macro v2) | [yangdw2024/omni-desktop-mcp](https://github.com/yangdw2024/omni-desktop-mcp) |
| **`agy-hpc-copilot`** | `1.1.1` | University Web HPC Portals (KKVIEW/AC Console/OOD) & SSH Slurm/SGE/PBS Copilot | [yangdw2024/hpc-web-copilot](https://github.com/yangdw2024/hpc-web-copilot) |
| **`agy-quantchem-suite`** | `0.8.0` | Computational Chemistry Mission Control, Peer-Reviewer Auditor, Auto-Healer & Software Hub | [yangdw2024/gaussian-dsh-plugin](https://github.com/yangdw2024/gaussian-dsh-plugin) |

## Quick Install via Antigravity CLI (`agy`)

Validate the catalog directly from GitHub:
```bash
agy plugin validate https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/marketplace.json --strict
```

Install any plugin directly from its repository subfolder:
```bash
agy plugin install https://github.com/yangdw2024/local-browser-mcp/tree/main/antigravity-plugin/agy-local-browser
agy plugin install https://github.com/yangdw2024/omni-desktop-mcp/tree/main/antigravity-plugin/agy-omni-desktop
agy plugin install https://github.com/yangdw2024/hpc-web-copilot/tree/main/antigravity-plugin/agy-hpc-copilot
agy plugin install https://github.com/yangdw2024/gaussian-dsh-plugin/tree/main/antigravity-plugin/agy-quantchem-suite
```

## License
MIT
