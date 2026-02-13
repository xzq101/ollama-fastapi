"""
测试流式输出功能
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_stream_chat():
    """测试流式对话"""
    print("=" * 70)
    print("🔄 流式对话测试")
    print("=" * 70)

    request_data = {
        "model": "deepseek-r1:14b",
        "messages": [
            {"role": "user", "content": "请详细介绍一下 Python 的特点，至少 5 点"}
        ],
        "stream": True  # 启用流式输出
    }

    print(f"\n📤 发送流式请求...")
    print(f"模型: {request_data['model']}")
    print(f"问题: {request_data['messages'][0]['content']}")
    print("\n💬 AI 回答（实时流式输出）:")
    print("-" * 70)

    start_time = time.time()

    try:
        # 发送流式请求
        with requests.post(
            f"{BASE_URL}/api/chat",
            json=request_data,
            stream=True,  # 重要：启用流式接收
            timeout=300
        ) as response:

            if response.status_code == 200:
                # 逐行读取流式响应
                for line in response.iter_lines():
                    if line:
                        try:
                            # 解析 JSON
                            data = json.loads(line)

                            # 提取内容
                            if 'message' in data:
                                content = data['message'].get('content', '')
                                print(content, end='', flush=True)

                            # 检查是否完成
                            if data.get('done', False):
                                end_time = time.time()
                                elapsed = end_time - start_time

                                print("\n" + "-" * 70)
                                print(f"\n✅ 流式输出完成！")
                                print(f"总耗时: {elapsed:.2f} 秒")

                                # 显示详细信息
                                if 'total_duration' in data:
                                    total = data['total_duration'] / 1_000_000_000
                                    load = data.get('load_duration', 0) / 1_000_000_000
                                    prompt_eval = data.get('prompt_eval_duration', 0) / 1_000_000_000
                                    eval_dur = data.get('eval_duration', 0) / 1_000_000_000

                                    print(f"\n📊 性能数据:")
                                    print(f"  服务器总耗时: {total:.2f} 秒")
                                    print(f"    ├─ 加载模型: {load:.2f} 秒")
                                    print(f"    ├─ 处理提示: {prompt_eval:.2f} 秒")
                                    print(f"    └─ 生成回答: {eval_dur:.2f} 秒")

                        except json.JSONDecodeError:
                            pass

            else:
                print(f"❌ 请求失败: HTTP {response.status_code}")

    except Exception as e:
        print(f"\n❌ 错误: {e}")

    print("\n" + "=" * 70)


def test_non_stream_chat():
    """测试非流式对话（对比）"""
    print("\n" + "=" * 70)
    print("📝 非流式对话测试（对比）")
    print("=" * 70)

    request_data = {
        "model": "deepseek-r1:14b",
        "messages": [
            {"role": "user", "content": "用一句话介绍 Python"}
        ],
        "stream": False  # 非流式
    }

    print(f"\n📤 发送非流式请求...")
    print("⏳ 等待完整回答...\n")

    start_time = time.time()

    try:
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json=request_data,
            timeout=300
        )

        end_time = time.time()
        elapsed = end_time - start_time

        if response.status_code == 200:
            result = response.json()

            print("💬 AI 回答:")
            print("-" * 70)
            print(result['message']['content'])
            print("-" * 70)

            print(f"\n✅ 完成！")
            print(f"总耗时: {elapsed:.2f} 秒")

        else:
            print(f"❌ 失败: HTTP {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")

    print("\n" + "=" * 70)


def main():
    print("\n" + "=" * 70)
    print("🧪 流式输出功能测试")
    print("=" * 70)

    print("\n说明:")
    print("  - 流式输出：实时显示 AI 生成的内容（像打字机效果）")
    print("  - 非流式输出：等待完整回答后一次性显示")
    print("  - 流式输出可以提升用户体验，让用户更快看到结果")

    input("\n按回车键开始测试...")

    # 测试流式输出
    test_stream_chat()

    input("\n按回车键继续非流式测试...")

    # 测试非流式输出（对比）
    test_non_stream_chat()

    print("\n" + "=" * 70)
    print("✅ 测试完成！")
    print("=" * 70)

    print("\n💡 使用建议:")
    print("  - 网页/聊天应用：使用流式输出（stream=true）")
    print("  - API 集成/批处理：使用非流式输出（stream=false）")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
