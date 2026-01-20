# Docling 使用指南：VLM API 集成版

本文档详细说明如何配置 [Docling](https://github.com/DS4SD/docling) 使用**远程 API**（如 OpenAI GPT-4o, Claude, 或自建 vLLM）来进行文档图片的自动描述。

## 1. 为什么使用 API？

相比本地运行 VLM 模型，使用 API 的优势：
- **无需昂贵 GPU**：任何机器都能运行。
- **模型更强**：直接调用 GPT-4o 或 Claude 3.5 Sonnet 等顶级模型，图片理解能力远超本地小模型。
- **维护简单**：无需管理 PyTorch 环境和显存。

## 2. 环境准备

安装带有 VLM 支持的 Docling（虽然主要用 API，但基础 VLM 依赖仍需安装以处理图像预处理）：

```bash
uv add "docling[vlm]"
```

## 3. 核心配置：PictureDescriptionApiOptions

我们使用 `PictureDescriptionApiOptions` 替代本地的 `PictureDescriptionVlmOptions`。

### 3.1 关键参数

- `url`: API 端点 (例如 OpenAI 的 `https://api.openai.com/v1/chat/completions`)
- `headers`: 认证信息 (例如 `{"Authorization": "Bearer sk-..."}`)
- `params`: 模型参数 (例如 `{"model": "gpt-4o", "max_tokens": 500}`)
- `enable_remote_services=True`: **必须开启**，否则请求会被拦截。

### 3.2 针对不同类型图片的 Prompt 策略

为了让模型精准描述文档中不同类型的插图（图表、架构图、截图），我们使用智能分支 Prompt。

**推荐 Prompt:**
> "Analyze the image content. If it is a **chart or graph**, describe the data trends, axis labels, and key values in detail. If it is a **technical diagram**, explain the components and their relationships. If it is a **UI screenshot**, describe the layout and visible elements. For generic photos, briefly describe the scene. Be concise and factual."

## 4. 完整代码示例

将以下脚本保存为 `scripts/docling_api_demo.py`：

```python
import os
import logging
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    PictureDescriptionApiOptions
)

# 设置日志
logging.basicConfig(level=logging.INFO)

def parse_with_remote_vlm(file_path: str, output_dir: str = "output"):
    # 0. 检查 API Key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 错误: 请先设置环境变量 OPENAI_API_KEY")
        return

    # 1. 定义多用途 Prompt
    SMART_PROMPT = (
        "Analyze the image content. "
        "If it is a chart or graph, describe the data trends, axis labels, and key values in detail. "
        "If it is a diagram or architecture, explain the components and their relationships. "
        "If it is a UI screenshot, describe the layout and visible elements. "
        "Be concise and factual."
    )

    # 2. 配置 API 选项 (以 OpenAI GPT-4o 为例)
    api_options = PictureDescriptionApiOptions(
        url="https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        params={
            "model": "gpt-4o",        # 或 "gpt-4o-mini" 节省成本
            "temperature": 0.2,
            "max_tokens": 500
        },
        prompt=SMART_PROMPT,
        timeout=60  # 网络请求超时时间
    )

    # 3. 配置 PDF 管道
    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_picture_description = True       # 开启描述功能
    pipeline_options.enable_remote_services = True       # ⚠️ 必须开启远程服务权限
    pipeline_options.picture_description_options = api_options
    pipeline_options.generate_picture_images = True      # 保留图片对象

    # 4. 初始化转换器
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    # 5. 执行转换
    input_path = Path(file_path)
    print(f"🚀 开始解析: {input_path.name} (使用 Remote VLM)...")
    
    try:
        result = converter.convert(input_path)
        
        # 导出结果
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        md_file = output_path / f"{input_path.stem}.md"
        result.document.save_as_markdown(md_file)
        print(f"✅ 解析完成: {md_file}")
        
        # 打印部分预览
        print("\n--- 内容预览 ---")
        print(result.document.export_to_markdown()[:500])
        print(" কুক\n")

    except Exception as e:
        logging.error(f"❌ 解析失败: {e}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        parse_with_remote_vlm(sys.argv[1])
    else:
        print("Usage: python docling_api_demo.py <path_to_pdf>")
```

## 5. 适配其他 API (如 vLLM / Azure)

### vLLM (OpenAI 兼容接口)
如果你在本地或内网运行 vLLM:
```python
api_options = PictureDescriptionApiOptions(
    url="http://localhost:8000/v1/chat/completions",
    headers={"Authorization": "Bearer your-token"}, # 如果需要
    params={"model": "Qwen/Qwen2-VL-7B-Instruct"},
    prompt=SMART_PROMPT
)
```

### Azure OpenAI
Azure 需要略微不同的 Header 和 URL 结构：
```python
api_options = PictureDescriptionApiOptions(
    url="https://YOUR_RESOURCE.openai.azure.com/openai/deployments/YOUR_DEPLOYMENT/chat/completions?api-version=2024-02-15-preview",
    headers={
        "api-key": os.getenv("AZURE_OPENAI_KEY") # 注意 Header 名不同
    },
    params={"max_tokens": 500},
    prompt=SMART_PROMPT
)
```

## 6. 注意事项

1.  **成本控制**：处理包含大量图片的 PDF 时，API 调用次数会很多，请注意 GPT-4o 的成本。测试时建议使用 `gpt-4o-mini`。
2.  **数据隐私**：文档图片会被发送到 OpenAI 服务器。如果是敏感机密文档，请确保符合公司合规要求，或使用私有部署的 vLLM。
3.  **PDF 格式限制**：与本地模式一样，VLM 管道目前主要针对 PDF 生效。DOCX 建议转 PDF 后处理。