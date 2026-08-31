[CmdletBinding()]
param([string] $Workset = "", [switch] $RequireComplete)
$ErrorActionPreference="Stop"; $scriptRoot=Split-Path -Parent $MyInvocation.MyCommand.Path; $patchRoot=Split-Path -Parent $scriptRoot
$python=Join-Path $scriptRoot "vendor\python\python.exe"; if(-not(Test-Path -LiteralPath $python -PathType Leaf)){$python=(Get-Command python.exe -ErrorAction SilentlyContinue).Source}
if([string]::IsNullOrWhiteSpace($Workset)){$Workset=Join-Path $patchRoot "translation\workset.jsonl"}; $args=@((Join-Path $scriptRoot "validate_workset.py"),$Workset); if($RequireComplete){$args+="--require-complete"}; & $python @args; exit $LASTEXITCODE

