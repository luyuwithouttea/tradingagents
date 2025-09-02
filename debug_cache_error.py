#!/usr/bin/env python3
"""
调试缓存错误的简单测试脚本
"""

import sys
import traceback
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

try:
    from tradingagents.optimizations.enhanced_cache_manager import get_enhanced_cache_manager
    print("✅ 成功导入 get_enhanced_cache_manager")
    
    # 尝试创建增强缓存管理器
    enhanced_cache = get_enhanced_cache_manager(
        preload_enabled=True,
        cache_warming_enabled=True,
        max_preload_workers=3
    )
    print("✅ 成功创建增强缓存管理器")
    
    # 测试基本功能
    def mock_data_loader(symbol, data_type='market_data', **kwargs):
        return {
            'symbol': symbol,
            'data_type': data_type,
            'data': [1, 2, 3, 4, 5],
            'timestamp': '2024-01-15'
        }
    
    # 测试 get_with_preload
    print("🔍 测试 get_with_preload...")
    data = enhanced_cache.get_with_preload(
        'test_key',
        mock_data_loader,
        symbol='AAPL',
        data_type='market_data'
    )
    print(f"✅ get_with_preload 成功: {data}")
    
    # 测试 warm_cache_for_trading_day
    print("🔍 测试 warm_cache_for_trading_day...")
    warming_results = enhanced_cache.warm_cache_for_trading_day(
        '2024-01-15',
        symbols=['AAPL', 'TSLA']
    )
    print(f"✅ warm_cache_for_trading_day 成功: {warming_results}")
    
    # 测试 get_cache_performance_report
    print("🔍 测试 get_cache_performance_report...")
    performance_report = enhanced_cache.get_cache_performance_report()
    print(f"✅ get_cache_performance_report 成功")
    
    # 测试 optimize_cache_strategy
    print("🔍 测试 optimize_cache_strategy...")
    optimization_report = enhanced_cache.optimize_cache_strategy()
    print(f"✅ optimize_cache_strategy 成功")
    
    print("\n🎉 所有测试通过！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    print(f"❌ 错误类型: {type(e).__name__}")
    print("\n完整错误信息:")
    traceback.print_exc()