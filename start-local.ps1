# HIKROBOT local start (Windows)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location -LiteralPath $Root

# Local development settings. Production secrets and host allowlists belong in deployment config.
if (-not $env:DJANGO_DEBUG) { $env:DJANGO_DEBUG = '1' }
if (-not $env:DJANGO_SECRET_KEY) { $env:DJANGO_SECRET_KEY = 'local-debug-only-not-for-production' }
if (-not $env:DJANGO_ALLOWED_HOSTS) { $env:DJANGO_ALLOWED_HOSTS = 'localhost,127.0.0.1' }

$VenvPython = Join-Path $Root '.venv\Scripts\python.exe'
$Daphne = Join-Path $Root '.venv\Scripts\daphne.exe'

if (-not (Test-Path -LiteralPath $VenvPython)) {
  Write-Host 'Missing .venv. Run:'
  Write-Host '  py -3.12 -m venv .venv'
  Write-Host '  .\.venv\Scripts\pip install -r requirements-win.txt'
  exit 1
}

if (-not (Test-Path -LiteralPath $Daphne)) {
  Write-Host 'Missing daphne.exe. Run: .\.venv\Scripts\pip install -r requirements-win.txt'
  exit 1
}

# Free port 8008 if occupied
try {
  $pids = @(Get-NetTCPConnection -LocalPort 8008 -State Listen -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique)
  foreach ($procId in $pids) {
    if ($procId) {
      Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
    }
  }
} catch {}

Write-Host 'Starting HIKROBOT WMS ...'
Write-Host 'URL: http://127.0.0.1:8008/'

$logOut = Join-Path $Root 'daphne.out.log'
$logErr = Join-Path $Root 'daphne.err.log'
Start-Process -FilePath $Daphne `
  -ArgumentList @('-b','0.0.0.0','-p','8008','greaterwms.asgi:application') `
  -WorkingDirectory $Root `
  -RedirectStandardOutput $logOut `
  -RedirectStandardError $logErr `
  -WindowStyle Hidden

$ok = $false
for ($i = 0; $i -lt 15; $i++) {
  Start-Sleep -Milliseconds 500
  $listen = Get-NetTCPConnection -LocalPort 8008 -State Listen -ErrorAction SilentlyContinue
  if ($listen) { $ok = $true; break }
}

if (-not $ok) {
  Write-Host 'Start failed. Last errors:'
  if (Test-Path -LiteralPath $logErr) { Get-Content -LiteralPath $logErr -Tail 30 }
  exit 1
}

Start-Process 'http://127.0.0.1:8008/'
Write-Host 'Server is running. Browser opened.'
Write-Host 'Stop: Get-NetTCPConnection -LocalPort 8008 -State Listen | % { Stop-Process -Id $_.OwningProcess -Force }'
exit 0
