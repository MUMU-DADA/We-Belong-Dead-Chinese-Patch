[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $SourcePck,
    [Parameter(Mandatory = $true)] [string] $OverlayRoot,
    [Parameter(Mandatory = $true)] [string] $OutputPck
)
$ErrorActionPreference = "Stop"

function Read-U32([System.IO.BinaryReader] $r) { return [uint32]$r.ReadUInt32() }
function Read-U64([System.IO.BinaryReader] $r) { return [uint64]$r.ReadUInt64() }
function Align16([uint64] $v) { return ($v + 15) -band [uint64]0xfffffffffffffff0 }
function Put-U64([byte[]] $b, [int] $offset, [uint64] $value) {
    $bytes = [BitConverter]::GetBytes($value)
    [Array]::Copy($bytes, 0, $b, $offset, 8)
}

$blob = [IO.File]::ReadAllBytes($SourcePck)
if ($blob.Length -lt 0x70 -or [Text.Encoding]::ASCII.GetString($blob, 0, 4) -ne "GDPC") { throw "Invalid Godot PCK: $SourcePck" }
$dataBase = [BitConverter]::ToUInt64($blob, 0x18)
$directoryOffset = [BitConverter]::ToUInt64($blob, 0x20)
$r = [IO.BinaryReader]::new([IO.MemoryStream]::new($blob, $false))
$r.BaseStream.Position = [int64]$directoryOffset
$count = Read-U32 $r
$entries = [Collections.Generic.List[object]]::new()
for ($i = 0; $i -lt $count; $i++) {
    $pathLength = Read-U32 $r
    $rawPath = $r.ReadBytes([int]$pathLength)
    $path = [Text.Encoding]::UTF8.GetString($rawPath).TrimEnd([char]0)
    $oldOffset = Read-U64 $r; $oldSize = Read-U64 $r
    $oldMd5 = $r.ReadBytes(16); $flags = Read-U32 $r
    $entries.Add([pscustomobject]@{ Path=$path; Offset=$oldOffset; Size=$oldSize; Md5=$oldMd5; Flags=$flags })
}
$r.Dispose()
$overlay = @{}
if (Test-Path -LiteralPath $OverlayRoot -PathType Container) {
    Get-ChildItem -LiteralPath $OverlayRoot -Recurse -File | ForEach-Object {
        $rel = $_.FullName.Substring((Resolve-Path -LiteralPath $OverlayRoot).Path.Length).TrimStart('\','/') -replace '\\','/'
        $overlay[$rel] = $_.FullName
    }
}
$knownPaths = @{}; foreach ($e in $entries) { $knownPaths[$e.Path.TrimStart('/')] = $true }
foreach ($key in @($overlay.Keys)) {
    if ($key.StartsWith('_')) { $overlay.Remove($key); continue }
    if (-not $knownPaths.ContainsKey($key)) { throw "Overlay contains a path not present in the source PCK: $key" }
}
$out = [IO.MemoryStream]::new()
$out.Write($blob, 0, 0x70)
$newEntries = [Collections.Generic.List[object]]::new(); $replacementCount = 0
foreach ($e in ($entries | Sort-Object Offset)) {
    while (($dataBase + [uint64]$out.Position) % 16 -ne 0) { $out.WriteByte(0) }
    $newOffset = [uint64]$out.Position - $dataBase
    $key = $e.Path.TrimStart('/')
    if ($overlay.ContainsKey($key)) { $data = [IO.File]::ReadAllBytes($overlay[$key]); $replacementCount++ }
    else { $data = $blob[($dataBase + $e.Offset)..($dataBase + $e.Offset + $e.Size - 1)] }
    $out.Write($data, 0, $data.Length)
    $newEntries.Add([pscustomobject]@{ Path=$e.Path; Offset=$newOffset; Size=[uint64]$data.Length; Md5=([Security.Cryptography.MD5]::Create().ComputeHash($data)); Flags=$e.Flags })
}
while ($out.Position % 16 -ne 0) { $out.WriteByte(0) }
$newDirectoryOffset = [uint64]$out.Position
$dw = [IO.BinaryWriter]::new($out, [Text.Encoding]::UTF8, $true)
$dw.Write([uint32]$newEntries.Count)
foreach ($e in $newEntries) {
    $pathBytes = [Text.Encoding]::UTF8.GetBytes($e.Path)
    $pad = (4 - ($pathBytes.Length % 4)) % 4
    $dw.Write([uint32]($pathBytes.Length + $pad)); $dw.Write($pathBytes); if ($pad -gt 0) { $dw.Write((New-Object byte[] $pad)) }
    $dw.Write([uint64]$e.Offset); $dw.Write([uint64]$e.Size); $dw.Write($e.Md5); $dw.Write([uint32]$e.Flags)
}
$dw.Flush(); $result = $out.ToArray(); $out.Dispose()
Put-U64 $result 0x20 $newDirectoryOffset
[IO.File]::WriteAllBytes($OutputPck, $result)
Write-Host "PCK rebuilt: $OutputPck (replaced $replacementCount resources)"
