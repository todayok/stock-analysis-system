# 量化交易开发环境 (d:\lh)

一个完整的量化交易开发环境配置，专为Python 3.13.5优化。

## 🚀 快速开始

### 1. 运行设置脚本
```powershell
# 切换到项目目录
cd d:\lh

# 运行环境设置脚本
.\setup_env.ps1
```

### 2. 激活虚拟环境
```powershell
# 激活环境
.\quant-env\Scripts\Activate.ps1

# 验证环境
python test_environment.py
```

### 3. 启动开发环境
```powershell
# 启动Jupyter Lab
jupyter lab

# 或启动经典Jupyter Notebook
jupyter notebook
```

## 📁 项目结构

```
d:\lh\
├── quant-env/           # Python虚拟环境
├── notebooks/           # Jupyter笔记本
│   ├── research/        # 研究分析
│   ├── strategies/      # 策略开发
│   └── tutorials/       # 学习教程
├── data/                # 数据存储
│   ├── raw/             # 原始数据
│   ├── processed/       # 处理后的数据
│   └── cache/           # 数据缓存
├── strategies/          # 策略代码
│   ├── templates/       # 策略模板
│   └── examples/        # 示例策略
├── utils/               # 工具函数
│   ├── data_processing/ # 数据处理
│   ├── backtesting/     # 回测工具
│   └── performance/     # 性能分析
├── tests/               # 测试代码
├── results/             # 回测结果
├── logs/                # 日志文件
├── environment.yml      # Conda环境配置
├── requirements.txt     # pip依赖列表
├── setup_env.ps1        # 环境设置脚本
└── test_environment.py # 环境测试脚本
```

## 📦 核心依赖包

### 数据分析
- **pandas>=2.0.0**: 数据处理和分析
- **numpy>=1.24.0**: 数值计算
- **scipy>=1.10.0**: 科学计算
- **scikit-learn>=1.3.0**: 机器学习

### 量化交易
- **backtrader>=1.9.76.123**: 回测框架
- **akshare>=1.11.0**: 免费中文金融数据
- **tushare>=1.2.89**: 金融数据接口
- **yfinance>=0.2.18**: Yahoo Finance数据

### 可视化
- **matplotlib>=3.7.0**: 数据可视化
- **seaborn>=0.12.0**: 统计图表
- **plotly>=5.15.0**: 交互式图表

## 💡 使用说明

### 环境管理
```powershell
# 激活环境
.\quant-env\Scripts\Activate.ps1

# 退出环境
deactivate

# 重新安装依赖
pip install -r requirements.txt
```

### 数据获取示例
```python
import akshare as ak

# 获取沪深300数据
df = ak.stock_zh_index_daily(symbol="sh000300")
print(df.head())
```

### 简单策略示例
```python
import backtrader as bt

class SimpleStrategy(bt.Strategy):
    def __init__(self):
        self.sma = bt.indicators.SMA(self.data.close, period=20)
    
    def next(self):
        if self.data.close[0] > self.sma[0]:
            self.buy()
        elif self.data.close[0] < self.sma[0]:
            self.sell()
```

## 🛠️ 开发工具

- **IDE**: VS Code, PyCharm
- **版本控制**: Git
- **包管理**: pip, conda
- **数据可视化**: Tableau, Power BI（可选）

## 📚 学习资源

- [Backtrader官方文档](https://www.backtrader.com/docu/)
- [AkShare文档](https://www.akshare.xyz/)
- [量化交易入门指南](https://github.com/QUANTAXIS/QUANTAXIS)

## ⚠️ 注意事项

1. 实盘交易前务必充分回测
2. 注意风险管理，设置合理止损
3. 遵守相关法规和券商规定
4. 小资金开始，逐步积累经验
5. 定期备份重要数据和代码