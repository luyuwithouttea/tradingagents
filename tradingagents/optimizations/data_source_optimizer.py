#!/usr/bin/env python3
"""
数据源优化器 - 实现智能数据源选择和负载均衡
提升TradingAgents系统的数据获取性能
"""

import time
import asyncio
from typing import Dict, List, Any, Optional, Callable, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import random

from tradingagents.utils.logging_manager import get_logger

logger = get_logger('data_source_optimizer')

class DataSourceOptimizer:
    """数据源优化器 - 智能选择和负载均衡"""
    
    def __init__(self, 
                 max_concurrent_requests: int = 10,
                 health_check_interval: int = 300,  # 5分钟
                 response_time_window: int = 100):
        """
        初始化数据源优化器
        
        Args:
            max_concurrent_requests: 最大并发请求数
            health_check_interval: 健康检查间隔（秒）
            response_time_window: 响应时间窗口大小
        """
        self.max_concurrent_requests = max_concurrent_requests
        self.health_check_interval = health_check_interval
        self.response_time_window = response_time_window
        
        # 数据源注册表
        self.data_sources = {}
        
        # 性能统计
        self.response_times = defaultdict(lambda: deque(maxlen=response_time_window))
        self.success_rates = defaultdict(lambda: {'success': 0, 'total': 0})
        self.error_counts = defaultdict(int)
        self.last_error_time = defaultdict(lambda: None)
        
        # 负载均衡
        self.request_counts = defaultdict(int)
        self.active_requests = defaultdict(int)
        
        # 健康状态
        self.health_status = defaultdict(lambda: True)
        self.last_health_check = defaultdict(lambda: datetime.now())
        
        # 线程池和锁
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent_requests)
        self.stats_lock = threading.Lock()
        
        logger.info(f"🚀 数据源优化器初始化完成")
        logger.info(f"   最大并发请求: {max_concurrent_requests}")
        logger.info(f"   健康检查间隔: {health_check_interval}s")
        logger.info(f"   响应时间窗口: {response_time_window}")
    
    def register_data_source(self, 
                           source_name: str, 
                           fetch_function: Callable,
                           priority: int = 1,
                           max_requests_per_minute: int = 60,
                           timeout: int = 30,
                           retry_count: int = 3,
                           health_check_function: Optional[Callable] = None):
        """
        注册数据源
        
        Args:
            source_name: 数据源名称
            fetch_function: 数据获取函数
            priority: 优先级 (1-10, 数字越大优先级越高)
            max_requests_per_minute: 每分钟最大请求数
            timeout: 超时时间（秒）
            retry_count: 重试次数
            health_check_function: 健康检查函数
        """
        self.data_sources[source_name] = {
            'fetch_function': fetch_function,
            'priority': priority,
            'max_requests_per_minute': max_requests_per_minute,
            'timeout': timeout,
            'retry_count': retry_count,
            'health_check_function': health_check_function,
            'registered_at': datetime.now()
        }
        
        logger.info(f"📡 数据源已注册: {source_name} (优先级: {priority})")
    
    def get_optimal_data_source(self, 
                              data_type: str, 
                              available_sources: Optional[List[str]] = None) -> Optional[str]:
        """
        获取最优数据源
        
        Args:
            data_type: 数据类型
            available_sources: 可用数据源列表，None表示使用所有注册的数据源
            
        Returns:
            Optional[str]: 最优数据源名称
        """
        if available_sources is None:
            available_sources = list(self.data_sources.keys())
        
        # 过滤健康的数据源
        healthy_sources = [
            source for source in available_sources 
            if self.health_status[source] and source in self.data_sources
        ]
        
        if not healthy_sources:
            logger.warning(f"⚠️ 没有健康的数据源可用于 {data_type}")
            return None
        
        # 计算每个数据源的得分
        source_scores = {}
        
        for source in healthy_sources:
            score = self._calculate_source_score(source)
            source_scores[source] = score
        
        # 选择得分最高的数据源
        optimal_source = max(source_scores, key=source_scores.get)
        
        logger.debug(f"🎯 最优数据源选择: {optimal_source} (得分: {source_scores[optimal_source]:.2f})")
        
        return optimal_source
    
    def _calculate_source_score(self, source_name: str) -> float:
        """
        计算数据源得分
        
        Args:
            source_name: 数据源名称
            
        Returns:
            float: 数据源得分
        """
        source_config = self.data_sources[source_name]
        
        # 基础优先级得分 (0-10)
        priority_score = source_config['priority']
        
        # 响应时间得分 (0-10)
        avg_response_time = self._get_average_response_time(source_name)
        if avg_response_time > 0:
            # 响应时间越短得分越高
            response_time_score = max(0, 10 - (avg_response_time / 2))
        else:
            response_time_score = 5  # 默认中等得分
        
        # 成功率得分 (0-10)
        success_rate = self._get_success_rate(source_name)
        success_rate_score = success_rate * 10
        
        # 负载得分 (0-10)
        load_score = self._get_load_score(source_name)
        
        # 错误惩罚
        error_penalty = min(self.error_counts[source_name] * 0.5, 5)
        
        # 综合得分
        total_score = (
            priority_score * 0.3 +
            response_time_score * 0.25 +
            success_rate_score * 0.25 +
            load_score * 0.2
        ) - error_penalty
        
        return max(0, total_score)
    
    def _get_average_response_time(self, source_name: str) -> float:
        """获取平均响应时间"""
        response_times = self.response_times[source_name]
        if response_times:
            return sum(response_times) / len(response_times)
        return 0
    
    def _get_success_rate(self, source_name: str) -> float:
        """获取成功率"""
        stats = self.success_rates[source_name]
        if stats['total'] > 0:
            return stats['success'] / stats['total']
        return 1.0  # 默认100%成功率
    
    def _get_load_score(self, source_name: str) -> float:
        """获取负载得分"""
        active_requests = self.active_requests[source_name]
        max_requests = self.data_sources[source_name]['max_requests_per_minute']
        
        # 活跃请求越少得分越高
        if max_requests > 0:
            load_ratio = active_requests / max_requests
            return max(0, 10 - (load_ratio * 10))
        return 5
    
    def fetch_data_with_optimization(self, 
                                   data_type: str, 
                                   symbol: str,
                                   available_sources: Optional[List[str]] = None,
                                   fallback_enabled: bool = True,
                                   **kwargs) -> Tuple[Any, str, Dict[str, Any]]:
        """
        使用优化策略获取数据
        
        Args:
            data_type: 数据类型
            symbol: 股票代码
            available_sources: 可用数据源列表
            fallback_enabled: 是否启用降级策略
            **kwargs: 额外参数
            
        Returns:
            Tuple[Any, str, Dict[str, Any]]: (数据, 使用的数据源, 元数据)
        """
        start_time = time.time()
        
        # 选择最优数据源
        optimal_source = self.get_optimal_data_source(data_type, available_sources)
        
        if not optimal_source:
            raise Exception(f"没有可用的数据源获取 {data_type} 数据")
        
        # 尝试获取数据
        try:
            data, metadata = self._fetch_from_source(optimal_source, symbol, **kwargs)
            
            execution_time = time.time() - start_time
            metadata.update({
                'source_used': optimal_source,
                'execution_time': execution_time,
                'fallback_used': False
            })
            
            logger.info(f"✅ 数据获取成功: {data_type} from {optimal_source} (耗时: {execution_time:.2f}s)")
            
            return data, optimal_source, metadata
            
        except Exception as e:
            logger.warning(f"⚠️ 主数据源失败: {optimal_source} - {e}")
            
            # 降级策略
            if fallback_enabled and available_sources:
                fallback_sources = [s for s in available_sources if s != optimal_source]
                
                for fallback_source in fallback_sources:
                    if not self.health_status[fallback_source]:
                        continue
                    
                    try:
                        logger.info(f"🔄 尝试降级数据源: {fallback_source}")
                        data, metadata = self._fetch_from_source(fallback_source, symbol, **kwargs)
                        
                        execution_time = time.time() - start_time
                        metadata.update({
                            'source_used': fallback_source,
                            'execution_time': execution_time,
                            'fallback_used': True,
                            'primary_source_error': str(e)
                        })
                        
                        logger.info(f"✅ 降级数据获取成功: {data_type} from {fallback_source}")
                        
                        return data, fallback_source, metadata
                        
                    except Exception as fallback_error:
                        logger.warning(f"⚠️ 降级数据源也失败: {fallback_source} - {fallback_error}")
                        continue
            
            # 所有数据源都失败
            execution_time = time.time() - start_time
            raise Exception(f"所有数据源都无法获取 {data_type} 数据: {e}")
    
    def _fetch_from_source(self, 
                          source_name: str, 
                          symbol: str, 
                          **kwargs) -> Tuple[Any, Dict[str, Any]]:
        """
        从指定数据源获取数据
        
        Args:
            source_name: 数据源名称
            symbol: 股票代码
            **kwargs: 额外参数
            
        Returns:
            Tuple[Any, Dict[str, Any]]: (数据, 元数据)
        """
        source_config = self.data_sources[source_name]
        fetch_function = source_config['fetch_function']
        timeout = source_config['timeout']
        retry_count = source_config['retry_count']
        
        start_time = time.time()
        
        # 更新活跃请求计数
        with self.stats_lock:
            self.active_requests[source_name] += 1
            self.request_counts[source_name] += 1
        
        try:
            # 执行数据获取（带重试）
            last_error = None
            for attempt in range(retry_count + 1):
                try:
                    # 提交到线程池执行
                    future = self.executor.submit(fetch_function, symbol, **kwargs)
                    data = future.result(timeout=timeout)
                    
                    # 记录成功
                    execution_time = time.time() - start_time
                    self._record_success(source_name, execution_time)
                    
                    metadata = {
                        'source': source_name,
                        'attempt': attempt + 1,
                        'execution_time': execution_time,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    return data, metadata
                    
                except Exception as e:
                    last_error = e
                    if attempt < retry_count:
                        wait_time = (attempt + 1) * 0.5  # 递增等待时间
                        logger.debug(f"🔄 重试 {source_name} (第{attempt + 1}次): {e}")
                        time.sleep(wait_time)
                    continue
            
            # 所有重试都失败
            execution_time = time.time() - start_time
            self._record_failure(source_name, execution_time, last_error)
            raise last_error
            
        finally:
            # 更新活跃请求计数
            with self.stats_lock:
                self.active_requests[source_name] -= 1
    
    def _record_success(self, source_name: str, response_time: float):
        """记录成功请求"""
        with self.stats_lock:
            self.response_times[source_name].append(response_time)
            self.success_rates[source_name]['success'] += 1
            self.success_rates[source_name]['total'] += 1
            
            # 重置错误计数
            if self.error_counts[source_name] > 0:
                self.error_counts[source_name] = max(0, self.error_counts[source_name] - 1)
    
    def _record_failure(self, source_name: str, response_time: float, error: Exception):
        """记录失败请求"""
        with self.stats_lock:
            self.success_rates[source_name]['total'] += 1
            self.error_counts[source_name] += 1
            self.last_error_time[source_name] = datetime.now()
            
            # 如果错误过多，标记为不健康
            if self.error_counts[source_name] >= 5:
                self.health_status[source_name] = False
                logger.warning(f"⚠️ 数据源标记为不健康: {source_name} (连续错误: {self.error_counts[source_name]})")
    
    def batch_fetch_with_load_balancing(self, 
                                      requests: List[Dict[str, Any]],
                                      max_concurrent: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        批量获取数据并进行负载均衡
        
        Args:
            requests: 请求列表，每个请求包含 {data_type, symbol, sources, kwargs}
            max_concurrent: 最大并发数
            
        Returns:
            List[Dict[str, Any]]: 结果列表
        """
        if max_concurrent is None:
            max_concurrent = self.max_concurrent_requests
        
        logger.info(f"📦 开始批量数据获取: {len(requests)} 个请求")
        start_time = time.time()
        
        # 为每个请求分配最优数据源
        optimized_requests = []
        for i, request in enumerate(requests):
            optimal_source = self.get_optimal_data_source(
                request['data_type'], 
                request.get('sources')
            )
            
            if optimal_source:
                optimized_requests.append({
                    'index': i,
                    'source': optimal_source,
                    'request': request
                })
            else:
                logger.warning(f"⚠️ 请求 {i} 没有可用数据源")
        
        # 提交批量任务
        futures = {}
        for opt_req in optimized_requests:
            future = self.executor.submit(
                self._execute_batch_request,
                opt_req['source'],
                opt_req['request']
            )
            futures[future] = opt_req['index']
        
        # 收集结果
        results = [None] * len(requests)
        completed_count = 0
        
        for future in as_completed(futures):
            index = futures[future]
            completed_count += 1
            
            try:
                result = future.result()
                results[index] = result
                logger.debug(f"✅ [{completed_count}/{len(optimized_requests)}] 批量请求完成")
            except Exception as e:
                logger.error(f"❌ 批量请求失败 (索引 {index}): {e}")
                results[index] = {
                    'data': None,
                    'source': None,
                    'error': str(e),
                    'success': False
                }
        
        total_time = time.time() - start_time
        success_count = sum(1 for r in results if r and r.get('success', False))
        
        logger.info(f"📊 批量数据获取完成: {success_count}/{len(requests)} 成功 (耗时: {total_time:.2f}s)")
        
        return results
    
    def _execute_batch_request(self, source_name: str, request: Dict[str, Any]) -> Dict[str, Any]:
        """执行单个批量请求"""
        try:
            data, metadata = self._fetch_from_source(
                source_name,
                request['symbol'],
                **request.get('kwargs', {})
            )
            
            return {
                'data': data,
                'source': source_name,
                'metadata': metadata,
                'success': True
            }
            
        except Exception as e:
            return {
                'data': None,
                'source': source_name,
                'error': str(e),
                'success': False
            }
    
    def perform_health_check(self, source_name: Optional[str] = None):
        """
        执行健康检查
        
        Args:
            source_name: 指定数据源名称，None表示检查所有数据源
        """
        sources_to_check = [source_name] if source_name else list(self.data_sources.keys())
        
        logger.info(f"🏥 开始健康检查: {len(sources_to_check)} 个数据源")
        
        for source in sources_to_check:
            if source not in self.data_sources:
                continue
            
            source_config = self.data_sources[source]
            health_check_function = source_config.get('health_check_function')
            
            if health_check_function:
                try:
                    is_healthy = health_check_function()
                    self.health_status[source] = is_healthy
                    
                    if is_healthy:
                        # 重置错误计数
                        self.error_counts[source] = 0
                        logger.info(f"✅ {source} 健康检查通过")
                    else:
                        logger.warning(f"⚠️ {source} 健康检查失败")
                        
                except Exception as e:
                    self.health_status[source] = False
                    logger.error(f"❌ {source} 健康检查异常: {e}")
            else:
                # 没有健康检查函数，基于错误计数判断
                if self.error_counts[source] < 3:
                    self.health_status[source] = True
                else:
                    # 检查最后错误时间，如果超过一定时间则重置状态
                    last_error = self.last_error_time[source]
                    if last_error and (datetime.now() - last_error).seconds > 600:  # 10分钟
                        self.health_status[source] = True
                        self.error_counts[source] = 0
                        logger.info(f"🔄 {source} 健康状态已重置")
            
            self.last_health_check[source] = datetime.now()
    
    def get_performance_report(self) -> Dict[str, Any]:
        """
        获取性能报告
        
        Returns:
            Dict[str, Any]: 性能报告
        """
        report = {
            'data_sources': {},
            'summary': {
                'total_sources': len(self.data_sources),
                'healthy_sources': sum(self.health_status.values()),
                'total_requests': sum(self.request_counts.values()),
                'active_requests': sum(self.active_requests.values())
            },
            'timestamp': datetime.now().isoformat()
        }
        
        for source_name in self.data_sources:
            source_report = {
                'config': {
                    'priority': self.data_sources[source_name]['priority'],
                    'max_requests_per_minute': self.data_sources[source_name]['max_requests_per_minute'],
                    'timeout': self.data_sources[source_name]['timeout']
                },
                'performance': {
                    'average_response_time': self._get_average_response_time(source_name),
                    'success_rate': self._get_success_rate(source_name),
                    'total_requests': self.request_counts[source_name],
                    'active_requests': self.active_requests[source_name],
                    'error_count': self.error_counts[source_name]
                },
                'health': {
                    'is_healthy': self.health_status[source_name],
                    'last_check': self.last_health_check[source_name].isoformat() if self.last_health_check[source_name] else None,
                    'last_error': self.last_error_time[source_name].isoformat() if self.last_error_time[source_name] else None
                },
                'score': self._calculate_source_score(source_name)
            }
            
            report['data_sources'][source_name] = source_report
        
        return report
    
    def close(self):
        """关闭数据源优化器"""
        self.executor.shutdown(wait=True)
        logger.info("🔒 数据源优化器已关闭")


# 全局数据源优化器实例
_data_source_optimizer = None

def get_data_source_optimizer(**kwargs) -> DataSourceOptimizer:
    """获取全局数据源优化器实例"""
    global _data_source_optimizer
    if _data_source_optimizer is None:
        _data_source_optimizer = DataSourceOptimizer(**kwargs)
    return _data_source_optimizer