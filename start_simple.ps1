# start_simple.ps1 - Simple Python environment startup script

param(
    [switch]$ForceReinstall = $false
)

# Set error handling
$ErrorActionPreference = "Stop"

# Set console encoding to UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# Change to project directory
Set-Location "D:\lh" -ErrorAction Stop

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Quant Trading Environment Startup" -ForegroundColor Yellow
Write-Host "Working Directory: $(Get-Location)" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

try {
    # Check if environment exists or force reinstall
    if ($ForceReinstall -or !(Test-Path "quant-env")) {
        Write-Host "Setting up/Reinstalling environment..." -ForegroundColor Yellow
        
        if ($ForceReinstall -and (Test-Path "quant-env")) {
            Write-Host "Removing old environment..." -ForegroundColor Yellow
            Remove-Item -Path "quant-env" -Recurse -Force
        }
        
        # Check if setup script exists
        if (Test-Path "setup_env.ps1") {
            Write-Host "Running environment setup..." -ForegroundColor Green
            .\setup_env.ps1
        } else {
            Write-Error "setup_env.ps1 not found!"
            exit 1
        }
        
        # Verify installation
        if (!(Test-Path "quant-env")) {
            Write-Error "Environment setup failed!"
            exit 1
        }
        
        Write-Host "Environment setup completed" -ForegroundColor Green
    }
    
    # Activate environment
    $activatePath = ".\quant-env\Scripts\Activate.ps1"
    if (Test-Path $activatePath) {
        Write-Host "Activating Python virtual environment..." -ForegroundColor Yellow
        & $activatePath
        
        # Check Python availability
        Write-Host "Checking Python environment..." -ForegroundColor Yellow
        python --version
        
        # Run environment test
        if (Test-Path "test_environment.py") {
            Write-Host "Running environment test..." -ForegroundColor Yellow
            python test_environment.py
            if ($LASTEXITCODE -ne 0) {
                Write-Warning "Environment test failed!"
            }
        }
    } else {
        Write-Error "Virtual environment activation script not found!"
        exit 1
    }
    
    Write-Host "Starting Jupyter Lab..." -ForegroundColor Cyan
    Write-Host "Press Ctrl+C to stop server" -ForegroundColor Gray
    
    # Start Jupyter Lab
    jupyter lab
    
} catch {
    Write-Host "Error occurred: $_" -ForegroundColor Red
    Write-Host "Script execution failed" -ForegroundColor Red
    exit 1
}