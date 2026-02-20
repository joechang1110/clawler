# 🚀 Linode 快速開始 - 5 分鐘設置指南

您的爬蟲系統已針對 Linode **無 GUI 環境**特別優化！

## ⚡ 快速開始 (複製貼上)

### 第 1 步：安裝 Chromium (一次性)

```bash
sudo apt-get update && sudo apt-get install -y chromium-browser
```

驗證：
```bash
chromium-browser --version
```

預期輸出：`Chromium 145.0.xxxx`

### 第 2 步：啟動爬蟲系統

```bash
cd /home/sporton/crawler
chmod +x start.sh
./start.sh
```

您應該看到：
```
✅ Python3: Python 3.x.x
✅ Chromium: Chromium 145.0.xxxx
🚀 正在啟動服務...
 * Running on http://0.0.0.0:5000
```

### 第 3 步：訪問系統

在您的瀏覽器中打開：
```
http://your-linode-ip:5000
```

## 📋 系統特性

✅ **已針對無 GUI 優化**
- 無需 Xvfb 或虛擬顯示
- 自動沙箱禁用
- 記憶體優化設置

✅ **一鍵啟動**
- 自動檢查依賴
- 自動建立虛擬環境
- 自動安裝套件

✅ **Linode 友好**
- 低資源消耗
- 穩定的後台運行
- 適合生產環境

## 🛑 如果啟動失敗

### 問題：「找不到 Chromium」

**解決方案：**
```bash
# 驗證 Chromium 路徑
which chromium-browser

# 如果輸出為空，重新安裝
sudo apt-get remove chromium-browser
sudo apt-get install chromium-browser
```

### 問題：「埠 5000 已被使用」

**解決方案：**
```bash
# 查找占用埠的進程
lsof -i :5000

# 殺死進程（用實際 PID 替換 XXXX）
kill -9 XXXX

# 或更改埠（編輯 app.py）
# 搜索 app.run(... port=5000 ...) 改為其他埠
```

### 問題：「記憶體不足」

**解決方案：**
```bash
# 檢查可用記憶體
free -h

# 如果 < 512MB，增加爬取頁數限制
# 在網頁界面中設置最大 5-10 頁
```

## 📚 完整文檔

詳細的配置和故障排除說明請見：
📄 [LINODE_SETUP.md](LINODE_SETUP.md)

## 🔧 有用的命令

```bash
# 查看日誌 (即時)
tail -f /home/sporton/crawler/data/logs/*.log

# 停止爬蟲
pkill -f "python.*app.py"

# 查看系統資源
top

# 清理舊資料
rm /home/sporton/crawler/data/*.csv
rm /home/sporton/crawler/data/scraper.db
```

## ✅ 檢查清單

啟動前驗證：

- [ ] Chromium 已安裝：`chromium-browser --version`
- [ ] 網絡連接正常：`ping 8.8.8.8`
- [ ] 磁盤有 1GB+ 空間：`df -h`
- [ ] 記憶體有 512MB+ 可用：`free -h`
- [ ] 可以 SSH 遠程訪問

## 🐛 偵錯模式

啟用詳細輸出以排除問題：

編輯 `app.py` 最後一行，改為：

```python
app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
```

然後重新啟動以看到詳細日誌。

## 💡 效能建議

針對 Linode 1GB 記憶體的建議設置：

在爬取時：
- **最大頁數：** 5-10 頁
- **同時任務：** 1 個
- **頁面等待：** 5-10 秒

在更強大的機器上可以增加這些值。

## 🆘 需要幫助？

1. 檢查 [LINODE_SETUP.md](LINODE_SETUP.md) 的完整故障排除
2. 查看日誌：`docker logs crawler` (如使用容器)
3. 驗證配置：`python test_db.py`

---

**提示：** 如果使用 Systemd 服務以進行生產部署，請參閱 LINODE_SETUP.md 中的「部署到生產環境」部分。

祝您使用愉快！ 🎉
