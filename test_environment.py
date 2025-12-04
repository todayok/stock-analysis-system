#!/usr/bin/env python3
# 閲忓寲浜ゆ槗鐜娴嬭瘯鑴氭湰

import sys

def check_environment():
    print("馃攳 妫€鏌ラ噺鍖栦氦鏄撶幆澧?..")
    
    # 妫€鏌ython鐗堟湰
    print(f"鉁?Python鐗堟湰: {sys.version}")
    
    # 灏濊瘯瀵煎叆鏍稿績鍖?
    packages = ['pandas', 'numpy', 'matplotlib', 'akshare', 'backtrader']
    
    for package in packages:
        try:
            __import__(package)
            print(f"鉁?{package}: 瀵煎叆鎴愬姛")
        except ImportError as e:
            print(f"鉂?{package}: 瀵煎叆澶辫触 - {e}")
    
    print("\n馃帀 鐜妫€鏌ュ畬鎴愶紒")

if __name__ == "__main__":
    check_environment()
