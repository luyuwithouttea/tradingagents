#!/usr/bin/env python3
"""
LLM并行优化器 - 实现大模型的并行调用优化
提升TradingAgents系统中大模型调用的性能
"""

import asyncio
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime
import threading
from dataclasses import dataclass

from tradingagents.utils.logging_manager import get_logger
from tradingagents.config.config_manager import config_manager

logger = get_logger('llm_parallel_optimizer')

@dataclass
class LLMRequest:
    """LLM请求数据类"""
    prompt: str
    model_name: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    request_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class LLMResponse:
    """LLM响应数据类"""
    content: str
    request_id: Optional[str] = None
    model_name: Optional[str] = None
    execution_time: float = 0.0
    token_usage: Optional[Dict[str, int]] = None
    status: str = 'success'
    error: Optional[str] = None
    timestamp: str = ''

class LLMParallelOptimizer:
    """LLM并行优化器 - 支持大模型的并发调用"""
    
    def __init__(self, max_workers: int = 3, enable_async: bool = True):
        """
        初始化LLM并行优化器
        
        Args:
            max_workers: 最大并发工作线程数
            enable_async: 是否启用异步调用
        """
        self.max_workers = max_workers
        self.enable_async = enable_async
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.config = config_manager
        
        # 性能统计
        self.stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_execution_time': 0.0,
            'average_execution_time': 0.0,
            'parallel_efficiency': 0.0
        }
        
        # 线程锁
        self._stats_lock = threading.Lock()
        
        logger.info(f"🚀 LLM并行优化器初始化完成，最大并发数: {max_workers}，异步模式: {enable_async}")
    
    def batch_call_llm(self, 
                      requests: List[LLMRequest],
                      use_different_models: bool = False) -> List[LLMResponse]:
        """
        批量并行调用LLM
        
        Args:
            requests: LLM请求列表
            use_different_models: 是否使用不同的模型（负载均衡）
            
        Returns:
            List[LLMResponse]: LLM响应列表
        """
        start_time = time.time()
        logger.info(f"🔄 开始批量并行调用LLM: {len(requests)} 个请求")
        
        # 如果启用负载均衡，为请求分配不同模型
        if use_different_models:
            self._assign_models_for_load_balancing(requests)
        
        # 提交所有LLM调用任务
        future_to_request = {}
        for i, request in enumerate(requests):
            if not request.request_id:
                request.request_id = f"req_{i}_{int(time.time() * 1000)}"
            
            future = self.executor.submit(
                self._execute_llm_call_with_timing,
                request
            )
            future_to_request[future] = request
        
        # 收集结果
        responses = []
        completed_count = 0
        
        for future in as_completed(future_to_request):
            request = future_to_request[future]
            completed_count += 1
            
            try:
                response = future.result()
                responses.append(response)
                logger.info(f"✅ [{completed_count}/{len(requests)}] LLM调用完成: {request.request_id}")
            except Exception as e:
                error_response = LLMResponse(
                    content="",
                    request_id=request.request_id,
                    status='error',
                    error=str(e),
                    timestamp=datetime.now().isoformat()
                )
                responses.append(error_response)
                logger.error(f"❌ LLM调用失败: {request.request_id} - {e}")
        
        total_time = time.time() - start_time
        
        # 更新统计信息
        self._update_stats(responses, total_time)
        
        logger.info(f"🎯 批量LLM调用完成，总耗时: {total_time:.2f}s")
        
        return responses
    
    async def batch_call_llm_async(self, 
                                  requests: List[LLMRequest],
                                  use_different_models: bool = False) -> List[LLMResponse]:
        """
        异步批量并行调用LLM
        
        Args:
            requests: LLM请求列表
            use_different_models: 是否使用不同的模型
            
        Returns:
            List[LLMResponse]: LLM响应列表
        """
        start_time = time.time()
        logger.info(f"🚀 开始异步批量并行调用LLM: {len(requests)} 个请求")
        
        # 如果启用负载均衡，为请求分配不同模型
        if use_different_models:
            self._assign_models_for_load_balancing(requests)
        
        # 创建异步任务
        tasks = []
        for i, request in enumerate(requests):
            if not request.request_id:
                request.request_id = f"async_req_{i}_{int(time.time() * 1000)}"
            
            task = asyncio.create_task(
                self._execute_llm_call_async(request)
            )
            tasks.append((request, task))
        
        # 等待所有任务完成
        responses = []
        for request, task in tasks:
            try:
                response = await task
                responses.append(response)
                logger.info(f"✅ 异步LLM调用完成: {request.request_id}")
            except Exception as e:
                error_response = LLMResponse(
                    content="",
                    request_id=request.request_id,
                    status='error',
                    error=str(e),
                    timestamp=datetime.now().isoformat()
                )
                responses.append(error_response)
                logger.error(f"❌ 异步LLM调用失败: {request.request_id} - {e}")
        
        total_time = time.time() - start_time
        
        # 更新统计信息
        self._update_stats(responses, total_time)
        
        logger.info(f"🎯 异步批量LLM调用完成，总耗时: {total_time:.2f}s")
        
        return responses
    
    def _assign_models_for_load_balancing(self, requests: List[LLMRequest]):
        """
        为请求分配不同模型以实现负载均衡
        
        Args:
            requests: LLM请求列表
        """
        # 获取可用的模型列表
        available_models = self._get_available_models()
        
        if len(available_models) <= 1:
            logger.info("只有一个可用模型，跳过负载均衡")
            return
        
        # 轮询分配模型
        for i, request in enumerate(requests):
            if not request.model_name:  # 只为未指定模型的请求分配
                model_index = i % len(available_models)
                request.model_name = available_models[model_index]
                logger.debug(f"为请求 {request.request_id} 分配模型: {request.model_name}")
    
    def _get_available_models(self) -> List[str]:
        """
        获取可用的模型列表
        
        Returns:
            List[str]: 可用模型名称列表
        """
        try:
            models = self.config.get_enabled_models()
            available_models = []
            
            for model in models:
                if model.enabled:
                    available_models.append(model.model_name)
            
            logger.debug(f"发现 {len(available_models)} 个可用模型: {available_models}")
            return available_models
            
        except Exception as e:
            logger.error(f"获取可用模型失败: {e}")
            return ['qwen-turbo']  # 默认模型
    
    def _execute_llm_call_with_timing(self, request: LLMRequest) -> LLMResponse:
        """
        执行单个LLM调用并记录耗时
        
        Args:
            request: LLM请求
            
        Returns:
            LLMResponse: LLM响应
        """
        start_time = time.time()
        logger.debug(f"🔍 开始执行LLM调用: {request.request_id}")
        
        try:
            # 这里应该调用实际的LLM接口
            # 目前使用模拟实现
            response_content = self._call_llm_api(request)
            
            execution_time = time.time() - start_time
            logger.info(f"⏱️ LLM调用耗时: {execution_time:.2f}s - {request.request_id}")
            
            return LLMResponse(
                content=response_content,
                request_id=request.request_id,
                model_name=request.model_name,
                execution_time=execution_time,
                status='success',
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ LLM调用失败 (耗时: {execution_time:.2f}s): {request.request_id} - {e}")
            
            return LLMResponse(
                content="",
                request_id=request.request_id,
                model_name=request.model_name,
                execution_time=execution_time,
                status='error',
                error=str(e),
                timestamp=datetime.now().isoformat()
            )
    
    async def _execute_llm_call_async(self, request: LLMRequest) -> LLMResponse:
        """
        异步执行单个LLM调用
        
        Args:
            request: LLM请求
            
        Returns:
            LLMResponse: LLM响应
        """
        start_time = time.time()
        logger.debug(f"🔍 开始异步执行LLM调用: {request.request_id}")
        
        try:
            # 在线程池中执行LLM调用
            loop = asyncio.get_event_loop()
            response_content = await loop.run_in_executor(
                self.executor, 
                self._call_llm_api, 
                request
            )
            
            execution_time = time.time() - start_time
            logger.info(f"⏱️ 异步LLM调用耗时: {execution_time:.2f}s - {request.request_id}")
            
            return LLMResponse(
                content=response_content,
                request_id=request.request_id,
                model_name=request.model_name,
                execution_time=execution_time,
                status='success',
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(f"❌ 异步LLM调用失败 (耗时: {execution_time:.2f}s): {request.request_id} - {e}")
            
            return LLMResponse(
                content="",
                request_id=request.request_id,
                model_name=request.model_name,
                execution_time=execution_time,
                status='error',
                error=str(e),
                timestamp=datetime.now().isoformat()
            )
    
    def _call_llm_api(self, request: LLMRequest) -> str:
        """
        调用实际的LLM API
        
        Args:
            request: LLM请求
            
        Returns:
            str: LLM响应内容
        """
        # 这里应该集成实际的LLM调用逻辑
        # 目前使用模拟实现
        import random
        
        # 模拟API调用延迟
        time.sleep(random.uniform(0.5, 2.0))
        
        # 模拟响应
        model_name = request.model_name or 'qwen-turbo'
        return f"[{model_name}] 对于提示 '{request.prompt[:50]}...' 的分析响应"
    
    def _update_stats(self, responses: List[LLMResponse], total_time: float):
        """
        更新性能统计信息
        
        Args:
            responses: LLM响应列表
            total_time: 总执行时间
        """
        with self._stats_lock:
            self.stats['total_requests'] += len(responses)
            
            successful_count = sum(1 for r in responses if r.status == 'success')
            failed_count = len(responses) - successful_count
            
            self.stats['successful_requests'] += successful_count
            self.stats['failed_requests'] += failed_count
            self.stats['total_execution_time'] += total_time
            
            # 计算平均执行时间
            if self.stats['total_requests'] > 0:
                self.stats['average_execution_time'] = (
                    self.stats['total_execution_time'] / self.stats['total_requests']
                )
            
            # 计算并行效率（理论时间 vs 实际时间）
            if responses:
                individual_times = [r.execution_time for r in responses if r.execution_time > 0]
                if individual_times:
                    theoretical_time = sum(individual_times)
                    if total_time > 0:
                        self.stats['parallel_efficiency'] = min(theoretical_time / total_time, 10.0)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """
        获取性能统计信息
        
        Returns:
            Dict[str, Any]: 性能统计数据
        """
        with self._stats_lock:
            return {
                'llm_parallel_optimizer': {
                    'status': 'active',
                    'max_workers': self.max_workers,
                    'enable_async': self.enable_async,
                    'statistics': self.stats.copy(),
                    'success_rate': (
                        self.stats['successful_requests'] / max(self.stats['total_requests'], 1)
                    ) * 100,
                    'timestamp': datetime.now().isoformat()
                }
            }
    
    def optimize_prompt_batch(self, 
                            prompts: List[str],
                            analysis_type: str = 'general') -> List[LLMResponse]:
        """
        优化提示批处理
        
        Args:
            prompts: 提示列表
            analysis_type: 分析类型
            
        Returns:
            List[LLMResponse]: 优化后的响应列表
        """
        logger.info(f"🎯 开始优化提示批处理: {len(prompts)} 个提示")
        
        # 构建LLM请求
        requests = []
        for i, prompt in enumerate(prompts):
            request = LLMRequest(
                prompt=prompt,
                request_id=f"{analysis_type}_batch_{i}",
                metadata={'analysis_type': analysis_type}
            )
            requests.append(request)
        
        # 使用负载均衡进行批量调用
        return self.batch_call_llm(requests, use_different_models=True)
    
    def close(self):
        """
        关闭LLM并行优化器
        """
        logger.info("🔒 开始关闭LLM并行优化器")
        
        if self.executor:
            self.executor.shutdown(wait=True)
        
        logger.info("🔒 LLM并行优化器已关闭")


# 全局LLM并行优化器实例
_llm_parallel_optimizer = None

def get_llm_parallel_optimizer(max_workers: int = 3, enable_async: bool = True) -> LLMParallelOptimizer:
    """
    获取全局LLM并行优化器实例
    
    Args:
        max_workers: 最大并发工作线程数
        enable_async: 是否启用异步调用
        
    Returns:
        LLMParallelOptimizer: LLM并行优化器实例
    """
    global _llm_parallel_optimizer
    if _llm_parallel_optimizer is None:
        _llm_parallel_optimizer = LLMParallelOptimizer(max_workers=max_workers, enable_async=enable_async)
    return _llm_parallel_optimizer