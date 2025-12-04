# 🔧 修复medium_term_stock_screener.ipynb的脚本

def fix_screening_notebook():
    """修复个股筛选系统的解包错误"""
    
    # 读取文件内容
    with open('d:/lh/notebooks/tutorials/medium_term_stock_screener.ipynb', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复问题1: 数据不足时的返回值
    old_return1 = "return None, '数据不足，无法计算120日均线'"
    new_return1 = "return None, '数据不足，无法计算120日均线', None"
    content = content.replace(old_return1, new_return1)
    
    # 修复问题2: 异常处理时的返回值
    old_return2 = "return None, f'数据获取失败: {e}'"
    new_return2 = "return None, f'数据获取失败: {e}', None"
    content = content.replace(old_return2, new_return2)
    
    # 修复问题3: 批量筛选函数中的解包
    old_unpack = """            score, signals, latest = medium_term_screen(code, name)
            
            if score is not None and score >= 4:  # 评分>=4的股票
                screened_results.append({
                    'code': code,
                    'name': name,
                    'market': market,
                    'score': score,
                    'signals': signals,
                    'latest_price': latest['close'] if hasattr(latest, 'close') else 0,
                    'rsi': latest['rsi'] if hasattr(latest, 'rsi') else 0,
                    'ma120': latest['ma120'] if hasattr(latest, 'ma120') else 0
                })"""
    
    new_unpack = """            result = medium_term_screen(code, name)
            
            # 安全处理返回值
            if result is None:
                continue
                
            if len(result) == 3:
                score, signals, latest = result
            else:
                score, signals = result
                latest = None
            
            if score is not None and score >= 4 and latest is not None:  # 评分>=4的股票
                screened_results.append({
                    'code': code,
                    'name': name,
                    'market': market,
                    'score': score,
                    'signals': signals,
                    'latest_price': latest['close'] if hasattr(latest, 'close') else 0,
                    'rsi': latest['rsi'] if hasattr(latest, 'rsi') else 0,
                    'ma120': latest['ma120'] if hasattr(latest, 'ma120') else 0
                })"""
    
    content = content.replace(old_unpack, new_unpack)
    
    # 写回文件
    with open('d:/lh/notebooks/tutorials/medium_term_stock_screener.ipynb', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ 修复完成！")
    print("🔧 修复内容：")
    print("1. 统一所有返回值为3个参数 (score, signals, latest)")
    print("2. 安全处理解包操作，避免值数量不匹配")
    print("3. 增加空值检查，提高系统稳定性")

# 执行修复
fix_screening_notebook()