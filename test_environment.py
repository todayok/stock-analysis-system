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
