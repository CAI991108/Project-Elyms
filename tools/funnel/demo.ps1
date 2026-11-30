# tools/funnel/demo.ps1 - 合成源 -> 契约 v2 bundle -> verify -> preview，一条命令跑完。
# 用法：pwsh -File tools/funnel/demo.ps1
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location $root
$env:PYTHONUTF8 = '1'

$demo = Join-Path $root 'work\funnel\demo'
if (Test-Path $demo) { Remove-Item -Recurse -Force $demo }
$source = Join-Path $demo 'source\synth.mp4'
$bundle = Join-Path $demo 'bundle'
$preview = Join-Path $demo 'preview-block.ansi'
New-Item -ItemType Directory -Force (Split-Path $source) | Out-Null

Write-Host '== 1/5 生成合成源（lavfi testsrc2 + sine，不使用仓库素材）'
$ffArgs = @(
    '-hide_banner', '-loglevel', 'error', '-y',
    '-f', 'lavfi', '-i', 'testsrc2=size=320x192:rate=24:duration=3',
    '-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000:duration=3',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-shortest', $source
)
& ffmpeg @ffArgs
if ($LASTEXITCODE -ne 0) { throw 'ffmpeg 生成合成源失败' }

Write-Host '== 2/5 make（契约 v2 bundle）'
python tools/funnel/funnel.py make --src $source --out $bundle --slug demo --grid 80x24 --fps 8 --seconds 2
if ($LASTEXITCODE -ne 0) { throw 'make 失败' }

Write-Host '== 3/5 verify（摘要 + 同源重建）'
python tools/funnel/funnel.py verify --bundle $bundle --src $source
if ($LASTEXITCODE -ne 0) { throw 'verify 失败' }

Write-Host '== 4/5 preview'
python tools/funnel/funnel.py preview --bundle $bundle --slug demo --mode block --out $preview
if ($LASTEXITCODE -ne 0) { throw 'preview 失败' }

Write-Host '== 5/5 契约检查器（ElymsPrism 同目录时）'
$checker = Join-Path (Split-Path $root -Parent) 'ElymsPrism\tools\check_bundle.py'
if (Test-Path $checker) {
    python $checker $bundle
    if ($LASTEXITCODE -ne 0) { throw '契约检查失败' }
} else {
    Write-Host "跳过：未找到 $checker（完整一致性检查在 ElymsPrism 仓）"
}

Write-Host ''
Write-Host "产物目录：$demo"
Get-ChildItem -Recurse -File $demo | Select-Object FullName, Length | Format-Table -AutoSize
