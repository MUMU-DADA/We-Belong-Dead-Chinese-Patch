[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $GameRoot,
    [string] $Output = ""
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $scriptRoot "vendor\python\python.exe"
$pck = Join-Path $GameRoot "We Belong Dead.pck"
if ([string]::IsNullOrWhiteSpace($Output)) {
    $Output = Join-Path (Split-Path -Parent $scriptRoot) "extracted\pck"
}
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($python)) { $python = (Get-Command py.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($python)) { throw "Python 3 is required to run the extractor." }
if (-not (Test-Path -LiteralPath $pck -PathType Leaf)) { throw "PCK not found: $pck" }
$extractor = Join-Path $scriptRoot "pck_extract.py"
& $python $extractor $pck --out $Output
if ($LASTEXITCODE -ne 0) { throw "PCK extraction failed with exit code $LASTEXITCODE" }
Write-Host "Extracted PCK resources to $Output"
