[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-fA-F0-9]{40}$')][string]$Commit,
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9]+$')][string]$RunId,
    [ValidatePattern('^[a-fA-F0-9]{64}$')][string]$ExpectedSha256,
    [switch]$Launch
)
$ErrorActionPreference = 'Stop'
$file = Get-Item -LiteralPath $Executable
if ($file.PSIsContainer -or $file.Name -ne 'uym-scholar.exe') {
    throw 'Select the extracted uym-scholar.exe from the candidate artifact.'
}
$stream = [System.IO.File]::OpenRead($file.FullName)
$reader = New-Object System.IO.BinaryReader($stream)
try {
    if ($stream.Length -lt 64 -or $reader.ReadUInt16() -ne 0x5a4d) { throw 'Not a Windows PE executable.' }
    $stream.Position = 60
    $offset = $reader.ReadInt32()
    if ($offset -lt 64 -or $offset -gt ($stream.Length - 26)) { throw 'Invalid PE header.' }
    $stream.Position = $offset
    if ($reader.ReadUInt32() -ne 0x4550) { throw 'Invalid PE signature.' }
    if ($reader.ReadUInt16() -ne 0x8664) { throw 'Expected x64 executable.' }
    $stream.Position = $offset + 24
    if ($reader.ReadUInt16() -ne 0x20b) { throw 'Expected PE32+ executable.' }
} finally {
    $reader.Dispose()
    $stream.Dispose()
}
$hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
if ($ExpectedSha256 -and $hash -ne $ExpectedSha256.ToLowerInvariant()) { throw 'SHA-256 mismatch.' }
$sig = Get-AuthenticodeSignature -LiteralPath $file.FullName
if ($sig.Status -notin @('Valid','NotSigned')) { throw "Unexpected signature status: $($sig.Status)" }
$report = [ordered]@{
    recorded_at_utc = [DateTime]::UtcNow.ToString('o')
    candidate_commit = $Commit.ToLowerInvariant()
    github_run_id = $RunId
    filename = $file.Name
    bytes = $file.Length
    sha256 = $hash
    architecture = 'x64'
    authenticode = $sig.Status.ToString()
    expected_hash_matched = [bool]$ExpectedSha256
    metadata_only = $true
}
$report | ConvertTo-Json
if ($Launch) {
    if (-not $ExpectedSha256) { throw 'Supply an independently obtained expected SHA-256 before launching.' }
    if ($sig.Status -ne 'Valid') { Write-Warning 'Unsigned internal candidate. Keep Windows protections enabled.' }
    Start-Process -FilePath $file.FullName
}
