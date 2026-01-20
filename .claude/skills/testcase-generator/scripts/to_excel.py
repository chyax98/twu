#!/usr/bin/env python3
"""
将测试用例导出为 Excel 格式

基于 knowledge/2-specs/testcase-text-protocol-v0.1.md 规范
支持从标签格式的 Markdown 文件导出到 Excel

用法：
    python to_excel.py test-case/all_cases.md -o output.xlsx
    python to_excel.py test-case/ -o output.xlsx
"""

import sys
import argparse
from pathlib import Path
from typing import List, Dict, Optional

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("❌ 需要安装 openpyxl: `uv add openpyxl`")
    sys.exit(1)

from parse_text_protocol import parse_test_cases, TestCase


# Excel 列配置
EXCEL_COLUMNS = [
    {"field": "item", "header": "测试模块", "width": 20},
    {"field": "point", "header": "测试点", "width": 20},
    {"field": "title", "header": "用例标题", "width": 40},
    {"field": "priority", "header": "优先级", "width": 8, "center": True},
    {"field": "precondition", "header": "前置条件", "width": 25},
    {"field": "steps", "header": "操作步骤", "width": 50, "wrap": True},
    {"field": "expected", "header": "预期结果", "width": 40, "wrap": True},
    {"field": "test_type", "header": "测试类型", "width": 12, "center": True},
    {"field": "is_negative", "header": "类型", "width": 10, "center": True},
    {"field": "ai_generated", "header": "AI生成", "width": 10, "center": True},
]


class ExcelExporter:
    """Excel 导出器"""

    def __init__(self, sheet_name: str = "测试用例"):
        self.sheet_name = sheet_name
        self.wb = Workbook()
        self.ws = self.wb.active
        self.ws.title = sheet_name

    def export(self, cases_with_meta: List[Dict], output_file: Path):
        """
        导出测试用例到 Excel

        Args:
            cases_with_meta: 包含元数据的用例列表
            output_file: 输出文件路径
        """
        # 写入表头
        self._write_header()

        # 写入数据
        self._write_data(cases_with_meta)

        # 应用样式
        self._apply_styles()

        # 保存文件
        self.wb.save(output_file)
        print(f"✅ 导出成功: {output_file}")
        print(f"   总计 {len(cases_with_meta)} 个用例")

    def _write_header(self):
        """写入表头"""
        for col_idx, col_config in enumerate(EXCEL_COLUMNS, 1):
            cell = self.ws.cell(row=1, column=col_idx)
            cell.value = col_config["header"]
            cell.font = Font(bold=True, size=11)
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.font = Font(bold=True, color="FFFFFF", size=11)
            cell.alignment = Alignment(horizontal="center", vertical="center")

            # 设置列宽
            column_letter = get_column_letter(col_idx)
            self.ws.column_dimensions[column_letter].width = col_config["width"]

    def _write_data(self, cases_with_meta: List[Dict]):
        """写入数据"""
        for row_idx, case_data in enumerate(cases_with_meta, 2):
            for col_idx, col_config in enumerate(EXCEL_COLUMNS, 1):
                field = col_config["field"]
                value = case_data.get(field, "")

                cell = self.ws.cell(row=row_idx, column=col_idx)
                cell.value = value

                # 对齐方式
                if col_config.get("center"):
                    cell.alignment = Alignment(horizontal="center", vertical="center")
                elif col_config.get("wrap"):
                    cell.alignment = Alignment(wrap_text=True, vertical="top")
                else:
                    cell.alignment = Alignment(vertical="top")

    def _apply_styles(self):
        """应用样式"""
        # 添加边框
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for row in self.ws.iter_rows(min_row=1, max_row=self.ws.max_row, min_col=1, max_col=len(EXCEL_COLUMNS)):
            for cell in row:
                cell.border = thin_border


def case_to_excel_row(case: TestCase, item: str = "", point: str = "") -> Dict:
    """
    将测试用例对象转换为 Excel 行数据

    Args:
        case: 测试用例对象
        item: 测试模块名
        point: 测试点名

    Returns:
        Excel 行数据字典
    """
    # 步骤和预期结果用中文分号连接
    steps_str = "；".join(case.steps)
    expected_str = "；".join(case.expected)

    return {
        "item": item,
        "point": point,
        "title": case.title,
        "priority": case.priority,
        "precondition": case.precondition,
        "steps": steps_str,
        "expected": expected_str,
        "test_type": case.test_type,
        "is_negative": "是" if case.is_negative else "否",
        "ai_generated": "是",
    }


def collect_cases_from_file(file_path: Path) -> List[Dict]:
    """
    从单个文件收集用例

    Args:
        file_path: 文件路径

    Returns:
        包含元数据的用例列表
    """
    cases_with_meta = []

    try:
        cases = parse_test_cases(file_path, strict=False)

        # 从文件路径提取模块名和测试点名
        # 路径格式: test-case/{模块}/{测试点}.md
        parts = file_path.parts
        if len(parts) >= 2:
            item = parts[-2]  # 模块名
            point = file_path.stem  # 测试点名（不含扩展名）
        else:
            item = ""
            point = file_path.stem

        for case in cases:
            row_data = case_to_excel_row(case, item, point)
            cases_with_meta.append(row_data)

        print(f"✅ {item}/{point}: {len(cases)} 个用例")

    except Exception as e:
        print(f"⚠️  解析失败 {file_path}: {e}")

    return cases_with_meta


def collect_cases_from_directory(dir_path: Path) -> List[Dict]:
    """
    从目录收集所有用例

    Args:
        dir_path: 目录路径

    Returns:
        包含元数据的用例列表
    """
    all_cases = []

    # 遍历所有模块目录
    for item_dir in dir_path.iterdir():
        if not item_dir.is_dir():
            continue
        if item_dir.name.startswith('.'):
            continue

        # 遍历模块下的所有测试点文件
        for md_file in item_dir.glob('*.md'):
            if md_file.name in ['plan.md', 'all_cases.md']:
                continue

            cases = collect_cases_from_file(md_file)
            all_cases.extend(cases)

    return all_cases


def main():
    parser = argparse.ArgumentParser(description="将测试用例导出为 Excel 格式")
    parser.add_argument("input", help="输入文件或目录路径")
    parser.add_argument("-o", "--output", required=True, help="输出 Excel 文件路径")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        print(f"❌ 路径不存在: {input_path}")
        sys.exit(1)

    print(f"开始导出测试用例: {input_path}\n")

    # 收集用例
    if input_path.is_file():
        cases_with_meta = collect_cases_from_file(input_path)
    elif input_path.is_dir():
        cases_with_meta = collect_cases_from_directory(input_path)
    else:
        print(f"❌ 无效的路径: {input_path}")
        sys.exit(1)

    if not cases_with_meta:
        print("⚠️  没有找到任何测试用例")
        sys.exit(0)

    # 导出到 Excel
    exporter = ExcelExporter()
    exporter.export(cases_with_meta, output_path)


if __name__ == "__main__":
    main()
