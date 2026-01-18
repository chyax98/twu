#!/usr/bin/env python3
"""
测试用例相似度检测工具 (Markdown schema)

Schema:
- 操作步骤: string (分号分隔)
- 预期结果: string

功能：
1. 计算 Jaccard 相似度（基于 sets）
2. 计算名称相似度（编辑距离）
3. 输出可疑重复对
"""

import re
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict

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

def jaccard_similarity(set1: set, set2: set) -> float:
    if not set1 and not set2: return 1.0
    union = set1 | set2
    return len(set1 & set2) / len(union) if union else 0.0

def levenshtein_distance(s1: str, s2: str) -> int:
    if len(s1) < len(s2): return levenshtein_distance(s2, s1)
    if len(s2) == 0: return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j+1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

def string_similarity(s1: str, s2: str) -> float:
    max_len = max(len(s1), len(s2))
    if max_len == 0: return 1.0
    return 1 - (levenshtein_distance(s1, s2) / max_len)

def detect_duplicates(cases: List[Dict], threshold: float = 0.7, name_only: bool = False) -> List[Tuple[Dict, Dict, Dict]]:
    duplicates = []
    for i in range(len(cases)):
        for j in range(i + 1, len(cases)):
            c1, c2 = cases[i], cases[j]
            name1, name2 = c1.get('用例标题', ''), c2.get('用例标题', '')
            name_sim = string_similarity(name1, name2)

            if name_only:
                if name_sim >= threshold:
                    duplicates.append((c1, c2, {'name_similarity': name_sim}))
                continue

            # Steps similarity (split by semicolon)
            s1 = set(x.strip() for x in c1.get('操作步骤', '').split('；') if x.strip())
            s2 = set(x.strip() for x in c2.get('操作步骤', '').split('；') if x.strip())
            # Compatibility with English semicolon
            if not s1: s1 = set(x.strip() for x in c1.get('操作步骤', '').split(';') if x.strip())
            if not s2: s2 = set(x.strip() for x in c2.get('操作步骤', '').split(';') if x.strip())
            steps_sim = jaccard_similarity(s1, s2)

            # Expected similarity (string)
            exp1, exp2 = c1.get('预期结果', ''), c2.get('预期结果', '')
            exp_sim = string_similarity(exp1, exp2)

            # Weighted overall similarity
            overall = (name_sim * 0.4 + steps_sim * 0.4 + exp_sim * 0.2)

            if overall >= threshold:
                duplicates.append((c1, c2, {
                    'overall': overall,
                    'name': name_sim,
                    'steps': steps_sim,
                    'expected': exp_sim
                }))
    return duplicates

def main():
    parser = argparse.ArgumentParser(description='检测重复测试用例')
    parser.add_argument('file', type=Path, help='Markdown 文件 (all_cases.md)')
    parser.add_argument('--threshold', type=float, default=0.7, help='相似度阈值 0-1 (默认 0.7)')
    parser.add_argument('--name-only', action='store_true', help='仅检查名称')
    args = parser.parse_args()

    if not args.file.exists():
        print(f"❌ 文件不存在: {args.file}")
        sys.exit(1)

    cases = parse_markdown_table(args.file)
    if not cases:
        print("❌ 无有效用例")
        sys.exit(1)

    print(f"正在检测 {len(cases)} 条用例 (阈值 {args.threshold})...")
    duplicates = detect_duplicates(cases, args.threshold, args.name_only)

    if not duplicates:
        print("✅ 未发现重复")
        return

    print(f"⚠️ 发现 {len(duplicates)} 对疑似重复:")
    print("="*60)
    for idx, (c1, c2, scores) in enumerate(duplicates, 1):
        print(f"\n[{idx}] 相似对 (综合: {scores.get('overall', scores.get('name_similarity', 0)):.2%})")
        print(f"  用例 1: {c1.get('用例标题')} (标签: {c1.get('标签')})")
        print(f"  用例 2: {c2.get('用例标题')} (标签: {c2.get('标签')})")
        if not args.name_only:
            print(f"  细节: 名称 {scores['name']:.2%} | 步骤 {scores['steps']:.2%} | 预期 {scores['expected']:.2%}")
    print("="*60)

if __name__ == '__main__':
    main()
