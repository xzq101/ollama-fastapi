import requests
import threading
import time
import argparse

BASE_URL = "http://localhost:8000"

def send_request(request_id, **params):
    """发送请求"""
    # 准备请求数据
    request_data = {
        "model": "deepseek-r1:14b",
        "messages": [
            {"role": "user", "content": f"请求 {request_id}: 用一句话介绍 Python"}
        ],
        "stream": False,
        **params  # 合并参数
    }

    print(f"\n{'='*70}")
    print(f"[请求 {request_id}] 📤 发送请求")
    print(f"{'='*70}")
    print(f"📝 请求内容:")
    print(f"  模型: {request_data['model']}")
    print(f"  消息: {request_data['messages'][0]['content']}")

    # 显示参数（如果有）
    if params:
        print(f"  参数:")
        for key, value in params.items():
            print(f"    {key}: {value}")

    print(f"  发送时间: {time.strftime('%H:%M:%S')}")

    start_time = time.time()

    try:
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json=request_data,
            timeout=300  # 增加到 5 分钟，防止队列等待超时
        )

        end_time = time.time()
        elapsed = end_time - start_time

        print(f"\n[请求 {request_id}] 📥 收到响应")
        print(f"  HTTP状态码: {response.status_code}")
        print(f"  响应时间: {time.strftime('%H:%M:%S')}")
        print(f"  客户端耗时: {elapsed:.2f} 秒")

        if response.status_code == 200:
            result = response.json()

            # 解析性能数据
            total_duration = result.get('total_duration', 0) / 1_000_000_000
            load_duration = result.get('load_duration', 0) / 1_000_000_000
            prompt_eval = result.get('prompt_eval_duration', 0) / 1_000_000_000
            eval_duration = result.get('eval_duration', 0) / 1_000_000_000

            # 打印性能数据
            print(f"\n📊 性能数据:")
            print(f"  总耗时: {total_duration:.2f} 秒")
            print(f"    ├─ 加载模型: {load_duration:.2f} 秒")
            print(f"    ├─ 处理提示: {prompt_eval:.2f} 秒")
            print(f"    └─ 生成回答: {eval_duration:.2f} 秒")

            # 打印 AI 回答
            ai_response = result.get('message', {}).get('content', '无回答')
            print(f"\n💬 AI 回答:")
            print(f"  {ai_response}")

            print(f"\n✅ [请求 {request_id}] 完成！")
        else:
            print(f"\n❌ [请求 {request_id}] 失败: HTTP {response.status_code}")
            print(f"  错误信息: {response.text[:200]}")

    except Exception as e:
        print(f"\n❌ [请求 {request_id}] 错误: {e}")

    print(f"{'='*70}\n")

def get_queue_status():
    """获取队列状态"""
    try:
        response = requests.get(f"{BASE_URL}/api/queue/status")
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def reset_queue_stats():
    """重置队列统计"""
    try:
        response = requests.post(f"{BASE_URL}/api/queue/reset")
        if response.status_code == 200:
            return True
    except:
        pass
    return False

def main():
    # 解析命令行参数
    parser = argparse.ArgumentParser(description='队列功能测试（支持参数配置）')
    parser.add_argument('--temperature', type=float, default=0.7, help='控制创造性 (0.0-2.0，默认 0.7)')
    parser.add_argument('--top_k', type=int, default=40, help='限制采样范围 (1-100，默认 40)')
    parser.add_argument('--top_p', type=float, default=0.9, help='nucleus采样 (0.0-1.0，默认 0.9)')
    parser.add_argument('--num_predict', type=int, default=None, help='最大生成token数 (默认不限制)')
    parser.add_argument('--repeat_penalty', type=float, default=1.1, help='重复惩罚 (1.0-2.0，默认 1.1)')

    args = parser.parse_args()

    print("=" * 70)
    print("🧪 队列功能测试（支持参数配置）")
    print("=" * 70)

    # 构建参数
    test_params = {
        "temperature": args.temperature,
        "top_k": args.top_k,
        "top_p": args.top_p,
        "repeat_penalty": args.repeat_penalty
    }

    if args.num_predict is not None:
        test_params["num_predict"] = args.num_predict

    # 显示使用的参数
    print("\n✅ 参数设置:")
    print(f"  temperature: {args.temperature}")
    print(f"  top_k: {args.top_k}")
    print(f"  top_p: {args.top_p}")
    print(f"  num_predict: {args.num_predict if args.num_predict else '不限制'}")
    print(f"  repeat_penalty: {args.repeat_penalty}")

    # 重置队列统计
    print("\n🔄 重置队列统计...")
    if reset_queue_stats():
        print("✅ 队列统计已重置")
    else:
        print("⚠️  无法重置队列统计（可能是旧版本 API）")

    # 查看初始队列状态
    print("\n📊 初始队列状态:")
    status = get_queue_status()
    if status:
        print(f"  最大并发数: {status['max_concurrent_requests']}")
        print(f"  活跃请求: {status['active_requests']}")
        print(f"  排队请求: {status['queued_requests']}")
        print(f"  总请求数: {status['total_requests']}")
        print(f"  已完成: {status['completed_requests']}")

    print("\n" + "=" * 70)
    max_concurrent = status.get('max_concurrent_requests', 2) if status else 2
    print(f"发送 5 个并发请求（最大并发为 {max_concurrent}）")
    print(f"预期: 前 {max_concurrent} 个立即处理，后 {5-max_concurrent} 个排队等待")
    print("=" * 70 + "\n")

    # 创建 5 个线程同时发送请求
    threads = []
    for i in range(1, 6):
        thread = threading.Thread(target=send_request, args=(i,), kwargs=test_params)
        threads.append(thread)
        thread.start()
        time.sleep(0.1)  # 稍微错开发送时间

    # 监控队列状态
    print("\n📊 实时队列状态:")
    while any(t.is_alive() for t in threads):
        status = get_queue_status()
        if status:
            print(f"\r  活跃: {status['active_requests']} | "
                  f"排队: {status['queued_requests']} | "
                  f"已完成: {status['completed_requests']}/5", end="")
        time.sleep(0.5)

    # 等待所有线程完成
    for thread in threads:
        thread.join()

    print("\n\n" + "=" * 70)
    print("📊 最终队列状态:")
    status = get_queue_status()
    if status:
        print(f"  总请求数: {status['total_requests']}")
        print(f"  已完成: {status['completed_requests']}")
        print(f"  活跃请求: {status['active_requests']}")
        print(f"  排队请求: {status['queued_requests']}")

    print("\n" + "=" * 70)
    print("✅ 测试完成！")
    print("=" * 70)
    print("\n说明:")
    print("  - 队列管理: 最大并发由 main.py 中的 MAX_CONCURRENT_REQUESTS 控制")
    print("  - 超过限制的请求会自动排队等待")
    print("  - 支持的参数:")
    print("    • temperature: 0.0-2.0 (低=确定性，高=创造性)")
    print("    • top_k: 1-100 (限制采样范围)")
    print("    • top_p: 0.0-1.0 (nucleus采样)")
    print("    • num_predict: 最大生成token数")
    print("    • repeat_penalty: 1.0-2.0 (减少重复)")
    print("    • stop: 停止词列表")
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()

# 使用示例:
# python test_queue.py
# python test_queue.py --temperature 0.5
# python test_queue.py --temperature 0.5 --top_k 20 --top_p 0.8
# python test_queue.py --temperature 1.2 --top_k 50 --top_p 0.95 --num_predict 100 --repeat_penalty 1.5
