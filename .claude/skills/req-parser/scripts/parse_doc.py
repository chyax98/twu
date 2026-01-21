#!/usr/bin/env python3
"""
文档解析工具（改进版，支持跨平台和多种降级方案）

功能：
- 扫描输入目录下的 PDF/DOCX/DOC/PPTX
- 使用 Docling 转换为 Markdown（优先）
- 降级方案：PDF用PyPDF2，DOCX用python-docx
- 输出到指定目录

用法：
    uv run skills/req-parser/scripts/parse_doc.py --input-dir original-requirements --output-dir cleaned-requirements/chunks
"""

import argparse
import sys
from pathlib import Path

# 尝试导入核心库
docling_available = False
try:
    from docling.document_converter import DocumentConverter
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.datamodel.base_models import InputFormat
    from docling.document_converter import PdfFormatOption, WordFormatOption
    from docling.backend.docling_parse_backend import DoclingParseDocumentBackend
    from docling.pipeline_options import WordPipelineOptions
    docling_available = True
except ImportError:
    pass

pypdf2_available = False
try:
    import PyPDF2
    pypdf2_available = True
except ImportError:
    pass

python_docx_available = False
try:
    from docx import Document
    python_docx_available = True
except ImportError:
    pass


def convert_with_docling(file_path: Path) -> str:
    """使用 Docling 转换文档"""
    if not docling_available:
        return None
    try:
        print(f"🚀 [Docling] 正在解析: {file_path.name}")

        # 配置 PDF Pipeline 选项
        pipeline_options = PdfPipelineOptions()
        pipeline_options.generate_picture_images = True
        pipeline_options.generate_table_images = True
        pipeline_options.images_scale = 2.0

        # 配置 Word Pipeline 选项
        word_options = WordPipelineOptions()
        word_options.generate_picture_images = True

        # 创建格式选项
        format_options = {
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
            InputFormat.DOCX: WordFormatOption(pipeline_options=word_options),
        }

        converter = DocumentConverter(format_options=format_options)
        result = converter.convert(file_path)
        return result.document.export_to_markdown()
    except Exception as e:
        print(f"⚠️  [Docling] 失败: {e}")
        return None


def convert_pdf_with_pypdf2(file_path: Path) -> str:
    """使用 PyPDF2 转换 PDF"""
    if not pypdf2_available:
        return None
    try:
        print(f"⚠️  [PyPDF2] 降级解析 PDF: {file_path.name}")
        text_parts = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            num_pages = len(reader.pages)
            for page_num in range(num_pages):
                page = reader.pages[page_num]
                text = page.extract_text()
                if text.strip():
                    text_parts.append(f"## Page {page_num + 1}\n\n{text}\n")
        return "\n".join(text_parts) if text_parts else None
    except Exception as e:
        print(f"❌ [PyPDF2] 失败: {e}")
        return None


def convert_table_to_markdown(table) -> str:
    """将 Word 表格转换为 Markdown 表格"""
    rows = []
    for i, row in enumerate(table.rows):
        cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
        rows.append('| ' + ' | '.join(cells) + ' |')
        if i == 0:
            rows.append('| ' + ' | '.join(['---'] * len(cells)) + ' |')
    return '\n'.join(rows)


def convert_docx_with_python_docx(file_path: Path) -> str:
    """使用 python-docx 转换 DOCX"""
    if not python_docx_available:
        return None
    try:
        print(f"⚠️  [python-docx] 降级解析 DOCX: {file_path.name}")
        doc = Document(file_path)
        text_parts = []

        # 提取段落
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                if para.style.name.startswith('Heading'):
                    level = para.style.name.replace('Heading ', '')
                    if level.isdigit():
                        text_parts.append(f"{'#' * int(level)} {text}\n")
                    else:
                        text_parts.append(f"## {text}\n")
                else:
                    text_parts.append(f"{text}\n")

        # 提取表格
        for table in doc.tables:
            md_table = convert_table_to_markdown(table)
            text_parts.append(f"\n{md_table}\n")

        return "\n".join(text_parts) if text_parts else None
    except Exception as e:
        print(f"❌ [python-docx] 失败: {e}")
        return None


def process_file(input_file: Path, output_dir: Path):
    """处理单个文件"""
    output_path = output_dir / f"{input_file.stem}.md"
    if output_path.exists():
        print(f"⏩ 已存在，跳过: {output_path.name}")
        return

    # 优先使用 Docling
    content = convert_with_docling(input_file)

    # 根据文件类型选择降级方案
    if not content:
        suffix = input_file.suffix.lower()
        if suffix == '.pdf':
            content = convert_pdf_with_pypdf2(input_file)
        elif suffix in {'.docx', '.doc'}:
            content = convert_docx_with_python_docx(input_file)

    if content:
        output_path.write_text(content, encoding='utf-8')
        print(f"✅ 已写入: {output_path.name}")
    else:
        print(f"❌ 解析失败，无法提取内容: {input_file.name}")
        print(f"   提示: 请确保已安装依赖 (uv sync)")


def main():
    parser = argparse.ArgumentParser(description="文档解析器")
    parser.add_argument("--input-dir", type=Path, required=True, help="输入目录")
    parser.add_argument("--output-dir", type=Path, required=True, help="输出目录")
    args = parser.parse_args()

    if not args.input_dir.exists():
        print(f"❌ 输入目录不存在: {args.input_dir}")
        sys.exit(1)

    # 检查依赖
    if not (docling_available or pypdf2_available or python_docx_available):
        print("❌ 错误：未安装任何文档解析库")
        print("   请执行: uv sync")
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
            dest = args.output_dir / f"{f.stem}.md"
            dest.write_text(f.read_text(encoding='utf-8'), encoding='utf-8')
            print(f"📋 已复制文本: {f.name}")
            found = True

    if not found:
        print("ℹ️  未发现支持的文档 (PDF/DOCX/MD/TXT)")


if __name__ == "__main__":
    main()
