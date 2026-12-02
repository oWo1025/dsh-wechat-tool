# 一键更新微信群二维码
# 用法：把新图拖到 update-qr.cmd 上，或：update-qr.cmd "D:\path\new-qr.png"
#       只想看会发生什么：update-qr.cmd "某张图.png" -WhatIf
param(
  [Parameter(Mandatory = $true)][string]$Path,
  [switch]$WhatIf,
  [switch]$NoPush
)

$ErrorActionPreference = 'Stop'
function Step($msg) { Write-Host "[$([char]0x2022)] $msg" -ForegroundColor Cyan }
function Fail($msg) { Write-Host "× $msg" -ForegroundColor Red; exit 1 }

if (-not (Test-Path -LiteralPath $Path)) { Fail "找不到文件：$Path" }
$src = (Resolve-Path -LiteralPath $Path).Path
$root = Split-Path -Parent $PSScriptRoot
$dest = Join-Path $root 'docs\wechat-qr.png'

Step "源文件：$src"
Step "目标：$dest"

if ($WhatIf) {
  Step "（演练模式）不会复制、不会提交"
  exit 0
}

if ($src -eq $dest) {
  Step "源文件就是目标文件，跳过复制"
} else {
  Copy-Item -LiteralPath $src -Destination $dest -Force
  Step "已复制到 docs/wechat-qr.png"
}

Push-Location $root
try {
  git add docs/wechat-qr.png
  $changed = $true
  git diff --cached --quiet -- docs/wechat-qr.png
  if ($LASTEXITCODE -eq 0) { $changed = $false }
  if (-not $changed) {
    Step "图片内容和之前一样，跳过提交"
  } else {
    git -c user.name=oWo1025 -c user.email=liancai1025@163.com commit -m "docs: 更新微信群二维码" | Out-Null
    Step "已提交"
  }
  if ($NoPush) { Step "（-NoPush）跳过推送"; exit 0 }
  Step "正在推送…"
  git push origin main
  if ($LASTEXITCODE -ne 0) { Fail "推送失败：检查网络或 GitHub 登录状态" }
  Step "完成：README 与 GitHub 上的二维码已更新"
} finally {
  Pop-Location
}
