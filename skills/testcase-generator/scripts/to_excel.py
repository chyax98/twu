#!/usr/bin/env python3
"""
将 Markdown 测试用例转换为 Excel 格式 (基于 docs 规范)

Schema (ImportRow):
- 优先级: P1-P5
- 用例标题: string
- 操作步骤: string
- 预期结果: string
- 测试类型: 功能|兼容性|易用性|性能|稳定性|安全性|可靠性
- 前置条件: string (可选)
- 是否反向用例: 是|否 (可选)
- 标签: string (可选)
- 测试项: string (从文件路径提取)
- 测试点: string (从文件路径提取)
"""

import sys
import argparse
import re
from pathlib import Path
from typing import List, Dict

try:
    import yaml
except ImportError:
    yaml = None

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("❌ 需要安装 openpyxl: `uv add openpyxl`")
    sys.exit(1)

DEFAULT_CONFIG = {
    "sheet_name": "测试用例",
    "columns": [
        {"field": "测试项", "header": "测试模块", "width": 20},
        {"field": "测试点", "header": "测试点", "width": 20},
        {"field": "用例标题", "header": "用例标题", "width": 40},
        {"field": "优先级", "header": "优先级", "width": 8, "center": True},
        {"field": "前置条件", "header": "前置条件", "width": 25},
        {"field": "操作步骤", "header": "操作步骤", "width": 50, "wrap": True},
        {"field": "预期结果", "header": "预期结果", "width": 40, "wrap": True},
        {"field": "测试类型", "header": "测试类型", "width": 12, "center": True},
        {"field": "是否反向用例", "header": "类型", "width": 10, "center": True},
        {"field": "标签", "header": "标签", "width": 15},
    ]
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

def load_template(template_path: Path = None, input_dir: Path = None) -> dict:
    if yaml is None: return DEFAULT_CONFIG
    paths = []
    if template_path: paths.append(template_path)
    if input_dir: paths.append(input_dir / "export_template.yaml")

    for p in paths:
        if p.exists():
            try:
                with open(p, 'r') as f:
                    c = yaml.safe_load(f)
                    if c and "excel" in c: return c["excel"]
            except: pass
    return DEFAULT_CONFIG

def format_steps(val):
    if not val: return ""
    # 已经是字符串，按分号换行显示，增加可读性
    val = val.replace('；', ';')
    steps = [s.strip() for s in val.split(';') if s.strip()]
    return "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1))

def get_field_value(case: dict, col: dict, idx: int):
    field = col.get("field")
    if field == "_index": return idx
    val = case.get(field, "")
    
    ftype = col.get("type", "text")
    if ftype == "bool":
        return col.get("true_text", "Y") if val else col.get("false_text", "N")
    
    if field == "steps":
        return format_steps(val)
    
    return val

def to_excel(input_file, output_file, config):
    # 从 Markdown 文件读取用例
    cases = parse_markdown_table(input_file)

    if not cases:
        print("❌ 无用例数据")
        return

    wb = Workbook()
    ws = wb.active
    ws.title = config.get("sheet_name", "Cases")
    
    cols = config.get("columns", DEFAULT_CONFIG["columns"])
    headers = [c["header"] for c in cols]
    ws.append(headers)

    # Styles
    header_fill = PatternFill('solid', fgColor='4F81BD')
    header_font = Font(bold=True, color='FFFFFF')
    thin = Side(style='thin')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Header Style
    for i, cell in enumerate(ws[1], 1):
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.column_dimensions[get_column_letter(i)].width = cols[i-1].get("width", 15)

    # Data
    for i, case in enumerate(cases, 1):
        row = []
        for col in cols:
            row.append(get_field_value(case, col, i))
        ws.append(row)
        
        # Row Style
        for j, cell in enumerate(ws[ws.max_row], 0):
            cell.border = border
            c_cfg = cols[j]
            wrap = c_cfg.get("wrap", False)
            if c_cfg.get("center"):
                cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=wrap)
            else:
                cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=wrap)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    wb.save(output_file)
    print(f"✅ 导出成功: {output_file} ({len(cases)} 条)")

def main():
    parser = argparse.ArgumentParser(description='Markdown 测试用例转 Excel 工具')
    parser.add_argument("input", type=Path, help='输入 Markdown 文件 (all_cases.md)')
    parser.add_argument("-o", "--output", type=Path, required=True, help='输出 Excel 文件')
    parser.add_argument("-t", "--template", type=Path, help='Excel 模板配置文件')
    args = parser.parse_args()

    if not args.input.exists():
        print("❌ 输入不存在")
        sys.exit(1)

    config = load_template(args.template)
    to_excel(args.input, args.output, config)

if __name__ == "__main__":
    main()
