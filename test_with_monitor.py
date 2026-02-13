"""
同时运行队列测试和系统监控
"""

import subprocess
import sys
import time
import threading

def check_psutil():
    """检查 psutil 是否已安装"""
    try:
        import psutil
        return True
    except ImportError:
        return False

def install_psutil():
    """安装 psutil"""
    print("正在安装 psutil...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "psutil"])
    print("✅ psutil 安装完成")

def run_monitor():
    """运行监控"""
    from monitor_system import SystemMonitor

    monitor = SystemMonitor(interval=1.0)
    monitor.start(log_to_file=True)

    return monitor

def run_test():
    """运行测试"""
    print("\n等待 3 秒后开始队列测试...\n")
    time.sleep(3)

    # 导入并运行测试
    import test_queue
    test_queue.main()

def main():
    print("="*70)
    print("🧪 带系统监控的队列测试")
    print("="*70)

    # 检查并安装 psutil
    if not check_psutil():
        print("\n⚠️  需要安装 psutil 库")
        response = input("是否现在安装？(y/n): ").strip().lower()
        if response == 'y':
            install_psutil()
        else:
            print("❌ 无法运行监控，已取消")
            return

    # 导入监控模块
    from monitor_system import SystemMonitor, monitor_with_details

    # 显示系统详细信息
    monitor_with_details()

    print("\n" + "="*70)
    print("准备开始测试...")
    print("="*70)

    input("\n按回车键开始（将同时启动监控和队列测试）...")

    # 启动监控
    print("\n📊 启动系统监控...")
    monitor = SystemMonitor(interval=1.0)
    monitor.start(log_to_file=True)

    # 在新线程中运行测试
    print("🧪 启动队列测试...\n")
    test_thread = threading.Thread(target=run_test)
    test_thread.start()

    # 等待测试完成
    test_thread.join()

    # 停止监控
    print("\n\n正在停止监控...")
    monitor.stop()

    print("\n" + "="*70)
    print("✅ 测试和监控已完成")
    print("📄 监控日志已保存到当前目录")
    print("="*70)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()
