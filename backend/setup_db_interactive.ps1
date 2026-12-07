# PhishYou Database Setup - Interactive Script
# This script will guide you through setting up the database

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║          PhishYou Database Setup Wizard                   ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check PostgreSQL is running
Write-Host "Step 1: Checking PostgreSQL..." -ForegroundColor Yellow
$pgService = Get-Service -Name "postgresql*" -ErrorAction SilentlyContinue
if ($pgService -and $pgService.Status -eq 'Running') {
    Write-Host "✅ PostgreSQL is running" -ForegroundColor Green
} else {
    Write-Host "❌ PostgreSQL is not running!" -ForegroundColor Red
    Write-Host "Please start PostgreSQL and run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "Step 2: PostgreSQL Password" -ForegroundColor Yellow
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Please enter your PostgreSQL 'postgres' user password:" -ForegroundColor Cyan
Write-Host "(If you don't know it, check pgAdmin 4 or reset it there)" -ForegroundColor Gray
Write-Host ""

$password = Read-Host "Password" -AsSecureString
$passwordPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto(
    [Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
)

if ([string]::IsNullOrWhiteSpace($passwordPlain)) {
    Write-Host ""
    Write-Host "❌ Password cannot be empty!" -ForegroundColor Red
    Write-Host "Please run the script again with a valid password." -ForegroundColor Yellow
    exit 1
}

# Test the password
Write-Host ""
Write-Host "Step 3: Testing connection..." -ForegroundColor Yellow
$env:PGPASSWORD = $passwordPlain
$env:PATH += ";C:\Program Files\PostgreSQL\18\bin"

$testResult = & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d postgres -c "SELECT 1;" 2>&1

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Password is correct!" -ForegroundColor Green
} else {
    Write-Host "❌ Password is incorrect!" -ForegroundColor Red
    Write-Host "Error: $testResult" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please check your password in pgAdmin 4 and try again." -ForegroundColor Yellow
    exit 1
}

# Update .env file
Write-Host ""
Write-Host "Step 4: Updating configuration..." -ForegroundColor Yellow

$envFile = "d:\Alpha\PhishYou\backend\.env"
$envContent = Get-Content $envFile -Raw

# Update DATABASE_URL
$envContent = $envContent -replace 'DATABASE_URL=postgresql\+psycopg://postgres:[^@]*@', "DATABASE_URL=postgresql+psycopg://postgres:$passwordPlain@"
$envContent = $envContent -replace 'DB_PASSWORD=.*', "DB_PASSWORD=$passwordPlain"

$envContent | Out-File -FilePath $envFile -Encoding UTF8 -NoNewline
Write-Host "✅ Configuration updated" -ForegroundColor Green

# Create database
Write-Host ""
Write-Host "Step 5: Creating database..." -ForegroundColor Yellow

$createDb = & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d postgres -c "CREATE DATABASE phishyou;" 2>&1

if ($createDb -like "*already exists*") {
    Write-Host "✅ Database 'phishyou' already exists" -ForegroundColor Green
} elseif ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Database 'phishyou' created successfully" -ForegroundColor Green
} else {
    Write-Host "⚠️  Could not create database: $createDb" -ForegroundColor Yellow
    Write-Host "Continuing anyway (might already exist)..." -ForegroundColor Gray
}

# Run migrations
Write-Host ""
Write-Host "Step 6: Running database migrations..." -ForegroundColor Yellow
Write-Host "This will create all tables..." -ForegroundColor Gray
Write-Host ""

cd d:\Alpha\PhishYou\backend
.\.venv\Scripts\Activate.ps1
$env:DATABASE_URL = "postgresql+psycopg://postgres:$passwordPlain@localhost:5432/phishyou"

python -m alembic upgrade head

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Migrations completed successfully!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "❌ Migration failed!" -ForegroundColor Red
    Write-Host "Check the error above for details." -ForegroundColor Yellow
    exit 1
}

# Verify tables created
Write-Host ""
Write-Host "Step 7: Verifying tables..." -ForegroundColor Yellow

$tables = & "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -d phishyou -c "\dt" 2>&1

if ($tables -like "*organizations*") {
    Write-Host "✅ Tables created successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Tables created:" -ForegroundColor Cyan
    $tableCount = ($tables | Select-String "public \|" | Measure-Object).Count
    Write-Host "  → $tableCount tables in database" -ForegroundColor Green
} else {
    Write-Host "⚠️  Could not verify tables" -ForegroundColor Yellow
}

# Success!
Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║                   SETUP COMPLETE! ✅                       ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "🎉 PhishYou database is ready!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Start the backend:" -ForegroundColor White
Write-Host "     cd d:\Alpha\PhishYou\backend" -ForegroundColor Gray
Write-Host "     .\.venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "     uvicorn main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "  2. Open API docs:" -ForegroundColor White
Write-Host "     http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "  3. Test landing page:" -ForegroundColor White
Write-Host "     http://localhost:8000/land?sid=test&mid=test" -ForegroundColor Gray
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "🚀 You're ready to launch phishing campaigns!" -ForegroundColor Green
Write-Host ""
