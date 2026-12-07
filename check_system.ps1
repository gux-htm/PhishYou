#Requires -Version 5.1

<#
.SYNOPSIS
    Comprehensive PhishYou System Health Check
.DESCRIPTION
    Checks all components of the PhishYou system for FYP/Enterprise readiness
#>

$ErrorActionPreference = "Continue"

Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "    PhishYou - Comprehensive System Health Check" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host ""

$score = 0
$totalChecks = 0
$criticalIssues = @()
$warnings = @()
$recommendations = @()

# Helper function
function Test-Component {
    param(
        [string]$Name,
        [scriptblock]$Test,
        [string]$SuccessMessage,
        [string]$FailureMessage,
        [string]$Recommendation,
        [bool]$IsCritical = $false
    )
    
    $script:totalChecks++
    Write-Host "[$script:totalChecks] Testing: $Name..." -ForegroundColor Yellow
    
    try {
        $result = & $Test
        if ($result) {
            Write-Host "    ✅ PASS: $SuccessMessage" -ForegroundColor Green
            $script:score++
            return $true
        } else {
            Write-Host "    ❌ FAIL: $FailureMessage" -ForegroundColor Red
            if ($IsCritical) {
                $script:criticalIssues += "$Name - $FailureMessage"
            } else {
                $script:warnings += "$Name - $FailureMessage"
            }
            if ($Recommendation) {
                $script:recommendations += "$Name : $Recommendation"
            }
            return $false
        }
    } catch {
        Write-Host "    ❌ ERROR: $_" -ForegroundColor Red
        if ($IsCritical) {
            $script:criticalIssues += "$Name - Error: $_"
        } else {
            $script:warnings += "$Name - Error: $_"
        }
        return $false
    }
}

Write-Host ""
Write-Host "🔍 BACKEND COMPONENTS" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 1. Backend Structure
Test-Component `
    -Name "Backend Directory Structure" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\main.py" } `
    -SuccessMessage "Backend structure exists" `
    -FailureMessage "Backend directory or main.py not found" `
    -IsCritical $true

# 2. Services
Test-Component `
    -Name "Email Service" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\services\email_service.py" } `
    -SuccessMessage "Email service implemented" `
    -FailureMessage "Email service not found"

Test-Component `
    -Name "Timing Analysis Service" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\services\timing_analysis.py" } `
    -SuccessMessage "Timing analysis implemented" `
    -FailureMessage "Timing analysis not found"

Test-Component `
    -Name "Resistance Detection Service" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\services\resistance_detection.py" } `
    -SuccessMessage "Resistance detection implemented" `
    -FailureMessage "Resistance detection not found"

# 3. API Routers
$routerCount = (Get-ChildItem "d:\Alpha\PhishYou\backend\routers" -Filter "*.py" -ErrorAction SilentlyContinue).Count
Test-Component `
    -Name "API Routers ($routerCount files)" `
    -Test { $routerCount -ge 10 } `
    -SuccessMessage "$routerCount API router files found" `
    -FailureMessage "Only $routerCount routers found (expected 10+)"

# 4. Database
Test-Component `
    -Name "Database File" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\phishyou.db" } `
    -SuccessMessage "SQLite database exists" `
    -FailureMessage "Database file not found" `
    -Recommendation "Run: python -m alembic upgrade head"

# 5. Configuration
Test-Component `
    -Name "Environment Configuration" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\.env" } `
    -SuccessMessage ".env configuration file exists" `
    -FailureMessage ".env file not found" `
    -IsCritical $true

# 6. Email Configuration
if (Test-Path "d:\Alpha\PhishYou\backend\.env") {
    $envContent = Get-Content "d:\Alpha\PhishYou\backend\.env" -Raw
    Test-Component `
        -Name "Email SMTP Configuration" `
        -Test { $envContent -match "SMTP_USER=" -and $envContent -match "SMTP_PASS=" } `
        -SuccessMessage "SMTP credentials configured" `
        -FailureMessage "SMTP credentials not configured"
}

# 7. Landing Pages
$templateCount = (Get-ChildItem "d:\Alpha\PhishYou\backend\templates" -Filter "*.html" -ErrorAction SilentlyContinue).Count
Test-Component `
    -Name "Landing Page Templates ($templateCount files)" `
    -Test { $templateCount -ge 3 } `
    -SuccessMessage "$templateCount landing page templates found" `
    -FailureMessage "Only $templateCount templates (expected 3+)"

Write-Host ""
Write-Host "📱 FRONTEND COMPONENTS" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 8. Frontend Directory
$frontendExists = Test-Path "d:\Alpha\PhishYou\frontend"
Test-Component `
    -Name "Frontend Directory" `
    -Test { $frontendExists } `
    -SuccessMessage "Frontend directory exists" `
    -FailureMessage "Frontend not implemented" `
    -Recommendation "Create React/Vue frontend for FYP demo" `
    -IsCritical $true

if ($frontendExists) {
    Test-Component `
        -Name "Frontend Package.json" `
        -Test { Test-Path "d:\Alpha\PhishYou\frontend\package.json" } `
        -SuccessMessage "Frontend project configured" `
        -FailureMessage "package.json not found"
        
    Test-Component `
        -Name "Frontend Source" `
        -Test { Test-Path "d:\Alpha\PhishYou\frontend\src" } `
        -SuccessMessage "Frontend source code exists" `
        -FailureMessage "Frontend src directory not found"
}

Write-Host ""
Write-Host "🧪 TESTING INFRASTRUCTURE" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 9. Test Directory
$testExists = Test-Path "d:\Alpha\PhishYou\backend\tests"
Test-Component `
    -Name "Test Directory" `
    -Test { $testExists } `
    -SuccessMessage "Test directory exists" `
    -FailureMessage "Test directory not found" `
    -Recommendation "Create comprehensive test suite" `
    -IsCritical $true

if ($testExists) {
    $testCount = (Get-ChildItem "d:\Alpha\PhishYou\backend\tests" -Filter "test_*.py" -ErrorAction SilentlyContinue).Count
    Test-Component `
        -Name "Test Files ($testCount found)" `
        -Test { $testCount -ge 5 } `
        -SuccessMessage "$testCount test files found" `
        -FailureMessage "Only $testCount test files (need 5+ for 70% coverage)" `
        -Recommendation "Write tests for all major components" `
        -IsCritical $true
}

Write-Host ""
Write-Host "📚 DOCUMENTATION" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 10. Technical Documentation
$docFiles = @(
    "SYSTEM_ARCHITECTURE.md",
    "DATABASE_SCHEMA.md",
    "API_DESIGN.md",
    "SECURITY_ARCHITECTURE.md",
    "EMAIL_CONFIGURATION_GUIDE.md"
)

$docCount = 0
foreach ($doc in $docFiles) {
    if (Test-Path "d:\Alpha\PhishYou\$doc") { $docCount++ }
}

Test-Component `
    -Name "Technical Documentation ($docCount/5 files)" `
    -Test { $docCount -ge 5 } `
    -SuccessMessage "All key technical docs exist" `
    -FailureMessage "Missing technical documentation"

# 11. FYP Documentation
Test-Component `
    -Name "User Manual" `
    -Test { Test-Path "d:\Alpha\PhishYou\USER_MANUAL.md" } `
    -SuccessMessage "User manual exists" `
    -FailureMessage "User manual not created" `
    -Recommendation "Create user manual for FYP submission"

Test-Component `
    -Name "FYP Report" `
    -Test { Test-Path "d:\Alpha\PhishYou\FYP_REPORT.md" } `
    -SuccessMessage "FYP report exists" `
    -FailureMessage "FYP report not created" `
    -Recommendation "Create academic FYP report" `
    -IsCritical $true

Write-Host ""
Write-Host "🚀 DEPLOYMENT" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 12. Docker
Test-Component `
    -Name "Docker Configuration" `
    -Test { Test-Path "d:\Alpha\PhishYou\Dockerfile" } `
    -SuccessMessage "Dockerfile exists" `
    -FailureMessage "Docker not configured" `
    -Recommendation "Create Dockerfile for deployment"

Test-Component `
    -Name "Docker Compose" `
    -Test { Test-Path "d:\Alpha\PhishYou\docker-compose.yml" } `
    -SuccessMessage "Docker Compose configured" `
    -FailureMessage "docker-compose.yml not found" `
    -Recommendation "Create docker-compose.yml for easy deployment"

# 13. Requirements
Test-Component `
    -Name "Python Requirements" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\requirements.txt" } `
    -SuccessMessage "requirements.txt exists" `
    -FailureMessage "requirements.txt not found"

Write-Host ""
Write-Host "🎯 DEMO & DATA" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Gray
Write-Host ""

# 14. Demo Data
Test-Component `
    -Name "Demo Data Script" `
    -Test { Test-Path "d:\Alpha\PhishYou\backend\seed_demo_data.py" } `
    -SuccessMessage "Demo data script exists" `
    -FailureMessage "Demo data script not created" `
    -Recommendation "Create seed_demo_data.py for realistic demo" `
    -IsCritical $true

# 15. Sample Campaigns
Test-Component `
    -Name "Sample Email Templates" `
    -Test { $templateCount -ge 5 } `
    -SuccessMessage "Multiple email templates available" `
    -FailureMessage "Only $templateCount templates (recommend 5+ for variety)" `
    -Recommendation "Add more phishing email templates"

Write-Host ""
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "    SYSTEM HEALTH SUMMARY" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host ""

$percentage = [math]::Round(($score / $totalChecks) * 100, 1)
$color = if ($percentage -ge 80) { "Green" } elseif ($percentage -ge 60) { "Yellow" } else { "Red" }

Write-Host "Overall Score: $score / $totalChecks ($percentage%)" -ForegroundColor $color
Write-Host ""

# Status determination
if ($percentage -ge 90) {
    Write-Host "🎉 STATUS: EXCELLENT - Ready for Enterprise!" -ForegroundColor Green
} elseif ($percentage -ge 75) {
    Write-Host "✅ STATUS: GOOD - Ready for FYP with minor improvements" -ForegroundColor Green
} elseif ($percentage -ge 60) {
    Write-Host "⚠️  STATUS: FAIR - Needs work for FYP submission" -ForegroundColor Yellow
} else {
    Write-Host "🚨 STATUS: NEEDS IMPROVEMENT - Critical gaps exist" -ForegroundColor Red
}

Write-Host ""

# Critical Issues
if ($criticalIssues.Count -gt 0) {
    Write-Host "🔴 CRITICAL ISSUES ($($criticalIssues.Count)):" -ForegroundColor Red
    foreach ($issue in $criticalIssues) {
        Write-Host "   - $issue" -ForegroundColor Red
    }
    Write-Host ""
}

# Warnings
if ($warnings.Count -gt 0) {
    Write-Host "⚠️  WARNINGS ($($warnings.Count)):" -ForegroundColor Yellow
    foreach ($warning in $warnings) {
        Write-Host "   - $warning" -ForegroundColor Yellow
    }
    Write-Host ""
}

# Recommendations
if ($recommendations.Count -gt 0) {
    Write-Host "💡 RECOMMENDATIONS:" -ForegroundColor Cyan
    $recommendations | Select-Object -Unique | ForEach-Object {
        Write-Host "   - $_" -ForegroundColor Cyan
    }
    Write-Host ""
}

# Readiness Assessment
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "    READINESS ASSESSMENT" -ForegroundColor Cyan
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host ""

$fypReady = $percentage -ge 75 -and $criticalIssues.Count -eq 0
$enterpriseReady = $percentage -ge 85 -and $criticalIssues.Count -eq 0

Write-Host "FYP Ready:        " -NoNewline
if ($fypReady) {
    Write-Host "✅ YES" -ForegroundColor Green
} else {
    Write-Host "❌ NO (Need: Frontend + Tests + FYP Docs)" -ForegroundColor Red
}

Write-Host "Enterprise Ready: " -NoNewline
if ($enterpriseReady) {
    Write-Host "✅ YES" -ForegroundColor Green
} else {
    Write-Host "❌ NO (Need: All above + Docker + Monitoring)" -ForegroundColor Red
}

Write-Host ""
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host "For detailed recommendations, see: COMPREHENSIVE_SYSTEM_AUDIT.md"
Write-Host "=================================================================" -ForegroundColor Cyan
Write-Host ""
