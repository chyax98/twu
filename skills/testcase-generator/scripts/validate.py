#!/usr/bin/env python3
"""
测试用例文本协议验证工具

基于 knowledge/2-specs/testcase-text-protocol-v0.1.md 规范
验证测试用例文件是否符合标签格式要求

用法：
    python validate.py test-case/模块/测试点.md
    python validate.py test-case/  # 验证整个目录
"""

import sys
import argparse
from pathlib import Path
from typing import List, Tuple
from parse_text_protocol import TextProtocolParser, ParseError, TestCase


class ValidationResult:
    """验证结果"""
    def __init__(self):
        self.total_files = 0
        self.total_cases = 0
        self.errors: List[Tuple[str, ParseError]] = []
        self.warnings: List[Tuple[str, str]] = []

    def add_error(self, file_path: str, error: ParseError):
        """添加错误"""
        self.errors.append((file_path, error))

    def add_warning(self, file_path: str, message: str):
        """添加警告"""
        self.warnings.append((file_path, message))

    def is_success(self) -> bool:
        """是否验证成功"""
        return len(self.errors) == 0

    def print_summary(self):
        """打印摘要"""
        print(f"\n{'='*60}")
        print(f"验证完成")
        print(f"{'='*60}")
        print(f"文件数: {self.total_files}")
        print(f"用例数: {self.total_cases}")
        print(f"错误数: {len(self.errors)}")
        print(f"警告数: {len(self.warnings)}")

        if self.errors:
            print(f"\n❌ 发现 {len(self.errors)} 个错误:")
            for file_path, error in self.errors:
                print(f"  {file_path}:{error.line_number} {error.message}")

        if self.warnings:
            print(f"\n⚠️  发现 {len(self.warnings)} 个警告:")
            for file_path, message in self.warnings:
                print(f"  {file_path}: {message}")

        if self.is_success():
            print(f"\n✅ 所有用例验证通过")
        else:
            print(f"\n❌ 验证失败")


def validate_file(file_path: Path, result: ValidationResult):
    """
    验证单个文件

    Args:
        file_path: 文件路径
        result: 验证结果对象
    """
    result.total_files += 1

    # 使用非严格模式，收集所有错误
    parser = TextProtocolParser(strict=False)

    try:
        cases = parser.parse_file(file_path)
        result.total_cases += len(cases)

        # 收集解析过程中的错误
        for error in parser.errors:
            result.add_error(str(file_path), error)

        # 额外的业务规则验证
        for case in cases:
            # 验证用例标题必须以"验证"开头
            if not case.title.startswith("验证"):
                result.add_warning(
                    str(file_path),
                    f"Line {case.line_number}: 用例标题建议以'验证'开头: {case.title}"
                )

    except ParseError as e:
        result.add_error(str(file_path), e)
    except Exception as e:
        result.add_error(str(file_path), ParseError(f"未知错误: {e}"))


def validate_directory(dir_path: Path, result: ValidationResult):
    """
    验证目录下的所有测试用例文件

    Args:
        dir_path: 目录路径
        result: 验证结果对象
    """
    # 查找所有 .md 文件（排除 plan.md 和 all_cases.md）
    md_files = []
    for item_dir in dir_path.iterdir():
        if not item_dir.is_dir():
            continue
        if item_dir.name.startswith('.'):
            continue

        for md_file in item_dir.glob('*.md'):
            if md_file.name not in ['plan.md', 'all_cases.md']:
                md_files.append(md_file)

    if not md_files:
        print(f"⚠️  目录 {dir_path} 中没有找到测试用例文件")
        return

    print(f"找到 {len(md_files)} 个测试用例文件")

    for md_file in md_files:
        print(f"验证: {md_file}")
        validate_file(md_file, result)


def main():
    parser = argparse.ArgumentParser(description="验证测试用例文本协议格式")
    parser.add_argument("path", help="要验证的文件或目录路径")
    args = parser.parse_args()

    path = Path(args.path)
    if not path.exists():
        print(f"❌ 路径不存在: {path}")
        sys.exit(1)

    result = ValidationResult()

    if path.is_file():
        validate_file(path, result)
    elif path.is_dir():
        validate_directory(path, result)
    else:
        print(f"❌ 无效的路径: {path}")
        sys.exit(1)

    result.print_summary()
    sys.exit(0 if result.is_success() else 1)


if __name__ == "__main__":
    main()
