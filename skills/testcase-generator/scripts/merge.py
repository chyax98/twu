#!/usr/bin/env python3
"""
合并测试用例

遍历 test-case/ 目录，合并所有 {point}.jsonl 到 all_cases.jsonl
"""

import json
import sys
from pathlib import Path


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
        for point_file in item_dir.glob("*.jsonl"):
            point_name = point_file.stem
            
            # 读取每行
            with open(point_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        case = json.loads(line)
                        # 添加 item 和 point 字段
                        case["item"] = item_name
                        case["point"] = point_name
                        all_cases.append(case)
                    except json.JSONDecodeError as e:
                        print(f"JSON 解析错误 {point_file}: {e}")
    
    # 写入合并文件
    output_file = test_case_dir / "all_cases.jsonl"
    with open(output_file, "w", encoding="utf-8") as f:
        for case in all_cases:
            f.write(json.dumps(case, ensure_ascii=False) + "\n")
    
    print(f"✅ 合并完成: {output_file}")
    print(f"   总计: {len(all_cases)} 条用例")
    
    # 按 item 统计
    item_counts = {}
    for case in all_cases:
        item = case.get("item", "未知")
        item_counts[item] = item_counts.get(item, 0) + 1
    
    for item, count in item_counts.items():
        print(f"   - {item}: {count} 条")


if __name__ == "__main__":
    main()
