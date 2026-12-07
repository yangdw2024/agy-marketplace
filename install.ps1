<#
.SYNOPSIS
  One-command installer for plugins in the yangdw2024 Antigravity marketplace.

.DESCRIPTION
  Reads marketplace.json, downloads the selected plugin bundle(s), verifies the SHA256 declared
  in the catalog, validates the bundle with `agy plugin validate --strict`, then installs it with
  `agy plugin install`. Nothing is installed if any check fails.

.EXAMPLE
  irm https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/install.ps1 -OutFile install.ps1
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -Plugin agy-omni-desktop

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\install.ps1 -List
#>
[CmdletBinding()]
param(
    [string[]]$Plugin = @(),
    [switch]$All,
    [switch]$List,
    [string]$Catalog = 'https://raw.githubusercontent.com/yangdw2024/agy-marketplace/main/marketplace.json',
    [string]$WorkDir = (Join-Path ([IO.Path]::GetTempPath()) 'agy-marketplace-install')
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

if (-not (Get-Command agy -ErrorAction SilentlyContinue)) {
    throw 'The Antigravity CLI (agy) was not found on PATH. Install Antigravity first.'
}

$raw = (Invoke-WebRequest -UseBasicParsing -Uri $Catalog).Content
if ($raw -is [byte[]]) { $raw = [Text.Encoding]::UTF8.GetString($raw) }
$catalogObj = $raw | ConvertFrom-Json
$entries = @($catalogObj.plugins)

if ($List -or (-not $All -and $Plugin.Count -eq 0)) {
    $entries | ForEach-Object { '{0,-22} {1,-8} {2}' -f $_.name, $_.version, $_.description }
    if (-not $List) { Write-Host "`nPass -Plugin <name> (repeatable) or -All to install." }
    exit 0
}

$selected = if ($All) { $entries } else {
    foreach ($name in $Plugin) {
        $hit = $entries | Where-Object { $_.name -eq $name }
        if (-not $hit) { throw "Unknown plugin '$name'. Run with -List to see the catalog." }
        $hit
    }
}

New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
foreach ($entry in $selected) {
    $zip = Join-Path $WorkDir ('{0}-{1}.zip' -f $entry.name, $entry.version)
    $dir = Join-Path $WorkDir ('{0}-{1}' -f $entry.name, $entry.version)
    Write-Host "==> $($entry.name) $($entry.version)"
    Invoke-WebRequest -UseBasicParsing -Uri $entry.source.url -OutFile $zip
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLowerInvariant()
    if ($actual -ne $entry.source.sha256.ToLowerInvariant()) {
        throw "SHA256 mismatch for $($entry.name): got $actual, catalog says $($entry.source.sha256)"
    }
    if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force

    & agy plugin validate $dir --strict
    if ($LASTEXITCODE -ne 0) { throw "agy plugin validate failed for $($entry.name)" }
    & agy plugin install $dir
    if ($LASTEXITCODE -ne 0) { throw "agy plugin install failed for $($entry.name)" }
    Write-Host "Installed $($entry.name) $($entry.version)."
}
