# Local run helper (Windows / PowerShell):  .\run.ps1
# Creates the venv + installs deps on first run, then starts the bot.
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $here

if (-not (Test-Path ".\.venv")) {
    Write-Host "Creating virtualenv..." -ForegroundColor Cyan
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --upgrade pip
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
}

if (-not (Test-Path ".\.env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example — fill in your keys, then re-run." -ForegroundColor Yellow
    exit 0
}

Write-Host "Starting bot on http://localhost:8000 ..." -ForegroundColor Green
.\.venv\Scripts\python.exe main.py
