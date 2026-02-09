param()
$root = (Split-Path $PSScriptRoot -Parent)
$indexDir = Join-Path $root "index"
if (!(Test-Path $indexDir)) { New-Item -ItemType Directory -Force $indexDir | Out-Null }
$sessions = New-Object System.Collections.Generic.List[object]
Get-ChildItem -Directory $root | Where-Object { $_.Name -match "^\d{4}-\d{2}$" } | ForEach-Object {
  $monthDir = $_.FullName
  Get-ChildItem -Directory $monthDir | ForEach-Object {
    $sessDir = $_.FullName
    $manifest = Join-Path $sessDir "manifest.json"
    if (Test-Path $manifest) {
      try {
        $mf = Get-Content $manifest | ConvertFrom-Json
        $sessions.Add([pscustomobject]@{
          id = $mf.id
          topic = $mf.topic
          started_at = $mf.started_at
          ended_at = $mf.ended_at
          timezone = $mf.timezone
          participants = $mf.participants
          confidentiality = $mf.confidentiality
          retention = $mf.retention
          tags = $mf.tags
          month = Split-Path $monthDir -Leaf
          session_dir = Split-Path $sessDir -Leaf
          day_file = $mf.day_file
        })
      } catch {}
    }
  }
}
$outPath = Join-Path $indexDir "sessions.index.json"
$sessions | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $outPath
Write-Output ("Sessions indexed: {0}" -f $sessions.Count)
