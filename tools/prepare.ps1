[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $GameRoot,
    [switch] $RefreshExtraction
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$patchRoot = Split-Path -Parent $scriptRoot
$extracted = Join-Path $patchRoot "extracted\pck"
$inventory = Join-Path $patchRoot "translation\text-inventory.json"
$candidates = Join-Path $patchRoot "translation\translation-candidates.jsonl"
$workset = Join-Path $patchRoot "translation\workset.jsonl"
if ($RefreshExtraction -or -not (Test-Path -LiteralPath (Join-Path $extracted "_pck_manifest.json"))) {
    & (Join-Path $scriptRoot "extract-pck-python.ps1") -GameRoot $GameRoot -Output $extracted
    if ($LASTEXITCODE -ne 0) { throw "PCK extraction failed." }
}
& (Join-Path $scriptRoot "scan-text.ps1") -InputRoot $extracted -Output $inventory
if ($LASTEXITCODE -ne 0) { throw "Text inventory generation failed." }
& (Join-Path $scriptRoot "extract-translation-strings.ps1") -ExtractedRoot $extracted -Output $candidates
if ($LASTEXITCODE -ne 0) { throw "Translation candidate extraction failed." }
if (-not (Test-Path -LiteralPath $workset)) {
    & (Join-Path $scriptRoot "build-workset.ps1") -Inventory $inventory -Output $workset
    if ($LASTEXITCODE -ne 0) { throw "Workset generation failed." }
}
& (Join-Path $scriptRoot "validate-workset.ps1") -Workset $workset
if ($LASTEXITCODE -ne 0) { throw "Workset structural validation failed." }
& (Join-Path $scriptRoot "audit-translation.ps1") -Workset $workset
Write-Host "Preparation audit complete. Existing workset preserved: $workset"
