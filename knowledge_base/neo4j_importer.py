#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TradingAgents-CN Neo4j 数据导入器
将知识库数据导入到Neo4j图数据库
"""

import json
import os
from pathlib import Path
from py2neo import Graph, Node, Relationship
from py2neo.bulk import create_nodes, create_relationships
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Neo4jImporter:
    """Neo4j数据导入器"""
    
    def __init__(self, uri="bolt://localhost:7687", user="neo4j", password="password123"):
        """初始化Neo4j连接"""
        try:
            self.graph = Graph(uri, auth=(user, password))
            logger.info(f"成功连接到Neo4j: {uri}")
        except Exception as e:
            logger.error(f"连接Neo4j失败: {e}")
            self.graph = None
            
        self.output_dir = Path("output")
        
    def clear_database(self):
        """清空数据库"""
        if not self.graph:
            return False
            
        try:
            self.graph.run("MATCH (n) DETACH DELETE n")
            logger.info("数据库已清空")
            return True
        except Exception as e:
            logger.error(f"清空数据库失败: {e}")
            return False
    
    def load_data(self):
        """加载知识库数据"""
        try:
            # 加载文档
            if (self.output_dir / "documents.json").exists():
                with open(self.output_dir / "documents.json", 'r', encoding='utf-8') as f:
                    self.documents = json.load(f)
            else:
                self.documents = {}
                
            # 加载实体
            if (self.output_dir / "entities.json").exists():
                with open(self.output_dir / "entities.json", 'r', encoding='utf-8') as f:
                    self.entities = json.load(f)
            else:
                self.entities = {}
                
            # 加载关系
            if (self.output_dir / "relationships.json").exists():
                with open(self.output_dir / "relationships.json", 'r', encoding='utf-8') as f:
                    self.relationships = json.load(f)
            else:
                self.relationships = []
                
            logger.info(f"加载数据完成: {len(self.documents)}个文档, {sum(len(v) for v in self.entities.values())}个实体, {len(self.relationships)}个关系")
            return True
            
        except Exception as e:
            logger.error(f"加载数据失败: {e}")
            return False
    
    def create_document_nodes(self):
        """创建文档节点"""
        if not self.graph or not self.documents:
            return
            
        logger.info("创建文档节点...")
        
        for doc_path, doc_info in self.documents.items():
            try:
                node = Node(
                    "Document",
                    name=doc_path,
                    path=doc_info.get('path', ''),
                    size=doc_info.get('size', 0),
                    modified=doc_info.get('modified', ''),
                    content_preview=doc_info.get('content', '')[:500]  # 只保存前500字符作为预览
                )
                self.graph.create(node)
                
            except Exception as e:
                logger.error(f"创建文档节点失败 {doc_path}: {e}")
                
        logger.info(f"文档节点创建完成: {len(self.documents)}个")
    
    def create_entity_nodes(self):
        """创建实体节点"""
        if not self.graph or not self.entities:
            return
            
        logger.info("创建实体节点...")
        
        total_entities = 0
        for entity_type, entities in self.entities.items():
            for entity in entities:
                try:
                    node = Node(
                        "Entity",
                        entity_type.capitalize(),
                        name=entity,
                        type=entity_type,
                        created_at=datetime.now().isoformat()
                    )
                    self.graph.create(node)
                    total_entities += 1
                    
                except Exception as e:
                    logger.error(f"创建实体节点失败 {entity}: {e}")
                    
        logger.info(f"实体节点创建完成: {total_entities}个")
    
    def create_relationships(self):
        """创建关系"""
        if not self.graph or not self.relationships:
            return
            
        logger.info("创建关系...")
        
        # 批量处理关系，避免过多的数据库操作
        batch_size = 1000
        total_created = 0
        
        for i in range(0, len(self.relationships), batch_size):
            batch = self.relationships[i:i+batch_size]
            
            for rel_data in batch:
                try:
                    source_name = rel_data.get('source', '')
                    target_name = rel_data.get('target', '')
                    rel_type = rel_data.get('relationship', 'RELATED_TO')
                    document = rel_data.get('document', '')
                    
                    # 查找源节点和目标节点
                    source_node = self.graph.nodes.match("Entity", name=source_name).first()
                    target_node = self.graph.nodes.match("Entity", name=target_name).first()
                    
                    if source_node and target_node:
                        # 创建关系
                        relationship = Relationship(
                            source_node, 
                            rel_type.upper().replace(' ', '_'),
                            target_node,
                            document=document,
                            created_at=datetime.now().isoformat()
                        )
                        self.graph.create(relationship)
                        total_created += 1
                        
                except Exception as e:
                    logger.error(f"创建关系失败: {e}")
                    
            logger.info(f"已处理 {min(i+batch_size, len(self.relationships))}/{len(self.relationships)} 个关系")
                    
        logger.info(f"关系创建完成: {total_created}个")
    
    def create_document_entity_relationships(self):
        """创建文档与实体的关系"""
        if not self.graph:
            return
            
        logger.info("创建文档-实体关系...")
        
        total_created = 0
        
        for doc_path, doc_info in self.documents.items():
            content = doc_info.get('content', '').lower()
            doc_node = self.graph.nodes.match("Document", name=doc_path).first()
            
            if not doc_node:
                continue
                
            # 查找文档中提到的实体
            for entity_type, entities in self.entities.items():
                for entity in entities:
                    if entity.lower() in content:
                        try:
                            entity_node = self.graph.nodes.match("Entity", name=entity).first()
                            if entity_node:
                                relationship = Relationship(
                                    doc_node,
                                    "MENTIONS",
                                    entity_node,
                                    entity_type=entity_type
                                )
                                self.graph.create(relationship)
                                total_created += 1
                                
                        except Exception as e:
                            logger.error(f"创建文档-实体关系失败: {e}")
                            
        logger.info(f"文档-实体关系创建完成: {total_created}个")
    
    def create_indexes(self):
        """创建索引以提高查询性能"""
        if not self.graph:
            return
            
        logger.info("创建索引...")
        
        try:
            # 为实体名称创建索引
            self.graph.run("CREATE INDEX entity_name_index IF NOT EXISTS FOR (e:Entity) ON (e.name)")
            
            # 为文档名称创建索引
            self.graph.run("CREATE INDEX document_name_index IF NOT EXISTS FOR (d:Document) ON (d.name)")
            
            # 为实体类型创建索引
            self.graph.run("CREATE INDEX entity_type_index IF NOT EXISTS FOR (e:Entity) ON (e.type)")
            
            logger.info("索引创建完成")
            
        except Exception as e:
            logger.error(f"创建索引失败: {e}")
    
    def get_statistics(self):
        """获取数据库统计信息"""
        if not self.graph:
            return {}
            
        try:
            stats = {}
            
            # 节点统计
            result = self.graph.run("MATCH (n) RETURN labels(n) as labels, count(n) as count")
            node_stats = {}
            for record in result:
                labels = record['labels']
                count = record['count']
                for label in labels:
                    node_stats[label] = node_stats.get(label, 0) + count
            stats['nodes'] = node_stats
            
            # 关系统计
            result = self.graph.run("MATCH ()-[r]->() RETURN type(r) as type, count(r) as count")
            rel_stats = {}
            for record in result:
                rel_stats[record['type']] = record['count']
            stats['relationships'] = rel_stats
            
            return stats
            
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            return {}
    
    def import_all(self, clear_existing=True):
        """导入所有数据"""
        if not self.graph:
            logger.error("Neo4j连接失败，无法导入数据")
            return False
            
        logger.info("开始导入数据到Neo4j...")
        
        # 加载数据
        if not self.load_data():
            return False
            
        # 清空现有数据
        if clear_existing:
            self.clear_database()
            
        # 创建节点和关系
        self.create_document_nodes()
        self.create_entity_nodes()
        self.create_relationships()
        self.create_document_entity_relationships()
        
        # 创建索引
        self.create_indexes()
        
        # 显示统计信息
        stats = self.get_statistics()
        logger.info(f"导入完成! 统计信息: {stats}")
        
        return True

def main():
    """主函数"""
    print("TradingAgents-CN Neo4j 数据导入器")
    print("=" * 50)
    
    # 检查是否有Neo4j服务
    print("注意: 此脚本需要Neo4j数据库服务运行在 bolt://localhost:7687")
    print("如果没有Neo4j服务，请先启动Neo4j或使用Docker运行:")
    print("docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password123 neo4j:latest")
    print()
    
    # 创建导入器
    importer = Neo4jImporter()
    
    if importer.graph:
        # 导入数据
        success = importer.import_all()
        
        if success:
            print("\n✅ 数据导入成功!")
            print("\n🌐 Neo4j Browser访问地址: http://localhost:7474")
            print("   用户名: neo4j")
            print("   密码: password123")
            print("\n📊 常用查询语句:")
            print("   查看所有节点: MATCH (n) RETURN n LIMIT 25")
            print("   查看实体关系: MATCH (e1:Entity)-[r]->(e2:Entity) RETURN e1, r, e2 LIMIT 25")
            print("   查看文档提及的实体: MATCH (d:Document)-[:MENTIONS]->(e:Entity) RETURN d.name, e.name, e.type")
            print("   按类型查看实体: MATCH (e:Entity {type: 'class'}) RETURN e.name")
        else:
            print("❌ 数据导入失败")
    else:
        print("❌ 无法连接到Neo4j数据库")
        print("\n💡 解决方案:")
        print("1. 确保Neo4j服务正在运行")
        print("2. 检查连接参数 (URI, 用户名, 密码)")
        print("3. 使用Docker快速启动Neo4j:")
        print("   docker run -d --name neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password123 neo4j:latest")

if __name__ == "__main__":
    main()