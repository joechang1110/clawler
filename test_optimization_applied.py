#!/usr/bin/env python3
"""
验证优化是否已应用到 scraper.py
检查所有关键的最佳实践代码
"""

import re

def check_optimization():
    """检查 scraper.py 中的优化"""
    
    with open('scraper.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    print("🔍 爬蟲優化驗證\n")
    print("=" * 60)
    
    checks = [
        ("Chrome 選項：--disable-gpu", "--disable-gpu" in content),
        ("Chrome 選項：--window-size=1920,1080", "window-size=1920,1080" in content),
        ("Chrome 選項：完整 User-Agent", "Chrome/120.0.0.0" in content),
        ("WebDriverWait (20 秒)", "WebDriverWait(self.driver, 20)" in content),
        ("連續不變檢測 (no_change_count)", "no_change_count" in content),
        ("CSS 選擇器優先策略", "css_selectors = [" in content),
        ("scrollIntoView 視圖檢查", "scrollIntoView" in content),
        ("下一頁按鈕的多語言支持", "'›'" in content),
        ("多個選擇器備選策略", 'if containers:' in content),
        ("詳細進度日誌", "📄 處理第" in content or "🚀 開始爬取" in content),
    ]
    
    passed = 0
    failed = 0
    
    for check_name, result in checks:
        status = "✅ 已應用" if result else "❌ 缺失"
        if result:
            print(f"{status}  {check_name}")
            passed += 1
        else:
            print(f"{status}  {check_name}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"\n📊 驗證結果：")
    print(f"  ✅ 已應用：{passed}/10")
    print(f"  ❌ 缺失：{failed}/10")
    
    if failed == 0:
        print(f"\n🎉 所有優化已成功應用！\n")
        print("爬蟲已準備好以最佳性能運行。")
        print("\n後續步驟：")
        print("  1. 修復 Chrome：./AUTO_FIX_ONECLICK.sh")
        print("  2. 啟動爬蟲：./start.sh")
        print("  3. 訪問 http://localhost:5000")
        return True
    else:
        print(f"\n⚠️  有 {failed} 個優化缺失\n")
        print("請檢查 scraper.py 是否正確修改。")
        return False

def compare_with_reference():
    """與參考代碼進行對比"""
    print("\n" + "=" * 60)
    print("\n📋 優化應用清單：\n")
    
    reference_features = {
        "1️⃣  Chrome 選項級別": [
            "  • --headless=new (新模式)",
            "  • --no-sandbox (Linode 需要)",
            "  • --disable-gpu (穩定性)",
            "  • --disable-dev-shm-usage (內存優化)",
            "  • --window-size=1920,1080 (頁面佈局)",
            "  • --disable-crash-reporter (減少日誌)",
            "  • --disable-breakpad (避免問題)",
            "  • --no-first-run (加速初始化)",
            "  • --no-default-browser-check (加速初始化)",
        ],
        "2️⃣  頁面加載策略": [
            "  • WebDriverWait (20 秒超時)",
            "  • 6 層 CSS 選擇器備選",
            "  • 多種等待條件",
        ],
        "3️⃣  滾動檢測": [
            "  • 連續不變檢測 (no_change_count)",
            "  • 二次確認停止滾動",
            "  • 進度實時輸出",
        ],
        "4️⃣  按鈕查找": [
            "  • CSS 選擇器優先 (7 種方法)",
            "  • XPath 備選方案",
            "  • 多語言支持 (›, >, next, 下一頁, 次へ)",
            "  • 按鈕可見性驗證",
        ],
        "5️⃣  用戶體驗": [
            "  • scrollIntoView 視圖檢查",
            "  • JavaScript 直接點擊",
            "  • 詳細進度日誌",
            "  • 完整的錯誤提示",
        ],
    }
    
    for category, features in reference_features.items():
        print(category)
        for feature in features:
            print(feature)
        print()
    
    return reference_features

if __name__ == "__main__":
    print("\n🚀 爬蟲優化驗證工具\n")
    
    # 驗證優化
    result = check_optimization()
    
    # 顯示參考清單
    compare_with_reference()
    
    print("\n詳細文檔：")
    print("  📄 SCRAPER_OPTIMIZATION.md      - 完整優化說明")
    print("  📄 SCRAPER_TESTING.md            - 測試指南")
    print("  📄 OPTIMIZATION_COMPLETE.md     - 最終報告\n")
