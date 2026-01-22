---
description: 解析原始需求文档
---

# /req-parse - 需求解析

解析 `original-requirements/` 中的各种格式文档（PDF、Word、图片等），生成统一的 Markdown 格式。

## 前置检查

```bash
ls original-requirements/
```

- 如果目录不存在或为空，提示用户先上传需求文档
- 支持格式：`.pdf`, `.docx`, `.doc`, `.txt`, `.md`, `.png`, `.jpg`

## 执行

调用 `req-parser` skill 执行以下步骤：
1. 扫描并识别文件类型
2. 调用解析脚本处理文件
3. 合并所有片段到 index.md
4. 验证结果

详细执行逻辑见 `.claude/skills/req-parser/SKILL.md`

## 产物

- `cleaned-requirements/index.md` - 完整的需求文档
- `cleaned-requirements/chunks/` - 各文件的解析片段
- `cleaned-requirements/assets/` - 提取的图片资源

## 下一步

- 人工审核 index.md（检查图片描述、表格、格式）
- 执行 `/req-test` 进行需求评审

## 用法

```bash
/req-parse              # 解析所有文件
/req-parse --force      # 强制重新解析（覆盖已有结果）
```
