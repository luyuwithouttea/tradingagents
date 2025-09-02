#!/usr/bin/env python3
"""
缓存适配器 - 为增强缓存管理器提供统一的缓存接口
解决不同缓存后端的兼容性问题
"""

import pickle
import json
from typing import Any, Optional, Dict
from datetime import datetime, timedelta
from pathlib import Path

from tradingagents.utils.logging_manager import get_logger
from tradingagents.dataflows.adaptive_cache import get_cache_system

logger = get_logger('cache_adapter')

class SimpleCacheAdapter:
    """简单缓存适配器 - 提供统一的缓存接口"""
    
    def __init__(self):
        """初始化缓存适配器"""
        self.base_cache = get_cache_system()
        
        # 内存缓存作为快速访问层
        self._memory_cache = {}
        self._cache_timestamps = {}
        
        # 默认TTL（秒）
        self.default_ttl = 3600  # 1小时
        
        logger.info("🔧 简单缓存适配器初始化完成")
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存数据"""
        try:
            # 首先检查内存缓存
            if key in self._memory_cache:
                # 检查是否过期
                if self._is_memory_cache_valid(key):
                    logger.debug(f"✅ 内存缓存命中: {key}")
                    return self._memory_cache[key]
                else:
                    # 清除过期的内存缓存
                    self._clear_memory_cache_item(key)
            
            # 尝试从基础缓存加载
            data = self.base_cache.load_data(key)
            if data is not None:
                # 保存到内存缓存
                self._set_memory_cache(key, data)
                logger.debug(f"✅ 基础缓存命中: {key}")
                return data
            
            logger.debug(f"❌ 缓存未命中: {key}")
            return None
            
        except Exception as e:
            logger.error(f"❌ 缓存获取失败: {key} - {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存数据"""
        try:
            ttl = ttl or self.default_ttl
            
            # 保存到内存缓存
            self._set_memory_cache(key, value, ttl)
            
            # 尝试保存到基础缓存
            try:
                # 使用基础缓存的内部方法
                if hasattr(self.base_cache, '_save_to_redis'):
                    success = self.base_cache._save_to_redis(key, value, {}, ttl)
                    if success:
                        logger.debug(f"✅ Redis缓存保存成功: {key}")
                        return True
                
                if hasattr(self.base_cache, '_save_to_file'):
                    success = self.base_cache._save_to_file(key, value, {})
                    if success:
                        logger.debug(f"✅ 文件缓存保存成功: {key}")
                        return True
                
                # 如果都失败，至少内存缓存成功了
                logger.warning(f"⚠️ 基础缓存保存失败，仅保存到内存: {key}")
                return True
                
            except Exception as e:
                logger.warning(f"⚠️ 基础缓存保存失败: {key} - {e}")
                # 至少内存缓存成功了
                return True
            
        except Exception as e:
            logger.error(f"❌ 缓存设置失败: {key} - {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存数据"""
        try:
            # 从内存缓存删除
            self._clear_memory_cache_item(key)
            
            # 从基础缓存删除（如果支持）
            # 注意：基础缓存可能不支持删除操作
            logger.debug(f"🗑️ 缓存删除: {key}")
            return True
            
        except Exception as e:
            logger.error(f"❌ 缓存删除失败: {key} - {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """检查缓存是否存在"""
        return self.get(key) is not None
    
    def clear_expired(self):
        """清理过期的内存缓存"""
        expired_keys = []
        current_time = datetime.now()
        
        for key, timestamp in self._cache_timestamps.items():
            if current_time > timestamp:
                expired_keys.append(key)
        
        for key in expired_keys:
            self._clear_memory_cache_item(key)
        
        if expired_keys:
            logger.info(f"🧹 清理过期内存缓存: {len(expired_keys)} 个项目")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        try:
            base_stats = self.base_cache.get_cache_stats()
        except:
            base_stats = {}
        
        return {
            'memory_cache_size': len(self._memory_cache),
            'memory_cache_keys': list(self._memory_cache.keys()),
            'base_cache_stats': base_stats,
            'adapter_type': 'SimpleCacheAdapter'
        }
    
    def _set_memory_cache(self, key: str, value: Any, ttl: int = None):
        """设置内存缓存"""
        ttl = ttl or self.default_ttl
        self._memory_cache[key] = value
        self._cache_timestamps[key] = datetime.now() + timedelta(seconds=ttl)
    
    def _is_memory_cache_valid(self, key: str) -> bool:
        """检查内存缓存是否有效"""
        if key not in self._cache_timestamps:
            return False
        return datetime.now() < self._cache_timestamps[key]
    
    def _clear_memory_cache_item(self, key: str):
        """清除单个内存缓存项"""
        self._memory_cache.pop(key, None)
        self._cache_timestamps.pop(key, None)


# 全局缓存适配器实例
_cache_adapter = None

def get_cache_adapter() -> SimpleCacheAdapter:
    """获取全局缓存适配器实例"""
    global _cache_adapter
    if _cache_adapter is None:
        _cache_adapter = SimpleCacheAdapter()
    return _cache_adapter