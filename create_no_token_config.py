#!/usr/bin/env python3
# 创建无token访问配置

import os
import subprocess

def create_jupyter_config():
    """创建无token的Jupyter配置"""
    
    # 生成配置文件
    print("生成Jupyter配置文件...")
    result = subprocess.run([
        "jupyter", "lab", "--generate-config", "-y"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 配置文件生成成功")
    else:
        print(f"❌ 配置文件生成失败: {result.stderr}")
    
    # 配置文件路径
    config_path = os.path.expanduser("~/.jupyter/jupyter_lab_config.py")
    
    # 写入无token配置
    config_content = """# Jupyter Lab Configuration - No Token
c.ServerApp.ip = '0.0.0.0'
c.ServerApp.port = 8890
c.ServerApp.open_browser = False
c.ServerApp.root_dir = 'D:\\\\lh'
c.ServerApp.allow_origin = '*'
c.ServerApp.allow_remote_access = True

# 禁用token认证
c.ServerApp.token = ''
c.ServerApp.password = ''

# 工作目录
c.ServerApp.notebook_dir = 'D:\\\\lh'

# 允许所有来源
c.ServerApp.allow_credentials = False
c.ServerApp.disable_check_xsrf = True
"""
    
    with open(config_path, 'w', encoding='utf-8') as f:
        f.write(config_content)
    
    print(f"✅ 配置文件已更新: {config_path}")
    print("🎯 配置完成！现在可以无token访问")

def restart_jupyter():
    """重启Jupyter"""
    print("\n🔄 重启Jupyter服务...")
    
    # 停止现有进程
    try:
        subprocess.run("taskkill /f /im python.exe", shell=True, capture_output=True)
        subprocess.run("taskkill /f /im jupyter.exe", shell=True, capture_output=True)
    except:
        pass
    
    # 启动新的Jupyter
    print("🚀 启动Jupyter Lab (无token访问)")
    print("📍 访问地址: http://localhost:8890/lab")
    print("📍 网络访问: http://192.168.192.1:8890/lab")
    print("⏹️  按Ctrl+C停止服务")
    
    # 切换目录并启动
    os.chdir("D:\\lh")
    subprocess.run([
        "jupyter", "lab", 
        "--port=8890", 
        "--ip=0.0.0.0", 
        "--no-browser",
        "--allow-root"
    ])

if __name__ == "__main__":
    print("🔧 配置Jupyter无token访问")
    print("=" * 40)
    
    create_jupyter_config()
    
    response = input("\n是否现在重启Jupyter? (y/n): ").lower().strip()
    if response == 'y':
        restart_jupyter()