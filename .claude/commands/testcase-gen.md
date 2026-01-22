---
description: 生成测试用例
---

# /testcase-gen - 用例生成

根据测试规划生成结构化测试用例，覆盖正向、反向、边界场景。

## 前置检查

检查以下文件是否存在：

```bash
ls test-case/plan.md
ls clarified-requirements/index.md
```

- 如果 `plan.md` 不存在，提示先执行 `/testcase-plan`
- 如果 `clarified-requirements/` 不存在，提示先执行 `/req-merge`

## 执行

调用 `testcase-generator` skill 执行以下步骤：
1. 读取测试规划（plan.md）
2. 为每个 POINT 生成测试用例
3. 合并所有用例到 all_cases.md
4. 执行格式校验

详细执行逻辑见 `.claude/skills/testcase-generator/SKILL.md`

## 产物

- `test-case/{ITEM}/{POINT}.md` - 各测试点的用例文件
- `test-case/all_cases.md` - 所有用例汇总

## 下一步

- 人工审核测试用例
- 导出为 Excel 格式（可选）

## 用法

```bash
/testcase-gen              # 生成所有未生成的 POINT
```
