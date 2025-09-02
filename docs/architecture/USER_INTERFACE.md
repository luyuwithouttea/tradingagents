# 用户界面设计文档

## 概述

TradingAgents-CN 提供两种用户界面：基于 Streamlit 的现代化 Web 界面和专业的 CLI 命令行工具。两种界面都遵循一致的设计原则，为不同使用场景的用户提供最佳体验。

## 设计原则

### 1. 用户体验原则
- **简洁直观**：界面简洁，操作直观，降低学习成本
- **响应迅速**：快速响应用户操作，提供实时反馈
- **信息清晰**：重要信息突出显示，层次分明
- **错误友好**：友好的错误提示和处理机制

### 2. 功能设计原则
- **功能完整**：覆盖所有核心功能
- **配置灵活**：支持丰富的配置选项
- **扩展性强**：易于添加新功能和组件
- **兼容性好**：支持不同设备和浏览器

## Web界面设计（Streamlit）

### 1. 整体架构

**文件结构**：
```
web/
├── app.py                 # 主应用入口
├── components/            # 界面组件
│   ├── sidebar.py        # 侧边栏组件
│   ├── header.py         # 头部组件
│   ├── analysis_form.py  # 分析表单组件
│   ├── results_display.py # 结果显示组件
│   └── progress_tracker.py # 进度跟踪组件
├── utils/                # 工具函数
│   ├── ui_helpers.py     # UI辅助函数
│   ├── state_manager.py  # 状态管理
│   └── export_utils.py   # 导出工具
└── assets/               # 静态资源
    ├── styles.css        # 自定义样式
    └── images/           # 图片资源
```

### 2. 主应用入口（app.py）

**核心功能**：
```python
import streamlit as st
from components.sidebar import render_sidebar
from components.header import render_header
from components.analysis_form import render_analysis_form
from components.results_display import render_results
from components.progress_tracker import render_progress
from utils.state_manager import initialize_session_state
from utils.ui_helpers import apply_custom_css

def main():
    """主应用函数"""
    # 页面配置
    st.set_page_config(
        page_title="TradingAgents-CN",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 应用自定义样式
    apply_custom_css()
    
    # 初始化会话状态
    initialize_session_state()
    
    # 渲染界面组件
    render_header()
    
    # 主要内容区域
    col1, col2 = st.columns([1, 2])
    
    with col1:
        render_sidebar()
        render_analysis_form()
    
    with col2:
        render_progress()
        render_results()

if __name__ == "__main__":
    main()
```

### 3. 侧边栏组件（sidebar.py）

**功能模块**：
- AI模型配置
- 高级设置
- API密钥状态
- 系统信息

**实现细节**：
```python
import streamlit as st
from typing import Dict, List

def render_sidebar():
    """渲染侧边栏"""
    with st.sidebar:
        st.title("🤖 AI配置")
        
        # AI模型配置
        render_ai_model_config()
        
        st.divider()
        
        # 高级设置
        render_advanced_settings()
        
        st.divider()
        
        # API密钥状态
        render_api_key_status()
        
        st.divider()
        
        # 系统信息
        render_system_info()

def render_ai_model_config():
    """渲染AI模型配置"""
    st.subheader("🧠 LLM配置")
    
    # LLM提供商选择
    llm_providers = {
        "dashscope": "阿里百炼",
        "deepseek": "DeepSeek",
        "google": "Google AI",
        "openai": "OpenAI",
        "anthropic": "Anthropic"
    }
    
    selected_provider = st.selectbox(
        "选择LLM提供商",
        options=list(llm_providers.keys()),
        format_func=lambda x: llm_providers[x],
        key="llm_provider"
    )
    
    # 根据提供商显示模型选项
    model_options = get_model_options(selected_provider)
    selected_model = st.selectbox(
        "选择模型",
        options=model_options,
        key="llm_model"
    )
    
    # 模型参数配置
    with st.expander("🔧 模型参数"):
        temperature = st.slider(
            "Temperature",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
            key="temperature"
        )
        
        max_tokens = st.number_input(
            "最大输出长度",
            min_value=100,
            max_value=8000,
            value=2000,
            step=100,
            key="max_tokens"
        )

def render_advanced_settings():
    """渲染高级设置"""
    st.subheader("⚙️ 高级设置")
    
    # 启用记忆功能
    enable_memory = st.checkbox(
        "启用记忆功能",
        value=True,
        help="启用后系统会记住之前的分析结果",
        key="enable_memory"
    )
    
    # 调试模式
    debug_mode = st.checkbox(
        "调试模式",
        value=False,
        help="启用后会显示详细的调试信息",
        key="debug_mode"
    )
    
    # 在线工具模式
    online_tools = st.checkbox(
        "在线工具模式",
        value=True,
        help="启用后使用在线数据源，否则使用离线数据",
        key="online_tools"
    )
    
    # 最大辩论轮次
    max_debate_rounds = st.number_input(
        "最大辩论轮次",
        min_value=1,
        max_value=10,
        value=3,
        key="max_debate_rounds"
    )

def render_api_key_status():
    """渲染API密钥状态"""
    st.subheader("🔑 API密钥状态")
    
    api_keys = {
        "DASHSCOPE_API_KEY": {"name": "阿里百炼", "required": True},
        "FINNHUB_API_KEY": {"name": "FinnHub", "required": True},
        "TUSHARE_TOKEN": {"name": "Tushare", "required": False},
        "DEEPSEEK_API_KEY": {"name": "DeepSeek", "required": False},
        "GOOGLE_API_KEY": {"name": "Google AI", "required": False},
        "OPENAI_API_KEY": {"name": "OpenAI", "required": False},
        "ANTHROPIC_API_KEY": {"name": "Anthropic", "required": False}
    }
    
    for key, info in api_keys.items():
        status = check_api_key_status(key)
        icon = "✅" if status else "❌" if info["required"] else "⚪"
        label = f"{icon} {info['name']}"
        
        if info["required"] and not status:
            st.error(f"{label} (必需)")
        elif status:
            st.success(label)
        else:
            st.info(f"{label} (可选)")

def render_system_info():
    """渲染系统信息"""
    st.subheader("ℹ️ 系统信息")
    
    st.info(f"""
    **版本**: cn-0.1.9
    **框架**: LangGraph + Streamlit
    **Python**: {get_python_version()}
    **内存使用**: {get_memory_usage()}
    """)
```

### 4. 分析表单组件（analysis_form.py）

**核心功能**：
- 股票代码输入
- 分析日期选择
- 分析参数配置
- 分析启动控制

```python
import streamlit as st
from datetime import datetime, date
import re

def render_analysis_form():
    """渲染分析表单"""
    st.subheader("📊 股票分析")
    
    with st.form("analysis_form"):
        # 股票代码输入
        stock_symbol = st.text_input(
            "股票代码",
            placeholder="例如：000001、AAPL、0700.HK",
            help="支持A股、美股、港股代码",
            key="stock_symbol"
        )
        
        # 分析日期选择
        analysis_date = st.date_input(
            "分析日期",
            value=date.today(),
            max_value=date.today(),
            key="analysis_date"
        )
        
        # 分析类型选择
        analysis_types = st.multiselect(
            "分析类型",
            options=["技术分析", "基本面分析", "新闻分析", "情绪分析"],
            default=["技术分析", "基本面分析", "新闻分析"],
            key="analysis_types"
        )
        
        # 高级选项
        with st.expander("🔧 高级选项"):
            include_risk_analysis = st.checkbox(
                "包含风险分析",
                value=True,
                key="include_risk_analysis"
            )
            
            generate_report = st.checkbox(
                "生成PDF报告",
                value=False,
                key="generate_report"
            )
            
            custom_prompt = st.text_area(
                "自定义分析要求",
                placeholder="输入特殊的分析要求...",
                key="custom_prompt"
            )
        
        # 提交按钮
        submitted = st.form_submit_button(
            "🚀 开始分析",
            type="primary",
            use_container_width=True
        )
        
        if submitted:
            if validate_analysis_form(stock_symbol, analysis_types):
                start_analysis(stock_symbol, analysis_date, analysis_types)
            else:
                st.error("请检查输入参数")

def validate_analysis_form(stock_symbol: str, analysis_types: list) -> bool:
    """验证分析表单"""
    if not stock_symbol:
        st.error("请输入股票代码")
        return False
    
    if not analysis_types:
        st.error("请选择至少一种分析类型")
        return False
    
    # 验证股票代码格式
    if not validate_stock_symbol(stock_symbol):
        st.error("股票代码格式不正确")
        return False
    
    return True

def validate_stock_symbol(symbol: str) -> bool:
    """验证股票代码格式"""
    # A股代码格式
    a_stock_pattern = r'^(00|30|60|68)\d{4}(\.S[SZ])?$'
    # 港股代码格式
    hk_stock_pattern = r'^\d{4}\.HK$'
    # 美股代码格式（简化）
    us_stock_pattern = r'^[A-Z]{1,5}$'
    
    return (re.match(a_stock_pattern, symbol.upper()) or
            re.match(hk_stock_pattern, symbol.upper()) or
            re.match(us_stock_pattern, symbol.upper()))
```

### 5. 进度跟踪组件（progress_tracker.py）

**功能特性**：
- 实时进度显示
- 智能体状态跟踪
- 错误状态处理
- 时间估算

```python
import streamlit as st
from typing import Dict, List
import time

def render_progress():
    """渲染进度跟踪器"""
    if st.session_state.get('analysis_running', False):
        st.subheader("📈 分析进度")
        
        # 总体进度
        render_overall_progress()
        
        # 智能体状态
        render_agent_status()
        
        # 实时日志
        render_real_time_logs()
    
    elif st.session_state.get('analysis_completed', False):
        st.success("✅ 分析完成！")
        render_completion_summary()

def render_overall_progress():
    """渲染总体进度"""
    progress_data = st.session_state.get('progress_data', {})
    
    # 进度条
    progress_value = progress_data.get('overall_progress', 0)
    st.progress(progress_value / 100)
    
    # 进度信息
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("总体进度", f"{progress_value}%")
    
    with col2:
        elapsed_time = progress_data.get('elapsed_time', 0)
        st.metric("已用时间", f"{elapsed_time:.1f}s")
    
    with col3:
        estimated_time = progress_data.get('estimated_time', 0)
        st.metric("预计剩余", f"{estimated_time:.1f}s")

def render_agent_status():
    """渲染智能体状态"""
    agent_status = st.session_state.get('agent_status', {})
    
    st.subheader("🤖 智能体状态")
    
    # 智能体状态表格
    agents = [
        {"name": "市场分析师", "status": agent_status.get('market_analyst', 'pending')},
        {"name": "新闻分析师", "status": agent_status.get('news_analyst', 'pending')},
        {"name": "基本面分析师", "status": agent_status.get('fundamentals_analyst', 'pending')},
        {"name": "看涨研究员", "status": agent_status.get('bull_researcher', 'pending')},
        {"name": "看跌研究员", "status": agent_status.get('bear_researcher', 'pending')},
        {"name": "风险管理", "status": agent_status.get('risk_manager', 'pending')},
        {"name": "交易员", "status": agent_status.get('trader', 'pending')}
    ]
    
    for agent in agents:
        status_icon = get_status_icon(agent['status'])
        status_color = get_status_color(agent['status'])
        
        st.markdown(
            f"<div style='padding: 5px; border-left: 3px solid {status_color};'>"
            f"{status_icon} {agent['name']}: {agent['status'].upper()}"
            f"</div>",
            unsafe_allow_html=True
        )

def render_real_time_logs():
    """渲染实时日志"""
    if st.session_state.get('show_logs', False):
        st.subheader("📋 实时日志")
        
        logs = st.session_state.get('analysis_logs', [])
        
        # 日志容器
        log_container = st.container()
        
        with log_container:
            for log in logs[-10:]:  # 显示最近10条日志
                timestamp = log.get('timestamp', '')
                level = log.get('level', 'INFO')
                message = log.get('message', '')
                
                log_color = get_log_color(level)
                st.markdown(
                    f"<div style='font-family: monospace; color: {log_color}; font-size: 12px;'>"
                    f"[{timestamp}] {level}: {message}"
                    f"</div>",
                    unsafe_allow_html=True
                )

def get_status_icon(status: str) -> str:
    """获取状态图标"""
    icons = {
        'pending': '⏳',
        'running': '🔄',
        'completed': '✅',
        'error': '❌',
        'skipped': '⏭️'
    }
    return icons.get(status, '❓')

def get_status_color(status: str) -> str:
    """获取状态颜色"""
    colors = {
        'pending': '#FFA500',
        'running': '#1E90FF',
        'completed': '#32CD32',
        'error': '#FF4500',
        'skipped': '#808080'
    }
    return colors.get(status, '#000000')
```

### 6. 结果显示组件（results_display.py）

**显示内容**：
- 分析结果概览
- 详细报告展示
- 图表可视化
- 导出功能

```python
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, Any

def render_results():
    """渲染分析结果"""
    if st.session_state.get('analysis_results'):
        results = st.session_state['analysis_results']
        
        # 结果概览
        render_results_overview(results)
        
        # 详细报告
        render_detailed_reports(results)
        
        # 可视化图表
        render_visualizations(results)
        
        # 导出功能
        render_export_options(results)

def render_results_overview(results: Dict[str, Any]):
    """渲染结果概览"""
    st.subheader("📊 分析结果概览")
    
    # 关键指标
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        decision = results.get('trader_decision', {}).get('decision', 'N/A')
        decision_color = get_decision_color(decision)
        st.markdown(
            f"<div style='text-align: center; padding: 20px; background-color: {decision_color}; border-radius: 10px;'>"
            f"<h3 style='color: white; margin: 0;'>投资建议</h3>"
            f"<h2 style='color: white; margin: 0;'>{decision}</h2>"
            f"</div>",
            unsafe_allow_html=True
        )
    
    with col2:
        target_price = results.get('trader_decision', {}).get('target_price', 'N/A')
        st.metric("目标价位", f"{target_price}")
    
    with col3:
        confidence = results.get('trader_decision', {}).get('confidence_level', 0)
        st.metric("置信度", f"{confidence:.1%}")
    
    with col4:
        risk_score = results.get('trader_decision', {}).get('risk_score', 0)
        st.metric("风险评分", f"{risk_score:.2f}")
    
    # 分析摘要
    st.subheader("📝 分析摘要")
    summary = results.get('analysis_summary', '暂无摘要')
    st.info(summary)

def render_detailed_reports(results: Dict[str, Any]):
    """渲染详细报告"""
    st.subheader("📋 详细报告")
    
    # 报告标签页
    tabs = st.tabs(["技术分析", "基本面分析", "新闻分析", "风险分析", "投资辩论"])
    
    with tabs[0]:
        render_technical_analysis(results.get('market_report', ''))
    
    with tabs[1]:
        render_fundamental_analysis(results.get('fundamentals_report', ''))
    
    with tabs[2]:
        render_news_analysis(results.get('news_report', ''))
    
    with tabs[3]:
        render_risk_analysis(results.get('risk_analysis', ''))
    
    with tabs[4]:
        render_investment_debate(results.get('investment_debate', {}))

def render_technical_analysis(report: str):
    """渲染技术分析报告"""
    if report:
        st.markdown(report)
        
        # 技术指标图表
        if st.session_state.get('technical_data'):
            render_technical_charts(st.session_state['technical_data'])
    else:
        st.info("暂无技术分析报告")

def render_technical_charts(data: Dict[str, Any]):
    """渲染技术指标图表"""
    st.subheader("📈 技术指标图表")
    
    # 价格走势图
    if 'price_data' in data:
        fig = go.Figure()
        
        price_data = data['price_data']
        fig.add_trace(go.Scatter(
            x=price_data['dates'],
            y=price_data['prices'],
            mode='lines',
            name='股价',
            line=dict(color='blue', width=2)
        ))
        
        fig.update_layout(
            title="股价走势",
            xaxis_title="日期",
            yaxis_title="价格",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    # RSI指标
    if 'rsi_data' in data:
        render_rsi_chart(data['rsi_data'])
    
    # MACD指标
    if 'macd_data' in data:
        render_macd_chart(data['macd_data'])

def render_export_options(results: Dict[str, Any]):
    """渲染导出选项"""
    st.subheader("📤 导出选项")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 导出PDF报告", use_container_width=True):
            pdf_data = generate_pdf_report(results)
            st.download_button(
                label="下载PDF报告",
                data=pdf_data,
                file_name=f"analysis_report_{results.get('symbol', 'unknown')}.pdf",
                mime="application/pdf"
            )
    
    with col2:
        if st.button("📝 导出Markdown", use_container_width=True):
            md_data = generate_markdown_report(results)
            st.download_button(
                label="下载Markdown报告",
                data=md_data,
                file_name=f"analysis_report_{results.get('symbol', 'unknown')}.md",
                mime="text/markdown"
            )
    
    with col3:
        if st.button("📊 导出JSON数据", use_container_width=True):
            json_data = generate_json_report(results)
            st.download_button(
                label="下载JSON数据",
                data=json_data,
                file_name=f"analysis_data_{results.get('symbol', 'unknown')}.json",
                mime="application/json"
            )
```

### 7. 自定义样式（styles.css）

```css
/* 主题色彩 */
:root {
    --primary-color: #1f77b4;
    --secondary-color: #ff7f0e;
    --success-color: #2ca02c;
    --warning-color: #ff7f0e;
    --error-color: #d62728;
    --background-color: #ffffff;
    --text-color: #333333;
}

/* 隐藏Streamlit默认元素 */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* 自定义按钮样式 */
.stButton > button {
    background-color: var(--primary-color);
    color: white;
    border: none;
    border-radius: 5px;
    padding: 0.5rem 1rem;
    font-weight: 500;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background-color: #1565c0;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(0,0,0,0.2);
}

/* 自定义指标卡片 */
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin: 0.5rem 0;
}

/* 进度条样式 */
.stProgress > div > div > div > div {
    background-color: var(--primary-color);
}

/* 侧边栏样式 */
.css-1d391kg {
    background-color: #f8f9fa;
}

/* 表单样式 */
.stTextInput > div > div > input {
    border-radius: 5px;
    border: 2px solid #e0e0e0;
    transition: border-color 0.3s ease;
}

.stTextInput > div > div > input:focus {
    border-color: var(--primary-color);
    box-shadow: 0 0 0 2px rgba(31, 119, 180, 0.2);
}

/* 选择框样式 */
.stSelectbox > div > div > div {
    border-radius: 5px;
}

/* 标签页样式 */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    height: 50px;
    padding-left: 20px;
    padding-right: 20px;
    border-radius: 5px 5px 0 0;
    background-color: #f0f0f0;
    border: 1px solid #e0e0e0;
}

.stTabs [aria-selected="true"] {
    background-color: var(--primary-color);
    color: white;
}

/* 响应式设计 */
@media (max-width: 768px) {
    .stColumns {
        flex-direction: column;
    }
    
    .metric-card {
        margin: 0.25rem 0;
    }
}

/* 动画效果 */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

.fade-in {
    animation: fadeIn 0.5s ease-out;
}

/* 加载动画 */
.loading-spinner {
    border: 4px solid #f3f3f3;
    border-top: 4px solid var(--primary-color);
    border-radius: 50%;
    width: 40px;
    height: 40px;
    animation: spin 1s linear infinite;
    margin: 20px auto;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
```

## CLI界面设计

### 1. CLI架构设计

**文件结构**：
```
cli/
├── main.py              # CLI主入口
├── commands/            # 命令模块
│   ├── analyze.py      # 分析命令
│   ├── config.py       # 配置命令
│   ├── test.py         # 测试命令
│   └── export.py       # 导出命令
├── utils/              # CLI工具
│   ├── cli_helpers.py  # CLI辅助函数
│   ├── output_formatter.py # 输出格式化
│   └── progress_bar.py # 进度条
└── templates/          # 输出模板
    ├── report_template.md
    └── summary_template.txt
```

### 2. 主入口实现（main.py）

```python
import typer
from rich.console import Console
from rich.table import Table
from commands.analyze import analyze_command
from commands.config import config_command
from commands.test import test_command
from utils.cli_helpers import setup_logging, check_dependencies

app = typer.Typer(
    name="tradingagents",
    help="TradingAgents-CN 命令行工具",
    add_completion=False
)
console = Console()

@app.callback()
def main(
    verbose: bool = typer.Option(False, "--verbose", "-v", help="启用详细输出"),
    debug: bool = typer.Option(False, "--debug", help="启用调试模式")
):
    """TradingAgents-CN 智能股票分析系统"""
    setup_logging(verbose, debug)
    
    if not check_dependencies():
        console.print("[red]依赖检查失败，请检查环境配置[/red]")
        raise typer.Exit(1)

@app.command()
def analyze(
    ticker: str = typer.Argument(..., help="股票代码"),
    date: str = typer.Option(None, "--date", "-d", help="分析日期 (YYYY-MM-DD)"),
    output: str = typer.Option("console", "--output", "-o", help="输出格式: console, json, markdown"),
    save: str = typer.Option(None, "--save", "-s", help="保存结果到文件"),
    model: str = typer.Option("qwen-plus-latest", "--model", "-m", help="使用的LLM模型"),
    provider: str = typer.Option("dashscope", "--provider", "-p", help="LLM提供商"),
    no_cache: bool = typer.Option(False, "--no-cache", help="禁用缓存"),
    include_risk: bool = typer.Option(True, "--include-risk/--no-risk", help="包含风险分析")
):
    """分析指定股票"""
    analyze_command(ticker, date, output, save, model, provider, no_cache, include_risk)

@app.command()
def config(
    show: bool = typer.Option(False, "--show", help="显示当前配置"),
    check: bool = typer.Option(False, "--check", help="检查配置有效性"),
    setup: bool = typer.Option(False, "--setup", help="交互式配置设置")
):
    """配置管理"""
    config_command(show, check, setup)

@app.command()
def test(
    api: bool = typer.Option(False, "--api", help="测试API连接"),
    model: bool = typer.Option(False, "--model", help="测试模型调用"),
    data: bool = typer.Option(False, "--data", help="测试数据获取"),
    all: bool = typer.Option(False, "--all", help="运行所有测试")
):
    """系统测试"""
    test_command(api, model, data, all)

if __name__ == "__main__":
    app()
```

### 3. 分析命令实现（analyze.py）

```python
import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.table import Table
from datetime import datetime
from utils.output_formatter import format_analysis_result
from utils.progress_bar import create_progress_tracker

console = Console()

def analyze_command(
    ticker: str,
    date: str,
    output: str,
    save: str,
    model: str,
    provider: str,
    no_cache: bool,
    include_risk: bool
):
    """执行股票分析命令"""
    
    # 显示分析开始信息
    console.print(Panel(
        f"[bold blue]开始分析股票: {ticker}[/bold blue]\n"
        f"分析日期: {date or '今日'}\n"
        f"模型: {provider}/{model}\n"
        f"输出格式: {output}",
        title="📊 股票分析",
        border_style="blue"
    ))
    
    # 创建进度跟踪器
    with create_progress_tracker() as progress:
        try:
            # 执行分析
            result = run_analysis(
                ticker=ticker,
                date=date,
                model=model,
                provider=provider,
                no_cache=no_cache,
                include_risk=include_risk,
                progress=progress
            )
            
            # 格式化输出
            formatted_result = format_analysis_result(result, output)
            
            # 显示结果
            if output == "console":
                display_console_result(result)
            else:
                console.print(formatted_result)
            
            # 保存结果
            if save:
                save_result(result, save, output)
                console.print(f"[green]结果已保存到: {save}[/green]")
            
        except Exception as e:
            console.print(f"[red]分析失败: {str(e)}[/red]")
            raise typer.Exit(1)

def run_analysis(ticker, date, model, provider, no_cache, include_risk, progress):
    """运行分析流程"""
    from tradingagents.graph.trading_graph import create_trading_graph
    from tradingagents.agents.utils.agent_states import AgentState
    
    # 初始化分析任务
    task_id = progress.add_task("[cyan]初始化分析...", total=100)
    
    # 创建交易图
    progress.update(task_id, advance=10, description="[cyan]创建智能体工作流...")
    graph = create_trading_graph(model=model, provider=provider)
    
    # 准备初始状态
    progress.update(task_id, advance=10, description="[cyan]准备分析参数...")
    initial_state = {
        "company_of_interest": ticker,
        "trade_date": date or datetime.now().strftime("%Y-%m-%d"),
        "messages": [],
        "include_risk_analysis": include_risk
    }
    
    # 执行分析
    progress.update(task_id, advance=20, description="[yellow]执行智能体分析...")
    
    # 模拟分析步骤进度
    analysis_steps = [
        "市场数据分析",
        "新闻情绪分析", 
        "基本面分析",
        "投资辩论",
        "风险评估",
        "最终决策"
    ]
    
    step_progress = 60 / len(analysis_steps)
    
    for i, step in enumerate(analysis_steps):
        progress.update(task_id, advance=step_progress, description=f"[yellow]{step}...")
        # 这里会调用实际的分析逻辑
        time.sleep(1)  # 模拟处理时间
    
    # 完成分析
    progress.update(task_id, advance=10, description="[green]分析完成!")
    
    # 返回分析结果
    return graph.invoke(initial_state)

def display_console_result(result):
    """在控制台显示分析结果"""
    
    # 投资建议概览
    decision = result.get('trader_investment_plan', {})
    
    # 创建结果表格
    table = Table(title="📊 分析结果概览", show_header=True, header_style="bold magenta")
    table.add_column("项目", style="cyan", no_wrap=True)
    table.add_column("结果", style="white")
    
    table.add_row("股票代码", result.get('company_of_interest', 'N/A'))
    table.add_row("分析日期", result.get('trade_date', 'N/A'))
    table.add_row("投资建议", decision.get('decision', 'N/A'))
    table.add_row("目标价位", str(decision.get('target_price', 'N/A')))
    table.add_row("置信度", f"{decision.get('confidence_level', 0):.1%}")
    table.add_row("风险评分", f"{decision.get('risk_score', 0):.2f}")
    
    console.print(table)
    
    # 详细报告
    if result.get('market_report'):
        console.print(Panel(
            result['market_report'][:500] + "...",
            title="📈 技术分析摘要",
            border_style="green"
        ))
    
    if result.get('news_report'):
        console.print(Panel(
            result['news_report'][:500] + "...",
            title="📰 新闻分析摘要",
            border_style="yellow"
        ))
```

### 4. 输出格式化工具（output_formatter.py）

```python
import json
from typing import Dict, Any
from datetime import datetime

def format_analysis_result(result: Dict[str, Any], format_type: str) -> str:
    """格式化分析结果"""
    formatters = {
        'json': format_json,
        'markdown': format_markdown,
        'csv': format_csv,
        'console': format_console
    }
    
    formatter = formatters.get(format_type, format_console)
    return formatter(result)

def format_json(result: Dict[str, Any]) -> str:
    """JSON格式输出"""
    # 清理不可序列化的对象
    clean_result = clean_for_json(result)
    return json.dumps(clean_result, ensure_ascii=False, indent=2)

def format_markdown(result: Dict[str, Any]) -> str:
    """Markdown格式输出"""
    md_content = []
    
    # 标题
    md_content.append(f"# {result.get('company_of_interest', 'Unknown')} 股票分析报告")
    md_content.append(f"**分析日期**: {result.get('trade_date', 'N/A')}")
    md_content.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    md_content.append("")
    
    # 执行摘要
    decision = result.get('trader_investment_plan', {})
    md_content.append("## 📊 执行摘要")
    md_content.append(f"- **投资建议**: {decision.get('decision', 'N/A')}")
    md_content.append(f"- **目标价位**: {decision.get('target_price', 'N/A')}")
    md_content.append(f"- **置信度**: {decision.get('confidence_level', 0):.1%}")
    md_content.append(f"- **风险评分**: {decision.get('risk_score', 0):.2f}")
    md_content.append("")
    
    # 技术分析
    if result.get('market_report'):
        md_content.append("## 📈 技术分析")
        md_content.append(result['market_report'])
        md_content.append("")
    
    # 基本面分析
    if result.get('fundamentals_report'):
        md_content.append("## 📊 基本面分析")
        md_content.append(result['fundamentals_report'])
        md_content.append("")
    
    # 新闻分析
    if result.get('news_report'):
        md_content.append("## 📰 新闻分析")
        md_content.append(result['news_report'])
        md_content.append("")
    
    # 投资辩论
    if result.get('investment_debate_state'):
        md_content.append("## 🗣️ 投资辩论")
        debate = result['investment_debate_state']
        if debate.get('bull_case'):
            md_content.append("### 看涨观点")
            md_content.append(debate['bull_case'])
        if debate.get('bear_case'):
            md_content.append("### 看跌观点")
            md_content.append(debate['bear_case'])
        md_content.append("")
    
    return "\n".join(md_content)

def format_csv(result: Dict[str, Any]) -> str:
    """CSV格式输出"""
    import csv
    import io
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 写入标题行
    writer.writerow([
        'Symbol', 'Date', 'Decision', 'Target_Price', 
        'Confidence', 'Risk_Score', 'Analysis_Summary'
    ])
    
    # 写入数据行
    decision = result.get('trader_investment_plan', {})
    writer.writerow([
        result.get('company_of_interest', ''),
        result.get('trade_date', ''),
        decision.get('decision', ''),
        decision.get('target_price', ''),
        decision.get('confidence_level', 0),
        decision.get('risk_score', 0),
        decision.get('reasoning', '')[:100] + '...' if decision.get('reasoning') else ''
    ])
    
    return output.getvalue()

def clean_for_json(obj):
    """清理对象以便JSON序列化"""
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_for_json(item) for item in obj]
    elif hasattr(obj, '__dict__'):
        return clean_for_json(obj.__dict__)
    elif isinstance(obj, (datetime,)):
        return obj.isoformat()
    else:
        try:
            json.dumps(obj)
            return obj
        except (TypeError, ValueError):
            return str(obj)
```

## 响应式设计和移动端适配

### 1. 响应式布局

```python
def create_responsive_layout():
    """创建响应式布局"""
    # 检测设备类型
    is_mobile = check_mobile_device()
    
    if is_mobile:
        # 移动端布局：单列
        render_mobile_layout()
    else:
        # 桌面端布局：多列
        render_desktop_layout()

def render_mobile_layout():
    """移动端布局"""
    # 紧凑的侧边栏
    with st.sidebar:
        render_compact_sidebar()
    
    # 主内容区域
    render_analysis_form()
    render_progress()
    render_results()

def render_desktop_layout():
    """桌面端布局"""
    col1, col2 = st.columns([1, 2])
    
    with col1:
        render_sidebar()
        render_analysis_form()
    
    with col2:
        render_progress()
        render_results()
```

### 2. 移动端优化

```css
/* 移动端样式优化 */
@media (max-width: 768px) {
    /* 调整字体大小 */
    .stMarkdown {
        font-size: 14px;
    }
    
    /* 调整按钮大小 */
    .stButton > button {
        width: 100%;
        padding: 0.75rem;
        font-size: 16px;
    }
    
    /* 调整输入框 */
    .stTextInput > div > div > input {
        font-size: 16px;
        padding: 0.75rem;
    }
    
    /* 调整表格 */
    .stDataFrame {
        font-size: 12px;
    }
    
    /* 隐藏不必要的元素 */
    .desktop-only {
        display: none;
    }
}
```

## 国际化支持

### 1. 多语言支持框架

```python
import gettext
from typing import Dict

class I18nManager:
    """国际化管理器"""
    
    def __init__(self):
        self.current_language = 'zh_CN'
        self.translations = {}
        self.load_translations()
    
    def load_translations(self):
        """加载翻译文件"""
        languages = ['zh_CN', 'en_US', 'zh_TW']
        
        for lang in languages:
            try:
                translation = gettext.translation(
                    'tradingagents', 
                    localedir='locales', 
                    languages=[lang]
                )
                self.translations[lang] = translation
            except FileNotFoundError:
                # 如果翻译文件不存在，使用默认语言
                self.translations[lang] = gettext.NullTranslations()
    
    def set_language(self, language: str):
        """设置当前语言"""
        if language in self.translations:
            self.current_language = language
            self.translations[language].install()
    
    def _(self, text: str) -> str:
        """翻译文本"""
        translation = self.translations.get(self.current_language)
        if translation:
            return translation.gettext(text)
        return text

# 全局国际化实例
i18n = I18nManager()
```

### 2. 界面文本国际化

```python
def render_internationalized_sidebar():
    """渲染国际化侧边栏"""
    with st.sidebar:
        # 语言选择
        language = st.selectbox(
            i18n._("Language"),
            options=['zh_CN', 'en_US', 'zh_TW'],
            format_func=lambda x: {
                'zh_CN': '简体中文',
                'en_US': 'English',
                'zh_TW': '繁體中文'
            }[x]
        )
        
        if language != i18n.current_language:
            i18n.set_language(language)
            st.experimental_rerun()
        
        st.title(i18n._("AI Configuration"))
        
        # 其他组件也使用i18n._()进行翻译
        st.subheader(i18n._("LLM Configuration"))
        # ...
```

通过这个详细的用户界面设计文档，开发者可以深入理解TradingAgents-CN的界面架构，并基于此进行界面定制和功能扩展。

## 相关文档

- [项目架构总览](./PROJECT_ARCHITECTURE.md)
- [智能体系统详细设计](./AGENTS_SYSTEM.md)
- [数据流系统架构](./DATA_FLOW_SYSTEM.md)
- [开发者指南](../development/DEVELOPER_GUIDE.md)