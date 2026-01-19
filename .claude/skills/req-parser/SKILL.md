---
name: req-parser
description: 文档解析器 - 将 PDF/Word/图片等原始文档转换为标准 Markdown。当用户执行 /twu:req-parse 命令或需要解析需求文档时使用。支持 PDF、Word、纯文本、图片等多种格式。
allowed-tools: Read, Write, Bash, Glob
---

# 文档解析器（req-parser）

将 `original-requirements/` 目录下的各类文档解析为标准 Markdown 格式，统一输出到 `cleaned-requirements/`。

## 触发条件

- 用户执行 `/twu:req-parse` 命令
- 目录中存在需要解析的文档（PDF、Word、图片等）

## 支持格式

| 格式 | 扩展名 | 解析方式 |
|------|--------|----------|
| PDF | `.pdf` | Docling 解析，失败降级 PyPDF2 |
| Word | `.docx`, `.doc` | Docling 解析 |
| 纯文本 | `.txt`, `.md` | 直接复制 |
| 图片 | `.png`, `.jpg`, `.jpeg` | 多模态识别 + 复制到 assets |

## 执行流程

### Step 1: 扫描文件

```python
# 伪代码
files = glob("original-requirements/*")
for f in files:
    classify(f)  # 分类：需解析 / 直接复制 / 需OCR
```

**输出**：文件分类报告

### Step 2: 解析文档

**PDF/Word 文档**：

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir "original-requirements" \
  --output-dir "cleaned-requirements/chunks"
```

脚本逻辑：
1. 使用 Docling 进行高质量解析
2. 提取文本、表格、图片
3. 保持文档结构（标题、列表、段落）
4. 图片保存到 `assets/` 并生成引用

**纯文本/Markdown**：

直接复制到 `chunks/` 目录

**图片文件**：

1. 复制到 `cleaned-requirements/assets/`
2. 使用多模态能力生成描述
3. 创建对应的 `.md` 文件包含图片引用和描述

**⚠️ 多模态分析引导**：

在分析原型图或界面截图时，必须进行深度思考和详细描述：

1. **整体布局识别**：描述页面的整体结构（头部、主体、底部等）
2. **交互元素识别**：列出所有按钮、输入框、下拉框、链接等交互元素
3. **文本内容提取**：准确提取图片中的所有文字内容
4. **业务逻辑推理**：根据界面元素推理业务流程和功能意图
5. **状态识别**：识别不同状态（正常、禁用、错误、加载等）

**描述要求**：
- 使用结构化的 Markdown 格式（标题、列表、表格）
- 明确标注每个交互元素的位置和功能
- 提取所有可见的文字内容（包括按钮文字、提示文本等）
- 说明页面的业务场景和用户操作流程

### Step 3: 合并输出

```bash
# 按文件名排序合并所有 chunks
for f in $(ls cleaned-requirements/chunks/*.md | sort); do
  cat "$f" >> cleaned-requirements/index.md
  echo -e "\n---\n" >> cleaned-requirements/index.md
done
```

### Step 4: 验证结果

检查项：
- [ ] `index.md` 存在且非空
- [ ] 图片引用路径正确
- [ ] 无乱码或格式错误
- [ ] 原始文件都已处理

## 产物结构

```
cleaned-requirements/
├── index.md           # 合并后的完整需求文档
├── chunks/            # 解析片段（按原文件名）
│   ├── 01-功能需求.md
│   ├── 02-接口文档.md
│   └── 03-原型说明.md
└── assets/            # 图片资源
    ├── figure-1.png
    └── figure-2.png
```

## 停止点

✅ **解析完成**

**产物**：
- `cleaned-requirements/index.md`
- `cleaned-requirements/chunks/`
- `cleaned-requirements/assets/`

**下一步**：
- 在 UI 中查看解析结果
- 确认无误后执行 `/twu:req-test`

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| PDF 加密 | 提示用户提供解密密码 |
| 文件损坏 | 跳过并记录错误 |
| 编码问题 | 尝试自动检测编码（UTF-8, GBK, GB2312） |
| Docling 失败 | 降级使用 PyPDF2 |
| 图片识别失败 | 保留原图，添加"待补充"标记 |

## 脚本接口

### parse_doc.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir <输入目录> \
  --output-dir <输出目录> \
  [--force]  # 强制覆盖已有文件
```

**返回值**：
- 0: 成功
- 1: 部分失败（有文件无法解析）
- 2: 完全失败

**输出**：解析统计 JSON
```json
{
  "total": 5,
  "success": 4,
  "failed": 1,
  "failed_files": ["encrypted.pdf"]
}
```
