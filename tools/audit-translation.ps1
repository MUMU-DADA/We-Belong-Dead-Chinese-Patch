[CmdletBinding()]
param(
    [string] $Workset = "",
    [string] $Output = "",
    [switch] $RequireClean
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$patchRoot = Split-Path -Parent $scriptRoot
$python = Join-Path $scriptRoot "vendor\python\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($Workset)) { $Workset = Join-Path $patchRoot "translation\workset.jsonl" }
if ([string]::IsNullOrWhiteSpace($Output)) { $Output = Join-Path $patchRoot "translation\TRANSLATION_QA_REPORT.json" }
$args = @((Join-Path $scriptRoot "audit_translation.py"), $Workset, "--out", $Output)
if ($RequireClean) { $args += "--require-clean" }
& $python @args
exit $LASTEXITCODE
