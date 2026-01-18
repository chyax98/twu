#!/usr/bin/env python3
"""
JSONL 格式验证工具（基于 docsv2 规范）

Schema:
- scene: string
- name: string (以"验证"开头)
- priority: string (P1-P5)
- neg: boolean
- pre: string (分号分隔)
- steps: string (分号分隔)
- expected: string
- notes: string (可选)

用法：
    python validate.py cases.jsonl
    python validate.py --single case.jsonl
"""

import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Tuple
from collections import Counter

class ValidationError:
    def __init__(self, file_path: str, line_num: int, error_type: str, message: str, case_id: str = None):
        self.file_path = file_path
        self.line_num = line_num
        self.error_type = error_type
        self.message = message
        self.case_id = case_id

    def __str__(self):
        id_str = f" {self.case_id}" if self.case_id else ""
        return f"{self.file_path}:{self.line_num}{id_str} [{self.error_type}] {self.message}"

def load_jsonl(file_path: Path) -> Tuple[List[Tuple[int, Dict]], List[ValidationError]]:
    objects = []
    errors = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                try:
                    obj = json.loads(line)
                    objects.append((line_num, obj))
                except json.JSONDecodeError as e:
                    errors.append(ValidationError(str(file_path), line_num, "语法错误", f"JSON 解析失败：{e}"))
    except Exception as e:
        errors.append(ValidationError(str(file_path), 0, "文件错误", f"无法读取文件：{e}"))
    return objects, errors

def validate_business_rules(objects: List[Tuple[int, Dict]], file_path: Path) -> Tuple[List[ValidationError], List[ValidationError]]:
    errors = []
    warnings = []
    
    # docsv2 Schema
    required_fields = ['scene', 'name', 'priority', 'neg', 'pre', 'steps', 'expected']
    
    # 规则 1：名称唯一性
    names = [obj.get('name') for _, obj in objects if 'name' in obj]
    name_counts = Counter(names)
    for dup_name, count in name_counts.items():
        if count > 1:
            line_nums = [ln for ln, obj in objects if obj.get('name') == dup_name]
            errors.append(ValidationError(str(file_path), line_nums[0], "重复名称", f"用例名称 '{dup_name}' 重复"))

    for line_num, obj in objects:
        case_name = obj.get('name', '?')

        # 规则 2：必填字段
        for field in required_fields:
            if field not in obj:
                errors.append(ValidationError(str(file_path), line_num, "缺少字段", f"缺少必填字段 '{field}'", case_name))

        # 规则 3：优先级
        if 'priority' in obj:
            if obj['priority'] not in {'P1', 'P2', 'P3', 'P4', 'P5'}:
                errors.append(ValidationError(str(file_path), line_num, "优先级错误", f"应为 P1-P5，实际：{obj['priority']}", case_name))

        # 规则 4：neg 类型
        if 'neg' in obj and not isinstance(obj['neg'], bool):
            errors.append(ValidationError(str(file_path), line_num, "类型错误", "neg 应为 boolean", case_name))

        # 规则 5：名称规范
        if 'name' in obj and not obj['name'].startswith("验证"):
            warnings.append(ValidationError(str(file_path), line_num, "名称规范", "建议以 '验证' 开头", case_name))

        # 规则 6：步骤规范 (string + 分号)
        if 'steps' in obj:
            if not isinstance(obj['steps'], str):
                errors.append(ValidationError(str(file_path), line_num, "类型错误", "steps 应为 string", case_name))
            elif "；" not in obj['steps'] and ";" not in obj['steps'] and len(obj['steps'].split()) < 2:
                 warnings.append(ValidationError(str(file_path), line_num, "步骤规范", "建议包含多个步骤，使用分号分隔", case_name))

        # 规则 7：前置条件 (string)
        if 'pre' in obj and not isinstance(obj['pre'], str):
             errors.append(ValidationError(str(file_path), line_num, "类型错误", "pre 应为 string", case_name))

    return errors, warnings

def main():
    parser = argparse.ArgumentParser(description='JSONL 验证工具 (docsv2)')
    parser.add_argument('files', nargs='+', help='JSONL 文件')
    parser.add_argument('--single', action='store_true', help='单文件模式（失败时直接退出）')
    args = parser.parse_args()

    all_files = []
    for pattern in args.files:
        p = Path(pattern)
        if p.is_file():
            all_files.append(p)
        else:
            parent = p.parent if p.parent.exists() else Path('.')
            all_files.extend(parent.glob(p.name))

    if not all_files:
        print("❌ 未找到文件")
        sys.exit(1)

    total_obj = 0
    all_errs = []
    all_warns = []

    for f in all_files:
        objs, errs = load_jsonl(f)
        total_obj += len(objs)
        all_errs.extend(errs)
        if not errs:
            e, w = validate_business_rules(objs, f)
            all_errs.extend(e)
            all_warns.extend(w)

            if e:
                 print(f"❌ {f}: {len(e)} 个错误")
            elif w:
                 print(f"⚠️  {f}: {len(w)} 个警告")
            else:
                 print(f"✅ {f}: 通过")
        else:
             print(f"❌ {f}: 语法错误")

    if all_errs:
        print("\n=== 错误详情 ===")
        for e in all_errs:
            print(str(e))
        sys.exit(1)
    
    if all_warns:
        print("\n=== 警告详情 ===")
        for w in all_warns:
            print(str(w))

    print(f"\n✅ 验证通过: {len(all_files)} 个文件, {total_obj} 条用例")
    sys.exit(0)

if __name__ == '__main__':
    main()
