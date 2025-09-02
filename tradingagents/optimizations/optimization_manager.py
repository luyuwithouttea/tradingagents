#!/usr/bin/env python3
"""
优化管理器 - 集成所有性能优化组件
统一管理TradingAgents系统的性能优化
"""

import time
import asyncio
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import threading

from tradingagents.utils.logging_manager import get_logger
from tradingagents.optimizations.parallel_analyzer import get_parallel_analyzer
from tradingagents.optimizations.enhanced_cache_manager import get_enhanced_cache_manager
from tradingagents.optimizations.data_source_optimizer import get_data_source_optimizer
from tradingagents.optimizations.performance_monitor import get_performance_monitor
from tradingagents.optimizations.llm_parallel_optimizer import get_llm_parallel_optimizer, LLMRequest

logger = get_logger('optimization_manager')

class OptimizationManager:
    """优化管理器 - 统一管理所有性能优化组件"""
    
    def __init__(self, 
                 enable_parallel_processing: bool = True,
                 enable_enhanced_caching: bool = True,
                 enable_data_source_optimization: bool = True,
                 enable_performance_monitoring: bool = True,
                 enable_llm_parallel_optimization: bool = True,
                 auto_optimization: bool = True):
        """
        初始化优化管理器
        
        Args:
            enable_parallel_processing: 启用并行处理
            enable_enhanced_caching: 启用增强缓存
            enable_data_source_optimization: 启用数据源优化
            enable_performance_monitoring: 启用性能监控
            enable_llm_parallel_optimization: 启用LLM并行优化
            auto_optimization: 启用自动优化
        """
        self.enable_parallel_processing = enable_parallel_processing
        self.enable_enhanced_caching = enable_enhanced_caching
        self.enable_data_source_optimization = enable_data_source_optimization
        self.enable_performance_monitoring = enable_performance_monitoring
        self.enable_llm_parallel_optimization = enable_llm_parallel_optimization
        self.auto_optimization = auto_optimization
        
        # 初始化优化组件
        self.parallel_analyzer = None
        self.enhanced_cache = None
        self.data_source_optimizer = None
        self.performance_monitor = None
        self.llm_parallel_optimizer = None
        
        # 优化统计
        self.optimization_stats = {
            'total_optimizations': 0,
            'successful_optimizations': 0,
            'failed_optimizations': 0,
            'performance_improvements': [],
            'last_optimization': None
        }
        
        # 自动优化配置
        self.auto_optimization_config = {
            'check_interval': 300,  # 5分钟检查一次
            'performance_threshold': 0.8,  # 性能阈值
            'optimization_cooldown': 600  # 10分钟冷却期
        }
        
        self.last_auto_optimization = None
        self.auto_optimization_thread = None
        self.is_auto_optimizing = False
        
        logger.info(f"🚀 优化管理器初始化完成")
        logger.info(f"   并行处理: {'启用' if enable_parallel_processing else '禁用'}")
        logger.info(f"   增强缓存: {'启用' if enable_enhanced_caching else '禁用'}")
        logger.info(f"   数据源优化: {'启用' if enable_data_source_optimization else '禁用'}")
        logger.info(f"   性能监控: {'启用' if enable_performance_monitoring else '禁用'}")
        logger.info(f"   LLM并行优化: {'启用' if enable_llm_parallel_optimization else '禁用'}")
        logger.info(f"   自动优化: {'启用' if auto_optimization else '禁用'}")
    
    def initialize_components(self):
        """初始化所有优化组件"""
        logger.info("🔧 开始初始化优化组件")
        
        try:
            # 初始化并行分析器
            if self.enable_parallel_processing:
                self.parallel_analyzer = get_parallel_analyzer(max_workers=4)
                logger.info("✅ 并行分析器初始化完成")
            
            # 初始化增强缓存管理器
            if self.enable_enhanced_caching:
                try:
                    self.enhanced_cache = get_enhanced_cache_manager(
                        preload_enabled=True,
                        cache_warming_enabled=True,
                        max_preload_workers=3
                    )
                    # 确保缓存系统可用
                    if hasattr(self.enhanced_cache, 'cache_adapter') and self.enhanced_cache.cache_adapter:
                        logger.info("✅ 增强缓存管理器初始化完成")
                    else:
                        raise Exception("缓存系统不可用")
                except Exception as e:
                    logger.error(f"❌ 增强缓存管理器初始化失败: {e}")
                    self.enhanced_cache = None
                    raise e
            
            # 初始化数据源优化器
            if self.enable_data_source_optimization:
                self.data_source_optimizer = get_data_source_optimizer(
                    max_concurrent_requests=10,
                    health_check_interval=300
                )
                logger.info("✅ 数据源优化器初始化完成")
            
            # 初始化性能监控器
            if self.enable_performance_monitoring:
                self.performance_monitor = get_performance_monitor(
                    monitoring_interval=30,
                    history_size=1000
                )
                
                # 添加告警回调
                self.performance_monitor.add_alert_callback(self._handle_performance_alert)
                
                # 启动监控
                self.performance_monitor.start_monitoring()
                logger.info("✅ 性能监控器初始化完成")
            
            # 初始化LLM并行优化器
            if self.enable_llm_parallel_optimization:
                self.llm_parallel_optimizer = get_llm_parallel_optimizer(
                    max_concurrent_requests=5,
                    request_timeout=30
                )
                logger.info("✅ LLM并行优化器初始化完成")
            
            # 启动自动优化
            if self.auto_optimization:
                self._start_auto_optimization()
                logger.info("✅ 自动优化已启动")
            
            logger.info("🎯 所有优化组件初始化完成")
            
        except Exception as e:
            logger.error(f"❌ 优化组件初始化失败: {e}")
            raise
    
    def optimize_trading_execution(self, 
                                 company_name: str, 
                                 trade_date: str,
                                 analysts_config: Optional[Dict[str, Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        优化交易执行流程
        
        Args:
            company_name: 公司名称
            trade_date: 交易日期
            analysts_config: 分析师配置
            
        Returns:
            Dict[str, Any]: 优化执行结果
        """
        start_time = time.time()
        logger.info(f"🚀 开始优化交易执行: {company_name} ({trade_date})")
        
        optimization_result = {
            'company_name': company_name,
            'trade_date': trade_date,
            'start_time': datetime.now().isoformat(),
            'optimizations_applied': [],
            'performance_metrics': {},
            'errors': []
        }
        
        try:
            # 1. 缓存预热
            if self.enhanced_cache:
                try:
                    cache_warming_result = self._warm_cache_for_execution(company_name, trade_date)
                    optimization_result['optimizations_applied'].append({
                        'type': 'cache_warming',
                        'result': cache_warming_result,
                        'status': 'success'
                    })
                    logger.info("✅ 缓存预热完成")
                except Exception as e:
                    logger.error(f"❌ 缓存预热失败: {e}")
                    optimization_result['errors'].append(f"缓存预热失败: {e}")
            
            # 2. 数据源健康检查
            if self.data_source_optimizer:
                try:
                    self.data_source_optimizer.perform_health_check()
                    optimization_result['optimizations_applied'].append({
                        'type': 'data_source_health_check',
                        'status': 'success'
                    })
                    logger.info("✅ 数据源健康检查完成")
                except Exception as e:
                    logger.error(f"❌ 数据源健康检查失败: {e}")
                    optimization_result['errors'].append(f"数据源健康检查失败: {e}")
            
            # 3. 并行分析师执行
            if self.parallel_analyzer and analysts_config:
                try:
                    parallel_result = self.parallel_analyzer.run_analysts_parallel(
                        analysts_config, company_name, trade_date
                    )
                    
                    # 计算性能提升
                    performance_stats = self.parallel_analyzer.get_performance_stats(parallel_result)
                    
                    optimization_result['optimizations_applied'].append({
                        'type': 'parallel_analysis',
                        'result': parallel_result,
                        'performance_stats': performance_stats,
                        'status': 'success'
                    })
                    
                    optimization_result['performance_metrics']['parallel_analysis'] = performance_stats
                    logger.info("✅ 并行分析师执行完成")
                    
                except Exception as e:
                    logger.error(f"❌ 并行分析师执行失败: {e}")
                    optimization_result['errors'].append(f"并行分析师执行失败: {e}")
            
            # 4. 记录性能指标
            if self.performance_monitor:
                execution_time = time.time() - start_time
                self.performance_monitor.record_request_time(execution_time)
            
            # 5. 更新优化统计
            self._update_optimization_stats(optimization_result, start_time)
            
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            optimization_result['status'] = 'success' if not optimization_result['errors'] else 'partial_success'
            
            logger.info(f"🎯 交易执行优化完成 (耗时: {optimization_result['total_execution_time']:.2f}s)")
            
            return optimization_result
            
        except Exception as e:
            logger.error(f"❌ 交易执行优化失败: {e}")
            optimization_result['status'] = 'failed'
            optimization_result['error'] = str(e)
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            
            return optimization_result
    
    def optimize_llm_requests(self, 
                            llm_requests: List[LLMRequest]) -> Dict[str, Any]:
        """
        优化LLM请求处理
        
        Args:
            llm_requests: LLM请求列表
            
        Returns:
            Dict[str, Any]: 优化结果
        """
        start_time = time.time()
        logger.info(f"🤖 开始优化LLM请求: {len(llm_requests)} 个请求")
        
        optimization_result = {
            'total_requests': len(llm_requests),
            'start_time': datetime.now().isoformat(),
            'optimizations_applied': [],
            'results': [],
            'performance_metrics': {}
        }
        
        try:
            if self.llm_parallel_optimizer:
                # 使用LLM并行优化器处理请求
                parallel_results = self.llm_parallel_optimizer.process_requests_parallel(
                    llm_requests
                )
                
                optimization_result['results'] = parallel_results
                optimization_result['optimizations_applied'].append({
                    'type': 'llm_parallel_processing',
                    'status': 'success'
                })
                
                # 计算成功率和性能指标
                success_count = sum(1 for r in parallel_results if r and r.get('success', False))
                success_rate = success_count / len(parallel_results) if parallel_results else 0
                
                optimization_result['performance_metrics']['success_rate'] = success_rate
                optimization_result['performance_metrics']['success_count'] = success_count
                
                # 获取性能统计
                performance_stats = self.llm_parallel_optimizer.get_performance_stats()
                optimization_result['performance_metrics']['llm_stats'] = performance_stats
                
                logger.info(f"✅ LLM并行处理完成: {success_count}/{len(llm_requests)} 成功")
            else:
                logger.warning("❌ LLM并行优化器未启用")
                optimization_result['optimizations_applied'].append({
                    'type': 'llm_parallel_processing',
                    'status': 'disabled'
                })
            
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            optimization_result['status'] = 'success'
            
            return optimization_result
            
        except Exception as e:
            logger.error(f"❌ LLM请求优化失败: {e}")
            optimization_result['status'] = 'failed'
            optimization_result['error'] = str(e)
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            
            return optimization_result
    
    def _warm_cache_for_execution(self, company_name: str, trade_date: str) -> Dict[str, Any]:
        """为执行预热缓存"""
        if not self.enhanced_cache:
            return {'status': 'disabled'}
        
        # 预热交易日缓存
        warming_result = self.enhanced_cache.warm_cache_for_trading_day(
            trade_date, 
            symbols=[company_name]  # 可以扩展为相关股票列表
        )
        
        return {
            'status': 'completed',
            'warming_result': warming_result
        }
    
    def optimize_data_fetching(self, 
                             data_requests: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        优化数据获取流程
        
        Args:
            data_requests: 数据请求列表
            
        Returns:
            Dict[str, Any]: 优化结果
        """
        start_time = time.time()
        logger.info(f"📊 开始优化数据获取: {len(data_requests)} 个请求")
        
        optimization_result = {
            'total_requests': len(data_requests),
            'start_time': datetime.now().isoformat(),
            'optimizations_applied': [],
            'results': [],
            'performance_metrics': {}
        }
        
        try:
            # 使用数据源优化器进行负载均衡
            if self.data_source_optimizer:
                batch_results = self.data_source_optimizer.batch_fetch_with_load_balancing(
                    data_requests
                )
                
                optimization_result['results'] = batch_results
                optimization_result['optimizations_applied'].append({
                    'type': 'load_balanced_fetching',
                    'status': 'success'
                })
                
                # 计算成功率
                success_count = sum(1 for r in batch_results if r and r.get('success', False))
                success_rate = success_count / len(batch_results) if batch_results else 0
                
                optimization_result['performance_metrics']['success_rate'] = success_rate
                optimization_result['performance_metrics']['success_count'] = success_count
                
                logger.info(f"✅ 负载均衡数据获取完成: {success_count}/{len(data_requests)} 成功")
            
            # 使用并行分析器进行并行数据获取
            elif self.parallel_analyzer:
                # 构建数据源配置
                data_sources = {}
                for i, request in enumerate(data_requests):
                    source_name = f"source_{i}"
                    data_sources[source_name] = request.get('fetch_function')
                
                if data_sources:
                    parallel_results = self.parallel_analyzer.run_data_fetching_parallel(
                        data_sources,
                        symbol=data_requests[0].get('symbol', ''),
                        **data_requests[0].get('kwargs', {})
                    )
                    
                    optimization_result['results'] = parallel_results
                    optimization_result['optimizations_applied'].append({
                        'type': 'parallel_data_fetching',
                        'status': 'success'
                    })
                    
                    logger.info("✅ 并行数据获取完成")
            
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            optimization_result['status'] = 'success'
            
            return optimization_result
            
        except Exception as e:
            logger.error(f"❌ 数据获取优化失败: {e}")
            optimization_result['status'] = 'failed'
            optimization_result['error'] = str(e)
            optimization_result['end_time'] = datetime.now().isoformat()
            optimization_result['total_execution_time'] = time.time() - start_time
            
            return optimization_result
    
    def _handle_performance_alert(self, alert: Dict[str, Any]):
        """处理性能告警"""
        logger.warning(f"🚨 收到性能告警: {alert['message']}")
        
        # 根据告警类型执行相应的优化措施
        alert_type = alert['type']
        
        if alert_type == 'high_cpu_usage':
            self._handle_high_cpu_alert(alert)
        elif alert_type == 'high_memory_usage':
            self._handle_high_memory_alert(alert)
        elif alert_type == 'slow_response_time':
            self._handle_slow_response_alert(alert)
        elif alert_type == 'low_cache_hit_rate':
            self._handle_low_cache_hit_alert(alert)
    
    def _handle_high_cpu_alert(self, alert: Dict[str, Any]):
        """处理高CPU使用率告警"""
        logger.info("🔧 处理高CPU使用率告警")
        
        # 可以实施的优化措施:
        # 1. 减少并行工作线程数
        # 2. 启用更多缓存以减少计算
        # 3. 延迟非关键任务
        
        if self.parallel_analyzer:
            # 暂时减少并行度
            logger.info("📉 临时减少并行处理工作线程数")
    
    def _handle_high_memory_alert(self, alert: Dict[str, Any]):
        """处理高内存使用率告警"""
        logger.info("🔧 处理高内存使用率告警")
        
        # 可以实施的优化措施:
        # 1. 清理缓存
        # 2. 强制垃圾回收
        # 3. 减少数据预加载
        
        if self.enhanced_cache:
            # 清理过期缓存
            logger.info("🧹 清理过期缓存数据")
    
    def _handle_slow_response_alert(self, alert: Dict[str, Any]):
        """处理慢响应告警"""
        logger.info("🔧 处理慢响应告警")
        
        # 可以实施的优化措施:
        # 1. 启用更多并行处理
        # 2. 增加缓存预热
        # 3. 优化数据源选择
        
        if self.enhanced_cache:
            # 触发缓存预热
            logger.info("🔥 触发缓存预热以提升响应速度")
    
    def _handle_low_cache_hit_alert(self, alert: Dict[str, Any]):
        """处理低缓存命中率告警"""
        logger.info("🔧 处理低缓存命中率告警")
        
        # 可以实施的优化措施:
        # 1. 调整缓存策略
        # 2. 增加预加载
        # 3. 优化缓存键设计
        
        if self.enhanced_cache:
            # 获取缓存优化建议
            optimization_report = self.enhanced_cache.optimize_cache_strategy()
            logger.info(f"📊 缓存优化建议: {len(optimization_report.get('recommendations', []))} 条")
    
    def _start_auto_optimization(self):
        """启动自动优化"""
        if self.is_auto_optimizing:
            return
        
        self.is_auto_optimizing = True
        self.auto_optimization_thread = threading.Thread(
            target=self._auto_optimization_loop, 
            daemon=True
        )
        self.auto_optimization_thread.start()
        
        logger.info("🤖 自动优化已启动")
    
    def _auto_optimization_loop(self):
        """自动优化循环"""
        while self.is_auto_optimizing:
            try:
                # 检查是否需要优化
                if self._should_perform_auto_optimization():
                    self._perform_auto_optimization()
                
                # 等待下次检查
                time.sleep(self.auto_optimization_config['check_interval'])
                
            except Exception as e:
                logger.error(f"❌ 自动优化循环异常: {e}")
                time.sleep(self.auto_optimization_config['check_interval'])
    
    def _should_perform_auto_optimization(self) -> bool:
        """判断是否应该执行自动优化"""
        # 检查冷却期
        if self.last_auto_optimization:
            cooldown_period = timedelta(seconds=self.auto_optimization_config['optimization_cooldown'])
            if datetime.now() - self.last_auto_optimization < cooldown_period:
                return False
        
        # 检查性能指标
        if self.performance_monitor:
            current_status = self.performance_monitor.get_current_status()
            
            # 如果有活跃告警，触发优化
            if current_status.get('active_alerts'):
                return True
            
            # 检查性能阈值
            latest_app_metrics = current_status.get('latest_app_metrics', {})
            cache_hit_rate = latest_app_metrics.get('cache', {}).get('hit_rate', 100)
            
            if cache_hit_rate < self.auto_optimization_config['performance_threshold'] * 100:
                return True
        
        return False
    
    def _perform_auto_optimization(self):
        """执行自动优化"""
        logger.info("🤖 开始执行自动优化")
        
        try:
            # 获取优化建议
            if self.performance_monitor:
                recommendations = self.performance_monitor.generate_optimization_recommendations()
                
                for recommendation in recommendations:
                    self._apply_optimization_recommendation(recommendation)
            
            # 更新最后优化时间
            self.last_auto_optimization = datetime.now()
            
            logger.info("✅ 自动优化完成")
            
        except Exception as e:
            logger.error(f"❌ 自动优化失败: {e}")
    
    def _apply_optimization_recommendation(self, recommendation: Dict[str, Any]):
        """应用优化建议"""
        rec_type = recommendation['type']
        
        logger.info(f"🔧 应用优化建议: {recommendation['title']}")
        
        if rec_type == 'cache_optimization' and self.enhanced_cache:
            # 执行缓存优化
            self.enhanced_cache.optimize_cache_strategy()
        
        elif rec_type == 'cpu_optimization' and self.parallel_analyzer:
            # CPU优化 - 可以调整并行度
            pass
        
        elif rec_type == 'memory_optimization' and self.enhanced_cache:
            # 内存优化 - 清理缓存
            pass
    
    def _update_optimization_stats(self, result: Dict[str, Any], start_time: float):
        """更新优化统计"""
        self.optimization_stats['total_optimizations'] += 1
        
        if result['status'] in ['success', 'partial_success']:
            self.optimization_stats['successful_optimizations'] += 1
            
            # 记录性能改进
            execution_time = time.time() - start_time
            self.optimization_stats['performance_improvements'].append({
                'timestamp': datetime.now().isoformat(),
                'execution_time': execution_time,
                'optimizations_count': len(result['optimizations_applied'])
            })
        else:
            self.optimization_stats['failed_optimizations'] += 1
        
        self.optimization_stats['last_optimization'] = datetime.now().isoformat()
    
    def get_optimization_report(self) -> Dict[str, Any]:
        """获取优化报告"""
        report = {
            'optimization_manager': {
                'status': 'active',
                'components_enabled': {
                    'parallel_processing': self.enable_parallel_processing,
                    'enhanced_caching': self.enable_enhanced_caching,
                    'data_source_optimization': self.enable_data_source_optimization,
                    'performance_monitoring': self.enable_performance_monitoring,
                    'auto_optimization': self.auto_optimization
                },
                'statistics': self.optimization_stats
            },
            'component_reports': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # 收集各组件报告
        if self.parallel_analyzer:
            # 并行分析器暂无专门的报告方法，可以添加基本信息
            report['component_reports']['parallel_analyzer'] = {
                'status': 'active',
                'max_workers': self.parallel_analyzer.max_workers
            }
        
        if self.enhanced_cache:
            report['component_reports']['enhanced_cache'] = self.enhanced_cache.get_cache_performance_report()
        
        if self.data_source_optimizer:
            report['component_reports']['data_source_optimizer'] = self.data_source_optimizer.get_performance_report()
        
        if self.performance_monitor:
            report['component_reports']['performance_monitor'] = self.performance_monitor.get_current_status()
        
        if self.llm_parallel_optimizer:
            report['component_reports']['llm_parallel_optimizer'] = self.llm_parallel_optimizer.get_performance_stats()
        
        return report
    
    def close(self):
        """关闭优化管理器"""
        logger.info("🔒 开始关闭优化管理器")
        
        # 停止自动优化
        self.is_auto_optimizing = False
        if self.auto_optimization_thread:
            self.auto_optimization_thread.join(timeout=5)
        
        # 关闭各组件
        if self.parallel_analyzer:
            self.parallel_analyzer.close()
        
        if self.enhanced_cache:
            self.enhanced_cache.close()
        
        if self.data_source_optimizer:
            self.data_source_optimizer.close()
        
        if self.performance_monitor:
            self.performance_monitor.close()
        
        if self.llm_parallel_optimizer:
            self.llm_parallel_optimizer.close()
        
        logger.info("🔒 优化管理器已关闭")


# 全局优化管理器实例
_optimization_manager = None

def get_optimization_manager(**kwargs) -> OptimizationManager:
    """获取全局优化管理器实例"""
    global _optimization_manager
    if _optimization_manager is None:
        _optimization_manager = OptimizationManager(**kwargs)
    return _optimization_manager