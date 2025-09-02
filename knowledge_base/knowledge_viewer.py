#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TradingAgents-CN 知识库查看器
提供Web界面查看和搜索知识库内容
"""

import streamlit as st
import json
import pandas as pd
from pathlib import Path
import networkx as nx
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import re

# 页面配置
st.set_page_config(
    page_title="TradingAgents-CN 知识库",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
    border-bottom: 3px solid #1f77b4;
    padding-bottom: 1rem;
}
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    margin: 0.5rem 0;
}
.search-box {
    background: #f0f2f6;
    padding: 1rem;
    border-radius: 10px;
    margin: 1rem 0;
}
.entity-tag {
    background: #e1f5fe;
    color: #01579b;
    padding: 0.2rem 0.5rem;
    border-radius: 15px;
    margin: 0.2rem;
    display: inline-block;
    font-size: 0.8rem;
}
</style>
""", unsafe_allow_html=True)

class KnowledgeViewer:
    """知识库查看器"""
    
    def __init__(self):
        self.output_dir = Path("output")
        self.load_data()
        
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
                
            # 加载统计信息
            if (self.output_dir / "stats.json").exists():
                with open(self.output_dir / "stats.json", 'r', encoding='utf-8') as f:
                    self.stats = json.load(f)
            else:
                self.stats = {}
                
        except Exception as e:
            st.error(f"加载数据失败: {e}")
            self.documents = {}
            self.entities = {}
            self.relationships = []
            self.stats = {}
    
    def render_header(self):
        """渲染页面头部"""
        st.markdown('<h1 class="main-header">📚 TradingAgents-CN 知识库</h1>', unsafe_allow_html=True)
        
        # 显示统计信息
        if self.stats:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("📄 文档数量", self.stats.get('documents_count', 0))
            with col2:
                total_entities = sum(self.stats.get('entities_count', {}).values())
                st.metric("🏷️ 实体数量", total_entities)
            with col3:
                st.metric("🔗 关系数量", self.stats.get('relationships_count', 0))
            with col4:
                st.metric("📊 图节点", self.stats.get('nodes_count', 0))
    
    def render_sidebar(self):
        """渲染侧边栏"""
        st.sidebar.title("🔍 导航")
        
        # 页面选择
        page = st.sidebar.selectbox(
            "选择页面",
            ["📊 概览", "📄 文档浏览", "🏷️ 实体查看", "🔗 关系图谱", "🔍 智能搜索"]
        )
        
        # 实体类型过滤
        if self.entities:
            st.sidebar.subheader("🏷️ 实体类型")
            entity_types = list(self.entities.keys())
            selected_types = st.sidebar.multiselect(
                "选择实体类型",
                entity_types,
                default=entity_types[:3] if len(entity_types) > 3 else entity_types
            )
        else:
            selected_types = []
            
        return page, selected_types
    
    def render_overview(self):
        """渲染概览页面"""
        st.header("📊 知识库概览")
        
        if not self.stats:
            st.warning("暂无统计数据")
            return
            
        # 实体分布图
        if 'entities_count' in self.stats:
            st.subheader("🏷️ 实体类型分布")
            
            entities_data = self.stats['entities_count']
            if entities_data:
                df = pd.DataFrame(list(entities_data.items()), columns=['类型', '数量'])
                
                fig = px.pie(df, values='数量', names='类型', 
                           title="实体类型分布",
                           color_discrete_sequence=px.colors.qualitative.Set3)
                st.plotly_chart(fig, use_container_width=True)
        
        # 文档信息
        if self.documents:
            st.subheader("📄 文档信息")
            
            doc_data = []
            for path, info in self.documents.items():
                doc_data.append({
                    '文档': path,
                    '大小(字符)': info.get('size', 0),
                    '修改时间': info.get('modified', 'Unknown')
                })
            
            df = pd.DataFrame(doc_data)
            st.dataframe(df, use_container_width=True)
    
    def render_documents(self):
        """渲染文档浏览页面"""
        st.header("📄 文档浏览")
        
        if not self.documents:
            st.warning("暂无文档数据")
            return
            
        # 文档选择
        doc_names = list(self.documents.keys())
        selected_doc = st.selectbox("选择文档", doc_names)
        
        if selected_doc:
            doc_info = self.documents[selected_doc]
            
            # 文档信息
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("文档大小", f"{doc_info.get('size', 0)} 字符")
            with col2:
                st.metric("修改时间", doc_info.get('modified', 'Unknown')[:10])
            with col3:
                st.metric("路径", doc_info.get('path', 'Unknown').split('/')[-1])
            
            # 文档内容
            st.subheader("📝 文档内容")
            content = doc_info.get('content', '')
            
            # 搜索功能
            search_term = st.text_input("🔍 在文档中搜索")
            if search_term:
                # 高亮搜索结果
                highlighted_content = content.replace(
                    search_term, 
                    f"**{search_term}**"
                )
                st.markdown(highlighted_content)
            else:
                st.markdown(content)
    
    def render_entities(self, selected_types):
        """渲染实体查看页面"""
        st.header("🏷️ 实体查看")
        
        if not self.entities:
            st.warning("暂无实体数据")
            return
            
        # 实体搜索
        search_entity = st.text_input("🔍 搜索实体")
        
        # 显示选中类型的实体
        for entity_type in selected_types:
            if entity_type in self.entities:
                st.subheader(f"📋 {entity_type.upper()}")
                
                entities = self.entities[entity_type]
                if search_entity:
                    entities = [e for e in entities if search_entity.lower() in e.lower()]
                
                # 分页显示
                items_per_page = 20
                total_pages = (len(entities) - 1) // items_per_page + 1 if entities else 0
                
                if total_pages > 1:
                    page_num = st.selectbox(f"页面 ({entity_type})", range(1, total_pages + 1)) - 1
                    start_idx = page_num * items_per_page
                    end_idx = start_idx + items_per_page
                    entities = entities[start_idx:end_idx]
                
                # 显示实体标签
                if entities:
                    entity_html = ""
                    for entity in entities:
                        entity_html += f'<span class="entity-tag">{entity}</span>'
                    st.markdown(entity_html, unsafe_allow_html=True)
                else:
                    st.info(f"未找到匹配的{entity_type}")
    
    def render_relationships(self):
        """渲染关系图谱页面"""
        st.header("🔗 关系图谱")
        
        if not self.relationships:
            st.warning("暂无关系数据")
            return
            
        # 关系统计
        st.subheader("📊 关系统计")
        
        # 按文档分组的关系数量
        doc_relations = {}
        for rel in self.relationships:
            doc = rel.get('document', 'Unknown')
            doc_relations[doc] = doc_relations.get(doc, 0) + 1
        
        if doc_relations:
            df = pd.DataFrame(list(doc_relations.items()), columns=['文档', '关系数量'])
            df = df.sort_values('关系数量', ascending=False).head(10)
            
            fig = px.bar(df, x='文档', y='关系数量', 
                        title="各文档关系数量 (Top 10)")
            fig.update_xaxis(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        
        # 关系详情
        st.subheader("🔍 关系详情")
        
        # 搜索关系
        search_rel = st.text_input("🔍 搜索关系 (输入实体名称)")
        
        filtered_rels = self.relationships
        if search_rel:
            filtered_rels = [
                rel for rel in self.relationships 
                if search_rel.lower() in rel.get('source', '').lower() or 
                   search_rel.lower() in rel.get('target', '').lower()
            ]
        
        # 分页显示关系
        items_per_page = 50
        total_pages = (len(filtered_rels) - 1) // items_per_page + 1 if filtered_rels else 0
        
        if total_pages > 1:
            page_num = st.selectbox("页面", range(1, total_pages + 1)) - 1
            start_idx = page_num * items_per_page
            end_idx = start_idx + items_per_page
            filtered_rels = filtered_rels[start_idx:end_idx]
        
        if filtered_rels:
            rel_data = []
            for rel in filtered_rels:
                rel_data.append({
                    '源实体': rel.get('source', ''),
                    '目标实体': rel.get('target', ''),
                    '关系类型': rel.get('relationship', ''),
                    '来源文档': rel.get('document', '').split('/')[-1]
                })
            
            df = pd.DataFrame(rel_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("未找到匹配的关系")
    
    def render_search(self):
        """渲染智能搜索页面"""
        st.header("🔍 智能搜索")
        
        # 搜索输入
        query = st.text_input("🔍 输入搜索关键词", placeholder="例如：智能体架构、数据流、API接口...")
        
        if query:
            st.subheader(f"搜索结果: '{query}'")
            
            # 在文档中搜索
            doc_results = []
            for doc_path, doc_info in self.documents.items():
                content = doc_info.get('content', '')
                if query.lower() in content.lower():
                    # 找到匹配的上下文
                    lines = content.split('\n')
                    matching_lines = []
                    for i, line in enumerate(lines):
                        if query.lower() in line.lower():
                            # 获取上下文（前后2行）
                            start = max(0, i-2)
                            end = min(len(lines), i+3)
                            context = '\n'.join(lines[start:end])
                            matching_lines.append(context)
                    
                    if matching_lines:
                        doc_results.append({
                            'document': doc_path,
                            'matches': matching_lines[:3]  # 最多显示3个匹配
                        })
            
            # 显示文档搜索结果
            if doc_results:
                st.subheader("📄 文档匹配")
                for result in doc_results:
                    with st.expander(f"📄 {result['document']}"):
                        for match in result['matches']:
                            st.markdown(f"```\n{match}\n```")
            
            # 在实体中搜索
            entity_results = {}
            for entity_type, entities in self.entities.items():
                matching_entities = [e for e in entities if query.lower() in e.lower()]
                if matching_entities:
                    entity_results[entity_type] = matching_entities
            
            # 显示实体搜索结果
            if entity_results:
                st.subheader("🏷️ 实体匹配")
                for entity_type, entities in entity_results.items():
                    st.write(f"**{entity_type.upper()}:**")
                    entity_html = ""
                    for entity in entities[:10]:  # 最多显示10个
                        entity_html += f'<span class="entity-tag">{entity}</span>'
                    st.markdown(entity_html, unsafe_allow_html=True)
            
            if not doc_results and not entity_results:
                st.info("未找到匹配的结果")
    
    def run(self):
        """运行应用"""
        self.render_header()
        
        # 侧边栏
        page, selected_types = self.render_sidebar()
        
        # 主内容区域
        if page == "📊 概览":
            self.render_overview()
        elif page == "📄 文档浏览":
            self.render_documents()
        elif page == "🏷️ 实体查看":
            self.render_entities(selected_types)
        elif page == "🔗 关系图谱":
            self.render_relationships()
        elif page == "🔍 智能搜索":
            self.render_search()
        
        # 页脚
        st.markdown("---")
        st.markdown(
            "<div style='text-align: center; color: #666;'>"  
            "📚 TradingAgents-CN 知识库查看器 | "
            f"生成时间: {self.stats.get('generated_at', 'Unknown')[:19]}"
            "</div>", 
            unsafe_allow_html=True
        )

def main():
    """主函数"""
    viewer = KnowledgeViewer()
    viewer.run()

if __name__ == "__main__":
    main()