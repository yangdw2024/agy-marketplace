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
if (Test-Path -LiteralPath $Catalog -PathType Leaf) {
    $raw = Get-Content -LiteralPath $Catalog -Raw -Encoding UTF8
} else {
    if ($Catalog -notmatch '^https://') { throw 'Catalog URI must use https:// or be an existing local file' }
    $raw = (Invoke-WebRequest -UseBasicParsing -Uri $Catalog).Content
    if ($raw -is [byte[]]) { $raw = [Text.Encoding]::UTF8.GetString($raw) }
}
$catalogObj = ConvertFrom-Json -InputObject $raw
$entries = @($catalogObj.plugins)
if ($List -or (-not $All -and $Plugin.Count -eq 0)) {
    foreach ($e in $entries) { Write-Output ('{0,-22} {1,-8} {2}' -f $e.name, $e.version, $e.description) }
    if (-not $List) { Write-Host 'Pass -Plugin name or -All to install.' }
    exit 0
}
if (-not (Get-Command agy -ErrorAction SilentlyContinue)) {
    throw 'The Antigravity CLI (agy) was not found on PATH. Install Antigravity first.'
}
$selected = if ($All) { $entries } else {
    foreach ($name in $Plugin) {
        $hit = $entries.Where({ $_.name -eq $name })
        if (-not $hit) { throw ('Unknown plugin: ' + $name) }
        $hit
    }
}
New-Item -ItemType Directory -Path $WorkDir -Force | Out-Null
$workRoot = [IO.Path]::GetFullPath($WorkDir)
foreach ($entry in $selected) {
    if ($entry.name -notmatch '^[a-z0-9][a-z0-9_-]{0,63}$') { throw ('Invalid plugin name: ' + $entry.name) }
    if ($entry.version -notmatch '^\d+\.\d+\.\d+$') { throw ('Invalid semver: ' + $entry.version) }
    if ($entry.source.url -notmatch '^https://') { throw 'Plugin source URL must use https://' }
    if ($entry.source.sha256 -notmatch '^[0-9a-fA-F]{64}$') { throw 'Invalid SHA256 digest in catalog' }
    $zip = [IO.Path]::GetFullPath((Join-Path $workRoot ('{0}-{1}.zip' -f $entry.name, $entry.version)))
    $dir = [IO.Path]::GetFullPath((Join-Path $workRoot ('{0}-{1}' -f $entry.name, $entry.version)))
    if (-not $zip.StartsWith($workRoot + [IO.Path]::DirectorySeparatorChar) -or -not $dir.StartsWith($workRoot + [IO.Path]::DirectorySeparatorChar)) { throw 'Path escaped WorkDir' }
    Write-Host ('==> ' + $entry.name + ' ' + $entry.version)
    Invoke-WebRequest -UseBasicParsing -Uri $entry.source.url -OutFile $zip
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLowerInvariant()
    if ($actual -ne $entry.source.sha256.ToLowerInvariant()) { throw ('SHA256 mismatch for ' + $entry.name) }
    if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
    & agy plugin validate $dir --strict
    if ($LASTEXITCODE -ne 0) { throw ('agy plugin validate failed for ' + $entry.name) }
    & agy plugin install $dir
    if ($LASTEXITCODE -ne 0) { throw ('agy plugin install failed for ' + $entry.name) }
    Write-Host ('Installed ' + $entry.name + ' ' + $entry.version)
}
