# VLM API 调用指南

本文档介绍如何在 Docling 文档解析工具中集成 VLM（视觉语言模型）来为文档中的图片生成描述。

## 目录

1. [概述](#概述)
2. [Docling 支持的 VLM 调用方式](#docling-支持的-vlm-调用方式)
3. [主流 VLM API 对比](#主流-vlm-api-对比)
4. [配置示例](#配置示例)
5. [在项目中是否需要使用 VLM](#在项目中是否需要使用-vlm)
6. [推荐方案](#推荐方案)

---

## 概述

### 什么是 VLM？

VLM（Vision Language Model）是能够理解图像内容并生成文本描述的多模态大模型。在文档解析场景中，VLM 可以：

- 识别并描述文档中的图表、表格截图、流程图等
- 提取图片中的文字信息（OCR 增强）
- 为 RAG 系统提供更丰富的图片上下文

### Docling 的 VLM 集成

Docling 2.68+ 版本支持通过 `PictureDescriptionApiOptions` 调用外部 VLM API 为文档中的图片生成描述。

**核心原理**：Docling 使用 **OpenAI 兼容格式** 调用 VLM API，即 `/v1/chat/completions` 端点。

---

## Docling 支持的 VLM 调用方式

### 方式一：本地内置模型（无需 API）

适合离线环境或对隐私要求高的场景。

```python
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    granite_picture_description,  # IBM Granite Vision 2B
    smolvlm_picture_description,  # SmolVLM 256M
)

pipeline_options = PdfPipelineOptions()
pipeline_options.do_picture_description = True
pipeline_options.picture_description_options = granite_picture_description
```

**支持的内置模型**：
| 模型 | 参数量 | 说明 |
|------|--------|------|
| `granite_picture_description` | 2B | IBM Granite Vision，效果较好 |
| `smolvlm_picture_description` | 256M | 超轻量，效果一般 |

**缺点**：小模型能力有限，生成的描述往往过于简单。

### 方式二：远程 API 调用（推荐）

通过 `PictureDescriptionApiOptions` 调用外部 VLM API。

```python
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    PictureDescriptionApiOptions,
)

pipeline_options = PdfPipelineOptions()
pipeline_options.enable_remote_services = True  # 必须开启！
pipeline_options.do_picture_description = True
pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="http://localhost:8000/v1/chat/completions",  # OpenAI 兼容端点
    headers={"Authorization": "Bearer YOUR_API_KEY"},
    params={"model": "MODEL_NAME", "max_completion_tokens": 500},
    prompt="请用中文详细描述这张图片的内容。",
    timeout=120,
)
```

**关键参数**：
| 参数 | 说明 |
|------|------|
| `url` | API 端点，必须是 OpenAI 兼容的 `/v1/chat/completions` |
| `headers` | HTTP 请求头，用于认证 |
| `params` | 传递给 API 的参数（model, temperature 等） |
| `prompt` | 发送给 VLM 的提示词 |
| `timeout` | 请求超时时间（秒） |

---

## 主流 VLM API 对比

### 1. 阿里云通义千问 Qwen-VL（推荐）

**优势**：
- 原生支持 OpenAI 兼容格式
- 中文理解能力强
- 价格便宜（输入 ¥0.003/千Token）

**API 信息**：
| 项目 | 值 |
|------|-----|
| 端点 | `https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` |
| 模型 | `qwen-vl-max`、`qwen-vl-plus`、`qwen3-vl-plus` |
| 认证 | `Authorization: Bearer {API_KEY}` |

**配置示例**：
```python
pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": "Bearer sk-xxxxxxxx"},
    params={
        "model": "qwen-vl-max",
        "max_tokens": 1000,
    },
    prompt="请用中文详细描述这张图片，包括图片类型、主要内容、文字信息等。",
    timeout=120,
)
```

### 2. 字节跳动豆包 Doubao-Vision

**优势**：
- 视觉理解能力强
- 支持复杂图表识别
- 原生支持 OpenAI 兼容格式

**API 信息**：
| 项目 | 值 |
|------|-----|
| 端点 | `https://ark.cn-beijing.volces.com/api/v3/chat/completions` |
| 模型 | `doubao-1-5-vision-pro-32k-250115` |
| 认证 | `Authorization: Bearer {API_KEY}` |

**配置示例**：
```python
pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="https://ark.cn-beijing.volces.com/api/v3/chat/completions",
    headers={"Authorization": "Bearer {YOUR_ARK_API_KEY}"},
    params={
        "model": "doubao-1-5-vision-pro-32k-250115",  # 需要在火山方舟创建推理接入点
        "max_tokens": 1000,
    },
    prompt="请用中文详细描述这张图片，包括图片类型、主要内容、文字信息等。",
    timeout=120,
)
```

**注意**：豆包需要先在[火山方舟](https://www.volcengine.com/product/ark)创建推理接入点，获取 endpoint_id 作为 model 参数。

### 3. OpenAI GPT-4o

**优势**：
- 效果最好
- 原生 OpenAI 格式

**缺点**：
- 价格较贵
- 需要海外网络

**配置示例**：
```python
pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="https://api.openai.com/v1/chat/completions",
    headers={"Authorization": "Bearer sk-xxxxxxxx"},
    params={
        "model": "gpt-4o",
        "max_tokens": 1000,
    },
    prompt="Describe this image in detail, including the type of image, main content, and any text information.",
    timeout=120,
)
```

### 4. Google Gemini

**注意**：Gemini 原生 API 格式与 OpenAI 不同，需要使用 OpenAI 兼容层。

**方式 A：使用 Vertex AI OpenAI 兼容端点**
```python
# 需要 Google Cloud 认证
pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="https://us-central1-aiplatform.googleapis.com/v1beta1/projects/{PROJECT_ID}/locations/us-central1/endpoints/openapi/chat/completions",
    headers={"Authorization": "Bearer {ACCESS_TOKEN}"},
    params={"model": "google/gemini-2.0-flash"},
    prompt="描述这张图片",
    timeout=120,
)
```

**方式 B：使用第三方代理（如 LiteLLM）**

如果你的代理服务（如 `ai.hybgzs.com`）支持 OpenAI 兼容格式，需要确认正确的端点路径。

---

## 配置示例

### 完整代码示例（使用千问）

```python
from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    PictureDescriptionApiOptions,
)

# 配置 VLM
pipeline_options = PdfPipelineOptions()
pipeline_options.enable_remote_services = True
pipeline_options.do_picture_description = True
pipeline_options.generate_picture_images = True
pipeline_options.images_scale = 2.0

pipeline_options.picture_description_options = PictureDescriptionApiOptions(
    url="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": "Bearer sk-xxxxxxxx"},
    params={
        "model": "qwen-vl-max",
        "max_tokens": 1000,
    },
    prompt="请用中文详细描述这张图片，包括：1) 图片类型 2) 主要内容 3) 文字信息 4) 数据趋势（如有）",
    timeout=120,
)

# 创建转换器
converter = DocumentConverter(
    format_options={
        InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
    }
)

# 转换文档
result = converter.convert("your_document.pdf")
markdown = result.document.export_to_markdown()
print(markdown)
```

### 环境变量配置

推荐使用环境变量管理 API 密钥：

```bash
# .env 文件
DASHSCOPE_API_KEY=sk-xxxxxxxx
# 或
VOLCENGINE_API_KEY=xxxxxxxx
```

```python
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("DASHSCOPE_API_KEY")
```

---

## 在项目中是否需要使用 VLM

### 需要使用 VLM 的场景

1. **文档包含大量图表**：如数据分析报告、财务报表
2. **需要提取图片中的文字**：如截图、扫描件
3. **RAG 应用需要图片上下文**：让 LLM 能够回答关于图片的问题
4. **流程图/架构图理解**：需要描述图中的组件和关系

### 不需要使用 VLM 的场景

1. **纯文本文档**：没有图片或图片不重要
2. **图片仅为装饰**：如 logo、分隔线
3. **对成本敏感**：VLM 调用会增加处理时间和费用
4. **离线环境**：无法访问外部 API

### 成本估算

以处理 100 页 PDF（每页 1 张图片）为例：

| 模型 | 单次调用成本 | 100 张图片成本 |
|------|-------------|---------------|
| Qwen-VL-Max | ~¥0.01 | ~¥1 |
| Doubao-Vision | ~¥0.003 | ~¥0.3 |
| GPT-4o | ~$0.02 | ~$2 |

---

## 推荐方案

### 方案一：阿里云千问（推荐）

**适用场景**：大多数场景，性价比最高

```python
PictureDescriptionApiOptions(
    url="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}"},
    params={"model": "qwen-vl-max", "max_tokens": 1000},
    prompt="请用中文详细描述这张图片的内容。",
    timeout=120,
)
```

**获取 API Key**：
1. 访问 [阿里云百炼](https://bailian.console.aliyun.com/)
2. 开通服务并创建 API Key

### 方案二：字节豆包

**适用场景**：需要更强的视觉理解能力

```python
PictureDescriptionApiOptions(
    url="https://ark.cn-beijing.volces.com/api/v3/chat/completions",
    headers={"Authorization": f"Bearer {os.getenv('VOLCENGINE_API_KEY')}"},
    params={"model": "{YOUR_ENDPOINT_ID}", "max_tokens": 1000},
    prompt="请用中文详细描述这张图片的内容。",
    timeout=120,
)
```

**获取 API Key**：
1. 访问 [火山方舟](https://www.volcengine.com/product/ark)
2. 创建推理接入点，选择 `doubao-1-5-vision-pro` 模型
3. 获取 API Key 和 Endpoint ID

### 方案三：不使用 VLM

如果图片描述不是必需的，可以只使用 Docling 的基础功能：

```python
from docling.document_converter import DocumentConverter

converter = DocumentConverter()
result = converter.convert("your_document.pdf")
markdown = result.document.export_to_markdown()
```

---

## 常见问题

### Q: API 返回 HTML 而不是 JSON？

**原因**：API 端点路径不正确，返回了网页而不是 API 响应。

**解决**：确认 API 端点是否正确，例如：
- 千问：`https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions`
- 豆包：`https://ark.cn-beijing.volces.com/api/v3/chat/completions`

### Q: 如何为不同类型的图片使用不同的 prompt？

Docling 目前不支持按图片类型动态切换 prompt。如需此功能，可以：
1. 使用后处理方式：先提取图片，再单独调用 VLM
2. 参考 `doclingpro_vlm.py` 脚本中的实现

### Q: DOCX 文档的图片描述不工作？

目前 Docling 的 `do_picture_description` 主要支持 PDF 格式。DOCX 需要使用后处理方式。

---

## 参考资料

- [Docling 官方文档](https://docling-project.github.io/docling/)
- [阿里云百炼 API 文档](https://help.aliyun.com/zh/model-studio/vision)
- [火山方舟 API 文档](https://www.volcengine.com/docs/82379)
- [OpenAI Vision API](https://platform.openai.com/docs/guides/vision)
