"""
技术指标计算模块
提供常用的技术指标计算函数，支持向量化运算
"""

import pandas as pd
import numpy as np
from typing import Union, Optional, List

class TechnicalIndicators:
    """
    技术指标计算类
    """
    
    def __init__(self, data: pd.DataFrame):
        """
        初始化指标计算器
        
        Args:
            data: 包含OHLCV数据的DataFrame
        """
        self.data = data.copy()
        self._validate_data()
    
    def _validate_data(self):
        """验证数据格式"""
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        for col in required_cols:
            if col not in self.data.columns:
                raise ValueError(f"缺少必要列: {col}")
    
    def sma(self, period: int = 14, column: str = 'close') -> pd.Series:
        """简单移动平均线"""
        return self.data[column].rolling(window=period).mean()
    
    def ema(self, period: int = 14, column: str = 'close') -> pd.Series:
        """指数移动平均线"""
        return self.data[column].ewm(span=period).mean()
    
    def rsi(self, period: int = 14, column: str = 'close') -> pd.Series:
        """相对强弱指数"""
        delta = self.data[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def macd(self, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> pd.DataFrame:
        """MACD指标"""
        ema_fast = self.data['close'].ewm(span=fast_period, adjust=False).mean()
        ema_slow = self.data['close'].ewm(span=slow_period, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return pd.DataFrame({
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        })
    
    def bollinger_bands(self, period: int = 20, std_dev: float = 2) -> pd.DataFrame:
        """布林带"""
        sma = self.data['close'].rolling(window=period).mean()
        std = self.data['close'].rolling(window=period).std()
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return pd.DataFrame({
            'upper': upper_band,
            'middle': sma,
            'lower': lower_band
        })
    
    def stochastic(self, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
        """随机指标"""
        low_min = self.data['low'].rolling(window=k_period).min()
        high_max = self.data['high'].rolling(window=k_period).max()
        
        k_line = 100 * ((self.data['close'] - low_min) / (high_max - low_min))
        d_line = k_line.rolling(window=d_period).mean()
        
        return pd.DataFrame({
            'k': k_line,
            'd': d_line
        })
    
    def atr(self, period: int = 14) -> pd.Series:
        """平均真实波幅"""
        high_low = self.data['high'] - self.data['low']
        high_close_prev = abs(self.data['high'] - self.data['close'].shift())
        low_close_prev = abs(self.data['low'] - self.data['close'].shift())
        
        true_range = pd.DataFrame({
            'hl': high_low,
            'hc': high_close_prev,
            'lc': low_close_prev
        }).max(axis=1)
        
        return true_range.rolling(window=period).mean()
    
    def adx(self, period: int = 14) -> pd.DataFrame:
        """平均趋向指数"""
        # 计算方向移动
        plus_dm = self.data['high'].diff()
        minus_dm = -self.data['low'].diff()
        
        plus_dm = plus_dm.where(plus_dm > 0, 0)
        minus_dm = minus_dm.where(minus_dm > 0, 0)
        
        # 计算真实波幅
        tr = self.atr(period)
        
        # 计算+DI和-DI
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / tr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / tr)
        
        # 计算DX和ADX
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        
        return pd.DataFrame({
            'plus_di': plus_di,
            'minus_di': minus_di,
            'adx': adx
        })
    
    def volume_profile(self, price_bins: int = 20) -> pd.DataFrame:
        """成交量分布图"""
        # 计算价格区间
        price_min = self.data['low'].min()
        price_max = self.data['high'].max()
        price_range = np.linspace(price_min, price_max, price_bins)
        
        profile_data = []
        for i in range(len(price_range) - 1):
            lower_bound = price_range[i]
            upper_bound = price_range[i + 1]
            
            # 计算该价格区间的成交量
            volume_in_bin = self.data[
                (self.data['close'] >= lower_bound) & 
                (self.data['close'] < upper_bound)
            ]['volume'].sum()
            
            profile_data.append({
                'price_range': f"{lower_bound:.2f}-{upper_bound:.2f}",
                'volume': volume_in_bin
            })
        
        return pd.DataFrame(profile_data)

def calculate_all_indicators(data: pd.DataFrame, indicators: List[str] = None) -> pd.DataFrame:
    """
    计算所有技术指标
    
    Args:
        data: 输入数据
        indicators: 要计算的指标列表，None表示计算所有指标
    
    Returns:
        包含所有技术指标的DataFrame
    """
    ti = TechnicalIndicators(data)
    
    if indicators is None:
        indicators = ['sma', 'ema', 'rsi', 'macd', 'bollinger_bands', 'stochastic', 'atr', 'adx']
    
    result = data.copy()
    
    for indicator in indicators:
        if indicator == 'sma':
            sma_5 = ti.sma(5)
            sma_20 = ti.sma(20)
            result['sma_5'] = sma_5
            result['sma_20'] = sma_20
            
        elif indicator == 'ema':
            ema_12 = ti.ema(12)
            ema_26 = ti.ema(26)
            result['ema_12'] = ema_12
            result['ema_26'] = ema_26
            
        elif indicator == 'rsi':
            rsi_14 = ti.rsi(14)
            result['rsi_14'] = rsi_14
            
        elif indicator == 'macd':
            macd_df = ti.macd()
            result['macd'] = macd_df['macd']
            result['macd_signal'] = macd_df['signal']
            result['macd_histogram'] = macd_df['histogram']
            
        elif indicator == 'bollinger_bands':
            bb_df = ti.bollinger_bands()
            result['bb_upper'] = bb_df['upper']
            result['bb_middle'] = bb_df['middle']
            result['bb_lower'] = bb_df['lower']
            
        elif indicator == 'stochastic':
            stoch_df = ti.stochastic()
            result['stoch_k'] = stoch_df['k']
            result['stoch_d'] = stoch_df['d']
            
        elif indicator == 'atr':
            atr_14 = ti.atr(14)
            result['atr_14'] = atr_14
            
        elif indicator == 'adx':
            adx_df = ti.adx()
            result['adx'] = adx_df['adx']
    
    return result

if __name__ == "__main__":
    # 测试代码
    print("技术指标模块加载成功！")
    print("使用方法：")
    print("1. 导入模块: from technical_indicators import TechnicalIndicators")
    print("2. 创建实例: ti = TechnicalIndicators(data)")
    print("3. 计算指标: rsi = ti.rsi(14)")
    print("4. 批量计算: result = calculate_all_indicators(data)")