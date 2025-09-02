#!/usr/bin/env python3
"""
性能优化测试脚本
验证所有优化组件的功能和性能提升效果
"""

import time
import asyncio
import random
from typing import Dict, List, Any
from datetime import datetime
import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tradingagents.utils.logging_manager import get_logger
from tradingagents.optimizations.parallel_analyzer import get_parallel_analyzer
from tradingagents.optimizations.enhanced_cache_manager import get_enhanced_cache_manager
from tradingagents.optimizations.data_source_optimizer import get_data_source_optimizer
from tradingagents.optimizations.performance_monitor import get_performance_monitor
from tradingagents.optimizations.optimization_manager import get_optimization_manager

logger = get_logger('optimization_test')

class OptimizationTester:
    """优化功能测试器"""
    
    def __init__(self):
        self.test_results = {
            'parallel_analyzer': {},
            'enhanced_cache': {},
            'data_source_optimizer': {},
            'performance_monitor': {},
            'optimization_manager': {},
            'overall_summary': {}
        }
    
    def run_all_tests(self) -> Dict[str, Any]:
        """运行所有测试"""
        logger.info("🚀 开始运行性能优化测试")
        start_time = time.time()
        
        try:
            # 1. 测试并行分析器
            logger.info("📊 测试并行分析器")
            self.test_results['parallel_analyzer'] = self.test_parallel_analyzer()
            
            # 2. 测试增强缓存管理器
            logger.info("💾 测试增强缓存管理器")
            self.test_results['enhanced_cache'] = self.test_enhanced_cache_manager()
            
            # 3. 测试数据源优化器
            logger.info("📡 测试数据源优化器")
            self.test_results['data_source_optimizer'] = self.test_data_source_optimizer()
            
            # 4. 测试性能监控器
            logger.info("📈 测试性能监控器")
            self.test_results['performance_monitor'] = self.test_performance_monitor()
            
            # 5. 测试优化管理器
            logger.info("🎯 测试优化管理器")
            self.test_results['optimization_manager'] = self.test_optimization_manager()
            
            # 6. 生成总体摘要
            total_time = time.time() - start_time
            self.test_results['overall_summary'] = self.generate_test_summary(total_time)
            
            logger.info(f"✅ 所有测试完成 (总耗时: {total_time:.2f}s)")
            
            return self.test_results
            
        except Exception as e:
            logger.error(f"❌ 测试执行失败: {e}")
            self.test_results['overall_summary'] = {
                'status': 'failed',
                'error': str(e),
                'total_time': time.time() - start_time
            }
            return self.test_results
    
    def test_parallel_analyzer(self) -> Dict[str, Any]:
        """测试并行分析器"""
        try:
            parallel_analyzer = get_parallel_analyzer(max_workers=4)
            
            # 模拟分析师函数
            def mock_analyst_1(company, date, **kwargs):
                time.sleep(random.uniform(0.5, 1.5))  # 模拟分析耗时
                return f"分析师1对{company}的分析结果 ({date})"
            
            def mock_analyst_2(company, date, **kwargs):
                time.sleep(random.uniform(0.8, 2.0))  # 模拟分析耗时
                return f"分析师2对{company}的分析结果 ({date})"
            
            def mock_analyst_3(company, date, **kwargs):
                time.sleep(random.uniform(0.3, 1.0))  # 模拟分析耗时
                return f"分析师3对{company}的分析结果 ({date})"
            
            # 配置分析师
            analysts_config = {
                'technical_analyst': {
                    'function': mock_analyst_1,
                    'args': {'analysis_type': 'technical'}
                },
                'fundamental_analyst': {
                    'function': mock_analyst_2,
                    'args': {'analysis_type': 'fundamental'}
                },
                'sentiment_analyst': {
                    'function': mock_analyst_3,
                    'args': {'analysis_type': 'sentiment'}
                }
            }
            
            # 测试并行执行
            start_time = time.time()
            parallel_results = parallel_analyzer.run_analysts_parallel(
                analysts_config, 
                "AAPL", 
                "2024-01-15"
            )
            parallel_time = time.time() - start_time
            
            # 测试顺序执行（对比）
            start_time = time.time()
            sequential_results = {}
            for name, config in analysts_config.items():
                try:
                    result = config['function'](
                        "AAPL", 
                        "2024-01-15", 
                        **config.get('args', {})
                    )
                    sequential_results[name] = {
                        'result': result,
                        'status': 'success'
                    }
                except Exception as e:
                    sequential_results[name] = {
                        'result': None,
                        'status': 'error',
                        'error': str(e)
                    }
            sequential_time = time.time() - start_time
            
            # 计算性能提升
            performance_improvement = ((sequential_time - parallel_time) / sequential_time) * 100
            
            # 获取性能统计
            performance_stats = parallel_analyzer.get_performance_stats(parallel_results)
            
            return {
                'status': 'success',
                'parallel_execution_time': parallel_time,
                'sequential_execution_time': sequential_time,
                'performance_improvement_percent': performance_improvement,
                'parallel_results': parallel_results,
                'performance_stats': performance_stats,
                'test_passed': performance_improvement > 0
            }
            
        except Exception as e:
            logger.error(f"❌ 并行分析器测试失败: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'test_passed': False
            }
    
    def test_enhanced_cache_manager(self) -> Dict[str, Any]:
        """测试增强缓存管理器"""
        try:
            enhanced_cache = get_enhanced_cache_manager(
                preload_enabled=True,
                cache_warming_enabled=True,
                max_preload_workers=3
            )
            
            # 模拟数据加载函数
            def mock_data_loader(symbol, data_type='market_data', **kwargs):
                time.sleep(random.uniform(0.5, 1.5))  # 模拟数据加载耗时
                return {
                    'symbol': symbol,
                    'data_type': data_type,
                    'data': [random.random() for _ in range(100)],
                    'timestamp': datetime.now().isoformat()
                }
            
            # 测试缓存命中和未命中
            test_results = []
            
            # 第一次访问（缓存未命中）
            start_time = time.time()
            data1 = enhanced_cache.get_with_preload(
                'test_key_1',
                mock_data_loader,
                preload_keys=['test_key_2', 'test_key_3'],
                symbol='AAPL',
                data_type='market_data'
            )
            first_access_time = time.time() - start_time
            test_results.append(('first_access', first_access_time, 'cache_miss'))
            
            # 等待预加载完成
            time.sleep(2)
            
            # 第二次访问（缓存命中）
            start_time = time.time()
            data2 = enhanced_cache.get_with_preload(
                'test_key_1',
                mock_data_loader,
                symbol='AAPL',
                data_type='market_data'
            )
            second_access_time = time.time() - start_time
            test_results.append(('second_access', second_access_time, 'cache_hit'))
            
            # 测试批量预加载
            preload_keys = [f'batch_key_{i}' for i in range(5)]
            start_time = time.time()
            preload_results = enhanced_cache.batch_preload(
                preload_keys,
                mock_data_loader,
                symbol='TSLA',
                data_type='market_data'
            )
            batch_preload_time = time.time() - start_time
            
            # 测试缓存预热
            start_time = time.time()
            warming_results = enhanced_cache.warm_cache_for_trading_day(
                '2024-01-15',
                symbols=['AAPL', 'TSLA']
            )
            cache_warming_time = time.time() - start_time
            
            # 获取性能报告
            performance_report = enhanced_cache.get_cache_performance_report()
            
            # 获取优化建议
            optimization_report = enhanced_cache.optimize_cache_strategy()
            
            # 计算缓存效果
            cache_speedup = (first_access_time - second_access_time) / first_access_time * 100
            
            return {
                'status': 'success',
                'cache_speedup_percent': cache_speedup,
                'first_access_time': first_access_time,
                'second_access_time': second_access_time,
                'batch_preload_time': batch_preload_time,
                'cache_warming_time': cache_warming_time,
                'preload_results': preload_results,
                'warming_results': warming_results,
                'performance_report': performance_report,
                'optimization_report': optimization_report,
                'test_passed': cache_speedup > 50  # 缓存应该有显著提升
            }
            
        except Exception as e:
            logger.error(f"❌ 增强缓存管理器测试失败: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'test_passed': False
            }
    
    def test_data_source_optimizer(self) -> Dict[str, Any]:
        """测试数据源优化器"""
        try:
            data_source_optimizer = get_data_source_optimizer(
                max_concurrent_requests=5,
                health_check_interval=60
            )
            
            # 模拟数据源函数
            def mock_fast_source(symbol, **kwargs):
                time.sleep(random.uniform(0.1, 0.3))  # 快速数据源
                return {'source': 'fast', 'symbol': symbol, 'data': 'fast_data'}
            
            def mock_slow_source(symbol, **kwargs):
                time.sleep(random.uniform(1.0, 2.0))  # 慢速数据源
                return {'source': 'slow', 'symbol': symbol, 'data': 'slow_data'}
            
            def mock_unreliable_source(symbol, **kwargs):
                if random.random() < 0.3:  # 30% 失败率
                    raise Exception("数据源不可用")
                time.sleep(random.uniform(0.5, 1.0))
                return {'source': 'unreliable', 'symbol': symbol, 'data': 'unreliable_data'}
            
            def mock_health_check():
                return random.random() > 0.1  # 90% 健康率
            
            # 注册数据源
            data_source_optimizer.register_data_source(
                'fast_source',
                mock_fast_source,
                priority=8,
                max_requests_per_minute=120,
                timeout=5,
                health_check_function=mock_health_check
            )
            
            data_source_optimizer.register_data_source(
                'slow_source',
                mock_slow_source,
                priority=5,
                max_requests_per_minute=60,
                timeout=10,
                health_check_function=mock_health_check
            )
            
            data_source_optimizer.register_data_source(
                'unreliable_source',
                mock_unreliable_source,
                priority=6,
                max_requests_per_minute=80,
                timeout=8,
                health_check_function=mock_health_check
            )
            
            # 执行健康检查
            data_source_optimizer.perform_health_check()
            
            # 测试最优数据源选择
            optimal_sources = []
            for i in range(5):
                optimal_source = data_source_optimizer.get_optimal_data_source(
                    'market_data',
                    ['fast_source', 'slow_source', 'unreliable_source']
                )
                optimal_sources.append(optimal_source)
            
            # 测试优化数据获取
            test_results = []
            for i in range(3):
                try:
                    start_time = time.time()
                    data, source_used, metadata = data_source_optimizer.fetch_data_with_optimization(
                        'market_data',
                        'AAPL',
                        available_sources=['fast_source', 'slow_source', 'unreliable_source'],
                        fallback_enabled=True
                    )
                    execution_time = time.time() - start_time
                    
                    test_results.append({
                        'execution_time': execution_time,
                        'source_used': source_used,
                        'metadata': metadata,
                        'success': True
                    })
                    
                except Exception as e:
                    test_results.append({
                        'execution_time': 0,
                        'source_used': None,
                        'error': str(e),
                        'success': False
                    })
            
            # 测试批量获取
            batch_requests = [
                {'data_type': 'market_data', 'symbol': 'AAPL', 'sources': ['fast_source', 'slow_source']},
                {'data_type': 'market_data', 'symbol': 'TSLA', 'sources': ['fast_source', 'unreliable_source']},
                {'data_type': 'market_data', 'symbol': 'MSFT', 'sources': ['slow_source', 'unreliable_source']}
            ]
            
            start_time = time.time()
            batch_results = data_source_optimizer.batch_fetch_with_load_balancing(batch_requests)
            batch_time = time.time() - start_time
            
            # 获取性能报告
            performance_report = data_source_optimizer.get_performance_report()
            
            # 计算成功率
            success_count = sum(1 for r in test_results if r['success'])
            success_rate = success_count / len(test_results) * 100
            
            return {
                'status': 'success',
                'optimal_sources': optimal_sources,
                'test_results': test_results,
                'batch_results': batch_results,
                'batch_execution_time': batch_time,
                'success_rate': success_rate,
                'performance_report': performance_report,
                'test_passed': success_rate >= 60  # 至少60%成功率
            }
            
        except Exception as e:
            logger.error(f"❌ 数据源优化器测试失败: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'test_passed': False
            }
    
    def test_performance_monitor(self) -> Dict[str, Any]:
        """测试性能监控器"""
        try:
            performance_monitor = get_performance_monitor(
                monitoring_interval=5,  # 5秒间隔用于测试
                history_size=100
            )
            
            # 启动监控
            performance_monitor.start_monitoring()
            
            # 模拟一些性能数据
            for i in range(10):
                # 记录请求时间
                response_time = random.uniform(0.1, 3.0)
                performance_monitor.record_request_time(response_time)
                
                # 记录缓存命中/未命中
                if random.random() > 0.3:
                    performance_monitor.record_cache_hit()
                else:
                    performance_monitor.record_cache_miss()
                
                # 偶尔记录错误
                if random.random() < 0.1:
                    performance_monitor.record_error('test_error')
                
                time.sleep(0.1)
            
            # 等待监控数据收集
            time.sleep(6)
            
            # 获取当前状态
            current_status = performance_monitor.get_current_status()
            
            # 获取性能摘要
            performance_summary = performance_monitor.get_performance_summary(hours=1)
            
            # 生成优化建议
            optimization_recommendations = performance_monitor.generate_optimization_recommendations()
            
            # 停止监控
            performance_monitor.stop_monitoring()
            
            return {
                'status': 'success',
                'current_status': current_status,
                'performance_summary': performance_summary,
                'optimization_recommendations': optimization_recommendations,
                'monitoring_data_points': current_status.get('data_points', {}),
                'test_passed': current_status.get('monitoring_active') is not None
            }
            
        except Exception as e:
            logger.error(f"❌ 性能监控器测试失败: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'test_passed': False
            }
    
    def test_optimization_manager(self) -> Dict[str, Any]:
        """测试优化管理器"""
        try:
            optimization_manager = get_optimization_manager(
                enable_parallel_processing=True,
                enable_enhanced_caching=True,
                enable_data_source_optimization=True,
                enable_performance_monitoring=True,
                auto_optimization=False  # 测试时禁用自动优化
            )
            
            # 初始化组件
            optimization_manager.initialize_components()
            
            # 模拟分析师配置
            def mock_analyst(company, date, **kwargs):
                time.sleep(random.uniform(0.3, 0.8))
                return f"分析结果: {company} - {date}"
            
            analysts_config = {
                'analyst_1': {'function': mock_analyst, 'args': {}},
                'analyst_2': {'function': mock_analyst, 'args': {}}
            }
            
            # 测试优化交易执行
            start_time = time.time()
            trading_optimization_result = optimization_manager.optimize_trading_execution(
                'AAPL',
                '2024-01-15',
                analysts_config
            )
            trading_optimization_time = time.time() - start_time
            
            # 测试数据获取优化
            def mock_fetch_function(symbol, **kwargs):
                time.sleep(random.uniform(0.2, 0.6))
                return {'symbol': symbol, 'data': 'mock_data'}
            
            def mock_health_check():
                return True
            
            # 为数据源优化器注册模拟数据源
            if optimization_manager.data_source_optimizer:
                optimization_manager.data_source_optimizer.register_data_source(
                    'mock_source',
                    mock_fetch_function,
                    priority=8,
                    max_requests_per_minute=100,
                    timeout=5,
                    health_check_function=mock_health_check
                )

            data_requests = [
                {'data_type': 'market_data', 'symbol': 'AAPL', 'sources': ['mock_source']},
                {'data_type': 'market_data', 'symbol': 'TSLA', 'sources': ['mock_source']}
            ]
            
            start_time = time.time()
            data_optimization_result = optimization_manager.optimize_data_fetching(data_requests)
            data_optimization_time = time.time() - start_time
            
            # 获取优化报告
            optimization_report = optimization_manager.get_optimization_report()
            
            # 关闭优化管理器
            optimization_manager.close()
            
            return {
                'status': 'success',
                'trading_optimization_result': trading_optimization_result,
                'trading_optimization_time': trading_optimization_time,
                'data_optimization_result': data_optimization_result,
                'data_optimization_time': data_optimization_time,
                'optimization_report': optimization_report,
                'test_passed': (
                    trading_optimization_result.get('status') in ['success', 'partial_success'] and
                    data_optimization_result.get('status') == 'success'
                )
            }
            
        except Exception as e:
            logger.error(f"❌ 优化管理器测试失败: {e}")
            return {
                'status': 'failed',
                'error': str(e),
                'test_passed': False
            }
    
    def generate_test_summary(self, total_time: float) -> Dict[str, Any]:
        """生成测试摘要"""
        passed_tests = sum(
            1 for component_result in self.test_results.values() 
            if isinstance(component_result, dict) and component_result.get('test_passed', False)
        )
        
        total_tests = len([r for r in self.test_results.values() if isinstance(r, dict)])
        
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0
        
        return {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': total_tests - passed_tests,
            'success_rate': success_rate,
            'total_execution_time': total_time,
            'status': 'success' if success_rate >= 80 else 'partial_success' if success_rate >= 60 else 'failed',
            'timestamp': datetime.now().isoformat()
        }
    
    def print_test_results(self):
        """打印测试结果"""
        print("\n" + "="*80)
        print("🚀 TradingAgents 性能优化测试报告")
        print("="*80)
        
        summary = self.test_results.get('overall_summary', {})
        print(f"\n📊 总体摘要:")
        print(f"   状态: {summary.get('status', 'unknown')}")
        print(f"   总测试数: {summary.get('total_tests', 0)}")
        print(f"   通过测试: {summary.get('passed_tests', 0)}")
        print(f"   失败测试: {summary.get('failed_tests', 0)}")
        print(f"   成功率: {summary.get('success_rate', 0):.1f}%")
        print(f"   总耗时: {summary.get('total_execution_time', 0):.2f}s")
        
        print("\n📋 详细结果:")
        
        for component, result in self.test_results.items():
            if component == 'overall_summary' or not isinstance(result, dict):
                continue
            
            status_icon = "✅" if result.get('test_passed', False) else "❌"
            print(f"\n{status_icon} {component}:")
            print(f"   状态: {result.get('status', 'unknown')}")
            
            if component == 'parallel_analyzer':
                improvement = result.get('performance_improvement_percent', 0)
                print(f"   性能提升: {improvement:.1f}%")
                print(f"   并行耗时: {result.get('parallel_execution_time', 0):.2f}s")
                print(f"   顺序耗时: {result.get('sequential_execution_time', 0):.2f}s")
            
            elif component == 'enhanced_cache':
                speedup = result.get('cache_speedup_percent', 0)
                print(f"   缓存加速: {speedup:.1f}%")
                print(f"   首次访问: {result.get('first_access_time', 0):.2f}s")
                print(f"   缓存命中: {result.get('second_access_time', 0):.2f}s")
            
            elif component == 'data_source_optimizer':
                success_rate = result.get('success_rate', 0)
                print(f"   成功率: {success_rate:.1f}%")
                print(f"   批量耗时: {result.get('batch_execution_time', 0):.2f}s")
            
            elif component == 'performance_monitor':
                data_points = result.get('monitoring_data_points', {})
                print(f"   监控数据点: {data_points}")
            
            elif component == 'optimization_manager':
                trading_time = result.get('trading_optimization_time', 0)
                data_time = result.get('data_optimization_time', 0)
                print(f"   交易优化耗时: {trading_time:.2f}s")
                print(f"   数据优化耗时: {data_time:.2f}s")
            
            if 'error' in result:
                print(f"   错误: {result['error']}")
        
        print("\n" + "="*80)
        
        if summary.get('success_rate', 0) >= 80:
            print("🎉 测试结果: 优秀! 所有优化组件工作正常")
        elif summary.get('success_rate', 0) >= 60:
            print("⚠️ 测试结果: 良好，部分组件需要调整")
        else:
            print("❌ 测试结果: 需要修复，多个组件存在问题")
        
        print("="*80)


def main():
    """主函数"""
    print("🚀 开始TradingAgents性能优化测试")
    
    tester = OptimizationTester()
    
    try:
        # 运行所有测试
        results = tester.run_all_tests()
        
        # 打印结果
        tester.print_test_results()
        
        # 保存结果到文件
        import json
        with open('optimization_test_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"\n📄 详细测试结果已保存到: optimization_test_results.json")
        
    except Exception as e:
        logger.error(f"❌ 测试执行失败: {e}")
        print(f"\n❌ 测试失败: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())