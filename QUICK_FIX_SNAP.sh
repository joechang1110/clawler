#!/bin/bash

# 🔧 快速修復 Chromium snap 問題

echo "╔════════════════════════════════════════════╗"
echo "║  🔧 Chromium snap 快速修復               ║"
echo "╚════════════════════════════════════════════╝"
echo ""

echo "✅ GitHub Copilot 建議的快速修復："
echo ""

echo "步驟 1：優化 snap Chromium 權限"
echo "   snap connect chromium:dbus system:dbus"
echo "   snap connect chromium:system-observe system:system-observe"
echo ""

echo "步驟 2：測試爬蟲"
echo "   cd /home/sporton/crawler"
echo "   ./test_chromium.sh"
echo ""

echo "步驟 3：如果仍有問題，使用 apt 版本"
echo "   sudo apt-get remove chromium"
echo "   sudo apt-get install chromium-browser"
echo ""

echo "步驟 4：啟動爬蟲"
echo "   ./start.sh"
echo ""

echo "═══════════════════════════════════════════"
echo ""
echo "💡 CodeAssistant 最佳實踐："
echo ""
echo "如果 snap 無法工作，最簡單的解決方案是使用 apt 版本："
echo ""
echo "1. 完全移除 snap chromium："
echo "   snap remove chromium"
echo ""
echo "2. 安裝 apt 版本："
echo "   sudo apt-get update"
echo "   sudo apt-get install chromium-browser"
echo ""
echo "3. 驗證安裝："
echo "   chromium-browser --version"
echo ""
echo "4. 啟動爬蟲:"
echo "   cd /home/sporton/crawler"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
