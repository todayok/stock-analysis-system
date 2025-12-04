# 量化交易环境设置脚本 (Windows PowerShell)

Write-Host "🚀 开始设置量化交易开发环境..." -ForegroundColor Green

# 检查Python版本
Write-Host "🔍 检测Python环境..." -ForegroundColor Yellow
$pythonExists = Get-Command python -ErrorAction SilentlyContinue
if ($pythonExists) {
    $pythonVersion = python --version
    Write-Host "✅ 检测到Python: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ 未检测到Python，请先安装Python 3.8+" -ForegroundColor Red
    exit 1
}

# 创建虚拟环境
Write-Host "📦 创建虚拟环境..." -ForegroundColor Yellow
python -m venv quant-env

# 激活环境
Write-Host "⚡ 激活虚拟环境..." -ForegroundColor Yellow
.\quant-env\Scripts\Activate.ps1

# 升级pip并安装依赖
Write-Host "📥 升级pip并安装依赖包..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# 安装核心依赖
Write-Host "📦 安装核心依赖包..." -ForegroundColor Yellow
pip install "pandas>=2.0.0" "numpy>=1.24.0" "matplotlib>=3.7.0" "seaborn>=0.12.0"

# 安装量化交易专用包
Write-Host "📊 安装量化交易包..." -ForegroundColor Yellow
pip install "backtrader>=1.9.76.123" "akshare>=1.11.0" "tushare>=1.2.89" "yfinance>=0.2.18"

# 安装开发工具
Write-Host "🛠️ 安装开发工具..." -ForegroundColor Yellow
pip install "jupyter>=1.0.0" "jupyterlab>=4.0.0" "ipywidgets>=8.0.0"

# 创建必要的目录
Write-Host "📁 创建项目目录结构..." -ForegroundColor Green
New-Item -ItemType Directory -Force -Path "notebooks\research" | Out-Null
New-Item -ItemType Directory -Force -Path "notebooks\strategies" | Out-Null
New-Item -ItemType Directory -Force -Path "notebooks\tutorials" | Out-Null
New-Item -ItemType Directory -Force -Path "data\raw" | Out-Null
New-Item -ItemType Directory -Force -Path "data\processed" | Out-Null
New-Item -ItemType Directory -Force -Path "data\cache" | Out-Null
New-Item -ItemType Directory -Force -Path "strategies\templates" | Out-Null
New-Item -ItemType Directory -Force -Path "strategies\examples" | Out-Null
New-Item -ItemType Directory -Force -Path "utils\data_processing" | Out-Null
New-Item -ItemType Directory -Force -Path "utils\backtesting" | Out-Null
New-Item -ItemType Directory -Force -Path "utils\performance" | Out-Null
New-Item -ItemType Directory -Force -Path "tests\unit" | Out-Null
New-Item -ItemType Directory -Force -Path "tests\integration" | Out-Null
New-Item -ItemType Directory -Force -Path "results\reports" | Out-Null
New-Item -ItemType Directory -Force -Path "results\figures" | Out-Null
New-Item -ItemType Directory -Force -Path "results\logs" | Out-Null
New-Item -ItemType Directory -Force -Path "logs\trading" | Out-Null
New-Item -ItemType Directory -Force -Path "logs\backtest" | Out-Null

# 创建环境配置文件
Write-Host "⚙️ 创建环境配置文件..." -ForegroundColor Green
$envContent = @"
# 量化交易环境配置
# 数据源配置
TUSHARE_TOKEN=your_tushare_token_here
AKSHARE_CACHE_ENABLED=true

# 数据库配置（可选）
DB_HOST=localhost
DB_PORT=5432
DB_USER=quant_user
DB_PASSWORD=your_password
DB_NAME=quant_trading

# 交易配置
DEFAULT_CAPITAL=100000
COMMISSION_RATE=0.001
MAX_POSITION_SIZE=0.3

# Python环境路径
PYTHON_PATH=$PWD\quant-env\Scripts\python.exe
"@
$envContent | Out-File -FilePath ".env" -Encoding UTF8

# 创建简单的测试脚本
Write-Host "📝 创建测试脚本..." -ForegroundColor Green
$testScript = @"
#!/usr/bin/env python3
# 量化交易环境测试脚本

import sys

def check_environment():
    print("🔍 检查量化交易环境...")
    
    # 检查Python版本
    print(f"✅ Python版本: {sys.version}")
    
    # 尝试导入核心包
    packages = ['pandas', 'numpy', 'matplotlib', 'akshare', 'backtrader']
    
    for package in packages:
        try:
            __import__(package)
            print(f"✅ {package}: 导入成功")
        except ImportError as e:
            print(f"❌ {package}: 导入失败 - {e}")
    
    print("\n🎉 环境检查完成！")

if __name__ == "__main__":
    check_environment()
"@
$testScript | Out-File -FilePath "test_environment.py" -Encoding UTF8

Write-Host "✅ 环境设置完成！" -ForegroundColor Green
Write-Host ""
Write-Host "📋 下一步操作：" -ForegroundColor Cyan
Write-Host "1. 激活环境：" -ForegroundColor White
Write-Host "   .\quant-env\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host ""
Write-Host "2. 测试环境：" -ForegroundColor White
Write-Host "   python test_environment.py" -ForegroundColor Gray
Write-Host ""
Write-Host "3. 启动Jupyter：" -ForegroundColor White
Write-Host "   jupyter lab" -ForegroundColor Gray
Write-Host ""
Write-Host "4. 开始学习：" -ForegroundColor White
Write-Host "   查看 notebooks\ 目录中的示例笔记本" -ForegroundColor Gray