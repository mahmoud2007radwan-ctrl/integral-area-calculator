# Builds dist\IntegralAreaCalculator.exe from a clean virtual environment.
# Usage (PowerShell, in the project folder):   .\build.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Cyan
    python -m venv .venv
}
$python = ".venv\Scripts\python.exe"

Write-Host "Installing dependencies..." -ForegroundColor Cyan
& $python -m pip install --upgrade pip
& $python -m pip install -r requirements.txt

Write-Host "Running the mathematics tests..." -ForegroundColor Cyan
& $python -m unittest discover -s tests
if ($LASTEXITCODE -ne 0) { throw "Tests failed - build aborted." }

Write-Host "Generating the application icon..." -ForegroundColor Cyan
& $python tools\make_icon.py

Write-Host "Building the standalone EXE (this takes a few minutes)..." -ForegroundColor Cyan
& $python -m PyInstaller --clean --noconfirm IntegralAreaCalculator.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

$exe = Resolve-Path "dist\IntegralAreaCalculator.exe"
Write-Host "Done: $exe" -ForegroundColor Green
