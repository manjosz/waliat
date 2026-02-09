param(
    [string]$Query = $null,
    [string]$Tag = $null,
    [switch]$Open
)

$root = (Split-Path $PSScriptRoot -Parent)
$indexPath = Join-Path $root "index\sessions.index.json"

if (!(Test-Path $indexPath)) {
    Write-Error "Index not found at $indexPath. Please run build-sessions-index.ps1 first."
    exit 1
}

$sessions = Get-Content $indexPath -Raw | ConvertFrom-Json

if ($Query) {
    $sessions = $sessions | Where-Object { 
        ($_.topic -match $Query) -or ($_.id -match $Query)
    }
}

if ($Tag) {
    $sessions = $sessions | Where-Object {
        # Check if manifest has tags or if we have a separate tags index (currently simple sessions index doesn't list all tags deeply unless we enriched it, 
        # but let's assume we rely on what's in sessions index. 
        # The current build-index script doesn't put tags in sessions.index.json explicitly in the list object?
        # Let's check build-sessions-index.ps1 content.
        # It adds: id, topic, started_at, ended_at, timezone, participants, confidentiality, retention, month, session_dir, day_file.
        # It DOES NOT add tags currently.
        # We should update build-sessions-index.ps1 to include tags first if we want to filter by tag.
        # For now, let's assume we might need to update build script or just filter by topic/id.
        # But wait, the user asked for optimization. I should update build script to include tags.
        # I will assume tags will be there after I update the build script.
        $_.tags -contains $Tag
    }
}

# Display
$sessions | Select-Object id, topic, month, started_at | Format-Table -AutoSize

if ($Open -and $sessions.Count -gt 0) {
    $target = $sessions[0]
    if ($sessions.Count -gt 1) {
        Write-Warning "Multiple matches found. Opening the most recent one: $($target.id) - $($target.topic)"
        $target = $sessions | Sort-Object started_at -Descending | Select-Object -First 1
    }
    
    $sessPath = Join-Path $root "$($target.month)\$($target.session_dir)"
    $indexMd = Join-Path $sessPath "index.md"
    
    if (Test-Path $indexMd) {
        Invoke-Item $indexMd
    } else {
        Invoke-Item $sessPath
    }
}
