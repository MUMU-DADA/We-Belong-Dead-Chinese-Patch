$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$game = $root
$marker = Join-Path $game "We Belong Dead.pck.chinese-patch-backup"
$source = Join-Path $game "We Belong Dead.pck"
if (-not (Test-Path -LiteralPath $marker)) { throw "Chinese patch backup was not found." }
Copy-Item -LiteralPath $marker -Destination $source -Force
Remove-Item -LiteralPath $marker -Force
Write-Host "Chinese patch removed; original PCK restored."
