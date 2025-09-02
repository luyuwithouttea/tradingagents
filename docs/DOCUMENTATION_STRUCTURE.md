# 文档结构说明

本文档详细说明了 TradingAgents-CN 项目文档的组织结构和各文档之间的关系，帮助用户快速找到所需信息。

## 📁 文档目录结构

```
docs/
├── README.md                                    # 文档中心首页
├── DOCUMENTATION_STRUCTURE.md                   # 文档结构说明（本文件）
│
├── architecture/                                # 🏗️ 架构设计文档
│   ├── PROJECT_ARCHITECTURE.md                 # 项目架构总览 ⭐
│   ├── AGENTS_SYSTEM.md                        # 智能体系统设计 ⭐
│   ├── DATA_FLOW_SYSTEM.md                     # 数据流系统设计 ⭐
│   ├── USER_INTERFACE.md                       # 用户界面设计 ⭐
│   ├── system-architecture.md                  # 系统架构（原有）
│   ├── containerization-architecture.md        # 容器化架构
│   ├── database-architecture.md                # 数据库架构
│   ├── agent-architecture.md                   # 智能体架构
│   ├── data-flow-architecture.md               # 数据流架构
│   ├── graph-structure.md                      # 图结构设计
│   └── configuration-optimization.md           # 配置优化指南
│
├── development/                                 # 🔧 开发文档
│   ├── DEVELOPER_GUIDE.md                      # 开发者指南 ⭐
│   ├── API_REFERENCE.md                        # API参考文档 ⭐
│   ├── DEPLOYMENT_GUIDE.md                     # 部署指南 ⭐
│   ├── dev-setup.md                            # 开发环境搭建（原有）
│   ├── code-structure.md                       # 代码结构
│   ├── extending.md                            # 扩展开发
│   └── testing.md                              # 测试指南
│
├── overview/                                    # 📋 概览文档
│   ├── project-overview.md                     # 项目概述
│   ├── quick-start.md                          # 快速开始
│   └── installation.md                         # 安装指南
│
├── agents/                                      # 🤖 智能体文档
│   ├── analysts.md                             # 分析师团队
│   ├── researchers.md                          # 研究员团队
│   ├── trader.md                               # 交易员
│   ├── risk-management.md                      # 风险管理
│   └── managers.md                             # 管理层
│
├── data/                                        # 📊 数据处理
│   ├── data-sources.md                         # 数据源集成
│   ├── china_stock-api-integration.md          # Tushare数据接口集成
│   ├── data-processing.md                      # 数据处理流程
│   └── caching.md                              # 缓存机制
│
├── features/                                    # 🎯 核心功能
│   ├── report-export.md                        # 报告导出功能
│   └── docker-deployment.md                    # Docker容器化部署
│
├── configuration/                               # ⚙️ 配置与部署
│   ├── config-guide.md                         # 配置说明
│   ├── llm-config.md                           # LLM配置
│   ├── docker-config.md                        # Docker配置
│   ├── deepseek-config.md                      # DeepSeek配置
│   ├── dashscope-config.md                     # 阿里百炼配置
│   ├── google-ai-setup.md                      # Google AI配置
│   ├── token-tracking-guide.md                 # Token追踪指南
│   └── data-directory-configuration.md         # 数据目录配置
│
├── releases/                                    # 📋 版本发布
│   ├── CHANGELOG.md                            # 更新日志
│   ├── v0.1.7-release-notes.md                # v0.1.7发布说明
│   ├── version-comparison.md                   # 版本对比
│   └── upgrade-guide.md                        # 升级指南
│
├── api/                                         # 📚 API参考
│   ├── core-api.md                             # 核心API
│   ├── agents-api.md                           # 智能体API
│   └── data-api.md                             # 数据API
│
├── usage/                                       # 🌐 使用指南
│   ├── web-interface-guide.md                  # Web界面指南
│   └── investment_analysis_guide.md            # 投资分析指南
│
├── guides/                                      # 📖 专项指南
│   ├── a-share-analysis-guide.md               # A股分析指南
│   ├── config-management-guide.md              # 配置管理指南
│   ├── docker-deployment-guide.md              # Docker部署指南
│   ├── report-export-guide.md                  # 报告导出指南
│   └── deepseek-usage-guide.md                 # DeepSeek使用指南
│
├── examples/                                    # 💡 示例和教程
│   ├── basic-examples.md                       # 基础示例
│   ├── advanced-examples.md                    # 高级示例
│   └── custom-agents.md                        # 自定义智能体
│
└── faq/                                         # ❓ 常见问题
    ├── faq.md                                   # 常见问题解答
    └── troubleshooting.md                      # 故障排除
```

## 📊 文档分类说明

### ⭐ 核心文档（新增）

这些是我们新创建的核心架构和开发文档，提供了项目的完整技术视图：

#### 架构设计文档
- **PROJECT_ARCHITECTURE.md** - 项目整体架构总览，技术栈和系统设计
- **AGENTS_SYSTEM.md** - 多智能体系统的详细设计和协作机制
- **DATA_FLOW_SYSTEM.md** - 数据流处理、缓存和优化策略
- **USER_INTERFACE.md** - Web界面和CLI工具的设计实现

#### 开发文档
- **DEVELOPER_GUIDE.md** - 完整的开发者指南，包含环境搭建、开发流程、测试等
- **API_REFERENCE.md** - 详细的API接口文档和使用示例
- **DEPLOYMENT_GUIDE.md** - 全面的部署指南，从本地到生产环境

### 🔄 文档关系图

```mermaid
graph TD
    A[README.md 文档中心] --> B[architecture/ 架构文档]
    A --> C[development/ 开发文档]
    A --> D[其他专项文档]
    
    B --> B1[PROJECT_ARCHITECTURE.md]
    B --> B2[AGENTS_SYSTEM.md]
    B --> B3[DATA_FLOW_SYSTEM.md]
    B --> B4[USER_INTERFACE.md]
    B --> B5[原有架构文档...]
    
    C --> C1[DEVELOPER_GUIDE.md]
    C --> C2[API_REFERENCE.md]
    C --> C3[DEPLOYMENT_GUIDE.md]
    C --> C4[原有开发文档...]
    
    D --> D1[configuration/ 配置文档]
    D --> D2[guides/ 专项指南]
    D --> D3[examples/ 示例教程]
    D --> D4[faq/ 常见问题]
    
    B1 --> B2
    B1 --> B3
    B1 --> B4
    B2 --> C2
    B3 --> C2
    C1 --> C2
    C1 --> C3
    
    style A fill:#e1f5fe
    style B1 fill:#f3e5f5
    style B2 fill:#f3e5f5
    style B3 fill:#f3e5f5
    style B4 fill:#f3e5f5
    style C1 fill:#e8f5e8
    style C2 fill:#e8f5e8
    style C3 fill:#e8f5e8
```

## 🎯 文档使用建议

### 👥 不同角色的阅读路径

#### 🔧 开发者
**推荐阅读顺序**：
1. [项目架构总览](./architecture/PROJECT_ARCHITECTURE.md) - 了解整体架构
2. [开发者指南](./development/DEVELOPER_GUIDE.md) - 搭建开发环境
3. [智能体系统设计](./architecture/AGENTS_SYSTEM.md) - 理解核心业务逻辑
4. [API参考文档](./development/API_REFERENCE.md) - 查阅具体接口
5. [数据流系统设计](./architecture/DATA_FLOW_SYSTEM.md) - 了解数据处理

#### 🚀 运维工程师
**推荐阅读顺序**：
1. [项目架构总览](./architecture/PROJECT_ARCHITECTURE.md) - 了解系统组成
2. [部署指南](./development/DEPLOYMENT_GUIDE.md) - 学习部署方案
3. [Docker部署指南](./guides/docker-deployment-guide.md) - 容器化部署
4. [配置说明](./configuration/config-guide.md) - 环境配置
5. [故障排除](./faq/troubleshooting.md) - 问题诊断

#### 🎨 产品经理/架构师
**推荐阅读顺序**：
1. [项目概述](./overview/project-overview.md) - 了解项目背景
2. [项目架构总览](./architecture/PROJECT_ARCHITECTURE.md) - 技术架构概览
3. [智能体系统设计](./architecture/AGENTS_SYSTEM.md) - 业务逻辑设计
4. [用户界面设计](./architecture/USER_INTERFACE.md) - 用户体验设计
5. [投资分析指南](./usage/investment_analysis_guide.md) - 业务流程

#### 📊 数据工程师
**推荐阅读顺序**：
1. [数据流系统设计](./architecture/DATA_FLOW_SYSTEM.md) - 数据架构设计
2. [数据源集成](./data/data-sources.md) - 数据源配置
3. [Tushare数据接口集成](./data/china_stock-api-integration.md) - A股数据
4. [API参考文档](./development/API_REFERENCE.md) - 数据API接口
5. [缓存机制](./data/caching.md) - 性能优化

### 📚 文档更新策略

#### 核心文档维护
- **架构文档**：随系统重大变更更新
- **开发文档**：随开发流程和工具变更更新
- **API文档**：随接口变更实时更新
- **部署文档**：随部署方式和环境变更更新

#### 版本同步
- 所有文档与代码版本保持同步
- 重大更新在文档中标注版本号
- 过时文档及时归档或删除

## 🔍 文档查找技巧

### 按需求类型查找

| 需求类型 | 推荐文档 | 说明 |
|---------|---------|------|
| 快速上手 | [快速开始](./overview/quick-start.md) | 最快速的入门方式 |
| 环境搭建 | [开发者指南](./development/DEVELOPER_GUIDE.md) | 完整的环境配置 |
| 架构理解 | [项目架构总览](./architecture/PROJECT_ARCHITECTURE.md) | 系统整体设计 |
| 功能开发 | [API参考文档](./development/API_REFERENCE.md) | 接口和开发规范 |
| 部署上线 | [部署指南](./development/DEPLOYMENT_GUIDE.md) | 生产环境部署 |
| 问题排查 | [故障排除](./faq/troubleshooting.md) | 常见问题解决 |
| 功能扩展 | [扩展开发](./development/extending.md) | 自定义开发指南 |

### 按技术栈查找

| 技术栈 | 相关文档 | 说明 |
|-------|---------|------|
| LangGraph | [智能体系统设计](./architecture/AGENTS_SYSTEM.md) | 工作流编排 |
| Streamlit | [用户界面设计](./architecture/USER_INTERFACE.md) | Web界面开发 |
| Docker | [部署指南](./development/DEPLOYMENT_GUIDE.md) | 容器化部署 |
| MongoDB/Redis | [数据流系统设计](./architecture/DATA_FLOW_SYSTEM.md) | 数据存储 |
| LLM集成 | [LLM配置](./configuration/llm-config.md) | 模型配置 |
| 数据源 | [数据源集成](./data/data-sources.md) | 外部API集成 |

## 📝 文档贡献指南

### 新增文档
1. 确定文档类型和目录位置
2. 遵循现有文档的格式和风格
3. 添加适当的交叉引用
4. 更新相关索引文件

### 更新现有文档
1. 保持文档结构的一致性
2. 标注更新版本和日期
3. 确保链接的有效性
4. 同步更新相关文档

### 文档质量标准
- **准确性**：内容与代码实现保持一致
- **完整性**：覆盖功能的完整使用流程
- **清晰性**：结构清晰，表达简洁明了
- **实用性**：提供可操作的步骤和示例

---

**通过合理的文档结构和清晰的导航，我们希望每个用户都能快速找到所需信息，高效地使用 TradingAgents-CN 项目！** 🎉