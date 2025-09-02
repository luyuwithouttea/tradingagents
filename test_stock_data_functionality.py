#!/usr/bin/env python3
"""
股票数据功能验证测试
验证yfinance和stockstats是否正常工作
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_yfinance():
    """测试yfinance功能"""
    print("🔍 测试yfinance股票数据获取...")
    try:
        import yfinance as yf
        
        # 获取苹果股票数据
        ticker = yf.Ticker("AAPL")
        info = ticker.info
        
        print(f"✅ 成功获取 {info.get('longName', 'AAPL')} 股票信息")
        print(f"📊 当前价格: ${info.get('currentPrice', 'N/A')}")
        print(f"🏢 行业: {info.get('industry', 'N/A')}")
        
        # 获取历史数据
        hist = ticker.history(period="5d")
        print(f"📈 获取到 {len(hist)} 天的历史数据")
        
        return True
        
    except Exception as e:
        print(f"❌ yfinance测试失败: {e}")
        return False

def test_stockstats():
    """测试stockstats功能"""
    print("\n🔍 测试stockstats技术指标计算...")
    try:
        import yfinance as yf
        from stockstats import StockDataFrame
        
        # 获取股票数据
        ticker = yf.Ticker("AAPL")
        data = ticker.history(period="30d")
        
        # 转换为StockDataFrame
        stock_df = StockDataFrame.retype(data)
        
        # 计算技术指标
        rsi = stock_df['rsi_14']  # 14日RSI
        macd = stock_df['macd']   # MACD
        
        print(f"✅ 成功计算技术指标")
        print(f"📊 RSI (最新): {rsi.iloc[-1]:.2f}")
        print(f"📊 MACD (最新): {macd.iloc[-1]:.4f}")
        
        return True
        
    except Exception as e:
        print(f"❌ stockstats测试失败: {e}")
        return False

def test_tradingagents_integration():
    """测试TradingAgents集成"""
    print("\n🔍 测试TradingAgents数据流集成...")
    try:
        from tradingagents.dataflows.yfin_utils import YFinanceUtils
        from datetime import datetime, timedelta
        
        # 创建YFinanceUtils实例
        yf_utils = YFinanceUtils()
        
        # 计算日期范围（最近5天）
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)  # 多取几天以确保有数据
        
        # 测试股票数据获取
        data = yf_utils.get_stock_data(
            "AAPL", 
            start_date.strftime("%Y-%m-%d"), 
            end_date.strftime("%Y-%m-%d")
        )
        
        if data is not None and not data.empty:
            print(f"✅ 成功通过TradingAgents获取股票数据")
            print(f"📊 数据行数: {len(data)}")
            print(f"📊 数据列: {list(data.columns)}")
            return True
        else:
            print("❌ TradingAgents数据获取返回空数据")
            return False
            
    except Exception as e:
        print(f"❌ TradingAgents集成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🧪 股票数据功能验证测试")
    print("=" * 50)
    
    results = []
    
    # 测试yfinance
    results.append(test_yfinance())
    
    # 测试stockstats
    results.append(test_stockstats())
    
    # 测试TradingAgents集成
    results.append(test_tradingagents_integration())
    
    # 总结结果
    print("\n📊 测试结果总结")
    print("=" * 50)
    
    test_names = ["yfinance", "stockstats", "TradingAgents集成"]
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{i+1}. {name}: {status}")
    
    success_rate = sum(results) / len(results) * 100
    print(f"\n🎯 总体成功率: {success_rate:.1f}%")
    
    if all(results):
        print("🎉 所有测试通过！股票分析功能完全可用！")
    elif any(results):
        print("⚠️ 部分测试通过，核心功能可用")
    else:
        print("❌ 所有测试失败，需要检查配置")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)