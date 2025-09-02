#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试LLM并行优化功能

这个脚本用于测试新实现的LLM并行调用优化功能，
验证多个大模型能否并行处理请求并提升性能。
"""

import asyncio
import time
from typing import List, Dict, Any
from tradingagents.optimizations.optimization_manager import OptimizationManager
from tradingagents.optimizations.llm_parallel_optimizer import LLMRequest, LLMResponse

def create_test_llm_requests() -> List[LLMRequest]:
    """创建测试用的LLM请求"""
    test_requests = [
        LLMRequest(
            request_id="req_1",
            model_name="qwen-max",
            prompt="分析苹果公司(AAPL)的最新财报数据，给出投资建议。",
            max_tokens=500,
            temperature=0.7
        ),
        LLMRequest(
            request_id="req_2",
            model_name="qwen-plus",
            prompt="评估特斯拉(TSLA)在电动车市场的竞争优势。",
            max_tokens=500,
            temperature=0.7
        ),
        LLMRequest(
            request_id="req_3",
            model_name="qwen-turbo",
            prompt="分析微软(MSFT)在云计算领域的发展前景。",
            max_tokens=500,
            temperature=0.7
        ),
        LLMRequest(
            request_id="req_4",
            model_name="qwen-max",
            prompt="预测亚马逊(AMZN)下一季度的业绩表现。",
            max_tokens=500,
            temperature=0.7
        ),
        LLMRequest(
            request_id="req_5",
            model_name="qwen-plus",
            prompt="评估谷歌(GOOGL)在AI领域的投资价值。",
            max_tokens=500,
            temperature=0.7
        )
    ]
    return test_requests

def test_sequential_processing(requests: List[LLMRequest]) -> Dict[str, Any]:
    """测试顺序处理性能"""
    print("\n🔄 开始顺序处理测试...")
    start_time = time.time()
    
    results = []
    for request in requests:
        # 模拟LLM API调用延迟
        time.sleep(1.0)  # 模拟1秒的API响应时间
        
        response = LLMResponse(
            request_id=request.request_id,
            model_name=request.model_name,
            content=f"模拟响应: {request.prompt[:50]}...",
            status='success',
            execution_time=1.0,
            token_usage={'total_tokens': request.max_tokens}
        )
        results.append(response)
    
    total_time = time.time() - start_time
    
    print(f"✅ 顺序处理完成: {len(results)} 个请求")
    print(f"⏱️  总耗时: {total_time:.2f} 秒")
    print(f"📊 平均每个请求: {total_time/len(requests):.2f} 秒")
    
    return {
        'method': 'sequential',
        'total_requests': len(requests),
        'total_time': total_time,
        'avg_time_per_request': total_time / len(requests),
        'results': results
    }

def test_parallel_optimization(requests: List[LLMRequest]) -> Dict[str, Any]:
    """测试并行优化性能"""
    print("\n⚡ 开始并行优化测试...")
    
    # 创建优化管理器，启用LLM并行优化
    optimizer = OptimizationManager(
        enable_enhanced_caching=False,
        enable_data_source_optimization=False,
        enable_parallel_processing=False,
        enable_performance_monitoring=False,
        auto_optimization=False,
        enable_llm_parallel_optimization=True  # 启用LLM并行优化
    )
    
    try:
        # 使用优化管理器进行并行LLM请求处理
        result = optimizer.optimize_llm_requests(requests)
        
        print(f"✅ 并行优化完成: {result.get('total_requests', 0)} 个请求")
        print(f"⏱️  总耗时: {result.get('total_execution_time', 0):.2f} 秒")
        print(f"📊 成功率: {result.get('performance_metrics', {}).get('success_rate', 0):.2%}")
        print(f"🚀 性能提升: {result.get('performance_metrics', {}).get('performance_improvement', 0):.2f}x")
        
        return result
        
    except Exception as e:
        print(f"❌ 并行优化测试失败: {e}")
        return {'error': str(e)}
    
    finally:
        optimizer.close()

def compare_performance(sequential_result: Dict[str, Any], 
                       parallel_result: Dict[str, Any]) -> None:
    """比较性能结果"""
    print("\n📈 性能对比分析:")
    print("=" * 50)
    
    if 'error' in parallel_result:
        print(f"❌ 并行优化出现错误: {parallel_result['error']}")
        return
    
    seq_time = sequential_result.get('total_time', 0)
    par_time = parallel_result.get('total_execution_time', 0)
    
    if par_time > 0:
        speedup = seq_time / par_time
        time_saved = seq_time - par_time
        efficiency = (time_saved / seq_time) * 100
        
        print(f"📊 顺序处理耗时: {seq_time:.2f} 秒")
        print(f"⚡ 并行处理耗时: {par_time:.2f} 秒")
        print(f"🚀 性能提升倍数: {speedup:.2f}x")
        print(f"⏰ 节省时间: {time_saved:.2f} 秒")
        print(f"📈 效率提升: {efficiency:.1f}%")
        
        if speedup > 1.5:
            print("✅ 并行优化效果显著!")
        elif speedup > 1.1:
            print("✅ 并行优化有一定效果")
        else:
            print("⚠️  并行优化效果不明显")
    else:
        print("❌ 无法计算性能提升")

def main():
    """主测试函数"""
    print("🧪 LLM并行优化功能测试")
    print("=" * 50)
    
    # 创建测试请求
    test_requests = create_test_llm_requests()
    print(f"📝 创建了 {len(test_requests)} 个测试请求")
    
    # 测试顺序处理
    sequential_result = test_sequential_processing(test_requests)
    
    # 测试并行优化
    parallel_result = test_parallel_optimization(test_requests)
    
    # 比较性能
    compare_performance(sequential_result, parallel_result)
    
    print("\n🎯 测试完成!")

if __name__ == "__main__":
    main()