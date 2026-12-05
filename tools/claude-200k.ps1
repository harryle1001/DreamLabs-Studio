# Đặt giới hạn context 200k cho MỌI phiên Claude Code trên máy này (user settings). Chạy 1 lần, chạy lại không sao.
$p = Join-Path $env:USERPROFILE '.claude\settings.json'
New-Item -ItemType Directory -Force -Path (Split-Path $p) | Out-Null
$s = if (Test-Path $p) { Get-Content $p -Raw | ConvertFrom-Json } else { [pscustomobject]@{} }
if (-not $s.env) { $s | Add-Member -NotePropertyName env -NotePropertyValue ([pscustomobject]@{}) }
$s.env | Add-Member -Force -NotePropertyName CLAUDE_CODE_DISABLE_1M_CONTEXT -NotePropertyValue '1'
$s.env | Add-Member -Force -NotePropertyName CLAUDE_CODE_AUTO_COMPACT_WINDOW -NotePropertyValue '200000'
if (Test-Path $p) { Copy-Item $p "$p.bak" -Force }
$s | ConvertTo-Json -Depth 20 | Set-Content $p -Encoding UTF8
Write-Host "Đã đặt 200k vào $p (bản cũ: settings.json.bak)"
