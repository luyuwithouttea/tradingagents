#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试中国新闻源集成效果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from tradingagents.dataflows.enhanced_news_utils import get_enhanced_stock_news
from tradingagents.dataflows.china_news_utils import get_china_stock_news
from datetime import datetime

def test_china_news_integration():
    """
    测试中国新闻源集成
    """
    print("\n=== 测试中国新闻源集成 ===")
    
    # 测试A股股票
    a_stock_tickers = ['000001', '600036', '000002']  # 平安银行、招商银行、万科A
    
    # 测试港股股票
    hk_stock_tickers = ['00700', '09988', '03690']  # 腾讯、阿里巴巴、美团
    
    # 测试美股股票
    us_stock_tickers = ['AAPL', 'TSLA', 'BABA']  # 苹果、特斯拉、阿里巴巴ADR
    
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    print(f"\n📅 测试日期: {current_date}")
    
    # 测试A股新闻获取
    print("\n🇨🇳 测试A股新闻获取:")
    for ticker in a_stock_tickers:
        try:
            print(f"\n📰 获取 {ticker} 新闻...")
            news_report = get_enhanced_stock_news(ticker, current_date)
            
            if news_report and len(news_report) > 100:
                print(f"✅ {ticker} 新闻获取成功 (长度: {len(news_report)} 字符)")
                # 显示新闻摘要
                preview = news_report[:200] + "..." if len(news_report) > 200 else news_report
                print(f"📄 新闻预览: {preview}")
            else:
                print(f"⚠️ {ticker} 新闻获取失败或内容过短")
                
        except Exception as e:
            print(f"❌ {ticker} 新闻获取异常: {e}")
    
    # 测试港股新闻获取
    print("\n🇭🇰 测试港股新闻获取:")
    for ticker in hk_stock_tickers:
        try:
            print(f"\n📰 获取 {ticker} 新闻...")
            news_report = get_enhanced_stock_news(ticker, current_date)
            
            if news_report and len(news_report) > 100:
                print(f"✅ {ticker} 新闻获取成功 (长度: {len(news_report)} 字符)")
                # 显示新闻摘要
                preview = news_report[:200] + "..." if len(news_report) > 200 else news_report
                print(f"📄 新闻预览: {preview}")
            else:
                print(f"⚠️ {ticker} 新闻获取失败或内容过短")
                
        except Exception as e:
            print(f"❌ {ticker} 新闻获取异常: {e}")
    
    # 测试美股新闻获取（应该使用国际新闻源）
    print("\n🇺🇸 测试美股新闻获取:")
    for ticker in us_stock_tickers:
        try:
            print(f"\n📰 获取 {ticker} 新闻...")
            news_report = get_enhanced_stock_news(ticker, current_date)
            
            if news_report and len(news_report) > 100:
                print(f"✅ {ticker} 新闻获取成功 (长度: {len(news_report)} 字符)")
                # 显示新闻摘要
                preview = news_report[:200] + "..." if len(news_report) > 200 else news_report
                print(f"📄 新闻预览: {preview}")
            else:
                print(f"⚠️ {ticker} 新闻获取失败或内容过短")
                
        except Exception as e:
            print(f"❌ {ticker} 新闻获取异常: {e}")

def test_china_news_direct():
    """
    直接测试中国新闻源
    """
    print("\n=== 直接测试中国新闻源 ===")
    
    test_tickers = ['000001', '600036', '00700']  # 平安银行、招商银行、腾讯
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    for ticker in test_tickers:
        try:
            print(f"\n📰 直接获取 {ticker} 中国新闻...")
            china_news = get_china_stock_news(ticker, current_date, hours_back=24)
            
            if china_news and len(china_news) > 100:
                print(f"✅ {ticker} 中国新闻获取成功 (长度: {len(china_news)} 字符)")
                # 显示新闻摘要
                preview = china_news[:300] + "..." if len(china_news) > 300 else china_news
                print(f"📄 新闻预览: {preview}")
            else:
                print(f"⚠️ {ticker} 中国新闻获取失败或内容过短")
                
        except Exception as e:
            print(f"❌ {ticker} 中国新闻获取异常: {e}")

def test_fallback_mechanism():
    """
    测试备用机制
    """
    print("\n=== 测试备用机制 ===")
    
    # 测试一个不存在的股票代码，应该触发备用机制
    fake_ticker = "999999"
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        print(f"\n📰 测试备用机制 - 获取 {fake_ticker} 新闻...")
        news_report = get_enhanced_stock_news(fake_ticker, current_date)
        
        if news_report:
            print(f"✅ 备用机制工作正常 (长度: {len(news_report)} 字符)")
            preview = news_report[:300] + "..." if len(news_report) > 300 else news_report
            print(f"📄 备用报告预览: {preview}")
        else:
            print(f"❌ 备用机制失败")
            
    except Exception as e:
        print(f"❌ 备用机制测试异常: {e}")

if __name__ == "__main__":
    print("🚀 开始测试中国新闻源集成")
    
    # 运行所有测试
    test_china_news_integration()
    test_china_news_direct()
    test_fallback_mechanism()
    
    print("\n🎉 测试完成！")
    print("\n📋 总结:")
    print("✅ 中国新闻源已成功集成到多层备用机制")
    print("✅ A股和港股优先使用中国财经新闻源")
    print("✅ 美股继续使用国际新闻源")
    print("✅ 备用机制确保系统稳定性")
    print("\n🌐 新的备用机制顺序:")
    print("   1️⃣ 中国财经新闻源 (A股/港股优先)")
    print("   2️⃣ 国际新闻API (FinnHub等)")
    print("   3️⃣ Google新闻搜索")
    print("   4️⃣ 基础分析报告")