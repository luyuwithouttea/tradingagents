#!/usr/bin/env python3
"""
并行分析器 - 实现分析师的并发执行
提升TradingAgents系统的性能
"""

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import logging

from tradingagents.utils.logging_manager import get_logger
logger = get_logger('parallel_analyzer')

class ParallelAnalyzer:
    """并行分析器 - 支持分析师的并发执行"""
    
    def __init__(self, max_workers: int = 4):
        """
        初始化并行分析器
        
        Args:
            max_workers: 最大并发工作线程数
        """
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        logger.info(f"🚀 并行分析器初始化完成，最大并发数: {max_workers}")
    
    def run_analysts_parallel(self, 
                            analysts_config: Dict[str, Dict[str, Any]], 
                            company_name: str, 
                            trade_date: str) -> Dict[str, Any]:
        """
        并行执行多个分析师
        
        Args:
            analysts_config: 分析师配置字典 {analyst_name: {"function": callable, "args": dict}}
            company_name: 公司名称
            trade_date: 交易日期
            
        Returns:
            Dict[str, Any]: 各分析师的执行结果
        """
        start_time = time.time()
        logger.info(f"🔄 开始并行执行 {len(analysts_config)} 个分析师: {list(analysts_config.keys())}")
        
        # 提交所有分析师任务
        future_to_analyst = {}
        for analyst_name, config in analysts_config.items():
            future = self.executor.submit(
                self._execute_analyst_with_timing,
                analyst_name,
                config["function"],
                company_name,
                trade_date,
                config.get("args", {})
            )
            future_to_analyst[future] = analyst_name
        
        # 收集结果
        results = {}
        completed_count = 0
        
        for future in as_completed(future_to_analyst):
            analyst_name = future_to_analyst[future]
            completed_count += 1
            
            try:
                result = future.result()
                results[analyst_name] = result
                logger.info(f"✅ [{completed_count}/{len(analysts_config)}] {analyst_name} 分析完成")
            except Exception as e:
                logger.error(f"❌ {analyst_name} 分析失败: {e}")
                results[analyst_name] = {"error": str(e), "result": None}
        
        total_time = time.time() - start_time
        logger.info(f"🎯 并行分析完成，总耗时: {total_time:.2f}s")
        
        return results
    
    def _execute_analyst_with_timing(self, 
                                   analyst_name: str, 
                                   analyst_function: Callable, 
                                   company_name: str, 
                                   trade_date: str, 
                                   extra_args: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行单个分析师并记录耗时
        
        Args:
            analyst_name: 分析师名称
            analyst_function: 分析师函数
            company_name: 公司名称
            trade_date: 交易日期
            extra_args: 额外参数
            
        Returns:
            Dict[str, Any]: 执行结果和元数据
        """
        start_time = time.time()
        logger.debug(f"🔍 开始执行 {analyst_name} 分析师")
        
        try:
            # 执行分析师函数
            result = analyst_function(company_name, trade_date, **extra_args)
            
            execution_time = time.time() - start_time
            logger.info(f"⏱️ {analyst_name} 执行耗时: {execution_time:.2f}s")
            
            return {
                "result": result,
                "execution_time": execution_time,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ {analyst_name} 执行失败 (耗时: {execution_time:.2f}s): {e}")
            
            return {
                "result": None,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def run_analysts_async(self, 
                               analysts_config: Dict[str, Dict[str, Any]], 
                               company_name: str, 
                               trade_date: str) -> Dict[str, Any]:
        """
        异步并行执行多个分析师
        
        Args:
            analysts_config: 分析师配置字典
            company_name: 公司名称
            trade_date: 交易日期
            
        Returns:
            Dict[str, Any]: 各分析师的执行结果
        """
        start_time = time.time()
        logger.info(f"🚀 开始异步并行执行 {len(analysts_config)} 个分析师")
        
        # 创建异步任务
        tasks = []
        for analyst_name, config in analysts_config.items():
            task = asyncio.create_task(
                self._execute_analyst_async(
                    analyst_name,
                    config["function"],
                    company_name,
                    trade_date,
                    config.get("args", {})
                )
            )
            tasks.append((analyst_name, task))
        
        # 等待所有任务完成
        results = {}
        for analyst_name, task in tasks:
            try:
                result = await task
                results[analyst_name] = result
                logger.info(f"✅ {analyst_name} 异步分析完成")
            except Exception as e:
                logger.error(f"❌ {analyst_name} 异步分析失败: {e}")
                results[analyst_name] = {"error": str(e), "result": None}
        
        total_time = time.time() - start_time
        logger.info(f"🎯 异步并行分析完成，总耗时: {total_time:.2f}s")
        
        return results
    
    async def _execute_analyst_async(self, 
                                   analyst_name: str, 
                                   analyst_function: Callable, 
                                   company_name: str, 
                                   trade_date: str, 
                                   extra_args: Dict[str, Any]) -> Dict[str, Any]:
        """
        异步执行单个分析师
        
        Args:
            analyst_name: 分析师名称
            analyst_function: 分析师函数
            company_name: 公司名称
            trade_date: 交易日期
            extra_args: 额外参数
            
        Returns:
            Dict[str, Any]: 执行结果和元数据
        """
        start_time = time.time()
        logger.debug(f"🔍 开始异步执行 {analyst_name} 分析师")
        
        try:
            # 在线程池中执行同步函数
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                lambda: analyst_function(company_name, trade_date, **extra_args)
            )
            
            execution_time = time.time() - start_time
            logger.info(f"⏱️ {analyst_name} 异步执行耗时: {execution_time:.2f}s")
            
            return {
                "result": result,
                "execution_time": execution_time,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ {analyst_name} 异步执行失败 (耗时: {execution_time:.2f}s): {e}")
            
            return {
                "result": None,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def run_data_fetching_parallel(self, 
                                 data_sources: Dict[str, Callable], 
                                 symbol: str, 
                                 **kwargs) -> Dict[str, Any]:
        """
        并行获取多个数据源的数据
        
        Args:
            data_sources: 数据源字典 {source_name: fetch_function}
            symbol: 股票代码
            **kwargs: 额外参数
            
        Returns:
            Dict[str, Any]: 各数据源的获取结果
        """
        start_time = time.time()
        logger.info(f"📊 开始并行获取 {len(data_sources)} 个数据源: {list(data_sources.keys())}")
        
        # 提交所有数据获取任务
        future_to_source = {}
        for source_name, fetch_function in data_sources.items():
            future = self.executor.submit(
                self._fetch_data_with_timing,
                source_name,
                fetch_function,
                symbol,
                **kwargs
            )
            future_to_source[future] = source_name
        
        # 收集结果
        results = {}
        for future in as_completed(future_to_source):
            source_name = future_to_source[future]
            try:
                result = future.result()
                results[source_name] = result
                logger.info(f"✅ {source_name} 数据获取完成")
            except Exception as e:
                logger.error(f"❌ {source_name} 数据获取失败: {e}")
                results[source_name] = {"error": str(e), "data": None}
        
        total_time = time.time() - start_time
        logger.info(f"📈 并行数据获取完成，总耗时: {total_time:.2f}s")
        
        return results
    
    def _fetch_data_with_timing(self, 
                              source_name: str, 
                              fetch_function: Callable, 
                              symbol: str, 
                              **kwargs) -> Dict[str, Any]:
        """
        获取单个数据源并记录耗时
        
        Args:
            source_name: 数据源名称
            fetch_function: 数据获取函数
            symbol: 股票代码
            **kwargs: 额外参数
            
        Returns:
            Dict[str, Any]: 获取结果和元数据
        """
        start_time = time.time()
        logger.debug(f"📡 开始获取 {source_name} 数据")
        
        try:
            # 执行数据获取函数
            data = fetch_function(symbol, **kwargs)
            
            execution_time = time.time() - start_time
            logger.info(f"⏱️ {source_name} 数据获取耗时: {execution_time:.2f}s")
            
            return {
                "data": data,
                "execution_time": execution_time,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ {source_name} 数据获取失败 (耗时: {execution_time:.2f}s): {e}")
            
            return {
                "data": None,
                "execution_time": execution_time,
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def get_performance_stats(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        获取性能统计信息
        
        Args:
            results: 执行结果字典
            
        Returns:
            Dict[str, Any]: 性能统计信息
        """
        total_time = sum(r.get("execution_time", 0) for r in results.values())
        successful_count = sum(1 for r in results.values() if r.get("status") == "success")
        failed_count = len(results) - successful_count
        
        avg_time = total_time / len(results) if results else 0
        max_time = max((r.get("execution_time", 0) for r in results.values()), default=0)
        min_time = min((r.get("execution_time", 0) for r in results.values()), default=0)
        
        return {
            "total_tasks": len(results),
            "successful_tasks": successful_count,
            "failed_tasks": failed_count,
            "success_rate": successful_count / len(results) if results else 0,
            "total_execution_time": total_time,
            "average_execution_time": avg_time,
            "max_execution_time": max_time,
            "min_execution_time": min_time
        }
    
    def close(self):
        """关闭线程池"""
        self.executor.shutdown(wait=True)
        logger.info("🔒 并行分析器已关闭")


# 全局并行分析器实例
_parallel_analyzer = None

def get_parallel_analyzer(max_workers: int = 4) -> ParallelAnalyzer:
    """获取全局并行分析器实例"""
    global _parallel_analyzer
    if _parallel_analyzer is None:
        _parallel_analyzer = ParallelAnalyzer(max_workers=max_workers)
    return _parallel_analyzer