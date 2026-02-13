import psutil
import time
import threading
from datetime import datetime

class SystemMonitor:
    """系统资源监控器"""

    def __init__(self, interval=1.0):
        self.interval = interval
        self.running = False
        self.thread = None
        self.log_file = None

    def start(self, log_to_file=False):
        """启动监控"""
        if self.running:
            print("监控已在运行中")
            return

        self.running = True

        if log_to_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.log_file = open(f"system_monitor_{timestamp}.log", "w", encoding="utf-8")
            self.log("时间,CPU使用率(%),内存使用率(%),已用内存(GB),可用内存(GB)")

        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        print("✅ 系统监控已启动")

    def stop(self):
        """停止监控"""
        self.running = False
        if self.thread:
            self.thread.join()
        if self.log_file:
            self.log_file.close()
        print("✅ 系统监控已停止")

    def log(self, message):
        """记录日志"""
        if self.log_file:
            self.log_file.write(message + "\n")
            self.log_file.flush()

    def _monitor_loop(self):
        """监控循环"""
        print("\n" + "="*70)
        print("📊 系统资源监控")
        print("="*70)

        while self.running:
            # 获取 CPU 使用率
            cpu_percent = psutil.cpu_percent(interval=0.5)

            # 获取内存信息
            memory = psutil.virtual_memory()
            mem_percent = memory.percent
            mem_used_gb = memory.used / (1024**3)
            mem_available_gb = memory.available / (1024**3)
            mem_total_gb = memory.total / (1024**3)

            # 获取进程信息
            try:
                ollama_process = None
                python_processes = []

                for proc in psutil.process_iter(['name', 'cpu_percent', 'memory_percent']):
                    try:
                        name = proc.info['name'].lower()
                        if 'ollama' in name:
                            ollama_process = proc
                        elif 'python' in name:
                            python_processes.append(proc)
                    except:
                        pass
            except:
                ollama_process = None
                python_processes = []

            # 显示信息
            current_time = datetime.now().strftime("%H:%M:%S")

            # CPU 状态指示器
            if cpu_percent > 80:
                cpu_status = "🔴 高负载"
            elif cpu_percent > 50:
                cpu_status = "🟡 中等"
            else:
                cpu_status = "🟢 正常"

            # 内存状态指示器
            if mem_percent > 85:
                mem_status = "🔴 紧张"
            elif mem_percent > 70:
                mem_status = "🟡 偏高"
            else:
                mem_status = "🟢 正常"

            # 输出到控制台
            print(f"\r[{current_time}] "
                  f"CPU: {cpu_percent:5.1f}% {cpu_status} | "
                  f"内存: {mem_percent:5.1f}% ({mem_used_gb:.1f}/{mem_total_gb:.1f}GB) {mem_status}",
                  end="", flush=True)

            # 记录到日志
            if self.log_file:
                self.log(f"{current_time},{cpu_percent:.1f},{mem_percent:.1f},"
                        f"{mem_used_gb:.2f},{mem_available_gb:.2f}")

            time.sleep(self.interval)

        print("\n" + "="*70)

def monitor_with_details():
    """详细监控模式"""
    print("\n" + "="*70)
    print("📊 系统详细资源监控")
    print("="*70)

    # CPU 信息
    cpu_count = psutil.cpu_count(logical=False)
    cpu_count_logical = psutil.cpu_count(logical=True)
    print(f"\n💻 CPU 信息:")
    print(f"  物理核心: {cpu_count}")
    print(f"  逻辑核心: {cpu_count_logical}")

    # 内存信息
    memory = psutil.virtual_memory()
    print(f"\n🧠 内存信息:")
    print(f"  总容量: {memory.total / (1024**3):.1f} GB")
    print(f"  已使用: {memory.used / (1024**3):.1f} GB ({memory.percent:.1f}%)")
    print(f"  可用: {memory.available / (1024**3):.1f} GB")

    # 磁盘信息
    disk = psutil.disk_usage('/')
    print(f"\n💾 磁盘信息:")
    print(f"  总容量: {disk.total / (1024**3):.1f} GB")
    print(f"  已使用: {disk.used / (1024**3):.1f} GB ({disk.percent:.1f}%)")
    print(f"  可用: {disk.free / (1024**3):.1f} GB")

    # 查找 Ollama 进程
    print(f"\n🔍 相关进程:")
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent', 'memory_info']):
        try:
            name = proc.info['name'].lower()
            if 'ollama' in name or 'python' in name:
                mem_mb = proc.info['memory_info'].rss / (1024**2)
                print(f"  [{proc.info['pid']}] {proc.info['name']}: "
                      f"CPU {proc.info['cpu_percent']:.1f}% | "
                      f"内存 {mem_mb:.0f}MB ({proc.info['memory_percent']:.1f}%)")
        except:
            pass

    print("\n" + "="*70)

if __name__ == "__main__":
    import sys

    # 显示详细信息
    monitor_with_details()

    # 询问是否开始监控
    print("\n是否开始实时监控？")
    print("1. 是（仅显示）")
    print("2. 是（显示并记录到文件）")
    print("3. 否")

    choice = input("\n请选择 (1/2/3): ").strip()

    if choice in ['1', '2']:
        log_to_file = (choice == '2')
        monitor = SystemMonitor(interval=1.0)

        try:
            monitor.start(log_to_file=log_to_file)
            print("\n按 Ctrl+C 停止监控...")

            # 保持运行
            while True:
                time.sleep(1)

        except KeyboardInterrupt:
            print("\n\n正在停止监控...")
            monitor.stop()

            if log_to_file:
                print(f"✅ 日志已保存到当前目录")
    else:
        print("监控已取消")
