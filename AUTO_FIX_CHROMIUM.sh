#!/bin/bash

###############################################################################
# 自動修復 Chromium snap 問題的腳本
# 選項 A：嘗試修復 snap 權限
# 選項 B：移除 snap，安裝 apt 版本（推薦）
###############################################################################

set -e

echo "🔧 Chromium snap 問題自動修復工具"
echo "======================================"
echo ""

# 顏色定義
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 檢查當前 Chromium 版本
echo -e "${BLUE}📋 正在檢查當前系統...${NC}"
echo ""

if command -v chromium-browser &> /dev/null; then
    CURRENT=$(chromium-browser --version 2>/dev/null || echo "apt version")
    echo -e "${GREEN}✅ 已安裝 apt chromium-browser${NC}"
    echo "   版本：$CURRENT"
    CHROMIUM_TYPE="apt"
elif snap list | grep -q chromium; then
    CURRENT=$(snap info chromium | grep "installed:" | awk '{print $2}')
    echo -e "${GREEN}✅ 已安裝 snap chromium${NC}"
    echo "   版本：$CURRENT"
    CHROMIUM_TYPE="snap"
else
    echo -e "${RED}❌ 未找到任何 Chromium 版本${NC}"
    CHROMIUM_TYPE="none"
fi

echo ""
echo "選擇修復方案："
echo "============="
echo "1️⃣  【推薦】移除 snap，安裝 apt 版本（最相容）"
echo "2️⃣  修復 snap 權限（保留 snap）"
echo "3️⃣  安裝 Google Chrome（最穩定）"
echo "0️⃣  只驗證，不修復"
echo ""

read -p "請選擇 (0-3): " CHOICE

case $CHOICE in
    1)
        echo ""
        echo -e "${BLUE}🔨 方案 A：移除 snap，安裝 apt 版本${NC}"
        echo "======================================"
        echo ""
        
        # 移除 snap
        if snap list | grep -q chromium; then
            echo "🗑️  移除 snap chromium..."
            sudo snap remove chromium || true
            echo -e "${GREEN}✅ snap chromium 已移除${NC}"
            sleep 1
        fi
        
        # 安裝 apt 版本
        echo ""
        echo "📥 安裝 apt chromium-browser..."
        sudo apt-get update > /dev/null 2>&1 || true
        sudo apt-get install -y chromium-browser > /dev/null 2>&1
        
        if chromium-browser --version &> /dev/null; then
            VERSION=$(chromium-browser --version)
            echo -e "${GREEN}✅ chromium-browser 已安裝${NC}"
            echo "   版本：$VERSION"
        else
            echo -e "${RED}❌ 安裝失敗${NC}"
            exit 1
        fi
        
        echo ""
        echo -e "${BLUE}🧪 正在驗證修復...${NC}"
        sleep 2
        
        # 啟動爬蟲
        echo ""
        echo -e "${YELLOW}⏳ 啟動爬蟲服務...${NC}"
        cd /home/sporton/crawler
        
        # 檢查虛環境
        if [ ! -d "venv" ]; then
            echo "📦 建立虛環境..."
            python3 -m venv venv
        fi
        
        source venv/bin/activate
        pip install -q -r requirements.txt 2>/dev/null || true
        
        # 運行測試
        python3 -c "
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import subprocess

print('🧪 正在測試 Chromium 初始化...')

try:
    options = Options()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    driver = webdriver.Chrome(options=options)
    print('✅ Chromium 初始化成功！')
    driver.quit()
except Exception as e:
    print(f'❌ 錯誤：{str(e)}')
    exit(1)
" 2>&1
        
        if [ $? -eq 0 ]; then
            echo ""
            echo -e "${GREEN}════════════════════════════════════${NC}"
            echo -e "${GREEN}✅ 修復成功！爬蟲已準備就緒${NC}"
            echo -e "${GREEN}════════════════════════════════════${NC}"
            echo ""
            echo "🚀 現在可以啟動爬蟲："
            echo "   cd /home/sporton/crawler"
            echo "   ./start.sh"
        else
            echo ""
            echo -e "${RED}⚠️  測試失敗，請檢查日誌${NC}"
        fi
        ;;
        
    2)
        echo ""
        echo -e "${BLUE}🔨 方案 B：修復 snap 權限${NC}"
        echo "======================================"
        echo ""
        
        if [ "$CHROMIUM_TYPE" != "snap" ]; then
            echo -e "${RED}❌ 未找到 snap chromium，無法修復${NC}"
            exit 1
        fi
        
        echo "🔗 添加必要的權限連接..."
        sudo snap connect chromium:dbus system:dbus 2>/dev/null || true
        sudo snap connect chromium:system-observe system:system-observe 2>/dev/null || true
        
        echo -e "${GREEN}✅ snap 權限已更新${NC}"
        
        echo ""
        echo -e "${BLUE}🧪 正在驗證修復...${NC}"
        sleep 2
        
        # 測試
        cd /home/sporton/crawler
        source venv/bin/activate
        
        python3 -c "
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument('--headless=new')
options.add_argument('--no-sandbox')

try:
    driver = webdriver.Chrome(options=options)
    print('✅ snap chromium 已修復！')
    driver.quit()
except Exception as e:
    print(f'❌ snap 仍有問題：{str(e)}')
" 2>&1
        
        echo ""
        echo "💡 如果仍然失敗，建議使用選項 1（apt 版本）"
        ;;
        
    3)
        echo ""
        echo -e "${BLUE}🔨 方案 C：安裝 Google Chrome（官方）${NC}"
        echo "======================================"
        echo ""
        
        echo "📥 設置 Google Chrome 源..."
        curl https://dl.google.com/linux/linux_signing_key.pub 2>/dev/null | sudo apt-key add - 2>/dev/null
        sudo add-apt-repository "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" 2>/dev/null || true
        
        echo "📥 安裝 Google Chrome..."
        sudo apt-get update > /dev/null 2>&1
        sudo apt-get install -y google-chrome-stable > /dev/null 2>&1
        
        if google-chrome-stable --version &> /dev/null; then
            VERSION=$(google-chrome-stable --version)
            echo -e "${GREEN}✅ Google Chrome 已安裝${NC}"
            echo "   版本：$VERSION"
        else
            echo -e "${RED}❌ 安裝失敗${NC}"
            exit 1
        fi
        
        echo ""
        echo -e "${YELLOW}⏳ 啟動爬蟲服務...${NC}"
        cd /home/sporton/crawler && ./start.sh
        ;;
        
    0)
        echo ""
        echo -e "${BLUE}📊 系統信息${NC}"
        echo "=============="
        echo ""
        echo "Chromium 類型：$CHROMIUM_TYPE"
        echo "版本：$CURRENT"
        
        if [ "$CHROMIUM_TYPE" = "snap" ]; then
            echo ""
            echo -e "${YELLOW}⚠️  當前系統使用 snap 版本${NC}"
            echo "建議：執行此腳本並選擇選項 1 或 2"
        elif [ "$CHROMIUM_TYPE" = "apt" ]; then
            echo ""
            echo -e "${GREEN}✅ 系統已安裝 apt chromium-browser${NC}"
            echo "爬蟲應該可以正常運行"
        fi
        ;;
        
    *)
        echo -e "${RED}❌ 無效選擇${NC}"
        exit 1
        ;;
esac

echo ""
echo "🎉 操作完成！"
echo ""
