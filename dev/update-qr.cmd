@echo off
chcp 65001 >nul
setlocal
rem 一键更新微信群二维码：把新图拖到本文件上，或直接传路径
if "%~1"=="" (
  echo.
  echo   用法：把新的二维码图片【拖到本文件上】，或运行：
  echo         update-qr.cmd "C:\path\to\new-qr.png"
  echo.
  pause
  exit /b 1
)
set ROOT=%~dp0..
echo 复制 %~1 → docs\wechat-qr.png
copy /Y "%~1" "%ROOT%\docs\wechat-qr.png" >nul || (echo 复制失败 & pause & exit /b 1)
cd /d "%ROOT%"
git add docs/wechat-qr.png || (echo git add 失败 & pause & exit /b 1)
git -c user.name=oWo1025 -c user.email=liancai1025@163.com commit -m "docs: 更新微信群二维码" || (echo 提交失败，可能没有变化 & pause & exit /b 1)
git push origin main || (echo 推送失败：检查网络或 GitHub 登录 & pause & exit /b 1)
echo.
echo 完成：README 与 GitHub 上的二维码已更新。
pause
