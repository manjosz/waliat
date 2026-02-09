param(
    [switch]$Delete = $false
)

$root = (Split-Path $PSScriptRoot -Parent)
$indexPath = Join-Path $root "index\sessions.index.json"

if (!(Test-Path $indexPath)) {
    Write-Error "Index not found. Please run build-sessions-index.ps1 first."
    exit 1
}

$sessions = Get-Content $indexPath -Raw | ConvertFrom-Json
$now = Get-Date
$expired = @()

foreach ($sess in $sessions) {
    if (!$sess.ended_at) { continue }
    
    $end = [datetime]$sess.ended_at
    $age = ($now - $end).Days
    $policy = $sess.retention
    $isExpired = $false
    $limitDays = 0

    switch -Regex ($policy) {
        "confidential" { $limitDays = 365 } # 1 year
        "internal" { $limitDays = 730 }     # 2 years
        "standard-2y" { $limitDays = 730 }  # 2 years
        "public" { $limitDays = 3650 }      # 10 years
        default { $limitDays = 730 }
    }

    if ($age -gt $limitDays) {
        $expired += [pscustomobject]@{
            id = $sess.id
            topic = $sess.topic
            ended_at = $sess.ended_at
            age_days = $age
            limit_days = $limitDays
            path = Join-Path $root "$($sess.month)\$($sess.session_dir)"
        }
    }
}

if ($expired.Count -eq 0) {
    Write-Output "No expired sessions found."
    exit 0
}

Write-Output "Found $($expired.Count) expired sessions:"
$expired | Select-Object id, topic, ended_at, age_days, limit_days | Format-Table -AutoSize

if ($Delete) {
    foreach ($item in $expired) {
        Write-Output "Deleting $($item.path)..."
        Remove-Item -Recurse -Force $item.path
    }
    Write-Output "Cleanup complete. Please rebuild index."
} else {
    Write-Output "Run with -Delete to remove these sessions."
}
