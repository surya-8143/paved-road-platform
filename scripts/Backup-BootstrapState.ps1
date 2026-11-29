[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[0-9]{12}$')][string]$AccountId,
    [ValidateSet('ap-southeast-2')][string]$Region = 'ap-southeast-2'
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Security
# Read only the bootstrap state; no CLI credential cache is included.
$python = 'import base64,pathlib,sys; p=pathlib.Path.home()/".local/state/paved-road"/sys.argv[1]/sys.argv[2]/"bootstrap/bootstrap/terraform.tfstate"; print(base64.b64encode(p.read_bytes()).decode())'
$encoded = & wsl -d Ubuntu-24.04 --exec python3 -c $python $AccountId $Region
if ($LASTEXITCODE -ne 0) { throw 'Cannot read bootstrap state' }
$bytes = [Convert]::FromBase64String($encoded.Trim())
$state = [Text.Encoding]::UTF8.GetString($bytes) | ConvertFrom-Json
if ($state.version -ne 4 -or -not $state.lineage -or $state.resources.Count -eq 0) { throw 'Unexpected bootstrap state format' }
$entropy = [Text.Encoding]::UTF8.GetBytes('paved-road-bootstrap-state-v1:' + $AccountId + ':' + $Region)
$protected = [Security.Cryptography.ProtectedData]::Protect($bytes,$entropy,[Security.Cryptography.DataProtectionScope]::CurrentUser)
$restored = [Security.Cryptography.ProtectedData]::Unprotect($protected,$entropy,[Security.Cryptography.DataProtectionScope]::CurrentUser)
if ([Convert]::ToBase64String($restored) -cne [Convert]::ToBase64String($bytes)) { throw 'Backup round-trip verification failed' }
$workspace = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$destination = Join-Path $workspace '.local\backups'
New-Item -ItemType Directory -Path $destination -Force | Out-Null
$name = 'bootstrap-' + $AccountId + '-' + $Region + '-' + [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ') + '.dpapi'
$path = Join-Path $destination $name
[IO.File]::WriteAllBytes($path,$protected)
$hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
[pscustomobject]@{Path=$path;SHA256=$hash;ResourceBlocks=$state.resources.Count;ResourceInstances=($state.resources | ForEach-Object { $_.instances.Count } | Measure-Object -Sum).Sum;Protection='Windows DPAPI CurrentUser';RoundTripVerified=$true} | ConvertTo-Json
$bytes = $null
$restored = $null
$encoded = $null
$state = $null
