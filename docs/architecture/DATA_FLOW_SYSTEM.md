# 数据流系统架构文档

## 概述

TradingAgents-CN 的数据流系统是整个智能体系统的数据基础，负责从多个数据源获取、处理、缓存和分发股票相关数据。系统采用统一接口设计，支持多种数据源的无缝切换和组合使用。

## 数据流架构设计

### 1. 整体架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   数据源层      │    │   接口抽象层    │    │   智能体层      │
│  Data Sources   │────│  Interface      │────│   Agents        │
│                 │    │   Layer         │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   缓存层        │    │   数据处理层    │    │   结果输出层    │
│  Cache Layer    │    │  Processing     │    │   Output        │
│                 │    │   Layer         │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### 2. 数据源分类

#### 2.1 中国市场数据源

**A股数据源**：
- **Tushare**：专业金融数据平台（推荐）
- **AKShare**：开源金融数据库
- **BaoStock**：免费股票数据接口

**港股数据源**：
- **改进的港股工具**：专门优化的港股数据获取
- **yfinance**：Yahoo Finance港股数据

#### 2.2 国际市场数据源

**美股数据源**：
- **yfinance**：Yahoo Finance美股数据
- **FinnHub**：专业金融数据API
- **Alpha Vantage**：金融数据服务（可选）

#### 2.3 新闻和情绪数据源

**新闻数据**：
- **Google News API**：全球新闻数据
- **FinnHub News**：金融新闻专业数据
- **RSS新闻源**：各大财经媒体RSS

**社交媒体数据**：
- **Reddit API**：Reddit投资社区数据
- **Twitter API**：Twitter情绪数据（可选）
- **股吧数据**：中国股票论坛数据（可选）

## 统一数据接口设计

### 1. 接口抽象层

**文件位置**：`tradingagents/dataflows/interface.py`

```python
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime

@dataclass
class StockData:
    """统一股票数据结构"""
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float
    volume: int
    market_cap: Optional[float]
    timestamp: datetime
    market: str  # "A股", "港股", "美股"
    currency: str  # "CNY", "HKD", "USD"

@dataclass
class TechnicalIndicators:
    """技术指标数据结构"""
    symbol: str
    rsi: Optional[float]
    macd: Optional[Dict[str, float]]
    bollinger_bands: Optional[Dict[str, float]]
    moving_averages: Optional[Dict[str, float]]
    volume_indicators: Optional[Dict[str, float]]
    timestamp: datetime

class DataSourceInterface(ABC):
    """数据源接口基类"""
    
    @abstractmethod
    def get_stock_data(self, symbol: str) -> StockData:
        """获取股票基础数据"""
        pass
    
    @abstractmethod
    def get_historical_data(self, symbol: str, period: str) -> List[StockData]:
        """获取历史数据"""
        pass
    
    @abstractmethod
    def get_technical_indicators(self, symbol: str) -> TechnicalIndicators:
        """获取技术指标"""
        pass
    
    @abstractmethod
    def search_stocks(self, query: str) -> List[Dict[str, str]]:
        """搜索股票"""
        pass
```

### 2. 具体数据源实现

#### 2.1 Tushare数据源

```python
class TushareDataSource(DataSourceInterface):
    """Tushare数据源实现"""
    
    def __init__(self, token: str):
        import tushare as ts
        self.ts = ts
        self.ts.set_token(token)
        self.pro = ts.pro_api()
    
    def get_stock_data(self, symbol: str) -> StockData:
        """获取股票实时数据"""
        try:
            # 获取基础信息
            basic_info = self.pro.stock_basic(
                ts_code=symbol, 
                fields='ts_code,symbol,name,area,industry,market'
            )
            
            # 获取实时价格
            daily_data = self.pro.daily(
                ts_code=symbol,
                trade_date=datetime.now().strftime('%Y%m%d')
            )
            
            if daily_data.empty:
                # 如果当天没有数据，获取最近交易日数据
                daily_data = self.pro.daily(
                    ts_code=symbol,
                    start_date=(datetime.now() - timedelta(days=7)).strftime('%Y%m%d'),
                    end_date=datetime.now().strftime('%Y%m%d')
                ).head(1)
            
            return StockData(
                symbol=symbol,
                name=basic_info.iloc[0]['name'],
                price=daily_data.iloc[0]['close'],
                change=daily_data.iloc[0]['change'],
                change_percent=daily_data.iloc[0]['pct_chg'],
                volume=int(daily_data.iloc[0]['vol']),
                market_cap=None,  # 需要额外计算
                timestamp=datetime.now(),
                market="A股",
                currency="CNY"
            )
            
        except Exception as e:
            logger.error(f"Tushare数据获取失败: {e}")
            raise DataSourceError(f"无法获取{symbol}的数据: {e}")
    
    def get_technical_indicators(self, symbol: str) -> TechnicalIndicators:
        """获取技术指标"""
        try:
            # 获取历史数据用于计算技术指标
            end_date = datetime.now().strftime('%Y%m%d')
            start_date = (datetime.now() - timedelta(days=100)).strftime('%Y%m%d')
            
            df = self.pro.daily(
                ts_code=symbol,
                start_date=start_date,
                end_date=end_date
            ).sort_values('trade_date')
            
            # 使用stockstats计算技术指标
            from stockstats import StockDataFrame
            stock_df = StockDataFrame.retype(df.rename(columns={
                'trade_date': 'date',
                'vol': 'volume'
            }))
            
            # 计算各种技术指标
            rsi = stock_df['rsi_14'].iloc[-1] if not stock_df['rsi_14'].empty else None
            
            macd_data = {
                'macd': stock_df['macd'].iloc[-1] if not stock_df['macd'].empty else None,
                'signal': stock_df['macds'].iloc[-1] if not stock_df['macds'].empty else None,
                'histogram': stock_df['macdh'].iloc[-1] if not stock_df['macdh'].empty else None
            }
            
            return TechnicalIndicators(
                symbol=symbol,
                rsi=rsi,
                macd=macd_data,
                bollinger_bands=self._calculate_bollinger_bands(stock_df),
                moving_averages=self._calculate_moving_averages(stock_df),
                volume_indicators=self._calculate_volume_indicators(stock_df),
                timestamp=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"技术指标计算失败: {e}")
            raise DataSourceError(f"无法计算{symbol}的技术指标: {e}")
```

#### 2.2 yfinance数据源

```python
class YFinanceDataSource(DataSourceInterface):
    """yfinance数据源实现"""
    
    def __init__(self):
        import yfinance as yf
        self.yf = yf
    
    def get_stock_data(self, symbol: str) -> StockData:
        """获取股票数据"""
        try:
            ticker = self.yf.Ticker(symbol)
            info = ticker.info
            hist = ticker.history(period="1d")
            
            if hist.empty:
                raise DataSourceError(f"无法获取{symbol}的数据")
            
            latest = hist.iloc[-1]
            
            # 判断市场类型
            market = self._determine_market(symbol)
            currency = self._get_currency(market)
            
            return StockData(
                symbol=symbol,
                name=info.get('longName', symbol),
                price=latest['Close'],
                change=latest['Close'] - latest['Open'],
                change_percent=((latest['Close'] - latest['Open']) / latest['Open']) * 100,
                volume=int(latest['Volume']),
                market_cap=info.get('marketCap'),
                timestamp=datetime.now(),
                market=market,
                currency=currency
            )
            
        except Exception as e:
            logger.error(f"yfinance数据获取失败: {e}")
            raise DataSourceError(f"无法获取{symbol}的数据: {e}")
    
    def _determine_market(self, symbol: str) -> str:
        """根据股票代码判断市场"""
        if symbol.endswith('.HK'):
            return "港股"
        elif symbol.endswith('.SS') or symbol.endswith('.SZ'):
            return "A股"
        else:
            return "美股"
    
    def _get_currency(self, market: str) -> str:
        """根据市场获取货币类型"""
        currency_map = {
            "A股": "CNY",
            "港股": "HKD",
            "美股": "USD"
        }
        return currency_map.get(market, "USD")
```

### 3. 数据源管理器

```python
class DataSourceManager:
    """数据源管理器"""
    
    def __init__(self):
        self.data_sources = {}
        self.fallback_sources = {}
        self._initialize_data_sources()
    
    def _initialize_data_sources(self):
        """初始化数据源"""
        # A股数据源
        if os.getenv('TUSHARE_TOKEN'):
            self.data_sources['A股'] = TushareDataSource(os.getenv('TUSHARE_TOKEN'))
            self.fallback_sources['A股'] = [AKShareDataSource(), BaoStockDataSource()]
        
        # 美股数据源
        self.data_sources['美股'] = YFinanceDataSource()
        if os.getenv('FINNHUB_API_KEY'):
            self.fallback_sources['美股'] = [FinnHubDataSource(os.getenv('FINNHUB_API_KEY'))]
        
        # 港股数据源
        self.data_sources['港股'] = ImprovedHKStockDataSource()
        self.fallback_sources['港股'] = [YFinanceDataSource()]
    
    def get_stock_data(self, symbol: str, market: str = None) -> StockData:
        """获取股票数据，支持自动降级"""
        if not market:
            market = self._detect_market(symbol)
        
        # 尝试主数据源
        try:
            primary_source = self.data_sources.get(market)
            if primary_source:
                return primary_source.get_stock_data(symbol)
        except Exception as e:
            logger.warning(f"主数据源失败，尝试备用数据源: {e}")
        
        # 尝试备用数据源
        fallback_sources = self.fallback_sources.get(market, [])
        for source in fallback_sources:
            try:
                return source.get_stock_data(symbol)
            except Exception as e:
                logger.warning(f"备用数据源失败: {e}")
                continue
        
        raise DataSourceError(f"所有数据源都无法获取{symbol}的数据")
    
    def _detect_market(self, symbol: str) -> str:
        """自动检测股票市场"""
        if symbol.endswith('.HK'):
            return "港股"
        elif symbol.endswith('.SS') or symbol.endswith('.SZ'):
            return "A股"
        elif len(symbol) == 6 and symbol.isdigit():
            return "A股"
        else:
            return "美股"
```

## 数据处理和转换

### 1. 数据标准化

```python
class DataNormalizer:
    """数据标准化处理器"""
    
    @staticmethod
    def normalize_stock_data(raw_data: Dict, source_type: str) -> StockData:
        """标准化股票数据"""
        normalizers = {
            'tushare': DataNormalizer._normalize_tushare_data,
            'yfinance': DataNormalizer._normalize_yfinance_data,
            'akshare': DataNormalizer._normalize_akshare_data,
            'finnhub': DataNormalizer._normalize_finnhub_data
        }
        
        normalizer = normalizers.get(source_type)
        if not normalizer:
            raise ValueError(f"不支持的数据源类型: {source_type}")
        
        return normalizer(raw_data)
    
    @staticmethod
    def _normalize_tushare_data(data: Dict) -> StockData:
        """标准化Tushare数据"""
        return StockData(
            symbol=data['ts_code'],
            name=data['name'],
            price=float(data['close']),
            change=float(data.get('change', 0)),
            change_percent=float(data.get('pct_chg', 0)),
            volume=int(data.get('vol', 0)),
            market_cap=data.get('total_mv'),
            timestamp=datetime.strptime(data['trade_date'], '%Y%m%d'),
            market="A股",
            currency="CNY"
        )
    
    @staticmethod
    def normalize_technical_indicators(raw_indicators: Dict, source_type: str) -> TechnicalIndicators:
        """标准化技术指标数据"""
        # 实现技术指标标准化逻辑
        pass
```

### 2. 数据验证

```python
class DataValidator:
    """数据验证器"""
    
    @staticmethod
    def validate_stock_data(data: StockData) -> bool:
        """验证股票数据完整性"""
        validations = [
            data.symbol is not None and len(data.symbol) > 0,
            data.price is not None and data.price > 0,
            data.volume is not None and data.volume >= 0,
            data.timestamp is not None,
            data.market in ["A股", "港股", "美股"],
            data.currency in ["CNY", "HKD", "USD"]
        ]
        
        return all(validations)
    
    @staticmethod
    def validate_technical_indicators(indicators: TechnicalIndicators) -> bool:
        """验证技术指标数据"""
        # RSI应该在0-100之间
        if indicators.rsi is not None and (indicators.rsi < 0 or indicators.rsi > 100):
            return False
        
        # MACD数据完整性检查
        if indicators.macd is not None:
            required_keys = ['macd', 'signal', 'histogram']
            if not all(key in indicators.macd for key in required_keys):
                return False
        
        return True
```

## 缓存系统设计

### 1. 多级缓存架构

```python
from abc import ABC, abstractmethod
import redis
import json
from typing import Optional, Any

class CacheInterface(ABC):
    """缓存接口"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """获取缓存数据"""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """设置缓存数据"""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        """删除缓存数据"""
        pass

class MemoryCache(CacheInterface):
    """内存缓存"""
    
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.max_size = max_size
        self.access_times = {}
    
    def get(self, key: str) -> Optional[Any]:
        if key in self.cache:
            self.access_times[key] = time.time()
            return self.cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        if len(self.cache) >= self.max_size:
            self._evict_lru()
        
        self.cache[key] = {
            'data': value,
            'expires_at': time.time() + ttl
        }
        self.access_times[key] = time.time()
        return True
    
    def _evict_lru(self):
        """LRU淘汰策略"""
        if not self.access_times:
            return
        
        lru_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        del self.cache[lru_key]
        del self.access_times[lru_key]

class RedisCache(CacheInterface):
    """Redis缓存"""
    
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0):
        self.redis_client = redis.Redis(host=host, port=port, db=db, decode_responses=True)
    
    def get(self, key: str) -> Optional[Any]:
        try:
            data = self.redis_client.get(key)
            return json.loads(data) if data else None
        except Exception as e:
            logger.error(f"Redis获取数据失败: {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        try:
            serialized_value = json.dumps(value, default=str)
            return self.redis_client.setex(key, ttl, serialized_value)
        except Exception as e:
            logger.error(f"Redis设置数据失败: {e}")
            return False

class MultiLevelCache:
    """多级缓存管理器"""
    
    def __init__(self):
        self.l1_cache = MemoryCache(max_size=500)  # L1: 内存缓存
        self.l2_cache = None  # L2: Redis缓存（可选）
        
        # 如果Redis可用，启用L2缓存
        if self._redis_available():
            self.l2_cache = RedisCache()
    
    def get(self, key: str) -> Optional[Any]:
        """多级缓存获取"""
        # 先尝试L1缓存
        data = self.l1_cache.get(key)
        if data is not None:
            return data
        
        # 再尝试L2缓存
        if self.l2_cache:
            data = self.l2_cache.get(key)
            if data is not None:
                # 回填L1缓存
                self.l1_cache.set(key, data)
                return data
        
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """多级缓存设置"""
        # 同时设置L1和L2缓存
        l1_success = self.l1_cache.set(key, value, ttl)
        l2_success = True
        
        if self.l2_cache:
            l2_success = self.l2_cache.set(key, value, ttl)
        
        return l1_success and l2_success
```

### 2. 智能缓存策略

```python
class SmartCacheManager:
    """智能缓存管理器"""
    
    def __init__(self):
        self.cache = MultiLevelCache()
        self.cache_policies = {
            'stock_data': {'ttl': 300, 'priority': 'high'},      # 5分钟
            'technical_indicators': {'ttl': 900, 'priority': 'medium'},  # 15分钟
            'news_data': {'ttl': 1800, 'priority': 'medium'},   # 30分钟
            'fundamental_data': {'ttl': 86400, 'priority': 'low'}  # 24小时
        }
    
    def get_cached_data(self, data_type: str, symbol: str, **kwargs) -> Optional[Any]:
        """获取缓存数据"""
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        return self.cache.get(cache_key)
    
    def cache_data(self, data_type: str, symbol: str, data: Any, **kwargs) -> bool:
        """缓存数据"""
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        policy = self.cache_policies.get(data_type, {'ttl': 3600, 'priority': 'medium'})
        
        return self.cache.set(cache_key, data, policy['ttl'])
    
    def _generate_cache_key(self, data_type: str, symbol: str, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [data_type, symbol]
        
        # 添加额外参数到缓存键
        for key, value in sorted(kwargs.items()):
            key_parts.append(f"{key}:{value}")
        
        return ":".join(key_parts)
```

## 数据工具集成

### 1. LangChain工具包装

```python
from langchain.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

class StockDataInput(BaseModel):
    """股票数据工具输入模型"""
    symbol: str = Field(description="股票代码")
    market: str = Field(default="auto", description="市场类型：A股、港股、美股或auto")

class UnifiedStockDataTool(BaseTool):
    """统一股票数据工具"""
    name = "get_unified_stock_data"
    description = "获取股票的实时数据，支持A股、港股、美股"
    args_schema: Type[BaseModel] = StockDataInput
    
    def __init__(self):
        super().__init__()
        self.data_manager = DataSourceManager()
        self.cache_manager = SmartCacheManager()
    
    def _run(self, symbol: str, market: str = "auto") -> str:
        """执行股票数据获取"""
        try:
            # 尝试从缓存获取
            cached_data = self.cache_manager.get_cached_data('stock_data', symbol, market=market)
            if cached_data:
                return self._format_stock_data(cached_data)
            
            # 从数据源获取
            stock_data = self.data_manager.get_stock_data(symbol, market)
            
            # 验证数据
            if not DataValidator.validate_stock_data(stock_data):
                return f"获取到的{symbol}数据不完整或无效"
            
            # 缓存数据
            self.cache_manager.cache_data('stock_data', symbol, stock_data, market=market)
            
            return self._format_stock_data(stock_data)
            
        except Exception as e:
            return f"获取{symbol}股票数据失败: {str(e)}"
    
    def _format_stock_data(self, data: StockData) -> str:
        """格式化股票数据输出"""
        return f"""
股票代码: {data.symbol}
公司名称: {data.name}
当前价格: {data.price:.2f} {data.currency}
涨跌额: {data.change:+.2f}
涨跌幅: {data.change_percent:+.2f}%
成交量: {data.volume:,}
市场: {data.market}
更新时间: {data.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
"""

class TechnicalIndicatorsTool(BaseTool):
    """技术指标工具"""
    name = "get_technical_indicators"
    description = "获取股票的技术指标，包括RSI、MACD、布林带等"
    args_schema: Type[BaseModel] = StockDataInput
    
    def __init__(self):
        super().__init__()
        self.data_manager = DataSourceManager()
        self.cache_manager = SmartCacheManager()
    
    def _run(self, symbol: str, market: str = "auto") -> str:
        """执行技术指标获取"""
        try:
            # 尝试从缓存获取
            cached_indicators = self.cache_manager.get_cached_data(
                'technical_indicators', symbol, market=market
            )
            if cached_indicators:
                return self._format_technical_indicators(cached_indicators)
            
            # 从数据源获取
            indicators = self.data_manager.get_technical_indicators(symbol, market)
            
            # 验证数据
            if not DataValidator.validate_technical_indicators(indicators):
                return f"获取到的{symbol}技术指标数据不完整或无效"
            
            # 缓存数据
            self.cache_manager.cache_data(
                'technical_indicators', symbol, indicators, market=market
            )
            
            return self._format_technical_indicators(indicators)
            
        except Exception as e:
            return f"获取{symbol}技术指标失败: {str(e)}"
    
    def _format_technical_indicators(self, indicators: TechnicalIndicators) -> str:
        """格式化技术指标输出"""
        output = [f"股票代码: {indicators.symbol}"]
        
        if indicators.rsi is not None:
            rsi_signal = "超买" if indicators.rsi > 70 else "超卖" if indicators.rsi < 30 else "正常"
            output.append(f"RSI(14): {indicators.rsi:.2f} ({rsi_signal})")
        
        if indicators.macd:
            macd_trend = "看涨" if indicators.macd['macd'] > indicators.macd['signal'] else "看跌"
            output.append(f"MACD: {indicators.macd['macd']:.4f} ({macd_trend})")
            output.append(f"MACD信号线: {indicators.macd['signal']:.4f}")
            output.append(f"MACD柱状图: {indicators.macd['histogram']:.4f}")
        
        if indicators.bollinger_bands:
            bb = indicators.bollinger_bands
            output.append(f"布林带上轨: {bb.get('upper', 'N/A')}")
            output.append(f"布林带中轨: {bb.get('middle', 'N/A')}")
            output.append(f"布林带下轨: {bb.get('lower', 'N/A')}")
        
        if indicators.moving_averages:
            ma = indicators.moving_averages
            output.append(f"MA5: {ma.get('ma5', 'N/A')}")
            output.append(f"MA10: {ma.get('ma10', 'N/A')}")
            output.append(f"MA20: {ma.get('ma20', 'N/A')}")
        
        output.append(f"更新时间: {indicators.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        
        return "\n".join(output)
```

### 2. 工具集管理

```python
class DataToolkit:
    """数据工具集管理器"""
    
    def __init__(self):
        self.tools = {
            'unified_stock_data': UnifiedStockDataTool(),
            'technical_indicators': TechnicalIndicatorsTool(),
            'news_data': NewsDataTool(),
            'fundamental_data': FundamentalDataTool(),
            'social_sentiment': SocialSentimentTool()
        }
    
    def get_tools_for_market(self, market: str) -> List[BaseTool]:
        """根据市场类型获取适用的工具"""
        if market == "A股":
            return [
                self.tools['unified_stock_data'],
                self.tools['technical_indicators'],
                self.tools['fundamental_data']
            ]
        elif market == "美股":
            return [
                self.tools['unified_stock_data'],
                self.tools['technical_indicators'],
                self.tools['news_data'],
                self.tools['social_sentiment']
            ]
        else:  # 港股或其他
            return [
                self.tools['unified_stock_data'],
                self.tools['technical_indicators']
            ]
    
    def get_all_tools(self) -> List[BaseTool]:
        """获取所有工具"""
        return list(self.tools.values())
```

## 数据质量保证

### 1. 数据质量监控

```python
class DataQualityMonitor:
    """数据质量监控器"""
    
    def __init__(self):
        self.quality_metrics = {
            'completeness': 0.0,  # 完整性
            'accuracy': 0.0,      # 准确性
            'timeliness': 0.0,    # 及时性
            'consistency': 0.0    # 一致性
        }
    
    def check_data_quality(self, data: StockData, source: str) -> Dict[str, float]:
        """检查数据质量"""
        metrics = {}
        
        # 完整性检查
        metrics['completeness'] = self._check_completeness(data)
        
        # 准确性检查（与其他数据源对比）
        metrics['accuracy'] = self._check_accuracy(data, source)
        
        # 及时性检查
        metrics['timeliness'] = self._check_timeliness(data)
        
        # 一致性检查
        metrics['consistency'] = self._check_consistency(data)
        
        return metrics
    
    def _check_completeness(self, data: StockData) -> float:
        """检查数据完整性"""
        required_fields = ['symbol', 'name', 'price', 'volume', 'timestamp']
        complete_fields = sum(1 for field in required_fields if getattr(data, field) is not None)
        return complete_fields / len(required_fields)
    
    def _check_timeliness(self, data: StockData) -> float:
        """检查数据及时性"""
        now = datetime.now()
        data_age = (now - data.timestamp).total_seconds()
        
        # 数据越新，及时性分数越高
        if data_age < 300:  # 5分钟内
            return 1.0
        elif data_age < 3600:  # 1小时内
            return 0.8
        elif data_age < 86400:  # 24小时内
            return 0.6
        else:
            return 0.3
```

### 2. 异常数据处理

```python
class DataAnomalyDetector:
    """数据异常检测器"""
    
    def __init__(self):
        self.price_change_threshold = 0.2  # 20%价格变动阈值
        self.volume_change_threshold = 5.0  # 5倍成交量变动阈值
    
    def detect_anomalies(self, current_data: StockData, historical_data: List[StockData]) -> List[str]:
        """检测数据异常"""
        anomalies = []
        
        if not historical_data:
            return anomalies
        
        # 价格异常检测
        price_anomaly = self._detect_price_anomaly(current_data, historical_data)
        if price_anomaly:
            anomalies.append(price_anomaly)
        
        # 成交量异常检测
        volume_anomaly = self._detect_volume_anomaly(current_data, historical_data)
        if volume_anomaly:
            anomalies.append(volume_anomaly)
        
        return anomalies
    
    def _detect_price_anomaly(self, current: StockData, historical: List[StockData]) -> Optional[str]:
        """检测价格异常"""
        if len(historical) < 5:
            return None
        
        recent_prices = [data.price for data in historical[-5:]]
        avg_price = sum(recent_prices) / len(recent_prices)
        
        price_change = abs(current.price - avg_price) / avg_price
        
        if price_change > self.price_change_threshold:
            return f"价格异常：当前价格{current.price}与近期均价{avg_price:.2f}相比变动{price_change:.1%}"
        
        return None
```

## 性能优化策略

### 1. 并发数据获取

```python
import asyncio
import aiohttp
from concurrent.futures import ThreadPoolExecutor

class AsyncDataFetcher:
    """异步数据获取器"""
    
    def __init__(self, max_workers: int = 10):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    async def fetch_multiple_stocks(self, symbols: List[str]) -> Dict[str, StockData]:
        """并发获取多只股票数据"""
        loop = asyncio.get_event_loop()
        
        # 创建并发任务
        tasks = []
        for symbol in symbols:
            task = loop.run_in_executor(
                self.executor,
                self._fetch_single_stock,
                symbol
            )
            tasks.append(task)
        
        # 等待所有任务完成
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理结果
        stock_data = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, Exception):
                logger.error(f"获取{symbol}数据失败: {result}")
            else:
                stock_data[symbol] = result
        
        return stock_data
    
    def _fetch_single_stock(self, symbol: str) -> StockData:
        """获取单只股票数据"""
        data_manager = DataSourceManager()
        return data_manager.get_stock_data(symbol)
```

### 2. 数据预加载

```python
class DataPreloader:
    """数据预加载器"""
    
    def __init__(self):
        self.cache_manager = SmartCacheManager()
        self.data_manager = DataSourceManager()
        self.popular_stocks = self._load_popular_stocks()
    
    def preload_popular_stocks(self):
        """预加载热门股票数据"""
        logger.info("开始预加载热门股票数据")
        
        for symbol in self.popular_stocks:
            try:
                # 预加载基础数据
                stock_data = self.data_manager.get_stock_data(symbol)
                self.cache_manager.cache_data('stock_data', symbol, stock_data)
                
                # 预加载技术指标
                indicators = self.data_manager.get_technical_indicators(symbol)
                self.cache_manager.cache_data('technical_indicators', symbol, indicators)
                
                logger.debug(f"预加载{symbol}数据完成")
                
            except Exception as e:
                logger.error(f"预加载{symbol}数据失败: {e}")
        
        logger.info("热门股票数据预加载完成")
    
    def _load_popular_stocks(self) -> List[str]:
        """加载热门股票列表"""
        # 可以从配置文件、数据库或API获取
        return [
            '000001.SZ', '000002.SZ', '600000.SS', '600036.SS',  # A股
            '0700.HK', '0941.HK', '1810.HK',  # 港股
            'AAPL', 'GOOGL', 'MSFT', 'TSLA'   # 美股
        ]
```

通过这个详细的数据流系统架构文档，开发者可以深入理解TradingAgents-CN的数据处理机制，并基于此进行数据源扩展和性能优化。

## 相关文档

- [项目架构总览](./PROJECT_ARCHITECTURE.md)
- [智能体系统详细设计](./AGENTS_SYSTEM.md)
- [用户界面设计](./USER_INTERFACE.md)
- [开发者指南](../development/DEVELOPER_GUIDE.md)