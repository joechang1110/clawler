#!/usr/bin/env python3
"""
DevToolsActivePort 錯誤診斷工具
識別問題根源並提供解決方案
"""

import subprocess
import sys
import os
import re
from pathlib import Path

def check_chromium_installation():
    """檢查 Chromium 安裝情況"""
    print("🔍 檢查 Chromium 安裝\n")
    
    paths = {
        '/snap/bin/chromium': 'snap 原生版本',
        '/usr/bin/chromium': 'apt 版本',
        '/usr/bin/chromium-browser': 'apt 包裝器',
        '/opt/google/chrome/google-chrome': 'Google Chrome 官方',
        '/usr/bin/google-chrome-stable': 'Google Chrome stable',
    }
    
    installed = []
    
    for path, name in paths.items():
        if Path(path).exists():
            try:
                result = subprocess.run(
                    [path, '--version'],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                version = result.stdout.strip()
                installed.append((name, path, version))
                print(f"  ✅ {name}")
                print(f"     路徑：{path}")
                print(f"     版本：{version}\n")
            except Exception as e:
                print(f"  ⚠️  {name} (無法檢查版本)")
                print(f"     路徑：{path}")
                print(f"     錯誤：{str(e)[:50]}\n")
        else:
            print(f"  ❌ {name} (未安裝)")
            print(f"     路徑：{path}\n")
    
    return installed

def check_snap_chromium():
    """檢查是否使用 snap 版本"""
    print("\n🔍 檢查 snap 版本\n")
    
    try:
        result = subprocess.run(
            ['snap', 'list'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if 'chromium' in result.stdout:
            print("  ⚠️  偵測到 snap chromium 已安裝")
            print("\n  snap chromium 在無 GUI Linode 環境中有問題：")
            print("  • AppArmor 沙盒限制 D-Bus 訪問")
            print("  • 無法初始化 DevTools")
            print("  • Selenium 無法通訊\n")
            return True
        else:
            print("  ✅ 未使用 snap chromium\n")
            return False
            
    except Exception as e:
        print(f"  ⚠️  無法檢查 snap：{e}\n")
        return False

def check_apparmor():
    """檢查 AppArmor 限制"""
    print("\n🔍 檢查 AppArmor 限制\n")
    
    try:
        result = subprocess.run(
            ['aa-status', '--json'],
            capture_output=True,
            text=True,
            timeout=5,
            sudo=False
        )
        
        if 'chromium' in result.stdout:
            print("  ⚠️  偵測到 chromium AppArmor 策略")
            print("     可能受到沙盒限制\n")
            return True
        else:
            print("  ✅ 無 AppArmor 限制\n")
            return False
            
    except Exception:
        print("  ℹ️  無法檢查 AppArmor（可能未安裝）\n")
        return False

def check_dev_shm():
    """檢查 /dev/shm 空間"""
    print("\n🔍 檢查 /dev/shm 空間\n")
    
    try:
        result = subprocess.run(
            ['df', '/dev/shm'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        lines = result.stdout.strip().split('\n')
        if len(lines) > 1:
            parts = lines[1].split()
            total = int(parts[1])
            used = int(parts[2])
            percent = int(parts[4].rstrip('%'))
            
            print(f"  /dev/shm 使用率：{percent}%")
            print(f"  已使用：{used} MB / 總計：{total} MB\n")
            
            if percent > 80:
                print("  ⚠️  /dev/shm 使用率過高！\n")
                return False
            else:
                print("  ✅ /dev/shm 空間充足\n")
                return True
        else:
            print("  ⚠️  無法解析 /dev/shm 信息\n")
            return False
            
    except Exception as e:
        print(f"  ⚠️  檢查失敗：{e}\n")
        return False

def test_chromium_startup():
    """測試 Chromium 啟動"""
    print("\n🧪 測試 Chromium 啟動\n")
    
    try:
        print("  正在測試 chromium-browser 啟動...")
        result = subprocess.run(
            [
                'chromium-browser',
                '--headless=new',
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                'about:blank'
            ],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        print(f"  返回碼：{result.returncode}\n")
        
        # 檢查錯誤消息
        if result.stderr:
            print("  stderr 輸出：")
            for line in result.stderr.split('\n')[:5]:
                if line.strip():
                    print(f"    {line[:100]}")
            print()
            
            # 檢查特定錯誤
            if 'DevToolsActivePort' in result.stderr:
                print("  ❌ 偵測到 DevToolsActivePort 錯誤\n")
                return False
            elif 'session not created' in result.stderr:
                print("  ❌ Chromium session 初始化失敗\n")
                return False
            elif 'Permission denied' in result.stderr:
                print("  ❌ 權限被拒絕（可能是 AppArmor）\n")
                return False
        
        if result.returncode == 0:
            print("  ✅ Chromium 啟動成功\n")
            return True
        else:
            print("  ⚠️  Chromium 返回非零碼（但可能已啟動）\n")
            return True
            
    except subprocess.TimeoutExpired:
        print("  ✅ Chromium 啟動超時（可能已啟動）\n")
        return True
    except FileNotFoundError:
        print("  ❌ chromium-browser 未找到\n")
        return False
    except Exception as e:
        print(f"  ❌ 測試失敗：{e}\n")
        return False

def provide_solutions(issues):
    """提供解決方案"""
    print("\n" + "="*60)
    print("💡 解決方案\n")
    
    solutions = {
        'snap': [
            "檢測到 snap chromium 問題",
            "",
            "解決方案：移除 snap，安裝 apt 版本",
            "  $ snap remove chromium",
            "  $ sudo apt-get update",
            "  $ sudo apt-get install chromium-browser",
        ],
        'apparmor': [
            "AppArmor 可能限制了 Chromium",
            "",
            "解決方案：連接權限或移除 snap",
            "  # 方案 A：連接權限",
            "  $ snap connect chromium:dbus system:dbus",
            "  $ snap connect chromium:system-observe system:system-observe",
            "",
            "  # 方案 B：移除 snap（推薦）",
            "  $ snap remove chromium",
            "  $ sudo apt-get install chromium-browser",
        ],
        'dev_shm': [
            "/dev/shm 空間不足",
            "",
            "解決方案：清理臨時文件",
            "  $ rm -rf /dev/shm/*",
            "  $ pkill -9 chromium",
        ],
        'startup': [
            "Chromium 無法啟動",
            "",
            "解決方案：",
            "  1. 清理進程：pkill -9 chromium",
            "  2. 清理緩存：rm -rf ~/.config/chromium ~/.cache/chromium",
            "  3. 重新啟動：./fix_devtools_error.sh",
        ],
    }
    
    if not issues:
        print("✅ 未偵測到問題！")
        print("\n後續步驟：")
        print("  1. 運行爬蟲測試：python quick_test.py")
        print("  2. 啟動爬蟲：./start.sh")
        print("  3. 訪問 http://localhost:5000")
    else:
        for issue in issues:
            if issue in solutions:
                print("\n".join(solutions[issue]))
                print()

def main():
    print("\n" + "="*60)
    print("🔧 DevToolsActivePort 錯誤診斷工具")
    print("="*60 + "\n")
    
    issues = []
    
    # 執行檢查
    installed = check_chromium_installation()
    
    has_snap = check_snap_chromium()
    if has_snap:
        issues.append('snap')
    
    check_apparmor()
    
    if not check_dev_shm():
        issues.append('dev_shm')
    
    if not test_chromium_startup():
        if has_snap:
            issues.append('snap')
        else:
            issues.append('startup')
    
    # 提供解決方案
    provide_solutions(issues)
    
    print("="*60)
    print()
    
    # 返回狀態
    if issues:
        print(f"⚠️  偵測到 {len(issues)} 個問題")
        return 1
    else:
        print("✅ 所有檢查通過！")
        return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n❌ 診斷被中斷")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 診斷錯誤：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
