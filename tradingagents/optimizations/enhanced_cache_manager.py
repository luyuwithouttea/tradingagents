#!/usr/bin/env python3
"""
增强缓存管理器 - 实现智能缓存策略和预加载机制
提升TradingAgents系统的缓存性能
"""

import asyncio
import time
import json
import pickle
from typing import Dict, List, Any, Optional, Union, Callable
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor
import threading
from collections import defaultdict

from tradingagents.utils.logging_manager import get_logger
from tradingagents.optimizations.cache_adapter import get_cache_adapter

logger = get_logger('enhanced_cache')

class EnhancedCacheManager:
    """增强缓存管理器 - 智能缓存策略和预加载"""
    
    def __init__(self, 
                 preload_enabled: bool = True,
                 cache_warming_enabled: bool = True,
                 max_preload_workers: int = 3):
        """
        初始化增强缓存管理器
        
        Args:
            preload_enabled: 是否启用预加载
            cache_warming_enabled: 是否启用缓存预热
            max_preload_workers: 最大预加载工作线程数
        """
        self.preload_enabled = preload_enabled
        self.cache_warming_enabled = cache_warming_enabled
        self.max_preload_workers = max_preload_workers
        
        # 获取缓存适配器
        self.cache_adapter = get_cache_adapter()
        
        # 预加载线程池
        self.preload_executor = ThreadPoolExecutor(max_workers=max_preload_workers)
        
        # 缓存访问统计
        self.access_stats = defaultdict(int)
        self.hit_stats = defaultdict(int)
        self.miss_stats = defaultdict(int)
        
        # 预加载队列和锁
        self.preload_queue = set()
        self.preload_lock = threading.Lock()
        
        # 缓存预热配置
        self.warming_config = {
            'popular_stocks': ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN'],  # 热门股票
            'warming_data_types': ['market_data', 'news_data', 'fundamentals'],
            'warming_schedule': '09:00'  # 每日预热时间
        }
        
        logger.info(f"🚀 增强缓存管理器初始化完成")
        logger.info(f"   预加载: {'启用' if preload_enabled else '禁用'}")
        logger.info(f"   缓存预热: {'启用' if cache_warming_enabled else '禁用'}")
        logger.info(f"   预加载工作线程: {max_preload_workers}")
    
    def get_with_preload(self, 
                        cache_key: str, 
                        data_loader: Callable, 
                        preload_keys: Optional[List[str]] = None,
                        **loader_kwargs) -> Any:
        """
        获取缓存数据并触发预加载
        
        Args:
            cache_key: 缓存键
            data_loader: 数据加载函数
            preload_keys: 需要预加载的相关键列表
            **loader_kwargs: 数据加载函数的参数
            
        Returns:
            Any: 缓存数据
        """
        start_time = time.time()
        
        # 更新访问统计
        self.access_stats[cache_key] += 1
        
        # 尝试从缓存获取数据
        cached_data = self.cache_adapter.get(cache_key)
        
        if cached_data is not None:
            # 缓存命中
            self.hit_stats[cache_key] += 1
            logger.debug(f"✅ 缓存命中: {cache_key}")
            
            # 触发预加载
            if self.preload_enabled and preload_keys:
                self._trigger_preload(preload_keys, data_loader, **loader_kwargs)
            
            return cached_data
        else:
            # 缓存未命中
            self.miss_stats[cache_key] += 1
            logger.debug(f"❌ 缓存未命中: {cache_key}")
            
            # 加载数据
            data = data_loader(**loader_kwargs)
            
            # 保存到缓存
            self.cache_adapter.set(cache_key, data)
            
            # 触发预加载
            if self.preload_enabled and preload_keys:
                self._trigger_preload(preload_keys, data_loader, **loader_kwargs)
            
            load_time = time.time() - start_time
            logger.info(f"📊 数据加载完成: {cache_key} (耗时: {load_time:.2f}s)")
            
            return data
    
    def _trigger_preload(self, 
                        preload_keys: List[str], 
                        data_loader: Callable, 
                        **loader_kwargs):
        """
        触发预加载任务
        
        Args:
            preload_keys: 预加载键列表
            data_loader: 数据加载函数
            **loader_kwargs: 加载函数参数
        """
        with self.preload_lock:
            new_keys = [key for key in preload_keys if key not in self.preload_queue]
            
            if new_keys:
                logger.debug(f"🔄 触发预加载: {len(new_keys)} 个键")
                
                for key in new_keys:
                    self.preload_queue.add(key)
                    
                    # 提交预加载任务
                    self.preload_executor.submit(
                        self._preload_data,
                        key,
                        data_loader,
                        **loader_kwargs
                    )
    
    def _preload_data(self, cache_key: str, data_loader: Callable, **loader_kwargs):
        """
        预加载单个数据项
        
        Args:
            cache_key: 缓存键
            data_loader: 数据加载函数
            **loader_kwargs: 加载函数参数
        """
        try:
            start_time = time.time()
            
            # 检查是否已存在缓存
            if self.cache_adapter.get(cache_key) is not None:
                logger.debug(f"⏭️ 跳过预加载 (已缓存): {cache_key}")
                return
            
            # 加载数据
            data = data_loader(**loader_kwargs)
            
            # 保存到缓存
            self.cache_adapter.set(cache_key, data)
            
            load_time = time.time() - start_time
            logger.info(f"🔄 预加载完成: {cache_key} (耗时: {load_time:.2f}s)")
            
        except Exception as e:
            logger.error(f"❌ 预加载失败: {cache_key} - {e}")
        finally:
            # 从预加载队列中移除
            with self.preload_lock:
                self.preload_queue.discard(cache_key)
    
    def batch_preload(self, 
                     cache_keys: List[str], 
                     data_loader: Callable, 
                     **loader_kwargs) -> Dict[str, bool]:
        """
        批量预加载数据
        
        Args:
            cache_keys: 缓存键列表
            data_loader: 数据加载函数
            **loader_kwargs: 加载函数参数
            
        Returns:
            Dict[str, bool]: 预加载结果状态
        """
        logger.info(f"📦 开始批量预加载: {len(cache_keys)} 个项目")
        
        # 过滤已缓存的项目
        keys_to_load = []
        for key in cache_keys:
            if self.cache_adapter.get(key) is None:
                keys_to_load.append(key)
        
        logger.info(f"📊 需要预加载: {len(keys_to_load)} 个项目")
        
        if not keys_to_load:
            return {key: True for key in cache_keys}
        
        # 提交批量预加载任务
        futures = {}
        for key in keys_to_load:
            future = self.preload_executor.submit(
                self._preload_data,
                key,
                data_loader,
                **loader_kwargs
            )
            futures[key] = future
        
        # 等待完成并收集结果
        results = {}
        for key, future in futures.items():
            try:
                future.result(timeout=30)  # 30秒超时
                results[key] = True
            except Exception as e:
                logger.error(f"❌ 批量预加载失败: {key} - {e}")
                results[key] = False
        
        # 已缓存的项目标记为成功
        for key in cache_keys:
            if key not in results:
                results[key] = True
        
        success_count = sum(results.values())
        logger.info(f"✅ 批量预加载完成: {success_count}/{len(cache_keys)} 成功")
        
        return results
    
    def warm_cache_for_trading_day(self, trade_date: str, symbols: Optional[List[str]] = None):
        """
        为交易日预热缓存
        
        Args:
            trade_date: 交易日期
            symbols: 股票代码列表，默认使用热门股票
        """
        if not self.cache_warming_enabled:
            logger.info("🔥 缓存预热已禁用")
            return
        
        if symbols is None:
            symbols = self.warming_config['popular_stocks']
        
        logger.info(f"🔥 开始缓存预热: {trade_date}, {len(symbols)} 个股票")
        start_time = time.time()
        
        # 生成预热的缓存键
        warming_keys = []
        for symbol in symbols:
            for data_type in self.warming_config['warming_data_types']:
                cache_key = f"{data_type}_{symbol}_{trade_date}"
                warming_keys.append(cache_key)
        
        logger.info(f"📊 预热缓存键数量: {len(warming_keys)}")
        
        # 执行预热（这里需要根据实际的数据加载函数进行调整）
        # 由于没有具体的数据加载函数，这里只是示例
        warming_results = {}
        for key in warming_keys:
            try:
                # 检查缓存是否已存在
                if self.cache_adapter.get(key) is not None:
                    warming_results[key] = "already_cached"
                else:
                    warming_results[key] = "needs_loading"
            except Exception as e:
                warming_results[key] = f"error: {e}"
        
        warming_time = time.time() - start_time
        
        # 统计结果
        already_cached = sum(1 for v in warming_results.values() if v == "already_cached")
        needs_loading = sum(1 for v in warming_results.values() if v == "needs_loading")
        errors = len(warming_results) - already_cached - needs_loading
        
        logger.info(f"🔥 缓存预热完成 (耗时: {warming_time:.2f}s)")
        logger.info(f"   已缓存: {already_cached}")
        logger.info(f"   需加载: {needs_loading}")
        logger.info(f"   错误: {errors}")
        
        return warming_results
    
    def get_intelligent_cache_key(self, 
                                 base_key: str, 
                                 context: Dict[str, Any]) -> str:
        """
        生成智能缓存键，考虑上下文信息
        
        Args:
            base_key: 基础缓存键
            context: 上下文信息
            
        Returns:
            str: 智能缓存键
        """
        # 提取关键上下文信息
        key_parts = [base_key]
        
        # 添加时间相关信息
        if 'date' in context:
            key_parts.append(f"date_{context['date']}")
        
        # 添加市场相关信息
        if 'market' in context:
            key_parts.append(f"market_{context['market']}")
        
        # 添加数据类型信息
        if 'data_type' in context:
            key_parts.append(f"type_{context['data_type']}")
        
        # 添加版本信息（用于缓存失效）
        if 'version' in context:
            key_parts.append(f"v_{context['version']}")
        
        intelligent_key = "_".join(key_parts)
        logger.debug(f"🧠 智能缓存键: {intelligent_key}")
        
        return intelligent_key
    
    def get_cache_performance_report(self) -> Dict[str, Any]:
        """
        获取缓存性能报告
        
        Returns:
            Dict[str, Any]: 性能报告
        """
        total_access = sum(self.access_stats.values())
        total_hits = sum(self.hit_stats.values())
        total_misses = sum(self.miss_stats.values())
        
        hit_rate = total_hits / total_access if total_access > 0 else 0
        
        # 获取基础缓存统计
        base_stats = self.cache_adapter.get_stats()
        
        # 计算热门缓存键
        popular_keys = sorted(
            self.access_stats.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:10]
        
        report = {
            "enhanced_cache_stats": {
                "total_access": total_access,
                "total_hits": total_hits,
                "total_misses": total_misses,
                "hit_rate": hit_rate,
                "preload_queue_size": len(self.preload_queue)
            },
            "base_cache_stats": base_stats,
            "popular_cache_keys": popular_keys,
            "preload_config": {
                "enabled": self.preload_enabled,
                "max_workers": self.max_preload_workers,
                "queue_size": len(self.preload_queue)
            },
            "warming_config": self.warming_config,
            "timestamp": datetime.now().isoformat()
        }
        
        return report
    
    def optimize_cache_strategy(self) -> Dict[str, Any]:
        """
        基于访问模式优化缓存策略
        
        Returns:
            Dict[str, Any]: 优化建议
        """
        logger.info("🔧 开始缓存策略优化分析")
        
        # 分析访问模式
        total_access = sum(self.access_stats.values())
        if total_access == 0:
            return {"message": "暂无访问数据，无法优化"}
        
        # 计算命中率分布
        key_hit_rates = {}
        for key in self.access_stats:
            hits = self.hit_stats.get(key, 0)
            accesses = self.access_stats[key]
            key_hit_rates[key] = hits / accesses if accesses > 0 else 0
        
        # 找出低命中率的键
        low_hit_rate_keys = [
            (key, rate) for key, rate in key_hit_rates.items() 
            if rate < 0.5 and self.access_stats[key] > 5
        ]
        
        # 找出高频访问的键
        high_frequency_keys = [
            (key, count) for key, count in self.access_stats.items() 
            if count > total_access * 0.1
        ]
        
        # 生成优化建议
        recommendations = []
        
        if low_hit_rate_keys:
            recommendations.append({
                "type": "increase_ttl",
                "description": "增加低命中率键的TTL",
                "keys": [key for key, _ in low_hit_rate_keys[:5]]
            })
        
        if high_frequency_keys:
            recommendations.append({
                "type": "preload_priority",
                "description": "优先预加载高频访问键",
                "keys": [key for key, _ in high_frequency_keys[:5]]
            })
        
        if len(self.preload_queue) > self.max_preload_workers * 2:
            recommendations.append({
                "type": "increase_preload_workers",
                "description": "增加预加载工作线程数",
                "current_workers": self.max_preload_workers,
                "suggested_workers": min(self.max_preload_workers * 2, 8)
            })
        
        optimization_report = {
            "analysis": {
                "total_keys": len(self.access_stats),
                "total_access": total_access,
                "overall_hit_rate": sum(self.hit_stats.values()) / total_access,
                "low_hit_rate_keys_count": len(low_hit_rate_keys),
                "high_frequency_keys_count": len(high_frequency_keys)
            },
            "recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"🔧 缓存优化分析完成，生成 {len(recommendations)} 条建议")
        
        return optimization_report
    
    def clear_performance_stats(self):
        """清除性能统计数据"""
        self.access_stats.clear()
        self.hit_stats.clear()
        self.miss_stats.clear()
        logger.info("🧹 性能统计数据已清除")
    
    def close(self):
        """关闭增强缓存管理器"""
        self.preload_executor.shutdown(wait=True)
        logger.info("🔒 增强缓存管理器已关闭")


# 全局增强缓存管理器实例
_enhanced_cache_manager = None

def get_enhanced_cache_manager(**kwargs) -> EnhancedCacheManager:
    """获取全局增强缓存管理器实例"""
    global _enhanced_cache_manager
    if _enhanced_cache_manager is None:
        _enhanced_cache_manager = EnhancedCacheManager(**kwargs)
    return _enhanced_cache_manager