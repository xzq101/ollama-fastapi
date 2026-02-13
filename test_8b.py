import requests
import time
import argparse

# 测试 deepseek-r1:8b 模型
BASE_URL = "http://localhost:8000"

# 解析命令行参数
parser = argparse.ArgumentParser(description='测试 deepseek-r1:8b 模型速度（支持参数配置）')
parser.add_argument('--temperature', type=float, default=0.7, help='控制创造性 (0.0-2.0，默认 0.7)')
parser.add_argument('--top_k', type=int, default=40, help='限制采样范围 (1-100，默认 40)')
parser.add_argument('--top_p', type=float, default=0.9, help='nucleus采样 (0.0-1.0，默认 0.9)')
parser.add_argument('--num_predict', type=int, default=None, help='最大生成token数 (默认不限制)')
parser.add_argument('--repeat_penalty', type=float, default=1.1, help='重复惩罚 (1.0-2.0，默认 1.1)')

args = parser.parse_args()

print("=" * 60)
print("测试 deepseek-r1:8b 模型速度（支持参数配置）")
print("=" * 60)

# 构建参数
test_params = {
    "temperature": args.temperature,
    "top_k": args.top_k,
    "top_p": args.top_p,
    "repeat_penalty": args.repeat_penalty
}

if args.num_predict is not None:
    test_params["num_predict"] = args.num_predict

# 基础测试数据
test_data = {
    "model": "deepseek-r1:8b",
    "messages": [
        {"role": "user", "content": "你好，用一句话介绍你自己"}
    ],
    "stream": False
}

# 合并参数
test_data.update(test_params)

# 显示使用的参数
print("\n✅ 参数设置:")
print(f"  temperature: {args.temperature}")
print(f"  top_k: {args.top_k}")
print(f"  top_p: {args.top_p}")
print(f"  num_predict: {args.num_predict if args.num_predict else '不限制'}")
print(f"  repeat_penalty: {args.repeat_penalty}")

# 记录开始时间
start_time = time.time()

print("\n发送请求中...")
try:
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json=test_data,
        timeout=60
    )

    # 记录结束时间
    end_time = time.time()
    request_time = end_time - start_time

    if response.status_code == 200:
        result = response.json()

        print("\n✅ 请求成功！")
        print(f"\n客户端测量时间: {request_time:.2f} 秒")
        print("\n" + "=" * 60)
        print("📊 详细性能数据：")
        print("=" * 60)

        # 解析时间数据（纳秒转秒）
        total_duration = result.get('total_duration', 0) / 1_000_000_000
        load_duration = result.get('load_duration', 0) / 1_000_000_000
        prompt_eval_duration = result.get('prompt_eval_duration', 0) / 1_000_000_000
        eval_duration = result.get('eval_duration', 0) / 1_000_000_000

        print(f"总耗时 (total_duration):     {total_duration:.2f} 秒")
        print(f"  ├─ 加载模型 (load):          {load_duration:.2f} 秒 ({load_duration/total_duration*100:.1f}%)")
        print(f"  ├─ 处理提示词 (prompt_eval): {prompt_eval_duration:.2f} 秒")
        print(f"  └─ 生成回答 (eval):          {eval_duration:.2f} 秒")

        print("\n" + "=" * 60)
        print("💬 AI 回答：")
        print("=" * 60)
        print(result['message']['content'])

        print("\n" + "=" * 60)
        print("🔄 对比 14b 模型：")
        print("=" * 60)
        print("14b 模型:")
        print("  - 总耗时: 13.05 秒")
        print("  - 加载时间: 10.8 秒")
        print(f"\n8b 模型:")
        print(f"  - 总耗时: {total_duration:.2f} 秒 (快了 {13.05-total_duration:.2f} 秒)")
        print(f"  - 加载时间: {load_duration:.2f} 秒 (快了 {10.8-load_duration:.2f} 秒)")
        print(f"  - 性能提升: {(13.05-total_duration)/13.05*100:.1f}%")

        print("\n" + "=" * 60)
        print("📚 参数说明：")
        print("=" * 60)
        print("  temperature: 0.0-2.0 (低=确定性，高=创造性)")
        print("  top_k: 1-100 (限制采样范围，低=更聚焦)")
        print("  top_p: 0.0-1.0 (nucleus采样，低=更聚焦)")
        print("  num_predict: 最大生成token数")
        print("  repeat_penalty: 1.0-2.0 (高=减少重复)")
        print("  stop: 停止词列表")

    else:
        print(f"\n❌ 请求失败: {response.status_code}")
        print(response.text)

except requests.exceptions.Timeout:
    print("\n❌ 请求超时（超过 60 秒）")
except requests.exceptions.ConnectionError:
    print("\n❌ 连接失败，请确认：")
    print("   1. FastAPI 服务是否在运行？")
    print("   2. 端口 8000 是否正确？")
except Exception as e:
    print(f"\n❌ 错误: {e}")

print("\n" + "=" * 60)
input("\n按回车键退出...")
#python test_8b.py --temperature 0.5
#python test_8b.py --temperature 0.5 --top_k 20 --top_p 0.8
#python test_8b.py --temperature 1.2 --top_k 50 --top_p 0.95 --num_predict 100 --repeat_penalty 1.5
