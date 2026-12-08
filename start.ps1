# Start API + Web from repo root
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

Write-Host "Installing web deps (if needed)..."
if (-not (Test-Path "apps\web\node_modules")) {
  npm install --prefix apps/web
}

Write-Host "Starting API on :8000 ..."
Start-Process powershell -ArgumentList @(
  "-NoExit",
  "-Command",
  "Set-Location '$root\apps\api'; python -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
)

Write-Host "Starting Web on :5173 ..."
Start-Process powershell -ArgumentList @(
  "-NoExit",
  "-Command",
  "Set-Location '$root\apps\web'; npm run dev -- --host 0.0.0.0"
)

Write-Host "Open http://127.0.0.1:5173"