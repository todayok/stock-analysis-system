"""
量化交易项目
完整的量化交易开发框架
"""

__version__ = "1.0.0"
__author__ = "DeepSeek AI Assistant"

import sys
import os

# 将项目根目录添加到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导出主要模块
__all__ = [
    "utils",
    "strategies",
    "notebooks",
    "examples"
]