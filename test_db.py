#!/usr/bin/env python3
"""
快速測試資料庫功能
"""

from database import init_db, add_task, get_task, update_task_status

print("🧪 測試資料庫功能...\n")

# 初始化資料庫
init_db()

# 建立測試任務
task_id = add_task("https://example.com/products")
print(f"✅ 已建立測試任務 #{task_id}")

# 讀取任務
task = get_task(task_id)
print(f"✅ 讀取任務: {task}")

# 更新任務狀態
update_task_status(task_id, 'running')
task = get_task(task_id)
print(f"✅ 更新狀態: {task['status']}")

update_task_status(task_id, 'completed')
task = get_task(task_id)
print(f"✅ 最終狀態: {task['status']}")

print("\n✅ 資料庫測試完成！")
print(f"📁 資料庫位置: /home/sporton/crawler/data/scraper.db")
