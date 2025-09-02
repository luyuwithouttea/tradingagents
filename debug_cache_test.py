#!/usr/bin/env python3
"""
调试缓存测试问题
"""

import sys
import os
import traceback

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("开始调试缓存测试...")

try:
    print("1. 导入 get_enhanced_cache_manager...")
    from tradingagents.optimizations.enhanced_cache_manager import get_enhanced_cache_manager
    print("✅ 导入成功")
    
    print("2. 创建增强缓存管理器实例...")
    enhanced_cache = get_enhanced_cache_manager(
        preload_enabled=True,
        cache_warming_enabled=True,
        max_preload_workers=3
    )
    print("✅ 实例创建成功")
    
    print("3. 检查缓存适配器...")
    print(f"缓存适配器类型: {type(enhanced_cache.cache_adapter)}")
    print(f"缓存适配器属性: {dir(enhanced_cache.cache_adapter)}")
    
    print("4. 测试简单的缓存操作...")
    test_key = "debug_test_key"
    test_value = {"test": "data", "timestamp": "2024-01-15"}
    
    # 设置缓存
    result = enhanced_cache.cache_adapter.set(test_key, test_value)
    print(f"设置缓存结果: {result}")
    
    # 获取缓存
    cached_data = enhanced_cache.cache_adapter.get(test_key)
    print(f"获取缓存结果: {cached_data}")
    
    print("5. 测试 get_with_preload 方法...")
    
    def mock_data_loader(**kwargs):
        return {"mock": "data", "kwargs": kwargs}
    
    result = enhanced_cache.get_with_preload(
        "test_preload_key",
        mock_data_loader,
        symbol="TEST"
    )
    print(f"get_with_preload 结果: {result}")
    
    print("✅ 所有测试通过")
    
except Exception as e:
    print(f"❌ 测试失败: {e}")
    print("详细错误信息:")
    traceback.print_exc()