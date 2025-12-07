#!/bin/bash
# 快速部署脚本 - 量化分析项目
# 在服务器上手动运行此脚本

echo "🚀 量化分析项目快速部署"
echo "========================"

# 进入项目目录
cd /home/lgy/share/lh

# 复制现有的requirements.txt
echo "📋 准备依赖包..."
if [ -f "requirements.txt" ]; then
    echo "✅ requirements.txt 已存在"
else
    echo "📝 创建基础requirements.txt..."
    cat > requirements.txt << EOF
pandas>=1.5.0
numpy>=1.21.0
matplotlib>=3.5.0
seaborn>=0.11.0
yfinance>=0.1.87
jupyter>=1.0.0
jupyterlab>=3.0.0
plotly>=5.0.0
dash>=2.0.0
streamlit>=1.0.0
scipy>=1.7.0
scikit-learn>=1.0.0
requests>=2.25.0
beautifulsoup4>=4.9.0
openpyxl>=3.0.0
xlrd>=2.0.0
EOF
fi

# 激活虚拟环境并安装依赖
echo "⚙️ 安装Python依赖包..."
if [ -d "/home/lgy/myenv" ]; then
    echo "使用现有的myenv虚拟环境..."
    source /home/lgy/myenv/bin/activate
    pip install -r requirements.txt
else
    echo "创建新的虚拟环境..."
    python3 -m venv quant-env
    source quant-env/bin/activate
    pip install -r requirements.txt
fi

# 生成Jupyter配置
echo "📝 配置Jupyter..."
jupyter lab --generate-config

# 设置Jupyter密码（需要手动输入）
echo "请设置Jupyter访问密码:"
jupyter notebook password

# 配置Jupyter远程访问
JUPYTER_CONFIG="/home/lgy/.jupyter/jupyter_lab_config.py"
if [ -f "$JUPYTER_CONFIG" ]; then
    echo "配置Jupyter远程访问..."
    cat >> "$JUPYTER_CONFIG" << EOF

# 量化分析项目配置
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8890
c.ServerApp.open_browser = False
c.ServerApp.allow_remote_access = True
c.ServerApp.root_dir = '/home/lgy/share/lh'
c.ServerApp.allow_origin = '*'
c.ServerApp.token_enabled = True
EOF
fi

# 设置权限
echo "🔐 设置文件权限..."
chmod -R 755 /home/lgy/share/lh

# 创建启动脚本
echo "🚀 创建启动脚本..."
cat > start_jupyter.sh << EOF
#!/bin/bash
cd /home/lgy/share/lh
if [ -d "/home/lgy/myenv" ]; then
    source /home/lgy/myenv/bin/activate
else
    source /home/lgy/share/lh/quant-env/bin/activate
fi
jupyter lab --ip=0.0.0.0 --port=8890 --no-browser
EOF

chmod +x start_jupyter.sh

# 显示完成信息
echo ""
echo "🎉 部署完成！"
echo "==================="
echo "📁 项目目录: /home/lgy/share/lh"
echo "⚙️ 启动命令: ./start_jupyter.sh"
echo "🌐 访问地址: http://$(hostname -I | awk '{print $1}'):8890"
echo "🔑 访问密码: 您刚才设置的Jupyter密码"
echo ""
echo "📋 下一步操作:"
echo "1. 手动配置Samba共享（如果需要）"
echo "2. 运行 ./start_jupyter.sh 启动服务"
echo "3. 在浏览器中访问Jupyter Lab"
echo "4. 运行庄家参与度分析系统"
echo ""