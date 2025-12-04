"""
多因子模型框架
提供多因子模型构建、测试和优化功能
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score, mean_squared_error
import statsmodels.api as sm
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

class MultiFactorModel:
    """
    多因子模型类
    支持因子挖掘、模型构建和回测
    """
    
    def __init__(self):
        """初始化多因子模型"""
        self.factors = {}
        self.model = None
        self.scaler = StandardScaler()
        self.results = {}
        
    def add_factor(self, name: str, factor_data: pd.Series, description: str = ""):
        """
        添加因子
        
        Args:
            name: 因子名称
            factor_data: 因子数据
            description: 因子描述
        """
        self.factors[name] = {
            'data': factor_data,
            'description': description
        }
    
    def calculate_common_factors(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        计算常见因子
        
        Args:
            data: 包含价格和基本面数据的DataFrame
            
        Returns:
            因子数据DataFrame
        """
        
        factors_df = pd.DataFrame(index=data.index)
        
        # 1. 技术因子
        # 动量因子
        factors_df['momentum_1m'] = data['close'].pct_change(21)  # 1个月动量
        factors_df['momentum_3m'] = data['close'].pct_change(63)  # 3个月动量
        factors_df['momentum_12m'] = data['close'].pct_change(252)  # 12个月动量
        
        # 波动率因子
        factors_df['volatility_1m'] = data['close'].pct_change().rolling(21).std()
        factors_df['volatility_3m'] = data['close'].pct_change().rolling(63).std()
        
        # 流动性因子（基于成交量）
        factors_df['volume_ratio'] = data['volume'] / data['volume'].rolling(21).mean()
        
        # 2. 价值因子（如果有基本面数据）
        if 'pe_ratio' in data.columns:
            factors_df['pe_ratio'] = data['pe_ratio']
        if 'pb_ratio' in data.columns:
            factors_df['pb_ratio'] = data['pb_ratio']
        
        # 3. 技术指标因子
        # RSI因子
        delta = data['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        factors_df['rsi'] = 100 - (100 / (1 + rs))
        
        # MACD因子
        ema_12 = data['close'].ewm(span=12).mean()
        ema_26 = data['close'].ewm(span=26).mean()
        factors_df['macd'] = ema_12 - ema_26
        
        # 布林带因子
        sma_20 = data['close'].rolling(20).mean()
        std_20 = data['close'].rolling(20).std()
        factors_df['bollinger_position'] = (data['close'] - sma_20) / (2 * std_20)
        
        return factors_df.dropna()
    
    def build_model(self, 
                   factors_data: pd.DataFrame, 
                   target_returns: pd.Series,
                   model_type: str = 'linear',
                   test_size: float = 0.3) -> Dict[str, Any]:
        """
        构建多因子模型
        
        Args:
            factors_data: 因子数据
            target_returns: 目标收益率
            model_type: 模型类型 ('linear', 'ridge')
            test_size: 测试集比例
            
        Returns:
            模型结果字典
        """
        
        # 数据预处理
        X = factors_data.values
        y = target_returns.values
        
        # 划分训练测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # 标准化特征
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # 选择模型
        if model_type == 'linear':
            model = LinearRegression()
        elif model_type == 'ridge':
            model = Ridge(alpha=1.0)
        else:
            raise ValueError(f"不支持的模型类型: {model_type}")
        
        # 训练模型
        model.fit(X_train_scaled, y_train)
        
        # 预测
        y_pred_train = model.predict(X_train_scaled)
        y_pred_test = model.predict(X_test_scaled)
        
        # 评估模型
        train_r2 = r2_score(y_train, y_pred_train)
        test_r2 = r2_score(y_test, y_pred_test)
        train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
        
        # 因子重要性
        feature_importance = pd.DataFrame({
            'factor': factors_data.columns,
            'coefficient': model.coef_,
            'importance': np.abs(model.coef_)
        }).sort_values('importance', ascending=False)
        
        # 统计模型（用于显著性检验）
        X_with_const = sm.add_constant(X_train_scaled)
        stats_model = sm.OLS(y_train, X_with_const).fit()
        
        self.model = model
        self.results = {
            'model_type': model_type,
            'train_r2': train_r2,
            'test_r2': test_r2,
            'train_rmse': train_rmse,
            'test_rmse': test_rmse,
            'feature_importance': feature_importance,
            'stats_summary': stats_model.summary(),
            'coefficients': dict(zip(factors_data.columns, model.coef_)),
            'intercept': model.intercept_
        }
        
        return self.results
    
    def predict(self, factors_data: pd.DataFrame) -> pd.Series:
        """
        使用模型进行预测
        
        Args:
            factors_data: 因子数据
            
        Returns:
            预测收益率
        """
        
        if self.model is None:
            raise ValueError("请先训练模型")
        
        X_scaled = self.scaler.transform(factors_data.values)
        predictions = self.model.predict(X_scaled)
        
        return pd.Series(predictions, index=factors_data.index)
    
    def backtest_strategy(self,
                         factors_data: pd.DataFrame,
                         actual_returns: pd.Series,
                         rebalance_freq: str = 'M') -> Dict[str, Any]:
        """
        回测多因子策略
        
        Args:
            factors_data: 因子数据
            actual_returns: 实际收益率
            rebalance_freq: 再平衡频率
            
        Returns:
            回测结果
        """
        
        # 生成预测信号
        predictions = self.predict(factors_data)
        
        # 根据预测信号构建投资组合
        signals = pd.DataFrame({
            'prediction': predictions,
            'actual_return': actual_returns
        })
        
        # 按再平衡频率分组
        signals['period'] = signals.index.to_period(rebalance_freq)
        
        strategy_returns = []
        
        for period, group in signals.groupby('period'):
            # 根据预测值排序，选择前N个股票
            top_stocks = group.nlargest(10, 'prediction')  # 选择预测值最高的10只股票
            
            # 等权重投资
            period_return = top_stocks['actual_return'].mean()
            strategy_returns.append(period_return)
        
        strategy_returns = pd.Series(strategy_returns)
        
        # 计算策略性能
        total_return = (1 + strategy_returns).prod() - 1
        annual_return = (1 + total_return) ** (12 / len(strategy_returns)) - 1
        volatility = strategy_returns.std() * np.sqrt(12)
        sharpe_ratio = annual_return / volatility if volatility > 0 else 0
        
        # 与基准比较
        benchmark_return = (1 + actual_returns).prod() - 1
        excess_return = total_return - benchmark_return
        
        return {
            'strategy_returns': strategy_returns,
            'total_return': total_return,
            'annual_return': annual_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'excess_return': excess_return,
            'benchmark_return': benchmark_return
        }

class FactorAnalyzer:
    """
    因子分析器
    分析因子的有效性和稳定性
    """
    
    def __init__(self):
        """初始化因子分析器"""
        pass
    
    def analyze_factor_effectiveness(self, 
                                  factor_data: pd.Series, 
                                  future_returns: pd.Series,
                                  periods: List[int] = [1, 5, 21]) -> pd.DataFrame:
        """
        分析因子有效性
        
        Args:
            factor_data: 因子数据
            future_returns: 未来收益率
            periods: 预测周期列表
            
        Returns:
            因子有效性分析结果
        """
        
        results = []
        
        for period in periods:
            # 计算未来period期收益率
            future_return = future_returns.rolling(period).apply(
                lambda x: (1 + x).prod() - 1
            ).shift(-period)
            
            # 计算IC（信息系数）
            ic = factor_data.corr(future_return)
            
            # 计算Rank IC
            rank_ic = factor_data.rank().corr(future_return.rank())
            
            # 分位数分析
            factor_quantiles = pd.qcut(factor_data, 5, labels=False)
            quantile_returns = future_return.groupby(factor_quantiles).mean()
            
            # 多空收益
            long_short_return = quantile_returns.iloc[-1] - quantile_returns.iloc[0]
            
            results.append({
                'period': period,
                'ic': ic,
                'rank_ic': rank_ic,
                'long_short_return': long_short_return,
                'quantile_returns': quantile_returns.tolist()
            })
        
        return pd.DataFrame(results)
    
    def analyze_factor_stability(self, 
                              factor_data: pd.DataFrame,
                              rolling_window: int = 252) -> pd.DataFrame:
        """
        分析因子稳定性
        
        Args:
            factor_data: 多期因子数据
            rolling_window: 滚动窗口大小
            
        Returns:
            因子稳定性分析结果
        """
        
        stability_results = []
        
        for factor in factor_data.columns:
            # 滚动计算IC
            rolling_ic = []
            
            for i in range(rolling_window, len(factor_data)):
                window_data = factor_data.iloc[i-rolling_window:i]
                ic = window_data[factor].corr(window_data.index)  # 这里需要根据实际数据结构调整
                rolling_ic.append(ic)
            
            # 计算稳定性指标
            mean_ic = np.mean(rolling_ic)
            std_ic = np.std(rolling_ic)
            ir = mean_ic / std_ic if std_ic > 0 else 0
            hit_rate = np.mean(np.array(rolling_ic) > 0)
            
            stability_results.append({
                'factor': factor,
                'mean_ic': mean_ic,
                'std_ic': std_ic,
                'information_ratio': ir,
                'hit_rate': hit_rate
            })
        
        return pd.DataFrame(stability_results)

def quick_factor_analysis(data: pd.DataFrame, 
                        target_column: str = 'close') -> Dict[str, Any]:
    """
    快速因子分析
    
        Args:
            data: 包含价格和基本面数据的DataFrame
            target_column: 目标价格列
            
        Returns:
            因子分析结果
    """
    
    # 计算目标收益率
    returns = data[target_column].pct_change().dropna()
    
    # 计算常见因子
    model = MultiFactorModel()
    factors = model.calculate_common_factors(data)
    
    # 对齐数据
    common_index = factors.index.intersection(returns.index)
    factors_aligned = factors.loc[common_index]
    returns_aligned = returns.loc[common_index]
    
    # 构建模型
    results = model.build_model(factors_aligned, returns_aligned)
    
    return {
        'factors': factors_aligned,
        'model_results': results,
        'feature_importance': results['feature_importance']
    }

if __name__ == "__main__":
    # 测试代码
    print("多因子模型框架加载成功！")
    print("使用方法：")
    print("1. 导入模块: from multi_factor_model import MultiFactorModel")
    print("2. 创建模型: model = MultiFactorModel()")
    print("3. 计算因子: factors = model.calculate_common_factors(data)")
    print("4. 训练模型: results = model.build_model(factors, returns)")
    print("5. 进行预测: predictions = model.predict(new_factors)")