import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / 'data' / 'scraper.db'

def init_db():
    """初始化資料庫"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 創建任務表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            started_at TEXT,
            finished_at TEXT,
            total_items INTEGER DEFAULT 0,
            error_message TEXT,
            csv_filename TEXT
        )
    ''')
    
    # 創建產品資料表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER,
            sku TEXT,
            name TEXT,
            price TEXT,
            url TEXT,
            image_url TEXT,
            extra_data TEXT,
            FOREIGN KEY (task_id) REFERENCES tasks (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ 資料庫已初始化: {DB_PATH}")

def add_task(url):
    """新增爬取任務"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (url, status) VALUES (?, ?)', (url, 'pending'))
    task_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return task_id

def update_task_status(task_id, status, error_message=None):
    """更新任務狀態"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    if status == 'running':
        cursor.execute('UPDATE tasks SET status = ?, started_at = ? WHERE id = ?',
                      (status, datetime.now().isoformat(), task_id))
    elif status == 'completed' or status == 'failed':
        cursor.execute('UPDATE tasks SET status = ?, finished_at = ?, error_message = ? WHERE id = ?',
                      (status, datetime.now().isoformat(), error_message, task_id))
    else:
        cursor.execute('UPDATE tasks SET status = ? WHERE id = ?', (status, task_id))
    
    conn.commit()
    conn.close()

def add_product(task_id, product_data):
    """新增產品資料"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    extra_data = json.dumps({k: v for k, v in product_data.items() 
                            if k not in ['sku', 'name', 'price', 'url', 'image_url']})
    
    cursor.execute('''
        INSERT INTO products (task_id, sku, name, price, url, image_url, extra_data)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        task_id,
        product_data.get('sku', ''),
        product_data.get('name', ''),
        product_data.get('price', ''),
        product_data.get('url', ''),
        product_data.get('image_url', ''),
        extra_data
    ))
    
    conn.commit()
    conn.close()

def update_task_count(task_id, count):
    """更新任務的產品數量"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET total_items = ? WHERE id = ?', (count, task_id))
    conn.commit()
    conn.close()

def update_task_csv(task_id, csv_filename):
    """更新任務的 CSV 檔案名稱"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET csv_filename = ? WHERE id = ?', (csv_filename, task_id))
    conn.commit()
    conn.close()

def get_task(task_id):
    """取得任務資訊"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    task = cursor.fetchone()
    conn.close()
    return dict(task) if task else None

def get_all_tasks():
    """取得所有任務"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks ORDER BY id DESC')
    tasks = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return tasks

def get_products_by_task(task_id):
    """取得任務的所有產品"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE task_id = ?', (task_id,))
    products = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return products

def delete_task(task_id):
    """刪除任務及其所有產品資料"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM products WHERE task_id = ?', (task_id,))
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
