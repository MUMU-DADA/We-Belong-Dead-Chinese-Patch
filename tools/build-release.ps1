[CmdletBinding()]
param([string] $Output = "")
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$patchRoot = Split-Path -Parent $scriptRoot
if ([string]::IsNullOrWhiteSpace($Output)) { $Output = Join-Path $patchRoot "We-Belong-Dead-Chinese-Patch.zip" }
$payload = Join-Path $patchRoot "patch\payload"
if (-not (Test-Path -LiteralPath (Join-Path $payload "patch-manifest.json"))) { throw "patch-manifest.json missing" }
$validator = Join-Path $scriptRoot "validate-workset.ps1"
& $validator -RequireComplete
if ($LASTEXITCODE -ne 0) { throw "Release blocked: translation workset is incomplete." }
$reportPath = Join-Path $payload "overlay\_overlay_report.json"
if (-not (Test-Path -LiteralPath $reportPath)) { throw "Release blocked: overlay has not been generated." }
$report = Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
if ([int]$report.changed_count -le 0) { throw "Release blocked: overlay contains no translated resources." }
$qaPath = Join-Path $patchRoot "translation\TRANSLATION_QA_REPORT.json"
if (-not (Test-Path -LiteralPath $qaPath)) { throw "Release blocked: translation QA report is missing." }
$qa = Get-Content -LiteralPath $qaPath -Raw | ConvertFrom-Json
if ([int]$qa.mixed_language_text_rows -gt 0) {
    throw "Release blocked: $($qa.mixed_language_text_rows) dialogue rows still contain mixed-language text; complete professional review first."
}
$forbidden = Get-ChildItem -LiteralPath $payload -Recurse -File | Where-Object { $_.Extension -in @('.pck','.exe') -or $_.FullName -match '\\extracted\\|_pck_manifest' }
if ($forbidden) { throw "Payload contains forbidden full-game/development artifacts: $($forbidden.FullName -join ', ')" }
$launchers = @(
    (Join-Path $patchRoot "patch\安装汉化.cmd"),
    (Join-Path $patchRoot "patch\卸载汉化.cmd")
)
foreach ($launcher in $launchers) {
    $bytes = [IO.File]::ReadAllBytes($launcher)
    if ($bytes | Where-Object { $_ -gt 0x7f }) { throw "Launcher must contain ASCII bytes only: $launcher" }
    for ($index = 0; $index -lt $bytes.Length; $index++) {
        if ($bytes[$index] -eq 0x0a -and ($index -eq 0 -or $bytes[$index - 1] -ne 0x0d)) {
            throw "Launcher must use CRLF line endings: $launcher"
        }
    }
}
$stage = Join-Path ([IO.Path]::GetTempPath()) ("wbd-release-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $stage | Out-Null
try {
    Copy-Item -LiteralPath $launchers -Destination $stage -Force
    Copy-Item -LiteralPath (Join-Path $patchRoot "patch\install.ps1") -Destination $stage -Force
    Copy-Item -LiteralPath (Join-Path $patchRoot "patch\uninstall.ps1") -Destination $stage -Force
    Copy-Item -LiteralPath (Join-Path $patchRoot "patch\README.md") -Destination $stage -Force
    Copy-Item -LiteralPath (Join-Path $scriptRoot "pck-repack.ps1") -Destination $stage -Force
    Copy-Item -LiteralPath $payload -Destination (Join-Path $stage "payload") -Recurse -Force
    if (Test-Path -LiteralPath $Output) { Remove-Item -LiteralPath $Output -Force }
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $Output -CompressionLevel Optimal
} finally { if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force } }
Write-Host "Release ZIP written to $Output"
