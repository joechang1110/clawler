#!/bin/bash

# 🛠️ Linode DevToolsActivePort 錯誤修復腳本

echo "╔════════════════════════════════════════════╗"
echo "║  🔧 DevToolsActivePort 錯誤修復          ║"
echo "╚════════════════════════════════════════════╝"
echo ""

# 步驟 1：殺死所有舊 Chromium 進程
echo "📍 步驟 1：清理舊進程..."
pkill -9 chromium 2>/dev/null || true
pkill -9 chrome 2>/dev/null || true
sleep 2
echo "✅ 舊進程已清理"

# 步驟 2：清理 Chromium 配置目錄
echo ""
echo "📍 步驟 2：清理 Chromium 配置..."
rm -rf ~/.config/chromium 2>/dev/null || true
rm -rf ~/.cache/chromium 2>/dev/null || true
rm -rf /tmp/chrome* 2>/dev/null || true
rm -rf /tmp/.X* 2>/dev/null || true
echo "✅ Chromium 配置已清理"

# 步驟 3：檢查磁盤空間
echo ""
echo "📍 步驟 3：檢查磁盤空間..."
DISK_USAGE=$(df /home/sporton/crawler | tail -1 | awk '{print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 90 ]; then
    echo "⚠️  警告！磁盤使用率: ${DISK_USAGE}%"
    echo "   建議清理舊 CSV 和資料庫"
else
    echo "✅ 磁盤空間充足 (使用率: ${DISK_USAGE}%)"
fi

# 步驟 4：檢查 /dev/shm
echo ""
echo "📍 步驟 4：檢查 /dev/shm..."
SHM_SIZE=$(df /dev/shm | tail -1 | awk '{print $2}')
if [ -z "$SHM_SIZE" ] || [ "$SHM_SIZE" -lt 100000 ]; then
    echo "⚠️  /dev/shm 過小（< 100M）"
    echo "   解決方案："
    echo "   sudo mount -o remount,size=512M /dev/shm"
else
    echo "✅ /dev/shm 大小充足 ($((SHM_SIZE / 1024))M)"
fi

# 步驟 5：驗證 Chromium
echo ""
echo "📍 步驟 5：驗證 Chromium..."
if chromium-browser --version &>/dev/null; then
    CHROMIUM_VERSION=$(chromium-browser --version 2>&1 | head -1)
    echo "✅ Chromium 可用: $CHROMIUM_VERSION"
else
    echo "❌ Chromium 未找到"
    echo "   請執行：sudo apt-get install chromium-browser"
    exit 1
fi

# 步驟 6：清理 Python 快取
echo ""
echo "📍 步驟 6：清理 Python 緩存..."
find /home/sporton/crawler -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
find /home/sporton/crawler -type f -name "*.pyc" -delete 2>/dev/null || true
echo "✅ Python 緩存已清理"

# 步驟 7：檢查 webdriver-manager 緩存
echo ""
echo "📍 步驟 7：檢查 ChromeDriver 緩存..."
if [ -d ~/.wdm ]; then
    DRIVER_COUNT=$(find ~/.wdm -name "chromedriver" 2>/dev/null | wc -l)
    if [ "$DRIVER_COUNT" -gt 0 ]; then
        echo "✅ ChromeDriver 已緩存 ($DRIVER_COUNT 個版本)"
    else
        echo "⚠️  ChromeDriver 緩存空的，首次啟動會下載"
    fi
else
    echo "📝 首次啟動，webdriver-manager 會下載 ChromeDriver"
fi

# 步驟 8：推薦環境變數
echo ""
echo "📍 步驟 8：優化建議..."
echo ""
echo "🔧 建議設置以下環境變數："
echo "   export TMPDIR=/var/tmp"
echo "   export CHROME_TMPDIR=/var/tmp"
echo ""

# 完成
echo "╔════════════════════════════════════════════╗"
echo "║  ✅ 修復完成！                           ║"
echo "╚════════════════════════════════════════════╝"
echo ""
echo "現在可以啟動服務："
echo "  cd /home/sporton/crawler && ./start.sh"
echo ""
echo "如果仍有問題，請運行："
echo "  sudo mount -o remount,size=512M /dev/shm"
