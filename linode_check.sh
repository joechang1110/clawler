#!/bin/bash
echo "🔍 Linode 系統檢查..."
echo ""

echo "✅ Python:"
python3 --version

echo ""
echo "✅ Chromium:"
chromium-browser --version 2>&1 | head -1 || echo "⚠️  未安裝"

echo ""
echo "✅ 磁盤空間:"
df -h /home/sporton/crawler | tail -1

echo ""
echo "✅ 可用記憶體:"
free -h | grep "^Mem"

echo ""
echo "✅ 虛擬環境:"
if [ -d "venv" ]; then
    echo "   已存在"
else
    echo "   需要建立"
fi

echo ""
echo "✅ 依賴套件:"
source venv/bin/activate 2>/dev/null || python3 -m venv venv
pip list | grep -E "Flask|selenium|beautifulsoup" || echo "需要安裝"

echo ""
echo "✅ 資料庫:"
if [ -d "data" ]; then
    echo "   目錄已存在"
else
    echo "   將自動建立"
fi

echo ""
echo "🎉 檢查完成！"
