"""
RSI动量策略示例
基于RSI指标的超买超卖信号进行交易
"""

import backtrader as bt
import pandas as pd
import numpy as np
from typing import Dict, Any


class RSI_Momentum_Strategy(bt.Strategy):
    """
    RSI动量策略
    在RSI超卖时买入，超买时卖出
    """
    
    params = (
        ('rsi_period', 14),      # RSI计算周期
        ('oversold', 30),        # 超卖阈值
        ('overbought', 70),      # 超买阈值
        ('position_size', 0.1),  # 仓位大小
    )
    
    def __init__(self):
        """初始化策略"""
        # 添加RSI指标
        self.rsi = bt.indicators.RSI(
            self.data.close, 
            period=self.params.rsi_period
        )
        
        # 跟踪交易状态
        self.order = None
        self.buy_price = None
        self.bar_executed = 0
        
    def notify_order(self, order):
        """订单状态通知"""
        if order.status in [order.Submitted, order.Accepted]:
            return
            
        if order.status in [order.Completed]:
            if order.isbuy():
                self.buy_price = order.executed.price
                print(f'买入执行: 价格={order.executed.price:.2f}, 成本={order.executed.value:.2f}, 佣金={order.executed.comm:.2f}')
            elif order.issell():
                print(f'卖出执行: 价格={order.executed.price:.2f}, 成本={order.executed.value:.2f}, 佣金={order.executed.comm:.2f}')
                
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            print('订单取消/保证金不足/拒绝')
            
        self.order = None
        
    def next(self):
        """每个交易日执行"""
        # 如果有未完成订单，不执行新操作
        if self.order:
            return
            
        # 检查是否有持仓
        if not self.position:
            # 没有持仓，检查买入信号
            if self.rsi < self.params.oversold:
                # RSI超卖，买入信号
                size = int(self.broker.getcash() * self.params.position_size / self.data.close[0])
                if size > 0:
                    self.order = self.buy(size=size)
                    print(f'RSI={self.rsi[0]:.2f}, 触发超卖买入信号')
                    
        else:
            # 有持仓，检查卖出信号
            if self.rsi > self.params.overbought:
                # RSI超买，卖出信号
                self.order = self.sell(size=self.position.size)
                print(f'RSI={self.rsi[0]:.2f}, 触发超买卖出信号')
                
            # 止损保护
            elif self.data.close[0] < self.buy_price * 0.95:  # 5%止损
                self.order = self.sell(size=self.position.size)
                print(f'价格下跌超过5%，触发止损')


def optimize_rsi_strategy(data: pd.DataFrame, cash: float = 100000) -> Dict[str, Any]:
    """
    RSI策略参数优化
    
    Args:
        data: 价格数据
        cash: 初始资金
        
    Returns:
        最佳参数和回测结果
    """
    cerebro = bt.Cerebro()
    
    # 添加数据
    data_feed = bt.feeds.PandasData(dataname=data)
    cerebro.adddata(data_feed)
    
    # 设置初始资金
    cerebro.broker.setcash(cash)
    cerebro.broker.setcommission(commission=0.001)  # 0.1%手续费
    
    # 参数优化范围
    rsi_periods = [10, 14, 21]
    oversold_levels = [25, 30, 35]
    overbought_levels = [65, 70, 75]
    
    # 网格搜索优化
    cerebro.optstrategy(
        RSI_Momentum_Strategy,
        rsi_period=rsi_periods,
        oversold=oversold_levels,
        overbought=overbought_levels
    )
    
    # 添加分析器
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
    
    # 运行优化
    print('开始RSI策略参数优化...')
    optimized_runs = cerebro.run()
    
    # 分析优化结果
    best_sharpe = -999
    best_params = {}
    best_results = {}
    
    for run in optimized_runs:
        for strat in run:
            sharpe = strat.analyzers.sharpe.get_analysis()
            drawdown = strat.analyzers.drawdown.get_analysis()
            returns = strat.analyzers.returns.get_analysis()
            
            if 'sharperatio' in sharpe and sharpe['sharperatio'] > best_sharpe:
                best_sharpe = sharpe['sharperatio']
                best_params = {
                    'rsi_period': strat.params.rsi_period,
                    'oversold': strat.params.oversold,
                    'overbought': strat.params.overbought
                }
                best_results = {
                    'sharpe_ratio': sharpe.get('sharperatio', 0),
                    'max_drawdown': drawdown.get('max', {}).get('drawdown', 0),
                    'total_return': returns.get('rtot', 0)
                }
    
    return {
        'best_params': best_params,
        'best_results': best_results,
        'all_runs': len(optimized_runs)
    }


if __name__ == "__main__":
    # 示例使用
    print("RSI动量策略示例")
    print("=" * 50)
    
    # 创建测试数据
    dates = pd.date_range('2024-01-01', periods=1000)
    test_data = pd.DataFrame({
        'open': np.random.randn(1000).cumsum() + 100,
        'high': np.random.randn(1000).cumsum() + 105,
        'low': np.random.randn(1000).cumsum() + 95,
        'close': np.random.randn(1000).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 1000)
    }, index=dates)
    
    # 测试策略
    cerebro = bt.Cerebro()
    data_feed = bt.feeds.PandasData(dataname=test_data)
    cerebro.adddata(data_feed)
    cerebro.addstrategy(RSI_Momentum_Strategy)
    cerebro.broker.setcash(100000)
    
    print('策略回测中...')
    results = cerebro.run()
    
    # 获取回测结果
    strat = results[0]
    final_value = cerebro.broker.getvalue()
    print(f'最终账户价值: {final_value:.2f}')
    
    # 绘制图表（可选）
    # cerebro.plot()