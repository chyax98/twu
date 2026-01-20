#!/usr/bin/env python3
"""
文档解析工具 - VLM 增强版 (Gemini 支持)

功能：
- 扫描输入目录下的 PDF/DOCX/DOC/PPTX
- 使用 Docling 转换为 Markdown
- 支持 VLM API 为图片生成描述（默认使用 Gemini）
- 支持为不同类型图片设置不同 prompt
- 降级方案：PDF用PyPDF2，DOCX用python-docx

用法：
    # 基础用法（无 VLM）
    uv run doclingpro_vlm.py --input-dir original-requirements --output-dir cleaned-requirements/chunks

    # 使用 Gemini（默认配置）
    uv run doclingpro_vlm.py --input-dir docs --output-dir output --vlm-api-key "your-key"

    # 启用智能图片分类
    uv run doclingpro_vlm.py --input-dir docs --output-dir output --vlm-api-key "your-key" --auto-classify

环境变量（可选）：
    VLM_API_URL - VLM API 地址 (默认: https://ai.hybgzs.com/gemini/v1/chat/completions)
    VLM_API_KEY - VLM API 密钥
    VLM_MODEL   - VLM 模型名称 (默认: gemini-2.5-flash-preview-05-20)
"""

import argparse
import base64
import os
import sys
from io import BytesIO
from pathlib import Path
from typing import Optional

# ============ 依赖检测 ============
docling_available = False
try:
    from docling.document_converter import DocumentConverter, PdfFormatOption, WordFormatOption
    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import (
        PdfPipelineOptions,
        PaginatedPipelineOptions,
        PictureDescriptionApiOptions,
    )
    from docling.pipeline.simple_pipeline import SimplePipeline
    from docling_core.types.doc import PictureItem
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

requests_available = False
try:
    import requests
    requests_available = True
except ImportError:
    pass


# ============ 默认配置 (Gemini) ============
DEFAULT_VLM_API_URL = "https://ai.hybgzs.com/chat/completions"
DEFAULT_VLM_MODEL = "gemini-2.5-flash-preview-05-20"


# ============ 图片类型 Prompt 配置 ============
IMAGE_PROMPTS = {
    "chart": "这是一张图表，请详细描述：1) 图表类型（柱状图/折线图/饼图等）2) X/Y轴含义 3) 数据趋势和关键数值 4) 图表想表达的核心信息",
    "table": "这是一张表格图片，请提取表格中的所有数据，尽量保持表格结构，用 Markdown 表格格式输出",
    "flowchart": "这是一张流程图/架构图，请描述：1) 图中的各个组件/节点 2) 它们之间的连接关系和数据流向 3) 整体流程的含义",
    "screenshot": "这是一张界面截图，请描述：1) 界面类型（网页/APP/系统界面）2) 主要功能区域 3) 关键按钮和文字内容",
    "formula": "这是一张包含公式/数学表达式的图片，请用 LaTeX 格式提取其中的公式",
    "default": "请用中文详细描述这张图片的内容，包括图片类型、主要元素、文字信息、数据（如有）等关键信息。",
}

CLASSIFY_PROMPT = """请判断这张图片的类型，只回答以下选项之一：
- chart（图表：柱状图、折线图、饼图等）
- table（表格）
- flowchart（流程图、架构图、思维导图）
- screenshot（界面截图）
- formula（公式、数学表达式）
- other（其他类型）

只回答一个词，不要解释。"""


class VLMClient:
    """VLM API 客户端"""
    
    def __init__(self, api_url: str, api_key: str, model: str, timeout: int = 120):
        self.api_url = api_url
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.debug = False  # 调试模式
    
    def call(self, image_data: bytes, prompt: str) -> Optional[str]:
        """调用 VLM API"""
        if not requests_available:
            print("⚠️  requests 库未安装，无法调用 VLM API")
            return None
        
        try:
            base64_image = base64.b64encode(image_data).decode('utf-8')
            
            headers = {
                "Content-Type": "application/json"
            }
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                        ]
                    }
                ],
                "max_tokens": 2000,
                "temperature": 0.1,
            }
            
            if self.debug:
                print(f"   🔧 DEBUG: POST {self.api_url}")
                print(f"   🔧 DEBUG: model={self.model}, prompt={prompt[:50]}...")
            
            response = requests.post(
                self.api_url, 
                headers=headers, 
                json=payload, 
                timeout=self.timeout
            )
            
            if self.debug:
                print(f"   🔧 DEBUG: status={response.status_code}")
                print(f"   🔧 DEBUG: response={response.text[:500] if response.text else '(empty)'}")
            
            response.raise_for_status()
            result = response.json()
            return result["choices"][0]["message"]["content"]
        except requests.exceptions.HTTPError as e:
            print(f"⚠️  VLM API HTTP 错误: {e}")
            print(f"   响应内容: {response.text[:300] if response.text else '(empty)'}")
            return None
        except Exception as e:
            print(f"⚠️  VLM API 调用失败: {e}")
            if 'response' in dir() and response:
                print(f"   响应内容: {response.text[:300] if response.text else '(empty)'}")
            return None
    
    def classify_image(self, image_data: bytes) -> str:
        """分类图片类型"""
        result = self.call(image_data, CLASSIFY_PROMPT)
        if result:
            result = result.strip().lower()
            for key in IMAGE_PROMPTS.keys():
                if key in result:
                    return key
        return "default"
    
    def describe_image(self, image_data: bytes, auto_classify: bool = True) -> str:
        """描述图片，可选自动分类"""
        if auto_classify:
            img_type = self.classify_image(image_data)
            print(f"   📷 图片类型: {img_type}")
            prompt = IMAGE_PROMPTS.get(img_type, IMAGE_PROMPTS["default"])
        else:
            prompt = IMAGE_PROMPTS["default"]
        
        return self.call(image_data, prompt)


def create_pdf_pipeline_options(vlm_client: Optional[VLMClient] = None) -> PdfPipelineOptions:
    """创建 PDF 管道配置"""
    options = PdfPipelineOptions()
    options.generate_picture_images = True
    options.images_scale = 2.0
    
    # 如果有 VLM 客户端，启用图片描述
    if vlm_client:
        options.enable_remote_services = True
        options.do_picture_description = True
        options.picture_description_options = PictureDescriptionApiOptions(
            url=vlm_client.api_url,
            headers={"Authorization": f"Bearer {vlm_client.api_key}"} if vlm_client.api_key else {},
            params={
                "model": vlm_client.model,
                "max_completion_tokens": 1000,
            },
            prompt=IMAGE_PROMPTS["default"],
            timeout=vlm_client.timeout,
        )
    
    return options


def create_docx_pipeline_options() -> PaginatedPipelineOptions:
    """创建 DOCX 管道配置"""
    options = PaginatedPipelineOptions()
    options.generate_picture_images = True
    options.images_scale = 2.0
    return options


def convert_with_docling(
    file_path: Path, 
    vlm_client: Optional[VLMClient] = None,
    auto_classify: bool = False
) -> Optional[str]:
    """使用 Docling 转换文档，可选 VLM 图片描述"""
    if not docling_available:
        return None
    
    try:
        suffix = file_path.suffix.lower()
        print(f"🚀 [Docling] 正在解析: {file_path.name}")
        
        format_options = {}
        
        if suffix == '.pdf':
            format_options[InputFormat.PDF] = PdfFormatOption(
                pipeline_options=create_pdf_pipeline_options(vlm_client if not auto_classify else None)
            )
        elif suffix in {'.docx', '.doc'}:
            format_options[InputFormat.DOCX] = WordFormatOption(
                pipeline_cls=SimplePipeline,
                pipeline_options=create_docx_pipeline_options(),
            )
        elif suffix == '.pptx':
            format_options[InputFormat.PPTX] = PdfFormatOption(
                pipeline_options=create_pdf_pipeline_options(vlm_client if not auto_classify else None)
            )
        
        converter = DocumentConverter(format_options=format_options) if format_options else DocumentConverter()
        result = converter.convert(file_path)
        doc = result.document
        
        # 如果启用了自动分类模式，后处理图片描述
        if vlm_client and auto_classify:
            print(f"   🔍 正在为图片生成智能描述...")
            picture_descriptions = {}
            
            for element, _level in doc.iterate_items():
                if isinstance(element, PictureItem):
                    if hasattr(element, 'image') and element.image:
                        try:
                            # 获取图片数据
                            if hasattr(element.image, 'pil_image') and element.image.pil_image:
                                buffer = BytesIO()
                                element.image.pil_image.save(buffer, format='PNG')
                                image_data = buffer.getvalue()
                                
                                # 智能分类并描述
                                description = vlm_client.describe_image(image_data, auto_classify=True)
                                if description:
                                    picture_descriptions[element.self_ref] = description
                        except Exception as e:
                            print(f"   ⚠️  图片处理失败: {e}")
            
            # 导出 Markdown 并插入图片描述
            markdown = doc.export_to_markdown()
            
            # 在 Markdown 中插入图片描述
            for ref, desc in picture_descriptions.items():
                # 尝试在图片引用后插入描述
                markdown += f"\n\n<!-- 图片描述 {ref} -->\n> **图片描述**: {desc}\n"
            
            return markdown
        
        return doc.export_to_markdown()
        
    except Exception as e:
        print(f"⚠️  [Docling] 失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def convert_pdf_with_pypdf2(file_path: Path) -> Optional[str]:
    """使用 PyPDF2 转换 PDF（降级方案）"""
    if not pypdf2_available:
        return None
    try:
        print(f"⚠️  [PyPDF2] 降级解析 PDF: {file_path.name}")
        text_parts = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    text_parts.append(f"## Page {page_num + 1}\n\n{text}\n")
        return "\n".join(text_parts) if text_parts else None
    except Exception as e:
        print(f"❌ [PyPDF2] 失败: {e}")
        return None


def convert_docx_with_python_docx(file_path: Path) -> Optional[str]:
    """使用 python-docx 转换 DOCX（降级方案）"""
    if not python_docx_available:
        return None
    try:
        print(f"⚠️  [python-docx] 降级解析 DOCX: {file_path.name}")
        doc = Document(file_path)
        text_parts = []

        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                if para.style and para.style.name.startswith('Heading'):
                    level = para.style.name.replace('Heading ', '')
                    if level.isdigit():
                        text_parts.append(f"{'#' * int(level)} {text}\n")
                    else:
                        text_parts.append(f"## {text}\n")
                else:
                    text_parts.append(f"{text}\n")

        return "\n".join(text_parts) if text_parts else None
    except Exception as e:
        print(f"❌ [python-docx] 失败: {e}")
        return None


def process_file(
    input_file: Path, 
    output_dir: Path, 
    vlm_client: Optional[VLMClient] = None,
    auto_classify: bool = False,
    force: bool = False
):
    """处理单个文件"""
    output_path = output_dir / f"{input_file.stem}.md"
    
    if output_path.exists() and not force:
        print(f"⏩ 已存在，跳过: {output_path.name} (使用 --force 覆盖)")
        return

    # 优先使用 Docling
    content = convert_with_docling(input_file, vlm_client, auto_classify)

    # 降级方案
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
        print(f"❌ 解析失败: {input_file.name}")


def main():
    parser = argparse.ArgumentParser(
        description="文档解析器 - VLM 增强版",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 基础解析（无 VLM）
  uv run doclingpro_vlm.py --input-dir docs --output-dir output

  # 使用 Gemini（只需提供 API key）
  uv run doclingpro_vlm.py --input-dir docs --output-dir output --vlm-api-key "your-key"

  # 启用智能图片分类（为不同类型图片使用不同 prompt）
  uv run doclingpro_vlm.py --input-dir docs --output-dir output --vlm-api-key "your-key" --auto-classify

  # 使用其他模型
  uv run doclingpro_vlm.py --input-dir docs --output-dir output \\
      --vlm-api-url "https://api.openai.com/v1/chat/completions" \\
      --vlm-api-key "sk-xxx" --vlm-model "gpt-4o"
        """
    )
    parser.add_argument("--input-dir", type=Path, required=True, help="输入目录")
    parser.add_argument("--output-dir", type=Path, required=True, help="输出目录")
    parser.add_argument("--vlm-api-url", type=str, 
                        default=os.environ.get("VLM_API_URL", DEFAULT_VLM_API_URL), 
                        help=f"VLM API 地址 (默认: {DEFAULT_VLM_API_URL})")
    parser.add_argument("--vlm-api-key", type=str, default=os.environ.get("VLM_API_KEY"),
                        help="VLM API 密钥 (或设置 VLM_API_KEY 环境变量)")
    parser.add_argument("--vlm-model", type=str, 
                        default=os.environ.get("VLM_MODEL", DEFAULT_VLM_MODEL),
                        help=f"VLM 模型名称 (默认: {DEFAULT_VLM_MODEL})")
    parser.add_argument("--vlm-timeout", type=int, default=120, help="VLM API 超时时间(秒)")
    parser.add_argument("--auto-classify", action="store_true", 
                        help="启用智能图片分类（先分类图片类型，再用对应 prompt 描述）")
    parser.add_argument("--force", action="store_true", help="强制覆盖已存在的文件")
    parser.add_argument("--debug", action="store_true", help="显示 API 调试信息")
    parser.add_argument("--single-file", type=Path, help="只处理单个文件")
    
    args = parser.parse_args()

    # 检查依赖
    if not (docling_available or pypdf2_available or python_docx_available):
        print("❌ 错误：未安装任何文档解析库")
        print("   请执行: uv add docling 或 uv sync")
        sys.exit(1)

    # 创建 VLM 客户端
    vlm_client = None
    if args.vlm_api_key:  # 只要有 API key 就启用 VLM
        if not requests_available:
            print("⚠️  警告：requests 库未安装，VLM 功能不可用")
        else:
            vlm_client = VLMClient(
                api_url=args.vlm_api_url,
                api_key=args.vlm_api_key,
                model=args.vlm_model,
                timeout=args.vlm_timeout,
            )
            vlm_client.debug = args.debug  # 设置调试模式
            print(f"🤖 VLM 已启用: {args.vlm_model}")
            print(f"   📡 API: {args.vlm_api_url}")
            if args.auto_classify:
                print(f"   📊 智能分类模式: 开启")

    # 单文件模式
    if args.single_file:
        if not args.single_file.exists():
            print(f"❌ 文件不存在: {args.single_file}")
            sys.exit(1)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        process_file(args.single_file, args.output_dir, vlm_client, args.auto_classify, args.force)
        return

    # 目录模式
    if not args.input_dir.exists():
        print(f"❌ 输入目录不存在: {args.input_dir}")
        sys.exit(1)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    supported_exts = {'.pdf', '.docx', '.doc', '.pptx'}
    found = False

    for f in sorted(args.input_dir.iterdir()):
        if f.is_file() and f.suffix.lower() in supported_exts:
            found = True
            process_file(f, args.output_dir, vlm_client, args.auto_classify, args.force)
        elif f.is_file() and f.suffix.lower() in {'.md', '.txt'}:
            dest = args.output_dir / f"{f.stem}.md"
            if not dest.exists() or args.force:
                dest.write_text(f.read_text(encoding='utf-8'), encoding='utf-8')
                print(f"📋 已复制: {f.name}")
            found = True

    if not found:
        print("ℹ️  未发现支持的文档 (PDF/DOCX/PPTX/MD/TXT)")


if __name__ == "__main__":
    main()
