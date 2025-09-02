#!/usr/bin/env python3
"""
性能监控器 - 实时监控系统性能并提供优化建议
提升TradingAgents系统的整体性能
"""

import time
import psutil
import threading
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
import json
import os

from tradingagents.utils.logging_manager import get_logger

logger = get_logger('performance_monitor')

class PerformanceMonitor:
    """性能监控器 - 实时监控和分析"""
    
    def __init__(self, 
                 monitoring_interval: int = 30,  # 30秒
                 history_size: int = 1000,
                 alert_thresholds: Optional[Dict[str, float]] = None):
        """
        初始化性能监控器
        
        Args:
            monitoring_interval: 监控间隔（秒）
            history_size: 历史数据保存数量
            alert_thresholds: 告警阈值配置
        """
        self.monitoring_interval = monitoring_interval
        self.history_size = history_size
        
        # 默认告警阈值
        self.alert_thresholds = alert_thresholds or {
            'cpu_usage': 80.0,  # CPU使用率 %
            'memory_usage': 85.0,  # 内存使用率 %
            'response_time': 5.0,  # 响应时间 秒
            'error_rate': 10.0,  # 错误率 %
            'cache_hit_rate': 70.0  # 缓存命中率 % (最低)
        }
        
        # 监控数据存储
        self.system_metrics = deque(maxlen=history_size)
        self.application_metrics = deque(maxlen=history_size)
        self.performance_events = deque(maxlen=history_size)
        
        # 实时统计
        self.request_times = deque(maxlen=100)
        self.error_counts = defaultdict(int)
        self.cache_stats = {'hits': 0, 'misses': 0}
        
        # 监控状态
        self.is_monitoring = False
        self.monitor_thread = None
        self.stats_lock = threading.Lock()
        
        # 告警状态
        self.active_alerts = set()
        self.alert_callbacks = []
        
        logger.info(f"🚀 性能监控器初始化完成")
        logger.info(f"   监控间隔: {monitoring_interval}s")
        logger.info(f"   历史数据大小: {history_size}")
        logger.info(f"   告警阈值: {self.alert_thresholds}")
    
    def start_monitoring(self):
        """开始监控"""
        if self.is_monitoring:
            logger.warning("⚠️ 监控已在运行中")
            return
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        logger.info("🔍 性能监控已启动")
    
    def stop_monitoring(self):
        """停止监控"""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        logger.info("🛑 性能监控已停止")
    
    def _monitoring_loop(self):
        """监控循环"""
        logger.info("🔄 开始监控循环")
        
        while self.is_monitoring:
            try:
                # 收集系统指标
                system_metrics = self._collect_system_metrics()
                
                # 收集应用指标
                app_metrics = self._collect_application_metrics()
                
                # 存储指标
                timestamp = datetime.now()
                
                with self.stats_lock:
                    self.system_metrics.append({
                        'timestamp': timestamp,
                        'metrics': system_metrics
                    })
                    
                    self.application_metrics.append({
                        'timestamp': timestamp,
                        'metrics': app_metrics
                    })
                
                # 检查告警
                self._check_alerts(system_metrics, app_metrics)
                
                # 等待下一次监控
                time.sleep(self.monitoring_interval)
                
            except Exception as e:
                logger.error(f"❌ 监控循环异常: {e}")
                time.sleep(self.monitoring_interval)
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """收集系统指标"""
        try:
            # CPU指标
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # 内存指标
            memory = psutil.virtual_memory()
            
            # 磁盘指标
            disk = psutil.disk_usage('/')
            
            # 网络指标
            network = psutil.net_io_counters()
            
            # 进程指标
            process = psutil.Process()
            process_memory = process.memory_info()
            
            return {
                'cpu': {
                    'usage_percent': cpu_percent,
                    'count': cpu_count,
                    'load_avg': os.getloadavg() if hasattr(os, 'getloadavg') else None
                },
                'memory': {
                    'total': memory.total,
                    'available': memory.available,
                    'used': memory.used,
                    'usage_percent': memory.percent
                },
                'disk': {
                    'total': disk.total,
                    'used': disk.used,
                    'free': disk.free,
                    'usage_percent': (disk.used / disk.total) * 100
                },
                'network': {
                    'bytes_sent': network.bytes_sent,
                    'bytes_recv': network.bytes_recv,
                    'packets_sent': network.packets_sent,
                    'packets_recv': network.packets_recv
                },
                'process': {
                    'memory_rss': process_memory.rss,
                    'memory_vms': process_memory.vms,
                    'cpu_percent': process.cpu_percent()
                }
            }
            
        except Exception as e:
            logger.error(f"❌ 收集系统指标失败: {e}")
            return {}
    
    def _collect_application_metrics(self) -> Dict[str, Any]:
        """收集应用指标"""
        try:
            with self.stats_lock:
                # 响应时间统计
                if self.request_times:
                    avg_response_time = sum(self.request_times) / len(self.request_times)
                    max_response_time = max(self.request_times)
                    min_response_time = min(self.request_times)
                else:
                    avg_response_time = max_response_time = min_response_time = 0
                
                # 错误统计
                total_errors = sum(self.error_counts.values())
                
                # 缓存统计
                total_cache_requests = self.cache_stats['hits'] + self.cache_stats['misses']
                cache_hit_rate = (
                    self.cache_stats['hits'] / total_cache_requests * 100 
                    if total_cache_requests > 0 else 0
                )
                
                return {
                    'response_time': {
                        'average': avg_response_time,
                        'max': max_response_time,
                        'min': min_response_time,
                        'samples': len(self.request_times)
                    },
                    'errors': {
                        'total': total_errors,
                        'by_type': dict(self.error_counts)
                    },
                    'cache': {
                        'hit_rate': cache_hit_rate,
                        'hits': self.cache_stats['hits'],
                        'misses': self.cache_stats['misses'],
                        'total_requests': total_cache_requests
                    }
                }
                
        except Exception as e:
            logger.error(f"❌ 收集应用指标失败: {e}")
            return {}
    
    def _check_alerts(self, system_metrics: Dict[str, Any], app_metrics: Dict[str, Any]):
        """检查告警条件"""
        alerts_to_trigger = []
        alerts_to_clear = []
        
        # 检查CPU使用率
        cpu_usage = system_metrics.get('cpu', {}).get('usage_percent', 0)
        if cpu_usage > self.alert_thresholds['cpu_usage']:
            alert_key = 'high_cpu_usage'
            if alert_key not in self.active_alerts:
                alerts_to_trigger.append({
                    'type': alert_key,
                    'message': f'CPU使用率过高: {cpu_usage:.1f}%',
                    'value': cpu_usage,
                    'threshold': self.alert_thresholds['cpu_usage']
                })
                self.active_alerts.add(alert_key)
        else:
            alert_key = 'high_cpu_usage'
            if alert_key in self.active_alerts:
                alerts_to_clear.append(alert_key)
                self.active_alerts.remove(alert_key)
        
        # 检查内存使用率
        memory_usage = system_metrics.get('memory', {}).get('usage_percent', 0)
        if memory_usage > self.alert_thresholds['memory_usage']:
            alert_key = 'high_memory_usage'
            if alert_key not in self.active_alerts:
                alerts_to_trigger.append({
                    'type': alert_key,
                    'message': f'内存使用率过高: {memory_usage:.1f}%',
                    'value': memory_usage,
                    'threshold': self.alert_thresholds['memory_usage']
                })
                self.active_alerts.add(alert_key)
        else:
            alert_key = 'high_memory_usage'
            if alert_key in self.active_alerts:
                alerts_to_clear.append(alert_key)
                self.active_alerts.remove(alert_key)
        
        # 检查响应时间
        avg_response_time = app_metrics.get('response_time', {}).get('average', 0)
        if avg_response_time > self.alert_thresholds['response_time']:
            alert_key = 'slow_response_time'
            if alert_key not in self.active_alerts:
                alerts_to_trigger.append({
                    'type': alert_key,
                    'message': f'响应时间过慢: {avg_response_time:.2f}s',
                    'value': avg_response_time,
                    'threshold': self.alert_thresholds['response_time']
                })
                self.active_alerts.add(alert_key)
        else:
            alert_key = 'slow_response_time'
            if alert_key in self.active_alerts:
                alerts_to_clear.append(alert_key)
                self.active_alerts.remove(alert_key)
        
        # 检查缓存命中率
        cache_hit_rate = app_metrics.get('cache', {}).get('hit_rate', 100)
        if cache_hit_rate < self.alert_thresholds['cache_hit_rate']:
            alert_key = 'low_cache_hit_rate'
            if alert_key not in self.active_alerts:
                alerts_to_trigger.append({
                    'type': alert_key,
                    'message': f'缓存命中率过低: {cache_hit_rate:.1f}%',
                    'value': cache_hit_rate,
                    'threshold': self.alert_thresholds['cache_hit_rate']
                })
                self.active_alerts.add(alert_key)
        else:
            alert_key = 'low_cache_hit_rate'
            if alert_key in self.active_alerts:
                alerts_to_clear.append(alert_key)
                self.active_alerts.remove(alert_key)
        
        # 触发告警
        for alert in alerts_to_trigger:
            self._trigger_alert(alert)
        
        # 清除告警
        for alert_key in alerts_to_clear:
            self._clear_alert(alert_key)
    
    def _trigger_alert(self, alert: Dict[str, Any]):
        """触发告警"""
        logger.warning(f"🚨 告警触发: {alert['message']}")
        
        # 记录告警事件
        event = {
            'timestamp': datetime.now(),
            'type': 'alert_triggered',
            'alert': alert
        }
        
        with self.stats_lock:
            self.performance_events.append(event)
        
        # 调用告警回调
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"❌ 告警回调执行失败: {e}")
    
    def _clear_alert(self, alert_key: str):
        """清除告警"""
        logger.info(f"✅ 告警清除: {alert_key}")
        
        # 记录告警清除事件
        event = {
            'timestamp': datetime.now(),
            'type': 'alert_cleared',
            'alert_key': alert_key
        }
        
        with self.stats_lock:
            self.performance_events.append(event)
    
    def record_request_time(self, response_time: float):
        """记录请求响应时间"""
        with self.stats_lock:
            self.request_times.append(response_time)
    
    def record_error(self, error_type: str):
        """记录错误"""
        with self.stats_lock:
            self.error_counts[error_type] += 1
    
    def record_cache_hit(self):
        """记录缓存命中"""
        with self.stats_lock:
            self.cache_stats['hits'] += 1
    
    def record_cache_miss(self):
        """记录缓存未命中"""
        with self.stats_lock:
            self.cache_stats['misses'] += 1
    
    def add_alert_callback(self, callback: Callable[[Dict[str, Any]], None]):
        """添加告警回调函数"""
        self.alert_callbacks.append(callback)
        logger.info(f"📞 已添加告警回调函数")
    
    def get_current_status(self) -> Dict[str, Any]:
        """获取当前状态"""
        with self.stats_lock:
            latest_system = self.system_metrics[-1] if self.system_metrics else None
            latest_app = self.application_metrics[-1] if self.application_metrics else None
            
            return {
                'monitoring_active': self.is_monitoring,
                'active_alerts': list(self.active_alerts),
                'alert_count': len(self.active_alerts),
                'latest_system_metrics': latest_system['metrics'] if latest_system else None,
                'latest_app_metrics': latest_app['metrics'] if latest_app else None,
                'data_points': {
                    'system_metrics': len(self.system_metrics),
                    'app_metrics': len(self.application_metrics),
                    'events': len(self.performance_events)
                },
                'timestamp': datetime.now().isoformat()
            }
    
    def get_performance_summary(self, hours: int = 1) -> Dict[str, Any]:
        """获取性能摘要"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with self.stats_lock:
            # 过滤指定时间范围内的数据
            recent_system = [
                item for item in self.system_metrics 
                if item['timestamp'] > cutoff_time
            ]
            
            recent_app = [
                item for item in self.application_metrics 
                if item['timestamp'] > cutoff_time
            ]
            
            recent_events = [
                event for event in self.performance_events 
                if event['timestamp'] > cutoff_time
            ]
        
        # 计算系统指标统计
        system_summary = self._calculate_system_summary(recent_system)
        
        # 计算应用指标统计
        app_summary = self._calculate_app_summary(recent_app)
        
        # 事件统计
        event_summary = self._calculate_event_summary(recent_events)
        
        return {
            'time_range': f'最近 {hours} 小时',
            'system_summary': system_summary,
            'application_summary': app_summary,
            'event_summary': event_summary,
            'data_points': len(recent_system),
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_system_summary(self, system_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算系统指标摘要"""
        if not system_data:
            return {}
        
        cpu_values = [item['metrics'].get('cpu', {}).get('usage_percent', 0) for item in system_data]
        memory_values = [item['metrics'].get('memory', {}).get('usage_percent', 0) for item in system_data]
        
        return {
            'cpu': {
                'average': sum(cpu_values) / len(cpu_values) if cpu_values else 0,
                'max': max(cpu_values) if cpu_values else 0,
                'min': min(cpu_values) if cpu_values else 0
            },
            'memory': {
                'average': sum(memory_values) / len(memory_values) if memory_values else 0,
                'max': max(memory_values) if memory_values else 0,
                'min': min(memory_values) if memory_values else 0
            }
        }
    
    def _calculate_app_summary(self, app_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算应用指标摘要"""
        if not app_data:
            return {}
        
        response_times = [item['metrics'].get('response_time', {}).get('average', 0) for item in app_data]
        cache_hit_rates = [item['metrics'].get('cache', {}).get('hit_rate', 0) for item in app_data]
        
        return {
            'response_time': {
                'average': sum(response_times) / len(response_times) if response_times else 0,
                'max': max(response_times) if response_times else 0,
                'min': min(response_times) if response_times else 0
            },
            'cache_hit_rate': {
                'average': sum(cache_hit_rates) / len(cache_hit_rates) if cache_hit_rates else 0,
                'max': max(cache_hit_rates) if cache_hit_rates else 0,
                'min': min(cache_hit_rates) if cache_hit_rates else 0
            }
        }
    
    def _calculate_event_summary(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """计算事件摘要"""
        alert_triggered = sum(1 for event in events if event['type'] == 'alert_triggered')
        alert_cleared = sum(1 for event in events if event['type'] == 'alert_cleared')
        
        return {
            'total_events': len(events),
            'alerts_triggered': alert_triggered,
            'alerts_cleared': alert_cleared
        }
    
    def generate_optimization_recommendations(self) -> List[Dict[str, Any]]:
        """生成优化建议"""
        recommendations = []
        
        # 获取最新状态
        current_status = self.get_current_status()
        latest_system = current_status.get('latest_system_metrics', {})
        latest_app = current_status.get('latest_app_metrics', {})
        
        # CPU优化建议
        cpu_usage = latest_system.get('cpu', {}).get('usage_percent', 0)
        if cpu_usage > 70:
            recommendations.append({
                'type': 'cpu_optimization',
                'priority': 'high' if cpu_usage > 85 else 'medium',
                'title': 'CPU使用率优化',
                'description': f'当前CPU使用率 {cpu_usage:.1f}%，建议优化计算密集型操作',
                'suggestions': [
                    '启用并行处理以分散CPU负载',
                    '优化算法复杂度',
                    '考虑使用缓存减少重复计算',
                    '检查是否有死循环或低效代码'
                ]
            })
        
        # 内存优化建议
        memory_usage = latest_system.get('memory', {}).get('usage_percent', 0)
        if memory_usage > 75:
            recommendations.append({
                'type': 'memory_optimization',
                'priority': 'high' if memory_usage > 90 else 'medium',
                'title': '内存使用优化',
                'description': f'当前内存使用率 {memory_usage:.1f}%，建议优化内存管理',
                'suggestions': [
                    '清理不必要的缓存数据',
                    '优化数据结构选择',
                    '实现内存池或对象池',
                    '检查内存泄漏问题'
                ]
            })
        
        # 响应时间优化建议
        avg_response_time = latest_app.get('response_time', {}).get('average', 0)
        if avg_response_time > 3:
            recommendations.append({
                'type': 'response_time_optimization',
                'priority': 'high' if avg_response_time > 5 else 'medium',
                'title': '响应时间优化',
                'description': f'平均响应时间 {avg_response_time:.2f}s，建议优化处理速度',
                'suggestions': [
                    '实现数据预加载和缓存预热',
                    '优化数据库查询和API调用',
                    '启用并行数据获取',
                    '考虑使用CDN或边缘缓存'
                ]
            })
        
        # 缓存优化建议
        cache_hit_rate = latest_app.get('cache', {}).get('hit_rate', 100)
        if cache_hit_rate < 80:
            recommendations.append({
                'type': 'cache_optimization',
                'priority': 'medium',
                'title': '缓存命中率优化',
                'description': f'缓存命中率 {cache_hit_rate:.1f}%，建议优化缓存策略',
                'suggestions': [
                    '调整缓存TTL设置',
                    '实现智能预加载机制',
                    '优化缓存键设计',
                    '考虑多级缓存架构'
                ]
            })
        
        # 活跃告警建议
        active_alerts = current_status.get('active_alerts', [])
        if active_alerts:
            recommendations.append({
                'type': 'alert_resolution',
                'priority': 'high',
                'title': '告警处理',
                'description': f'当前有 {len(active_alerts)} 个活跃告警需要处理',
                'suggestions': [
                    f'处理告警: {", ".join(active_alerts)}',
                    '检查系统资源使用情况',
                    '分析性能瓶颈原因',
                    '实施相应的优化措施'
                ]
            })
        
        return recommendations
    
    def export_metrics(self, filepath: str, hours: int = 24):
        """导出指标数据"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        with self.stats_lock:
            export_data = {
                'export_info': {
                    'timestamp': datetime.now().isoformat(),
                    'time_range_hours': hours,
                    'cutoff_time': cutoff_time.isoformat()
                },
                'system_metrics': [
                    {
                        'timestamp': item['timestamp'].isoformat(),
                        'metrics': item['metrics']
                    }
                    for item in self.system_metrics 
                    if item['timestamp'] > cutoff_time
                ],
                'application_metrics': [
                    {
                        'timestamp': item['timestamp'].isoformat(),
                        'metrics': item['metrics']
                    }
                    for item in self.application_metrics 
                    if item['timestamp'] > cutoff_time
                ],
                'performance_events': [
                    {
                        'timestamp': event['timestamp'].isoformat(),
                        'type': event['type'],
                        'data': {k: v for k, v in event.items() if k != 'timestamp'}
                    }
                    for event in self.performance_events 
                    if event['timestamp'] > cutoff_time
                ]
            }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"📊 性能指标已导出到: {filepath}")
            
        except Exception as e:
            logger.error(f"❌ 导出指标失败: {e}")
    
    def close(self):
        """关闭性能监控器"""
        self.stop_monitoring()
        logger.info("🔒 性能监控器已关闭")


# 全局性能监控器实例
_performance_monitor = None

def get_performance_monitor(**kwargs) -> PerformanceMonitor:
    """获取全局性能监控器实例"""
    global _performance_monitor
    if _performance_monitor is None:
        _performance_monitor = PerformanceMonitor(**kwargs)
    return _performance_monitor