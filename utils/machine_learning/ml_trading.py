"""
机器学习交易模块
集成机器学习算法进行量化交易
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')


class MLFeatureEngineer:
    """机器学习特征工程"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_names = []
        
    def create_features(self, data: pd.DataFrame, lookback: int = 20) -> pd.DataFrame:
        """
        创建机器学习特征
        
        Args:
            data: 价格数据
            lookback: 回溯窗口
            
        Returns:
            特征数据框
        """
        df = data.copy()
        
        # 价格特征
        df['returns'] = df['close'].pct_change()
        df['log_returns'] = np.log(df['close'] / df['close'].shift(1))
        
        # 移动平均特征
        for period in [5, 10, 20, 50]:
            df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
            df[f'ema_{period}'] = df['close'].ewm(span=period).mean()
            df[f'sma_ratio_{period}'] = df['close'] / df[f'sma_{period}'] - 1
        
        # 波动率特征
        df['volatility_5'] = df['returns'].rolling(window=5).std()
        df['volatility_20'] = df['returns'].rolling(window=20).std()
        df['volume_ratio'] = df['volume'] / df['volume'].rolling(window=20).mean()
        
        # 动量特征
        for period in [5, 10, 20]:
            df[f'momentum_{period}'] = df['close'] / df['close'].shift(period) - 1
        
        # 技术指标特征
        df['rsi'] = self._calculate_rsi(df['close'], period=14)
        df['macd'], df['macd_signal'] = self._calculate_macd(df['close'])
        
        # 价格形态特征
        df['high_low_ratio'] = df['high'] / df['low'] - 1
        df['close_open_ratio'] = df['close'] / df['open'] - 1
        
        # 滞后特征
        for lag in range(1, 6):
            df[f'returns_lag_{lag}'] = df['returns'].shift(lag)
            df[f'volume_lag_{lag}'] = df['volume'].shift(lag)
        
        # 滚动统计特征
        for window in [5, 10, 20]:
            df[f'rolling_mean_{window}'] = df['returns'].rolling(window=window).mean()
            df[f'rolling_std_{window}'] = df['returns'].rolling(window=window).std()
            df[f'rolling_skew_{window}'] = df['returns'].rolling(window=window).skew()
        
        # 删除缺失值
        df = df.dropna()
        
        self.feature_names = [col for col in df.columns if col not in ['open', 'high', 'low', 'close', 'volume', 'returns', 'log_returns']]
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """计算RSI指标"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _calculate_macd(self, prices: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """计算MACD指标"""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9).mean()
        return macd, signal
    
    def create_labels(self, data: pd.DataFrame, forward_period: int = 5, 
                     threshold: float = 0.01) -> pd.Series:
        """
        创建预测标签
        
        Args:
            data: 特征数据
            forward_period: 预测周期
            threshold: 涨跌阈值
            
        Returns:
            标签序列（1: 上涨, 0: 下跌）
        """
        future_returns = data['close'].shift(-forward_period) / data['close'] - 1
        labels = (future_returns > threshold).astype(int)
        return labels


class MLTradingModel:
    """机器学习交易模型"""
    
    def __init__(self, model_type: str = 'random_forest'):
        """
        初始化模型
        
        Args:
            model_type: 模型类型 ('random_forest', 'gradient_boosting', 'svm')
        """
        self.model_type = model_type
        self.feature_engineer = MLFeatureEngineer()
        self.model = self._initialize_model(model_type)
        self.is_trained = False
        
    def _initialize_model(self, model_type: str):
        """初始化机器学习模型"""
        if model_type == 'random_forest':
            return RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        elif model_type == 'gradient_boosting':
            return GradientBoostingClassifier(
                n_estimators=100,
                max_depth=6,
                random_state=42
            )
        elif model_type == 'svm':
            return SVC(probability=True, random_state=42)
        else:
            raise ValueError(f"不支持的模型类型: {model_type}")
    
    def prepare_data(self, data: pd.DataFrame, lookback: int = 20, 
                    forward_period: int = 5, threshold: float = 0.01) -> Tuple[pd.DataFrame, pd.Series]:
        """
        准备训练数据
        
        Args:
            data: 原始价格数据
            lookback: 特征回溯窗口
            forward_period: 预测周期
            threshold: 涨跌阈值
            
        Returns:
            特征矩阵和标签向量
        """
        # 创建特征
        feature_df = self.feature_engineer.create_features(data, lookback)
        
        # 创建标签
        labels = self.feature_engineer.create_labels(feature_df, forward_period, threshold)
        
        # 对齐数据
        feature_df = feature_df.loc[labels.index]
        
        return feature_df[self.feature_engineer.feature_names], labels
    
    def train(self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.2):
        """
        训练模型
        
        Args:
            X: 特征矩阵
            y: 标签向量
            test_size: 测试集比例
        """
        # 时间序列分割
        tscv = TimeSeriesSplit(n_splits=5)
        
        # 标准化特征
        X_scaled = self.feature_engineer.scaler.fit_transform(X)
        
        # 训练模型
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        # 评估模型
        if test_size > 0:
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=test_size, shuffle=False
            )
            
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            print(f"模型训练完成 - {self.model_type}")
            print(f"测试集准确率: {accuracy:.3f}")
            print("分类报告:")
            print(classification_report(y_test, y_pred))
    
    def predict(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """
        预测
        
        Args:
            X: 特征矩阵
            
        Returns:
            预测类别和概率
        """
        if not self.is_trained:
            raise ValueError("模型未训练，请先调用train方法")
        
        X_scaled = self.feature_engineer.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)
        
        return predictions, probabilities
    
    def backtest_strategy(self, data: pd.DataFrame, initial_cash: float = 100000, 
                         position_size: float = 0.1, commission: float = 0.001) -> Dict[str, Any]:
        """
        回测机器学习策略
        
        Args:
            data: 价格数据
            initial_cash: 初始资金
            position_size: 仓位大小
            commission: 手续费
            
        Returns:
            回测结果
        """
        # 准备数据
        X, y = self.prepare_data(data)
        
        # 时间序列分割回测
        tscv = TimeSeriesSplit(n_splits=5)
        
        portfolio_values = []
        trades = []
        
        for train_idx, test_idx in tscv.split(X):
            # 训练模型
            X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
            y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
            
            # 标准化并训练
            X_train_scaled = self.feature_engineer.scaler.fit_transform(X_train)
            self.model.fit(X_train_scaled, y_train)
            
            # 预测测试集
            X_test_scaled = self.feature_engineer.scaler.transform(X_test)
            predictions, probabilities = self.model.predict(X_test), self.model.predict_proba(X_test)
            
            # 模拟交易
            cash = initial_cash
            position = 0
            portfolio_value = cash
            
            for i, (idx, row) in enumerate(data.loc[X_test.index].iterrows()):
                price = row['close']
                prediction = predictions[i]
                confidence = probabilities[i][1]  # 上涨概率
                
                # 交易逻辑
                if prediction == 1 and confidence > 0.6:  # 高置信度上涨信号
                    if position == 0:  # 开仓
                        shares = int(cash * position_size / price)
                        if shares > 0:
                            position = shares
                            cash -= shares * price * (1 + commission)
                            trades.append({
                                'date': idx,
                                'action': 'BUY',
                                'price': price,
                                'shares': shares,
                                'confidence': confidence
                            })
                
                elif prediction == 0 and confidence < 0.4:  # 高置信度下跌信号
                    if position > 0:  # 平仓
                        cash += position * price * (1 - commission)
                        trades.append({
                            'date': idx,
                            'action': 'SELL',
                            'price': price,
                            'shares': position,
                            'confidence': 1 - confidence
                        })
                        position = 0
                
                # 计算组合价值
                portfolio_value = cash + position * price
                portfolio_values.append({
                    'date': idx,
                    'portfolio_value': portfolio_value,
                    'cash': cash,
                    'position': position
                })
        
        # 计算性能指标
        portfolio_df = pd.DataFrame(portfolio_values)
        returns = portfolio_df['portfolio_value'].pct_change().dropna()
        
        results = {
            'final_value': portfolio_value,
            'total_return': (portfolio_value / initial_cash - 1) * 100,
            'sharpe_ratio': returns.mean() / returns.std() * np.sqrt(252) if len(returns) > 0 else 0,
            'max_drawdown': self._calculate_max_drawdown(portfolio_df['portfolio_value']),
            'total_trades': len(trades),
            'win_rate': self._calculate_win_rate(trades, data),
            'trades': trades
        }
        
        return results
    
    def _calculate_max_drawdown(self, values: pd.Series) -> float:
        """计算最大回撤"""
        peak = values.expanding().max()
        drawdown = (values - peak) / peak
        return drawdown.min() * 100
    
    def _calculate_win_rate(self, trades: List[Dict], data: pd.DataFrame) -> float:
        """计算胜率"""
        if len(trades) < 2:
            return 0.0
        
        wins = 0
        total_trades = 0
        
        for i in range(0, len(trades) - 1, 2):
            if trades[i]['action'] == 'BUY' and trades[i+1]['action'] == 'SELL':
                buy_price = trades[i]['price']
                sell_price = trades[i+1]['price']
                
                if sell_price > buy_price:
                    wins += 1
                total_trades += 1
        
        return wins / total_trades if total_trades > 0 else 0.0


# 示例使用
if __name__ == "__main__":
    # 创建测试数据
    dates = pd.date_range('2020-01-01', periods=1000)
    test_data = pd.DataFrame({
        'open': np.random.randn(1000).cumsum() + 100,
        'high': np.random.randn(1000).cumsum() + 105,
        'low': np.random.randn(1000).cumsum() + 95,
        'close': np.random.randn(1000).cumsum() + 100,
        'volume': np.random.randint(1000, 10000, 1000)
    }, index=dates)
    
    print("机器学习交易模型测试")
    print("=" * 50)
    
    # 测试不同模型
    for model_type in ['random_forest', 'gradient_boosting', 'svm']:
        print(f"\n测试 {model_type} 模型:")
        
        ml_model = MLTradingModel(model_type=model_type)
        
        # 准备数据
        X, y = ml_model.prepare_data(test_data)
        
        # 训练模型
        ml_model.train(X, y, test_size=0.2)
        
        # 回测策略
        results = ml_model.backtest_strategy(test_data)
        
        print(f"最终价值: {results['final_value']:.2f}")
        print(f"总收益率: {results['total_return']:.2f}%")
        print(f"夏普比率: {results['sharpe_ratio']:.3f}")
        print(f"最大回撤: {results['max_drawdown']:.2f}%")
        print(f"交易次数: {results['total_trades']}")
        print(f"胜率: {results['win_rate']:.2%}")