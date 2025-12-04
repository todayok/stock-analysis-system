"""
可视化分析组件
提供丰富的图表和可视化工具
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from matplotlib import gridspec
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Any, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class ChartPlotter:
    """
    图表绘制器
    提供多种金融数据可视化功能
    """
    
    def __init__(self, figsize: tuple = (12, 8)):
        """
        初始化图表绘制器
        
        Args:
            figsize: 图表尺寸
        """
        self.figsize = figsize
        
    def plot_ohlc(self, 
                 data: pd.DataFrame, 
                 title: str = "K线图",
                 volume: bool = True,
                 indicators: Dict[str, pd.Series] = None) -> plt.Figure:
        """
        绘制K线图
        
        Args:
            data: 包含OHLC数据的DataFrame
            title: 图表标题
            volume: 是否显示成交量
            indicators: 技术指标数据
            
        Returns:
            matplotlib图表对象
        """
        
        # 确定子图数量
        n_subplots = 1
        if volume:
            n_subplots += 1
        if indicators:
            n_subplots += len(indicators)
            
        fig = plt.figure(figsize=self.figsize)
        gs = gridspec.GridSpec(n_subplots, 1, height_ratios=[3] + [1] * (n_subplots - 1))
        
        # 主图 - K线图
        ax1 = plt.subplot(gs[0])
        
        # 绘制K线
        self._plot_candlestick(ax1, data)
        
        # 添加技术指标
        if indicators:
            for i, (name, indicator_data) in enumerate(indicators.items(), 1):
                ax_ind = plt.subplot(gs[i], sharex=ax1)
                ax_ind.plot(indicator_data.index, indicator_data.values, label=name)
                ax_ind.set_ylabel(name)
                ax_ind.legend()
                ax_ind.grid(True, alpha=0.3)
        
        # 成交量图
        if volume:
            ax_vol = plt.subplot(gs[-1], sharex=ax1)
            ax_vol.bar(data.index, data['volume'], color='lightblue', alpha=0.7)
            ax_vol.set_ylabel('成交量')
            ax_vol.grid(True, alpha=0.3)
        
        ax1.set_title(title)
        plt.tight_layout()
        
        return fig
    
    def _plot_candlestick(self, ax, data: pd.DataFrame):
        """绘制K线"""
        
        # 计算涨跌颜色
        colors = ['red' if close >= open else 'green' 
                 for close, open in zip(data['close'], data['open'])]
        
        # 绘制K线实体
        for i, (idx, row) in enumerate(data.iterrows()):
            # 实体
            height = abs(row['close'] - row['open'])
            bottom = min(row['close'], row['open'])
            
            ax.bar(idx, height, bottom=bottom, 
                   color=colors[i], width=0.6, alpha=0.7)
            
            # 上下影线
            ax.plot([idx, idx], [row['low'], row['high']], 
                   color=colors[i], linewidth=1)
        
        ax.set_ylabel('价格')
        ax.grid(True, alpha=0.3)
        
        # 格式化x轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        plt.xticks(rotation=45)
    
    def plot_technical_indicators(self, 
                                data: pd.DataFrame,
                                indicators_config: Dict[str, Dict] = None) -> plt.Figure:
        """
        绘制技术指标图表
        
        Args:
            data: 包含技术指标的数据
            indicators_config: 指标配置
            
        Returns:
            matplotlib图表对象
        """
        
        if indicators_config is None:
            indicators_config = {
                'sma': {'periods': [5, 20], 'color': ['blue', 'orange']},
                'rsi': {'period': 14, 'color': 'purple'},
                'macd': {'color': ['blue', 'red', 'green']}
            }
        
        fig, axes = plt.subplots(4, 1, figsize=(self.figsize[0], self.figsize[1] * 1.5))
        
        # 1. 价格和均线
        axes[0].plot(data.index, data['close'], label='收盘价', color='black', linewidth=1)
        
        if 'sma' in indicators_config:
            for i, period in enumerate(indicators_config['sma']['periods']):
                sma_col = f'sma_{period}'
                if sma_col in data.columns:
                    color = indicators_config['sma']['color'][i]
                    axes[0].plot(data.index, data[sma_col], 
                               label=f'SMA{period}', color=color, linewidth=1)
        
        axes[0].set_title('价格和移动平均线')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # 2. RSI
        if 'rsi' in indicators_config and 'rsi_14' in data.columns:
            axes[1].plot(data.index, data['rsi_14'], 
                        label='RSI14', color=indicators_config['rsi']['color'])
            axes[1].axhline(y=70, color='red', linestyle='--', alpha=0.7, label='超买线')
            axes[1].axhline(y=30, color='green', linestyle='--', alpha=0.7, label='超卖线')
            axes[1].set_ylim(0, 100)
            axes[1].set_title('RSI指标')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
        
        # 3. MACD
        if 'macd' in indicators_config and all(col in data.columns 
                                             for col in ['macd', 'macd_signal', 'macd_histogram']):
            axes[2].plot(data.index, data['macd'], 
                       label='MACD', color=indicators_config['macd']['color'][0])
            axes[2].plot(data.index, data['macd_signal'], 
                       label='信号线', color=indicators_config['macd']['color'][1])
            
            # 绘制MACD柱状图
            colors = ['green' if x >= 0 else 'red' for x in data['macd_histogram']]
            axes[2].bar(data.index, data['macd_histogram'], 
                      color=colors, alpha=0.3, label='MACD柱')
            
            axes[2].axhline(y=0, color='black', linestyle='-', alpha=0.5)
            axes[2].set_title('MACD指标')
            axes[2].legend()
            axes[2].grid(True, alpha=0.3)
        
        # 4. 布林带
        if all(col in data.columns for col in ['bb_upper', 'bb_middle', 'bb_lower']):
            axes[3].plot(data.index, data['close'], label='收盘价', color='black', linewidth=1)
            axes[3].plot(data.index, data['bb_upper'], label='上轨', color='red', alpha=0.7)
            axes[3].plot(data.index, data['bb_middle'], label='中轨', color='blue', alpha=0.7)
            axes[3].plot(data.index, data['bb_lower'], label='下轨', color='green', alpha=0.7)
            axes[3].fill_between(data.index, data['bb_upper'], data['bb_lower'], 
                               alpha=0.1, color='gray')
            axes[3].set_title('布林带')
            axes[3].legend()
            axes[3].grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def plot_correlation_matrix(self, 
                              data: pd.DataFrame,
                              method: str = 'pearson') -> plt.Figure:
        """
        绘制相关性矩阵热力图
        
        Args:
            data: 包含多列数据的DataFrame
            method: 相关性计算方法
            
        Returns:
            matplotlib图表对象
        """
        
        # 计算相关性矩阵
        corr_matrix = data.corr(method=method)
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 绘制热力图
        sns.heatmap(corr_matrix, 
                   annot=True, 
                   cmap='coolwarm', 
                   center=0,
                   square=True,
                   ax=ax)
        
        ax.set_title(f'相关性矩阵 ({method}方法)')
        
        return fig
    
    def plot_returns_distribution(self, 
                                returns_series: pd.Series,
                                benchmark_returns: pd.Series = None) -> plt.Figure:
        """
        绘制收益率分布图
        
        Args:
            returns_series: 策略收益率序列
            benchmark_returns: 基准收益率序列
            
        Returns:
            matplotlib图表对象
        """
        
        fig, axes = plt.subplots(2, 2, figsize=self.figsize)
        fig.suptitle('收益率分布分析', fontsize=16)
        
        # 1. 收益率直方图
        axes[0, 0].hist(returns_series, bins=50, alpha=0.7, density=True, label='策略')
        if benchmark_returns is not None:
            axes[0, 0].hist(benchmark_returns, bins=50, alpha=0.7, density=True, 
                          label='基准', color='orange')
        axes[0, 0].axvline(returns_series.mean(), color='red', linestyle='--', 
                         label=f'均值: {returns_series.mean():.4f}')
        axes[0, 0].set_title('收益率分布')
        axes[0, 0].set_xlabel('日收益率')
        axes[0, 0].set_ylabel('密度')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 2. Q-Q图
        from scipy import stats
        stats.probplot(returns_series.dropna(), dist="norm", plot=axes[0, 1])
        axes[0, 1].set_title('Q-Q图（正态性检验）')
        axes[0, 1].grid(True, alpha=0.3)
        
        # 3. 累计收益率比较
        strategy_cumulative = (1 + returns_series).cumprod()
        axes[1, 0].plot(strategy_cumulative.index, strategy_cumulative, label='策略')
        
        if benchmark_returns is not None:
            benchmark_cumulative = (1 + benchmark_returns).cumprod()
            axes[1, 0].plot(benchmark_cumulative.index, benchmark_cumulative, 
                          label='基准', alpha=0.7)
        
        axes[1, 0].set_title('累计收益率')
        axes[1, 0].set_ylabel('累计收益率')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # 4. 滚动波动率
        rolling_volatility = returns_series.rolling(window=20).std() * np.sqrt(252)
        axes[1, 1].plot(rolling_volatility.index, rolling_volatility, label='策略')
        
        if benchmark_returns is not None:
            benchmark_volatility = benchmark_returns.rolling(window=20).std() * np.sqrt(252)
            axes[1, 1].plot(benchmark_volatility.index, benchmark_volatility, 
                          label='基准', alpha=0.7)
        
        axes[1, 1].set_title('滚动年化波动率（20日窗口）')
        axes[1, 1].set_ylabel('波动率')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        return fig

class InteractivePlotter:
    """
    交互式图表绘制器
    使用Plotly创建交互式图表
    """
    
    def __init__(self):
        """初始化交互式图表绘制器"""
        pass
    
    def create_interactive_ohlc(self, data: pd.DataFrame) -> go.Figure:
        """创建交互式K线图"""
        
        fig = go.Figure()
        
        # 添加K线图
        fig.add_trace(go.Candlestick(
            x=data.index,
            open=data['open'],
            high=data['high'],
            low=data['low'],
            close=data['close'],
            name='K线'
        ))
        
        # 添加成交量
        fig.add_trace(go.Bar(
            x=data.index,
            y=data['volume'],
            name='成交量',
            yaxis='y2',
            marker_color='lightblue'
        ))
        
        # 更新布局
        fig.update_layout(
            title='交互式K线图',
            xaxis_title='日期',
            yaxis_title='价格',
            yaxis2=dict(
                title='成交量',
                overlaying='y',
                side='right'
            ),
            xaxis_rangeslider_visible=False
        )
        
        return fig
    
    def create_interactive_technical_chart(self, data: pd.DataFrame) -> go.Figure:
        """创建交互式技术指标图表"""
        
        # 创建子图
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=('价格和均线', 'RSI', 'MACD', '布林带'),
            vertical_spacing=0.06,
            row_heights=[0.4, 0.2, 0.2, 0.2]
        )
        
        # 1. 价格和均线
        fig.add_trace(go.Scatter(
            x=data.index, y=data['close'],
            name='收盘价', line=dict(color='black')
        ), row=1, col=1)
        
        if 'sma_5' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['sma_5'],
                name='SMA5', line=dict(color='blue')
            ), row=1, col=1)
        
        if 'sma_20' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['sma_20'],
                name='SMA20', line=dict(color='orange')
            ), row=1, col=1)
        
        # 2. RSI
        if 'rsi_14' in data.columns:
            fig.add_trace(go.Scatter(
                x=data.index, y=data['rsi_14'],
                name='RSI14', line=dict(color='purple')
            ), row=2, col=1)
            
            # 添加超买超卖线
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        
        # 3. MACD
        if all(col in data.columns for col in ['macd', 'macd_signal', 'macd_histogram']):
            fig.add_trace(go.Scatter(
                x=data.index, y=data['macd'],
                name='MACD', line=dict(color='blue')
            ), row=3, col=1)
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['macd_signal'],
                name='信号线', line=dict(color='red')
            ), row=3, col=1)
            
            # MACD柱状图
            colors = ['green' if x >= 0 else 'red' for x in data['macd_histogram']]
            fig.add_trace(go.Bar(
                x=data.index, y=data['macd_histogram'],
                name='MACD柱', marker_color=colors
            ), row=3, col=1)
        
        # 4. 布林带
        if all(col in data.columns for col in ['bb_upper', 'bb_middle', 'bb_lower']):
            fig.add_trace(go.Scatter(
                x=data.index, y=data['close'],
                name='收盘价', line=dict(color='black')
            ), row=4, col=1)
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['bb_upper'],
                name='上轨', line=dict(color='red')
            ), row=4, col=1)
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['bb_middle'],
                name='中轨', line=dict(color='blue')
            ), row=4, col=1)
            
            fig.add_trace(go.Scatter(
                x=data.index, y=data['bb_lower'],
                name='下轨', line=dict(color='green'),
                fill='tonexty', fillcolor='rgba(0,100,80,0.2)'
            ), row=4, col=1)
        
        fig.update_layout(height=800, title_text="交互式技术指标图表")
        
        return fig

def quick_plot(data: pd.DataFrame, plot_type: str = 'ohlc') -> plt.Figure:
    """
    快速绘图函数
    
    Args:
        data: 数据
        plot_type: 图表类型 ('ohlc', 'technical', 'correlation', 'returns')
        
    Returns:
        图表对象
    """
    
    plotter = ChartPlotter()
    
    if plot_type == 'ohlc':
        return plotter.plot_ohlc(data)
    elif plot_type == 'technical':
        return plotter.plot_technical_indicators(data)
    elif plot_type == 'correlation':
        return plotter.plot_correlation_matrix(data.select_dtypes(include=[np.number]))
    elif plot_type == 'returns':
        if 'returns' in data.columns:
            return plotter.plot_returns_distribution(data['returns'])
        else:
            raise ValueError("数据中缺少收益率列")
    else:
        raise ValueError(f"不支持的图表类型: {plot_type}")

if __name__ == "__main__":
    # 测试代码
    print("可视化分析组件加载成功！")
    print("使用方法：")
    print("1. 导入模块: from chart_plotter import ChartPlotter, quick_plot")
    print("2. 创建绘制器: plotter = ChartPlotter()")
    print("3. 绘制图表: fig = plotter.plot_ohlc(data)")
    print("4. 快速绘图: fig = quick_plot(data, 'ohlc')")