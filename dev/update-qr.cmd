@echo off
setlocal
rem 一键更新群二维码：把新图拖到本文件上即可
if "%~1"=="" (
  echo.
  echo   Usage: drag a new QR image onto this file, or:
  echo          update-qr.cmd "C:\path\new-qr.png"
  echo.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0update-qr.ps1" -Path "%~1"
echo.
pause
