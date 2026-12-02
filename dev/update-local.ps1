# 本地开发版更新：重建 client.js，然后提示重启 DSH
param([switch]$NoPause)
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "[1/2] 重建 client.js ..." -ForegroundColor Cyan
& node dev/build.mjs
if ($LASTEXITCODE -ne 0) {
  Write-Host "x 构建失败，先不要重启" -ForegroundColor Red
  if (-not $NoPause) { Read-Host "按回车关闭" | Out-Null }
  exit 1
}

Write-Host "[2/2] 冒烟测试 ..." -ForegroundColor Cyan
& node dev/smoke.cjs | Select-String -Pattern 'ALL PASS|FAIL'
if ($LASTEXITCODE -ne 0) {
  Write-Host "x 冒烟未通过，先别重启" -ForegroundColor Red
  if (-not $NoPause) { Read-Host "按回车关闭" | Out-Null }
  exit 1
}

$ver = (& node -p "require('./package.json').version") -join ''
Write-Host ""
Write-Host "完成，当前版本 $ver" -ForegroundColor Green
Write-Host "接下来：完全退出并重开 DSH（客户端 bundle 只在启动时加载）。" -ForegroundColor Yellow
Write-Host "  本地目录安装 → 重开即生效" -ForegroundColor DarkGray
Write-Host "  npm 安装     → 先在插件页卸载，再用 添加插件 输入 E:\dsh\wechat-tool 重装" -ForegroundColor DarkGray
if (-not $NoPause) { Read-Host "按回车关闭" | Out-Null }
