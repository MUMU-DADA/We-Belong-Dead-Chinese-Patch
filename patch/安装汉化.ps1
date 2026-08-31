$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$game = $root
$marker = Join-Path $game "We Belong Dead.pck.chinese-patch-backup"
$source = Join-Path $game "We Belong Dead.pck"
$payload = Join-Path $root "payload"
$repacker = Join-Path $root "pck-repack.ps1"
if (-not (Test-Path -LiteralPath $source)) { throw "Extract the patch into the game root first." }
if (-not (Test-Path -LiteralPath $marker)) { Copy-Item -LiteralPath $source -Destination $marker }
if (-not (Test-Path -LiteralPath $repacker)) { throw "Patch tool is incomplete: pck-repack.ps1 is missing." }
$manifest = Join-Path $payload "patch-manifest.json"
if (-not (Test-Path -LiteralPath $manifest)) { throw "Patch payload is missing." }
$overlay = Join-Path $payload "overlay"
$temp = Join-Path $env:TEMP ("wbd-chinese-" + [Guid]::NewGuid().ToString("N") + ".pck")
try {
    $baseSource = if (Test-Path -LiteralPath $marker) { $marker } else { $source }
    & powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File $repacker -SourcePck $baseSource -OverlayRoot $overlay -OutputPck $temp
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $temp)) { throw "PCK rebuild failed." }
    Move-Item -LiteralPath $temp -Destination $source -Force
} finally { if (Test-Path -LiteralPath $temp) { Remove-Item -LiteralPath $temp -Force } }
Write-Host "Chinese patch installed. Backup: $marker"
