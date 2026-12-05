[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9]{12}$')][string]$AccountId,
    [ValidateSet('demo','template')][string]$Service = 'demo'
)
$ErrorActionPreference = 'Stop'
$directory = Join-Path $env:LOCALAPPDATA "PavedRoad\Audits\$AccountId\$Service"
[IO.Directory]::CreateDirectory($directory) | Out-Null
$log = Join-Path $directory ('audit-{0}.log' -f [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss'))
try {
    & (Join-Path $PSScriptRoot 'Invoke-FreePlan.ps1') -Action audit -AccountId $AccountId -Service $Service *> $log
    $report = Get-Content -LiteralPath $log
    $drift = $report | Select-String '^AUDIT_DRIFT=(clean|not_deployed|detected|unexpected_resources_after_teardown)$'
    $usage = $report | Select-String '^AUDIT_USAGE_WARNINGS=(\d+)$'
    if (@($drift).Count -ne 1 -or @($usage).Count -ne 1) { throw 'Audit output incomplete' }
    $findings = @()
    if ($drift.Matches[0].Groups[1].Value -in @('detected','unexpected_resources_after_teardown')) { $findings += 'AWS drift' }
    if ([int]$usage.Matches[0].Groups[1].Value -gt 0) { $findings += 'Free Tier usage above 80%' }
    foreach ($finding in $findings) {
        $title = "$finding - paved-$Service"
        $repo = 'surya-8143/paved-road-platform'
        # Windows PowerShell 5.1 strips embedded quotes when forwarding native arguments.
        # Search by words and match the full title against the returned JSON below.
        $query = 'in:title ' + ($title -replace '[^a-zA-Z0-9 ]', ' ')
        $open = & gh issue list --repo $repo --state open --search $query --limit 100 --json title
        if ($LASTEXITCODE -ne 0) { throw 'Could not check open audit issues' }
        if (@($open | ConvertFrom-Json | Where-Object { $_.title -ceq $title }).Count -eq 0) {
            $bodyFile = Join-Path $directory 'notification.txt'
            [IO.File]::WriteAllText($bodyFile,"The weekly check found $finding for the $Service service. Review the private audit log on the operator workstation and the operations runbook. Close this issue after verification.")
            & gh issue create --repo $repo --title $title --body-file $bodyFile >> $log
            if ($LASTEXITCODE -ne 0) { throw 'Could not open project audit issue' }
        }
    }
    if ($findings.Count) { exit 2 }
    exit 0
} catch {
    Add-Content -LiteralPath $log -Value "Audit requires attention. $_"
    exit 1
}
