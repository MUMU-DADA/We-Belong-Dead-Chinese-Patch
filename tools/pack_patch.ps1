[CmdletBinding()]
param(
    [string] $Payload = "",
    [string] $Output = ""
)
$ErrorActionPreference="Stop"; $root=Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path); $patch=Join-Path $root "patch"
if([string]::IsNullOrWhiteSpace($Payload)){$Payload=Join-Path $patch "payload"}; if([string]::IsNullOrWhiteSpace($Output)){$Output=Join-Path $root "We-Belong-Dead-Chinese-Patch.zip"}
if(-not(Test-Path $Payload)){throw "Payload directory not found: $Payload"}
if(Test-Path $Output){Remove-Item -LiteralPath $Output -Force}
Compress-Archive -Path (Join-Path $patch '*') -DestinationPath $Output -CompressionLevel Optimal
Write-Host "Patch ZIP written to $Output"
