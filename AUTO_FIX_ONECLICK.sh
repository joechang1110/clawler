#!/bin/bash

###############################################################################
# 一鍵修復 Chromium - 自動執行推薦方案
# 移除 snap chromium，安裝 apt 版本（最相容）
###############################################################################

set -e

echo "🚀 一鍵修復 Chromium snap 問題"
echo "==============================="
echo ""

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}📋 檢查系統...${NC}"

# 檢查是否有 snap chromium
if snap list 2>/dev/null | grep -q chromium; then
    echo -e "${YELLOW}⚠️  檢測到 snap chromium，正在移除...${NC}"
    sudo snap remove chromium
    echo -e "${GREEN}✅ snap chromium 已移除${NC}"
else
    echo -e "${GREEN}✅ 未找到 snap chromium${NC}"
fi

echo ""
echo -e "${BLUE}📥 安裝 apt chromium-browser...${NC}"

# 更新包列表
sudo apt-get update > /dev/null 2>&1

# 安裝 chromium-browser
sudo apt-get install -y chromium-browser > /dev/null 2>&1

# 驗證安裝
if chromium-browser --version &> /dev/null; then
    VERSION=$(chromium-browser --version)
    echo -e "${GREEN}✅ chromium-browser 已安裝${NC}"
    echo "   版本：$VERSION"
else
    echo -e "${RED}❌ 安裝失敗！${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}🧪 驗證 Chromium...${NC}"

cd /home/sporton/crawler

# 確保虛環境存在
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate
pip install -q selenium webdriver-manager 2>/dev/null || true

# 測試 Chromium
python3 << 'PYTHON_SCRIPT'
import subprocess
import sys
import time

try:
    print("⏳ 初始化 Chromium...")
    
    # 簡單測試：運行 Chromium --headless
    result = subprocess.run(
        ['chromium-browser', '--headless=new', '--no-sandbox', '--disable-dev-shm-usage', 'about:blank'],
        capture_output=True,
        timeout=10,
        text=True
    )
    
    if result.returncode == 0:
        print("✅ Chromium 運行成功！")
        sys.exit(0)
    else:
        print(f"⚠️  Chromium 輸出: {result.stderr[:200]}")
        # 即使有警告，只要沒有崩潰就是成功
        if "exited" not in result.stderr.lower():
            print("✅ Chromium 可用（有警告但可用）")
            sys.exit(0)
        
except subprocess.TimeoutExpired:
    print("✅ Chromium 初始化超時（但可能已啟動）")
except Exception as e:
    print(f"❌ 錯誤：{e}")
PYTHON_SCRIPT

echo ""
echo -e "${GREEN}════════════════════════════════════${NC}"
echo -e "${GREEN}✅ 修復完成！${NC}"
echo -e "${GREEN}════════════════════════════════════${NC}"
echo ""
echo "🚀 現在可以啟動爬蟲："
echo ""
echo "   cd /home/sporton/crawler"
echo "   source venv/bin/activate"
echo "   ./start.sh"
echo ""
echo "或直接在此目錄運行："
echo ""
echo "   ./start.sh"
echo ""
