import requests
import time

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("🔥 测试 DeepSeek-R1:14b 热启动性能")
print("=" * 70)

test_data = {
    "model": "deepseek-r1:14b",
    "messages": [
        {"role": "user", "content": "用一句话介绍 Python"}
    ],
    "stream": False
}

# 连续测试 3 次
for i in range(1, 4):
    print(f"\n{'='*70}")
    print(f"📊 第 {i} 次测试")
    print('='*70)

    start = time.time()

    try:
        response = requests.post(f"{BASE_URL}/api/chat", json=test_data, timeout=60)

        end = time.time()
        client_time = end - start

        if response.status_code == 200:
            result = response.json()

            total = result.get('total_duration', 0) / 1_000_000_000
            load = result.get('load_duration', 0) / 1_000_000_000
            prompt_eval = result.get('prompt_eval_duration', 0) / 1_000_000_000
            eval_time = result.get('eval_duration', 0) / 1_000_000_000

            print(f"\n✅ 成功！")
            print(f"总耗时: {total:.2f} 秒")
            print(f"  ├─ 加载模型: {load:.2f} 秒 ({load/total*100:.1f}%)")
            print(f"  ├─ 处理提示: {prompt_eval:.2f} 秒")
            print(f"  └─ 生成回答: {eval_time:.2f} 秒")

            if i == 1:
                if load > 5:
                    print(f"\n⚠️  第一次测试加载时间较长 ({load:.2f}秒)")
                    print("   这是正常的冷启动，后续会更快")
                else:
                    print(f"\n✅ 加载时间很短 ({load:.2f}秒) - 模型已经在内存中！")
            else:
                if load < 1:
                    print(f"\n🔥 热启动成功！加载只需 {load:.2f} 秒")
                else:
                    print(f"\n⚠️  加载时间仍然较长，OLLAMA_KEEP_ALIVE 可能未生效")

        else:
            print(f"❌ 失败: {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")

    if i < 3:
        print("\n等待 2 秒...")
        time.sleep(2)

print("\n" + "="*70)
print("📊 总结")
print("="*70)
print("\n如果第 2、3 次测试的加载时间都很短（< 1秒），说明热启动成功！")
print("否则需要检查 OLLAMA_KEEP_ALIVE 设置。")
print("\n" + "="*70)

input("\n按回车键退出...")
