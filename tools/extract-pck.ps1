[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $GameRoot,
    [string] $Output = ""
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$args = @{ GameRoot = $GameRoot }
if (-not [string]::IsNullOrWhiteSpace($Output)) { $args.Output = $Output }
& (Join-Path $scriptRoot "extract-pck-python.ps1") @args
exit $LASTEXITCODE
