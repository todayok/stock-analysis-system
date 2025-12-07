#!/bin/bash
# Ubuntu服务器自动部署脚本 - 量化分析项目
# 使用方法: bash setup_server.sh

echo "🚀 开始部署量化分析项目到Ubuntu服务器..."
echo "========================================"

# 检查是否为root用户
if [ "$EUID" -eq 0 ]; then 
    echo "❌ 请不要以root用户运行此脚本"
    exit 1
fi

# 更新系统
echo "📦 更新系统包..."
sudo apt update && sudo apt upgrade -y

# 安装Python环境和基础依赖
echo "🐍 安装Python环境和基础依赖..."
sudo apt install python3.8 python3.8-dev python3-pip -y
sudo apt install build-essential cmake pkg-config -y
sudo apt install libhdf5-dev libhdf5-serial-dev libhdf5-103 -y
sudo apt install libatlas-base-dev liblapack-dev gfortran -y
sudo apt install python3-tk libpython3.8-dev -y

# 安装Samba服务
echo "📁 安装Samba服务..."
sudo apt install samba samba-common-bin -y

# 安装防火墙
echo "🔥 安装配置防火墙..."
sudo apt install ufw -y

# 创建项目目录（如果不存在）
echo "📂 创建项目目录..."
mkdir -p /home/$USER/share/lh
cd /home/$USER/share/lh

# 创建Python虚拟环境
echo "⚙️ 创建Python虚拟环境..."
python3 -m venv quant-env

# 激活虚拟环境并升级pip
echo "🔧 升级pip..."
source quant-env/bin/activate
pip install --upgrade pip

# 安装基础依赖
echo "📚 安装Python依赖包..."
pip install pandas numpy matplotlib seaborn
pip install yfinance jupyter jupyterlab
pip install plotly dash streamlit
pip install scipy scikit-learn requests beautifulsoup4

# 配置Samba
echo "🔧 配置Samba共享服务..."
sudo cp /etc/samba/smb.conf /etc/samba/smb.conf.backup

# 检查Samba配置中是否已有[lh]段
if ! grep -q "\[lh\]" /etc/samba/smb.conf; then
    echo "添加Samba配置..."
    sudo bash -c 'cat >> /etc/samba/smb.conf << EOF

[lh]
   comment = Quant Analysis Project
   path = /home/'$USER'/share/lh
   browseable = yes
   writable = yes
   guest ok = yes
   read only = no
   create mask = 0775
   directory mask = 0775
   force user = '$USER'
   force group = '$USER'
EOF'
else
    echo "Samba配置已存在，跳过..."
fi

# 重启Samba服务
echo "🔄 重启Samba服务..."
sudo systemctl restart smbd
sudo systemctl restart nmbd

# 设置Samba服务开机自启
sudo systemctl enable smbd
sudo systemctl enable nmbd

# 配置防火墙
echo "🔥 配置防火墙规则..."
sudo ufw --force reset
sudo ufw allow ssh
sudo ufw allow 8888
sudo ufw allow 137:139/udp
sudo ufw allow 445/tcp
sudo ufw --force enable

# 生成Jupyter配置
echo "📝 生成Jupyter配置..."
/home/$USER/share/lh/quant-env/bin/jupyter lab --generate-config

# 设置Jupyter密码
echo "请设置Jupyter访问密码:"
/home/$USER/share/lh/quant-env/bin/jupyter notebook password

# 配置Jupyter Lab
echo "⚙️ 配置Jupyter Lab..."
JUPYTER_CONFIG_DIR="/home/$USER/.jupyter"
if [ -f "$JUPYTER_CONFIG_DIR/jupyter_lab_config.py" ]; then
    # 备份原配置
    cp "$JUPYTER_CONFIG_DIR/jupyter_lab_config.py" "$JUPYTER_CONFIG_DIR/jupyter_lab_config.py.backup"
    
    # 添加配置
    cat >> "$JUPYTER_CONFIG_DIR/jupyter_lab_config.py" << EOF

# 服务器配置 - 量化分析项目
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8888
c.ServerApp.open_browser = False
c.ServerApp.allow_remote_access = True
c.ServerApp.root_dir = '/home/$USER/share/lh'
c.ServerApp.allow_origin = '*'
c.ServerApp.token_enabled = True
EOF
fi

# 创建Jupyter systemd服务
echo "🔧 创建Jupyter系统服务..."
sudo bash -c 'cat > /etc/systemd/system/jupyter.service << EOF
[Unit]
Description=Jupyter Lab Service
After=network.target

[Service]
Type=simple
ExecStart=/home/'$USER'/share/lh/quant-env/bin/jupyter-lab --config=/home/'$USER'/.jupyter/jupyter_lab_config.py
User='$USER'
Group='$USER'
WorkingDirectory=/home/'$USER'/share/lh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF'

# 启动Jupyter服务
echo "🚀 启动Jupyter服务..."
sudo systemctl daemon-reload
sudo systemctl enable jupyter
sudo systemctl start jupyter

# 设置目录权限
echo "🔐 设置目录权限..."
sudo chown -R $USER:$USER /home/$USER/share/lh
chmod -R 755 /home/$USER/share/lh

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 5

# 检查服务状态
echo "🔍 检查服务状态..."
echo "=== Jupyter服务状态 ==="
sudo systemctl status jupyter --no-pager

echo "=== Samba服务状态 ==="
sudo systemctl status smbd --no-pager

# 获取IP地址
echo "🌐 获取网络信息..."
IP_ZERO=$(ip addr show | grep '192.168.192' | awk '{print $2}' | cut -d'/' -f1)
IP_LOCAL=$(ip addr show | grep '192.168.1' | awk '{print $2}' | cut -d'/' -f1)

if [ -z "$IP_ZERO" ]; then
    IP_ZERO="未配置"
fi

if [ -z "$IP_LOCAL" ]; then
    IP_LOCAL="未配置"
fi

echo ""
echo "🎉 部署完成！"
echo "=================================="
echo "📊 量化分析项目部署信息:"
echo "🏠 用户名: $USER"
echo "🌐 ZeroTier IP: $IP_ZERO"
echo "🏠 本地网络 IP: $IP_LOCAL"
echo "📁 共享路径: \\\\$IP_LOCAL\\share\\lh"
echo "🌐 Jupyter访问: http://$IP_ZERO:8888"
echo "🔑 SSH访问: ssh $USER@$IP_ZERO"
echo ""
echo "📋 重要文件位置:"
echo "   - 项目目录: /home/$USER/share/lh"
echo "   - Python环境: /home/$USER/share/lh/quant-env"
echo "   - Jupyter配置: /home/$USER/.jupyter/jupyter_lab_config.py"
echo "   - 系统服务: /etc/systemd/system/jupyter.service"
echo ""
echo "🔧 常用命令:"
echo "   启动Jupyter: sudo systemctl start jupyter"
echo "   停止Jupyter: sudo systemctl stop jupyter"
echo "   重启Samba: sudo systemctl restart smbd"
echo "   激活环境: source /home/$USER/share/lh/quant-env/bin/activate"
echo ""
echo "⚠️  注意事项:"
echo "   1. 请确保防火墙允许8888端口访问"
echo "   2. 记住Jupyter访问密码"
echo "   3. 定期备份重要数据"
echo ""
echo "✅ 现在可以从任何设备访问您的量化分析系统了！"
echo "=================================="