# yangdw2024 Antigravity Plugin Marketplace

A self-hosted catalog (`marketplace.json`) of Antigravity 2.0 plugins by **yangdw2024**.

> [!NOTE]
> This is a **personal, community-run catalog**, not the official Antigravity Agent Marketplace.
> The official marketplace currently lists only Google and partner plugins and has no public
> self-service submission. The plugins below are therefore installed from this catalog with the
> `agy` CLI, not from the in-app marketplace page.

## Plugins

| Plugin | What it does | Platform | Source |
| :--- | :--- | :--- | :--- |
| `agy-local-browser` | Drives your real Chrome / Edge / Brave over CDP (keeps logins), plus an OAuth 2.1 gateway so web Gemini / ChatGPT / Claude can call local tools | Windows, macOS, Linux | [local-browser-mcp](https://github.com/yangdw2024/local-browser-mcp) |
| `agy-omni-desktop` | Windows desktop GUI automation: UIA tree diffs, background capture, OCR, macro playbooks, demo recorder | Windows | [omni-desktop-mcp](https://github.com/yangdw2024/omni-desktop-mcp) |
| `agy-hpc-copilot` | University web HPC portals (KKVIEW, Sugon AC, Open OnDemand, Donau, LiCO) and SSH clusters (Slurm / SGE / PBS) | Windows, macOS, Linux | [hpc-web-copilot](https://github.com/yangdw2024/hpc-web-copilot) |
| `agy-quantchem-suite` | Gaussian 16 project dashboard: job matrix, reviewer-style audit, failed-job repair, SI packaging, local tool hub | Windows (Linux partial) | [gaussian-dsh-plugin](https://github.com/yangdw2024/gaussian-dsh-plugin) |

Current versions and checksums live in [`marketplace.json`](marketplace.json).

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
