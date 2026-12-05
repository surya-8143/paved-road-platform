[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][ValidatePattern('^[0-9]{12}$')][string]$AccountId,
    [ValidateSet('demo','template')][string]$Service = 'demo',
    [switch]$Remove
)
$ErrorActionPreference = 'Stop'
$name = "Paved Road audit $AccountId $Service"
$runner = Join-Path $PSScriptRoot 'Run-WeeklyAudit.ps1'
$shellPath = (Get-Command powershell.exe).Source
$arguments = '-NoLogo -NoProfile -NonInteractive -WindowStyle Hidden -File "{0}" -AccountId {1} -Service {2}' -f $runner,$AccountId,$Service
$existing = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($existing -and ($existing.Actions.Count -ne 1 -or $existing.Actions[0].Arguments -ne $arguments -or $existing.Actions[0].Execute -ne $shellPath)) {
    throw 'The task name is already in use with a different action.'
}
if ($Remove) {
    if ($existing -and $PSCmdlet.ShouldProcess($name,'Unregister project audit')) {
        Unregister-ScheduledTask -TaskName $name -Confirm:$false
    }
    return
}
if ($PSCmdlet.ShouldProcess($name,'Register weekly read-only AWS audit')) {
    $action = New-ScheduledTaskAction -Execute $shellPath -Argument $arguments
    $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At '09:00'
    $principal = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 15)
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
    Get-ScheduledTaskInfo -TaskName $name | Select-Object TaskName,NextRunTime,LastTaskResult
}
