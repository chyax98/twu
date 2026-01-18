#!/usr/bin/env python3
"""
合并测试用例 (Markdown 格式)

遍历 test-case/ 目录，合并所有 {point}.md 到 all_cases.md
"""

import sys
import re
from pathlib import Path
from typing import List, Dict

def parse_markdown_table(file_path: Path) -> List[Dict]:
    """解析 Markdown 表格"""
    cases = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        print(f"⚠️  无法读取文件 {file_path}: {e}")
        return cases

    in_table = False
    headers = []

    for line in lines:
        line = line.strip()

        # 跳过空行和注释
        if not line or line.startswith('#'):
            continue

        # 检测表格头
        if line.startswith('|') and '优先级' in line:
            in_table = True
            headers = [h.strip() for h in line.split('|')[1:-1]]
            continue

        # 跳过分隔行
        if in_table and re.match(r'\|[\s\-:]+\|', line):
            continue

        # 解析数据行
        if in_table and line.startswith('|'):
            cells = [c.strip() for c in line.split('|')[1:-1]]

            if len(cells) == len(headers):
                case = {}
                for i, header in enumerate(headers):
                    case[header] = cells[i]
                cases.append(case)

        # 表格结束
        if in_table and not line.startswith('|'):
            in_table = False

    return cases

def write_markdown_table(cases: List[Dict], output_file: Path):
    """写入 Markdown 表格"""
    if not cases:
        print("⚠️  没有用例可写入")
        return

    # 获取所有字段
    headers = ["优先级", "用例标题", "操作步骤", "预期结果", "测试类型", "前置条件", "是否反向用例", "标签", "测试项", "测试点"]

    with open(output_file, 'w', encoding='utf-8') as f:
        # 写入表头
        f.write("| " + " | ".join(headers) + " |\n")
        f.write("|" + "|".join(["--------"] * len(headers)) + "|\n")

        # 写入数据行
        for case in cases:
            row = []
            for header in headers:
                value = case.get(header, "")
                row.append(value)
            f.write("| " + " | ".join(row) + " |\n")

def main():
    if len(sys.argv) < 2:
        print("Usage: merge.py <test-case-dir>")
        sys.exit(1)

    test_case_dir = Path(sys.argv[1])
    if not test_case_dir.exists():
        print(f"目录不存在: {test_case_dir}")
        sys.exit(1)

    all_cases = []

    # 遍历所有 item 目录
    for item_dir in test_case_dir.iterdir():
        if not item_dir.is_dir():
            continue
        if item_dir.name.startswith("."):
            continue

        item_name = item_dir.name

        # 遍历该 item 下的所有 point 文件
        for point_file in item_dir.glob("*.md"):
            point_name = point_file.stem

            # 解析 Markdown 表格
            cases = parse_markdown_table(point_file)

            # 添加 item 和 point 字段
            for case in cases:
                case["测试项"] = item_name
                case["测试点"] = point_name
                all_cases.append(case)

    # 写入合并文件
    output_file = test_case_dir / "all_cases.md"
    write_markdown_table(all_cases, output_file)

    print(f"✅ 合并完成: {output_file}")
    print(f"   总计: {len(all_cases)} 条用例")

    # 按 item 统计
    item_counts = {}
    for case in all_cases:
        item = case.get("测试项", "未知")
        item_counts[item] = item_counts.get(item, 0) + 1

    for item, count in item_counts.items():
        print(f"   - {item}: {count} 条")

if __name__ == "__main__":
    main()

