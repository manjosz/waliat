param()
$root = (Split-Path $PSScriptRoot -Parent)
$errors = New-Object System.Collections.Generic.List[string]
function Add-Err([string]$msg) { $errors.Add($msg) | Out-Null }
Get-ChildItem -Directory $root | Where-Object { $_.Name -match "^\d{4}-\d{2}$" } | ForEach-Object {
  $monthDir = $_.FullName
  Get-ChildItem -Directory $monthDir | ForEach-Object {
    $sessDir = $_.FullName
    $name = Split-Path $sessDir -Leaf
    if ($name -notmatch "^\d{8}-\d{2,}-[a-z0-9-]+$") { Add-Err "bad session dir name: $name" }
    $indexMd = Join-Path $sessDir "index.md"
    $indexJsonl = Join-Path $sessDir "index.jsonl"
    $manifest = Join-Path $sessDir "manifest.json"
    if (!(Test-Path $indexMd)) { Add-Err "missing index.md: $name" }
    if (!(Test-Path $indexJsonl)) { Add-Err "missing index.jsonl: $name" }
    if (!(Test-Path $manifest)) { Add-Err "missing manifest.json: $name" }
    if (Test-Path $manifest) {
      try {
        $mf = Get-Content $manifest | ConvertFrom-Json
        if (-not $mf.id) { Add-Err "missing id in manifest: $name" }
        if (-not $mf.topic) { Add-Err "missing topic in manifest: $name" }
        if (-not $mf.timezone) { Add-Err "missing timezone in manifest: $name" }
        if (-not $mf.participants) { Add-Err "missing participants in manifest: $name" }
        if ($mf.assets) {
          foreach ($a in $mf.assets) {
            $p = [string]$a
            if ($p -match '^(?i)https?://') { continue }
            if ($p -match '^(?i)file://') { Add-Err ("asset must not use file URI: {0}:{1}" -f $name, $p); continue }
            if ($p -match '^[A-Za-z]:\\' -or $p -match '^\\\\' -or $p -match '^/') { Add-Err ("asset path must be relative: {0}:{1}" -f $name, $p); continue }
            if ($p -match '(^|[\\/])\\.\\.') { Add-Err ("asset path must not contain .. segments: {0}:{1}" -f $name, $p) }
          }
        }
      } catch { Add-Err "invalid manifest json: $name" }
    }
    if (Test-Path $indexJsonl) {
      $lines = Get-Content $indexJsonl -ErrorAction SilentlyContinue
      $i = 0
      foreach ($ln in $lines) {
        $i++
        if ($ln -notmatch "^{.*}$") { Add-Err "invalid json syntax: $name#$i"; continue }
        $msg = ($ln | Select-String -Pattern '"message_id"\s*:\s*"([^"]+)"' -AllMatches).Matches
        $sid = ($ln | Select-String -Pattern '"session_id"\s*:\s*"([^"]+)"' -AllMatches).Matches
        $ts  = ($ln | Select-String -Pattern '"timestamp"\s*:\s*"([^"]+)"' -AllMatches).Matches
        $role= ($ln | Select-String -Pattern '"role"\s*:\s*"([^"]+)"' -AllMatches).Matches
        $cnt = ($ln | Select-String -Pattern '"content"\s*:\s*".+"' -AllMatches).Matches
        if ($msg.Count -eq 0) { Add-Err "missing message_id: $name#$i" }
        if ($sid.Count -eq 0) { Add-Err "missing session_id: $name#$i" }
        if ($ts.Count  -eq 0) { Add-Err "missing timestamp: $name#$i" }
        if ($role.Count -eq 0) { Add-Err "missing role: $name#$i" }
        if ($cnt.Count -eq 0) { Add-Err "missing content: $name#$i" }
        try {
          $obj = $ln | ConvertFrom-Json
          if ($obj.references) {
            foreach ($r in $obj.references) {
              $u = [string]$r.uri
              if ($u -match '^(?i)https?://') { continue }
              if ($u -match '^(?i)file://') { Add-Err ("reference must not use file URI: {0}:{1}#ref" -f $name, $i); continue }
              if ($u -match '^[A-Za-z]:\\' -or $u -match '^\\\\' -or $u -match '^/') { Add-Err ("reference path must be relative: {0}:{1}#ref" -f $name, $i); continue }
              if ($u -match '(^|[\\/])\\.\\.') { Add-Err ("reference must not contain .. segments: {0}:{1}#ref" -f $name, $i) }
            }
          }
        } catch { }
      }
    }
    if (Test-Path $indexMd) {
      $mdLines = Get-Content $indexMd -ErrorAction SilentlyContinue
      $j = 0
      foreach ($ln in $mdLines) {
        $j++
        $matches = Select-String -InputObject $ln -Pattern '!\[[^\]]*\]\(([^)]+)\)|\[[^\]]*\]\(([^)]+)\)' -AllMatches
        foreach ($m in $matches.Matches) {
          $t = $m.Groups[1].Value
          if ([string]::IsNullOrWhiteSpace($t)) { continue }
          if ($t -match '^(?i)https?://') { continue }
          if ($t -match '^(?i)file://') { Add-Err ("markdown link must not use file URI: {0}#L{1}" -f $name, $j); continue }
          if ($t -match '^[A-Za-z]:\\' -or $t -match '^\\\\' -or $t -match '^/') { Add-Err ("markdown link must be relative: {0}#L{1}" -f $name, $j); continue }
          if ($t -match '(^|[\\/])\\.\\.') { Add-Err ("markdown link must not contain .. segments: {0}#L{1}" -f $name, $j) }
        }
      }
    }
  }
}
if ($errors.Count -gt 0) {
  $errors | ForEach-Object { Write-Output $_ }
  Write-Output ("errors: {0}" -f $errors.Count)
  exit 1
} else {
  Write-Output "lint ok"
}
