param()
function Get-ChatRoot { Split-Path $PSScriptRoot -Parent }
function Ensure-MonthDir([datetime]$dt) {
  $root = Get-ChatRoot
  $month = $dt.ToString("yyyy-MM")
  $path = Join-Path $root $month
  if (!(Test-Path $path)) { New-Item -ItemType Directory -Force $path | Out-Null }
  $path
}
function New-DayJson([datetime]$dt) {
  $monthDir = Ensure-MonthDir $dt
  $day = $dt.ToString("yyyy-MM-dd")
  $jl = Join-Path $monthDir "daily_$day.jsonl"
  if (!(Test-Path $jl)) { New-Item -ItemType File -Force $jl | Out-Null }
  $jl
}
function Start-ChatSession([string]$id, [string]$topic, [datetime]$dt = (Get-Date)) {
  $monthDir = Ensure-MonthDir $dt
  $dirName = "{0}-{1}-{2}" -f $dt.ToString("yyyyMMdd"), $id, $topic
  $sessDir = Join-Path $monthDir $dirName
  if (!(Test-Path $sessDir)) { New-Item -ItemType Directory -Force $sessDir | Out-Null }
  $indexMd = Join-Path $sessDir "index.md"
  $indexJsonl = Join-Path $sessDir "index.jsonl"
  $manifest = Join-Path $sessDir "manifest.json"
  if (!(Test-Path $indexMd)) {
    @"
---
id: $id
date: $($dt.ToString("yyyy-MM-dd"))
timezone: UTC+8
participants: ["user","assistant"]
topic: $topic
tags: []
summary: ""
confidentiality: internal
retention: standard-2y
---
# 目录
"@ | Set-Content -Encoding UTF8 $indexMd
  }
  if (!(Test-Path $indexJsonl)) { New-Item -ItemType File -Force $indexJsonl | Out-Null }
  if (!(Test-Path $manifest)) {
    $dayJl = New-DayJson $dt
    $obj = @{
      id = $id
      topic = $topic
      started_at = $dt.ToString("yyyy-MM-ddTHH:mm:ss+08:00")
      ended_at = $null
      timezone = "UTC+8"
      participants = @("user","assistant")
      confidentiality = "internal"
      retention = "standard-2y"
      assets = @()
      day_file = @{ jsonl = Split-Path -Leaf $dayJl }
    }
    $obj | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $manifest
  }
  $sessDir
}
function Get-NextMessageId([string]$indexJsonlPath) {
  if (!(Test-Path $indexJsonlPath)) { return "m1" }
  $count = (Get-Content $indexJsonlPath -ErrorAction SilentlyContinue).Length
  "m$([int]($count + 1))"
}
function Detect-Tags([string]$content) {
  $tags = New-Object System.Collections.Generic.List[string]
  if ($content -match "(?i)cmake") { $tags.Add("cmake") }
  if ($content -match "(?i)msvc") { $tags.Add("msvc") }
  if ($content -match "(?i)clang") { $tags.Add("clang") }
  if ($content -match "建议|proposal") { $tags.Add("proposal") }
  if ($content -match "结论|decision") { $tags.Add("decision") }
  if ($content -match "TODO|待办") { $tags.Add("todo") }
  if ($content -match "风险|risk") { $tags.Add("risk") }
  $tags.ToArray()
}
function Redact([string]$content) {
  $c = $content -replace "([A-Za-z0-9_]{20,})","[REDACTED:SECRET]"
  $c -replace "(?i)apikey\\s*[:=]\\s*\\S+","[REDACTED:APIKEY]"
}
function Get-RelativePath([string]$baseDir, [string]$targetPath) {
  try {
    $baseUri = [System.Uri]((Resolve-Path $baseDir).Path)
    $t = $targetPath
    if ($t -match '^(?i)file://') { $t = $t -replace '^(?i)file://','' }
    $targetUri = [System.Uri]((Resolve-Path $t).Path)
    $rel = $baseUri.MakeRelativeUri($targetUri).ToString()
    [System.Uri]::UnescapeDataString($rel) -replace '/', '\'
  } catch { Split-Path $targetPath -Leaf }
}
function Normalize-References([string]$sessDir, [hashtable[]]$refs) {
  $out = New-Object System.Collections.Generic.List[object]
  foreach ($r in $refs) {
    $u = [string]$r.uri
    if ($u -match '^(?i)https?://') {
      $out.Add($r) | Out-Null
    } else {
      if ($u -match '^(?i)file://') { $u = $u -replace '^(?i)file://','' }
      if ($u -match '^[A-Za-z]:\\' -or $u -match '^\\\\' -or $u -match '^/') {
        $rel = Get-RelativePath $sessDir $u
        $r.uri = $rel
      }
      $out.Add($r) | Out-Null
    }
  }
  $out.ToArray()
}
function Acquire-Lock([string]$dir) {
  $lock = Join-Path $dir ".lock"
  $wait = 0
  while (Test-Path $lock -and $wait -lt 50) { Start-Sleep -Milliseconds 100; $wait++ }
  New-Item -ItemType File -Force $lock | Out-Null
  $lock
}
function Release-Lock([string]$lockPath) {
  if (Test-Path $lockPath) { Remove-Item -Force $lockPath }
}
function Add-ChatMessage([string]$sessDir, [string]$role, [string]$content, [string[]]$extraTags = @(), [hashtable[]]$references = @(), [string]$model = $null, [bool]$writeDaily = $true) {
  $indexMd = Join-Path $sessDir "index.md"
  $indexJsonl = Join-Path $sessDir "index.jsonl"
  $manifest = Join-Path $sessDir "manifest.json"
  if (!(Test-Path $indexJsonl) -or !(Test-Path $manifest)) { throw "Session not initialized." }
  $lock = Acquire-Lock $sessDir
  try {
    $mf = Get-Content $manifest | ConvertFrom-Json
    $msgId = Get-NextMessageId $indexJsonl
    $ts = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss+08:00")
    $tags = Detect-Tags $content
    $tags = $tags + $extraTags | Select-Object -Unique
    $safe = Redact $content
    $normRefs = Normalize-References $sessDir $references
    $obj = @{
      message_id = $msgId
      session_id = $mf.id
      timestamp = $ts
      role = $role
      content = $safe
      tags = $tags
      references = $normRefs
      tools_used = @()
      model = $model
    }
    ($obj | ConvertTo-Json -Depth 6) | Add-Content -Encoding UTF8 $indexJsonl
    @"
## $msgId
$ts [$role]
$safe

"@ | Add-Content -Encoding UTF8 $indexMd
    if ($writeDaily -and $mf.day_file -and $mf.day_file.jsonl) {
      $dayJlPath = Join-Path (Split-Path $sessDir -Parent) $mf.day_file.jsonl
      ($obj | ConvertTo-Json -Depth 6) | Add-Content -Encoding UTF8 $dayJlPath
    }
  } finally {
    Release-Lock $lock
  }
}
function Close-ChatSession([string]$sessDir) {
  $manifest = Join-Path $sessDir "manifest.json"
  $mf = Get-Content $manifest | ConvertFrom-Json
  $mf.ended_at = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss+08:00")
  $mf | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $manifest
}
function Add-SessionAsset([string]$sessDir, [string]$sourcePathOrUrl, [string]$messageId = $null, [string]$destName = $null) {
  $manifest = Join-Path $sessDir "manifest.json"
  if (!(Test-Path $manifest)) { throw "Session manifest not found." }
  $mf = Get-Content $manifest | ConvertFrom-Json
  if (-not $mf.assets) { $mf.assets = @() }
  $p = [string]$sourcePathOrUrl
  if ($p -match '^(?i)https?://') {
    $mf.assets += $p
  } else {
    if ($p -match '^(?i)file://') { throw "Do not register file:// URIs for assets." }
    # local path: copy into session dir and register relative path
    $leaf = if ($destName) { $destName } else { Split-Path $p -Leaf }
    if ($messageId) { $leaf = "{0}_{1}" -f $messageId, $leaf }
    $dest = Join-Path $sessDir $leaf
    if (!(Test-Path $dest)) {
      Copy-Item -Path $p -Destination $dest -Force
    }
    $mf.assets += $leaf
  }
  $mf | ConvertTo-Json -Depth 6 | Set-Content -Encoding UTF8 $manifest
}
function Add-MessageWithAssets(
  [string]$sessDir,
  [string]$role,
  [string]$content,
  [string[]]$assetPathsOrUrls = @(),
  [hashtable[]]$references = @(),
  [string[]]$extraTags = @(),
  [string]$model = $null,
  [bool]$writeDaily = $true,
  [bool]$linkAssets = $true
) {
  $indexJsonl = Join-Path $sessDir "index.jsonl"
  $msgId = Get-NextMessageId $indexJsonl
  foreach ($a in $assetPathsOrUrls) {
    Add-SessionAsset -sessDir $sessDir -sourcePathOrUrl $a -messageId $msgId
    if ($linkAssets -and ($a -notmatch '^(?i)https?://')) {
      $leaf = Split-Path $a -Leaf
      $references += @{ type = "file"; uri = $leaf }
    } elseif ($linkAssets) {
      $references += @{ type = "url"; uri = $a }
    }
  }
  Add-ChatMessage -sessDir $sessDir -role $role -content $content -extraTags $extraTags -references $references -model $model -writeDaily:$writeDaily
}
