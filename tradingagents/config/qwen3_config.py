# -*- coding: utf-8 -*-
"""
Qwen3 模型优化配置
为 TradingAgents 提供 Qwen3 系列模型的专门配置

升级策略：
1. 渐进式升级：保持向后兼容，支持 Qwen2.5 和 Qwen3 并存
2. 双模型架构：深度思考使用 Qwen3-Max，快速任务使用 Qwen3-Turbo
3. 智能降级：如果 Qwen3 不可用，自动降级到 Qwen2.5
"""

import os
from typing import Dict, Any, Optional
from ..default_config import DEFAULT_CONFIG

# Qwen3 系列模型配置
QWEN3_MODELS = {
    "qwen3-turbo": {
        "description": "Qwen3 Turbo - 新一代快速模型",
        "use_case": "快速任务",
        "cost_tier": "low",
        "performance_tier": "high",
        "recommended_max_tokens": 2000,
        "recommended_temperature": 0.1
    },
    "qwen3-plus": {
        "description": "Qwen3 Plus - 新一代平衡模型",
        "use_case": "标准任务",
        "cost_tier": "medium",
        "performance_tier": "very_high",
        "recommended_max_tokens": 4000,
        "recommended_temperature": 0.1
    },
    "qwen3-max": {
        "description": "Qwen3 Max - 新一代顶级模型",
        "use_case": "复杂任务",
        "cost_tier": "high",
        "performance_tier": "excellent",
        "recommended_max_tokens": 6000,
        "recommended_temperature": 0.05
    }
}

# Qwen3 优化配置模板
QWEN3_OPTIMIZED_CONFIG = {
    # LLM 基础配置
    "llm_provider": "dashscope",
    "deep_think_llm": "qwen3-max",      # 深度思考使用最强模型
    "quick_think_llm": "qwen3-turbo",   # 快速任务使用高效模型
    "backend_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    
    # 性能优化配置
    "max_debate_rounds": 2,              # 利用 Qwen3 更强的推理能力
    "max_risk_discuss_rounds": 2,        # 增加风险讨论轮次
    "max_recur_limit": 150,              # 提高递归限制
    
    # 工具和功能配置
    "online_tools": True,                # 启用在线工具
    "memory_enabled": True,              # 启用记忆功能
    "optimization_enabled": True,        # 启用优化功能
    
    # Qwen3 特有配置
    "thinking_mode_enabled": True,       # 启用思考模式
    "enhanced_reasoning": True,          # 启用增强推理
    "code_analysis_enhanced": True,      # 启用增强代码分析
    "math_capabilities_enhanced": True,  # 启用增强数学能力
}

# 降级配置（当 Qwen3 不可用时）
QWEN25_FALLBACK_CONFIG = {
    "llm_provider": "dashscope",
    "deep_think_llm": "qwen-max-latest",
    "quick_think_llm": "qwen-plus-latest",
    "backend_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "thinking_mode_enabled": False,
    "enhanced_reasoning": False,
}


def get_qwen3_config(
    research_depth: int = 2,
    enable_advanced_features: bool = True,
    fallback_to_qwen25: bool = True
) -> Dict[str, Any]:
    """
    获取 Qwen3 优化配置
    
    Args:
        research_depth: 研究深度 (1-3)
        enable_advanced_features: 是否启用高级功能
        fallback_to_qwen25: 是否允许降级到 Qwen2.5
    
    Returns:
        优化后的配置字典
    """
    # 基础配置
    config = DEFAULT_CONFIG.copy()
    config.update(QWEN3_OPTIMIZED_CONFIG)
    
    # 根据研究深度调整配置
    if research_depth == 1:  # 快速分析
        config.update({
            "deep_think_llm": "qwen3-plus",
            "quick_think_llm": "qwen3-turbo",
            "max_debate_rounds": 1,
            "max_risk_discuss_rounds": 1,
        })
    elif research_depth == 2:  # 标准分析
        config.update({
            "deep_think_llm": "qwen3-max",
            "quick_think_llm": "qwen3-plus",
            "max_debate_rounds": 2,
            "max_risk_discuss_rounds": 2,
        })
    elif research_depth == 3:  # 深度分析
        config.update({
            "deep_think_llm": "qwen3-max",
            "quick_think_llm": "qwen3-plus",
            "max_debate_rounds": 3,
            "max_risk_discuss_rounds": 3,
            "enhanced_reasoning": True,
            "thinking_mode_enabled": True,
        })
    
    # 高级功能配置
    if not enable_advanced_features:
        config.update({
            "thinking_mode_enabled": False,
            "enhanced_reasoning": False,
            "code_analysis_enhanced": False,
            "math_capabilities_enhanced": False,
        })
    
    return config


def get_hybrid_config(
    use_qwen3_for_deep_thinking: bool = True,
    use_qwen3_for_quick_thinking: bool = False
) -> Dict[str, Any]:
    """
    获取混合配置（Qwen3 + Qwen2.5）
    
    Args:
        use_qwen3_for_deep_thinking: 深度思考是否使用 Qwen3
        use_qwen3_for_quick_thinking: 快速思考是否使用 Qwen3
    
    Returns:
        混合配置字典
    """
    config = DEFAULT_CONFIG.copy()
    config["llm_provider"] = "dashscope"
    
    # 深度思考模型选择
    if use_qwen3_for_deep_thinking:
        config["deep_think_llm"] = "qwen3-max"
    else:
        config["deep_think_llm"] = "qwen-max-latest"
    
    # 快速思考模型选择
    if use_qwen3_for_quick_thinking:
        config["quick_think_llm"] = "qwen3-turbo"
    else:
        config["quick_think_llm"] = "qwen-plus-latest"
    
    return config


def validate_qwen3_availability() -> bool:
    """
    验证 Qwen3 模型是否可用
    
    Returns:
        True 如果 Qwen3 可用，False 否则
    """
    try:
        from ..llm_adapters.dashscope_openai_adapter import test_dashscope_openai_connection
        
        # 测试 Qwen3 连接
        return test_dashscope_openai_connection(model="qwen3-turbo")
    except Exception:
        return False


def get_recommended_config(
    task_complexity: str = "medium",
    cost_sensitivity: str = "medium",
    auto_fallback: bool = True
) -> Dict[str, Any]:
    """
    获取推荐配置
    
    Args:
        task_complexity: 任务复杂度 ("low", "medium", "high")
        cost_sensitivity: 成本敏感度 ("low", "medium", "high")
        auto_fallback: 是否自动降级
    
    Returns:
        推荐的配置字典
    """
    # 检查 Qwen3 可用性
    qwen3_available = validate_qwen3_availability() if auto_fallback else True
    
    if not qwen3_available and auto_fallback:
        print("⚠️ Qwen3 不可用，自动降级到 Qwen2.5")
        config = DEFAULT_CONFIG.copy()
        config.update(QWEN25_FALLBACK_CONFIG)
        return config
    
    # 根据任务复杂度和成本敏感度选择配置
    if task_complexity == "low":
        if cost_sensitivity == "high":
            # 低复杂度 + 高成本敏感：使用 Qwen2.5
            return get_hybrid_config(use_qwen3_for_deep_thinking=False, use_qwen3_for_quick_thinking=False)
        else:
            # 低复杂度 + 低/中成本敏感：快速任务用 Qwen3
            return get_hybrid_config(use_qwen3_for_deep_thinking=False, use_qwen3_for_quick_thinking=True)
    
    elif task_complexity == "medium":
        if cost_sensitivity == "high":
            # 中复杂度 + 高成本敏感：混合使用
            return get_hybrid_config(use_qwen3_for_deep_thinking=True, use_qwen3_for_quick_thinking=False)
        else:
            # 中复杂度 + 低/中成本敏感：标准 Qwen3 配置
            return get_qwen3_config(research_depth=2)
    
    else:  # high complexity
        # 高复杂度：全面使用 Qwen3
        return get_qwen3_config(research_depth=3, enable_advanced_features=True)


# 预定义配置模板
CONFIG_TEMPLATES = {
    "qwen3_fast": get_qwen3_config(research_depth=1, enable_advanced_features=False),
    "qwen3_standard": get_qwen3_config(research_depth=2, enable_advanced_features=True),
    "qwen3_premium": get_qwen3_config(research_depth=3, enable_advanced_features=True),
    "hybrid_conservative": get_hybrid_config(use_qwen3_for_deep_thinking=True, use_qwen3_for_quick_thinking=False),
    "hybrid_aggressive": get_hybrid_config(use_qwen3_for_deep_thinking=True, use_qwen3_for_quick_thinking=True),
    "qwen25_fallback": QWEN25_FALLBACK_CONFIG,
}


def get_config_template(template_name: str) -> Dict[str, Any]:
    """
    获取预定义的配置模板
    
    Args:
        template_name: 模板名称
    
    Returns:
        配置字典
    """
    if template_name not in CONFIG_TEMPLATES:
        raise ValueError(f"未知的配置模板: {template_name}. 可用模板: {list(CONFIG_TEMPLATES.keys())}")
    
    base_config = DEFAULT_CONFIG.copy()
    base_config.update(CONFIG_TEMPLATES[template_name])
    return base_config