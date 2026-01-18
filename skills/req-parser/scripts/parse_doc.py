#!/usr/bin/env python3
"""
文档解析工具 (Docling Kernel)

功能：
- 扫描输入目录下的 PDF/DOCX
- 使用 Docling (或 PyPDF2) 转换为 Markdown
- 输出到指定目录

用法：
    uv run parse_doc.py --input-dir original-requirements --output-dir cleaned-requirements/chunks
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime

# 尝试导入核心库
docling_available = False
try:
    from docling.document_converter import DocumentConverter
    docling_available = True
except ImportError:
    pass

try:
    import PyPDF2
except ImportError:
    # 至少要有一个
    if not docling_available:
        print("❌ 错误：未安装 docling 或 PyPDF2。请执行 `uv add docling PyPDF2`")
        sys.exit(1)

def convert_with_docling(file_path: Path) -> str:
    if not docling_available: return None
    try:
        print(f"🚀 [Docling] 正在解析: {file_path.name}")
        converter = DocumentConverter()
        result = converter.convert(file_path)
        return result.document.export_to_markdown()
    except Exception as e:
        print(f"⚠️ [Docling] 失败: {e}")
        return None

def convert_with_pypdf2(file_path: Path) -> str:
    try:
        print(f"⚠️ [PyPDF2] 降级解析: {file_path.name}")
        text_parts = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            num_pages = len(reader.pages)
            for page_num in range(num_pages):
                page = reader.pages[page_num]
                text = page.extract_text()
                if text.strip():
                    text_parts.append(f"## Page {page_num + 1}\n\n{text}\n")
        return "\n".join(text_parts)
    except Exception as e:
        print(f"❌ [PyPDF2] 失败: {e}")
        return ""

def process_file(input_file: Path, output_dir: Path):
    output_path = output_dir / f"{input_file.name}.md"
    if output_path.exists():
        print(f"⏩ 已存在，跳过: {output_path.name}")
        return

    content = convert_with_docling(input_file)
    if not content:
        content = convert_with_pypdf2(input_file)
    
    if content:
        output_path.write_text(content, encoding='utf-8')
        print(f"✅ 已写入: {output_path}")
    else:
        print(f"❌ 解析失败，无法提取内容: {input_file.name}")

def main():
    parser = argparse.ArgumentParser(description="文档解析器")
    parser.add_argument("--input-dir", type=Path, required=True, help="输入目录")
    parser.add_argument("--output-dir", type=Path, required=True, help="输出目录")
    args = parser.parse_args()

    if not args.input_dir.exists():
        print(f"❌ 输入目录不存在: {args.input_dir}")
        sys.exit(1)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    
    supported_exts = {'.pdf', '.docx', '.doc', '.pptx'}
    found = False

    for f in args.input_dir.iterdir():
        if f.is_file() and f.suffix.lower() in supported_exts:
            found = True
            process_file(f, args.output_dir)
        elif f.is_file() and f.suffix.lower() in {'.md', '.txt'}:
            # 直接复制纯文本
            dest = args.output_dir / f.name
            dest.write_text(f.read_text(encoding='utf-8'), encoding='utf-8')
            print(f"📋 已复制文本: {f.name}")
            found = True

    if not found:
        print("ℹ️ 未发现支持的文档 (PDF/DOCX/MD/TXT)")

if __name__ == "__main__":
    main()
