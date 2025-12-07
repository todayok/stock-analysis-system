#!/bin/bash
# 服务器快速启动脚本 - 量化分析项目
# 使用方法: bash "服务器快速启动脚本.sh"

echo "🚀 量化分析项目服务器快速启动"
echo "================================="

# 配置信息
PROJECT_DIR="/home/lgy/share/lh"
VENV_PATH="$PROJECT_DIR/quant-env"
JUPYTER_PORT=8888

# 检查项目目录
if [ ! -d "$PROJECT_DIR" ]; then
    echo "❌ 项目目录不存在: $PROJECT_DIR"
    exit 1
fi

# 切换到项目目录
cd "$PROJECT_DIR"

# 检查虚拟环境
if [ ! -d "$VENV_PATH" ]; then
    echo "❌ Python虚拟环境不存在: $VENV_PATH"
    echo "请先运行部署脚本创建环境"
    exit 1
fi

# 激活虚拟环境
echo "⚙️ 激活Python虚拟环境..."
source "$VENV_PATH/bin/activate"

# 检查依赖
echo "📦 检查Python依赖..."
if ! python -c "import pandas,numpy,yfinance,jupyterlab" 2>/dev/null; then
    echo "❌ 缺少必要的Python包"
    echo "正在安装依赖..."
    pip install -r requirements.txt
fi

# 启动Jupyter Lab
echo "🚀 启动Jupyter Lab..."
echo "📊 项目信息:"
echo "   - 项目目录: $PROJECT_DIR"
echo "   - Python环境: $VENV_PATH"
echo "   - Jupyter端口: $JUPYTER_PORT"
echo ""
echo "🌐 访问方式:"
echo "   - 本地访问: http://localhost:$JUPYTER_PORT"
echo "   - 网络访问: http://$(hostname -I | awk '{print $1}'):$JUPYTER_PORT"
echo "   - ZeroTier访问: http://$(ip addr show | grep '192.168.192' | awk '{print $2}' | cut -d'/' -f1):$JUPYTER_PORT"
echo ""
echo "⏹️  停止服务: Ctrl+C"
echo "================================="

# 启动Jupyter Lab
jupyter lab --ip=0.0.0.0 --port=$JUPYTER_PORT --no-browser --allow-root