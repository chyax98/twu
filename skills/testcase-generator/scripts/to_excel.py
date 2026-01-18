#!/usr/bin/env python3
"""
将 JSONL 测试用例转换为 Excel 格式 (Docsv2 schema)

Schema:
- item: 对应Excel"模块/测试项"
- point: 对应Excel"测试点/子项"
- name: 用例标题
- priority: 优先级
- steps: 步骤 (分号分隔字符串)
- expected: 预期结果 (字符串)
- neg: 是否反向 (bool)
"""

import json
import sys
import argparse
from pathlib import Path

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
        {"field": "item", "header": "测试模块", "width": 20},
        {"field": "point", "header": "测试点", "width": 20},
        {"field": "name", "header": "用例标题", "width": 40},
        {"field": "priority", "header": "优先级", "width": 8, "center": True},
        {"field": "pre", "header": "前置条件", "width": 25},
        {"field": "steps", "header": "操作步骤", "width": 50, "wrap": True},
        {"field": "expected", "header": "预期结果", "width": 40, "wrap": True},
        {"field": "neg", "header": "类型", "width": 10, "type": "bool", "true_text": "反向", "false_text": "正向", "center": True},
        {"field": "notes", "header": "备注", "width": 15},
    ]
}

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
    cases = []
    with open(input_file, 'r') as f:
        for line in f:
            if line.strip(): cases.append(json.loads(line))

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
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("-t", "--template", type=Path)
    args = parser.parse_args()
    
    if not args.input.exists():
        print("❌ 输入不存在")
        sys.exit(1)
        
    config = load_template(args.template)
    to_excel(args.input, args.output, config)

if __name__ == "__main__":
    main()
