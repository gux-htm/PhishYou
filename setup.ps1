# PhishYou Complete Setup Script
Write-Host "PhishYou Setup Starting..." -ForegroundColor Cyan
Write-Host ""

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "  Node.js $nodeVersion found" -ForegroundColor Green
} catch {
    Write-Host "  Node.js not found. Please install Node.js first." -ForegroundColor Red
    exit 1
}

# Install Backend Dependencies
Write-Host ""
Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
Set-Location backend
npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Backend installation failed" -ForegroundColor Red
    exit 1
}
Write-Host "  Backend dependencies installed" -ForegroundColor Green

# Initialize Database
Write-Host ""
Write-Host "Initializing database..." -ForegroundColor Yellow
npm run init-db
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Database initialization failed" -ForegroundColor Red
    exit 1
}
Write-Host "  Database initialized" -ForegroundColor Green

# Check .env file
Write-Host ""
Write-Host "Checking configuration..." -ForegroundColor Yellow
if (!(Test-Path ".env")) {
    Write-Host "  Creating .env from example..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "  Please edit backend/.env and add your API keys" -ForegroundColor Yellow
} else {
    Write-Host "  .env file exists" -ForegroundColor Green
}

Set-Location ..

# Install Frontend Dependencies
Write-Host ""
Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Frontend installation failed" -ForegroundColor Red
    exit 1
}
Write-Host "  Frontend dependencies installed" -ForegroundColor Green

Set-Location ..

# Summary
Write-Host ""
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "  1. Edit backend/.env and add your Gemini API key"
Write-Host "  2. Run: .\start.ps1 to start both servers"
Write-Host ""
Write-Host "Documentation:" -ForegroundColor Cyan
Write-Host "  - SETUP_GUIDE.md - Complete setup guide"
Write-Host "  - QUICKSTART.md - Quick start guide"
Write-Host "  - AI_CAMPAIGN_GUIDE.md - Feature documentation"
Write-Host ""
Write-Host "Ready to build campaigns!" -ForegroundColor Green
