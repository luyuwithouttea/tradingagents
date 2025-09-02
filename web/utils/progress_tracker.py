"""
进度跟踪器
用于在分析过程中提供详细的进度反馈
"""

import time
from typing import Optional, Callable, Dict, List
import streamlit as st

class AnalysisProgressTracker:
    """分析进度跟踪器"""
    
    def __init__(self, callback: Optional[Callable] = None):
        self.callback = callback
        self.steps = []
        self.current_step = 0
        self.start_time = time.time()
        
        # 定义分析步骤
        self.analysis_steps = [
            {"name": "环境检查", "description": "验证API密钥和环境配置", "emoji": "🔍"},
            {"name": "参数配置", "description": "设置分析参数和模型配置", "emoji": "⚙️"},
            {"name": "目录创建", "description": "创建必要的数据和结果目录", "emoji": "📁"},
            {"name": "引擎初始化", "description": "初始化AI分析引擎", "emoji": "🚀"},
            {"name": "数据获取", "description": "获取股票价格和市场数据", "emoji": "📊"},
            {"name": "技术分析", "description": "计算技术指标和趋势分析", "emoji": "📈"},
            {"name": "基本面分析", "description": "分析财务数据和公司基本面", "emoji": "💰"},
            {"name": "情绪分析", "description": "分析市场情绪和新闻影响", "emoji": "📰"},
            {"name": "AI推理", "description": "AI模型进行综合分析和推理", "emoji": "🧠"},
            {"name": "结果整理", "description": "整理分析结果和生成报告", "emoji": "📋"},
            {"name": "完成", "description": "分析完成", "emoji": "✅"}
        ]
    
    def update(self, message: str, step: Optional[int] = None, total_steps: Optional[int] = None):
        """更新进度"""
        current_time = time.time()
        elapsed_time = current_time - self.start_time

        # 记录步骤
        self.steps.append({
            'message': message,
            'timestamp': current_time,
            'elapsed': elapsed_time
        })

        # 根据消息内容自动判断当前步骤
        if step is None:
            step = self._detect_step_from_message(message)

        if step is not None:
            self.current_step = step

        # 如果是完成消息，确保进度为100%
        if "完成" in message or "成功" in message or step == len(self.analysis_steps) - 1:
            self.current_step = len(self.analysis_steps) - 1

        # 调用回调函数
        if self.callback:
            progress = self.current_step / (len(self.analysis_steps) - 1) if len(self.analysis_steps) > 1 else 1.0
            # 确保进度不超过1.0
            progress = min(progress, 1.0)
            self.callback(message, self.current_step, len(self.analysis_steps), progress, elapsed_time)
    
    def _detect_step_from_message(self, message: str) -> Optional[int]:
        """根据消息内容检测当前步骤"""
        message_lower = message.lower()
        
        # 更精确的步骤检测逻辑
        if "环境" in message or "api" in message_lower or "密钥" in message:
            return 0
        elif "配置" in message or "参数" in message or "设置" in message:
            return 1
        elif "目录" in message or "创建" in message or "文件夹" in message:
            return 2
        elif "初始化" in message or "引擎" in message or "启动" in message:
            return 3
        elif "获取" in message and ("数据" in message or "价格" in message or "股票" in message):
            return 4
        elif "技术" in message or "指标" in message or "k线" in message_lower or "macd" in message_lower:
            return 5
        elif "基本面" in message or "财务" in message or "报表" in message:
            return 6
        elif "情绪" in message or "新闻" in message or "舆情" in message:
            return 7
        elif ("ai" in message_lower and "分析" in message) or "推理" in message or "智能分析" in message:
            return 8
        elif "整理" in message or "生成" in message or "报告" in message:
            return 9
        elif "完成" in message or "成功" in message:
            return 10
        
        return None
    
    def get_current_step_info(self) -> Dict:
        """获取当前步骤信息"""
        if self.current_step < len(self.analysis_steps):
            return self.analysis_steps[self.current_step]
        return {"name": "完成", "description": "分析已完成"}
    
    def get_progress_percentage(self) -> float:
        """获取进度百分比"""
        if len(self.analysis_steps) <= 1:
            return 100.0
        progress = (self.current_step / (len(self.analysis_steps) - 1)) * 100
        return min(progress, 100.0)
    
    def get_elapsed_time(self) -> float:
        """获取已用时间"""
        return time.time() - self.start_time
    
    def format_time(self, seconds: float) -> str:
        """格式化时间显示"""
        if seconds < 60:
            return f"{seconds:.1f}秒"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}分钟"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}小时"

class StreamlitProgressDisplay:
    """Streamlit进度显示组件"""
    
    def __init__(self, container):
        self.container = container
        self.progress_bar = None
        self.status_text = None
        self.step_info = None
        self.time_info = None
        self.detailed_status = None
        self.current_operation = None
        self.setup_display()
    
    def setup_display(self):
        """设置显示组件"""
        with self.container:
            st.markdown("### 🔄 分析进度")
            self.progress_bar = st.progress(0)
            self.status_text = st.empty()
            self.step_info = st.empty()
            self.time_info = st.empty()
            self.detailed_status = st.empty()
            self.current_operation = st.empty()
    
    def update(self, message: str, current_step: int, total_steps: int, progress: float, elapsed_time: float):
        """更新显示"""
        # 更新进度条
        self.progress_bar.progress(progress)
        
        # 更新状态文本
        self.status_text.markdown(f"**当前状态:** {message}")
        
        # 更新步骤信息 - 修复步骤显示逻辑
        display_step = min(current_step + 1, total_steps)  # 确保显示步骤不超过总步骤数
        step_text = f"**进度:** 第 {display_step} 步，共 {total_steps} 步 ({progress:.1%})"
        self.step_info.markdown(step_text)
        
        # 更新时间信息
        time_text = f"**已用时间:** {self._format_time(elapsed_time)}"
        if progress > 0 and progress < 1.0:
            estimated_total = elapsed_time / progress
            remaining = max(0, estimated_total - elapsed_time)
            time_text += f" | **预计剩余:** {self._format_time(remaining)}"
        
        self.time_info.markdown(time_text)
        
        # 显示详细的当前操作状态
        detailed_info = self._get_detailed_status(current_step, message)
        if detailed_info:
            self.detailed_status.markdown(detailed_info)
        
        # 显示当前具体操作
        operation_info = self._get_current_operation(current_step, message)
        if operation_info:
            self.current_operation.info(operation_info)
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间显示"""
        if seconds < 60:
            return f"{seconds:.1f}秒"
        elif seconds < 3600:
            minutes = seconds / 60
            return f"{minutes:.1f}分钟"
        else:
            hours = seconds / 3600
            return f"{hours:.1f}小时"
    
    def _get_detailed_status(self, current_step: int, message: str) -> str:
        """获取详细状态信息"""
        step_details = {
            0: "🔍 **环境检查阶段** - 验证API密钥配置和系统环境",
            1: "⚙️ **参数配置阶段** - 设置分析参数和AI模型配置",
            2: "📁 **目录准备阶段** - 创建数据存储和结果输出目录",
            3: "🚀 **引擎初始化阶段** - 启动AI分析引擎和相关组件",
            4: "📊 **数据获取阶段** - 从金融数据源获取股票信息",
            5: "📈 **技术分析阶段** - 计算技术指标和价格趋势分析",
            6: "💰 **基本面分析阶段** - 分析财务数据和公司基本面",
            7: "📰 **情绪分析阶段** - 分析市场情绪和新闻影响",
            8: "🧠 **AI推理阶段** - AI模型进行深度分析和综合推理",
            9: "📋 **结果整理阶段** - 整理分析结果和生成投资建议",
            10: "✅ **分析完成** - 所有分析步骤已完成"
        }
        
        return step_details.get(current_step, "🔄 **处理中** - 正在执行分析任务")
    
    def _get_current_operation(self, current_step: int, message: str) -> str:
        """获取当前具体操作信息"""
        if current_step == 8:  # AI推理阶段 - 用户反映卡在第9步的地方
            return "🧠 AI正在进行深度分析，这是最耗时的步骤，请耐心等待..."
        elif current_step == 9:  # 结果整理阶段
            return "📋 正在整理分析结果，即将完成..."
        elif "获取" in message:
            return "📡 正在从数据源获取最新信息..."
        elif "分析" in message:
            return "🔍 AI正在进行智能分析，请稍候..."
        elif "初始化" in message:
            return "⚡ 正在启动分析引擎..."
        elif "配置" in message:
            return "⚙️ 正在配置分析参数..."
        else:
            return None
    
    def clear(self):
        """清除显示"""
        self.container.empty()

def create_progress_callback(display: StreamlitProgressDisplay) -> Callable:
    """创建进度回调函数"""
    tracker = AnalysisProgressTracker()
    last_update_time = time.time()
    ai_analysis_start_time = None

    def callback(message: str, step: Optional[int] = None, total_steps: Optional[int] = None):
        nonlocal last_update_time, ai_analysis_start_time
        
        current_time = time.time()
        
        # 如果明确指定了步骤和总步骤，直接使用
        if step is not None and total_steps is not None:
            current_step = step
            total_steps_count = total_steps
            # 修复进度计算逻辑：当step达到total_steps时应该是100%
            if step >= total_steps:
                progress = 1.0
            else:
                progress = step / max(total_steps - 1, 1) if total_steps > 1 else 1.0
            progress = min(progress, 1.0)
            elapsed_time = tracker.get_elapsed_time()
        else:
            # 否则使用跟踪器的自动检测
            tracker.update(message, step, total_steps)
            current_step = tracker.current_step
            total_steps_count = len(tracker.analysis_steps)
            progress = tracker.get_progress_percentage() / 100
            elapsed_time = tracker.get_elapsed_time()
        
        # 特殊处理AI推理阶段（第9步）
        if current_step == 8:  # AI推理阶段
            if ai_analysis_start_time is None:
                ai_analysis_start_time = current_time
            
            # 在AI推理阶段提供更详细的状态更新
            ai_elapsed = current_time - ai_analysis_start_time
            if ai_elapsed < 30:
                enhanced_message = f"🧠 AI分析启动中... ({ai_elapsed:.0f}秒)"
            elif ai_elapsed < 60:
                enhanced_message = f"🧠 AI正在深度分析股票基本面... ({ai_elapsed:.0f}秒)"
            elif ai_elapsed < 120:
                enhanced_message = f"🧠 AI正在综合技术面和基本面数据... ({ai_elapsed:.0f}秒)"
            elif ai_elapsed < 180:
                enhanced_message = f"🧠 AI正在生成投资建议... ({ai_elapsed:.0f}秒)"
            else:
                enhanced_message = f"🧠 AI分析即将完成，请稍候... ({ai_elapsed:.0f}秒)"
            
            message = enhanced_message
        
        # 更新显示
        display.update(message, current_step, total_steps_count, progress, elapsed_time)
        last_update_time = current_time

    return callback
