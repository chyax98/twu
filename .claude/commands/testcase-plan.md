---
description: 生成测试规划
---

# /testcase-plan - 测试规划

识别测试项（ITEM）和测试点（POINT），生成结构化测试规划。

## 前置检查

1. **检查输入文件**
   ```bash
   ls clarified-requirements/index.md
   ```
   - 如果不存在，提示先执行 `/req-merge`

2. **检查已有规划**
   - 如果 `test-case/plan.md` 已存在，询问是覆盖还是增量更新

## 执行

调用 `testcase-planner` skill 执行以下步骤：
1. 识别业务模块（ITEM）
2. 识别测试场景（POINT）
3. 评估风险等级
4. 提炼测试关注点

详细执行逻辑见 `.claude/skills/testcase-planner/SKILL.md`

## 产物

- `test-case/plan.md` - 结构化测试规划

## 下一步

- 人工审核测试规划（检查 ITEM/POINT 划分）
- 执行 `/testcase-gen` 生成测试用例

## 用法

```bash
/testcase-plan              # 生成测试规划
/testcase-plan --force      # 强制覆盖已有规划
/testcase-plan --append     # 增量追加到已有规划
```
