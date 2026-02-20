# 🚀 Chrome instance exited - 快速修復指南

## ⚡ 最快解決方案（3 步驟，5 分鐘）

### 方案 1：使用一鍵修復腳本 ⭐⭐⭐ 推薦

```bash
cd /home/sporton/crawler
chmod +x AUTO_FIX_ONECLICK.sh
./AUTO_FIX_ONECLICK.sh
```

該腳本會自動：
- ✅ 移除 snap chromium
- ✅ 安裝 apt chromium-browser
- ✅ 驗證安裝成功
- ✅ 準備啟動爬蟲

完成後直接輸入：
```bash
./start.sh
```

---

## 🔧 手動修復（如果腳本失敗）

### 步驟 1：移除 snap chromium

```bash
snap remove chromium
```

### 步驟 2：安裝 apt 版本

```bash
sudo apt-get update
sudo apt-get install chromium-browser
```

### 步驟 3：驗證

```bash
chromium-browser --version
```

應該看到版本號，例如：`Chromium 120.0.6099.129`

### 步驟 4：啟動爬蟲

```bash
cd /home/sporton/crawler
./start.sh
```

---

## 🎯 如果仍有問題

### 檢查 snap 是否真的移除

```bash
snap list
# 輸出中應該沒有 chromium
```

### 檢查 apt 版本是否正確安裝

```bash
which chromium-browser
# 應該輸出：/usr/bin/chromium-browser

chromium-browser --version
# 應該輸出版本號
```

### 清理所有 chromium 緩存

```bash
pkill -9 chromium 2>/dev/null || true
rm -rf ~/.config/chromium ~/.cache/chromium ~/.local/share/chromium
```

### 完整重新安裝

```bash
# 完全卸載
sudo apt-get remove --purge chromium-browser
snap remove chromium 2>/dev/null || true

# 重新安裝
sudo apt-get update
sudo apt-get install chromium-browser

# 驗證
chromium-browser --version
```

---

## 📊 多個修復工具

| 工具 | 用途 | 使用方式 |
|------|------|---------|
| **AUTO_FIX_ONECLICK.sh** | 一鍵自動修復 | `./AUTO_FIX_ONECLICK.sh` ⭐ 推薦 |
| **AUTO_FIX_CHROMIUM.sh** | 交互式菜單 | `./AUTO_FIX_CHROMIUM.sh` |
| **CHROMIUM_SNAP_ISSUE_ANALYSIS.md** | 詳細分析文檔 | 參考技術細節 |
| **FIX_SNAP_PERMISSIONS.md** | snap 權限指南 | 如果要保留 snap |
| **FIX_DEVTOOLS_ERROR.md** | DevTools 錯誤指南 | 其他相關錯誤 |

---

## ✅ 驗證修復成功

修復後，測試爬蟲是否正常：

```bash
cd /home/sporton/crawler
source venv/bin/activate
python test_db.py
```

應該看到：
```
✅ 資料庫已初始化
✅ 已建立測試任務  
✅ 資料庫測試完成！
```

然後啟動 Web 服務：
```bash
./start.sh
```

應該看到：
```
 * Running on http://127.0.0.1:5000
 * Debug mode: off
```

---

## 🔍 問題根因

**為什麼 snap 版本會出錯？**
- snap chromium 運行在沙盒中
- AppArmor 安全策略阻止 D-Bus 訪問
- 導致 Chromium 進程啟動後立即退出

**為什麼 apt 版本可以工作？**
- apt chromium-browser 不受沙盒限制
- 可以直接訪問系統資源
- Selenium 可以正常通信

---

## 🛠️ 代碼已自動適配

`scraper.py` 已自動檢測所有版本：

```python
chromium_paths = [
    '/snap/bin/chromium',              # snap 原生（如果存在）
    '/usr/bin/chromium',               # apt 版本 ✅
    '/usr/bin/chromium-browser',       # apt 別名
    '/opt/google/chrome/google-chrome', # Google Chrome
    '/usr/bin/google-chrome-stable',   # Google Chrome alt
]
```

只要您修復 Chromium，爬蟲會自動使用正確版本。

---

## 🎉 下一步

1. ✅ 執行 `./AUTO_FIX_ONECLICK.sh`
2. ✅ 看到「修復完成！」消息
3. ✅ 運行 `./start.sh`
4. ✅ 訪問 http://localhost:5000

即可開始使用爬蟲！🎊

---

**最後更新：** 2026-02-20  
**優先級：** 🔴 重要 - 阻止爬蟲運行  
**預計耗時：** 5 分鐘
