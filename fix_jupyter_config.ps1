# 修复Jupyter配置 - 统一使用8890端口
param(
    [string]$TargetIP = "192.168.192.1"
)

Write-Host "=== 修复Jupyter配置脚本 ===" -ForegroundColor Cyan

# 1. 检查当前Jupyter配置
Write-Host "1. 检查当前Jupyter配置..." -ForegroundColor Yellow
jupyter lab --generate-config -y
$config_path = "$env:USERPROFILE\.jupyter\jupyter_lab_config.py"

if (Test-Path $config_path) {
    Write-Host "配置文件位置: $config_path" -ForegroundColor Green
} else {
    Write-Host "未找到配置文件，创建新配置" -ForegroundColor Yellow
}

# 2. 修改配置文件
Write-Host "2. 修改配置文件..." -ForegroundColor Yellow

$config_content = @"
# Jupyter Lab Configuration - 固定端口8890
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8890
c.ServerApp.open_browser = False
c.ServerApp.root_dir = 'D:\\lh'
c.ServerApp.allow_origin = '*'
c.ServerApp.allow_remote_access = True

# 禁用token认证（仅用于开发环境）
c.ServerApp.token = ''
c.ServerApp.password = ''

# 工作目录设置
c.ServerApp.notebook_dir = 'D:\\lh'

# 允许所有来源
c.ServerApp.allow_credentials = False
"@

Set-Content -Path $config_path -Value $config_content -Encoding UTF8
Write-Host "配置文件已更新，端口设置为8890" -ForegroundColor Green

# 3. 停止现有Jupyter进程
Write-Host "3. 停止现有Jupyter进程..." -ForegroundColor Yellow
Get-Process -Name "jupyter" -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process -Name "python" -ErrorAction SilentlyContinue | Where-Object {$_.CommandLine -like "*jupyter*"} | Stop-Process -Force

# 4. 检查端口占用
Write-Host "4. 检查8890端口占用情况..." -ForegroundColor Yellow
$port_check = netstat -an | findstr ":8890"
if ($port_check) {
    Write-Host "端口8890已被占用:" -ForegroundColor Red
    Write-Host $port_check
    Write-Host "尝试释放端口..." -ForegroundColor Yellow
    # 可以在这里添加释放端口的命令
}

# 5. 启动Jupyter
Write-Host "5. 启动Jupyter Lab (端口8890)..." -ForegroundColor Cyan
Write-Host "访问地址: http://localhost:8890/lab" -ForegroundColor Green
Write-Host "访问地址: http://192.168.192.1:8890/lab" -ForegroundColor Green
Write-Host "按 Ctrl+C 停止服务" -ForegroundColor Gray

# 切换到项目目录并启动
Set-Location "D:\lh"
try {
    # 激活虚拟环境并启动
    if (Test-Path ".\quant-env\Scripts\Activate.ps1") {
        .\quant-env\Scripts\Activate.ps1
    }
    
    jupyter lab --port=8890 --ip=0.0.0.0 --no-browser --allow-root
    
} catch {
    Write-Host "启动失败: $_" -ForegroundColor Red
    Write-Host "尝试直接启动..." -ForegroundColor Yellow
    jupyter lab --port=8890 --ip=0.0.0.0 --no-browser
}