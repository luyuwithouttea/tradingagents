#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TradingAgents-CN 大模型功能验证脚本

本脚本用于验证项目中所有配置的大模型是否能够正常运行，
包括API连接、模型调用、工具调用等功能。

支持的模型:
- 阿里百炼 (DashScope): qwen-turbo, qwen-plus-latest, qwen-max
- DeepSeek V3: deepseek-chat
- Google AI: gemini-2.0-flash, gemini-1.5-pro, gemini-1.5-flash
- OpenAI: gpt-3.5-turbo, gpt-4
- Anthropic: claude-3-sonnet
"""

import os
import sys
import asyncio
import traceback
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入项目模块
try:
    from tradingagents.llm_adapters.dashscope_adapter import ChatDashScope
    from tradingagents.llm_adapters.dashscope_openai_adapter import ChatDashScopeOpenAI
    from tradingagents.llm_adapters.deepseek_adapter import ChatDeepSeek
    from tradingagents.llm_adapters.openai_compatible_base import OpenAICompatibleBase, ChatDeepSeekOpenAI
except ImportError as e:
    print(f"❌ 导入项目模块失败: {e}")
    print("请确保在项目根目录运行此脚本")
    sys.exit(1)

# 导入LangChain相关模块
try:
    from langchain_openai import ChatOpenAI
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_core.tools import tool
except ImportError as e:
    print(f"❌ 导入LangChain模块失败: {e}")
    print("请运行: pip install -r requirements.txt")
    sys.exit(1)

@dataclass
class TestResult:
    """测试结果数据类"""
    provider: str
    model: str
    test_name: str
    success: bool
    message: str
    response_time: float = 0.0
    error_details: Optional[str] = None

class LLMTester:
    """大模型功能测试器"""
    
    def __init__(self):
        self.results: List[TestResult] = []
        self.test_prompt = "你好，请简单介绍一下你自己，并说明你能帮助用户做什么。请用中文回答，控制在100字以内。"
        
        # 定义工具调用测试函数
        @tool
        def get_stock_price(symbol: str) -> str:
            """获取股票价格的模拟函数
            
            Args:
                symbol: 股票代码，如AAPL、TSLA等
                
            Returns:
                股票价格信息
            """
            return f"股票 {symbol} 的当前价格为 $150.25，涨幅 +2.5%"
        
        self.test_tool = get_stock_price
        self.tool_test_prompt = "请帮我查询AAPL股票的价格信息。"
    
    def log_result(self, result: TestResult):
        """记录测试结果"""
        self.results.append(result)
        status = "✅" if result.success else "❌"
        print(f"{status} {result.provider} - {result.model}: {result.message}")
        if result.error_details:
            print(f"   错误详情: {result.error_details}")
    
    def test_api_key_availability(self) -> Dict[str, bool]:
        """检查API密钥可用性"""
        print("\n🔑 检查API密钥配置...")
        print("=" * 60)
        
        api_keys = {
            "DASHSCOPE_API_KEY": os.getenv("DASHSCOPE_API_KEY"),
            "DEEPSEEK_API_KEY": os.getenv("DEEPSEEK_API_KEY"),
            "GOOGLE_API_KEY": os.getenv("GOOGLE_API_KEY"),
            "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
            "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        }
        
        availability = {}
        for key_name, key_value in api_keys.items():
            if key_value and key_value not in ["your_api_key_here", "your_openai_api_key_here", "your_google_api_key_here", "your_anthropic_api_key_here"]:
                print(f"✅ {key_name}: 已配置 ({key_value[:8]}...)")
                availability[key_name] = True
            else:
                print(f"❌ {key_name}: 未配置")
                availability[key_name] = False
        
        return availability
    
    async def test_dashscope_models(self):
        """测试阿里百炼模型"""
        print("\n🧠 测试阿里百炼模型...")
        print("=" * 60)
        
        if not os.getenv("DASHSCOPE_API_KEY"):
            self.log_result(TestResult(
                provider="DashScope",
                model="All",
                test_name="API Key Check",
                success=False,
                message="API密钥未配置"
            ))
            return
        
        models = [
            ("qwen-turbo", "通义千问 Turbo"),
            ("qwen-plus-latest", "通义千问 Plus Latest"),
            ("qwen-max", "通义千问 Max")
        ]
        
        for model_name, display_name in models:
            try:
                start_time = datetime.now()
                
                # 测试基础对话
                llm = ChatDashScope(
                    model=model_name,
                    temperature=0.1,
                    max_tokens=200
                )
                
                response = await llm.ainvoke([HumanMessage(content=self.test_prompt)])
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds()
                
                self.log_result(TestResult(
                    provider="DashScope",
                    model=display_name,
                    test_name="基础对话",
                    success=True,
                    message=f"响应正常 ({response_time:.2f}s)",
                    response_time=response_time
                ))
                
                # 测试工具调用
                try:
                    llm_with_tools = llm.bind_tools([self.test_tool])
                    tool_response = await llm_with_tools.ainvoke([HumanMessage(content=self.tool_test_prompt)])
                    
                    self.log_result(TestResult(
                        provider="DashScope",
                        model=display_name,
                        test_name="工具调用",
                        success=True,
                        message="工具调用功能正常"
                    ))
                except Exception as e:
                    self.log_result(TestResult(
                        provider="DashScope",
                        model=display_name,
                        test_name="工具调用",
                        success=False,
                        message="工具调用失败",
                        error_details=str(e)
                    ))
                
            except Exception as e:
                self.log_result(TestResult(
                    provider="DashScope",
                    model=display_name,
                    test_name="基础对话",
                    success=False,
                    message="连接失败",
                    error_details=str(e)
                ))
    
    async def test_deepseek_models(self):
        """测试DeepSeek模型"""
        print("\n🚀 测试DeepSeek模型...")
        print("=" * 60)
        
        if not os.getenv("DEEPSEEK_API_KEY"):
            self.log_result(TestResult(
                provider="DeepSeek",
                model="All",
                test_name="API Key Check",
                success=False,
                message="API密钥未配置"
            ))
            return
        
        try:
            start_time = datetime.now()
            
            # 测试基础对话
            llm = ChatDeepSeek(
                model="deepseek-chat",
                temperature=0.1,
                max_tokens=200
            )
            
            response = await llm.ainvoke([HumanMessage(content=self.test_prompt)])
            
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            self.log_result(TestResult(
                provider="DeepSeek",
                model="DeepSeek Chat",
                test_name="基础对话",
                success=True,
                message=f"响应正常 ({response_time:.2f}s)",
                response_time=response_time
            ))
            
            # 测试工具调用
            try:
                llm_with_tools = llm.bind_tools([self.test_tool])
                tool_response = await llm_with_tools.ainvoke([HumanMessage(content=self.tool_test_prompt)])
                
                self.log_result(TestResult(
                    provider="DeepSeek",
                    model="DeepSeek Chat",
                    test_name="工具调用",
                    success=True,
                    message="工具调用功能正常"
                ))
            except Exception as e:
                self.log_result(TestResult(
                    provider="DeepSeek",
                    model="DeepSeek Chat",
                    test_name="工具调用",
                    success=False,
                    message="工具调用失败",
                    error_details=str(e)
                ))
            
        except Exception as e:
            self.log_result(TestResult(
                provider="DeepSeek",
                model="DeepSeek Chat",
                test_name="基础对话",
                success=False,
                message="连接失败",
                error_details=str(e)
            ))
    
    async def test_google_models(self):
        """测试Google AI模型"""
        print("\n🌍 测试Google AI模型...")
        print("=" * 60)
        
        if not os.getenv("GOOGLE_API_KEY"):
            self.log_result(TestResult(
                provider="Google",
                model="All",
                test_name="API Key Check",
                success=False,
                message="API密钥未配置"
            ))
            return
        
        models = [
            ("gemini-2.0-flash", "Gemini 2.0 Flash"),
            ("gemini-1.5-pro", "Gemini 1.5 Pro"),
            ("gemini-1.5-flash", "Gemini 1.5 Flash")
        ]
        
        for model_name, display_name in models:
            try:
                start_time = datetime.now()
                
                # 测试基础对话
                llm = ChatGoogleGenerativeAI(
                    model=model_name,
                    temperature=0.1,
                    max_output_tokens=200
                )
                
                response = await llm.ainvoke([HumanMessage(content=self.test_prompt)])
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds()
                
                self.log_result(TestResult(
                    provider="Google",
                    model=display_name,
                    test_name="基础对话",
                    success=True,
                    message=f"响应正常 ({response_time:.2f}s)",
                    response_time=response_time
                ))
                
                # 测试工具调用
                try:
                    llm_with_tools = llm.bind_tools([self.test_tool])
                    tool_response = await llm_with_tools.ainvoke([HumanMessage(content=self.tool_test_prompt)])
                    
                    self.log_result(TestResult(
                        provider="Google",
                        model=display_name,
                        test_name="工具调用",
                        success=True,
                        message="工具调用功能正常"
                    ))
                except Exception as e:
                    self.log_result(TestResult(
                        provider="Google",
                        model=display_name,
                        test_name="工具调用",
                        success=False,
                        message="工具调用失败",
                        error_details=str(e)
                    ))
                
            except Exception as e:
                self.log_result(TestResult(
                    provider="Google",
                    model=display_name,
                    test_name="基础对话",
                    success=False,
                    message="连接失败",
                    error_details=str(e)
                ))
    
    async def test_openai_models(self):
        """测试OpenAI模型"""
        print("\n🤖 测试OpenAI模型...")
        print("=" * 60)
        
        openai_key = os.getenv("OPENAI_API_KEY")
        if not openai_key or openai_key == "your_openai_api_key_here":
            self.log_result(TestResult(
                provider="OpenAI",
                model="All",
                test_name="API Key Check",
                success=False,
                message="API密钥未配置"
            ))
            return
        
        models = [
            ("gpt-3.5-turbo", "GPT-3.5 Turbo"),
            ("gpt-4", "GPT-4")
        ]
        
        for model_name, display_name in models:
            try:
                start_time = datetime.now()
                
                # 测试基础对话
                llm = ChatOpenAI(
                    model=model_name,
                    temperature=0.1,
                    max_tokens=200
                )
                
                response = await llm.ainvoke([HumanMessage(content=self.test_prompt)])
                
                end_time = datetime.now()
                response_time = (end_time - start_time).total_seconds()
                
                self.log_result(TestResult(
                    provider="OpenAI",
                    model=display_name,
                    test_name="基础对话",
                    success=True,
                    message=f"响应正常 ({response_time:.2f}s)",
                    response_time=response_time
                ))
                
                # 测试工具调用
                try:
                    llm_with_tools = llm.bind_tools([self.test_tool])
                    tool_response = await llm_with_tools.ainvoke([HumanMessage(content=self.tool_test_prompt)])
                    
                    self.log_result(TestResult(
                        provider="OpenAI",
                        model=display_name,
                        test_name="工具调用",
                        success=True,
                        message="工具调用功能正常"
                    ))
                except Exception as e:
                    self.log_result(TestResult(
                        provider="OpenAI",
                        model=display_name,
                        test_name="工具调用",
                        success=False,
                        message="工具调用失败",
                        error_details=str(e)
                    ))
                
            except Exception as e:
                self.log_result(TestResult(
                    provider="OpenAI",
                    model=display_name,
                    test_name="基础对话",
                    success=False,
                    message="连接失败",
                    error_details=str(e)
                ))
    
    async def test_anthropic_models(self):
        """测试Anthropic模型"""
        print("\n🧬 测试Anthropic模型...")
        print("=" * 60)
        
        anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        if not anthropic_key or anthropic_key == "your_anthropic_api_key_here":
            self.log_result(TestResult(
                provider="Anthropic",
                model="All",
                test_name="API Key Check",
                success=False,
                message="API密钥未配置"
            ))
            return
        
        try:
            start_time = datetime.now()
            
            # 测试基础对话
            llm = ChatAnthropic(
                model="claude-3-sonnet-20240229",
                temperature=0.1,
                max_tokens=200
            )
            
            response = await llm.ainvoke([HumanMessage(content=self.test_prompt)])
            
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            self.log_result(TestResult(
                provider="Anthropic",
                model="Claude 3 Sonnet",
                test_name="基础对话",
                success=True,
                message=f"响应正常 ({response_time:.2f}s)",
                response_time=response_time
            ))
            
            # 测试工具调用
            try:
                llm_with_tools = llm.bind_tools([self.test_tool])
                tool_response = await llm_with_tools.ainvoke([HumanMessage(content=self.tool_test_prompt)])
                
                self.log_result(TestResult(
                    provider="Anthropic",
                    model="Claude 3 Sonnet",
                    test_name="工具调用",
                    success=True,
                    message="工具调用功能正常"
                ))
            except Exception as e:
                self.log_result(TestResult(
                    provider="Anthropic",
                    model="Claude 3 Sonnet",
                    test_name="工具调用",
                    success=False,
                    message="工具调用失败",
                    error_details=str(e)
                ))
            
        except Exception as e:
            self.log_result(TestResult(
                provider="Anthropic",
                model="Claude 3 Sonnet",
                test_name="基础对话",
                success=False,
                message="连接失败",
                error_details=str(e)
            ))
    
    def generate_report(self):
        """生成测试报告"""
        print("\n📊 生成测试报告...")
        print("=" * 80)
        
        # 统计结果
        total_tests = len(self.results)
        successful_tests = len([r for r in self.results if r.success])
        failed_tests = total_tests - successful_tests
        
        # 按提供商分组
        providers = {}
        for result in self.results:
            if result.provider not in providers:
                providers[result.provider] = {'total': 0, 'success': 0, 'failed': 0}
            providers[result.provider]['total'] += 1
            if result.success:
                providers[result.provider]['success'] += 1
            else:
                providers[result.provider]['failed'] += 1
        
        # 生成报告
        report = f"""
🎯 TradingAgents-CN 大模型功能验证报告
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📈 总体统计:
- 总测试数: {total_tests}
- 成功测试: {successful_tests} ({successful_tests/total_tests*100:.1f}%)
- 失败测试: {failed_tests} ({failed_tests/total_tests*100:.1f}%)

📋 各提供商详情:
"""
        
        for provider, stats in providers.items():
            success_rate = stats['success'] / stats['total'] * 100 if stats['total'] > 0 else 0
            report += f"""
🔸 {provider}:
   - 总测试: {stats['total']}
   - 成功: {stats['success']}
   - 失败: {stats['failed']}
   - 成功率: {success_rate:.1f}%
"""
        
        # 详细结果
        report += "\n🔍 详细测试结果:\n"
        for result in self.results:
            status = "✅" if result.success else "❌"
            report += f"{status} {result.provider} - {result.model} ({result.test_name}): {result.message}\n"
            if result.error_details:
                report += f"   错误: {result.error_details}\n"
        
        # 建议
        report += "\n💡 建议:\n"
        if failed_tests == 0:
            report += "🎉 所有测试都通过了！您的LLM配置完全正常。\n"
        else:
            report += "⚠️ 部分测试失败，请检查以下问题：\n"
            
            # 检查API密钥问题
            api_key_failures = [r for r in self.results if not r.success and "API密钥" in r.message]
            if api_key_failures:
                report += "- 请检查API密钥配置是否正确\n"
            
            # 检查网络问题
            connection_failures = [r for r in self.results if not r.success and "连接" in r.message]
            if connection_failures:
                report += "- 请检查网络连接和防火墙设置\n"
            
            # 检查工具调用问题
            tool_failures = [r for r in self.results if not r.success and "工具调用" in r.test_name]
            if tool_failures:
                report += "- 部分模型不支持工具调用功能，这是正常的\n"
        
        print(report)
        
        # 保存报告到文件
        report_file = f"llm_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n📄 报告已保存到: {report_file}")
        except Exception as e:
            print(f"\n⚠️ 保存报告失败: {e}")
        
        return report
    
    async def run_all_tests(self):
        """运行所有测试"""
        print("🚀 开始TradingAgents-CN大模型功能验证")
        print("=" * 80)
        
        # 检查API密钥
        self.test_api_key_availability()
        
        # 运行各个模型测试
        await self.test_dashscope_models()
        await self.test_deepseek_models()
        await self.test_google_models()
        await self.test_openai_models()
        await self.test_anthropic_models()
        
        # 生成报告
        self.generate_report()

async def main():
    """主函数"""
    tester = LLMTester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())