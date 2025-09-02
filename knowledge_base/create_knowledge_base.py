#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TradingAgents-CN 知识库生成器
基于项目文档创建知识图谱和搜索索引
"""

import os
import json
import re
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict
import networkx as nx
from datetime import datetime

class DocumentProcessor:
    """文档处理器"""
    
    def __init__(self, input_dir: str):
        self.input_dir = Path(input_dir)
        self.documents = {}
        self.entities = defaultdict(set)
        self.relationships = []
        self.graph = nx.Graph()
        
    def load_documents(self):
        """加载所有文档"""
        for file_path in self.input_dir.rglob("*.md"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.documents[str(file_path.relative_to(self.input_dir))] = {
                        'content': content,
                        'path': str(file_path),
                        'size': len(content),
                        'modified': datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                    }
                    print(f"已加载文档: {file_path.name}")
            except Exception as e:
                print(f"加载文档失败 {file_path}: {e}")
                
    def extract_entities(self):
        """提取实体"""
        # 定义实体模式
        patterns = {
            'class': r'class\s+([A-Z][a-zA-Z0-9_]+)',
            'function': r'def\s+([a-zA-Z_][a-zA-Z0-9_]*)',
            'file': r'`([a-zA-Z0-9_./]+\.(py|md|yaml|yml|json))`',
            'module': r'from\s+([a-zA-Z0-9_.]+)\s+import|import\s+([a-zA-Z0-9_.]+)',
            'concept': r'##\s+([^\n]+)',
            'tool': r'(GraphRAG|Neo4j|LangChain|Streamlit|Docker|Redis)',
            'agent': r'(分析师|研究员|交易员|管理者|辩论者)'
        }
        
        for doc_path, doc_info in self.documents.items():
            content = doc_info['content']
            
            for entity_type, pattern in patterns.items():
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        for m in match:
                            if m:
                                self.entities[entity_type].add(m)
                                self.graph.add_node(m, type=entity_type, source=doc_path)
                    else:
                        self.entities[entity_type].add(match)
                        self.graph.add_node(match, type=entity_type, source=doc_path)
                        
    def extract_relationships(self):
        """提取关系"""
        # 简单的关系提取：基于共现
        for doc_path, doc_info in self.documents.items():
            content = doc_info['content'].lower()
            
            # 获取该文档中的所有实体
            doc_entities = []
            for entity_type, entities in self.entities.items():
                for entity in entities:
                    if entity.lower() in content:
                        doc_entities.append(entity)
            
            # 创建共现关系
            for i, entity1 in enumerate(doc_entities):
                for entity2 in doc_entities[i+1:]:
                    if entity1 != entity2:
                        self.graph.add_edge(entity1, entity2, 
                                           relationship='co_occurs_in',
                                           source=doc_path)
                        self.relationships.append({
                            'source': entity1,
                            'target': entity2,
                            'relationship': 'co_occurs_in',
                            'document': doc_path
                        })
                        
    def generate_knowledge_base(self):
        """生成知识库"""
        print("开始生成知识库...")
        
        # 加载文档
        self.load_documents()
        print(f"共加载 {len(self.documents)} 个文档")
        
        # 提取实体
        self.extract_entities()
        total_entities = sum(len(entities) for entities in self.entities.values())
        print(f"提取到 {total_entities} 个实体")
        
        # 提取关系
        self.extract_relationships()
        print(f"提取到 {len(self.relationships)} 个关系")
        
        # 保存结果
        self.save_results()
        
    def save_results(self):
        """保存结果"""
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        # 保存文档索引
        with open(output_dir / "documents.json", 'w', encoding='utf-8') as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)
            
        # 保存实体
        entities_dict = {k: list(v) for k, v in self.entities.items()}
        with open(output_dir / "entities.json", 'w', encoding='utf-8') as f:
            json.dump(entities_dict, f, ensure_ascii=False, indent=2)
            
        # 保存关系
        with open(output_dir / "relationships.json", 'w', encoding='utf-8') as f:
            json.dump(self.relationships, f, ensure_ascii=False, indent=2)
            
        # 保存图结构
        nx.write_gexf(self.graph, output_dir / "knowledge_graph.gexf")
        
        # 生成统计信息
        stats = {
            'documents_count': len(self.documents),
            'entities_count': {k: len(v) for k, v in self.entities.items()},
            'relationships_count': len(self.relationships),
            'nodes_count': self.graph.number_of_nodes(),
            'edges_count': self.graph.number_of_edges(),
            'generated_at': datetime.now().isoformat()
        }
        
        with open(output_dir / "stats.json", 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
            
        print(f"知识库已保存到 {output_dir}")
        print(f"统计信息: {stats}")

def main():
    """主函数"""
    processor = DocumentProcessor("input")
    processor.generate_knowledge_base()
    print("知识库生成完成！")

if __name__ == "__main__":
    main()