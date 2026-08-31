[CmdletBinding()]
param(
    [string] $InputRoot = "",
    [string] $Output = ""
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $scriptRoot "vendor\python\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { $python = (Get-Command python.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($python)) { $python = (Get-Command py.exe -ErrorAction SilentlyContinue).Source }
if ([string]::IsNullOrWhiteSpace($python)) { throw "Python 3 is required to run the text scanner." }
if ([string]::IsNullOrWhiteSpace($InputRoot)) { $InputRoot = Join-Path (Split-Path -Parent $scriptRoot) "extracted\pck" }
if ([string]::IsNullOrWhiteSpace($Output)) { $Output = Join-Path (Split-Path -Parent $scriptRoot) "translation\text-inventory.json" }
& $python (Join-Path $scriptRoot "scan_text.py") $InputRoot --out $Output
if ($LASTEXITCODE -ne 0) { throw "Text scan failed with exit code $LASTEXITCODE" }
Write-Host "Text inventory written to $Output"
