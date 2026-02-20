from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re
import time
import csv
import os
from pathlib import Path
from database import add_product, update_task_status, update_task_count, update_task_csv

os.environ['WDM_LOG'] = '0'
os.environ['WDM_PRINT_FIRST_LINE'] = '0'

PLATFORM_SHOPWARE    = 'shopware'
PLATFORM_WOOCOMMERCE = 'woocommerce'
PLATFORM_SHOPIFY     = 'shopify'
PLATFORM_MAGENTO     = 'magento'
PLATFORM_PRESTASHOP  = 'prestashop'
PLATFORM_BIGCOMMERCE = 'bigcommerce'
PLATFORM_SAP_HYBRIS  = 'sap_hybris'   # SAP Commerce Cloud / Hybris (e.g. belimo.com)
PLATFORM_GENERIC     = 'generic'


class SmartScraper:
    def __init__(self, task_id, url, max_pages=10):
        self.task_id = task_id
        self.url = url
        self.max_pages = max_pages
        self.driver = None
        self.products_data = []
        self.platform = PLATFORM_GENERIC
        self.base_url = self._get_base_url(url)

    @staticmethod
    def _get_base_url(url):
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}"

    # ─── Driver ────────────────────────────────────────────────
    def setup_driver(self):
        import tempfile
        chrome_options = Options()
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-setuid-sandbox')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--disable-images')
        chrome_options.add_argument('--disable-crash-reporter')
        chrome_options.add_argument('--disable-breakpad')
        chrome_options.add_argument('--no-first-run')
        chrome_options.add_argument('--no-default-browser-check')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        temp_dir = tempfile.mkdtemp()
        chrome_options.add_argument(f'--user-data-dir={temp_dir}')

        chromium_paths = [
            '/usr/bin/google-chrome-stable',
            '/usr/bin/google-chrome',
            '/opt/google/chrome/google-chrome',
            '/usr/bin/chromium',
            '/usr/bin/chromium-browser',
            '/snap/bin/chromium',
        ]
        chromium_executable = None
        for path in chromium_paths:
            if Path(path).exists():
                chromium_executable = path
                chrome_options.binary_location = path
                print(f"📝 使用瀏覽器: {path}")
                break

        if not chromium_executable:
            raise Exception("❌ 未找到瀏覽器\n   請執行: sudo apt-get install google-chrome-stable")

        print("📍 啟動 Chrome Driver...")
        self.driver = webdriver.Chrome(options=chrome_options)
        print("✅ Chrome Driver 已啟動")

    def close_driver(self):
        if self.driver:
            self.driver.quit()
            print("✅ Chrome Driver 已關閉")

    # ─── 平台偵測 ───────────────────────────────────────────────
    def detect_platform(self, soup, page_source):
        html_lower = page_source.lower()

        if (soup.find('meta', {'name': 'generator', 'content': re.compile(r'shopware', re.I)})
                or 'shopware' in html_lower
                or soup.find(class_=re.compile(r'product-box|product-listing', re.I))):
            self.platform = PLATFORM_SHOPWARE
        elif ('cdn.shopify.com' in html_lower or 'shopify.com' in html_lower
                or 'Shopify.theme' in page_source
                or soup.find(class_=re.compile(r'shopify-section', re.I))):
            self.platform = PLATFORM_SHOPIFY
        elif (soup.find('meta', {'name': 'generator', 'content': re.compile(r'woocommerce', re.I)})
                or soup.find(class_=re.compile(r'woocommerce', re.I))
                or 'woocommerce' in html_lower):
            self.platform = PLATFORM_WOOCOMMERCE
        elif ('acceleratorcms' in html_lower or 'hybris' in html_lower
                or 'SAP Commerce' in page_source
                or soup.find(class_=re.compile(r'product-lister|product-list-item|search-result-product', re.I))
                or re.search(r'/shop/[a-z]{2}_[A-Z]{2}/', self.url)):
            self.platform = PLATFORM_SAP_HYBRIS
        elif ('mage/cookies' in html_lower or 'x-magento' in html_lower
                or soup.find(class_=re.compile(r'catalog-product|mage-', re.I))):
            self.platform = PLATFORM_MAGENTO
        elif (soup.find('meta', {'name': 'generator', 'content': re.compile(r'prestashop', re.I)})
                or 'prestashop' in html_lower
                or soup.find(id=re.compile(r'product_list|products-grid', re.I))):
            self.platform = PLATFORM_PRESTASHOP
        elif ('bigcommerce' in html_lower
                or soup.find(class_=re.compile(r'productGrid|product-grid', re.I))):
            self.platform = PLATFORM_BIGCOMMERCE
        else:
            self.platform = PLATFORM_GENERIC

        print(f"  🏷  偵測到平台: {self.platform.upper()}")

    # ─── 頁面等待 ───────────────────────────────────────────────
    def wait_for_page_load(self):
        try:
            WebDriverWait(self.driver, 20).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            platform_selectors = {
                PLATFORM_SHOPWARE:    ['.product-box', '.product-listing', '.product-name'],
                PLATFORM_SHOPIFY:     ['.product-card', '.product-item', '.grid__item'],
                PLATFORM_WOOCOMMERCE: ['.products .product', '.product_type_simple'],
                PLATFORM_MAGENTO:     ['.product-item', '.product-item-info'],
                PLATFORM_PRESTASHOP:  ['.product_list', '.product-miniature'],
                PLATFORM_BIGCOMMERCE: ['.productGrid', '.product-item'],
                PLATFORM_SAP_HYBRIS:  ['div.search-result-product', '.product-lister__item',
                                       '.product-lister-item', '.product-list-item',
                                       '.product-item'],
                PLATFORM_GENERIC:     [
                    "img[data-src*='product']", ".product",
                    "[class*='product']", "article", ".card"
                ],
            }
            for sel in platform_selectors.get(self.platform, platform_selectors[PLATFORM_GENERIC]):
                try:
                    WebDriverWait(self.driver, 8).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, sel))
                    )
                    print(f"✅ 頁面已載入 ({sel})")
                    return True
                except:
                    continue
            print("✅ 頁面已載入 (基本)")
            return True
        except Exception as e:
            print(f"⚠️  頁面載入超時: {e}")
            return False

    def scroll_page(self):
        print("  滾動頁面...")
        last_height = self.driver.execute_script("return document.body.scrollHeight")
        no_change = 0
        for i in range(8):
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                no_change += 1
                if no_change >= 2:
                    break
            else:
                no_change = 0
                last_height = new_height
            print(f"    滾動 {i+1}/8，高度: {new_height}px")

    # ─── 容器識別 ───────────────────────────────────────────────
    def identify_product_containers(self, soup):
        print(f"  識別產品容器 [{self.platform.upper()}]...")

        platform_map = {
            PLATFORM_SHOPWARE: [
                '.product-box', '.cms-product-box', '[class*="product-box"]',
                '.product-listing .product-item', 'article[class*="product"]',
            ],
            PLATFORM_SHOPIFY: [
                '.product-card', '.product-item', '.grid-product',
                '.grid__item', '[class*="product-card"]',
            ],
            PLATFORM_WOOCOMMERCE: [
                'li.product', '.products .product', '[class*="woocommerce"] li.product',
            ],
            PLATFORM_MAGENTO: [
                '.product-item', 'li.item.product', '.products .item',
            ],
            PLATFORM_PRESTASHOP: [
                '.product-miniature', '.js-product-miniature',
                '.ajax_block_product', 'article.product-miniature',
            ],
            PLATFORM_BIGCOMMERCE: [
                '.productGrid .product', '.product-item', '[class*="productCard"]',
            ],
            PLATFORM_SAP_HYBRIS: [
                'div.search-result-product',
                '.product-lister__item', 'li.product-lister__item',
                '.product-lister-item', '[class*="product-lister-item"]',
                'li[class*="product-item"]', '.product-list li',
                '[class*="product-lister"] li', '[class*="product-lister"] > div',
                '[class*="productLister"] li', '[class*="product-grid"] li',
                '[class*="product-grid"] > div', '[class*="product-list"] > li',
                '[class*="product-list"] > div', '[class*="product__item"]',
                '[class*="product-card"]', '.lister__item',
                '[class*="lister-item"]', 'ul[class*="list"] > li',
            ],
        }

        for sel in platform_map.get(self.platform, []):
            containers = soup.select(sel)
            if containers:
                print(f"  ✅ {len(containers)} 個容器 ({sel})")
                return containers

        # 通用 fallback
        print("  ⚠️  通用策略...")

        # A: 圖片往上找
        imgs = soup.select(
            'img[data-src*="product"], img[src*="product"],'
            'img[data-src*="/catalog/"], img[src*="/catalog/"]'
        )
        if imgs:
            containers = []
            for img in imgs:
                parent = (img.find_parent('article') or img.find_parent('li') or
                          img.find_parent('div', class_=re.compile(r'product|card|item|listing', re.I)))
                if parent and parent not in containers:
                    containers.append(parent)
            if containers:
                print(f"  ✅ 通用 A: {len(containers)} 個 (圖片往上)")
                return containers

        # B: class 名稱
        for pattern in [re.compile(r'product', re.I), re.compile(r'item', re.I),
                        re.compile(r'card', re.I)]:
            containers = soup.find_all(['article', 'div', 'li'], class_=pattern)
            if len(containers) >= 3:
                print(f"  ✅ 通用 B: {len(containers)} 個 (class: {pattern.pattern})")
                return containers

        # C: 價格符號（多幣別）—— 只取「恰好有一個價格」的最小容器（葉節點）
        price_re = re.compile(r'[\$€£¥₩₹][\d,]+|[\d,]+\s*(?:USD|EUR|GBP|JPY|TWD)', re.I)
        leaf_candidates = []
        all_with_price = []
        for d in soup.find_all(['div', 'li', 'article']):
            text = d.get_text()
            matches = price_re.findall(text)
            if len(matches) == 1:
                leaf_candidates.append(d)
            elif len(matches) > 1:
                all_with_price.append(d)
        if len(leaf_candidates) >= 2:
            print(f"  ✅ 通用 C: {len(leaf_candidates)} 個 (單一價格葉節點)")
            return leaf_candidates[:80]
        # fallback: 含多個價格的容器，取最小的（text 最短）
        if all_with_price:
            all_with_price.sort(key=lambda el: len(el.get_text()))
            # 只保留有名稱特徵的小容器
            small = [el for el in all_with_price if len(el.get_text()) < 800]
            if len(small) >= 2:
                print(f"  ✅ 通用 C(small): {len(small)} 個 (含價格)")
                return small[:80]

        print("  ❌ 無法識別產品容器")
        return []

    # ─── 資料提取 ───────────────────────────────────────────────
    def _extract_sku(self, element, text):
        # 1. itemprop="sku"
        el = element.find(attrs={'itemprop': 'sku'})
        if el:
            val = el.get_text(strip=True) or el.get('content', '')
            if val:
                return val

        # 2. 常見 class / data
        for sel in ['[class*="product-number"]', '[class*="ordernumber"]',
                    '[class*="product-code"]', '[class*="sku"]',
                    '[class*="reference"]', '[data-sku]', '[data-product-id]',
                    '[data-product-code]', '[data-code]']:
            el = element.select_one(sel)
            if el:
                val = (el.get_text(strip=True) or el.get('data-sku')
                       or el.get('data-product-id') or el.get('data-product-code')
                       or el.get('data-code', ''))
                if val:
                    return val.strip()

        # 3. 文字正則
        m = re.search(
            r'(?:Product\s*number|SKU|Article\s*(?:No\.?|Number)|'
            r'Art\.?\s*(?:No\.?|Nr\.?)|Ref(?:erence)?|Model|Part\s*No\.?)'
            r'[:\s#]*([A-Za-z0-9][\w\-\.\/]{2,30})',
            text, re.IGNORECASE
        )
        if m:
            return m.group(1).strip()

        # 4. SAP/Hybris: 從連結 URL 的 ?code= 參數提取產品編號
        from urllib.parse import urlparse, parse_qs, unquote
        for a in element.find_all('a', href=True):
            href = str(a.get('href', ''))
            qs = parse_qs(urlparse(href).query, keep_blank_values=True)
            if 'code' in qs:
                code = unquote(qs['code'][0]).strip()
                if code:
                    return code

        return "未找到 SKU"

    def _extract_name(self, element):
        # 平台專用
        platform_sels = {
            PLATFORM_SHOPWARE:    ['.product-name', 'a.product-name', '[class*="product-name"]', '[itemprop="name"]'],
            PLATFORM_WOOCOMMERCE: ['.woocommerce-loop-product__title', 'h2.product-title'],
            PLATFORM_SHOPIFY:     ['.product-card__title', '.grid-product__title', '[class*="product__title"]'],
            PLATFORM_MAGENTO:     ['.product-item-name a', '.product-item-link'],
            PLATFORM_PRESTASHOP:  ['.product-title a', 'h3.product-title a'],
            PLATFORM_BIGCOMMERCE: ['.card-title a', '[class*="productCard-title"]'],
            PLATFORM_SAP_HYBRIS:  ['h2', 'h3', '.product-lister-item__name',
                                   '[class*="product-lister"] a',
                                   '.product-name a', 'a[class*="product-name"]',
                                   'h2 a', 'h3 a'],
        }
        for sel in platform_sels.get(self.platform, []):
            el = element.select_one(sel)
            if el:
                txt = el.get_text(strip=True)
                if txt:
                    return txt

        # 通用：heading > a > aria-label
        for tag in ['h1', 'h2', 'h3', 'h4']:
            el = element.find(tag)
            if el:
                txt = el.get_text(strip=True)
                if txt:
                    return txt

        a = element.find('a', class_=re.compile(r'title|name|product', re.I))
        if a:
            return a.get_text(strip=True)

        for el in element.find_all(attrs={'aria-label': True}):
            label = el.get('aria-label', '').strip()
            if label:
                return label

        return "未找到名稱"

    def _extract_price(self, element, text):
        # 1. itemprop
        el = element.select_one('[itemprop="price"]')
        if el:
            val = el.get('content') or el.get_text(strip=True)
            if val:
                currency_el = element.select_one('[itemprop="priceCurrency"]')
                currency = currency_el.get('content', '') if currency_el else ''
                return f"{currency} {val}".strip() if currency else val

        # 2. 平台專用
        platform_sels = {
            PLATFORM_SHOPWARE: [
                '.product-price .price-unit-content .price-unit-gross',
                '.product-price .price-unit-content',
                '[class*="unit-price-gross"]',
                '.product-price',
            ],
            PLATFORM_WOOCOMMERCE: [
                '.price ins .amount', '.price .woocommerce-Price-amount', '.price .amount',
            ],
            PLATFORM_SHOPIFY: [
                '.product-price__price', '.price__regular', '[class*="product-price"]',
            ],
            PLATFORM_MAGENTO: [
                '.price-box .price', '.price-wrapper .price',
            ],
            PLATFORM_PRESTASHOP: [
                '.price', '.product-price',
            ],
            PLATFORM_BIGCOMMERCE: [
                '.price--main', '[class*="price--"]',
            ],
            PLATFORM_SAP_HYBRIS: [
                '.column-price', '.product-lister-item__price',
                '[class*="product-price"]', '.price', '[class*="price"]',
            ],
        }
        # SAP/Hybris: 處理 "List Price: $X" 格式，去掉前綴
        if self.platform == PLATFORM_SAP_HYBRIS:
            m = re.search(r'List\s*Price[:\s]*([\$€£¥₩₹][\d,]+\.?\d*)', text, re.IGNORECASE)
            if m:
                return m.group(1).strip()
        for sel in platform_sels.get(self.platform, []):
            el = element.select_one(sel)
            if el:
                txt = el.get_text(strip=True)
                if txt:
                    return txt

        # 3. 通用正則（多幣別）
        for pattern in [
            r'€\s*[\d,]+\.?\d*', r'\$[\d,]+\.?\d*', r'£\s*[\d,]+\.?\d*',
            r'¥\s*[\d,]+', r'₩\s*[\d,]+', r'NT\$\s*[\d,]+',
            r'[\d,]+\.\d{2}\s*(?:EUR|USD|GBP)',
        ]:
            m = re.search(pattern, text)
            if m:
                return m.group(0).strip()

        return "未標示價格"

    def extract_product_data(self, product_element):
        text = product_element.get_text(" ", strip=True)
        data = {
            'sku':       self._extract_sku(product_element, text),
            'name':      self._extract_name(product_element),
            'price':     self._extract_price(product_element, text),
        }

        link = product_element.find('a', href=True)
        if link:
            href = str(link.get('href', '')).strip()
            if href.startswith('http'):
                data['url'] = href
            elif href.startswith('/'):
                data['url'] = urljoin(self.base_url, href)
            else:
                data['url'] = href
        else:
            data['url'] = ''

        img = product_element.find('img')
        data['image_url'] = (img.get('data-src') or img.get('src') or '') if img else ''

        return data

    # ─── 分頁 ───────────────────────────────────────────────────
    def find_next_page_button(self):
        try:
            platform_selectors = {
                PLATFORM_SHOPWARE: [
                    'a.pagination-next', 'a[class*="pagination-next"]',
                    '.pagination a[aria-label*="Next"]', 'a[rel="next"]',
                ],
                PLATFORM_SHOPIFY: [
                    '[class*="pagination__next"]', 'a[aria-label="Next"]',
                    '.pagination .next a',
                ],
                PLATFORM_WOOCOMMERCE: [
                    'a.next.page-numbers', '.woocommerce-pagination .next',
                ],
                PLATFORM_MAGENTO: [
                    '.pages-item-next a', 'a.action.next',
                ],
                PLATFORM_PRESTASHOP: [
                    '#pagination_next a', 'a[rel="next"]', '.pagination .next a',
                ],
                PLATFORM_BIGCOMMERCE: [
                    'a[data-page="next"]', '.pagination-item--next a',
                ],
                PLATFORM_SAP_HYBRIS: [
                    '.pagination__next a', 'a[class*="pagination__next"]',
                    '.pager__next a', '[class*="pager-next"] a',
                    'a[rel="next"]',
                ],
            }
            for sel in platform_selectors.get(self.platform, []):
                try:
                    els = self.driver.find_elements(By.CSS_SELECTOR, sel)
                    for el in els:
                        if el.is_displayed() and el.is_enabled():
                            print(f"    下一頁 (平台: {sel})")
                            return el
                except:
                    continue

            generic_css = [
                "a.next:not(.disabled)", "a.pagination-next:not(.disabled)",
                "[class*='next'][class*='page']:not(.disabled)",
                "button.next:not(.disabled)", "a[rel='next']",
                "[aria-label='Next page']", "[aria-label='Next']",
            ]
            for sel in generic_css:
                try:
                    els = self.driver.find_elements(By.CSS_SELECTOR, sel)
                    for el in els:
                        if el.is_displayed() and el.is_enabled():
                            print(f"    下一頁 (通用: {sel})")
                            return el
                except:
                    continue

            for marker in ['›', '>', 'Next', 'next', '下一頁', '次へ']:
                try:
                    els = self.driver.find_elements(
                        By.XPATH,
                        f"//a[contains(normalize-space(.), '{marker}')]"
                        f"[not(contains(@class,'disabled'))]"
                        f"[not(contains(@class,'prev'))]"
                    )
                    for el in els:
                        if el.is_displayed() and el.is_enabled():
                            print(f"    下一頁 (文字: {marker})")
                            return el
                except:
                    continue

            return None
        except Exception as e:
            print(f"  ⚠️  尋找下一頁出錯: {e}")
            return None

    # ─── 主流程 ────────────────────────────────────────────────
    def scrape(self):
        try:
            print(f"\n{'='*60}")
            print(f"🚀 開始爬取任務 #{self.task_id}")
            print(f"📍 目標網址: {self.url}")
            print(f"{'='*60}\n")

            update_task_status(self.task_id, 'running')
            self.setup_driver()
            self.driver.get(self.url)

            if not self.wait_for_page_load():
                # 嘗試偵測平台後再等
                time.sleep(3)

            # 偵測平台（第一頁）
            self.detect_platform(
                BeautifulSoup(self.driver.page_source, 'html.parser'),
                self.driver.page_source
            )

            # 重新等待（使用正確的平台選擇器）
            self.wait_for_page_load()

            current_page = 1
            while True:
                if current_page > self.max_pages:
                    print(f"\n⏸  已達最大頁數 ({self.max_pages})")
                    break

                print(f"\n📄 第 {current_page} 頁...")
                self.scroll_page()

                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                containers = self.identify_product_containers(soup)

                if not containers:
                    print("  ❌ 無法識別產品，停止")
                    break

                print(f"  找到 {len(containers)} 個容器")
                page_count = 0
                for idx, product in enumerate(containers, 1):
                    try:
                        data = self.extract_product_data(product)
                        if data['name'] == "未找到名稱" and data['sku'] == "未找到 SKU":
                            continue
                        self.products_data.append(data)
                        add_product(self.task_id, data)
                        page_count += 1
                        if idx % 10 == 0:
                            print(f"    已處理 {idx}/{len(containers)}...")
                    except Exception as e:
                        print(f"    ⚠️  第 {idx} 個產品出錯: {e}")

                print(f"  ✅ 本頁有效: {page_count} 個")
                update_task_count(self.task_id, len(self.products_data))

                next_btn = self.find_next_page_button()
                if next_btn:
                    print("  ➡️  前往下一頁...")
                    try:
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView({block: 'center'});", next_btn
                        )
                        time.sleep(1)
                        self.driver.execute_script("arguments[0].click();", next_btn)
                        time.sleep(4)
                        self.wait_for_page_load()
                        current_page += 1
                    except Exception as e:
                        print(f"  ⚠️  點擊下一頁失敗: {e}")
                        break
                else:
                    print("  ✅ 最後一頁")
                    break

            self.close_driver()
            csv_filename = self.export_csv()
            update_task_csv(self.task_id, csv_filename)
            update_task_status(self.task_id, 'completed')

            print(f"\n{'='*60}")
            print(f"✅ 完成！共 {len(self.products_data)} 個產品")
            print(f"💾 CSV: {csv_filename}")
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

    # ─── CSV 匯出 ───────────────────────────────────────────────
    def export_csv(self):
        from datetime import datetime
        if not self.products_data:
            return None
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename  = f"task_{self.task_id}_{timestamp}.csv"
        filepath  = Path(__file__).parent / 'data' / 'exports' / filename
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(
                f, fieldnames=['sku', 'name', 'price', 'url', 'image_url'],
                extrasaction='ignore'
            )
            writer.writeheader()
            writer.writerows(self.products_data)
        print(f"✅ CSV 已匯出: {filepath}")
        return filename


def run_scraper(task_id, url, max_pages=10):
    scraper = SmartScraper(task_id, url, max_pages)
    return scraper.scrape()
