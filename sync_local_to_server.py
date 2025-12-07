#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本机到服务器同步工具
确保本地和服务器文件保持一致
"""

import os
import subprocess
import sys
from datetime import datetime

class LocalToServerSync:
    def __init__(self):
        self.server_ip = "192.168.192.1"
        self.server_user = "lgy"
        self.local_path = "D:\\lh"
        self.server_path = "/home/lgy/share/lh"
        
        # 需要同步的目录列表
        self.sync_dirs = [
            "notebooks/tutorials",
            "strategies",
            "utils",
            "examples",
            "data"
        ]
        
        # 需要同步的文件列表
        self.sync_files = [
            "requirements.txt",
            "README.md",
            "*.py",
            "*.md"
        ]
    
    def test_connection(self):
        """测试服务器连接"""
        print("🔍 测试服务器连接...")
        try:
            result = subprocess.run(
                f"ping -n 1 {self.server_ip}",
                shell=True,
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                print(f"✅ 服务器 {self.server_ip} 连接正常")
                return True
            else:
                print(f"❌ 服务器 {self.server_ip} 连接失败")
                return False
        except Exception as e:
            print(f"❌ 连接测试失败: {e}")
            return False
    
    def sync_to_server(self):
        """同步文件到服务器"""
        print(f"\n🚀 开始同步到服务器 {self.server_ip}...")
        print(f"源路径: {self.local_path}")
        print(f"目标路径: {self.server_path}")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 同步策略分析系统文件
        key_files = [
            "notebooks/tutorials/策略分析系统-基于实战理论.ipynb",
            "notebooks/tutorials/策略分析系统-简化版.ipynb", 
            "notebooks/tutorials/策略测试报告-示例验证.ipynb"
        ]
        
        for file_path in key_files:
            local_file = os.path.join(self.local_path, file_path)
            if os.path.exists(local_file):
                print(f"📤 同步: {file_path}")
                try:
                    # 使用scp命令同步文件
                    cmd = f'scp -o StrictHostKeyChecking=no "{local_file}" {self.server_user}@{self.server_ip}:{self.server_path}/{file_path}'
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        print(f"   ✅ 同步成功")
                    else:
                        print(f"   ❌ 同步失败: {result.stderr}")
                        
                except Exception as e:
                    print(f"   ❌ 同步异常: {e}")
            else:
                print(f"   ⚠️  文件不存在: {local_file}")
        
        # 同步目录
        for dir_path in self.sync_dirs:
            local_dir = os.path.join(self.local_path, dir_path)
            if os.path.exists(local_dir):
                print(f"📁 同步目录: {dir_path}")
                try:
                    # 使用scp -r同步目录
                    cmd = f'scp -r -o StrictHostKeyChecking=no "{local_dir}" {self.server_user}@{self.server_ip}:{self.server_path}/'
                    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        print(f"   ✅ 目录同步成功")
                    else:
                        print(f"   ❌ 目录同步失败: {result.stderr}")
                        
                except Exception as e:
                    print(f"   ❌ 目录同步异常: {e}")
        
        print("\n🎉 同步完成!")
    
    def fix_server_jupyter_config(self):
        """修复服务器Jupyter配置"""
        print(f"\n🔧 修复服务器Jupyter配置...")
        
        # 远程执行修复脚本的命令
        remote_commands = [
            f"ssh {self.server_user}@{self.server_ip} 'cd /home/lgy/share/lh && ls -la'",
            f"ssh {self.server_user}@{self.server_ip} 'ps aux | grep jupyter'",
            f"ssh {self.server_user}@{self.server_ip} 'netstat -tlnp | grep 8890'"
        ]
        
        for cmd in remote_commands:
            print(f"执行: {cmd}")
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                print(f"结果: {result.stdout}")
                if result.stderr:
                    print(f"错误: {result.stderr}")
            except Exception as e:
                print(f"执行失败: {e}")
    
    def generate_sync_report(self):
        """生成同步报告"""
        print(f"\n📊 同步报告")
        print(f"=" * 50)
        print(f"服务器IP: {self.server_ip}")
        print(f"用户名: {self.server_user}")
        print(f"本地路径: {self.local_path}")
        print(f"服务器路径: {self.server_path}")
        print(f"同步时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"=" * 50)
        
        # 检查关键文件
        key_files = [
            "策略分析系统-基于实战理论.ipynb",
            "策略分析系统-简化版.ipynb"
        ]
        
        for file_name in key_files:
            local_file = os.path.join(self.local_path, "notebooks/tutorials", file_name)
            status = "✅ 存在" if os.path.exists(local_file) else "❌ 不存在"
            print(f"{file_name}: {status}")

def main():
    print("🔄 本机到服务器同步工具")
    print("=" * 50)
    
    sync_tool = LocalToServerSync()
    
    # 1. 测试连接
    if not sync_tool.test_connection():
        print("❌ 无法连接到服务器，请检查网络")
        return
    
    # 2. 生成同步报告
    sync_tool.generate_sync_report()
    
    # 3. 同步文件
    sync_tool.sync_to_server()
    
    # 4. 检查服务器状态
    sync_tool.fix_server_jupyter_config()
    
    print("\n🎯 后续步骤:")
    print("1. 在浏览器访问: http://192.168.192.1:8890/lab")
    print("2. 检查notebooks是否正常显示")
    print("3. 测试策略分析系统功能")

if __name__ == "__main__":
    main()