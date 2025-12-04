# 🔧 最终修复脚本

import re

# 读取notebook文件
with open('d:/lh/notebooks/tutorials/medium_term_stock_screener.ipynb', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复所有返回值不一致的问题
fixes = [
    # 修复数据不足的情况
    (r"return None, '数据不足，无法计算120日均线'", 
     "return None, '数据不足，无法计算120日均线', None"),
    
    # 修复异常处理的情况
    (r"return None, f'数据获取失败: \{e\}'", 
     "return None, f'数据获取失败: {e}', None"),
    
    # 修复解包操作
    (r"score, signals, latest = medium_term_screen\(code, name\)\s*if score is not None and score >= 4:",
     """result = medium_term_screen(code, name)
            
            # 安全处理返回值
            if len(result) == 3:
                score, signals, latest = result
            else:
                score, signals = result
                latest = None
            
            if score is not None and score >= 4 and latest is not None:""")
]

# 应用所有修复
for old_pattern, new_pattern in fixes:
    content = re.sub(old_pattern, new_pattern, content, flags=re.MULTILINE | re.DOTALL)

# 写回文件
with open('d:/lh/notebooks/tutorials/medium_term_stock_screener.ipynb', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ 修复完成！")
print("🔧 修复了以下问题：")
print("1. 统一函数返回值数量")
print("2. 安全处理解包操作")  
print("3. 增加空值检查")