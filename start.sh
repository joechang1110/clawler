#!/bin/bash

echo "╔═══════════════════════════════════════════╗"
echo "║  🕷️  智能網頁爬蟲系統啟動腳本            ║"
echo "║  Smart Web Scraper System               ║"
echo "║  為 Linode 無 GUI 環境優化              ║"
echo "╚═══════════════════════════════════════════╝"
echo ""

# 切換到專案目錄
cd /home/sporton/crawler

# 檢查 Python3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 未安裝，請先安裝 Python3"
    exit 1
fi

echo "✅ Python3: $(python3 --version)"

# 檢查 Chromium
if command -v chromium-browser &> /dev/null; then
    echo "✅ Chromium: $(chromium-browser --version 2>&1 | head -1)"
elif command -v chromium &> /dev/null; then
    echo "✅ Chromium: $(chromium --version 2>&1 | head -1)"
else
    echo "⚠️  Chromium 未安裝"
    echo "   安裝方法: sudo apt-get install chromium-browser"
fi

# 檢查虛擬環境
if [ ! -d "venv" ]; then
    echo "📍 建立虛擬環境..."
    python3 -m venv venv
fi

# 啟動虛擬環境
source venv/bin/activate

# 檢查依賴套件
echo "📍 檢查依賴套件..."
pip install -r requirements.txt -q 2>/dev/null

# 創建必要目錄
mkdir -p data/exports

# 啟動服務
echo ""
echo "🚀 正在啟動服務..."
echo "📌 在 Linode 無 GUI 環境中運行"
echo ""

python app.py
