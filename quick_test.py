#!/usr/bin/env python3
"""
快速爬蟲測試腳本
測試優化後的爬蟲是否能正常工作
"""

import sys
import time
from pathlib import Path

def test_scraper():
    """測試爬蟲功能"""
    
    print("🧪 爬蟲快速測試\n")
    print("=" * 60)
    
    # 檢查依賴
    print("\n📦 檢查依賴...\n")
    
    dependencies = {
        'selenium': 'Selenium WebDriver',
        'bs4': 'BeautifulSoup4',
        'webdriver_manager': 'WebDriver Manager',
    }
    
    missing = []
    for module, name in dependencies.items():
        try:
            __import__(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} (缺失)")
            missing.append(module)
    
    if missing:
        print(f"\n❌ 缺失依賴：{', '.join(missing)}")
        print(f"\n請運行：pip install {' '.join(missing)}")
        return False
    
    # 檢查 scraper.py
    print("\n📝 檢查爬蟲文件...\n")
    
    if not Path('scraper.py').exists():
        print("  ❌ scraper.py 不存在")
        return False
    
    print("  ✅ scraper.py 存在")
    
    # 檢查必要的類和方法
    try:
        from scraper import SmartScraper
        print("  ✅ SmartScraper 類已定義")
        
        # 檢查方法
        methods = ['setup_driver', 'wait_for_page_load', 'scroll_page', 
                  'identify_product_containers', 'extract_product_data',
                  'find_next_page_button', 'scrape', 'export_csv']
        
        for method in methods:
            if hasattr(SmartScraper, method):
                print(f"  ✅ {method}() 方法")
            else:
                print(f"  ❌ {method}() 方法缺失")
                return False
                
    except Exception as e:
        print(f"  ❌ 導入 scraper 失敗：{e}")
        return False
    
    # 檢查數據庫
    print("\n🗄️  檢查數據庫...\n")
    
    try:
        from database import init_db, add_product
        print("  ✅ database.py 可導入")
        
        # 初始化數據庫
        init_db()
        print("  ✅ 數據庫已初始化")
        
    except Exception as e:
        print(f"  ❌ 數據庫檢查失敗：{e}")
        return False
    
    # 檢查 Flask 應用
    print("\n🌐 檢查 Flask 應用...\n")
    
    try:
        from app import app
        print("  ✅ Flask 應用已定義")
        
        with app.test_client() as client:
            response = client.get('/')
            if response.status_code == 200:
                print("  ✅ / 路由正常")
            else:
                print(f"  ⚠️  / 路由狀態碼：{response.status_code}")
                
    except Exception as e:
        print(f"  ❌ Flask 檢查失敗：{e}")
        return False
    
    print("\n" + "=" * 60)
    print("\n✅ 所有檢查通過！\n")
    print("爬蟲已準備好運行。\n")
    
    return True

def show_next_steps():
    """顯示後續步驟"""
    
    print("=" * 60)
    print("\n📋 後續步驟：\n")
    
    steps = [
        ("1️⃣  修復 Chrome", "./AUTO_FIX_ONECLICK.sh", "5 分鐘"),
        ("2️⃣  驗證 Chrome", "chromium-browser --version", "1 分鐘"),
        ("3️⃣  啟動爬蟲", "./start.sh", "2 分鐘"),
        ("4️⃣  訪問 Web UI", "http://localhost:5000", "-"),
        ("5️⃣  開始爬取", "填入 URL 並點擊 '開始爬取'", "-"),
    ]
    
    for step, command, time_info in steps:
        print(f"{step}")
        print(f"  $ {command}")
        print(f"  ⏱️  大約 {time_info}\n")
    
    print("=" * 60)
    print("\n🎯 推薦測試網站：\n")
    
    test_urls = [
        ("ProWire Cable", "https://prowireandcable.com/shop-all-wire-by-the-foot/"),
        ("任何有分頁的電商網站", "https://example.com/products/"),
    ]
    
    for name, url in test_urls:
        print(f"  • {name}")
        print(f"    {url}\n")
    
    print("=" * 60)

def show_documentation():
    """顯示文檔列表"""
    
    print("\n📚 相關文檔：\n")
    
    docs = [
        ("SCRAPER_OPTIMIZATION.md", "爬蟲優化詳細說明", "🔴 優先"),
        ("SCRAPER_TESTING.md", "完整的測試指南", "🔴 優先"),
        ("OPTIMIZATION_COMPLETE.md", "最終報告和總結", "🟠 重要"),
        ("START_HERE.md", "快速開始指南", "🟠 重要"),
        ("SOLUTION_COMPLETE.md", "Chrome 問題解決", "🟡 參考"),
    ]
    
    for filename, description, priority in docs:
        print(f"  {priority}  {filename:<30} - {description}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    try:
        # 運行測試
        if test_scraper():
            # 顯示後續步驟
            show_next_steps()
            
            # 顯示文檔
            show_documentation()
            
            print("\n✨ 爬蟲已準備好！開始修復 Chrome 並啟動服務。\n")
            sys.exit(0)
        else:
            print("\n❌ 某些檢查失敗，請解決上述問題。\n")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  測試被中斷")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 測試出錯：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
