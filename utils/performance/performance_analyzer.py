"""
性能分析工具
提供详细的策略性能分析和报告生成
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class PerformanceAnalyzer:
    """
    性能分析器
    分析策略的各类性能指标
    """
    
    def __init__(self, returns_series: pd.Series, benchmark_returns: pd.Series = None):
        """
        初始化分析器
        
        Args:
            returns_series: 策略收益率序列
            benchmark_returns: 基准收益率序列
        """
        self.returns = returns_series.dropna()
        self.benchmark_returns = benchmark_returns.dropna() if benchmark_returns is not None else None
        
    def calculate_basic_metrics(self) -> Dict[str, float]:
        """计算基础性能指标"""
        
        # 总收益率
        total_return = (self.returns + 1).prod() - 1
        
        # 年化收益率
        annual_return = (1 + total_return) ** (252 / len(self.returns)) - 1
        
        # 年化波动率
        annual_volatility = self.returns.std() * np.sqrt(252)
        
        # 夏普比率
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # 最大回撤
        cumulative_returns = (1 + self.returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # 卡玛比率
        calmar_ratio = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # 索提诺比率
        negative_returns = self.returns[self.returns < 0]
        downside_volatility = negative_returns.std() * np.sqrt(252) if len(negative_returns) > 0 else 0
        sortino_ratio = annual_return / downside_volatility if downside_volatility > 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'sortino_ratio': sortino_ratio
        }
    
    def calculate_risk_metrics(self) -> Dict[str, float]:
        """计算风险指标"""
        
        # VaR (Value at Risk)
        var_95 = self.returns.quantile(0.05)
        var_99 = self.returns.quantile(0.01)
        
        # CVaR (Conditional VaR)
        cvar_95 = self.returns[self.returns <= var_95].mean()
        cvar_99 = self.returns[self.returns <= var_99].mean()
        
        # 偏度
        skewness = self.returns.skew()
        
        # 峰度
        kurtosis = self.returns.kurtosis()
        
        # 下行风险
        downside_returns = self.returns[self.returns < 0]
        downside_risk = downside_returns.std() if len(downside_returns) > 0 else 0
        
        return {
            'var_95': var_95,
            'var_99': var_99,
            'cvar_95': cvar_95,
            'cvar_99': cvar_99,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'downside_risk': downside_risk
        }
    
    def calculate_benchmark_metrics(self) -> Dict[str, float]:
        """计算基准相关指标"""
        
        if self.benchmark_returns is None:
            return {}
        
        # 相关性
        correlation = self.returns.corr(self.benchmark_returns)
        
        # 超额收益
        excess_returns = self.returns - self.benchmark_returns
        excess_return_total = (excess_returns + 1).prod() - 1
        
        # 信息比率
        tracking_error = excess_returns.std() * np.sqrt(252)
        information_ratio = excess_returns.mean() * 252 / tracking_error if tracking_error > 0 else 0
        
        # Alpha和Beta
        covariance = self.returns.cov(self.benchmark_returns)
        benchmark_variance = self.benchmark_returns.var()
        beta = covariance / benchmark_variance if benchmark_variance > 0 else 0
        
        alpha = self.returns.mean() * 252 - beta * self.benchmark_returns.mean() * 252
        
        return {
            'correlation': correlation,
            'excess_return': excess_return_total,
            'information_ratio': information_ratio,
            'alpha': alpha,
            'beta': beta,
            'tracking_error': tracking_error
        }
    
    def generate_performance_report(self) -> pd.DataFrame:
        """生成完整的性能报告"""
        
        basic_metrics = self.calculate_basic_metrics()
        risk_metrics = self.calculate_risk_metrics()
        benchmark_metrics = self.calculate_benchmark_metrics()
        
        # 合并所有指标
        all_metrics = {**basic_metrics, **risk_metrics, **benchmark_metrics}
        
        # 转换为DataFrame
        report_df = pd.DataFrame.from_dict(all_metrics, orient='index', columns=['Value'])
        
        # 格式化数值
        report_df['Value'] = report_df['Value'].apply(lambda x: f"{x:.4f}" if isinstance(x, (int, float)) else str(x))
        
        return report_df
    
    def plot_performance(self, figsize: tuple = (12, 8)):
        """绘制性能图表"""
        
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('策略性能分析', fontsize=16)
        
        # 1. 累计收益率曲线
        cumulative_returns = (1 + self.returns).cumprod()
        axes[0, 0].plot(cumulative_returns.index, cumulative_returns, label='策略')
        
        if self.benchmark_returns is not None:
            benchmark_cumulative = (1 + self.benchmark_returns).cumprod()
            axes[0, 0].plot(benchmark_cumulative.index, benchmark_cumulative, label='基准', alpha=0.7)
        
        axes[0, 0].set_title('累计收益率')
        axes[0, 0].set_ylabel('累计收益率')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. 回撤曲线
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        axes[0, 1].fill_between(drawdown.index, drawdown, 0, alpha=0.3, color='red')
        axes[0, 1].plot(drawdown.index, drawdown, color='red')
        axes[0, 1].set_title('回撤曲线')
        axes[0, 1].set_ylabel('回撤率')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. 收益率分布
        axes[1, 0].hist(self.returns, bins=50, alpha=0.7, density=True)
        axes[1, 0].axvline(self.returns.mean(), color='red', linestyle='--', label=f'均值: {self.returns.mean():.4f}')
        axes[1, 0].set_title('收益率分布')
        axes[1, 0].set_xlabel('日收益率')
        axes[1, 0].set_ylabel('密度')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. 月度收益率热力图
        monthly_returns = self.returns.resample('M').apply(lambda x: (1 + x).prod() - 1)
        monthly_matrix = pd.DataFrame({
            'year': monthly_returns.index.year,
            'month': monthly_returns.index.month,
            'return': monthly_returns
        })
        
        pivot_table = monthly_matrix.pivot('month', 'year', 'return')
        sns.heatmap(pivot_table, annot=True, fmt='.2%', cmap='RdYlGn', 
                   center=0, ax=axes[1, 1])
        axes[1, 1].set_title('月度收益率热力图')
        
        plt.tight_layout()
        plt.show()
        
        return fig

class TradeAnalyzer:
    """
    交易分析器
    分析交易记录和交易行为
    """
    
    def __init__(self, trades_data: pd.DataFrame):
        """
        初始化交易分析器
        
        Args:
            trades_data: 交易记录DataFrame
        """
        self.trades = trades_data
    
    def analyze_trades(self) -> Dict[str, Any]:
        """分析交易记录"""
        
        if self.trades.empty:
            return {}
        
        # 基础统计
        total_trades = len(self.trades)
        winning_trades = len(self.trades[self.trades['pnl'] > 0])
        losing_trades = len(self.trades[self.trades['pnl'] < 0])
        
        # 胜率
        win_rate = winning_trades / total_trades * 100 if total_trades > 0 else 0
        
        # 盈亏比
        avg_win = self.trades[self.trades['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = abs(self.trades[self.trades['pnl'] < 0]['pnl'].mean()) if losing_trades > 0 else 0
        profit_factor = avg_win / avg_loss if avg_loss > 0 else float('inf')
        
        # 最大单笔盈利/亏损
        max_profit = self.trades['pnl'].max()
        max_loss = self.trades['pnl'].min()
        
        # 平均持仓时间
        if 'duration' in self.trades.columns:
            avg_duration = self.trades['duration'].mean()
        else:
            avg_duration = 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'max_profit': max_profit,
            'max_loss': max_loss,
            'avg_duration': avg_duration
        }
    
    def plot_trade_analysis(self, figsize: tuple = (12, 10)):
        """绘制交易分析图表"""
        
        if self.trades.empty:
            print("没有交易数据可分析")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('交易分析', fontsize=16)
        
        # 1. 盈亏分布
        axes[0, 0].hist(self.trades['pnl'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        axes[0, 0].axvline(0, color='red', linestyle='--', label='盈亏平衡线')
        axes[0, 0].set_title('盈亏分布')
        axes[0, 0].set_xlabel('盈亏金额')
        axes[0, 0].set_ylabel('交易次数')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. 累计盈亏曲线
        cumulative_pnl = self.trades['pnl'].cumsum()
        axes[0, 1].plot(cumulative_pnl.index, cumulative_pnl, color='green')
        axes[0, 1].set_title('累计盈亏曲线')
        axes[0, 1].set_xlabel('交易序号')
        axes[0, 1].set_ylabel('累计盈亏')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. 单笔盈亏散点图
        axes[1, 0].scatter(range(len(self.trades)), self.trades['pnl'], 
                          c=self.trades['pnl'] > 0, cmap='RdYlGn', alpha=0.6)
        axes[1, 0].axhline(y=0, color='red', linestyle='--')
        axes[1, 0].set_title('单笔交易盈亏')
        axes[1, 0].set_xlabel('交易序号')
        axes[1, 0].set_ylabel('盈亏金额')
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. 交易时间分布（如果有时间数据）
        if 'entry_time' in self.trades.columns:
            # 这里可以添加交易时间的分析
            axes[1, 1].text(0.5, 0.5, '交易时间分析', ha='center', va='center', 
                          transform=axes[1, 1].transAxes, fontsize=12)
        else:
            axes[1, 1].text(0.5, 0.5, '无时间数据', ha='center', va='center', 
                          transform=axes[1, 1].transAxes, fontsize=12)
        
        axes[1, 1].set_title('交易时间分布')
        
        plt.tight_layout()
        plt.show()
        
        return fig

def quick_performance_analysis(returns_series: pd.Series, 
                              benchmark_returns: pd.Series = None) -> Dict[str, Any]:
    """
    快速性能分析
    
    Args:
        returns_series: 收益率序列
        benchmark_returns: 基准收益率序列
        
    Returns:
        性能分析结果
    """
    analyzer = PerformanceAnalyzer(returns_series, benchmark_returns)
    
    basic_metrics = analyzer.calculate_basic_metrics()
    risk_metrics = analyzer.calculate_risk_metrics()
    benchmark_metrics = analyzer.calculate_benchmark_metrics()
    
    return {
        'basic_metrics': basic_metrics,
        'risk_metrics': risk_metrics,
        'benchmark_metrics': benchmark_metrics
    }

if __name__ == "__main__":
    # 测试代码
    print("性能分析工具加载成功！")
    print("使用方法：")
    print("1. 导入模块: from performance_analyzer import PerformanceAnalyzer")
    print("2. 创建分析器: analyzer = PerformanceAnalyzer(returns)")
    print("3. 计算指标: metrics = analyzer.calculate_basic_metrics()")
    print("4. 生成报告: report = analyzer.generate_performance_report()")
    print("5. 绘制图表: analyzer.plot_performance()")