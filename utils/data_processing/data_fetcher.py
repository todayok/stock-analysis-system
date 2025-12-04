"""
数据获取工具模块
提供统一的数据获取接口，支持多种数据源
"""

import pandas as pd
import numpy as np
import akshare as ak
import tushare as ts
import yfinance as yf
import os
import json
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')


class DataFetcher:
    """统一数据获取类"""
    
    def __init__(self, cache_dir="../data/cache"):
        """
        初始化数据获取器
        
        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = cache_dir
        self.setup_cache()
        
        # 初始化数据源配置
        self.setup_data_sources()
    
    def setup_cache(self):
        """设置缓存目录"""
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(os.path.join(self.cache_dir, "stock"), exist_ok=True)
        os.makedirs(os.path.join(self.cache_dir, "index"), exist_ok=True)
        os.makedirs(os.path.join(self.cache_dir, "futures"), exist_ok=True)
    
    def setup_data_sources(self):
        """配置数据源"""
        # 设置Tushare token（需要用户自行配置）
        try:
            ts.set_token('your_tushare_token_here')
            self.tushare_pro = ts.pro_api()
        except:
            print("⚠️ Tushare token未配置，部分功能可能受限")
    
    def get_cache_key(self, symbol, start_date, end_date, data_type):
        """生成缓存文件名"""
        key = f"{data_type}_{symbol}_{start_date}_{end_date}.csv"
        return os.path.join(self.cache_dir, data_type, key)
    
    def load_from_cache(self, cache_file):
        """从缓存加载数据"""
        if os.path.exists(cache_file):
            try:
                df = pd.read_csv(cache_file)
                if 'date' in df.columns:
                    df['date'] = pd.to_datetime(df['date'])
                    df = df.set_index('date')
                return df
            except Exception as e:
                print(f"缓存文件读取失败: {e}")
        return None
    
    def save_to_cache(self, df, cache_file):
        """保存数据到缓存"""
        try:
            df.to_csv(cache_file)
        except Exception as e:
            print(f"缓存保存失败: {e}")
    
    def get_stock_data(self, symbol, start_date='2020-01-01', end_date=None, source='akshare'):
        """
        获取股票数据
        
        Args:
            symbol: 股票代码（如 '000001'）
            start_date: 开始日期
            end_date: 结束日期（默认今天）
            source: 数据源 ('akshare', 'tushare')
        
        Returns:
            pandas.DataFrame: 股票数据
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self.get_cache_key(symbol, start_date, end_date, 'stock')
        
        # 尝试从缓存加载
        cached_data = self.load_from_cache(cache_file)
        if cached_data is not None:
            print(f"✅ 从缓存加载股票数据: {symbol}")
            return cached_data
        
        print(f"📈 获取股票数据: {symbol} ({start_date} 到 {end_date})")
        
        try:
            if source == 'akshare':
                # 使用AkShare获取A股数据
                df = ak.stock_zh_a_hist(symbol=symbol, period="daily", 
                                      start_date=start_date, end_date=end_date)
                
                # 标准化列名
                df = df.rename(columns={
                    '日期': 'date',
                    '开盘': 'open',
                    '收盘': 'close',
                    '最高': 'high',
                    '最低': 'low',
                    '成交量': 'volume',
                    '成交额': 'amount',
                    '振幅': 'amplitude',
                    '涨跌幅': 'pct_change',
                    '涨跌额': 'change',
                    '换手率': 'turnover'
                })
                
            elif source == 'tushare':
                # 使用Tushare获取数据
                df = ts.pro_bar(ts_code=f"{symbol}.SZ" if symbol.startswith('0') else f"{symbol}.SH",
                               start_date=start_date, end_date=end_date)
                df = df.rename(columns={'trade_date': 'date'})
                
            else:
                raise ValueError(f"不支持的数据源: {source}")
            
            # 数据预处理
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').sort_index()
            
            # 保存到缓存
            self.save_to_cache(df, cache_file)
            
            print(f"✅ 成功获取股票数据: {symbol}, 共{len(df)}条记录")
            return df
            
        except Exception as e:
            print(f"❌ 获取股票数据失败: {e}")
            return None
    
    def get_index_data(self, symbol, start_date='2020-01-01', end_date=None):
        """
        获取指数数据
        
        Args:
            symbol: 指数代码（如 'sh000300'）
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            pandas.DataFrame: 指数数据
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self.get_cache_key(symbol, start_date, end_date, 'index')
        
        # 尝试从缓存加载
        cached_data = self.load_from_cache(cache_file)
        if cached_data is not None:
            print(f"✅ 从缓存加载指数数据: {symbol}")
            return cached_data
        
        print(f"📊 获取指数数据: {symbol} ({start_date} 到 {end_date})")
        
        try:
            # 使用AkShare获取指数数据
            df = ak.stock_zh_index_daily(symbol=symbol)
            
            # 标准化列名
            df = df.rename(columns={
                'date': 'date',
                'open': 'open',
                'close': 'close',
                'high': 'high',
                'low': 'low',
                'volume': 'volume'
            })
            
            # 过滤日期范围
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').sort_index()
            df = df.loc[start_date:end_date]
            
            # 保存到缓存
            self.save_to_cache(df, cache_file)
            
            print(f"✅ 成功获取指数数据: {symbol}, 共{len(df)}条记录")
            return df
            
        except Exception as e:
            print(f"❌ 获取指数数据失败: {e}")
            return None
    
    def get_futures_data(self, symbol, start_date='2020-01-01', end_date=None):
        """
        获取期货数据
        
        Args:
            symbol: 期货代码（如 'RB'）
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            pandas.DataFrame: 期货数据
        """
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        cache_file = self.get_cache_key(symbol, start_date, end_date, 'futures')
        
        # 尝试从缓存加载
        cached_data = self.load_from_cache(cache_file)
        if cached_data is not None:
            print(f"✅ 从缓存加载期货数据: {symbol}")
            return cached_data
        
        print(f"📈 获取期货数据: {symbol} ({start_date} 到 {end_date})")
        
        try:
            # 使用AkShare获取期货数据
            df = ak.futures_main_sina(symbol=symbol)
            
            # 标准化列名
            df = df.rename(columns={
                'date': 'date',
                'open': 'open',
                'close': 'close',
                'high': 'high',
                'low': 'low',
                'volume': 'volume',
                '持仓量': 'open_interest'
            })
            
            # 数据预处理
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').sort_index()
            df = df.loc[start_date:end_date]
            
            # 保存到缓存
            self.save_to_cache(df, cache_file)
            
            print(f"✅ 成功获取期货数据: {symbol}, 共{len(df)}条记录")
            return df
            
        except Exception as e:
            print(f"❌ 获取期货数据失败: {e}")
            return None
    
    def get_market_data(self, symbols, start_date='2020-01-01', end_date=None, data_type='stock'):
        """
        批量获取市场数据
        
        Args:
            symbols: 标的代码列表
            start_date: 开始日期
            end_date: 结束日期
            data_type: 数据类型 ('stock', 'index', 'futures')
        
        Returns:
            dict: 包含各标的数据的字典
        """
        data_dict = {}
        
        for symbol in symbols:
            if data_type == 'stock':
                data = self.get_stock_data(symbol, start_date, end_date)
            elif data_type == 'index':
                data = self.get_index_data(symbol, start_date, end_date)
            elif data_type == 'futures':
                data = self.get_futures_data(symbol, start_date, end_date)
            else:
                raise ValueError(f"不支持的数据类型: {data_type}")
            
            if data is not None:
                data_dict[symbol] = data
        
        return data_dict
    
    def get_financial_data(self, symbol, indicators=None):
        """
        获取财务数据
        
        Args:
            symbol: 股票代码
            indicators: 财务指标列表
        
        Returns:
            pandas.DataFrame: 财务数据
        """
        if indicators is None:
            indicators = ['basic_eps', 'net_profit', 'total_assets', 'total_liabilities']
        
        print(f"📊 获取财务数据: {symbol}")
        
        try:
            # 使用Tushare获取财务数据
            df = self.tushare_pro.fina_indicator(ts_code=f"{symbol}.SZ" if symbol.startswith('0') else f"{symbol}.SH")
            
            # 选择需要的指标
            df = df[['end_date'] + indicators]
            df['end_date'] = pd.to_datetime(df['end_date'])
            df = df.set_index('end_date').sort_index()
            
            print(f"✅ 成功获取财务数据: {symbol}")
            return df
            
        except Exception as e:
            print(f"❌ 获取财务数据失败: {e}")
            return None


# 使用示例
if __name__ == "__main__":
    # 创建数据获取器实例
    fetcher = DataFetcher()
    
    # 获取沪深300指数数据
    csi300_data = fetcher.get_index_data('sh000300', '2023-01-01', '2023-12-31')
    if csi300_data is not None:
        print(f"沪深300数据维度: {csi300_data.shape}")
        print(csi300_data.head())
    
    # 获取多只股票数据
    stock_symbols = ['000001', '600000', '000858']
    stock_data = fetcher.get_market_data(stock_symbols, '2023-01-01', '2023-12-31', 'stock')
    
    for symbol, data in stock_data.items():
        print(f"{symbol}: {data.shape}")
    
    print("✅ 数据获取工具测试完成")