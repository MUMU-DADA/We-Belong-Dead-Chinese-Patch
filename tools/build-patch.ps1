[CmdletBinding()]
param([switch] $RequireComplete, [string] $Output = "")
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$overlayArgs = @{}
if ($RequireComplete) { $overlayArgs.RequireComplete = $true }
& (Join-Path $scriptRoot "build-overlay.ps1") @overlayArgs
if ($LASTEXITCODE -ne 0) { throw "Overlay build failed." }
& (Join-Path $scriptRoot "build-release.ps1") -Output $Output
exit $LASTEXITCODE
