# TradingAgents-CN 知识库系统

这是一个基于文档的知识库系统，用于管理和查询 TradingAgents-CN 项目的技术文档。

## 🚀 功能特性

- **文档处理**: 自动加载和处理项目文档
- **实体提取**: 从文档中提取类、函数、模块等实体
- **关系分析**: 分析实体间的依赖和调用关系
- **Web界面**: 提供直观的知识库浏览和搜索界面
- **Neo4j支持**: 可选的图数据库导入功能

## 📁 文件结构

```
knowledge_base/
├── input/                    # 输入文档目录
├── output/                   # 知识库输出目录
│   ├── documents.json        # 文档索引
│   ├── entities.json         # 实体数据
│   ├── relationships.json    # 关系数据
│   ├── graph.json           # 图结构数据
│   └── stats.json           # 统计信息
├── create_knowledge_base.py  # 知识库生成器
├── knowledge_viewer.py       # Web查看器
├── neo4j_importer.py        # Neo4j导入器
└── README.md                # 说明文档
```

## 🛠️ 使用方法

### 1. 生成知识库

```bash
# 进入知识库目录
cd knowledge_base

# 运行知识库生成器
python create_knowledge_base.py
```

### 2. 启动Web界面

```bash
# 安装依赖（如果还没安装）
pip install streamlit plotly

# 启动Web界面
streamlit run knowledge_viewer.py --server.port 8502
```

然后在浏览器中访问 `http://localhost:8502`

### 3. 导入到Neo4j（可选）

如果你有Neo4j数据库，可以将知识库导入到图数据库中：

```bash
# 启动Neo4j（使用Docker）
docker run -d --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest

# 安装依赖
pip install py2neo

# 导入数据
python neo4j_importer.py
```

## 📊 Web界面功能

### 概览页面
- 知识库统计信息
- 实体类型分布图表
- 文档大小分布

### 文档浏览
- 文档列表和详细信息
- 文档内容预览
- 文档大小和修改时间

### 实体查看
- 按类型浏览实体
- 实体搜索和过滤
- 实体详细信息

### 关系图谱
- 交互式关系图
- 实体间连接可视化
- 图谱缩放和拖拽

### 智能搜索
- 全文搜索功能
- 实体和关系搜索
- 搜索结果高亮

## 🔧 配置说明

### 支持的文件类型
- Python文件 (`.py`)
- Markdown文件 (`.md`)
- 文本文件 (`.txt`)
- JSON文件 (`.json`)
- YAML文件 (`.yaml`, `.yml`)

### 实体提取规则
- **类**: `class ClassName`
- **函数**: `def function_name`
- **模块**: `import module_name`, `from module import`
- **变量**: 大写常量和配置变量
- **API**: HTTP方法和路径

## 📈 统计信息

当前知识库包含：
- 88个文档
- 3,181个实体
- 409,788个关系

## 🚨 注意事项

1. **内存使用**: 大型项目可能需要较多内存来处理关系数据
2. **处理时间**: 初次生成知识库可能需要几分钟时间
3. **文件编码**: 确保文档使用UTF-8编码
4. **Neo4j连接**: Neo4j导入功能需要数据库服务运行

## 🔍 常用查询示例

### Streamlit界面查询
- 搜索特定类: 在实体页面选择"class"类型
- 查找函数: 搜索框输入函数名
- 浏览关系: 在关系图谱页面查看连接

### Neo4j查询语句
```cypher
# 查看所有节点
MATCH (n) RETURN n LIMIT 25

# 查看实体关系
MATCH (e1:Entity)-[r]->(e2:Entity) RETURN e1, r, e2 LIMIT 25

# 查看文档提及的实体
MATCH (d:Document)-[:MENTIONS]->(e:Entity) RETURN d.name, e.name, e.type

# 按类型查看实体
MATCH (e:Entity {type: 'class'}) RETURN e.name
```

## 🤝 贡献

欢迎提交问题和改进建议！

## 📄 许可证

本项目遵循与 TradingAgents-CN 主项目相同的许可证。