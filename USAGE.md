# 📖 使用指南

## 快速開始

### 方法一：使用啟動腳本（推薦）

```bash
cd /home/sporton/crawler
./start.sh
```

### 方法二：手動啟動

```bash
cd /home/sporton/crawler
pip3 install -r requirements.txt
python3 app.py
```

服務啟動後，開啟瀏覽器前往：`http://localhost:5000`

---

## 完整操作流程

### 步驟 1：新增爬取任務

1. 開啟首頁 `http://localhost:5000`
2. 在「目標網址」欄位輸入產品列表頁面網址
   - 範例：`https://prowireandcable.com/shop-all-wire-by-the-foot/`
3. 設定「最大抓取頁數」（建議 10-30 頁）
4. 點擊「🚀 開始爬取」按鈕

### 步驟 2：監控任務進度

- 系統會自動跳轉到任務詳情頁面
- 顯示「🔄 執行中」狀態
- 每 3 秒自動更新已抓取的產品數量
- 等待任務完成（顯示「✅ 完成」）

### 步驟 3：查看結果

任務完成後，頁面會顯示：

- ✅ 總抓取產品數量
- 📦 前 50 筆產品預覽（含 SKU、名稱、價格）
- 💾 下載 CSV 檔案按鈕

### 步驟 4：下載 CSV

1. 點擊「💾 下載 CSV 檔案」按鈕
2. CSV 檔案包含完整產品資訊：
   - **sku**: 產品編號
   - **name**: 商品名稱
   - **price**: 單價
   - **url**: 產品連結
   - **image_url**: 圖片連結

---

## 任務管理

### 查看所有任務

點擊導航列的「任務列表」，可以查看：

- 所有歷史任務
- 任務狀態（等待中/執行中/完成/失敗）
- 產品數量
- 建立時間
- 操作按鈕（查看、下載CSV）

### 任務狀態說明

| 狀態 | 圖示 | 說明 |
|-----|------|------|
| **等待中** | ⏳ | 任務已建立，等待執行 |
| **執行中** | 🔄 | 正在爬取資料中 |
| **完成** | ✅ | 成功完成，可下載 CSV |
| **失敗** | ❌ | 執行失敗，查看錯誤訊息 |

---

## 支援的網站類型

### ✅ 已測試支援

1. **電商平台**
   - Amazon 產品列表
   - eBay 搜尋結果
   - 自營電商網站

2. **製造商網站**
   - ProWire and Cable
   - Belden Wire & Cable
   - 其他 B2B 產品目錄

3. **分類廣告**
   - Craigslist 列表
   - 露天拍賣
   - Yahoo 拍賣

### ⚠️ 可能不支援

- 需要登入才能查看的網站
- 使用 React/Vue 單頁應用（SPA）且無 SSR 的網站
- 有強力反爬蟲機制的網站（驗證碼、頻率限制）

---

## 常見問題 (FAQ)

### Q1: 無法識別產品怎麼辦？

**A**: 系統使用多重策略識別產品，如果全部失敗：

1. 檢查網址是否為產品列表頁面（而非單一產品頁）
2. 網站可能使用非標準的 HTML 結構
3. 嘗試使用網站的「分類」或「搜尋」頁面
4. 查看任務詳情頁面的錯誤訊息

### Q2: 為什麼有些產品沒有 SKU？

**A**: 系統會嘗試以下方式識別 SKU：

- 尋找「SKU:」關鍵字
- 尋找「Item:」、「Model:」、「Part#」
- 如果都找不到，會顯示「未找到 SKU」

### Q3: 為什麼有些價格是「未標示價格」？

**A**: 可能的原因：

- 產品確實沒有顯示價格（需聯絡報價）
- 價格格式不符合常見模式（$XX.XX, NT$XXX）
- 價格由 JavaScript 動態載入（需要額外時間）

### Q4: 可以爬取多少頁？

**A**: 

- 預設最大頁數：10 頁
- 可在表單中調整至 100 頁
- 建議根據網站大小調整（10-30 頁較適當）
- 頁數過多會增加執行時間與資源消耗

### Q5: CSV 檔案儲存在哪裡？

**A**: 

- 位置：`/home/sporton/crawler/data/exports/`
- 命名格式：`task_{任務ID}_{時間戳}.csv`
- 範例：`task_5_20260219_140530.csv`

### Q6: 如何清理舊資料？

**A**: 

```bash
# 清理 CSV 檔案（保留資料庫）
rm /home/sporton/crawler/data/exports/*.csv

# 完全重置（刪除資料庫與 CSV）
rm /home/sporton/crawler/data/scraper.db
rm /home/sporton/crawler/data/exports/*.csv
```

### Q7: 可以同時執行多個任務嗎？

**A**: 

- 可以！系統支援多任務並行
- 每個任務在獨立的背景執行緒中執行
- 建議不要同時執行超過 3 個任務（避免資源競爭）

### Q8: 任務失敗怎麼辦？

**A**: 

1. 查看任務詳情頁面的「錯誤訊息」
2. 常見錯誤：
   - `頁面載入失敗`: 網址錯誤或網站無法訪問
   - `無法識別產品`: 網頁結構不符合預期
   - `ChromeDriver 錯誤`: 需要更新 webdriver-manager
3. 可以重新建立相同任務再試一次

---

## 效能調校

### 提升爬取速度

1. **減少最大頁數**：只抓取需要的頁數
2. **避免尖峰時段**：選擇網站流量較低的時段
3. **關閉無頭模式**：修改 `scraper.py` 中的 `--headless` 參數（除錯用）

### 降低資源消耗

1. **限制並行任務數**：一次最多 2-3 個任務
2. **定期清理資料**：刪除不需要的 CSV 檔案
3. **縮短頁面等待時間**：修改 `scraper.py` 中的 `time.sleep()` 參數

---

## 進階使用

### API 整合

系統提供 RESTful API，可用於自動化：

```python
import requests

# 建立任務
response = requests.post('http://localhost:5000/submit', data={
    'url': 'https://example.com/products',
    'max_pages': 10
})

# 查詢任務狀態
task_id = 1
status = requests.get(f'http://localhost:5000/task/{task_id}/status').json()
print(status)

# 下載 CSV
csv_url = f'http://localhost:5000/download/{task_id}'
```

### 客製化爬蟲規則

如需針對特定網站客製化，可修改 `scraper.py`：

1. **修改產品容器識別邏輯**：`identify_product_containers()`
2. **調整資料提取規則**：`extract_product_data()`
3. **自訂下一頁按鈕選擇器**：`find_next_page_button()`

---

## 技術支援

如遇到問題，請檢查：

1. **系統日誌**：終端機輸出的詳細日誌
2. **資料庫內容**：使用 SQLite 工具查看 `data/scraper.db`
3. **CSV 檔案**：確認匯出的資料格式是否正確

需要協助，請提供：
- 目標網址
- 錯誤訊息截圖
- 系統日誌輸出

---

**祝您使用愉快！ 🎉**
