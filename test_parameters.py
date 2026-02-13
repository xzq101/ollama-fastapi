"""
测试不同参数对生成结果的影响
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_with_params(description, **params):
    """测试不同参数配置"""
    print("\n" + "=" * 70)
    print(f"🧪 测试: {description}")
    print("=" * 70)

    # 构建请求
    request_data = {
        "model": "deepseek-r1:14b",
        "messages": [
            {"role": "user", "content": "请生成一个创意的故事开头"}
        ],
        "stream": False,
        **params  # 合并参数
    }

    # 显示参数
    print("\n📝 参数设置:")
    for key, value in params.items():
        print(f"  {key}: {value}")

    try:
        response = requests.post(
            f"{BASE_URL}/api/chat",
            json=request_data,
            timeout=60
        )

        if response.status_code == 200:
            result = response.json()

            # 显示结果
            print("\n💬 生成结果:")
            print("-" * 70)
            print(result['message']['content'][:300] + "...")  # 只显示前300字
            print("-" * 70)

            # 性能数据
            total = result.get('total_duration', 0) / 1_000_000_000
            eval_dur = result.get('eval_duration', 0) / 1_000_000_000
            eval_count = result.get('eval_count', 0)

            print(f"\n📊 性能:")
            print(f"  总耗时: {total:.2f}秒")
            print(f"  生成耗时: {eval_dur:.2f}秒")
            print(f"  生成 token 数: {eval_count}")

        else:
            print(f"❌ 失败: HTTP {response.status_code}")

    except Exception as e:
        print(f"❌ 错误: {e}")


def main():
    print("=" * 70)
    print("🔬 参数控制测试")
    print("=" * 70)

    print("\n说明: 测试不同参数如何影响生成结果")

    # 测试 1：高创造性（高 temperature）
    test_with_params(
        "高创造性",
        temperature=1.2,
        top_k=50,
        top_p=0.95
    )

    input("\n按回车继续下一个测试...")

    # 测试 2：低创造性（低 temperature）
    test_with_params(
        "低创造性（更确定性）",
        temperature=0.3,
        top_k=10,
        top_p=0.7
    )

    input("\n按回车继续下一个测试...")

    # 测试 3：限制长度
    test_with_params(
        "限制长度（最多 50 tokens）",
        temperature=0.7,
        num_predict=50
    )

    input("\n按回车继续下一个测试...")

    # 测试 4：使用停止词
    test_with_params(
        "使用停止词（遇到句号停止）",
        temperature=0.7,
        stop=["。", ".", "\n\n"]
    )

    input("\n按回车继续下一个测试...")

    # 测试 5：减少重复
    test_with_params(
        "减少重复",
        temperature=0.7,
        repeat_penalty=1.5  # 更高的惩罚，减少重复
    )

    print("\n" + "=" * 70)
    print("✅ 测试完成！")
    print("=" * 70)

    print("\n📚 参数说明:")
    print("  temperature: 0.0-2.0 (低=确定性，高=创造性)")
    print("  top_k: 1-100 (限制采样范围，低=更聚焦)")
    print("  top_p: 0.0-1.0 (nucleus采样，低=更聚焦)")
    print("  num_predict: 最大生成token数")
    print("  repeat_penalty: 1.0-2.0 (高=减少重复)")
    print("  stop: 停止词列表")

    print("\n💡 建议:")
    print("  创意写作: temperature=1.0-1.5, top_p=0.95")
    print("  代码生成: temperature=0.2-0.5, top_p=0.8")
    print("  问答对话: temperature=0.7, top_p=0.9 (默认)")

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
