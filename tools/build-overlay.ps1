[CmdletBinding()]
param(
    [string] $ExtractedRoot = "",
    [string] $Workset = "",
    [string] $Output = "",
    [switch] $RequireComplete
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$patchRoot = Split-Path -Parent $scriptRoot
$python = Join-Path $scriptRoot "vendor\python\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($ExtractedRoot)) { $ExtractedRoot = Join-Path $patchRoot "extracted\pck" }
if ([string]::IsNullOrWhiteSpace($Workset)) { $Workset = Join-Path $patchRoot "translation\workset.jsonl" }
if ([string]::IsNullOrWhiteSpace($Output)) { $Output = Join-Path $patchRoot "patch\payload\overlay" }
$arguments = @((Join-Path $scriptRoot "apply_workset.py"), $ExtractedRoot, $Workset, "--out", $Output)
if ($RequireComplete) { $arguments += "--require-complete" }
& $python @arguments
if ($LASTEXITCODE -ne 0) { throw "Overlay generation failed with exit code $LASTEXITCODE" }
$uiArguments = @(
    (Join-Path $scriptRoot "patch_ui_resources.py"),
    "--extracted-root", $ExtractedRoot,
    "--output-root", $Output,
    "--font-source", (Join-Path $patchRoot "translation\fonts\SourceHanSansSC-Regular.otf")
)
& $python @uiArguments
if ($LASTEXITCODE -ne 0) { throw "UI and font overlay generation failed with exit code $LASTEXITCODE" }
$manifestPath = Join-Path $patchRoot "patch\payload\patch-manifest.json"
$overlayFiles = @()
if (Test-Path -LiteralPath $Output -PathType Container) {
    $base = (Resolve-Path -LiteralPath $Output).Path
    $overlayFiles = @(Get-ChildItem -LiteralPath $Output -Recurse -File | Where-Object { -not $_.Name.StartsWith("_") } | ForEach-Object {
        $_.FullName.Substring($base.Length).TrimStart('\','/') -replace '\\','/'
    })
}
$manifest = [ordered]@{
    format = 1
    source_game = "We Belong Dead"
    source_pck = "We Belong Dead.pck"
    overlay = $overlayFiles
    notes = "Generated from the completed workset; the installer rebuilds the PCK locally."
}
$manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $manifestPath -Encoding utf8
Write-Host "Overlay manifest updated: $manifestPath ($($overlayFiles.Count) files)"
