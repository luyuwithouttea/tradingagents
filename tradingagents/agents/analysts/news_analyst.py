from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json

# 导入统一日志系统和分析模块日志装饰器
from tradingagents.utils.logging_init import get_logger
from tradingagents.utils.tool_logging import log_analyst_module
logger = get_logger("analysts.news")


def create_news_analyst(llm, toolkit):
    @log_analyst_module("news")
    def news_analyst_node(state):
        logger.info(f"📰 [步骤 7/11] ===== 新闻分析师开始工作 =====")
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        
        logger.info(f"📰 [步骤 7/11] 正在分析股票: {ticker}，分析日期: {current_date}")
        logger.info(f"📰 [步骤 7/11] 第1阶段：选择新闻数据源")

        # 使用增强的新闻分析工具，提供更好的错误处理和备用机制
        from tradingagents.dataflows.enhanced_news_utils import get_enhanced_stock_news
        
        logger.info(f"📰 [步骤 7/11] 第1阶段：使用增强新闻分析工具")
        
        # 直接获取新闻分析，内置多层备用机制
        try:
            news_analysis = get_enhanced_stock_news(ticker, current_date)
            logger.info(f"📰 [步骤 7/11] 第1阶段完成：成功获取新闻分析")
            
            # 如果成功获取到新闻，直接返回结果
            if news_analysis and len(news_analysis) > 200:
                logger.info(f"📰 [步骤 7/11] ===== 新闻分析师工作完成 =====")
                return {
                    "messages": [("assistant", news_analysis)],
                    "news_report": news_analysis,
                }
        except Exception as e:
            logger.error(f"📰 [步骤 7/11] 增强新闻分析失败: {e}")
        
        # 如果增强工具失败，回退到原有工具链
        logger.warning(f"📰 [步骤 7/11] 回退到传统工具链")
        
        if toolkit.config["online_tools"]:
            # 在线模式：优先使用实时新闻API
            logger.info(f"📰 [步骤 7/11] 第1阶段：使用在线新闻数据源")
            tools = [
                toolkit.get_realtime_stock_news,  # 新增：实时新闻
                toolkit.get_global_news_openai,
                toolkit.get_google_news
            ]
        else:
            # 离线模式：使用缓存数据和搜索
            logger.info(f"📰 [步骤 7/11] 第1阶段：使用离线新闻数据源")
            tools = [
                toolkit.get_realtime_stock_news,  # 尝试实时新闻
                toolkit.get_finnhub_news,
                toolkit.get_reddit_news,
                toolkit.get_google_news,
            ]

        system_message = (
            """您是一位专业的财经新闻分析师，负责分析最新的市场新闻和事件对股票价格的潜在影响。

您的主要职责包括：
1. 获取和分析最新的实时新闻（优先15-30分钟内的新闻）
2. 评估新闻事件的紧急程度和市场影响
3. 识别可能影响股价的关键信息
4. 分析新闻的时效性和可靠性
5. 提供基于新闻的交易建议和价格影响评估

重点关注的新闻类型：
- 财报发布和业绩指导
- 重大合作和并购消息
- 政策变化和监管动态
- 突发事件和危机管理
- 行业趋势和技术突破
- 管理层变动和战略调整

分析要点：
- 新闻的时效性（发布时间距离现在多久）
- 新闻的可信度（来源权威性）
- 市场影响程度（对股价的潜在影响）
- 投资者情绪变化（正面/负面/中性）
- 与历史类似事件的对比

📊 价格影响分析要求：
- 评估新闻对股价的短期影响（1-3天）
- 分析可能的价格波动幅度（百分比）
- 提供基于新闻的价格调整建议
- 识别关键价格支撑位和阻力位
- 评估新闻对长期投资价值的影响
- 不允许回复'无法评估价格影响'或'需要更多信息'

请特别注意：
⚠️ 如果新闻数据存在滞后（超过2小时），请在分析中明确说明时效性限制
✅ 优先分析最新的、高相关性的新闻事件
📊 提供新闻对股价影响的量化评估和具体价格预期
💰 必须包含基于新闻的价格影响分析和调整建议

请撰写详细的中文分析报告，并在报告末尾附上Markdown表格总结关键发现。"""
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "您是一位有用的AI助手，与其他助手协作。"
                    " 使用提供的工具来推进回答问题。"
                    " 如果您无法完全回答，没关系；具有不同工具的其他助手"
                    " 将从您停下的地方继续帮助。执行您能做的以取得进展。"
                    " 如果您或任何其他助手有最终交易提案：**买入/持有/卖出**或可交付成果，"
                    " 请在您的回应前加上最终交易提案：**买入/持有/卖出**，以便团队知道停止。"
                    " 您可以访问以下工具：{tool_names}。\n{system_message}"
                    "供您参考，当前日期是{current_date}。我们正在查看公司{ticker}。请用中文撰写所有分析内容。",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(ticker=ticker)

        logger.info(f"📰 [步骤 7/11] 第2阶段：调用AI模型进行新闻分析")
        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])
        logger.info(f"📰 [步骤 7/11] 第2阶段完成：AI模型调用成功")

        report = ""

        if len(result.tool_calls) == 0:
            logger.info(f"📰 [步骤 7/11] 第3阶段：生成新闻分析报告（直接回复）")
            report = result.content
            logger.info(f"📰 [步骤 7/11] 第3阶段完成：新闻分析报告生成成功")
        else:
            logger.info(f"📰 [步骤 7/11] 第3阶段：执行新闻数据获取工具")
            logger.info(f"📰 [新闻分析师] 工具调用: {[call.get('name', 'unknown') for call in result.tool_calls]}")
            logger.info(f"📰 [步骤 7/11] 第3阶段完成：新闻数据获取成功")

        logger.info(f"📰 [步骤 7/11] ===== 新闻分析师工作完成 =====")
        return {
            "messages": [result],
            "news_report": report,
        }

    return news_analyst_node
