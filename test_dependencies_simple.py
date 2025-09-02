#!/usr/bin/env python3
"""
简化的依赖包验证测试
验证yfinance和stockstats是否正确安装和导入
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_package_imports():
    """测试包导入"""
    print("🔍 测试包导入...")
    results = []
    
    # 测试yfinance
    try:
        import yfinance as yf
        print(f"✅ yfinance 导入成功 (版本: {yf.__version__})")
        results.append(True)
    except Exception as e:
        print(f"❌ yfinance 导入失败: {e}")
        results.append(False)
    
    # 测试stockstats
    try:
        import stockstats
        from stockstats import StockDataFrame
        print(f"✅ stockstats 导入成功")
        results.append(True)
    except Exception as e:
        print(f"❌ stockstats 导入失败: {e}")
        results.append(False)
    
    # 测试pandas（stockstats依赖）
    try:
        import pandas as pd
        print(f"✅ pandas 导入成功 (版本: {pd.__version__})")
        results.append(True)
    except Exception as e:
        print(f"❌ pandas 导入失败: {e}")
        results.append(False)
    
    return all(results)

def test_tradingagents_imports():
    """测试TradingAgents相关导入"""
    print("\n🔍 测试TradingAgents模块导入...")
    results = []
    
    # 测试yfin_utils
    try:
        from tradingagents.dataflows.yfin_utils import YFinanceUtils
        print(f"✅ YFinanceUtils 导入成功")
        results.append(True)
    except Exception as e:
        print(f"❌ YFinanceUtils 导入失败: {e}")
        results.append(False)
    
    # 测试配置管理器
    try:
        from tradingagents.config.config_manager import config_manager
        print(f"✅ config_manager 导入成功")
        results.append(True)
    except Exception as e:
        print(f"❌ config_manager 导入失败: {e}")
        results.append(False)
    
    # 测试优化管理器
    try:
        from tradingagents.optimizations.optimization_manager import OptimizationManager
        print(f"✅ OptimizationManager 导入成功")
        results.append(True)
    except Exception as e:
        print(f"❌ OptimizationManager 导入失败: {e}")
        results.append(False)
    
    return all(results)

def test_basic_functionality():
    """测试基本功能（不涉及网络请求）"""
    print("\n🔍 测试基本功能...")
    results = []
    
    # 测试创建Ticker对象
    try:
        import yfinance as yf
        ticker = yf.Ticker("AAPL")
        print(f"✅ 成功创建Ticker对象")
        results.append(True)
    except Exception as e:
        print(f"❌ 创建Ticker对象失败: {e}")
        results.append(False)
    
    # 测试StockDataFrame创建
    try:
        import pandas as pd
        from stockstats import StockDataFrame
        
        # 创建示例数据
        data = pd.DataFrame({
            'open': [100, 101, 102],
            'high': [105, 106, 107],
            'low': [99, 100, 101],
            'close': [104, 105, 106],
            'volume': [1000, 1100, 1200]
        })
        
        stock_df = StockDataFrame.retype(data)
        print(f"✅ 成功创建StockDataFrame")
        results.append(True)
    except Exception as e:
        print(f"❌ 创建StockDataFrame失败: {e}")
        results.append(False)
    
    # 测试YFinanceUtils实例化
    try:
        from tradingagents.dataflows.yfin_utils import YFinanceUtils
        yf_utils = YFinanceUtils()
        print(f"✅ 成功创建YFinanceUtils实例")
        results.append(True)
    except Exception as e:
        print(f"❌ 创建YFinanceUtils实例失败: {e}")
        results.append(False)
    
    return all(results)

def main():
    """主测试函数"""
    print("🧪 依赖包验证测试（简化版）")
    print("=" * 50)
    
    results = []
    
    # 测试包导入
    results.append(test_package_imports())
    
    # 测试TradingAgents导入
    results.append(test_tradingagents_imports())
    
    # 测试基本功能
    results.append(test_basic_functionality())
    
    # 总结结果
    print("\n📊 测试结果总结")
    print("=" * 50)
    
    test_names = ["包导入", "TradingAgents导入", "基本功能"]
    for i, (name, result) in enumerate(zip(test_names, results)):
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{i+1}. {name}: {status}")
    
    success_rate = sum(results) / len(results) * 100
    print(f"\n🎯 总体成功率: {success_rate:.1f}%")
    
    if all(results):
        print("🎉 所有测试通过！依赖包安装正确，核心功能可用！")
        print("💡 注意：实际股票数据获取可能受到API速率限制影响")
    elif any(results):
        print("⚠️ 部分测试通过，部分功能可用")
    else:
        print("❌ 所有测试失败，需要检查安装")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)