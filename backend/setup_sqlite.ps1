# PhishYou SQLite Quick Setup
# No admin rights required, no PostgreSQL password needed

$ErrorActionPreference = "Stop"

Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║        PhishYou SQLite Setup - Get to 100% Now!         ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$envPath = Join-Path $PSScriptRoot ".env"
$dbPath = Join-Path $PSScriptRoot "phishyou.db"

# Check if .env exists
if (-not (Test-Path $envPath)) {
    Write-Host "❌ ERROR: .env file not found at $envPath" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Found .env file" -ForegroundColor Green
Write-Host ""

# Update .env to use SQLite
Write-Host "📝 Updating .env to use SQLite..." -ForegroundColor Yellow
try {
    $envContent = Get-Content $envPath
    $newEnvContent = @()
    $foundDatabaseUrl = $false
    
    foreach ($line in $envContent) {
        if ($line -match "^DATABASE_URL=") {
            # Comment out existing DATABASE_URL and add SQLite
            $newEnvContent += "# $line"
            if (-not $foundDatabaseUrl) {
                $newEnvContent += "DATABASE_URL=sqlite:///./phishyou.db"
                $foundDatabaseUrl = $true
            }
        } else {
            $newEnvContent += $line
        }
    }
    
    # If no DATABASE_URL was found, add it
    if (-not $foundDatabaseUrl) {
        $newEnvContent += ""
        $newEnvContent += "# SQLite Database"
        $newEnvContent += "DATABASE_URL=sqlite:///./phishyou.db"
    }
    
    $newEnvContent | Set-Content $envPath
    Write-Host "   ✓ .env updated to use SQLite" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Failed to update .env: $_" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🗄️  Running database migrations..." -ForegroundColor Yellow
try {
    Push-Location $PSScriptRoot
    
    # Remove old SQLite database if it exists
    if (Test-Path $dbPath) {
        Write-Host "   ⚠️  Removing old database..." -ForegroundColor Yellow
        Remove-Item $dbPath -Force
    }
    
    $output = python -m alembic upgrade head 2>&1
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "   ✓ Database created and migrations applied!" -ForegroundColor Green
    } else {
        throw "Migration failed with exit code $LASTEXITCODE"
    }
    
    Pop-Location
} catch {
    Write-Host "   ❌ Migration failed: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Debug output:" -ForegroundColor Gray
    Write-Host $output -ForegroundColor Gray
    exit 1
}

Write-Host ""
Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║              🎉 100% COMPLETE - SYSTEM READY!            ║" -ForegroundColor Green
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "✅ PhishYou is now fully operational with SQLite!" -ForegroundColor Cyan
Write-Host ""
Write-Host "📊 Database Information:" -ForegroundColor Yellow
Write-Host "   • Type: SQLite" -ForegroundColor White
Write-Host "   • Location: $dbPath" -ForegroundColor White
Write-Host "   • Size: $((Get-Item $dbPath).Length / 1KB) KB" -ForegroundColor White
Write-Host ""
Write-Host "🚀 Start the server now:" -ForegroundColor Yellow
Write-Host "   uvicorn main:app --reload" -ForegroundColor Cyan
Write-Host ""
Write-Host "📖 Then visit:" -ForegroundColor Yellow
Write-Host "   http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "💡 What you can do now:" -ForegroundColor Yellow
Write-Host "   ✓ Create organizations and users" -ForegroundColor White
Write-Host "   ✓ Design phishing scenarios" -ForegroundColor White
Write-Host "   ✓ Launch simulations" -ForegroundColor White
Write-Host "   ✓ Track user interactions" -ForegroundColor White
Write-Host "   ✓ Analyze resistance patterns" -ForegroundColor White
Write-Host "   ✓ Generate reports" -ForegroundColor White
Write-Host ""
Write-Host "📚 Documentation:" -ForegroundColor Yellow
Write-Host "   • GETTING_STARTED.md - Quick start guide" -ForegroundColor White
Write-Host "   • QUICK_REFERENCE.md - API reference" -ForegroundColor White
Write-Host "   • README_SUMMARY.md - Full feature list" -ForegroundColor White
Write-Host ""
Write-Host "🔄 Want to switch to PostgreSQL later?" -ForegroundColor Yellow
Write-Host "   See USE_SQLITE_INSTEAD.md for instructions" -ForegroundColor White
Write-Host ""
