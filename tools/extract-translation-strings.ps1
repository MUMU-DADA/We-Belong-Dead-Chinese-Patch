[CmdletBinding()]
param([string] $ExtractedRoot = "", [string] $Output = "")
$ErrorActionPreference="Stop"; $scriptRoot=Split-Path -Parent $MyInvocation.MyCommand.Path; $patchRoot=Split-Path -Parent $scriptRoot
$python=Join-Path $scriptRoot "vendor\python\python.exe"; if(-not(Test-Path -LiteralPath $python -PathType Leaf)){$python=(Get-Command python.exe -ErrorAction SilentlyContinue).Source}
if([string]::IsNullOrWhiteSpace($ExtractedRoot)){$ExtractedRoot=Join-Path $patchRoot "extracted\pck"}; if([string]::IsNullOrWhiteSpace($Output)){$Output=Join-Path $patchRoot "translation\translation-candidates.jsonl"}
$resources=@("Translations\WeBelongDead.en.translation","Translations\CharNames.en.translation"); $all=New-Object System.Collections.Generic.List[string]
$tmp=Join-Path ([IO.Path]::GetTempPath()) ("wbd-translation-"+[Guid]::NewGuid().ToString("N")); New-Item -ItemType Directory -Force $tmp|Out-Null
try { foreach($rel in $resources){$src=Join-Path $ExtractedRoot $rel; if(-not(Test-Path -LiteralPath $src)){throw "Missing translation resource: $src"}; $dst=Join-Path $tmp ((Split-Path $rel -Leaf)+".jsonl"); & $python (Join-Path $scriptRoot "extract_translation_strings.py") $src --source-name ($rel -replace '\\','/') --out $dst; if($LASTEXITCODE -ne 0){throw "Failed to extract $rel"}; $all.AddRange([IO.File]::ReadAllLines($dst,[Text.Encoding]::UTF8))} }
finally { if(Test-Path -LiteralPath $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force} }
New-Item -ItemType Directory -Force (Split-Path $Output)|Out-Null; [IO.File]::WriteAllLines($Output,$all,[Text.UTF8Encoding]::new($false)); Write-Host "Translation candidates written to $Output ($($all.Count) rows)"
