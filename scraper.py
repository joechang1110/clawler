from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import re
import time
import csv
import os
from pathlib import Path
from database import add_product, update_task_status, update_task_count, update_task_csv

# 禁用 webdriver_manager 的日志
os.environ['WDM_LOG'] = '0'
os.environ['WDM_PRINT_FIRST_LINE'] = '0'

class SmartScraper:
    """智能網頁爬蟲 - 自動識別產品結構"""
    
    def __init__(self, task_id, url, max_pages=10):
        self.task_id = task_id
        self.url = url
        self.max_pages = max_pages
        self.driver = None
        self.products_data = []
        
    def setup_driver(self):
        """設定 Chrome Driver - 適用於 Linode 無 GUI 環境"""
        import tempfile
        import time
        
        chrome_options = Options()
        
        # 無頭模式 (必須)
        chrome_options.add_argument('--headless=new')  # 新的無頭模式
        
        # 沙盒禁用 (Linode 服務器需要)
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-setuid-sandbox')
        
        # GPU 禁用 (提高穩定性)
        chrome_options.add_argument('--disable-gpu')
        
        # 記憶體優化 (Linode 伺服器環境)
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--disable-images')
        
        # 修復 snap 和 DevToolsActivePort 錯誤
        chrome_options.add_argument('--disable-crash-reporter')
        chrome_options.add_argument('--disable-breakpad')
        chrome_options.add_argument('--no-first-run')
        chrome_options.add_argument('--no-default-browser-check')
        
        # 顯示配置
        chrome_options.add_argument('--window-size=1920,1080')
        
        # User-Agent (仿瀏覽器)
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # 設置臨時目錄 (避免 /dev/shm 問題)
        temp_dir = tempfile.mkdtemp()
        chrome_options.add_argument(f'--user-data-dir={temp_dir}')
        
        # 優先順序：snap > apt > snap-browser > apt-browser
        chromium_paths = [
            '/snap/bin/chromium',           # ← snap 原生優先 (避免 AppArmor 問題)
            '/usr/bin/chromium',            # apt 安裝的
            '/usr/bin/chromium-browser',    # apt 別名
            '/opt/google/chrome/google-chrome',
            '/usr/bin/google-chrome-stable',
        ]
        
        chromium_executable = None
        for chromium_path in chromium_paths:
            if Path(chromium_path).exists():
                chromium_executable = chromium_path
                chrome_options.binary_location = chromium_path
                print(f"📝 使用 Chromium: {chromium_path}")
                break
        
        if not chromium_executable:
            raise Exception("❌ Chromium 未找到\n   請執行: sudo apt-get install chromium-browser\n   或 snap install chromium")
        
        try:
            print(f"📍 啟動 Chrome Driver...")
            self.driver = webdriver.Chrome(options=chrome_options)
            print(f"✅ Chrome Driver 已啟動")
            return
        except Exception as e:
            error_msg = str(e)
            print(f"❌ Chrome Driver 啟動失敗")
            
            if "Chrome instance exited" in error_msg:
                print("   原因：Chromium 進程退出（可能是 snap 權限問題）")
                print("   解決方案：")
                print("   1. 確保使用 snap 原生版本")
                print("   2. 運行：snap connect chromium:dbus system:dbus")
                print("   3. 或使用 apt 版本：sudo apt-get install chromium-browser")
            elif "DevToolsActivePort" in error_msg:
                print("   原因：DevToolsActivePort 文件問題")
                print("   解決方案：")
                print("   1. 殺死舊進程：pkill -9 chromium")
                print("   2. 清理配置：rm -rf ~/.config/chromium ~/.cache/chromium")
            
            print(f"\n詳細錯誤：{error_msg[:200]}")
            raise
        
    def close_driver(self):
        """關閉 Driver"""
        if self.driver:
            self.driver.quit()
            print("✅ Chrome Driver 已關閉")
    
    def wait_for_page_load(self):
        """等待頁面載入 - 使用 WebDriverWait 和 explicit waits"""
        try:
            # 首先確保 body 元素存在
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # 嘗試多種等待策略（優先順序）
            selectors = [
                "img[data-src*='product']",  # 懶載入圖片
                "img[src*='product']",       # 直接圖片
                ".product",                   # class 名稱
                "[class*='product']",        # 通用 product class
                "article",                    # article 元素
                ".card"                       # card 元素
            ]
            
            for selector in selectors:
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    print(f"✅ 頁面已載入 (選擇器: {selector})")
                    return True
                except:
                    continue
            
            # 如果都失敗，等待基本元素
            print("⚠️  未找到特定選擇器，等待基本頁面載入...")
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            print("✅ 頁面已載入 (基本元素)")
            return True
            
        except Exception as e:
            print(f"⚠️  頁面載入超時: {e}")
            return False
    
    def scroll_page(self):
        """滾動頁面以載入懶載入內容（優化版）"""
        print("  滾動頁面以載入所有內容...")
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        scroll_attempts = 0
        max_scrolls = 5
        no_change_count = 0
        
        while scroll_attempts < max_scrolls:
            # 滾動到底部
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)  # 等待圖片和內容載入
            
            # 檢查新高度
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            
            if new_height == last_height:
                no_change_count += 1
                # 如果連續兩次高度不變，就停止滾動
                if no_change_count >= 2:
                    print(f"    高度不變已達 {no_change_count} 次，停止滾動")
                    break
            else:
                no_change_count = 0  # 重置計數
            
            last_height = new_height
            scroll_attempts += 1
            print(f"    滾動進度: {scroll_attempts}/{max_scrolls}")
    
    def identify_product_containers(self, soup):
        """智能識別產品容器"""
        print("  分析網頁結構，識別產品容器...")
        
        # 策略 1: 透過圖片找產品
        product_images = soup.select('img[data-src*="product"], img[src*="product"], img[alt*="product"]')
        if product_images:
            containers = []
            for img in product_images:
                parent = (img.find_parent('article') or 
                         img.find_parent('li') or 
                         img.find_parent('div', class_=re.compile(r'product|card|item', re.I)))
                if parent and parent not in containers:
                    containers.append(parent)
            
            if containers:
                print(f"  ✅ 策略 1 成功: 找到 {len(containers)} 個產品容器 (透過圖片)")
                return containers
        
        # 策略 2: 透過 class 名稱找產品
        class_patterns = [
            re.compile(r'product', re.I),
            re.compile(r'item', re.I),
            re.compile(r'card', re.I),
            re.compile(r'listing', re.I)
        ]
        
        for pattern in class_patterns:
            containers = soup.find_all(['article', 'div', 'li'], class_=pattern)
            if len(containers) >= 3:  # 至少要找到 3 個才算成功
                print(f"  ✅ 策略 2 成功: 找到 {len(containers)} 個產品容器 (透過 class: {pattern.pattern})")
                return containers
        
        # 策略 3: 尋找重複的 HTML 結構
        print("  ⚠️  使用策略 3: 分析重複結構...")
        all_divs = soup.find_all('div')
        # 簡化版：找出包含價格符號的 div
        potential_containers = []
        for div in all_divs:
            text = div.get_text()
            if re.search(r'\$[\d,]+\.?\d*', text):  # 包含價格
                potential_containers.append(div)
        
        if potential_containers:
            print(f"  ✅ 策略 3 成功: 找到 {len(potential_containers)} 個可能的產品容器")
            return potential_containers[:50]  # 限制最多 50 個
        
        print("  ❌ 無法識別產品容器")
        return []
    
    def extract_product_data(self, product_element):
        """從產品元素中提取資料"""
        data = {}
        
        # 提取 SKU
        text = product_element.get_text(" ", strip=True) if product_element else ""
        if not text:
            text = ""
        sku_match = re.search(r'SKU[:\s]*([A-Za-z0-9\-]+)', text, re.IGNORECASE)
        if sku_match:
            data['sku'] = sku_match.group(1)
        else:
            # 嘗試其他可能的 ID 格式
            id_match = re.search(r'(?:Item|Model|Part)[#:\s]*([A-Za-z0-9\-]+)', text, re.IGNORECASE)
            if id_match:
                data['sku'] = id_match.group(1)
            else:
                data['sku'] = "未找到 SKU"
        
        # 提取產品名稱
        title_tag = (product_element.find(['h1', 'h2', 'h3', 'h4', 'h5'], class_=re.compile(r'title|name|heading', re.I)) or
                    product_element.find('a', class_=re.compile(r'title|name', re.I)) or
                    product_element.find('a', href=re.compile(r'/[a-z0-9-]+/?$')))
        
        data['name'] = title_tag.get_text(strip=True) if title_tag else "未找到名稱"
        
        # 提取價格
        price_patterns = [
            r'\$[\d,]+\.\d{2}',  # $XX.XX
            r'USD?\s*[\d,]+\.\d{2}',  # USD XX.XX
            r'[\d,]+\.\d{2}\s*(?:USD?|\$)',  # XX.XX USD
            r'NT\$\s*[\d,]+',  # NT$XXX (台幣)
        ]
        
        price_text = None
        for pattern in price_patterns:
            price_match = re.search(pattern, text)
            if price_match:
                price_text = price_match.group(0)
                break
        
        data['price'] = price_text if price_text else "未標示價格"
        
        # 提取 URL
        link = product_element.find('a', href=True)
        if link:
            href = link.get('href')
            if href:  # 檢查 href 不是 None
                href = str(href).strip()  # 轉換為字符串並清除空白
                if href.startswith('http'):
                    data['url'] = href
                elif href.startswith('/'):
                    from urllib.parse import urljoin
                    data['url'] = urljoin(self.url, href) if self.url else ""
                else:
                    data['url'] = ""
            else:
                data['url'] = ""
        else:
            data['url'] = ""
        
        # 提取圖片 URL
        img = product_element.find('img')
        if img:
            img_url = img.get('data-src') or img.get('src')
            data['image_url'] = img_url if img_url else ""
        else:
            data['image_url'] = ""
        
        return data
    
    def find_next_page_button(self):
        """尋找下一頁按鈕 - 優化版"""
        try:
            # 策略 1: CSS 選擇器（優先，更可靠）
            css_selectors = [
                "a.mz-btn.mz-btn-page:not(.disabled)",  # 特定網站
                "a.next:not(.disabled)",                  # 通用 next
                "a.pagination-next:not(.disabled)",       # 分頁 next
                "[class*='next'][class*='page']:not(.disabled)",  # 複合 class
                "button.next:not(.disabled)",             # button 元素
            ]
            
            for selector in css_selectors:
                try:
                    buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for btn in buttons:
                        try:
                            # 檢查按鈕是否可見和可用
                            if btn.is_displayed() and btn.is_enabled():
                                text = btn.text.strip()
                                # 尋找常見的「下一頁」標記
                                if any(marker in text for marker in ['›', '>', 'next', 'Next', 'NEXT', '下一頁', '次へ']):
                                    print(f"    找到下一頁按鈕 (CSS: {selector}, 文字: {text})")
                                    return btn
                        except:
                            continue
                except:
                    continue
            
            # 策略 2: XPath 尋找包含特定文字的按鈕
            next_text_patterns = ['›', '>', 'next', 'Next', '下一頁']
            
            for text_pattern in next_text_patterns:
                try:
                    buttons = self.driver.find_elements(
                        By.XPATH, 
                        f"//a[contains(., '{text_pattern}')][@class and not(contains(@class, 'disabled'))]"
                    )
                    if buttons:
                        for btn in buttons:
                            if btn.is_displayed() and btn.is_enabled():
                                print(f"    找到下一頁按鈕 (文字: {text_pattern})")
                                return btn
                except:
                    continue
            
            return None
            
        except Exception as e:
            print(f"  ⚠️  尋找下一頁按鈕時發生錯誤: {e}")
            return None
    
    def scrape(self):
        """執行爬取"""
        try:
            print(f"\n{'='*60}")
            print(f"🚀 開始爬取任務 #{self.task_id}")
            print(f"📍 目標網址: {self.url}")
            print(f"{'='*60}\n")
            
            update_task_status(self.task_id, 'running')
            
            # 設定 Driver
            self.setup_driver()
            self.driver.get(self.url)
            
            # 等待頁面載入
            if not self.wait_for_page_load():
                raise Exception("頁面載入失敗")
            
            current_page = 1
            
            while True:
                if current_page > self.max_pages:
                    print(f"\n⏸  已達到最大抓取頁數 ({self.max_pages} 頁)")
                    break
                
                print(f"\n📄 處理第 {current_page} 頁...")
                
                # 滾動頁面
                self.scroll_page()
                
                # 取得 HTML 並解析
                page_source = self.driver.page_source
                soup = BeautifulSoup(page_source, 'html.parser')
                
                # 識別產品容器
                product_containers = self.identify_product_containers(soup)
                
                if not product_containers:
                    print("  ❌ 無法識別產品，跳過此頁")
                    break
                
                print(f"  找到 {len(product_containers)} 個產品")
                
                # 提取產品資料
                for idx, product in enumerate(product_containers, 1):
                    try:
                        data = self.extract_product_data(product)
                        self.products_data.append(data)
                        add_product(self.task_id, data)
                        
                        if idx % 10 == 0:
                            print(f"    已處理 {idx}/{len(product_containers)} 個產品...")
                    except Exception as e:
                        print(f"    ⚠️  提取產品 {idx} 時發生錯誤: {e}")
                
                # 更新產品數量
                update_task_count(self.task_id, len(self.products_data))
                
                # 尋找下一頁
                next_button = self.find_next_page_button()
                
                if next_button:
                    print("  ➡️  點擊下一頁...")
                    try:
                        # 確保按鈕在視圖中
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView({block: 'center'});",
                            next_button
                        )
                        time.sleep(1)  # 等待滾動完成
                        
                        # 使用 JavaScript 點擊（更穩定）
                        self.driver.execute_script("arguments[0].click();", next_button)
                        
                        # 等待新頁面載入
                        time.sleep(4)
                        current_page += 1
                    except Exception as e:
                        print(f"  ⚠️  點擊下一頁失敗: {e}")
                        break
                else:
                    print("  ✅ 已到達最後一頁")
                    break
            
            # 關閉 Driver
            self.close_driver()
            
            # 匯出 CSV
            csv_filename = self.export_csv()
            update_task_csv(self.task_id, csv_filename)
            
            # 更新任務狀態
            update_task_status(self.task_id, 'completed')
            
            print(f"\n{'='*60}")
            print(f"✅ 爬取完成！")
            print(f"📊 總共抓取了 {len(self.products_data)} 個產品")
            print(f"💾 CSV 已儲存: {csv_filename}")
            print(f"{'='*60}\n")
            
            return True
            
        except Exception as e:
            print(f"\n❌ 爬取失敗: {e}")
            import traceback
            traceback.print_exc()
            
            if self.driver:
                self.close_driver()
            
            update_task_status(self.task_id, 'failed', str(e))
            return False
    
    def export_csv(self):
        """匯出 CSV 檔案"""
        from datetime import datetime
        
        if not self.products_data:
            return None
        
        # 產生檔案名稱
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"task_{self.task_id}_{timestamp}.csv"
        filepath = Path(__file__).parent / 'data' / 'exports' / filename
        
        # 寫入 CSV
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as csvfile:
            fieldnames = ['sku', 'name', 'price', 'url', 'image_url']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames, extrasaction='ignore')
            
            writer.writeheader()
            writer.writerows(self.products_data)
        
        print(f"✅ CSV 已匯出: {filepath}")
        return filename

def run_scraper(task_id, url, max_pages=10):
    """執行爬蟲（供 Flask 呼叫）"""
    scraper = SmartScraper(task_id, url, max_pages)
    return scraper.scrape()
