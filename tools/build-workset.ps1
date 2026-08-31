[CmdletBinding()]
param([string] $Inventory = "", [string] $Output = "")
$ErrorActionPreference="Stop"; $scriptRoot=Split-Path -Parent $MyInvocation.MyCommand.Path; $patchRoot=Split-Path -Parent $scriptRoot
$python=Join-Path $scriptRoot "vendor\python\python.exe"; if(-not(Test-Path -LiteralPath $python -PathType Leaf)){$python=(Get-Command python.exe -ErrorAction SilentlyContinue).Source}; if([string]::IsNullOrWhiteSpace($python)){$python=(Get-Command py.exe -ErrorAction SilentlyContinue).Source}; if([string]::IsNullOrWhiteSpace($python)){throw "Python 3 is required to build the workset."}
if([string]::IsNullOrWhiteSpace($Inventory)){$Inventory=Join-Path $patchRoot "translation\text-inventory.json"}; if([string]::IsNullOrWhiteSpace($Output)){$Output=Join-Path $patchRoot "translation\workset.jsonl"}
& $python (Join-Path $scriptRoot "build_workset.py") $Inventory --out $Output; if($LASTEXITCODE -ne 0){throw "Workset generation failed"}; Write-Host "Translation workset written to $Output"
