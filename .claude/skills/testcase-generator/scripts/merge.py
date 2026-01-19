#!/usr/bin/env python3
"""
合并测试用例文件（标签格式）

遍历 test-case/ 目录，合并所有测试用例到 all_cases.md
保持标签格式输出

用法：
    python merge.py test-case/
"""

import sys
from pathlib import Path
from typing import List, Dict
from parse_text_protocol import parse_test_cases, TestCase


def collect_test_cases(test_case_dir: Path) -> Dict[str, Dict[str, List[TestCase]]]:
    """
    收集所有测试用例

    Args:
        test_case_dir: test-case 目录路径

    Returns:
        {模块名: {测试点名: [用例列表]}}
    """
    all_cases = {}

    # 遍历所有模块目录
    for item_dir in test_case_dir.iterdir():
        if not item_dir.is_dir():
            continue
        if item_dir.name.startswith('.'):
            continue

        item_name = item_dir.name
        all_cases[item_name] = {}

        # 遍历模块下的所有测试点文件
        for md_file in item_dir.glob('*.md'):
            if md_file.name in ['plan.md', 'all_cases.md']:
                continue

            point_name = md_file.stem  # 文件名（不含扩展名）

            try:
                cases = parse_test_cases(md_file, strict=False)
                if cases:
                    all_cases[item_name][point_name] = cases
                    print(f"✅ {item_name}/{point_name}: {len(cases)} 个用例")
            except Exception as e:
                print(f"⚠️  解析失败 {md_file}: {e}")

    return all_cases


def write_case_to_markdown(case: TestCase) -> str:
    """
    将用例对象转换为 v0.2 格式的 Markdown

    Args:
        case: 测试用例对象

    Returns:
        Markdown 文本
    """
    lines = []

    # 标题
    neg_tag = "[反向]" if case.is_negative else ""
    lines.append(f"## [{case.priority}]{neg_tag} {case.title}")
    lines.append("")

    # 测试类型
    lines.append(f"[测试类型] {case.test_type}")

    # 反向用例标记
    lines.append(f"[反向用例] {'是' if case.is_negative else '否'}")

    # 前置条件（可选）
    if case.precondition:
        lines.append(f"[前置条件] {case.precondition}")

    lines.append("")

    # 测试步骤（String 格式）
    steps_str = "。".join([f"{i}. {step}" for i, step in enumerate(case.steps, 1)])
    lines.append(f"[测试步骤] {steps_str}")

    # 预期结果（String 格式）
    expected_str = "。".join([f"{i}. {exp}" for i, exp in enumerate(case.expected, 1)])
    lines.append(f"[预期结果] {expected_str}")

    # 备注（可选）
    if case.note:
        lines.append("")
        lines.append(f"[备注] {case.note}")

    return "\n".join(lines)


def write_merged_file(all_cases: Dict[str, Dict[str, List[TestCase]]], output_file: Path):
    """
    写入合并后的文件

    Args:
        all_cases: {模块名: {测试点名: [用例列表]}}
        output_file: 输出文件路径
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# 测试用例汇总\n\n")
        f.write("> 本文件由 merge.py 自动生成，包含所有测试用例\n\n")
        f.write("---\n\n")

        total_cases = 0

        # 按模块组织
        for item_name in sorted(all_cases.keys()):
            f.write(f"# {item_name}\n\n")

            points = all_cases[item_name]
            for point_name in sorted(points.keys()):
                f.write(f"## {point_name}\n\n")

                cases = points[point_name]
                for case in cases:
                    case_md = write_case_to_markdown(case)
                    f.write(case_md)
                    f.write("\n\n")
                    total_cases += 1

                f.write("---\n\n")

    print(f"\n✅ 合并完成: {output_file}")
    print(f"   总计 {total_cases} 个用例")


def main():
    if len(sys.argv) < 2:
        print("用法: python merge.py <test-case-dir>")
        print("示例: python merge.py test-case/")
        sys.exit(1)

    test_case_dir = Path(sys.argv[1])
    if not test_case_dir.exists():
        print(f"❌ 目录不存在: {test_case_dir}")
        sys.exit(1)

    if not test_case_dir.is_dir():
        print(f"❌ 不是目录: {test_case_dir}")
        sys.exit(1)

    print(f"开始合并测试用例: {test_case_dir}\n")

    # 收集所有用例
    all_cases = collect_test_cases(test_case_dir)

    if not all_cases:
        print("⚠️  没有找到任何测试用例")
        sys.exit(0)

    # 写入合并文件
    output_file = test_case_dir / "all_cases.md"
    write_merged_file(all_cases, output_file)


if __name__ == "__main__":
    main()
