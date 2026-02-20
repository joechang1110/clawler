from flask import Flask, render_template, request, redirect, url_for, send_file, jsonify
from pathlib import Path
import threading
from database import init_db, add_task, get_task, get_all_tasks, get_products_by_task, delete_task
from scraper import run_scraper

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# 初始化資料庫
init_db()

@app.route('/')
def index():
    """首頁 - 輸入表單"""
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    """提交爬取任務"""
    url = request.form.get('url', '').strip()
    max_pages = int(request.form.get('max_pages', 10))
    
    if not url:
        return redirect(url_for('index', error='請輸入網址'))
    
    # 驗證 URL
    if not url.startswith('http://') and not url.startswith('https://'):
        url = 'https://' + url
    
    # 建立任務
    task_id = add_task(url)
    
    # 在背景執行爬蟲
    thread = threading.Thread(target=run_scraper, args=(task_id, url, max_pages))
    thread.daemon = True
    thread.start()
    
    return redirect(url_for('task_detail', task_id=task_id))

@app.route('/tasks')
def tasks_list():
    """任務列表"""
    tasks = get_all_tasks()
    return render_template('tasks.html', tasks=tasks)

@app.route('/task/<int:task_id>')
def task_detail(task_id):
    """任務詳情"""
    task = get_task(task_id)
    if not task:
        return "任務不存在", 404
    
    products = get_products_by_task(task_id) if task['status'] == 'completed' else []
    
    return render_template('result.html', task=task, products=products)

@app.route('/task/<int:task_id>/status')
def task_status(task_id):
    """取得任務狀態 (AJAX)"""
    task = get_task(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify({
        'id': task['id'],
        'status': task['status'],
        'total_items': task['total_items'],
        'error_message': task['error_message']
    })

@app.route('/download/<int:task_id>')
def download_csv(task_id):
    """下載 CSV 檔案"""
    task = get_task(task_id)
    
    if not task or not task['csv_filename']:
        return "檔案不存在", 404
    
    csv_path = Path(__file__).parent / 'data' / 'exports' / task['csv_filename']
    
    if not csv_path.exists():
        return "檔案不存在", 404
    
    return send_file(
        csv_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name=task['csv_filename']
    )

@app.route('/task/<int:task_id>/delete', methods=['POST'])
def delete_task_route(task_id):
    """刪除任務"""
    task = get_task(task_id)
    if not task:
        return jsonify({'error': 'Task not found'}), 404

    # 刪除 CSV 檔案（如果存在）
    if task.get('csv_filename'):
        csv_path = Path(__file__).parent / 'data' / 'exports' / task['csv_filename']
        if csv_path.exists():
            csv_path.unlink()

    delete_task(task_id)
    return redirect(url_for('tasks_list'))

@app.route('/health')
def health():
    """健康檢查"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    print("""
    ╔═══════════════════════════════════════════╗
    ║  🕷️  智能網頁爬蟲系統 v1.0               ║
    ║  Smart Web Scraper System               ║
    ╚═══════════════════════════════════════════╝
    
    🌐 服務已啟動於: http://localhost:5000
    📁 資料儲存於: /home/sporton/crawler/data/
    
    功能特色:
    ✅ 自動識別網頁結構
    ✅ 智能提取產品資訊
    ✅ 多頁爬取支援
    ✅ 背景任務執行
    ✅ CSV 匯出下載
    
    """)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
