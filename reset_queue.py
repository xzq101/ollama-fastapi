"""
快速重置队列统计
"""

import requests

BASE_URL = "http://localhost:8000"

def reset_queue():
    """重置队列统计"""
    try:
        response = requests.post(f"{BASE_URL}/api/queue/reset")

        if response.status_code == 200:
            result = response.json()
            print("✅ 队列统计已重置")
            print(f"   消息: {result['message']}")
            print(f"   当前状态: {result['stats']}")
        else:
            print(f"❌ 重置失败: HTTP {response.status_code}")

    except requests.exceptions.ConnectionError:
        print("❌ 连接失败，请确认服务是否在运行")
    except Exception as e:
        print(f"❌ 错误: {e}")

def show_status():
    """显示当前队列状态"""
    try:
        response = requests.get(f"{BASE_URL}/api/queue/status")

        if response.status_code == 200:
            status = response.json()
            print("\n📊 当前队列状态:")
            print(f"   最大并发: {status['max_concurrent_requests']}")
            print(f"   活跃请求: {status['active_requests']}")
            print(f"   排队请求: {status['queued_requests']}")
            print(f"   总请求数: {status['total_requests']}")
            print(f"   已完成: {status['completed_requests']}")
        else:
            print(f"❌ 获取状态失败: HTTP {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    print("=" * 50)
    print("🔄 重置队列统计")
    print("=" * 50)

    # 显示重置前的状态
    print("\n重置前:")
    show_status()

    # 重置
    print("\n" + "=" * 50)
    reset_queue()

    # 显示重置后的状态
    print("\n重置后:")
    show_status()

    print("\n" + "=" * 50)
