<#
.SYNOPSIS
  Local release gate for the marketplace: sync, test, verify, strict-validate, version-sync, audit, push.

.DESCRIPTION
  `agy plugin validate` only exists on a machine with Antigravity installed, so this script is the
  mandatory local gate that CI cannot run. Run it after a plugin repository publishes a release
  (or let the 6-hourly Sync Marketplace workflow do the catalog update and run this to double-check).

.PARAMETER Push
  Commit and push marketplace.json when it changed and every gate passed.
#>
[CmdletBinding()]
param([switch]$Push)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Step([string]$title, [scriptblock]$body) {
    Write-Host "`n=== $title" -ForegroundColor Cyan
    & $body
    if ($LASTEXITCODE -ne 0) { throw "$title failed (exit $LASTEXITCODE)" }
}

Step 'Sync catalog from plugin releases' { python scripts/sync_marketplace.py }
Step 'Unit tests' { python -m unittest discover -s tests }
Step 'Download and verify every bundle' { python scripts/verify_sources.py }
Step 'agy plugin validate --strict (local catalog)' { agy plugin validate (Join-Path $root 'marketplace.json') --strict }
Step 'Version sync across release / plugin.json / npm / PyPI' { python scripts/preflight.py }

$audit = $env:REDLINES_AUDIT
if (-not $audit) { $audit = Join-Path $env:USERPROFILE '.agents\skills\oss-engineering-redlines\scripts\repo_redlines_audit.py' }
if (Test-Path -LiteralPath $audit) {
    Step 'Engineering red-lines audit' { python $audit . }
} else {
    Write-Warning "Red-lines audit script not found ($audit); set REDLINES_AUDIT to run it."
}

$dirty = git status --porcelain -- marketplace.json
if ($Push -and $dirty) {
    git add marketplace.json
    git commit -m 'chore(catalog): sync plugin bundles from latest releases'
    git push
    if ($LASTEXITCODE -ne 0) { throw 'git push failed' }
    Step 'agy plugin validate --strict (live catalog)' {
        agy plugin validate 'https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/marketplace.json' --strict
    }
} elseif ($dirty) {
    Write-Host "`nmarketplace.json changed; re-run with -Push to publish it." -ForegroundColor Yellow
}
Write-Host "`nAll gates passed." -ForegroundColor Green
