# Fix Jupyter Configuration - Port 8890
Write-Host "=== Fixing Jupyter Configuration ===" -ForegroundColor Cyan

# Stop existing Jupyter processes
Write-Host "1. Stopping existing Jupyter processes..." -ForegroundColor Yellow
Get-Process -Name "jupyter" -ErrorAction SilentlyContinue | Stop-Process -Force

# Check port 8890
Write-Host "2. Checking port 8890..." -ForegroundColor Yellow
$port8890 = netstat -an | findstr ":8890"
if ($port8890) {
    Write-Host "Port 8890 is in use" -ForegroundColor Red
    Write-Host $port8890
} else {
    Write-Host "Port 8890 is available" -ForegroundColor Green
}

# Start Jupyter on port 8890
Write-Host "3. Starting Jupyter Lab on port 8890..." -ForegroundColor Cyan
Set-Location "D:\lh"

# Activate environment if exists
if (Test-Path ".\quant-env\Scripts\Activate.ps1") {
    .\quant-env\Scripts\Activate.ps1
}

Write-Host "Access URLs:" -ForegroundColor Green
Write-Host "Local: http://localhost:8890/lab" -ForegroundColor White
Write-Host "Network: http://192.168.192.1:8890/lab" -ForegroundColor White
Write-Host "Press Ctrl+C to stop" -ForegroundColor Gray

# Start Jupyter
jupyter lab --port=8890 --ip=0.0.0.0 --no-browser --allow-root