"""
策略回测框架
提供统一的回测接口，支持多种回测引擎
"""

import pandas as pd
import numpy as np
import backtrader as bt
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import json

class BacktestEngine:
    """
    回测引擎类
    统一管理回测参数、策略执行和结果分析
    """
    
    def __init__(self, initial_cash: float = 100000.0, commission: float = 0.001):
        """
        初始化回测引擎
        
        Args:
            initial_cash: 初始资金
            commission: 交易手续费率
        """
        self.initial_cash = initial_cash
        self.commission = commission
        self.results = {}
        
    def run_backtest(self, 
                    data: pd.DataFrame,
                    strategy_class: bt.Strategy,
                    strategy_params: Dict[str, Any] = None,
                    fromdate: Optional[datetime] = None,
                    todate: Optional[datetime] = None) -> Dict[str, Any]:
        """
        运行回测
        
        Args:
            data: 历史数据
            strategy_class: 策略类
            strategy_params: 策略参数
            fromdate: 开始日期
            todate: 结束日期
            
        Returns:
            回测结果字典
        """
        # 创建回测引擎
        cerebro = bt.Cerebro()
        
        # 设置初始资金
        cerebro.broker.setcash(self.initial_cash)
        
        # 设置手续费
        cerebro.broker.setcommission(commission=self.commission)
        
        # 添加数据
        data_feed = self._prepare_data(data, fromdate, todate)
        cerebro.adddata(data_feed)
        
        # 添加策略
        if strategy_params:
            cerebro.addstrategy(strategy_class, **strategy_params)
        else:
            cerebro.addstrategy(strategy_class)
        
        # 添加分析器
        cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
        
        # 运行回测
        print(f"运行回测: {strategy_class.__name__}")
        print(f"初始资金: {self.initial_cash}")
        print(f"手续费率: {self.commission}")
        
        results = cerebro.run()
        
        # 提取结果
        self.results = self._extract_results(results[0], cerebro)
        
        return self.results
    
    def _prepare_data(self, 
                     data: pd.DataFrame, 
                     fromdate: Optional[datetime], 
                     todate: Optional[datetime]) -> bt.feeds.PandasData:
        """准备数据格式"""
        
        # 确保数据格式正确
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        for col in required_cols:
            if col not in data.columns:
                raise ValueError(f"缺少必要列: {col}")
        
        # 创建数据源
        data_feed = bt.feeds.PandasData(
            dataname=data,
            fromdate=fromdate,
            todate=todate
        )
        
        return data_feed
    
    def _extract_results(self, strategy: bt.Strategy, cerebro: bt.Cerebro) -> Dict[str, Any]:
        """提取回测结果"""
        
        # 获取最终价值
        final_value = cerebro.broker.getvalue()
        
        # 获取分析器结果
        sharpe_ratio = strategy.analyzers.sharpe.get_analysis()
        drawdown = strategy.analyzers.drawdown.get_analysis()
        returns = strategy.analyzers.returns.get_analysis()
        trades = strategy.analyzers.trades.get_analysis()
        
        # 计算收益率
        total_return = (final_value - self.initial_cash) / self.initial_cash * 100
        
        # 构建结果字典
        results = {
            'initial_cash': self.initial_cash,
            'final_value': final_value,
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio.get('sharperatio', 0),
            'max_drawdown': drawdown.get('max', {}).get('drawdown', 0),
            'trades_total': trades.get('total', {}).get('total', 0),
            'trades_won': trades.get('won', {}).get('total', 0),
            'trades_lost': trades.get('lost', {}).get('total', 0),
            'win_rate': trades.get('won', {}).get('total', 0) / max(trades.get('total', {}).get('total', 1), 1) * 100
        }
        
        return results
    
    def print_results(self):
        """打印回测结果"""
        if not self.results:
            print("尚未运行回测")
            return
            
        print("\n" + "="*50)
        print("回测结果报告")
        print("="*50)
        
        print(f"初始资金: {self.results['initial_cash']:,.2f}")
        print(f"最终价值: {self.results['final_value']:,.2f}")
        print(f"总收益率: {self.results['total_return']:.2f}%")
        print(f"夏普比率: {self.results['sharpe_ratio']:.3f}")
        print(f"最大回撤: {self.results['max_drawdown']:.2f}%")
        print(f"总交易次数: {self.results['trades_total']}")
        print(f"盈利交易: {self.results['trades_won']}")
        print(f"亏损交易: {self.results['trades_lost']}")
        print(f"胜率: {self.results['win_rate']:.2f}%")
        print("="*50)

class ParameterOptimizer:
    """
    参数优化器
    支持策略参数的网格搜索和优化
    """
    
    def __init__(self, engine: BacktestEngine):
        self.engine = engine
        self.optimization_results = []
    
    def grid_search(self,
                   data: pd.DataFrame,
                   strategy_class: bt.Strategy,
                   param_grid: Dict[str, List[Any]]) -> pd.DataFrame:
        """
        网格搜索参数优化
        
        Args:
            data: 历史数据
            strategy_class: 策略类
            param_grid: 参数网格
            
        Returns:
            优化结果DataFrame
        """
        
        # 生成参数组合
        param_combinations = self._generate_param_combinations(param_grid)
        
        print(f"开始参数优化，共 {len(param_combinations)} 种组合")
        
        results = []
        for i, params in enumerate(param_combinations):
            print(f"测试组合 {i+1}/{len(param_combinations)}: {params}")
            
            try:
                # 运行回测
                result = self.engine.run_backtest(data, strategy_class, params)
                
                # 添加参数信息
                result.update(params)
                result['combination_id'] = i + 1
                
                results.append(result)
                
            except Exception as e:
                print(f"组合 {params} 测试失败: {e}")
        
        # 转换为DataFrame
        results_df = pd.DataFrame(results)
        
        # 按收益率排序
        results_df = results_df.sort_values('total_return', ascending=False)
        
        self.optimization_results = results_df
        return results_df
    
    def _generate_param_combinations(self, param_grid: Dict[str, List[Any]]) -> List[Dict[str, Any]]:
        """生成参数组合"""
        from itertools import product
        
        keys = list(param_grid.keys())
        values = list(param_grid.values())
        
        combinations = []
        for combination in product(*values):
            param_dict = dict(zip(keys, combination))
            combinations.append(param_dict)
        
        return combinations
    
    def get_best_params(self, metric: str = 'total_return') -> Dict[str, Any]:
        """获取最优参数"""
        if self.optimization_results.empty:
            return {}
        
        best_row = self.optimization_results.iloc[0]
        best_params = {k: v for k, v in best_row.items() 
                      if k not in ['initial_cash', 'final_value', 'total_return', 
                                 'sharpe_ratio', 'max_drawdown', 'trades_total',
                                 'trades_won', 'trades_lost', 'win_rate', 'combination_id']}
        
        return best_params

def quick_backtest(data: pd.DataFrame, 
                  strategy_class: bt.Strategy,
                  initial_cash: float = 100000.0,
                  commission: float = 0.001) -> Dict[str, Any]:
    """
    快速回测函数
    
    Args:
        data: 历史数据
        strategy_class: 策略类
        initial_cash: 初始资金
        commission: 手续费率
        
    Returns:
        回测结果
    """
    engine = BacktestEngine(initial_cash, commission)
    results = engine.run_backtest(data, strategy_class)
    engine.print_results()
    
    return results

if __name__ == "__main__":
    # 测试代码
    print("回测引擎模块加载成功！")
    print("使用方法：")
    print("1. 导入模块: from backtest_engine import BacktestEngine")
    print("2. 创建引擎: engine = BacktestEngine()")
    print("3. 运行回测: results = engine.run_backtest(data, strategy)")
    print("4. 查看结果: engine.print_results()")