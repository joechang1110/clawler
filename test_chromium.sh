#!/bin/bash

# 🧪 Chromium 功能測試腳本

echo "╔════════════════════════════════════════════╗"
echo "║  🧪 Chromium 功能測試                    ║"
echo "╚════════════════════════════════════════════╝"
echo ""

cd /home/sporton/crawler

# 檢查虛擬環境
echo "📍 激活虛擬環境..."
source venv/bin/activate

# 設置環境變數
export TMPDIR=/var/tmp
export CHROME_TMPDIR=/var/tmp

echo "✅ 虛擬環境已激活"
echo ""

# 運行 Python 測試
echo "📍 運行 Chromium 驅動測試..."
python3 << 'PYTHON_TEST'
import sys
import os
from pathlib import Path

print("✅ Step 1: 導入模塊...")
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    print("   ✓ Selenium 已導入")
except Exception as e:
    print(f"   ✗ 導入失敗: {e}")
    sys.exit(1)

print("✅ Step 2: 檢查 Chromium...")
chromium_paths = [
    '/usr/bin/chromium-browser',
    '/snap/bin/chromium',
    '/usr/bin/chromium',
]

chromium_found = False
for path in chromium_paths:
    if Path(path).exists():
        print(f"   ✓ 找到 Chromium: {path}")
        chromium_found = True
        break

if not chromium_found:
    print("   ✗ Chromium 未找到")
    sys.exit(1)

print("✅ Step 3: 配置 Chrome 選項...")
try:
    import tempfile
    chrome_options = Options()
    chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-crash-reporter')
    chrome_options.add_argument('--disable-breakpad')
    
    temp_dir = tempfile.mkdtemp()
    chrome_options.add_argument(f'--user-data-dir={temp_dir}')
    chrome_options.binary_location = path
    
    print("   ✓ 選項已配置")
except Exception as e:
    print(f"   ✗ 配置失敗: {e}")
    sys.exit(1)

print("✅ Step 4: 初始化 WebDriver...")
try:
    driver = webdriver.Chrome(options=chrome_options)
    print("   ✓ WebDriver 已初始化")
except Exception as e:
    _, _, exc_tb = sys.exc_info()
    print(f"   ✗ 初始化失敗: {e}")
    
    if "DevToolsActivePort" in str(e):
        print("")
        print("   💡 DevToolsActivePort 錯誤")
        print("   請執行: pkill -9 chromium")
        print("   然後執行: rm -rf ~/.config/chromium")
        print("   再試一次")
    
    sys.exit(1)

print("✅ Step 5: 驗證基本功能...")
try:
    # 打開一個簡單的頁面
    driver.get("about:blank")
    print("   ✓ 可以導航到頁面")
except Exception as e:
    print(f"   ✗ 導航失敗: {e}")
    driver.quit()
    sys.exit(1)

print("✅ Step 6: 關閉 WebDriver...")
try:
    driver.quit()
    print("   ✓ WebDriver 已關閉")
except Exception as e:
    print(f"   ✗ 關閉失敗: {e}")
    sys.exit(1)

print("")
print("╔════════════════════════════════════════════╗")
print("║  ✅ 所有測試通過！                       ║")
print("║  Chromium 可以正常工作                   ║")
print("╚════════════════════════════════════════════╝")
print("")
print("現在可以啟動爬蟲系統：")
print("  ./start.sh")
PYTHON_TEST

# 檢查退出代碼
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Chromium 測試成功！"
    exit 0
else
    echo ""
    echo "❌ Chromium 測試失敗"
    echo ""
    echo "請嘗試："
    echo "1. 殺死舊進程：pkill -9 chromium"
    echo "2. 清理配置：rm -rf ~/.config/chromium"
    echo "3. 增加 /dev/shm：sudo mount -o remount,size=512M /dev/shm"
    echo "4. 再次運行此腳本"
    exit 1
fi
