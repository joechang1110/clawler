#!/bin/bash

# 🔧 修復 Chromium snap 權限問題

echo "╔════════════════════════════════════════════╗"
echo "║  🔧 修復 Chromium snap 權限              ║"
echo "╚════════════════════════════════════════════╝"
echo ""

echo "📍 問題診斷："
echo "  Chromium snap 版本有 AppArmor 限制"
echo ""

echo "📍 解決方案 1：使用 snap 原生版本（推薦）"
echo ""

# 檢查 snap 版本
if [ -f /snap/bin/chromium ]; then
    echo "✅ 找到 snap 原生 Chromium"
    echo "   路徑: /snap/bin/chromium"
    echo ""
    echo "編輯 scraper.py，修改此行："
    echo "  chromium_paths = ["
    echo "      '/snap/bin/chromium',      # ← 移到最前面"
    echo "      '/usr/bin/chromium-browser',"
    echo "      '/usr/bin/chromium',"
    echo "  ]"
    echo ""
fi

echo "📍 解決方案 2：添加 snap 權限"
echo ""
echo "運行以下命令："
echo ""
echo "  snap connect chromium:dbus system:dbus"
echo "  snap connect chromium:system-observe system:system-observe"
echo "  snap connect chromium:network-manager system:network-manager"
echo ""

echo "📍 解決方案 3：禁用 D-Bus（最簡單）"
echo ""
echo "在 scraper.py 添加此參數："
echo "  chrome_options.add_argument('--no-first-run')"
echo "  chrome_options.add_argument('--no-default-browser-check')"
echo ""

echo "╔════════════════════════════════════════════╗"
echo "║  建議：使用解決方案 1 (snap 原生版本)    ║"
echo "╚════════════════════════════════════════════╝"
