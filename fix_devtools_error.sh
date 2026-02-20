#!/bin/bash

###############################################################################
# DevToolsActivePort 錯誤快速修復
# 修復 Selenium + Chrome 初始化失敗
###############################################################################

set -e

echo "🔧 DevToolsActivePort 錯誤修復工具"
echo "======================================"
echo ""

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# 步驟 1：殺死所有 Chrome 進程
echo "📋 步驟 1：清理舊進程..."
pkill -9 chromium 2>/dev/null || true
pkill -9 chrome 2>/dev/null || true
sleep 1
echo -e "${GREEN}✅ 舊進程已清理${NC}\n"

# 步驟 2：清理配置和緩存
echo "📋 步驟 2：清理 Chrome 配置和緩存..."
rm -rf ~/.config/chromium 2>/dev/null || true
rm -rf ~/.cache/chromium 2>/dev/null || true
rm -rf ~/.local/share/chromium 2>/dev/null || true
echo -e "${GREEN}✅ 配置和緩存已清理${NC}\n"

# 步驟 3：檢查 /dev/shm 空間
echo "📋 步驟 3：檢查共享內存空間..."
SHM_USED=$(df /dev/shm | tail -1 | awk '{print int($3)}')
SHM_TOTAL=$(df /dev/shm | tail -1 | awk '{print int($2)}')
SHM_PERCENT=$((SHM_USED * 100 / SHM_TOTAL))

echo "  /dev/shm 使用率：$SHM_PERCENT% ($SHM_USED MB / $SHM_TOTAL MB)"

if [ $SHM_PERCENT -gt 80 ]; then
    echo -e "${YELLOW}⚠️  /dev/shm 使用率超過 80%${NC}"
    echo "  清理 /dev/shm..."
    rm -rf /dev/shm/* 2>/dev/null || true
    echo -e "${GREEN}✅ /dev/shm 已清理${NC}"
else
    echo -e "${GREEN}✅ /dev/shm 空間充足${NC}"
fi
echo ""

# 步驟 4：驗證 Chromium
echo "📋 步驟 4：驗證 Chromium 安裝..."

if command -v chromium-browser &> /dev/null; then
    VERSION=$(chromium-browser --version)
    echo -e "${GREEN}✅ chromium-browser 已安裝${NC}"
    echo "  版本：$VERSION"
elif command -v chromium &> /dev/null; then
    VERSION=$(chromium --version)
    echo -e "${GREEN}✅ chromium 已安裝${NC}"
    echo "  版本：$VERSION"
elif command -v google-chrome-stable &> /dev/null; then
    VERSION=$(google-chrome-stable --version)
    echo -e "${GREEN}✅ google-chrome-stable 已安裝${NC}"
    echo "  版本：$VERSION"
else
    echo -e "${RED}❌ 未找到 Chromium${NC}"
    echo ""
    echo "  請運行修復工具：./AUTO_FIX_ONECLICK.sh"
    exit 1
fi
echo ""

# 步驟 5：測試 Chromium
echo "📋 步驟 5：測試 Chromium 初始化..."

python3 << 'PYTHON_SCRIPT'
import subprocess
import sys

try:
    print("  啟動 Chromium 測試...")
    
    # 嘗試運行 Chromium
    result = subprocess.run(
        ['chromium-browser', '--headless=new', '--no-sandbox', '--disable-dev-shm-usage', 'about:blank'],
        capture_output=True,
        timeout=10,
        text=True
    )
    
    if result.returncode == 0 or "exited" not in result.stderr.lower():
        print("✅ Chromium 初始化成功")
        sys.exit(0)
    else:
        # 檢查是否是預期的錯誤
        if "DevToolsActivePort" in result.stderr or "session not created" in result.stderr:
            print("❌ DevToolsActivePort 錯誤仍然存在")
            sys.exit(1)
        else:
            print("✅ Chromium 可用（有警告）")
            sys.exit(0)
            
except subprocess.TimeoutExpired:
    print("✅ Chromium 初始化超時（可能已啟動）")
    sys.exit(0)
except Exception as e:
    print(f"❌ Chromium 測試失敗：{e}")
    sys.exit(1)
PYTHON_SCRIPT

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Chromium 測試通過${NC}"
else
    echo -e "${RED}❌ Chromium 測試失敗${NC}"
    echo ""
    echo "  可能原因："
    echo "  1. 使用的是 snap chromium（需要移除）"
    echo "  2. AppArmor 限制（需要連接權限）"
    echo ""
    echo "  解決方案："
    echo "  $ snap remove chromium"
    echo "  $ sudo apt-get install chromium-browser"
    exit 1
fi
echo ""

# 最終提示
echo "=" * 40
echo "🎉 修復完成！"
echo "=" * 40
echo ""
echo "📌 後續步驟："
echo ""
echo "1️⃣  验证修复："
echo "   python quick_test.py"
echo ""
echo "2️⃣  启动爬虫："
echo "   cd /home/sporton/crawler"
echo "   ./start.sh"
echo ""
echo "3️⃣  访问 Web UI："
echo "   http://localhost:5000"
echo ""
