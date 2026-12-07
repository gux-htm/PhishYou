#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Automated PhishYou Database Setup and Verification
    
.DESCRIPTION
    This script automatically:
    1. Checks/starts Docker Desktop
    2. Starts PostgreSQL database
    3. Runs model verification tests
    4. Reports results
#>

param(
    [switch]$SkipDockerCheck,
    [switch]$CleanupAfter
)

$ErrorActionPreference = "Continue"

function Write-Step {
    param($Message)
    Write-Host "`n═══════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "  $Message" -ForegroundColor Cyan
    Write-Host "═══════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan
}

function Write-Success {
    param($Message)
    Write-Host "✅ $Message" -ForegroundColor Green
}

function Write-Error-Custom {
    param($Message)
    Write-Host "❌ $Message" -ForegroundColor Red
}

function Write-Warning-Custom {
    param($Message)
    Write-Host "⚠️  $Message" -ForegroundColor Yellow
}

function Write-Info {
    param($Message)
    Write-Host "ℹ️  $Message" -ForegroundColor Blue
}

# ============================================================================
# MAIN SCRIPT
# ============================================================================

Write-Step "🚀 PHISHYOU AUTOMATED DATABASE SETUP & VERIFICATION"

# Change to project directory
$projectRoot = $PSScriptRoot
Set-Location $projectRoot
Write-Info "Working directory: $projectRoot"

# ============================================================================
# STEP 1: CHECK DOCKER DESKTOP
# ============================================================================

if (-not $SkipDockerCheck) {
    Write-Step "📦 STEP 1: Checking Docker Desktop"
    
    $dockerRunning = $false
    try {
        $null = docker ps 2>&1
        if ($LASTEXITCODE -eq 0) {
            $dockerRunning = $true
            Write-Success "Docker Desktop is running"
        }
    } catch {
        Write-Warning-Custom "Docker not responding"
    }
    
    if (-not $dockerRunning) {
        Write-Warning-Custom "Docker Desktop is not running"
        Write-Info "Please start Docker Desktop manually and wait 30 seconds"
        Write-Info "Then run this script again"
        Write-Host "`nPress Enter to exit..." -ForegroundColor Yellow
        Read-Host
        exit 1
    }
} else {
    Write-Info "Skipping Docker check (--SkipDockerCheck flag)"
}

# ============================================================================
# STEP 2: CHECK ENVIRONMENT FILE
# ============================================================================

Write-Step "📋 STEP 2: Checking Environment Configuration"

if (Test-Path ".local.env") {
    Write-Success ".local.env file found"
    
    # Show first few lines (without passwords)
    $envContent = Get-Content ".local.env" -TotalCount 2
    Write-Info "Environment configured with:"
    Write-Host "   POSTGRES_PASSWORD: ********" -ForegroundColor Gray
    Write-Host "   AI_ENCRYPTION_KEY: ********" -ForegroundColor Gray
} else {
    Write-Error-Custom ".local.env file not found!"
    Write-Info "Run: python backend/local_setup.py"
    exit 1
}

# ============================================================================
# STEP 3: START POSTGRESQL DATABASE
# ============================================================================

Write-Step "🐘 STEP 3: Starting PostgreSQL Database"

Write-Info "Starting database container..."
$dbStartOutput = docker compose --env-file .local.env up -d db 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Success "Database container started"
} else {
    Write-Error-Custom "Failed to start database"
    Write-Host $dbStartOutput
    exit 1
}

# Wait for database to be ready
Write-Info "Waiting for database to initialize (10 seconds)..."
Start-Sleep -Seconds 10

# Check database status
Write-Info "Checking database status..."
$dbCheck = docker compose ps db 2>&1 | Out-String

if ($dbCheck -match "running") {
    Write-Success "PostgreSQL database is healthy and running"
} else {
    Write-Warning-Custom "Database may not be ready yet"
    Write-Host $dbCheck
}

# Show database info
Write-Host "`n📊 Database Status:" -ForegroundColor Yellow
docker compose ps

# ============================================================================
# STEP 4: RUN MODEL VERIFICATION TESTS
# ============================================================================

Write-Step "🧪 STEP 4: Running Model Verification Tests"

# Activate virtual environment and run tests
Write-Info "Activating virtual environment..."
$venvPath = "backend\.venv\Scripts\Activate.ps1"

if (Test-Path $venvPath) {
    Write-Info "Running test script..."
    Write-Host ""
    
    # Run the test script
    & $venvPath
    Set-Location backend
    
    if ($CleanupAfter) {
        $env:PHISHYOU_AUTO_CLEANUP = "yes"
    } else {
        $env:PHISHYOU_AUTO_CLEANUP = "no"
    }
    
    python test_models_v2.py
    $testExitCode = $LASTEXITCODE
    
    Set-Location ..
    
    if ($testExitCode -eq 0) {
        Write-Step "🎉 SUCCESS: ALL TESTS PASSED!"
        Write-Success "Database models are working correctly"
        Write-Success "Tables created and verified"
        Write-Success "Relationships tested"
        Write-Info "Your PhishYou database is ready for development!"
    } else {
        Write-Step "❌ TESTS FAILED"
        Write-Error-Custom "Some tests did not pass"
        Write-Info "Check the output above for details"
        exit 1
    }
} else {
    Write-Error-Custom "Virtual environment not found at: $venvPath"
    Write-Info "Please create virtual environment first"
    exit 1
}

# ============================================================================
# STEP 5: SUMMARY
# ============================================================================

Write-Step "📊 SETUP COMPLETE - SUMMARY"

Write-Host "✅ Docker Desktop: " -NoNewline -ForegroundColor Green
Write-Host "Running" -ForegroundColor White

Write-Host "✅ PostgreSQL Database: " -NoNewline -ForegroundColor Green
Write-Host "Running on localhost:5432" -ForegroundColor White

Write-Host "✅ Database Models: " -NoNewline -ForegroundColor Green
Write-Host "10 models created and verified" -ForegroundColor White

Write-Host "✅ Test Data: " -NoNewline -ForegroundColor Green
if ($CleanupAfter) {
    Write-Host "Cleaned up" -ForegroundColor White
} else {
    Write-Host "Available for inspection" -ForegroundColor White
}

Write-Host "`n📖 Next Steps:" -ForegroundColor Yellow
Write-Host "   1. Check database: docker compose exec db psql -U phishyou -d phishyou" -ForegroundColor Gray
Write-Host "   2. List tables: \dt" -ForegroundColor Gray
Write-Host "   3. Start building authentication system (Day 2)" -ForegroundColor Gray

Write-Host "`n🎊 Your PhishYou database is ready for development!" -ForegroundColor Green
Write-Host ""
