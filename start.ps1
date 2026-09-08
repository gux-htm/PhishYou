# PhishYou Start Script - Runs both backend and frontend

Write-Host "Starting PhishYou..." -ForegroundColor Cyan
Write-Host ""

# Start Backend
Write-Host "Starting backend server..." -ForegroundColor Yellow
$backend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; npm run dev" -PassThru
Write-Host "  Backend starting on http://localhost:3000" -ForegroundColor Green

# Wait a moment
Start-Sleep -Seconds 2

# Start Frontend  
Write-Host ""
Write-Host "Starting frontend server..." -ForegroundColor Yellow
$frontend = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; npm run dev" -PassThru
Write-Host "  Frontend starting on http://localhost:5173" -ForegroundColor Green

Write-Host ""
Write-Host "Both servers are starting!" -ForegroundColor Green
Write-Host ""
Write-Host "Access the app:" -ForegroundColor Cyan
Write-Host "   Frontend: http://localhost:5173"
Write-Host "   Backend:  http://localhost:3000"
Write-Host ""
Write-Host "To stop: Close both PowerShell windows" -ForegroundColor Yellow
Write-Host ""
