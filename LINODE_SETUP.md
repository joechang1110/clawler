# 🕷️ Linode 無 GUI 環境配置指南

本文檔提供在 Linode 無圖形介面服務器上部署爬蟲系統的完整說明。

## 前置需求

### 1. 安裝 Chromium 瀏覽器

```bash
sudo apt-get update
sudo apt-get install -y chromium-browser
```

驗證安裝：
```bash
chromium-browser --version
```

### 2. 安裝虛擬顯示伺服器 (可選但建議)

在無 GUI 環境中，Xvfb 可以提供虛擬顯示：

```bash
sudo apt-get install -y xvfb
```

驗證安裝：
```bash
which Xvfb
```

### 3. 安裝 Python 依賴套件

```bash
cd /home/sporton/crawler
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 啟動方式

### 方法 A：直接啟動 (推薦用於無 GUI 伺服器)

這個方法使用改進的 `setup_driver()` 方法，全面支持無 GUI 環境：

```bash
cd /home/sporton/crawler
chmod +x start.sh
./start.sh
```

或直接執行：

```bash
cd /home/sporton/crawler
source venv/bin/activate
python app.py
```

**優點：**
- ✅ 內建無 GUI 支持
- ✅ 自動設置沙箱與記憶體優化
- ✅ 簡單快速

### 方法 B：使用 xvfb-run (備選)

如果直接啟動失敗，可以使用虛擬顯示：

```bash
cd /home/sporton/crawler
source venv/bin/activate
xvfb-run -a python app.py
```

**說明：**
- `xvfb-run` 提供虛擬 X 伺服器
- `-a` 自動指派顯示編號
- 適合某些需要顯示驅動的情況

### 方法 C：後台運行

在 tmux 或 screen 中運行：

```bash
# 使用 tmux
tmux new-session -d -s crawler ./start.sh

# 查看日誌
tmux attach-session -t crawler
```

或使用 nohup：

```bash
cd /home/sporton/crawler
nohup ./start.sh > crawler.log 2>&1 &
```

## Chromium 配置參數

系統已自動設置以下參數以支持無 GUI 環境：

| 參數 | 用途 |
|------|------|
| `--headless=new` | 新型無頭模式（推薦） |
| `--no-sandbox` | 禁用沙箱（Linode 需要） |
| `--disable-dev-shm-usage` | 解決記憶體問題 |
| `--disable-gpu` | 禁用 GPU |
| `--disable-images` | 加速載入（可選） |
| `--disable-extensions` | 禁用擴展（加速） |

## 故障排除

### 問題 1：ChromeDriver 版本不匹配

**症狀：** 啟動時卡頓或錯誤

**解決方案：**
```bash
# 清除舊的 ChromeDriver
rm -rf ~/.wdm

# webdriver-manager 會自動下載匹配版本
source venv/bin/activate
python -c "from webdriver_manager.chrome import ChromeDriverManager; ChromeDriverManager().install()"
```

### 問題 2：共享記憶體不足

**症狀：** `[1104:1104:0220/...] Check failed: usable_size > 0`

**解決方案：** 系統已設置 `--disable-dev-shm-usage`，如果仍有問題：

```bash
# 增加 /dev/shm 大小
sudo mount -o remount,size=2G /dev/shm

# 或直接跳過使用 /dev/shm
export TMPDIR=/var/tmp
./start.sh
```

### 問題 3：Chromium 找不到

**症狀：** `chromium-browser: not found`

**解決方案：**
```bash
# 檢查安裝
which chromium-browser
apt list --installed | grep chromium

# 重新安裝
sudo apt-get remove -y chromium*
sudo apt-get install -y chromium-browser
```

### 問題 4：顯示驅動錯誤

**症狀：** `Cannot open display` 或相關錯誤

**解決方案：**

方案 1 - 使用 xvfb-run：
```bash
xvfb-run -a python app.py
```

方案 2 - 設置虛擬顯示：
```bash
export DISPLAY=:99
Xvfb :99 -screen 0 1024x768x24 &
./start.sh
```

## 效能優化

### 1. 限制資源使用

編輯 `scraper.py` 中的選項：

```python
chrome_options.add_argument('--memory-pressure-off')
chrome_options.add_argument('--disable-background-networking')
chrome_options.add_argument('--disable-breakpad')
```

### 2. 設置爬取超時

在 `app.py` 中調整：

```python
# 減少最大頁數
max_pages = request.form.get('max_pages', 5)  # 改為 5

# 增加超時時間
timeout = 30  # 秒
```

### 3. 監控系統資源

```bash
# 監看記憶體使用
free -h

# 監看 CPU 使用
top

# 檢查磁盤空間
df -h
```

## 部署到生產環境

### 使用 Systemd 服務

創建 `/etc/systemd/system/crawler.service`：

```ini
[Unit]
Description=Smart Web Scraper
After=network.target

[Service]
Type=simple
User=sporton
WorkingDirectory=/home/sporton/crawler
ExecStart=/home/sporton/crawler/venv/bin/python /home/sporton/crawler/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

啟動服務：

```bash
sudo systemctl daemon-reload
sudo systemctl start crawler
sudo systemctl enable crawler
sudo systemctl status crawler
```

查看日誌：

```bash
sudo journalctl -u crawler -f
```

### 使用反向代理 (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 系統需求

### 最低配置
- **CPU:**  1 核心
- **記憶體:** 512 MB (建議 1 GB)
- **磁盤:** 50 GB (用於 Chromium 和資料)
- **網絡:** 穩定連接

### 推薦配置
- **CPU:** 2+ 核心
- **記憶體:** 2 GB+
- **磁盤:** 100 GB+

## 監控和日誌

### 啟用詳細日誌

編輯 `app.py`：

```python
app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
```

### 查看爬蟲日誌

```bash
# 即時尾隨
tail -f crawler.log

# 查看最後 100 行
tail -100 crawler.log

# 搜索錯誤
grep "Error\|Failed" crawler.log
```

## 常見指令

```bash
# 查看進程
ps aux | grep python

# 殺死進程
kill -9 <PID>

# 查看埠占用
lsof -i :5000

# 重啟服務
sudo systemctl restart crawler

# 清空資料庫
rm /home/sporton/crawler/data/scraper.db

# 清空 CSV
rm /home/sporton/crawler/data/exports/*.csv
```

## 聯絡支持

如遇到問題，請檢查：

1. ✅ Chromium 是否已正確安裝
2. ✅ Python 依賴套件是否已安裝
3. ✅ 磁盤和記憶體是否充足
4. ✅ 網絡連接是否穩定
5. ✅ 防火牆設置是否允許 5000 埠

---

**最後更新：** 2026-02-20  
**版本：** v1.0-Linode
