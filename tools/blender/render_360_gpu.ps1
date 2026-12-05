# Render lai 14 mau xoay 360 tren may co GPU NVIDIA (net hon ban CPU: 1600px, nhieu sample hon), roi nen WebP.
#   powershell -ExecutionPolicy Bypass -File tools\blender\render_360_gpu.ps1            -> ca 14 mau
#   powershell -ExecutionPolicy Bypass -File tools\blender\render_360_gpu.ps1 watch ring -> chi vai mau
# Chay lai bat cu luc nao: khung da render se duoc bo qua. Khung PNG: tools\blender\out\gpu\<ten>\
param([string[]]$Only)
$ErrorActionPreference = 'Continue'
$Root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$Blender = @('E:\apps\Blender-5.3\blender.exe', 'D:\apps\Blender-5.3\blender.exe', "$env:ProgramFiles\Blender Foundation\Blender 5.3\blender.exe") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $Blender) { $Blender = (Get-Command blender -ErrorAction SilentlyContinue).Source }
if (-not $Blender) { Write-Host 'Khong tim thay Blender 5.x'; exit 1 }
$Py = @('E:\ai-cache\venvs\media\Scripts\python.exe', 'D:\ai-cache\venvs\media\Scripts\python.exe', 'python') | Where-Object { $_ -eq 'python' -or (Test-Path $_) } | Select-Object -First 1
$Size = 1600; $Frames = 72
# ten, script, tham so them, so sample, thu muc dich
$Jobs = @(
  @('watch',           'watch360.py',   '',                       256, 'watch-360'),
  @('perfume-amber',   'glass360.py',   '--item perfume-amber',   192, 'perfume-amber-360'),
  @('perfume-pink',    'glass360.py',   '--item perfume-pink',    192, 'perfume-pink-360'),
  @('bottle-frost',    'glass360.py',   '--item bottle-frost',    192, 'bottle-frost-360'),
  @('decanter',        'glass360.py',   '--item decanter',        192, 'decanter-360'),
  @('candle-green',    'glass360.py',   '--item candle-green',    192, 'candle-green-360'),
  @('headphone-white', 'product360.py', '--item headphone-white', 256, 'headphone-white-360'),
  @('headphone-black', 'product360.py', '--item headphone-black', 256, 'headphone-black-360'),
  @('vase-white',      'product360.py', '--item vase-white',      256, 'vase-white-360'),
  @('vase-blue',       'product360.py', '--item vase-blue',       256, 'vase-blue-360'),
  @('bag',             'bag360.py',     '',                       256, 'bag-noir-360'),
  @('shoe',            'shoe360.py',    '',                       192, 'shoe-tan-360'),
  @('ring',            'ring360.py',    '',                       256, 'ring-rose-360'),
  @('skin',            'skin360.py',    '',                       192, 'skin-white-360')
)
Set-Location $Root
foreach ($j in $Jobs) {
  $name, $script, $extra, $spp, $dst = $j
  if ($Only -and ($Only -notcontains $name)) { continue }
  $out = Join-Path $Root "tools\blender\out\gpu\$name"
  New-Item -ItemType Directory -Force -Path $out | Out-Null
  Write-Host "=== $name ($script) -> $out"
  $bargs = @('-b', '-P', "tools\blender\$script", '--') + ($extra -split ' ' | Where-Object { $_ }) + @('--size', $Size, '--samples', $spp, '--frames', $Frames, '--out', $out)
  & $Blender @bargs 2>&1 | Select-String -Pattern 'khung|frame|gpu|Error|error|xong' | ForEach-Object { $_.Line }
  $n = (Get-ChildItem $out -Filter '*.png' | Where-Object { $_.Name -match '^\d{3}\.png$' }).Count
  if ($n -ge $Frames) {
    & $Py tools\blender\watch360_pack.py --src $out --dst "img\real\$dst" --big 1200 --small 780 --q 88
  } else { Write-Host "  !! $name moi co $n/$Frames khung, chua nen" }
}
Write-Host 'Xong.'
