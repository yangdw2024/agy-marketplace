# yangdw2024 Antigravity Plugin Marketplace

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24932667.svg)](https://doi.org/10.5281/zenodo.24932667)
[![Release](https://img.shields.io/github/v/release/yangdw2024/agy-marketplace?style=flat-square&color=2563eb&label=Release)](https://github.com/yangdw2024/agy-marketplace/releases) [![CI](https://img.shields.io/github/actions/workflow/status/yangdw2024/agy-marketplace/ci.yml?branch=main&style=flat-square&logo=githubactions&logoColor=white&label=CI)](https://github.com/yangdw2024/agy-marketplace/actions/workflows/ci.yml) [![Website](https://img.shields.io/badge/Website-Live_Portal-2563eb?style=flat-square&logo=githubpages&logoColor=white)](https://yangdw2024.github.io/agy-marketplace/) [![License](https://img.shields.io/github/license/yangdw2024/agy-marketplace?style=flat-square)](LICENSE) [![Platform](https://img.shields.io/badge/platform-Windows_%7C_macOS_%7C_Linux-475569?style=flat-square)](https://yangdw2024.github.io/agy-marketplace/)

A self-hosted **Plugins + Agent CLIs** catalog (`marketplace.json` + `clis.json`) for Antigravity 2.0 and zero-schema-tax terminal agents by **yangdw2024**.

> [!NOTE]
> This is a **personal, community-run catalog**, not the official Antigravity Agent Marketplace.
> The official marketplace currently lists only Google and partner plugins and has no public
> self-service submission. The plugins below are therefore installed from this catalog with the
> `agy` CLI, not from the in-app marketplace page.

## Plugins + Companion Agent CLIs (`marketplace.json` & `clis.json`)

| Plugin | Agent CLI (`--json`) | What it does | Platform | Source |
| :--- | :--- | :--- | :--- | :--- |
| `agy-local-browser` | `local-browser-mcp` | Drives your real Chrome / Edge / Brave over CDP, Site Adapters, Two-Stage QR Handoff, plus an OAuth 2.1 gateway | Windows, macOS, Linux | [local-browser-mcp](https://github.com/yangdw2024/local-browser-mcp) |
| `agy-omni-desktop` | `omni-desktop` (+ REPL) | Windows desktop GUI automation: UIA tree diffs, background capture, OCR, macro playbooks, Preview Protocol recorder | Windows | [omni-desktop-mcp](https://github.com/yangdw2024/omni-desktop-mcp) |
| `agy-hpc-copilot` | `hpc-web-copilot` | University web HPC portals (KKVIEW, Sugon AC, Open OnDemand, Donau, LiCO) and SSH clusters (Slurm / SGE / PBS) | Windows, macOS, Linux | [hpc-web-copilot](https://github.com/yangdw2024/hpc-web-copilot) |
| `agy-quantchem-suite` | `gp-cli` / `quantchem` (+ REPL) | Gaussian 16 project dashboard & CLI: scan, audit, heal, SI packaging, local tool hub | Windows (Linux partial) | [gaussian-dsh-plugin](https://github.com/yangdw2024/gaussian-dsh-plugin) |

Use the bundled [`skills/agy-market/SKILL.md`](skills/agy-market/SKILL.md) meta-skill (`scripts/agy_market.py search|info|doctor|install --json`) so any AI agent can discover and install both plugins and CLIs automatically.

Current versions and checksums live in [`marketplace.json`](marketplace.json).

## Live Visual Showcase (Recorded by `omni-desktop-mcp v0.5.0`)

<table>
  <tr>
    <td width="50%"><a href="https://github.com/yangdw2024/omni-desktop-mcp"><img src="https://raw.githubusercontent.com/yangdw2024/omni-desktop-mcp/main/docs/media/demo.gif" alt="agy-omni-desktop demo" /></a><br /><sub><b>agy-omni-desktop</b> — Windows UIA Diff, Ghost Cursor &amp; Demo Studio v2</sub></td>
    <td width="50%"><a href="https://github.com/yangdw2024/local-browser-mcp"><img src="https://raw.githubusercontent.com/yangdw2024/local-browser-mcp/main/docs/media/demo.gif" alt="agy-local-browser demo" /></a><br /><sub><b>agy-local-browser</b> — Real Browser CDP &amp; OAuth 2.1 Multi-Client Gateway</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="https://github.com/yangdw2024/hpc-web-copilot"><img src="https://raw.githubusercontent.com/yangdw2024/hpc-web-copilot/main/docs/media/demo.gif" alt="agy-hpc-copilot demo" /></a><br /><sub><b>agy-hpc-copilot</b> — University Web HPC Portals &amp; SSH Cluster Copilot</sub></td>
    <td width="50%"><a href="https://github.com/yangdw2024/gaussian-dsh-plugin"><img src="https://raw.githubusercontent.com/yangdw2024/gaussian-dsh-plugin/main/docs/media/demo.gif" alt="agy-quantchem-suite demo" /></a><br /><sub><b>agy-quantchem-suite</b> — Computational Chemistry Mission Control &amp; 19-Tool Hub</sub></td>
  </tr>
</table>

## Install

One command (Windows PowerShell): downloads the bundle, checks its SHA256 against the catalog,
runs `agy plugin validate --strict`, then `agy plugin install`.

```powershell
irm https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/install.ps1 -OutFile install.ps1
powershell -ExecutionPolicy Bypass -File .\install.ps1 -List
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Plugin agy-omni-desktop
```

Manual install: download the zip from the URL in `marketplace.json`, compare its SHA256, extract it,
then run `agy plugin install <extracted-folder>`.

Some plugins need a runtime besides the bundle (for example `pip install "omni-desktop-mcp[full]"`
for `agy-omni-desktop`). Each plugin repository's README lists its requirements.

## Validate the whole catalog

```bash
agy plugin validate https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/marketplace.json --strict
```

## How releases flow into the catalog

1. A plugin repository pushes a `vX.Y.Z` tag. Its `agy-plugin-bundle.yml` workflow
   ([template](templates/agy-plugin-bundle.yml)) refuses to continue unless `plugin.json` says
   `X.Y.Z`, builds a deterministic `<plugin>-X.Y.Z.zip`, and attaches it with a `.sha256` file to
   that release.
2. The [Sync Marketplace](.github/workflows/sync.yml) workflow (every 6 hours, or on demand) reads
   each repository's latest release, downloads the bundle, checks the checksum, and commits the new
   version, URL and SHA256 to `marketplace.json`.
3. [CI](.github/workflows/ci.yml) downloads every bundle, verifies its SHA256 and that the zip's
   `plugin.json` matches the catalog entry, and reports whether the marketplace, the release tag,
   `plugin.json` on the default branch, npm and PyPI all carry the same version.
4. `agy plugin validate` cannot run in CI, so [`scripts/release.ps1`](scripts/release.ps1) runs it
   locally together with the other gates before a catalog change is pushed.

## License

MIT

---

## Governance & Resources

- **Interactive Website**: [https://yangdw2024.github.io/agy-marketplace/](https://yangdw2024.github.io/agy-marketplace/)
- **Trust & Policies**: [Security Policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md)
