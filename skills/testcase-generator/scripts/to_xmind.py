#!/usr/bin/env python3
"""
Markdown 转 XMind 思维导图工具

用法：
    python to_xmind.py all_cases.md -o output.xmind
    python to_xmind.py test-case/ -o output.xmind  # 扫描目录

依赖：
    pip install xmind
"""

import re
import sys
import argparse
from pathlib import Path
from typing import List, Dict
from collections import defaultdict

try:
    import xmind
except ImportError:
    print("错误：需要安装 xmind 库")
    print("执行：pip install xmind")
    sys.exit(1)


# 优先级映射
PRIORITY_MAP = {
    "P1": "priority-1",
    "P2": "priority-2",
    "P3": "priority-3",
    "P4": "priority-4",
    "P5": "priority-5"
}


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


def load_from_directory(dir_path: Path) -> List[Dict]:
    """从目录加载所有 Markdown 文件"""
    cases = []
    for md_file in dir_path.rglob("*.md"):
        # 跳过 plan.md 和 all_cases.md
        if md_file.name in ['plan.md', 'all_cases.md']:
            continue
        parsed_cases = parse_markdown_table(md_file)
        # 添加 item 和 point 信息
        for case in parsed_cases:
            case['_item'] = md_file.parent.name
            case['_point'] = md_file.stem
        cases.extend(parsed_cases)
    return cases


def group_cases(cases: List[Dict]) -> Dict[str, Dict[str, List[Dict]]]:
    """
    按测试项和场景分组

    返回结构：{item: {scene: [cases]}}
    """
    structure = defaultdict(lambda: defaultdict(list))
    for case in cases:
        item = case.get('_item', '默认')
        # 使用 Markdown 表格中的字段名
        scene = case.get('标签', '默认场景')
        structure[item][scene].append(case)
    return structure


def convert_to_xmind(cases: List[Dict], output_path: Path, root_name: str = "测试用例"):
    """转换测试用例为 XMind"""
    workbook = xmind.load(str(output_path))
    sheet = workbook.getPrimarySheet()
    sheet.setTitle("测试用例")

    root = sheet.getRootTopic()
    root.setTitle(root_name)

    grouped = group_cases(cases)

    for item_name in sorted(grouped.keys()):
        scenes = grouped[item_name]
        item_topic = root.addSubTopic()
        item_topic.setTitle(item_name)

        for scene_name in sorted(scenes.keys()):
            scene_cases = scenes[scene_name]
            scene_topic = item_topic.addSubTopic()
            scene_topic.setTitle(scene_name)

            for case in scene_cases:
                # 用例节点
                case_topic = scene_topic.addSubTopic()
                case_topic.setTitle(case.get('用例标题', '未命名用例'))

                # 优先级标记
                priority = case.get('优先级')
                if priority in PRIORITY_MAP:
                    case_topic.addMarker(PRIORITY_MAP[priority])

                # 前置条件
                pre = case.get('前置条件')
                if pre and pre != '无':
                    pre_topic = case_topic.addSubTopic()
                    pre_topic.setTitle(f"前置条件：{pre}")

                # 测试步骤
                steps = case.get('操作步骤', '')
                if steps:
                    steps_topic = case_topic.addSubTopic()
                    steps_topic.setTitle("测试步骤")
                    for i, step in enumerate(steps.split('；'), 1):
                        step = step.strip()
                        if step:
                            step_topic = steps_topic.addSubTopic()
                            step_topic.setTitle(f"{i}. {step}")

                # 预期结果
                expected = case.get('预期结果')
                if expected:
                    exp_topic = case_topic.addSubTopic()
                    exp_topic.setTitle(f"预期结果：{expected}")

    xmind.save(workbook, str(output_path))


def print_stats(cases: List[Dict], output_path: Path):
    """打印统计信息"""
    priority_count = defaultdict(int)
    item_count = defaultdict(int)

    for case in cases:
        priority_count[case.get('优先级', 'N/A')] += 1
        item_count[case.get('_item', '未分类')] += 1

    print(f"\n✅ 导出成功：{output_path}")
    print(f"   总计：{len(cases)} 条用例")

    print("\n   按优先级：")
    for p in ['P1', 'P2', 'P3', 'P4', 'P5']:
        if priority_count[p] > 0:
            print(f"     {p}: {priority_count[p]} 条")

    print("\n   按测试项：")
    for item, count in sorted(item_count.items()):
        print(f"     {item}: {count} 条")


def main():
    parser = argparse.ArgumentParser(description='Markdown 测试用例转 XMind 思维导图工具')
    parser.add_argument('input', type=Path, help='输入 Markdown 文件 (all_cases.md) 或 test-case 目录')
    parser.add_argument('-o', '--output', type=Path, required=True, help='输出 XMind 文件')
    parser.add_argument('--name', default='测试用例', help='根节点名称')

    args = parser.parse_args()

    if not args.input.exists():
        print(f"错误：路径不存在 {args.input}")
        sys.exit(1)

    # 加载用例
    if args.input.is_dir():
        cases = load_from_directory(args.input)
    else:
        cases = parse_markdown_table(args.input)

    if not cases:
        print("错误：未找到任何用例")
        sys.exit(1)

    # 确保输出目录存在
    args.output.parent.mkdir(parents=True, exist_ok=True)

    # 转换
    convert_to_xmind(cases, args.output, args.name)
    print_stats(cases, args.output)


if __name__ == '__main__':
    main()
