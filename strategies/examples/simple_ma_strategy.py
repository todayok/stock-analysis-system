"""
简单移动平均线策略示例
"""
import backtrader as bt

class SimpleMovingAverageStrategy(bt.Strategy):
    """
    简单移动平均线策略：价格突破均线时买入/卖出
    """
    
    params = (
        ('ma_period', 20),   # 均线周期
        ('printlog', True),  # 是否打印日志
    )
    
    def __init__(self):
        # 移动平均线
        self.ma = bt.indicators.SMA(
            self.data.close, period=self.params.ma_period
        )
        
    def next(self):
        # 如果没有持仓且价格突破均线
        if not self.position and self.data.close[0] > self.ma[0]:
            self.buy(size=100)
            
        # 如果有持仓且价格跌破均线
        elif self.position and self.data.close[0] < self.ma[0]:
            self.sell(size=self.position.size)
            
    def log(self, txt, dt=None):
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()} {txt}')
            
    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return
            
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'买入执行, 价格: {order.executed.price:.2f}, '
                        f'成本: {order.executed.value:.2f}, '
                        f'手续费: {order.executed.comm:.2f}')
            elif order.issell():
                self.log(f'卖出执行, 价格: {order.executed.price:.2f}, '
                        f'成本: {order.executed.value:.2f}, '
                        f'手续费: {order.executed.comm:.2f}')
                
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('订单取消/保证金不足/被拒绝')

if __name__ == "__main__":
    print("简单移动平均线策略加载成功！")
    print("使用方法：")
    print("1. 导入策略: from simple_ma_strategy import SimpleMovingAverageStrategy")
    print("2. 在Backtrader中添加到回测引擎")