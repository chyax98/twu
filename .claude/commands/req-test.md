---
description: 识别需求问题
---

# /req-test - 需求评审

识别需求文档中的模糊点、缺失点、矛盾点，生成结构化问题清单。

## 前置检查

检查 `cleaned-requirements/index.md` 是否存在。

如果不存在，提示用户先执行 `/req-parse`。

## 执行

调用 `req-tester` skill 执行以下步骤：
1. 多维度分析需求文档
2. 识别影响测试的问题
3. 生成结构化问题清单

详细执行逻辑见 `.claude/skills/req-tester/SKILL.md`

## 产物

- `cleaned-requirements/issues.md` - 结构化问题清单

## 下一步

- 测试工程师填写 `[产品回答]` 字段
- 执行 `/req-merge` 合并答案

## 用法

```bash
/req-test
```
