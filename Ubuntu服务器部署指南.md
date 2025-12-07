# Ubuntu服务器部署指南 - 量化分析项目

## 🌐 网络配置信息

### **服务器信息**
- **操作系统**: Ubuntu Server
- **服务器IP**: 192.168.192.1 (ZeroTier网段)
- **本地IP映射**: 192.168.1.100 (本地网段)
- **用户名**: lgy
- **共享路径**: /home/lgy/share/lh
- **Windows访问**: \\192.168.1.100\share\lh

### **网络架构**
```
ZeroTier虚拟网络: 192.168.192.x
    ↓ 映射
本地网络: 192.168.1.x
    ↓ 共享目录
Windows访问: \\192.168.1.100\share\lh
Ubuntu目录: /home/lgy/share/lh
```

## 🚀 部署步骤

### **第一步：服务器环境准备**

#### 1.1 更新系统包
```bash
# SSH连接到服务器
ssh lgy@192.168.192.1

# 更新系统
sudo apt update && sudo apt upgrade -y
```

#### 1.2 安装Python环境和依赖
```bash
# 安装Python 3.8+
sudo apt install python3.8 python3.8-dev python3-pip -y

# 安装系统依赖
sudo apt install build-essential cmake pkg-config -y
sudo apt install libhdf5-dev libhdf5-serial-dev libhdf5-103 -y
sudo apt install libatlas-base-dev liblapack-dev gfortran -y
sudo apt install python3-tk libpython3.8-dev -y

# 升级pip
python3 -m pip install --upgrade pip
```

#### 1.3 创建项目目录和虚拟环境
```bash
# 创建共享目录
mkdir -p /home/lgy/share/lh
cd /home/lgy/share/lh

# 创建Python虚拟环境
python3 -m venv quant-env
source quant-env/bin/activate

# 升级虚拟环境中的pip
pip install --upgrade pip
```

### **第二步：配置Samba共享服务**

#### 2.1 安装Samba
```bash
sudo apt install samba samba-common-bin -y
```

#### 2.2 配置Samba
```bash
# 备份原配置
sudo cp /etc/samba/smb.conf /etc/samba/smb.conf.backup

# 编辑Samba配置
sudo nano /etc/samba/smb.conf
```

在 `/etc/samba/smb.conf` 文件末尾添加：
```ini
[lh]
   comment = Quant Analysis Project
   path = /home/lgy/share/lh
   browseable = yes
   writable = yes
   guest ok = yes
   read only = no
   create mask = 0775
   directory mask = 0775
   force user = lgy
   force group = lgy
```

#### 2.3 启动Samba服务
```bash
# 设置Samba密码（可选）
sudo smbpasswd -a lgy

# 重启Samba服务
sudo systemctl restart smbd
sudo systemctl restart nmbd

# 设置开机自启
sudo systemctl enable smbd
sudo systemctl enable nmbd

# 检查服务状态
sudo systemctl status smbd
```

### **第三步：部署项目代码**

#### 3.1 从GitHub克隆项目
```bash
cd /home/lgy/share/lh

# 方法1：如果有Git仓库
git clone [您的Git仓库URL] .

# 方法2：直接从当前目录复制（使用scp）
# 在Windows机器上运行：
# scp -r d:/lh/* lgy@192.168.192.1:/home/lgy/share/lh/
```

#### 3.2 安装Python依赖
```bash
# 激活虚拟环境
source /home/lgy/share/lh/quant-env/bin/activate

# 安装项目依赖
pip install -r requirements.txt

# 安装额外的数据分析库
pip install jupyterlab pandas numpy matplotlib seaborn yfinance
pip install plotly dash streamlit  # Web界面支持
pip install scipy scikit-learn      # 机器学习支持
```

### **第四步：配置Jupyter服务**

#### 4.1 配置Jupyter Lab
```bash
# 生成Jupyter配置
jupyter lab --generate-config

# 设置密码
jupyter notebook password

# 编辑配置文件
nano ~/.jupyter/jupyter_lab_config.py
```

在配置文件中添加：
```python
# 允许远程访问
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8888
c.ServerApp.open_browser = False
c.ServerApp.allow_remote_access = True

# 设置工作目录
c.ServerApp.root_dir = '/home/lgy/share/lh'

# 允许所有来源
c.ServerApp.allow_origin = '*'

# 启用token认证
c.ServerApp.token_enabled = True
```

#### 4.2 创建systemd服务
```bash
sudo nano /etc/systemd/system/jupyter.service
```

添加以下内容：
```ini
[Unit]
Description=Jupyter Lab Service
After=network.target

[Service]
Type=simple
ExecStart=/home/lgy/share/lh/quant-env/bin/jupyter-lab --config=/home/lgy/.jupyter/jupyter_lab_config.py
User=lgy
Group=lgy
WorkingDirectory=/home/lgy/share/lh
Restart=always

[Install]
WantedBy=multi-user.target
```

启动Jupyter服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable jupyter
sudo systemctl start jupyter
sudo systemctl status jupyter
```

### **第五步：配置防火墙和安全**

#### 5.1 配置防火墙
```bash
# 安装ufw（如果没有）
sudo apt install ufw -y

# 允许SSH
sudo ufw allow ssh

# 允许Jupyter端口
sudo ufw allow 8888

# 允许Samba端口
sudo ufw allow 137:139/udp
sudo ufw allow 445/tcp

# 启用防火墙
sudo ufw enable
```

#### 5.2 配置ZeroTier（如果需要）
```bash
# 如果需要配置ZeroTier
curl -s https://install.zerotier.com | sudo bash

# 加入您的ZeroTier网络
sudo zerotier-cli join [您的网络ID]

# 检查连接状态
sudo zerotier-cli status
```

## 🌐 访问方式

### **Windows访问方式**

#### 1. **网络共享访问**
```
路径: \\192.168.1.100\share\lh
用户名: lgy
密码: [您设置的Samba密码]
```

#### 2. **Jupyter Lab访问**
```
URL: http://192.168.192.1:8888
Token: [启动时显示的token或您设置的密码]
```

#### 3. **SSH访问**
```bash
# 在Windows上使用PowerShell或PuTTY
ssh lgy@192.168.192.1
```

### **其他设备访问**

#### **手机/平板**
- Jupyter Lab: 浏览器访问 http://192.168.192.1:8888
- 文件访问: 支持SMB的文件管理器应用

#### **Mac/Linux**
```bash
# 挂载Samba共享
sudo mount -t cifs //192.168.1.100/share/lh /mnt/lh -o username=lgy,password=[密码]

# SSH访问
ssh lgy@192.168.192.1
```

## 📋 服务管理命令

### **常用服务命令**
```bash
# Jupyter服务
sudo systemctl start jupyter
sudo systemctl stop jupyter
sudo systemctl restart jupyter
sudo systemctl status jupyter

# Samba服务
sudo systemctl restart smbd
sudo systemctl restart nmbd
sudo systemctl status smbd

# 防火墙
sudo ufw status
sudo ufw allow [端口号]
```

### **日志查看**
```bash
# Jupyter日志
journalctl -u jupyter -f

# Samba日志
sudo tail -f /var/log/samba/log.smbd

# 系统日志
sudo journalctl -f
```

## 🔧 环境配置脚本

创建自动化部署脚本：
```bash
#!/bin/bash
# setup_server.sh - 服务器自动部署脚本

echo "🚀 开始部署量化分析项目到Ubuntu服务器..."

# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装基础包
sudo apt install python3.8 python3-pip build-essential cmake pkg-config -y
sudo apt install samba samba-common-bin -y
sudo apt install ufw -y

# 创建虚拟环境
cd /home/lgy/share/lh
python3 -m venv quant-env
source quant-env/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install jupyterlab pandas numpy matplotlib seaborn yfinance

# 配置Samba
echo "[lh]
   comment = Quant Analysis Project
   path = /home/lgy/share/lh
   browseable = yes
   writable = yes
   guest ok = yes
   read only = no
   create mask = 0775
   directory mask = 0775" | sudo tee -a /etc/samba/smb.conf

# 重启服务
sudo systemctl restart smbd
sudo systemctl restart nmbd

echo "✅ 部署完成！"
echo "📁 共享路径: \\192.168.1.100\share\lh"
echo "🌐 Jupyter: http://192.168.192.1:8888"
```

## 🛠️ 故障排除

### **常见问题解决**

#### 1. **无法访问共享目录**
```bash
# 检查Samba状态
sudo systemctl status smbd

# 检查权限
ls -la /home/lgy/share/

# 重启Samba
sudo systemctl restart smbd
```

#### 2. **Jupyter无法启动**
```bash
# 检查端口占用
sudo netstat -tlnp | grep 8888

# 查看Jupyter日志
journalctl -u jupyter -f

# 手动启动调试
/home/lgy/share/lh/quant-env/bin/jupyter-lab --port=8888 --ip=0.0.0.0
```

#### 3. **权限问题**
```bash
# 设置正确权限
sudo chown -R lgy:lgy /home/lgy/share/lh
sudo chmod -R 755 /home/lgy/share/lh
```

## 📊 项目迁移验证

### **验证清单**
- [ ] 所有文件成功复制到 `/home/lgy/share/lh`
- [ ] Python虚拟环境创建成功
- [ ] 所有依赖包安装完成
- [ ] Samba共享可正常访问
- [ ] Jupyter Lab可正常启动和访问
- [ ] 防火墙规则配置正确
- [ ] ZeroTier网络连接正常

### **测试运行**
```bash
# 在服务器上测试
cd /home/lgy/share/lh
source quant-env/bin/activate
python -c "import pandas, numpy, yfinance; print('✅ 环境测试通过')"

# 运行庄家分析系统测试
jupyter nbconvert --to python notebooks/tutorials/庄家参与度分析-核心分析版本.ipynb
python 庄家参与度分析-核心分析版本.py
```

---

## 🎉 部署完成

**您的量化分析项目现在可以在Ubuntu服务器上运行了！**

✅ **服务器地址**: 192.168.192.1  
✅ **共享路径**: \\192.168.1.100\share\lh  
✅ **Jupyter访问**: http://192.168.192.1:8888  
✅ **SSH访问**: ssh lgy@192.168.192.1  

**现在任何设备都可以访问您的分析系统了！** 🚀