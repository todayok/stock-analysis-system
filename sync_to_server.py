#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同步项目文件到Ubuntu服务器
使用方法: python sync_to_server.py
"""

import os
import subprocess
import shutil
from datetime import datetime
from pathlib import Path

# 配置信息
SERVER_CONFIG = {
    'host': '192.168.192.1',
    'user': 'lgy',
    'remote_path': '/home/lgy/share/lh',
    'local_path': 'd:/lh',
    'exclude_files': [
        '.git',
        '__pycache__',
        '*.pyc',
        '.ipynb_checkpoints',
        'data/',
        'logs/',
        '*.log',
        'temp/',
        'cache/'
    ]
}

def sync_to_server():
    """同步文件到服务器"""
    print("🚀 开始同步项目文件到Ubuntu服务器...")
    print("=" * 50)
    
    # 检查本地目录
    if not os.path.exists(SERVER_CONFIG['local_path']):
        print(f"❌ 本地路径不存在: {SERVER_CONFIG['local_path']}")
        return False
    
    # 构建rsync排除参数
    exclude_args = []
    for pattern in SERVER_CONFIG['exclude_files']:
        exclude_args.extend(['--exclude', pattern])
    
    # 构建rsync命令
    cmd = [
        'rsync',
        '-avz',
        '--progress',
        '--delete',
        *exclude_args,
        SERVER_CONFIG['local_path'] + '/',
        f"{SERVER_CONFIG['user']}@{SERVER_CONFIG['host']}:{SERVER_CONFIG['remote_path']}/"
    ]
    
    print(f"📤 同步到: {SERVER_CONFIG['user']}@{SERVER_CONFIG['host']}:{SERVER_CONFIG['remote_path']}")
    print(f"📁 本地路径: {SERVER_CONFIG['local_path']}")
    print(f"⏰ 开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    try:
        # 执行同步
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        print("✅ 同步完成！")
        print("📊 同步详情:")
        print(result.stdout)
        
        # 在服务器上设置权限
        print("🔐 设置服务器文件权限...")
        ssh_cmd = f"ssh {SERVER_CONFIG['user']}@{SERVER_CONFIG['host']} 'chmod -R 755 {SERVER_CONFIG['remote_path']}'"
        subprocess.run(ssh_cmd, shell=True, check=True)
        
        print("✅ 权限设置完成！")
        
        # 创建同步日志
        log_file = os.path.join(SERVER_CONFIG['local_path'], 'sync_log.txt')
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"同步时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"目标服务器: {SERVER_CONFIG['user']}@{SERVER_CONFIG['host']}\n")
            f.write(f"远程路径: {SERVER_CONFIG['remote_path']}\n")
            f.write(f"状态: 成功\n")
            f.write(f"{'='*50}\n")
        
        print(f"📝 同步日志已保存: {log_file}")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 同步失败: {e}")
        print(f"错误信息: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return False
    
    return True

def test_connection():
    """测试服务器连接"""
    print("🔍 测试服务器连接...")
    
    try:
        # 测试SSH连接
        cmd = ['ssh', f"{SERVER_CONFIG['user']}@{SERVER_CONFIG['host']}", 'echo "Connection OK"']
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and "Connection OK" in result.stdout:
            print("✅ 服务器连接正常")
            return True
        else:
            print("❌ 服务器连接失败")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ 连接超时")
        return False
    except Exception as e:
        print(f"❌ 连接测试失败: {e}")
        return False

def create_requirements():
    """创建requirements.txt文件"""
    print("📝 生成requirements.txt...")
    
    requirements = [
        'pandas>=1.5.0',
        'numpy>=1.21.0',
        'matplotlib>=3.5.0',
        'seaborn>=0.11.0',
        'yfinance>=0.1.87',
        'jupyter>=1.0.0',
        'jupyterlab>=3.0.0',
        'plotly>=5.0.0',
        'dash>=2.0.0',
        'streamlit>=1.0.0',
        'scipy>=1.7.0',
        'scikit-learn>=1.0.0',
        'requests>=2.25.0',
        'beautifulsoup4>=4.9.0',
        'openpyxl>=3.0.0',
        'xlrd>=2.0.0',
        'python-dateutil>=2.8.0',
        'tqdm>=4.60.0'
    ]
    
    req_file = os.path.join(SERVER_CONFIG['local_path'], 'requirements.txt')
    with open(req_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(requirements))
    
    print(f"✅ requirements.txt 已生成: {req_file}")

def main():
    """主函数"""
    print("🌐 量化分析项目同步工具")
    print("=" * 50)
    
    # 创建requirements文件
    create_requirements()
    
    # 测试连接
    if not test_connection():
        print("❌ 无法连接到服务器，请检查网络和SSH配置")
        return
    
    print()
    
    # 询问是否继续
    response = input("是否继续同步文件到服务器? (y/N): ").lower().strip()
    if response in ['y', 'yes', '是']:
        if sync_to_server():
            print("\n🎉 项目同步完成！")
            print("📋 下一步操作:")
            print("1. SSH登录服务器: ssh lgy@192.168.192.1")
            print("2. 激活虚拟环境: source /home/lgy/share/lh/quant-env/bin/activate")
            print("3. 安装依赖: pip install -r requirements.txt")
            print("4. 启动Jupyter: jupyter lab --ip=0.0.0.0 --port=8888")
        else:
            print("❌ 同步失败，请检查错误信息")
    else:
        print("❌ 已取消同步操作")

if __name__ == "__main__":
    main()