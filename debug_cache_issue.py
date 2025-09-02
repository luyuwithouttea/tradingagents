#!/usr/bin/env python3
"""
调试缓存问题的简单测试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tradingagents.optimizations.cache_adapter import get_cache_adapter
from tradingagents.optimizations.enhanced_cache_manager import get_enhanced_cache_manager

def test_cache_adapter():
    """测试缓存适配器"""
    print("=== 测试缓存适配器 ===")
    try:
        adapter = get_cache_adapter()
        print(f"✅ 缓存适配器创建成功: {type(adapter)}")
        
        # 测试基本操作
        test_key = "test_key_debug"
        test_value = {"data": "test_value", "timestamp": "2024-01-15"}
        
        # 设置缓存
        result = adapter.set(test_key, test_value)
        print(f"✅ 缓存设置结果: {result}")
        
        # 获取缓存
        cached_value = adapter.get(test_key)
        print(f"✅ 缓存获取结果: {cached_value}")
        
        # 获取统计信息
        stats = adapter.get_stats()
        print(f"✅ 缓存统计信息: {stats}")
        
        return True
        
    except Exception as e:
        print(f"❌ 缓存适配器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_enhanced_cache_manager():
    """测试增强缓存管理器"""
    print("\n=== 测试增强缓存管理器 ===")
    try:
        enhanced_cache = get_enhanced_cache_manager(
            preload_enabled=True,
            cache_warming_enabled=True,
            max_preload_workers=2
        )
        print(f"✅ 增强缓存管理器创建成功: {type(enhanced_cache)}")
        
        # 检查缓存适配器
        print(f"✅ 缓存适配器类型: {type(enhanced_cache.cache_adapter)}")
        
        # 模拟数据加载函数
        def mock_data_loader(symbol, **kwargs):
            return {"symbol": symbol, "data": [1, 2, 3, 4, 5]}
        
        # 测试获取数据
        result = enhanced_cache.get_with_preload(
            "test_enhanced_key",
            mock_data_loader,
            symbol="AAPL"
        )
        print(f"✅ 增强缓存获取结果: {result}")
        
        # 获取性能报告
        report = enhanced_cache.get_cache_performance_report()
        print(f"✅ 性能报告: {report}")
        
        return True
        
    except Exception as e:
        print(f"❌ 增强缓存管理器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("开始调试缓存问题...")
    
    # 测试缓存适配器
    adapter_success = test_cache_adapter()
    
    # 测试增强缓存管理器
    enhanced_success = test_enhanced_cache_manager()
    
    print(f"\n=== 测试结果 ===")
    print(f"缓存适配器: {'✅ 成功' if adapter_success else '❌ 失败'}")
    print(f"增强缓存管理器: {'✅ 成功' if enhanced_success else '❌ 失败'}")