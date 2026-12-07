#!/usr/bin/env pwsh
# PhishYou Automated Setup and Test

Write-Host "`n================================================================" -ForegroundColor Cyan
Write-Host " PHISHYOU AUTOMATED DATABASE SETUP & VERIFICATION" -ForegroundColor Cyan
Write-Host "================================================================`n" -ForegroundColor Cyan

# Change to project root
Set-Location $PSScriptRoot

# Step 1: Check Docker
Write-Host "Step 1: Checking Docker..." -ForegroundColor Yellow
try {
    docker ps | Out-Null
    Write-Host "[OK] Docker is running`n" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Docker is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and wait 30 seconds, then run this script again`n" -ForegroundColor Yellow
    exit 1
}

# Step 2: Check environment
Write-Host "Step 2: Checking environment file..." -ForegroundColor Yellow
if (Test-Path ".local.env") {
    Write-Host "[OK] .local.env found`n" -ForegroundColor Green
} else {
    Write-Host "[ERROR] .local.env not found`n" -ForegroundColor Red
    exit 1
}

# Step 3: Start database
Write-Host "Step 3: Starting PostgreSQL database..." -ForegroundColor Yellow
docker compose --env-file .local.env up -d db 2>&1 | Out-Null

if ($LASTEXITCODE -eq 0) {
    Write-Host "[OK] Database container started" -ForegroundColor Green
    Write-Host "Waiting 10 seconds for database to initialize...`n" -ForegroundColor Gray
    Start-Sleep -Seconds 10
} else {
    Write-Host "[ERROR] Failed to start database`n" -ForegroundColor Red
    exit 1
}

# Step 4: Show status
Write-Host "Step 4: Database status:" -ForegroundColor Yellow
docker compose ps
Write-Host ""

# Step 5: Run tests
Write-Host "Step 5: Running model verification tests..." -ForegroundColor Yellow
Write-Host "================================================================`n" -ForegroundColor Cyan

Set-Location backend
& .\.venv\Scripts\Activate.ps1
$env:PHISHYOU_AUTO_CLEANUP = "no"
python test_models_v2.py

Set-Location ..

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n================================================================" -ForegroundColor Cyan
    Write-Host " SUCCESS: ALL TESTS PASSED!" -ForegroundColor Green
    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "`nYour PhishYou database is ready for development!`n" -ForegroundColor Green
} else {
    Write-Host "`n================================================================" -ForegroundColor Red
    Write-Host " TESTS FAILED - Check output above" -ForegroundColor Red
    Write-Host "================================================================`n" -ForegroundColor Red
    exit 1
}
