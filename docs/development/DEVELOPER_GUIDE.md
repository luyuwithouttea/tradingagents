# 开发者指南

## 概述

本指南为TradingAgents-CN项目的开发者提供详细的开发指导，包括环境搭建、代码结构、开发流程、测试方法、部署指南等内容。

## 开发环境搭建

### 1. 系统要求

**最低要求**：
- Python 3.10+
- 内存：8GB RAM
- 存储：10GB 可用空间
- 网络：稳定的互联网连接

**推荐配置**：
- Python 3.11
- 内存：16GB RAM
- 存储：20GB 可用空间
- GPU：支持CUDA的显卡（可选，用于本地模型推理）

### 2. 环境安装

#### 方式一：使用 uv（推荐）

```bash
# 安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 克隆项目
git clone https://github.com/your-repo/TradingAgents-CN.git
cd TradingAgents-CN

# 创建虚拟环境并安装依赖
uv venv
source .venv/bin/activate  # Linux/Mac
# 或 .venv\Scripts\activate  # Windows

uv pip install -r requirements.txt
```

#### 方式二：使用 pip

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

#### 方式三：使用 Docker

```bash
# 构建镜像
docker build -t tradingagents-cn .

# 运行容器
docker run -p 8501:8501 \
  -e DASHSCOPE_API_KEY=your_key \
  -e FINNHUB_API_KEY=your_key \
  tradingagents-cn
```

### 3. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑环境变量
vim .env
```

**必需的API密钥**：
```bash
# 阿里百炼（必需）
DASHSCOPE_API_KEY=your_dashscope_api_key

# Finnhub（必需，用于美股数据）
FINNHUB_API_KEY=your_finnhub_api_key

# Tushare（推荐，用于A股数据）
TUSHARE_TOKEN=your_tushare_token
```

**可选的API密钥**：
```bash
# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Google AI
GOOGLE_API_KEY=your_google_api_key

# Anthropic
ANTHROPIC_API_KEY=your_anthropic_api_key

# DeepSeek
DEEPSEEK_API_KEY=your_deepseek_api_key
```

### 4. 验证安装

```bash
# 运行测试
python -m pytest tests/ -v

# 启动Web界面
streamlit run web/app.py

# 测试CLI
python cli/main.py --help
```

## 项目结构详解

### 1. 核心目录结构

```
TradingAgents-CN/
├── tradingagents/           # 核心包
│   ├── agents/             # 智能体实现
│   │   ├── analyst/        # 分析师智能体
│   │   ├── researcher/     # 研究员智能体
│   │   ├── manager/        # 管理层智能体
│   │   ├── debater/        # 辩论者智能体
│   │   ├── trader/         # 交易员智能体
│   │   └── utils/          # 智能体工具
│   ├── dataflows/          # 数据流系统
│   │   ├── sources/        # 数据源
│   │   ├── processors/     # 数据处理器
│   │   └── cache/          # 缓存系统
│   ├── graph/              # LangGraph工作流
│   ├── tools/              # 工具集合
│   ├── utils/              # 通用工具
│   └── config/             # 配置管理
├── web/                    # Web界面
│   ├── components/         # UI组件
│   ├── utils/              # Web工具
│   └── assets/             # 静态资源
├── cli/                    # 命令行界面
│   ├── commands/           # CLI命令
│   └── utils/              # CLI工具
├── tests/                  # 测试代码
├── docs/                   # 文档
├── examples/               # 示例代码
└── scripts/                # 脚本工具
```

### 2. 核心模块说明

#### 智能体模块（tradingagents/agents/）

```python
# 智能体基类
class BaseAgent:
    """智能体基类"""
    
    def __init__(self, name: str, model: str, provider: str):
        self.name = name
        self.model = model
        self.provider = provider
        self.llm = self._create_llm()
        self.tools = self._load_tools()
    
    def _create_llm(self):
        """创建LLM实例"""
        pass
    
    def _load_tools(self):
        """加载工具"""
        pass
    
    def execute(self, state: dict) -> dict:
        """执行智能体任务"""
        pass
```

#### 数据流模块（tradingagents/dataflows/）

```python
# 数据源接口
class DataSourceInterface:
    """数据源接口"""
    
    def get_stock_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """获取股票数据"""
        raise NotImplementedError
    
    def get_technical_indicators(self, symbol: str) -> dict:
        """获取技术指标"""
        raise NotImplementedError
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """验证数据质量"""
        raise NotImplementedError
```

#### 工具模块（tradingagents/tools/）

```python
# 工具基类
class BaseTool:
    """工具基类"""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
    
    def run(self, **kwargs) -> str:
        """执行工具"""
        raise NotImplementedError
    
    def validate_input(self, **kwargs) -> bool:
        """验证输入参数"""
        return True
```

## 开发流程

### 1. 分支管理策略

```bash
# 主分支
main          # 生产环境代码
develop       # 开发环境代码

# 功能分支
feature/xxx   # 新功能开发
bugfix/xxx    # Bug修复
hotfix/xxx    # 紧急修复
release/xxx   # 发布准备
```

### 2. 开发工作流

```bash
# 1. 创建功能分支
git checkout develop
git pull origin develop
git checkout -b feature/new-agent

# 2. 开发和测试
# 编写代码...
python -m pytest tests/test_new_agent.py

# 3. 提交代码
git add .
git commit -m "feat: add new agent implementation"

# 4. 推送分支
git push origin feature/new-agent

# 5. 创建Pull Request
# 在GitHub/GitLab上创建PR

# 6. 代码审查和合并
# 审查通过后合并到develop分支
```

### 3. 代码规范

#### Python代码规范

```python
# 使用类型注解
def analyze_stock(symbol: str, date: str) -> Dict[str, Any]:
    """分析股票
    
    Args:
        symbol: 股票代码
        date: 分析日期
    
    Returns:
        分析结果字典
    
    Raises:
        ValueError: 当股票代码无效时
    """
    pass

# 使用dataclass
from dataclasses import dataclass
from typing import Optional

@dataclass
class StockData:
    """股票数据结构"""
    symbol: str
    price: float
    volume: int
    date: str
    market_cap: Optional[float] = None

# 使用枚举
from enum import Enum

class MarketType(Enum):
    """市场类型"""
    A_STOCK = "A股"
    US_STOCK = "美股"
    HK_STOCK = "港股"

# 异常处理
class TradingAgentsError(Exception):
    """项目基础异常"""
    pass

class DataSourceError(TradingAgentsError):
    """数据源异常"""
    pass

class AgentExecutionError(TradingAgentsError):
    """智能体执行异常"""
    pass
```

#### 代码格式化工具

```bash
# 安装格式化工具
pip install black isort flake8 mypy

# 格式化代码
black tradingagents/
isort tradingagents/

# 代码检查
flake8 tradingagents/
mypy tradingagents/
```

#### pre-commit配置

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3.10

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8

  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.3.0
    hooks:
      - id: mypy
```

### 4. 提交信息规范

```bash
# 提交信息格式
<type>(<scope>): <subject>

<body>

<footer>

# 类型说明
feat:     新功能
fix:      Bug修复
docs:     文档更新
style:    代码格式调整
refactor: 代码重构
test:     测试相关
chore:    构建过程或辅助工具的变动

# 示例
feat(agents): add sentiment analysis agent

Implement new sentiment analysis agent that can:
- Analyze news sentiment
- Process social media data
- Generate sentiment scores

Closes #123
```

## 测试指南

### 1. 测试结构

```
tests/
├── unit/                   # 单元测试
│   ├── test_agents/        # 智能体测试
│   ├── test_dataflows/     # 数据流测试
│   ├── test_tools/         # 工具测试
│   └── test_utils/         # 工具函数测试
├── integration/            # 集成测试
│   ├── test_workflows/     # 工作流测试
│   ├── test_api/           # API测试
│   └── test_e2e/           # 端到端测试
├── fixtures/               # 测试数据
├── mocks/                  # 模拟对象
└── conftest.py             # pytest配置
```

### 2. 单元测试示例

```python
# tests/unit/test_agents/test_market_analyst.py
import pytest
from unittest.mock import Mock, patch
from tradingagents.agents.analyst.market_analyst import MarketAnalyst

class TestMarketAnalyst:
    """市场分析师测试"""
    
    @pytest.fixture
    def market_analyst(self):
        """创建市场分析师实例"""
        return MarketAnalyst(
            model="qwen-plus-latest",
            provider="dashscope"
        )
    
    def test_init(self, market_analyst):
        """测试初始化"""
        assert market_analyst.name == "市场分析师"
        assert market_analyst.model == "qwen-plus-latest"
        assert market_analyst.provider == "dashscope"
    
    @patch('tradingagents.tools.stock_data.get_stock_data')
    def test_analyze_stock(self, mock_get_data, market_analyst):
        """测试股票分析"""
        # 模拟数据
        mock_get_data.return_value = {
            'symbol': 'AAPL',
            'price': 150.0,
            'volume': 1000000
        }
        
        # 执行测试
        result = market_analyst.analyze_stock('AAPL', '2024-01-01')
        
        # 验证结果
        assert 'analysis' in result
        assert 'recommendations' in result
        mock_get_data.assert_called_once_with('AAPL', '2024-01-01')
    
    def test_invalid_symbol(self, market_analyst):
        """测试无效股票代码"""
        with pytest.raises(ValueError):
            market_analyst.analyze_stock('', '2024-01-01')
```

### 3. 集成测试示例

```python
# tests/integration/test_workflows/test_trading_workflow.py
import pytest
from tradingagents.graph.trading_graph import create_trading_graph

class TestTradingWorkflow:
    """交易工作流集成测试"""
    
    @pytest.fixture
    def trading_graph(self):
        """创建交易图"""
        return create_trading_graph(
            model="qwen-plus-latest",
            provider="dashscope"
        )
    
    @pytest.mark.integration
    def test_full_analysis_workflow(self, trading_graph):
        """测试完整分析工作流"""
        # 准备输入
        initial_state = {
            "company_of_interest": "AAPL",
            "trade_date": "2024-01-01",
            "messages": []
        }
        
        # 执行工作流
        result = trading_graph.invoke(initial_state)
        
        # 验证结果
        assert 'trader_investment_plan' in result
        assert 'market_report' in result
        assert result['company_of_interest'] == 'AAPL'
    
    @pytest.mark.integration
    @pytest.mark.slow
    def test_multiple_stocks_analysis(self, trading_graph):
        """测试多股票分析"""
        stocks = ['AAPL', 'GOOGL', 'MSFT']
        results = []
        
        for stock in stocks:
            initial_state = {
                "company_of_interest": stock,
                "trade_date": "2024-01-01",
                "messages": []
            }
            result = trading_graph.invoke(initial_state)
            results.append(result)
        
        # 验证所有结果
        assert len(results) == 3
        for result in results:
            assert 'trader_investment_plan' in result
```

### 4. 测试配置

```python
# tests/conftest.py
import pytest
import os
from unittest.mock import Mock

@pytest.fixture(scope="session")
def test_config():
    """测试配置"""
    return {
        'model': 'qwen-plus-latest',
        'provider': 'dashscope',
        'test_symbol': 'AAPL',
        'test_date': '2024-01-01'
    }

@pytest.fixture
def mock_llm():
    """模拟LLM"""
    mock = Mock()
    mock.invoke.return_value = "模拟分析结果"
    return mock

@pytest.fixture
def mock_stock_data():
    """模拟股票数据"""
    return {
        'symbol': 'AAPL',
        'price': 150.0,
        'volume': 1000000,
        'market_cap': 2500000000000
    }

# 测试标记
pytest.mark.unit = pytest.mark.unit
pytest.mark.integration = pytest.mark.integration
pytest.mark.slow = pytest.mark.slow
pytest.mark.api = pytest.mark.api
```

### 5. 运行测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/ -v

# 运行集成测试
pytest tests/integration/ -v

# 运行特定测试
pytest tests/unit/test_agents/test_market_analyst.py::TestMarketAnalyst::test_analyze_stock -v

# 运行带标记的测试
pytest -m "not slow" -v
pytest -m "integration" -v

# 生成覆盖率报告
pytest --cov=tradingagents --cov-report=html

# 并行运行测试
pytest -n auto
```

## 新功能开发指南

### 1. 添加新智能体

#### 步骤1：创建智能体类

```python
# tradingagents/agents/analyst/sentiment_analyst.py
from typing import Dict, Any
from ..utils.base_agent import BaseAgent
from ...tools.sentiment_tools import SentimentAnalysisTool

class SentimentAnalyst(BaseAgent):
    """情绪分析师"""
    
    def __init__(self, model: str, provider: str):
        super().__init__(
            name="情绪分析师",
            model=model,
            provider=provider
        )
        self.sentiment_tool = SentimentAnalysisTool()
    
    def _load_tools(self):
        """加载工具"""
        return [self.sentiment_tool]
    
    def execute(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """执行情绪分析"""
        symbol = state.get('company_of_interest')
        date = state.get('trade_date')
        
        # 获取新闻数据
        news_data = self.sentiment_tool.get_news(symbol, date)
        
        # 分析情绪
        sentiment_score = self.sentiment_tool.analyze_sentiment(news_data)
        
        # 生成报告
        report = self._generate_report(sentiment_score, news_data)
        
        # 更新状态
        state['sentiment_report'] = report
        state['sentiment_score'] = sentiment_score
        
        return state
    
    def _generate_report(self, sentiment_score: float, news_data: list) -> str:
        """生成情绪分析报告"""
        prompt = f"""
        基于以下新闻数据和情绪评分，生成详细的情绪分析报告：
        
        情绪评分：{sentiment_score}
        新闻数据：{news_data}
        
        请分析：
        1. 市场情绪趋势
        2. 关键新闻影响
        3. 情绪风险评估
        4. 投资建议
        """
        
        return self.llm.invoke(prompt)
```

#### 步骤2：创建相关工具

```python
# tradingagents/tools/sentiment_tools.py
from typing import List, Dict
from .base_tool import BaseTool
import requests

class SentimentAnalysisTool(BaseTool):
    """情绪分析工具"""
    
    def __init__(self):
        super().__init__(
            name="sentiment_analysis",
            description="分析新闻和社交媒体情绪"
        )
    
    def get_news(self, symbol: str, date: str) -> List[Dict]:
        """获取新闻数据"""
        # 实现新闻获取逻辑
        pass
    
    def analyze_sentiment(self, news_data: List[Dict]) -> float:
        """分析情绪"""
        # 实现情绪分析逻辑
        pass
    
    def run(self, symbol: str, date: str) -> str:
        """执行工具"""
        news_data = self.get_news(symbol, date)
        sentiment_score = self.analyze_sentiment(news_data)
        
        return f"情绪评分：{sentiment_score}"
```

#### 步骤3：集成到工作流

```python
# tradingagents/graph/trading_graph.py
from ..agents.analyst.sentiment_analyst import SentimentAnalyst

def create_trading_graph(model: str, provider: str):
    """创建交易图"""
    # 创建智能体
    sentiment_analyst = SentimentAnalyst(model, provider)
    
    # 添加到工作流
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("sentiment_analyst", sentiment_analyst.execute)
    
    # 添加边
    workflow.add_edge("market_analyst", "sentiment_analyst")
    workflow.add_edge("sentiment_analyst", "bull_researcher")
    
    return workflow.compile()
```

#### 步骤4：添加测试

```python
# tests/unit/test_agents/test_sentiment_analyst.py
import pytest
from tradingagents.agents.analyst.sentiment_analyst import SentimentAnalyst

class TestSentimentAnalyst:
    """情绪分析师测试"""
    
    @pytest.fixture
    def sentiment_analyst(self):
        return SentimentAnalyst("qwen-plus-latest", "dashscope")
    
    def test_execute(self, sentiment_analyst):
        """测试执行"""
        state = {
            'company_of_interest': 'AAPL',
            'trade_date': '2024-01-01'
        }
        
        result = sentiment_analyst.execute(state)
        
        assert 'sentiment_report' in result
        assert 'sentiment_score' in result
```

### 2. 添加新数据源

#### 步骤1：实现数据源接口

```python
# tradingagents/dataflows/sources/alpha_vantage.py
from typing import Dict, Any
import pandas as pd
from .base_source import DataSourceInterface

class AlphaVantageSource(DataSourceInterface):
    """Alpha Vantage数据源"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://www.alphavantage.co/query"
    
    def get_stock_data(self, symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
        """获取股票数据"""
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'apikey': self.api_key,
            'outputsize': 'full'
        }
        
        response = requests.get(self.base_url, params=params)
        data = response.json()
        
        # 处理数据
        time_series = data.get('Time Series (Daily)', {})
        df = pd.DataFrame.from_dict(time_series, orient='index')
        
        # 数据清洗和格式化
        df = self._clean_data(df)
        
        return df
    
    def get_technical_indicators(self, symbol: str) -> Dict[str, Any]:
        """获取技术指标"""
        # 实现技术指标获取
        pass
    
    def validate_data(self, data: pd.DataFrame) -> bool:
        """验证数据质量"""
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        return all(col in data.columns for col in required_columns)
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗数据"""
        # 重命名列
        df.columns = ['open', 'high', 'low', 'close', 'volume']
        
        # 转换数据类型
        for col in df.columns:
            df[col] = pd.to_numeric(df[col])
        
        # 排序
        df.sort_index(inplace=True)
        
        return df
```

#### 步骤2：注册数据源

```python
# tradingagents/dataflows/manager.py
from .sources.alpha_vantage import AlphaVantageSource

class DataSourceManager:
    """数据源管理器"""
    
    def __init__(self):
        self.sources = {}
        self._register_default_sources()
    
    def _register_default_sources(self):
        """注册默认数据源"""
        # 注册Alpha Vantage
        if os.getenv('ALPHA_VANTAGE_API_KEY'):
            self.register_source(
                'alpha_vantage',
                AlphaVantageSource(os.getenv('ALPHA_VANTAGE_API_KEY'))
            )
    
    def register_source(self, name: str, source: DataSourceInterface):
        """注册数据源"""
        self.sources[name] = source
```

### 3. 添加新工具

```python
# tradingagents/tools/economic_indicators.py
from typing import Dict, Any
from .base_tool import BaseTool
import requests

class EconomicIndicatorsTool(BaseTool):
    """经济指标工具"""
    
    def __init__(self, api_key: str):
        super().__init__(
            name="economic_indicators",
            description="获取经济指标数据"
        )
        self.api_key = api_key
    
    def get_gdp_data(self, country: str) -> Dict[str, Any]:
        """获取GDP数据"""
        # 实现GDP数据获取
        pass
    
    def get_inflation_rate(self, country: str) -> float:
        """获取通胀率"""
        # 实现通胀率获取
        pass
    
    def get_interest_rate(self, country: str) -> float:
        """获取利率"""
        # 实现利率获取
        pass
    
    def run(self, indicator: str, country: str = "US") -> str:
        """执行工具"""
        if indicator == "gdp":
            data = self.get_gdp_data(country)
            return f"GDP数据：{data}"
        elif indicator == "inflation":
            rate = self.get_inflation_rate(country)
            return f"通胀率：{rate}%"
        elif indicator == "interest_rate":
            rate = self.get_interest_rate(country)
            return f"利率：{rate}%"
        else:
            return "不支持的指标类型"
```

## 性能优化指南

### 1. 缓存策略

```python
# tradingagents/utils/cache.py
import redis
import pickle
from typing import Any, Optional
from functools import wraps

class CacheManager:
    """缓存管理器"""
    
    def __init__(self, redis_url: str = None):
        if redis_url:
            self.redis_client = redis.from_url(redis_url)
        else:
            self.redis_client = None
        self.memory_cache = {}
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        # 先检查内存缓存
        if key in self.memory_cache:
            return self.memory_cache[key]
        
        # 再检查Redis缓存
        if self.redis_client:
            data = self.redis_client.get(key)
            if data:
                return pickle.loads(data)
        
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600):
        """设置缓存"""
        # 设置内存缓存
        self.memory_cache[key] = value
        
        # 设置Redis缓存
        if self.redis_client:
            self.redis_client.setex(
                key, 
                ttl, 
                pickle.dumps(value)
            )

def cache_result(ttl: int = 3600):
    """缓存装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # 检查缓存
            cache_manager = CacheManager()
            cached_result = cache_manager.get(cache_key)
            
            if cached_result is not None:
                return cached_result
            
            # 执行函数
            result = func(*args, **kwargs)
            
            # 缓存结果
            cache_manager.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator

# 使用示例
@cache_result(ttl=1800)  # 缓存30分钟
def get_stock_data(symbol: str, date: str):
    """获取股票数据（带缓存）"""
    # 实际的数据获取逻辑
    pass
```

### 2. 并发处理

```python
# tradingagents/utils/concurrent.py
import asyncio
import concurrent.futures
from typing import List, Callable, Any

class ConcurrentExecutor:
    """并发执行器"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
    
    def execute_parallel(self, tasks: List[Callable], *args, **kwargs) -> List[Any]:
        """并行执行任务"""
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = [executor.submit(task, *args, **kwargs) for task in tasks]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        return results
    
    async def execute_async(self, tasks: List[Callable], *args, **kwargs) -> List[Any]:
        """异步执行任务"""
        semaphore = asyncio.Semaphore(self.max_workers)
        
        async def run_task(task):
            async with semaphore:
                return await task(*args, **kwargs)
        
        results = await asyncio.gather(*[run_task(task) for task in tasks])
        return results

# 使用示例
executor = ConcurrentExecutor(max_workers=8)

# 并行获取多个股票数据
stocks = ['AAPL', 'GOOGL', 'MSFT']
tasks = [lambda symbol=s: get_stock_data(symbol, '2024-01-01') for s in stocks]
results = executor.execute_parallel(tasks)
```

### 3. 内存优化

```python
# tradingagents/utils/memory.py
import gc
import psutil
from typing import Any

class MemoryManager:
    """内存管理器"""
    
    @staticmethod
    def get_memory_usage() -> dict:
        """获取内存使用情况"""
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            'rss': memory_info.rss / 1024 / 1024,  # MB
            'vms': memory_info.vms / 1024 / 1024,  # MB
            'percent': process.memory_percent()
        }
    
    @staticmethod
    def cleanup_memory():
        """清理内存"""
        gc.collect()
    
    @staticmethod
    def monitor_memory(func):
        """内存监控装饰器"""
        def wrapper(*args, **kwargs):
            before = MemoryManager.get_memory_usage()
            result = func(*args, **kwargs)
            after = MemoryManager.get_memory_usage()
            
            print(f"内存使用变化：{after['rss'] - before['rss']:.2f} MB")
            
            return result
        return wrapper
```

## 部署指南

### 1. Docker部署

```dockerfile
# 多阶段构建
FROM python:3.11-slim-bookworm as builder

# 安装构建依赖
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# 安装uv
RUN pip install uv

# 复制依赖文件
COPY requirements.txt .

# 创建虚拟环境并安装依赖
RUN uv venv /opt/venv
RUN /opt/venv/bin/pip install -r requirements.txt

# 生产镜像
FROM python:3.11-slim-bookworm

# 安装运行时依赖
RUN apt-get update && apt-get install -y \
    wkhtmltopdf \
    xvfb \
    fonts-wqy-zenhei \
    && rm -rf /var/lib/apt/lists/*

# 复制虚拟环境
COPY --from=builder /opt/venv /opt/venv

# 设置环境变量
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app"

# 创建工作目录
WORKDIR /app

# 复制应用代码
COPY . .

# 创建非root用户
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# 暴露端口
EXPOSE 8501

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# 启动命令
CMD ["streamlit", "run", "web/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 2. Docker Compose部署

```yaml
# docker-compose.yml
version: '3.8'

services:
  tradingagents:
    build: .
    ports:
      - "8501:8501"
    environment:
      - DASHSCOPE_API_KEY=${DASHSCOPE_API_KEY}
      - FINNHUB_API_KEY=${FINNHUB_API_KEY}
      - REDIS_URL=redis://redis:6379
      - MONGODB_URL=mongodb://mongo:27017
    depends_on:
      - redis
      - mongo
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8501/_stcore/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    command: redis-server --appendonly yes

  mongo:
    image: mongo:6
    ports:
      - "27017:27017"
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password
    volumes:
      - mongo_data:/data/db
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - tradingagents
    restart: unless-stopped

volumes:
  redis_data:
  mongo_data:
```

### 3. Kubernetes部署

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: tradingagents
  labels:
    app: tradingagents
spec:
  replicas: 3
  selector:
    matchLabels:
      app: tradingagents
  template:
    metadata:
      labels:
        app: tradingagents
    spec:
      containers:
      - name: tradingagents
        image: tradingagents-cn:latest
        ports:
        - containerPort: 8501
        env:
        - name: DASHSCOPE_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: dashscope-api-key
        - name: FINNHUB_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-keys
              key: finnhub-api-key
        - name: REDIS_URL
          value: "redis://redis-service:6379"
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /_stcore/health
            port: 8501
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: tradingagents-service
spec:
  selector:
    app: tradingagents
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8501
  type: LoadBalancer
```

### 4. 监控和日志

```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./grafana/datasources:/etc/grafana/provisioning/datasources

  loki:
    image: grafana/loki
    ports:
      - "3100:3100"
    volumes:
      - ./loki.yml:/etc/loki/local-config.yaml
    command: -config.file=/etc/loki/local-config.yaml

  promtail:
    image: grafana/promtail
    volumes:
      - ./logs:/var/log
      - ./promtail.yml:/etc/promtail/config.yml
    command: -config.file=/etc/promtail/config.yml

volumes:
  prometheus_data:
  grafana_data:
```

## 故障排除

### 1. 常见问题

#### API密钥问题
```bash
# 检查环境变量
echo $DASHSCOPE_API_KEY
echo $FINNHUB_API_KEY

# 测试API连接
python -c "import os; from tradingagents.utils.api_test import test_apis; test_apis()"
```

#### 依赖问题
```bash
# 检查Python版本
python --version

# 检查依赖
pip list | grep -E "langchain|streamlit|pandas"

# 重新安装依赖
pip install -r requirements.txt --force-reinstall
```

#### 内存问题
```bash
# 检查内存使用
free -h
ps aux | grep python

# 清理缓存
python -c "import gc; gc.collect()"
```

### 2. 调试技巧

```python
# 启用调试模式
import logging
logging.basicConfig(level=logging.DEBUG)

# 使用调试装饰器
from tradingagents.utils.debug import debug_trace

@debug_trace
def problematic_function():
    # 问题代码
    pass

# 性能分析
import cProfile
cProfile.run('your_function()')
```

### 3. 日志分析

```bash
# 查看应用日志
tail -f logs/app.log

# 过滤错误日志
grep "ERROR" logs/app.log

# 分析性能日志
grep "PERFORMANCE" logs/app.log | tail -100
```

## 贡献指南

### 1. 贡献流程

1. Fork项目
2. 创建功能分支
3. 编写代码和测试
4. 提交Pull Request
5. 代码审查
6. 合并代码

### 2. 代码审查清单

- [ ] 代码符合项目规范
- [ ] 包含充分的测试
- [ ] 文档已更新
- [ ] 性能影响已评估
- [ ] 安全性已考虑
- [ ] 向后兼容性已确认

### 3. 发布流程

```bash
# 1. 更新版本号
vim setup.py
vim tradingagents/__init__.py

# 2. 更新CHANGELOG
vim CHANGELOG.md

# 3. 创建发布分支
git checkout -b release/v1.0.0

# 4. 提交更改
git add .
git commit -m "chore: prepare release v1.0.0"

# 5. 创建标签
git tag v1.0.0

# 6. 推送
git push origin release/v1.0.0
git push origin v1.0.0

# 7. 创建GitHub Release
# 在GitHub上创建Release
```

## 相关文档

- [项目架构总览](../architecture/PROJECT_ARCHITECTURE.md)
- [智能体系统详细设计](../architecture/AGENTS_SYSTEM.md)
- [数据流系统架构](../architecture/DATA_FLOW_SYSTEM.md)
- [用户界面设计](../architecture/USER_INTERFACE.md)
- [API文档](./API_REFERENCE.md)
- [部署指南](./DEPLOYMENT_GUIDE.md)