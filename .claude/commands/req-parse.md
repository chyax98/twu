---
description: 解析原始需求文档，转换为标准 Markdown 格式
---

# /twu:req-parse - 需求解析

将 `original-requirements/` 目录下的原始需求文档（PDF、Word、图片等）解析为标准 Markdown，输出到 `cleaned-requirements/` 目录。

## 前置检查

1. **检查目录结构**
   ```bash
   ls original-requirements/
   ```
   - 如果目录不存在或为空，提示用户先上传需求文档

2. **检查文件类型**
   - 支持：`.pdf`, `.docx`, `.doc`, `.txt`, `.md`, `.png`, `.jpg`
   - 不支持的文件类型会被跳过并警告

## 执行流程

### Step 1: 分析输入文件

扫描 `original-requirements/` 目录：
- 统计各类型文件数量
- 识别需要解析的文件（PDF/Word）
- 识别可直接使用的文件（MD/TXT）
- 识别需要 OCR 的图片文件

输出示例：
```
📁 发现 5 个文件：
  - PDF: 2 个（需解析）
  - Word: 1 个（需解析）
  - Markdown: 1 个（直接使用）
  - 图片: 1 个（需 OCR）
```

### Step 2: 执行解析

根据文件类型选择解析策略：

**PDF/Word 文档**：
```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir "original-requirements" \
  --output-dir "cleaned-requirements/chunks"
```

**纯文本/Markdown**：
直接复制到 `cleaned-requirements/chunks/`

**图片文件**：
使用多模态能力识别内容，生成对应的 Markdown 描述

### Step 3: 合并输出

将所有解析结果合并为 `cleaned-requirements/index.md`：

```bash
# 按文件名排序合并
cat cleaned-requirements/chunks/*.md > cleaned-requirements/index.md
```

### Step 4: 验证结果

检查输出文件：
- `cleaned-requirements/index.md` 是否存在
- 内容是否完整（对比源文件数量）
- 图片资源是否正确引用

## 停止点

✅ **解析完成**

**产物**：
- `cleaned-requirements/index.md`（主文档）
- `cleaned-requirements/chunks/`（解析片段）
- `cleaned-requirements/assets/`（图片资源）

**下一步**：
- 在 UI 中查看 `cleaned-requirements/index.md`
- 确认内容无误后执行 `/twu:req-test`

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| 目录为空 | 提示用户上传文档 |
| 解析失败 | 记录错误，尝试降级方案（如 PyPDF2） |
| 图片无法识别 | 保留原图，添加"待人工补充"标记 |
| 编码错误 | 尝试自动检测编码 |

## 用法

```bash
/twu:req-parse              # 解析所有文件
/twu:req-parse --force      # 强制重新解析（覆盖已有结果）
```
