#!/usr/bin/env python3
"""
Markdown 表格格式验证工具（基于 docs 规范）

Schema (ImportRow):
- 优先级: P1-P5
- 用例标题: string
- 操作步骤: string
- 预期结果: string
- 测试类型: 功能|兼容性|易用性|性能|稳定性|安全性|可靠性
- 前置条件: string (可选)
- 是否反向用例: 是|否 (可选)
- 标签: string (可选)

用法：
    python validate.py cases.md
    python validate.py --single case.md
"""

import sys
import argparse
import re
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

def parse_markdown_table(file_path: Path) -> Tuple[List[Tuple[int, Dict]], List[ValidationError]]:
    """解析 Markdown 表格"""
    cases = []
    errors = []

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except Exception as e:
        errors.append(ValidationError(str(file_path), 0, "FILE_ERROR", f"无法读取文件: {e}"))
        return cases, errors

    # 查找表格
    in_table = False
    headers = []
    header_line_num = 0

    for line_num, line in enumerate(lines, 1):
        line = line.strip()

        # 跳过空行和注释
        if not line or line.startswith('#'):
            continue

        # 检测表格头
        if line.startswith('|') and '优先级' in line:
            in_table = True
            header_line_num = line_num
            # 解析表头
            headers = [h.strip() for h in line.split('|')[1:-1]]
            continue

        # 跳过分隔行
        if in_table and re.match(r'\|[\s\-:]+\|', line):
            continue

        # 解析数据行
        if in_table and line.startswith('|'):
            cells = [c.strip() for c in line.split('|')[1:-1]]

            if len(cells) != len(headers):
                errors.append(ValidationError(
                    str(file_path), line_num, "FORMAT_ERROR",
                    f"列数不匹配: 期望 {len(headers)} 列，实际 {len(cells)} 列"
                ))
                continue

            # 构建字典
            case = {}
            for i, header in enumerate(headers):
                case[header] = cells[i] if i < len(cells) else ""

            cases.append((line_num, case))

        # 表格结束
        if in_table and not line.startswith('|'):
            in_table = False

    return cases, errors

def validate_case(case: Dict, line_num: int, file_path: str) -> List[ValidationError]:
    """验证单个测试用例"""
    errors = []

    # 必填字段
    required_fields = ["优先级", "用例标题", "操作步骤", "预期结果", "测试类型"]
    for field in required_fields:
        if field not in case or not case[field].strip():
            errors.append(ValidationError(
                file_path, line_num, "MISSING_FIELD",
                f"缺少必填字段: {field}",
                case.get("用例标题", "")
            ))

    # 验证优先级
    if "优先级" in case:
        priority = case["优先级"].strip()
        if priority not in ["P1", "P2", "P3", "P4", "P5"]:
            errors.append(ValidationError(
                file_path, line_num, "INVALID_PRIORITY",
                f"无效的优先级: {priority}，应为 P1-P5",
                case.get("用例标题", "")
            ))

    # 验证测试类型
    if "测试类型" in case:
        test_type = case["测试类型"].strip()
        valid_types = ["功能", "兼容性", "易用性", "性能", "稳定性", "安全性", "可靠性"]
        if test_type not in valid_types:
            errors.append(ValidationError(
                file_path, line_num, "INVALID_TEST_TYPE",
                f"无效的测试类型: {test_type}",
                case.get("用例标题", "")
            ))

    # 验证是否反向用例
    if "是否反向用例" in case and case["是否反向用例"].strip():
        neg = case["是否反向用例"].strip()
        if neg not in ["是", "否"]:
            errors.append(ValidationError(
                file_path, line_num, "INVALID_NEG",
                f"'是否反向用例'应为'是'或'否'，当前值: {neg}",
                case.get("用例标题", "")
            ))

    return errors

def validate_file(file_path: Path) -> Tuple[int, List[ValidationError]]:
    """验证单个文件"""
    cases, parse_errors = parse_markdown_table(file_path)
    all_errors = parse_errors.copy()

    for line_num, case in cases:
        case_errors = validate_case(case, line_num, str(file_path))
        all_errors.extend(case_errors)

    return len(cases), all_errors

def main():
    parser = argparse.ArgumentParser(description="验证 Markdown 测试用例格式")
    parser.add_argument("file", help="要验证的 Markdown 文件")
    parser.add_argument("--single", action="store_true", help="验证单个文件")
    args = parser.parse_args()

    file_path = Path(args.file)
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        sys.exit(1)

    total_cases, errors = validate_file(file_path)

    if errors:
        print(f"❌ 发现 {len(errors)} 个错误:")
        for error in errors:
            print(f"  {error}")
        sys.exit(1)
    else:
        print(f"✅ 验证通过: {total_cases} 个用例")
        sys.exit(0)

if __name__ == "__main__":
    main()

