---
description: 合并需求问题答案，生成完备需求
---

# /req-merge - 需求合并

将 `cleaned-requirements/issues.md` 中的问题答案整合到需求文档中，生成完备需求。

## 前置检查

检查以下文件是否存在：

```bash
ls cleaned-requirements/index.md
ls cleaned-requirements/issues.md
```

- 如果 `index.md` 不存在，提示先执行 `/req-parse`
- 如果 `issues.md` 不存在，提示先执行 `/req-test`

## 执行

调用 `req-merger` skill 执行以下步骤：

1. 读取 `cleaned-requirements/issues.md` 中的问题和答案
2. 检查答案完整性（所有 critical 问题必须已回答）
3. 将答案整合到需求文档中
4. 生成完备需求文档

详细执行逻辑见 `.claude/skills/req-merger/SKILL.md`

## 产物

- `clarified-requirements/index.md` - 完备需求文档
- `clarified-requirements/assets/` - 图片资源

## 下一步

- 人工审核完备需求
- 执行 `/testcase-plan` 进行测试规划

## 用法

```bash
/req-merge
```
