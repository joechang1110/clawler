# 🔧 DevToolsActivePort 錯誤 - 完整解決方案

## 錯誤信息
```
Message: session not created: DevToolsActivePort file doesn't exist
```

## 原因分析

此錯誤通常由以下原因引起：

1. ❌ **舊 Chromium 進程仍在運行**
   - 上次啟動未正確關閉
   - Selenium 無法獲得獨佔訪問權

2. ❌ **Chromium 配置目錄被鎖定**
   - `.config/chromium` 目錄存在鎖文件
   - 權限不足無法刪除

3. ❌ **/dev/shm 空間不足**
   - Linode 默認 /dev/shm 可能太小
   - Chromium 無法創建臨時文件

4. ❌ **磁盤空間不足**
   - 無可用空間創建臨時數據
   - 導致進程啟動失敗

5. ❌ **ChromeDriver 版本不匹配**
   - ChromeDriver 與 Chromium 版本不符
   - 導致通信失敗

---

## ✅ 快速修復 (按順序嘗試)

### 方案 1：使用修復腳本 (推薦)

```bash
cd /home/sporton/crawler
chmod +x fix_chromium.sh
./fix_chromium.sh
```

此腳本會自動執行以下步驟：
- ✅ 殺死所有舊 Chromium 進程
- ✅ 清理配置目錄
- ✅ 檢查磁盤和 /dev/shm 空間
- ✅ 驗證 Chromium 安裝
- ✅ 清理 Python 緩存

### 方案 2：手動修復 (如腳本不可用)

#### 2.1 殺死所有舊進程
```bash
pkill -9 chromium
pkill -9 chrome
sleep 2
```

#### 2.2 清理配置
```bash
rm -rf ~/.config/chromium
rm -rf ~/.cache/chromium
rm -rf /tmp/chrome*
```

#### 2.3 檢查 /dev/shm
```bash
# 檢查大小
df -h /dev/shm

# 如果 < 100M，增加大小：
sudo mount -o remount,size=512M /dev/shm

# 永久設置（編輯 /etc/fstab）：
# tmpfs /dev/shm tmpfs defaults,size=512M 0 0
```

#### 2.4 清理緩存
```bash
find /home/sporton/crawler -name __pycache__ -type d -exec rm -rf {} +
find /home/sporton/crawler -name "*.pyc" -type f -delete
```

#### 2.5 重新啟動
```bash
cd /home/sporton/crawler
source venv/bin/activate
python app.py
```

---

## 📊 根本原因排除

### 原因 1：舊進程未清理

**檢查：**
```bash
ps aux | grep chromium
ps aux | grep chrome
```

**修復：**
```bash
pkill -9 chromium
pkill -9 chrome-wrapped
```

### 原因 2：配置文件被鎖定

**檢查：**
```bash
ls -la ~/.config/chromium/
# 查看是否有 .LOCK 或 SingletonLock 文件
```

**修復：**
```bash
rm -rf ~/.config/chromium
# 或只刪除鎖文件：
rm -f ~/.config/chromium/Default/SingletonLock
rm -f ~/.config/chromium/*.lock
```

### 原因 3：/dev/shm 空間不足

**檢查：**
```bash
df -h /dev/shm
# 應該 > 100M

# 檢查使用情況：
du -sh /dev/shm/*
```

**修復：**
```bash
# 清理 /dev/shm
sudo rm -rf /dev/shm/*

# 增加大小：
sudo mount -o remount,size=512M /dev/shm

# 不重啟的永久修改：
# 編輯 /etc/fstab
# 找到 tmpfs /dev/shm 那行，改為：
# tmpfs /dev/shm tmpfs defaults,size=512M 0 0

# 然後在下次重啟時生效
```

### 原因 4：磁盤空間不足

**檢查：**
```bash
df -h /home/sporton/crawler
# 應該有至少 1GB 可用空間
```

**修復：**
```bash
# 清理舊 CSV 文件
rm -f /home/sporton/crawler/data/exports/*.csv

# 清理資料庫
rm -f /home/sporton/crawler/data/scraper.db

# 檢查其他大文件
du -sh /home/sporton/crawler/*
```

### 原因 5：ChromeDriver 版本不匹配

**檢查：**
```bash
# Chromium 版本
chromium-browser --version

# ChromeDriver 版本
cat ~/.wdm/drivers/chromedriver/linux64/*/chromedriver --version
```

**修復：**
```bash
# 清除舊版本
rm -rf ~/.wdm

# webdriver-manager 會自動下載新版本
source venv/bin/activate
python -c "from webdriver_manager.chrome import ChromeDriverManager; ChromeDriverManager().install()"
```

---

## 🚨 終極解決方案 (終級核選項)

如果以上所有方案都失敗，請執行此完整重置：

```bash
#!/bin/bash

echo "執行完整系統重置..."

# 1. 殺死所有 Python/Chromium 進程
pkill -9 python
pkill -9 chromium
sleep 3

# 2. 清理用戶數據
rm -rf ~/.config/chromium
rm -rf ~/.cache/chromium
rm -rf ~/.wdm
rm -rf /tmp/chrome*
rm -rf /tmp/.X*

# 3. 清理應用數據
cd /home/sporton/crawler
rm -rf __pycache__
find . -name "*.pyc" -delete
find . -name __pycache__ -type d -delete

# 4. 清理應用資料
rm -f data/scraper.db
rm -f data/exports/*.csv

# 5. 重建虛擬環境
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 6. 增加 /dev/shm（如果需要）
sudo mount -o remount,size=512M /dev/shm

echo "✅ 重置完成！"
echo "現在可以啟動："
echo "cd /home/sporton/crawler && ./start.sh"
```

---

## 📝 預防措施

### 1. 使用 User-Data-Dir

代碼已包含此項（自動設置臨時目錄）。

### 2. 設置環境變數

```bash
# 在啟動前設置
export TMPDIR=/var/tmp
export CHROME_TMPDIR=/var/tmp

# 然後啟動
./start.sh
```

### 3. 定期清理

```bash
# 每週清理一次
0 0 * * 0 pkill -9 chromium && rm -rf ~/.config/chromium

# 加入 crontab：
crontab -e
```

### 4. 監控進程

```bash
# 監看 Chromium 進程
watch -n 1 'ps aux | grep chromium'

# 監看 /dev/shm
watch -n 5 'df -h /dev/shm'
```

---

## 🆘 仍然無法解決？

請提供以下信息以便診斷：

```bash
# 收集信息腳本
echo "=== 系統信息 ===" > diagnostic.txt
chromium-browser --version >> diagnostic.txt
python3 --version >> diagnostic.txt
echo "" >> diagnostic.txt
echo "=== 磁盤空間 ===" >> diagnostic.txt
df -h /home/sporton/crawler >> diagnostic.txt
df -h /dev/shm >> diagnostic.txt
echo "" >> diagnostic.txt
echo "=== 進程 ===" >> diagnostic.txt
ps aux | grep chromium >> diagnostic.txt
echo "" >> diagnostic.txt
echo "=== 配置目錄 ===" >> diagnostic.txt
ls -la ~/.config/chromium/ 2>&1 | head -20 >> diagnostic.txt

cat diagnostic.txt
```

然後分享 `diagnostic.txt` 的內容以尋求幫助。

---

## 🔗 相關資源

- [Linode 無 GUI 設置](LINODE_SETUP.md)
- [快速開始](LINODE_QUICKSTART.md)
- [Chromium 啟動參數](https://peter.sh/experiments/chromium-command-line-switches/)

---

**最後更新：** 2026-02-20  
**版本：** DevToolsActivePort Fix v1.0
