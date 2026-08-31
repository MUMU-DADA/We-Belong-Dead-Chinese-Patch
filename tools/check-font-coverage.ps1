[CmdletBinding()]
param([Parameter(Mandatory=$true,ValueFromRemainingArguments=$true)][string[]] $Fonts)
$ErrorActionPreference="Stop"; $scriptRoot=Split-Path -Parent $MyInvocation.MyCommand.Path; $python=Join-Path $scriptRoot "vendor\python\python.exe"; if(-not(Test-Path -LiteralPath $python)){$python=(Get-Command python.exe -ErrorAction SilentlyContinue).Source}; & $python (Join-Path $scriptRoot "check_font_coverage.py") @Fonts; exit $LASTEXITCODE
