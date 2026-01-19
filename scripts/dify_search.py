#!/usr/bin/env python3
"""
Dify 知识库检索脚本
使用 uv 运行：uv run scripts/dify_search.py "检索关键词"
"""

import sys
import json
import urllib.request
import urllib.error

# ============ 配置区域 ============
# 在这里修改你的 Dify 配置
DIFY_API_KEY = "your-api-key-here"
DIFY_API_URL = "https://api.dify.ai/v1/datasets/your-dataset-id/search"
TOP_K = 3  # 返回前 N 个最相关的结果
# =================================


def search_knowledge(query: str) -> dict:
    """调用 Dify 知识库检索 API"""
    headers = {
        "Authorization": f"Bearer {DIFY_API_KEY}",
        "Content-Type": "application/json"
    }

    data = json.dumps({
        "query": query,
        "top_k": TOP_K
    }).encode('utf-8')

    req = urllib.request.Request(
        DIFY_API_URL,
        data=data,
        headers=headers,
        method='POST'
    )

    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        print(f"API 调用失败: {e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"请求错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


def format_results(results: dict) -> str:
    """格式化检索结果为 Markdown"""
    output = ["# 知识库检索结果\n"]

    records = results.get('records', [])
    if not records:
        return "未找到相关知识\n"

    for i, item in enumerate(records, 1):
        output.append(f"## 参考 {i}\n")
        content = item.get('content', '').strip()
        output.append(f"{content}\n")

        # 如果有来源信息，也显示出来
        if 'metadata' in item:
            source = item['metadata'].get('source', '')
            if source:
                output.append(f"*来源: {source}*\n")

        output.append("")  # 空行分隔

    return "\n".join(output)


def main():
    if len(sys.argv) < 2:
        print("用法: uv run scripts/dify_search.py <检索关键词>", file=sys.stderr)
        print("示例: uv run scripts/dify_search.py '等价类划分'", file=sys.stderr)
        sys.exit(1)

    query = " ".join(sys.argv[1:])

    # 检查配置
    if DIFY_API_KEY == "your-api-key-here":
        print("错误: 请先在脚本中配置 DIFY_API_KEY", file=sys.stderr)
        sys.exit(1)

    # 执行检索
    results = search_knowledge(query)

    # 输出结果
    print(format_results(results))


if __name__ == "__main__":
    main()
