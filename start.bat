@echo off
cd /d "%~dp0"
title HIKROBOT WMS
echo Starting HIKROBOT WMS ...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-local.ps1"
set ERR=%ERRORLEVEL%
if not "%ERR%"=="0" (
  echo.
  echo Start failed. See daphne.err.log
  pause
  exit /b %ERR%
)
exit /b 0