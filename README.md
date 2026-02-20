# 🕷️ 智能網頁爬蟲系統 v1.0

## 功能特色

✅ **智能識別** - 自動分析網頁結構，識別產品容器與資訊  
✅ **多頁爬取** - 自動尋找並點擊「下一頁」按鈕，抓取多頁資料  
✅ **背景執行** - 任務在背景執行，不阻塞網頁操作  
✅ **CSV 匯出** - 自動產生 CSV 檔案，可直接下載使用  
✅ **資料管理** - SQLite 資料庫儲存任務與產品資訊  

## 系統架構

```
📁 /home/sporton/crawler/
├── app.py                 # Flask 主程式
├── scraper.py             # 智能爬蟲引擎
├── database.py            # 資料庫模型
├── requirements.txt       # Python 依賴套件
├── templates/             # HTML 模板
│   ├── index.html         # 首頁（輸入表單）
│   ├── tasks.html         # 任務列表
│   └── result.html        # 結果頁面
├── static/
│   └── style.css          # CSS 樣式
└── data/
    ├── scraper.db         # SQLite 資料庫
    └── exports/           # CSV 匯出目錄
```

## 安裝步驟

### 1. 安裝 Python 依賴套件

```bash
cd /home/sporton/crawler
pip install -r requirements.txt
```

### 2. 確認 Chrome 瀏覽器已安裝

```bash
google-chrome --version
```

如未安裝，請執行：

```bash
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
sudo apt-get -f install
```

### 3. 啟動服務

```bash
python3 app.py
```

服務將在 `http://localhost:5000` 啟動

## 使用方式

### 1. 新增爬取任務

1. 開啟瀏覽器，前往 `http://localhost:5000`
2. 輸入目標網址（產品列表頁面）
3. 設定最大抓取頁數（建議 10-30 頁）
4. 點擊「開始爬取」按鈕

### 2. 查看任務進度

- 任務建立後會自動跳轉到任務詳情頁面
- 頁面會每 3 秒自動更新抓取進度
- 任務完成後會顯示「下載 CSV」按鈕

### 3. 下載 CSV 檔案

- 點擊「下載 CSV 檔案」按鈕
- 檔案會以 `task_{id}_{timestamp}.csv` 命名
- CSV 包含以下欄位：
  - **SKU**: 產品編號
  - **name**: 商品名稱
  - **price**: 單價
  - **url**: 產品連結
  - **image_url**: 圖片連結

## 技術堆疊

- **Web 框架**: Flask 3.0
- **網頁爬蟲**: Selenium + BeautifulSoup
- **資料庫**: SQLite3
- **瀏覽器驅動**: ChromeDriver (自動管理)
- **前端**: HTML5 + CSS3

## API 端點

| 端點 | 方法 | 說明 |
|------|------|------|
| `/` | GET | 首頁 - 輸入表單 |
| `/submit` | POST | 提交爬取任務 |
| `/tasks` | GET | 任務列表 |
| `/task/<id>` | GET | 任務詳情 |
| `/task/<id>/status` | GET | 取得任務狀態 (AJAX) |
| `/download/<id>` | GET | 下載 CSV 檔案 |
| `/health` | GET | 健康檢查 |

## 智能識別策略

系統採用多重策略自動識別產品容器：

### 策略 1: 透過圖片識別
- 尋找包含 `product` 關鍵字的圖片
- 向上查找父元素（article, li, div）

### 策略 2: 透過 Class 名稱
- 搜尋包含 `product`, `item`, `card`, `listing` 的元素
- 至少需找到 3 個才算成功

### 策略 3: 分析重複結構
- 尋找包含價格符號的元素
- 識別重複的 HTML 結構模式

## 資料提取規則

### SKU / 產品編號
- 尋找 `SKU:`, `Item:`, `Model:`, `Part#` 等關鍵字
- 正則表達式匹配：`[A-Za-z0-9\-]+`

### 商品名稱
- 優先尋找 `h1-h5` 標題標籤
- 含有 `title`, `name`, `heading` class 的元素
- 備用：第一個連結的文字

### 價格
- 美元格式：`$XX.XX`
- 台幣格式：`NT$XXX`
- USD 格式：`USD XX.XX`

### URL 與圖片
- 自動處理相對路徑與絕對路徑
- 支援 `data-src` 懶載入圖片

## 系統限制

- 預設最大抓取頁數：100 頁
- 每頁最多處理：50 個產品容器（策略 3）
- 頁面載入超時：20 秒
- 任務狀態更新頻率：3 秒

## 故障排除

### Chrome Driver 錯誤

如果出現 `ChromeDriver` 相關錯誤：

```bash
pip install --upgrade webdriver-manager
```

### 無法識別產品

檢查目標網站是否：
- 使用 JavaScript 動態載入內容（已支援）
- 需要登入才能查看（目前不支援）
- 有反爬蟲機制（需調整 User-Agent）

### 資料庫錯誤

重新初始化資料庫：

```bash
rm data/scraper.db
python3 app.py
```

## 安全建議

⚠️ **使用注意事項**：

1. 遵守目標網站的 `robots.txt` 規範
2. 避免頻繁爬取造成伺服器負擔
3. 不要爬取受版權保護的內容
4. 僅供個人研究與學習使用

## 版本歷史

- **v1.0** (2026-02-19)
  - 初版發布
  - 智能網頁結構識別
  - 多頁爬取支援
  - CSV 匯出功能

## 授權條款

MIT License

## 聯絡資訊

開發者：Buddy (OpenClaw AI Assistant)  
專案位置：`/home/sporton/scarb/`  
