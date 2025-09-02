# API参考文档

## 概述

TradingAgents-CN 提供了丰富的API接口，包括核心智能体API、数据流API、工具API和配置API。本文档详细描述了所有可用的API接口、参数、返回值和使用示例。

## 核心智能体API

### 1. 市场分析师 (MarketAnalyst)

#### 类定义

```python
class MarketAnalyst(BaseAgent):
    """市场分析师智能体
    
    负责技术分析、价格趋势分析、成交量分析等市场数据分析任务。
    """
    
    def __init__(self, model: str, provider: str, **kwargs):
        """初始化市场分析师
        
        Args:
            model: LLM模型名称
            provider: LLM提供商
            **kwargs: 其他配置参数
        """
```

#### 主要方法

##### execute(state: Dict[str, Any]) -> Dict[str, Any]

执行市场分析任务。

**参数**：
- `state` (Dict[str, Any]): 包含分析状态的字典
  - `company_of_interest` (str): 股票代码
  - `trade_date` (str): 分析日期 (YYYY-MM-DD)
  - `messages` (List): 消息历史

**返回值**：
- `Dict[str, Any]`: 更新后的状态字典
  - `market_report` (str): 市场分析报告
  - `technical_indicators` (Dict): 技术指标数据
  - `price_trend` (str): 价格趋势分析

**示例**：

```python
from tradingagents.agents.analyst.market_analyst import MarketAnalyst

# 创建市场分析师
analyst = MarketAnalyst(
    model="qwen-plus-latest",
    provider="dashscope"
)

# 执行分析
state = {
    "company_of_interest": "AAPL",
    "trade_date": "2024-01-01",
    "messages": []
}

result = analyst.execute(state)
print(result["market_report"])
```

##### analyze_technical_indicators(symbol: str, data: pd.DataFrame) -> Dict[str, Any]

分析技术指标。

**参数**：
- `symbol` (str): 股票代码
- `data` (pd.DataFrame): 股票价格数据

**返回值**：
- `Dict[str, Any]`: 技术指标分析结果
  - `rsi` (float): RSI指标值
  - `macd` (Dict): MACD指标数据
  - `bollinger_bands` (Dict): 布林带数据
  - `moving_averages` (Dict): 移动平均线数据

**示例**：

```python
import pandas as pd

# 准备数据
data = pd.DataFrame({
    'open': [150.0, 151.0, 152.0],
    'high': [155.0, 156.0, 157.0],
    'low': [149.0, 150.0, 151.0],
    'close': [154.0, 155.0, 156.0],
    'volume': [1000000, 1100000, 1200000]
})

# 分析技术指标
indicators = analyst.analyze_technical_indicators("AAPL", data)
print(f"RSI: {indicators['rsi']}")
```

### 2. 新闻分析师 (NewsAnalyst)

#### 类定义

```python
class NewsAnalyst(BaseAgent):
    """新闻分析师智能体
    
    负责新闻数据收集、情绪分析、事件影响评估等任务。
    """
```

#### 主要方法

##### execute(state: Dict[str, Any]) -> Dict[str, Any]

执行新闻分析任务。

**参数**：
- `state` (Dict[str, Any]): 分析状态

**返回值**：
- `Dict[str, Any]`: 更新后的状态
  - `news_report` (str): 新闻分析报告
  - `sentiment_score` (float): 情绪评分 (-1到1)
  - `news_summary` (List[Dict]): 新闻摘要列表

**示例**：

```python
from tradingagents.agents.analyst.news_analyst import NewsAnalyst

analyst = NewsAnalyst(
    model="qwen-plus-latest",
    provider="dashscope"
)

state = {
    "company_of_interest": "AAPL",
    "trade_date": "2024-01-01"
}

result = analyst.execute(state)
print(f"情绪评分: {result['sentiment_score']}")
```

##### analyze_news_sentiment(news_data: List[Dict]) -> float

分析新闻情绪。

**参数**：
- `news_data` (List[Dict]): 新闻数据列表
  - `title` (str): 新闻标题
  - `content` (str): 新闻内容
  - `source` (str): 新闻来源
  - `published_at` (str): 发布时间

**返回值**：
- `float`: 情绪评分 (-1到1，-1最负面，1最正面)

### 3. 基本面分析师 (FundamentalsAnalyst)

#### 类定义

```python
class FundamentalsAnalyst(BaseAgent):
    """基本面分析师智能体
    
    负责财务数据分析、估值分析、行业比较等基本面分析任务。
    """
```

#### 主要方法

##### execute(state: Dict[str, Any]) -> Dict[str, Any]

执行基本面分析。

**返回值**：
- `Dict[str, Any]`: 分析结果
  - `fundamentals_report` (str): 基本面分析报告
  - `financial_metrics` (Dict): 财务指标
  - `valuation_analysis` (Dict): 估值分析

##### analyze_financial_metrics(symbol: str) -> Dict[str, Any]

分析财务指标。

**返回值**：
- `Dict[str, Any]`: 财务指标数据
  - `pe_ratio` (float): 市盈率
  - `pb_ratio` (float): 市净率
  - `roe` (float): 净资产收益率
  - `debt_to_equity` (float): 负债权益比
  - `current_ratio` (float): 流动比率

### 4. 交易员 (Trader)

#### 类定义

```python
class Trader(BaseAgent):
    """交易员智能体
    
    负责最终投资决策，综合所有分析结果给出具体的买入/卖出/持有建议。
    """
```

#### 主要方法

##### execute(state: Dict[str, Any]) -> Dict[str, Any]

执行交易决策。

**返回值**：
- `Dict[str, Any]`: 交易决策结果
  - `trader_investment_plan` (Dict): 投资计划
    - `decision` (str): 决策 ("买入"/"卖出"/"持有")
    - `target_price` (float): 目标价位
    - `confidence_level` (float): 置信度 (0-1)
    - `risk_score` (float): 风险评分 (0-10)
    - `reasoning` (str): 决策理由

**示例**：

```python
from tradingagents.agents.trader.trader import Trader

trader = Trader(
    model="qwen-plus-latest",
    provider="dashscope"
)

# 包含所有分析结果的状态
state = {
    "company_of_interest": "AAPL",
    "market_report": "技术分析显示上涨趋势...",
    "news_report": "新闻情绪积极...",
    "fundamentals_report": "基本面良好...",
    "investment_debate_state": {
        "bull_case": "看涨理由...",
        "bear_case": "看跌理由..."
    }
}

result = trader.execute(state)
decision = result["trader_investment_plan"]
print(f"投资建议: {decision['decision']}")
print(f"目标价位: {decision['target_price']}")
print(f"置信度: {decision['confidence_level']:.2%}")
```

## 数据流API

### 1. 统一数据接口 (UnifiedDataInterface)

#### 类定义

```python
class UnifiedDataInterface:
    """统一数据接口
    
    提供统一的数据访问接口，支持多种数据源。
    """
    
    def __init__(self, config: Dict[str, Any]):
        """初始化数据接口
        
        Args:
            config: 配置字典
                - data_sources: 数据源配置
                - cache_config: 缓存配置
                - retry_config: 重试配置
        """
```

#### 主要方法

##### get_stock_data(symbol: str, start_date: str, end_date: str, **kwargs) -> pd.DataFrame

获取股票数据。

**参数**：
- `symbol` (str): 股票代码
- `start_date` (str): 开始日期 (YYYY-MM-DD)
- `end_date` (str): 结束日期 (YYYY-MM-DD)
- `**kwargs`: 其他参数
  - `interval` (str): 数据间隔 ('1d', '1h', '5m')
  - `adjust` (bool): 是否复权

**返回值**：
- `pd.DataFrame`: 股票数据
  - `open` (float): 开盘价
  - `high` (float): 最高价
  - `low` (float): 最低价
  - `close` (float): 收盘价
  - `volume` (int): 成交量
  - `adj_close` (float): 复权收盘价

**示例**：

```python
from tradingagents.dataflows.unified_interface import UnifiedDataInterface

# 创建数据接口
data_interface = UnifiedDataInterface({
    'data_sources': {
        'primary': 'yfinance',
        'fallback': ['tushare', 'akshare']
    },
    'cache_config': {
        'enabled': True,
        'ttl': 3600
    }
})

# 获取股票数据
data = data_interface.get_stock_data(
    symbol="AAPL",
    start_date="2024-01-01",
    end_date="2024-01-31",
    interval="1d"
)

print(data.head())
```

##### get_technical_indicators(symbol: str, period: int = 30, **kwargs) -> Dict[str, Any]

获取技术指标。

**参数**：
- `symbol` (str): 股票代码
- `period` (int): 计算周期
- `**kwargs`: 其他参数

**返回值**：
- `Dict[str, Any]`: 技术指标数据

##### get_company_info(symbol: str) -> Dict[str, Any]

获取公司信息。

**返回值**：
- `Dict[str, Any]`: 公司信息
  - `name` (str): 公司名称
  - `sector` (str): 所属行业
  - `market_cap` (float): 市值
  - `description` (str): 公司描述

### 2. 数据源管理器 (DataSourceManager)

#### 类定义

```python
class DataSourceManager:
    """数据源管理器
    
    管理多个数据源，提供数据源注册、选择、故障转移等功能。
    """
```

#### 主要方法

##### register_source(name: str, source: DataSourceInterface, priority: int = 0)

注册数据源。

**参数**：
- `name` (str): 数据源名称
- `source` (DataSourceInterface): 数据源实例
- `priority` (int): 优先级 (数字越大优先级越高)

##### get_data_with_fallback(method: str, *args, **kwargs) -> Any

使用故障转移机制获取数据。

**参数**：
- `method` (str): 数据获取方法名
- `*args, **kwargs`: 方法参数

**返回值**：
- `Any`: 数据获取结果

**示例**：

```python
from tradingagents.dataflows.manager import DataSourceManager
from tradingagents.dataflows.sources.yfinance_source import YFinanceSource
from tradingagents.dataflows.sources.tushare_source import TushareSource

# 创建管理器
manager = DataSourceManager()

# 注册数据源
manager.register_source("yfinance", YFinanceSource(), priority=10)
manager.register_source("tushare", TushareSource(token="your_token"), priority=5)

# 获取数据（自动故障转移）
data = manager.get_data_with_fallback(
    "get_stock_data",
    symbol="AAPL",
    start_date="2024-01-01",
    end_date="2024-01-31"
)
```

## 工具API

### 1. 股票数据工具 (StockDataTool)

#### 类定义

```python
class StockDataTool(BaseTool):
    """股票数据工具
    
    提供股票数据获取功能，可以被LangChain智能体调用。
    """
```

#### 主要方法

##### run(symbol: str, start_date: str = None, end_date: str = None) -> str

获取股票数据。

**参数**：
- `symbol` (str): 股票代码
- `start_date` (str, optional): 开始日期
- `end_date` (str, optional): 结束日期

**返回值**：
- `str`: 格式化的股票数据字符串

**示例**：

```python
from tradingagents.tools.stock_data_tool import StockDataTool

tool = StockDataTool()
result = tool.run(symbol="AAPL", start_date="2024-01-01")
print(result)
```

### 2. 新闻工具 (NewsDataTool)

#### 类定义

```python
class NewsDataTool(BaseTool):
    """新闻数据工具
    
    提供新闻数据获取和分析功能。
    """
```

#### 主要方法

##### run(symbol: str, days: int = 7, language: str = "en") -> str

获取新闻数据。

**参数**：
- `symbol` (str): 股票代码或公司名称
- `days` (int): 获取最近几天的新闻
- `language` (str): 新闻语言

**返回值**：
- `str`: 格式化的新闻数据

### 3. 技术指标工具 (TechnicalIndicatorsTool)

#### 类定义

```python
class TechnicalIndicatorsTool(BaseTool):
    """技术指标工具
    
    计算和提供各种技术指标。
    """
```

#### 主要方法

##### calculate_rsi(prices: List[float], period: int = 14) -> float

计算RSI指标。

**参数**：
- `prices` (List[float]): 价格序列
- `period` (int): 计算周期

**返回值**：
- `float`: RSI值 (0-100)

##### calculate_macd(prices: List[float], fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, List[float]]

计算MACD指标。

**参数**：
- `prices` (List[float]): 价格序列
- `fast` (int): 快线周期
- `slow` (int): 慢线周期
- `signal` (int): 信号线周期

**返回值**：
- `Dict[str, List[float]]`: MACD数据
  - `macd` (List[float]): MACD线
  - `signal` (List[float]): 信号线
  - `histogram` (List[float]): 柱状图

## 工作流API

### 1. 交易图 (TradingGraph)

#### 函数定义

```python
def create_trading_graph(
    model: str = "qwen-plus-latest",
    provider: str = "dashscope",
    config: Dict[str, Any] = None
) -> CompiledGraph:
    """创建交易分析工作流图
    
    Args:
        model: LLM模型名称
        provider: LLM提供商
        config: 配置参数
    
    Returns:
        CompiledGraph: 编译后的工作流图
    """
```

#### 使用示例

```python
from tradingagents.graph.trading_graph import create_trading_graph

# 创建工作流
graph = create_trading_graph(
    model="qwen-plus-latest",
    provider="dashscope",
    config={
        "enable_memory": True,
        "max_debate_rounds": 3,
        "include_risk_analysis": True
    }
)

# 执行分析
initial_state = {
    "company_of_interest": "AAPL",
    "trade_date": "2024-01-01",
    "messages": []
}

result = graph.invoke(initial_state)
print(result["trader_investment_plan"])
```

### 2. 状态管理 (AgentState)

#### 类定义

```python
class AgentState(TypedDict):
    """智能体状态定义"""
    
    # 基本信息
    company_of_interest: str
    trade_date: str
    messages: List[BaseMessage]
    
    # 分析报告
    market_report: Optional[str]
    news_report: Optional[str]
    fundamentals_report: Optional[str]
    social_media_report: Optional[str]
    
    # 研究结果
    bull_case: Optional[str]
    bear_case: Optional[str]
    
    # 辩论状态
    investment_debate_state: Optional[Dict[str, Any]]
    
    # 最终决策
    trader_investment_plan: Optional[Dict[str, Any]]
    
    # 元数据
    analysis_metadata: Optional[Dict[str, Any]]
```

## 配置API

### 1. 配置管理器 (ConfigManager)

#### 类定义

```python
class ConfigManager:
    """配置管理器
    
    管理应用程序配置，支持环境变量、配置文件等多种配置源。
    """
    
    def __init__(self, config_path: str = None):
        """初始化配置管理器
        
        Args:
            config_path: 配置文件路径
        """
```

#### 主要方法

##### get(key: str, default: Any = None) -> Any

获取配置值。

**参数**：
- `key` (str): 配置键，支持点号分隔的嵌套键
- `default` (Any): 默认值

**返回值**：
- `Any`: 配置值

**示例**：

```python
from tradingagents.config.manager import ConfigManager

config = ConfigManager()

# 获取API密钥
api_key = config.get("DASHSCOPE_API_KEY")

# 获取嵌套配置
model_config = config.get("llm.model", "qwen-plus-latest")

# 获取数据库配置
db_config = config.get("database.mongodb", {
    "enabled": False,
    "url": "mongodb://localhost:27017"
})
```

##### set(key: str, value: Any)

设置配置值。

##### load_from_file(file_path: str)

从文件加载配置。

##### validate_config() -> Dict[str, bool]

验证配置完整性。

**返回值**：
- `Dict[str, bool]`: 验证结果
  - 键为配置项名称
  - 值为验证是否通过

### 2. 环境配置 (EnvironmentConfig)

#### 类定义

```python
class EnvironmentConfig:
    """环境配置类
    
    管理环境相关的配置，如API密钥、数据库连接等。
    """
```

#### 主要属性

```python
# LLM配置
DASHSCOPE_API_KEY: str
OPENAI_API_KEY: Optional[str]
GOOGLE_API_KEY: Optional[str]
ANTHROPIC_API_KEY: Optional[str]
DEEPSEEK_API_KEY: Optional[str]

# 数据源配置
FINNHUB_API_KEY: str
TUSHARE_TOKEN: Optional[str]
ALPHA_VANTAGE_API_KEY: Optional[str]

# 数据库配置
MONGODB_URL: Optional[str]
REDIS_URL: Optional[str]

# 应用配置
LOG_LEVEL: str = "INFO"
CACHE_ENABLED: bool = True
DEBUG_MODE: bool = False
```

## 异常处理API

### 1. 异常类定义

```python
class TradingAgentsError(Exception):
    """项目基础异常类"""
    pass

class DataSourceError(TradingAgentsError):
    """数据源异常"""
    pass

class AgentExecutionError(TradingAgentsError):
    """智能体执行异常"""
    pass

class ConfigurationError(TradingAgentsError):
    """配置异常"""
    pass

class APIError(TradingAgentsError):
    """API调用异常"""
    
    def __init__(self, message: str, status_code: int = None, response: str = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response

class ValidationError(TradingAgentsError):
    """数据验证异常"""
    pass
```

### 2. 异常处理示例

```python
from tradingagents.exceptions import DataSourceError, APIError

try:
    # 获取股票数据
    data = data_interface.get_stock_data("AAPL", "2024-01-01", "2024-01-31")
except DataSourceError as e:
    print(f"数据源错误: {e}")
    # 使用备用数据源或缓存数据
except APIError as e:
    print(f"API调用失败: {e}, 状态码: {e.status_code}")
    # 重试或降级处理
except Exception as e:
    print(f"未知错误: {e}")
    # 通用错误处理
```

## 日志API

### 1. 日志管理器 (LogManager)

#### 类定义

```python
class LogManager:
    """日志管理器
    
    提供统一的日志记录功能，支持多种输出格式和级别。
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """初始化日志管理器
        
        Args:
            config: 日志配置
                - level: 日志级别
                - format: 日志格式
                - handlers: 处理器配置
        """
```

#### 使用示例

```python
from tradingagents.utils.logging import LogManager

# 创建日志管理器
log_manager = LogManager({
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "handlers": {
        "file": {
            "enabled": True,
            "filename": "logs/app.log",
            "max_size": "10MB",
            "backup_count": 5
        },
        "console": {
            "enabled": True
        }
    }
})

# 获取日志记录器
logger = log_manager.get_logger("market_analyst")

# 记录日志
logger.info("开始分析股票: AAPL")
logger.warning("数据质量检查发现异常")
logger.error("API调用失败", exc_info=True)
```

## 缓存API

### 1. 缓存管理器 (CacheManager)

#### 类定义

```python
class CacheManager:
    """缓存管理器
    
    提供多级缓存功能，支持内存缓存和Redis缓存。
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """初始化缓存管理器
        
        Args:
            config: 缓存配置
                - memory_cache: 内存缓存配置
                - redis_cache: Redis缓存配置
        """
```

#### 主要方法

##### get(key: str) -> Any

获取缓存值。

##### set(key: str, value: Any, ttl: int = 3600)

设置缓存值。

##### delete(key: str)

删除缓存。

##### clear(pattern: str = None)

清空缓存。

#### 使用示例

```python
from tradingagents.utils.cache import CacheManager

# 创建缓存管理器
cache = CacheManager({
    "memory_cache": {
        "enabled": True,
        "max_size": 1000
    },
    "redis_cache": {
        "enabled": True,
        "url": "redis://localhost:6379",
        "db": 0
    }
})

# 使用缓存
key = "stock_data:AAPL:2024-01-01"
data = cache.get(key)

if data is None:
    # 获取数据
    data = fetch_stock_data("AAPL", "2024-01-01")
    # 缓存数据（1小时）
    cache.set(key, data, ttl=3600)

return data
```

## 性能监控API

### 1. 性能监控器 (PerformanceMonitor)

#### 类定义

```python
class PerformanceMonitor:
    """性能监控器
    
    监控应用程序性能，包括执行时间、内存使用、API调用次数等。
    """
```

#### 主要方法

##### start_timer(name: str) -> str

开始计时。

##### stop_timer(timer_id: str) -> float

停止计时并返回耗时。

##### record_metric(name: str, value: float, tags: Dict[str, str] = None)

记录指标。

##### get_metrics(name: str = None) -> Dict[str, Any]

获取指标数据。

#### 使用示例

```python
from tradingagents.utils.monitoring import PerformanceMonitor

monitor = PerformanceMonitor()

# 监控函数执行时间
@monitor.time_it("stock_analysis")
def analyze_stock(symbol):
    # 分析逻辑
    pass

# 手动计时
timer_id = monitor.start_timer("data_fetch")
data = fetch_data()
elapsed = monitor.stop_timer(timer_id)

# 记录自定义指标
monitor.record_metric("api_calls", 1, {"provider": "finnhub"})
monitor.record_metric("memory_usage", get_memory_usage())

# 获取指标
metrics = monitor.get_metrics()
print(f"平均分析时间: {metrics['stock_analysis']['avg']:.2f}s")
```

## 数据验证API

### 1. 数据验证器 (DataValidator)

#### 类定义

```python
class DataValidator:
    """数据验证器
    
    验证数据质量和完整性。
    """
```

#### 主要方法

##### validate_stock_data(data: pd.DataFrame) -> ValidationResult

验证股票数据。

##### validate_symbol(symbol: str) -> bool

验证股票代码格式。

##### validate_date_range(start_date: str, end_date: str) -> bool

验证日期范围。

#### 使用示例

```python
from tradingagents.utils.validation import DataValidator, ValidationResult

validator = DataValidator()

# 验证股票代码
if not validator.validate_symbol("AAPL"):
    raise ValueError("无效的股票代码")

# 验证股票数据
data = get_stock_data("AAPL")
result = validator.validate_stock_data(data)

if not result.is_valid:
    print(f"数据验证失败: {result.errors}")
    # 处理验证错误
else:
    print("数据验证通过")
```

## 工具函数API

### 1. 日期工具 (DateUtils)

```python
class DateUtils:
    """日期工具类"""
    
    @staticmethod
    def parse_date(date_str: str) -> datetime:
        """解析日期字符串"""
        pass
    
    @staticmethod
    def format_date(date: datetime, format_str: str = "%Y-%m-%d") -> str:
        """格式化日期"""
        pass
    
    @staticmethod
    def get_trading_days(start_date: str, end_date: str, market: str = "US") -> List[str]:
        """获取交易日列表"""
        pass
    
    @staticmethod
    def is_trading_day(date: str, market: str = "US") -> bool:
        """判断是否为交易日"""
        pass
```

### 2. 数据转换工具 (DataUtils)

```python
class DataUtils:
    """数据转换工具类"""
    
    @staticmethod
    def normalize_symbol(symbol: str, market: str = None) -> str:
        """标准化股票代码"""
        pass
    
    @staticmethod
    def detect_market(symbol: str) -> str:
        """检测股票市场"""
        pass
    
    @staticmethod
    def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
        """货币转换"""
        pass
    
    @staticmethod
    def calculate_returns(prices: List[float]) -> List[float]:
        """计算收益率"""
        pass
```

## 错误码参考

### 1. 系统错误码

| 错误码 | 描述 | 解决方案 |
|--------|------|----------|
| 1001 | 配置文件不存在 | 检查配置文件路径 |
| 1002 | API密钥无效 | 验证API密钥 |
| 1003 | 网络连接失败 | 检查网络连接 |
| 1004 | 数据源不可用 | 切换备用数据源 |
| 1005 | 内存不足 | 增加内存或优化代码 |

### 2. 数据错误码

| 错误码 | 描述 | 解决方案 |
|--------|------|----------|
| 2001 | 股票代码无效 | 检查股票代码格式 |
| 2002 | 日期格式错误 | 使用YYYY-MM-DD格式 |
| 2003 | 数据缺失 | 检查数据完整性 |
| 2004 | 数据质量差 | 使用数据清洗功能 |

### 3. API错误码

| 错误码 | 描述 | 解决方案 |
|--------|------|----------|
| 3001 | API调用超限 | 等待或升级API套餐 |
| 3002 | API响应超时 | 增加超时时间或重试 |
| 3003 | API返回错误 | 检查API参数 |

## 版本兼容性

### 当前版本：v0.1.9

#### 支持的Python版本
- Python 3.10+
- Python 3.11 (推荐)
- Python 3.12 (实验性支持)

#### 依赖版本要求
- langchain >= 0.1.0
- langgraph >= 0.0.40
- streamlit >= 1.28.0
- pandas >= 2.0.0
- numpy >= 1.24.0

#### 向后兼容性
- v0.1.x 系列保持API兼容
- 废弃的API会在下个主版本中移除
- 配置文件格式保持兼容

## 相关文档

- [项目架构总览](../architecture/PROJECT_ARCHITECTURE.md)
- [开发者指南](./DEVELOPER_GUIDE.md)
- [部署指南](./DEPLOYMENT_GUIDE.md)
- [智能体系统详细设计](../architecture/AGENTS_SYSTEM.md)
- [数据流系统架构](../architecture/DATA_FLOW_SYSTEM.md)
- [用户界面设计](../architecture/USER_INTERFACE.md)