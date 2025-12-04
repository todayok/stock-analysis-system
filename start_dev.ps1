# start_dev.ps1 - 量化开发环境启动脚本

param(
    [switch]$ForceReinstall = $false  # 强制重新安装环境的参数
)

# 设置错误处理
$ErrorActionPreference = "Stop"

# 设置控制台编码为UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# 切换到项目目录
Set-Location "D:\lh" -ErrorAction Stop

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "量化开发环境启动脚本" -ForegroundColor Yellow
Write-Host "工作目录: $(Get-Location)" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

try {
    # 如果指定强制重新安装或环境不存在
    if ($ForceReinstall -or !(Test-Path "quant-env")) {
        Write-Host "准备安装/重新安装量化环境..." -ForegroundColor Yellow
        
        if ($ForceReinstall -and (Test-Path "quant-env")) {
            Write-Host "正在移除旧环境..." -ForegroundColor Yellow
            Remove-Item -Path "quant-env" -Recurse -Force
        }
        
        # 检查安装脚本是否存在
        if (Test-Path "setup_env.ps1") {
            Write-Host "执行环境安装脚本..." -ForegroundColor Green
            .\setup_env.ps1
        } else {
            Write-Error "找不到 setup_env.ps1 安装脚本！"
            exit 1
        }
        
        # 验证安装是否成功
        if (!(Test-Path "quant-env")) {
            Write-Error "环境安装失败，quant-env 目录未创建！"
            exit 1
        }
        
        Write-Host "✓ 环境安装完成" -ForegroundColor Green
    }
    
    # 激活环境
    $activatePath = ".\quant-env\Scripts\Activate.ps1"
    if (Test-Path $activatePath) {
        Write-Host "激活Python虚拟环境..." -ForegroundColor Yellow
        & $activatePath
        
        # 检查Python是否可用
        Write-Host "检查Python环境..." -ForegroundColor Yellow
        python --version
        
        # 运行环境测试
        if (Test-Path "test_environment.py") {
            Write-Host "运行环境测试..." -ForegroundColor Yellow
            python test_environment.py
            if ($LASTEXITCODE -ne 0) {
                Write-Warning "环境测试未通过！"
            }
        }
    } else {
        Write-Error "找不到虚拟环境激活脚本！"
        exit 1
    }
    
    Write-Host "`n启动Jupyter Lab..." -ForegroundColor Cyan
    Write-Host "按 Ctrl+C 停止服务器" -ForegroundColor Gray
    
    # 启动Jupyter Lab
    jupyter lab
    
} catch {
    Write-Host "`n错误发生: $_" -ForegroundColor Red
    Write-Host "脚本执行失败" -ForegroundColor Red
    exit 1
}