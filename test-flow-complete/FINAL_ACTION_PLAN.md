# TWU 流程测试 - 最终行动计划

> **测试日期**: 2026-01-20
> **测试状态**: ✅ 完成
> **核心发现**: issues.md 内容质量是关键，需要 6 部分结构

---

## 📋 测试结论

### ✅ 流程设计合理性：通过

整体流程链路清晰：
```
req-parse → req-test → [产品编辑 issues.md] → req-merge → testcase-plan → testcase-gen
```

**验证通过的环节**：
- ✅ 需求解析（req-parse）：成功提取 Word 文档内容和图片
- ✅ 测试规划（testcase-plan）：正确拆分为 10 个测试项、60 个测试点
- ✅ 用例生成（testcase-gen）：格式规范，覆盖全面
- ✅ Git 纳入：所有产物可追溯

### ❌ 发现的核心问题

**问题 1：issues.md 内容质量不足** [Critical]

当前生成的 issues.md 格式：
```markdown
## 一、前因后果 (共 6 个问题)

### 🔴 P0 - 必须澄清

**1. 业务背景与目标**
- **问题**: 为什么要在"协商中"增加 Pending 属性？
- **当前状态**: 需求文档中仅说明"要增加"
- **影响**: 无法理解功能价值
- **建议**: 补充业务背景
```

**缺失的内容**：
- ❌ 没有位置引用（产品不知道去哪里看原文）
- ❌ 没有问题来源（产品不理解为什么要问）
- ❌ 没有"为什么要问这个问题"（产品不理解测试诉求）
- ❌ 没有具体的澄清内容列表（产品不知道要回答什么）
- ❌ 没有回答引导（产品不知道怎么回答）
- ❌ **没有回答字段**（产品无处填写答案）

**影响**：
- 产品拿到 issues.md 后不知道如何填写
- req-merge 无法解析回答（因为没有回答字段）
- 流程在"产品编辑 issues.md"环节断裂

---

## 🎯 必须修复的内容

### 修复 1：更新 req-tester/SKILL.md 规范

**位置**: `.claude/skills/req-tester/SKILL.md`

**需要增加的章节**：

```markdown
## 高质量 issues.md 的 6 部分结构

每个问题必须包含以下 6 部分：

### 1. 位置引用
```markdown
> 位置：第X页 - 章节名称
```

### 2. 问题来源
```markdown
**问题来源**：
需求文档XX位置提到"..."，但没有说明：
- 疑问点1
- 疑问点2
```

### 3. 为什么要问这个问题
```markdown
**为什么要问这个问题**：
作为测试人员，理解XX才能：
1. 设计合理的测试场景
2. 评估功能的优先级
3. 理解验收标准
```

### 4. 需要澄清的内容
```markdown
**需要澄清的内容**：
请补充以下信息：
1. XX：具体问题1？
2. XX：具体问题2？
```

### 5. 建议的回答方式
```markdown
**建议的回答方式**：
可以从以下角度回答：
- 角度1：示例
- 角度2：示例
```

### 6. 回答字段
```markdown
**回答**：
<!-- 请在此填写答案 -->

---
```
```

**完整示例**: 见 `test-flow-complete/cleaned-requirements/issues-GOOD-EXAMPLE.md`

### 修复 2：增加质量检查脚本

**位置**: `.claude/skills/req-tester/scripts/validate_issues.py`

```python
#!/usr/bin/env python3
"""
验证 issues.md 格式的脚本
"""

def validate_issue_quality(issue_text):
    """检查单个问题的质量"""
    checks = {
        "有位置引用": "位置：" in issue_text,
        "有问题来源": "问题来源" in issue_text,
        "有为什么要问": "为什么要问这个问题" in issue_text,
        "有澄清内容": "需要澄清的内容" in issue_text,
        "有回答引导": "建议的回答方式" in issue_text,
        "有回答区域": "**回答**" in issue_text
    }
    return all(checks.values()), checks

def validate_issues_md(file_path):
    """验证整个 issues.md 文件"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 按问题分割（假设每个问题以 ## 问题 N 开头）
    import re
    questions = re.split(r'\n## 问题 \d+', content)[1:]

    errors = []
    for i, question in enumerate(questions, 1):
        passed, checks = validate_issue_quality(question)
        if not passed:
            missing = [k for k, v in checks.items() if not v]
            errors.append(f"问题 {i} 缺失: {', '.join(missing)}")

    return errors

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("用法: python validate_issues.py <issues.md路径>")
        sys.exit(1)

    errors = validate_issues_md(sys.argv[1])
    if errors:
        print("❌ 格式验证失败：")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        print("✅ 格式验证通过")
```

### 修复 3：更新对话说明中的格式示例

**位置**: 技能对话返回内容

将当前的分类式格式改为逐条式格式，并包含 6 部分结构。

**对照表**：

| 项目 | 当前格式 | 修改后格式 |
|------|---------|-----------|
| 结构 | 维度 > 优先级 > 问题 | 问题 N [分类 · 优先级] |
| 位置引用 | ❌ 无 | ✅ 有 |
| 问题来源 | ❌ 无 | ✅ 有 |
| 为什么要问 | ❌ 无 | ✅ 有 |
| 澄清内容 | ⚠️ 有但模糊 | ✅ 具体列表 |
| 回答引导 | ❌ 无 | ✅ 有示例 |
| 回答字段 | ❌ 无 | ✅ 有 |

---

## 📊 其他发现的次要问题

### 问题 2：技能职责重叠 [Warning]

**现状**：
- `req-tester` 生成 issues.md
- `req-merger` Phase 1 也生成 issues.md

**建议**（选其一）：
- 方案 A：删除 req-tester，只用 req-merger
- 方案 B：req-tester 专注生成问题，req-merger 只负责合并回答

### 问题 3：产品回答规范缺失 [Warning]

**缺失的规范**：
- 产品在哪里填写回答？（直接编辑 issues.md）
- 回答格式是什么？（纯文本 or Markdown）
- 如何标记"已回答"？（删除注释 or 保留）
- 如何触发下一步？（输入命令 or 自然语言）

**建议**：
在 SKILL.md 中增加"产品填写指南"章节，提供示例和最佳实践。

### 问题 4：req-merge 输入输出契约未明确 [Warning]

**建议**：
- 定义 issues.md 的严格 Schema
- 明确必填字段和可选字段
- 增加错误处理和提示

---

## 🚀 实施优先级

### P0 - 必须立即修复（本周内）

1. ✅ **生成高质量示例** - 已完成
   - 文件：`test-flow-complete/cleaned-requirements/issues-GOOD-EXAMPLE.md`
   - 包含 12 个问题，完整展示 6 部分结构

2. ⏳ **更新 req-tester/SKILL.md**
   - 增加 6 部分结构说明
   - 提供完整示例
   - 明确必填字段

3. ⏳ **增加质量检查脚本**
   - 文件：`validate_issues.py`
   - 在 req-test 生成后自动校验
   - 报错时给出明确提示

### P1 - 建议本周完成

4. ⏳ **明确技能职责**
   - 确定 req-tester vs req-merger 的分工
   - 更新文档说明

5. ⏳ **补充产品填写规范**
   - 提供填写模板
   - 定义触发下一步的方式

### P2 - 后续优化

6. ⏳ **定义 req-merge 输入输出契约**
   - 编写 Schema 定义
   - 增加单元测试

---

## 📁 测试产物清单

### 已生成的分析报告

```
test-flow-complete/
├── VERIFICATION_REPORT.md          # 初始验证报告（300行）
├── AUDIT_REPORT.md                 # 责任分析报告（300行）
├── FLOW_ISSUES_REPORT.md           # 详细流程问题（388行）
├── FLOW_ISSUES_SUMMARY.md          # 问题总结（188行）
└── FINAL_ACTION_PLAN.md            # 本文件 - 行动计划
```

### 高质量示例

```
test-flow-complete/cleaned-requirements/
└── issues-GOOD-EXAMPLE.md          # 高质量示例（586行，12问题）
```

### 测试流程产物

```
test-flow-complete/
├── original-requirements/
│   └── 链路漏斗增加毛利.docx       # 原始需求（565KB）
├── cleaned-requirements/
│   ├── index.md                    # 清洗后需求（160行）
│   ├── issues.md                   # 问题清单（低质量版）
│   ├── issues.json                 # ❌ 不应存在
│   └── assets/                     # 7张截图
├── clarified-requirements/
│   └── index.md                    # 完备需求（520行）
└── test-case/
    ├── plan.md                     # 测试规划（10项60点）
    ├── summary.md                  # 用例统计
    ├── all_cases.md                # 所有用例合并
    └── {模块}/{测试点}.md           # 21个用例（演示版）
```

---

## ✅ 测试结论

### 流程可行性：✅ 通过

整体流程设计合理，工具链完整，可以实现：
- 从 Word 文档到测试用例的完整转换
- 分批生成，避免上下文溢出
- Git 管理，支持版本控制和纠偏

### 关键问题：issues.md 内容质量

**根本原因**：
req-tester 生成的 issues.md 缺少 6 部分结构，导致：
- 产品不知道如何填写回答
- req-merge 无法解析回答
- 流程在产品编辑环节断裂

**解决方案**：
1. 更新 SKILL.md 规范（增加 6 部分结构要求）
2. 提供高质量示例（已完成 ✅）
3. 增加质量检查脚本（待实施）

### 修复后的预期效果

产品拿到 issues.md 后能够：
1. ✅ 快速定位原文（有位置引用）
2. ✅ 理解问题背景（有问题来源 + 为什么要问）
3. ✅ 知道要回答什么（有具体的澄清内容列表）
4. ✅ 知道怎么回答（有回答方式建议和示例）
5. ✅ 知道在哪里填写（有明确的回答区域）

req-merge 能够：
1. ✅ 解析产品回答（有标准的回答字段）
2. ✅ 生成完备需求（基于结构化的问题和回答）

---

## 📌 下一步行动

### 立即行动（今天）

1. **复制高质量示例到知识库**
   ```bash
   cp test-flow-complete/cleaned-requirements/issues-GOOD-EXAMPLE.md \
      .claude/skills/req-tester/examples/
   ```

2. **更新 req-tester/SKILL.md**
   - 增加 6 部分结构说明
   - 引用高质量示例
   - 明确必填字段

3. **创建质量检查脚本**
   - 文件：`.claude/skills/req-tester/scripts/validate_issues.py`
   - 在生成后自动调用

### 本周内完成

4. **明确技能职责分工**
5. **补充产品填写规范**
6. **端到端测试验证**

---

**测试人**: AI Agent
**测试日期**: 2026-01-20
**测试状态**: ✅ 完成
**核心发现**: issues.md 需要 6 部分结构（位置、来源、为什么、澄清、引导、回答）
**修复优先级**: P0（必须立即修复）

---

## 附录：6 部分结构模板

```markdown
## 问题 1 [分类 · 优先级]
> 位置：第X页 - 章节名称

**问题来源**：
需求文档XX位置提到"..."，但没有说明：
- 疑问点1
- 疑问点2

**为什么要问这个问题**：
作为测试人员，理解XX才能：
1. 设计合理的测试场景
2. 评估功能的优先级
3. 理解验收标准

**需要澄清的内容**：
请补充以下信息：
1. XX：具体问题1？
2. XX：具体问题2？

**建议的回答方式**：
可以从以下角度回答：
- 角度1：示例
- 角度2：示例

**回答**：
<!-- 请在此填写答案 -->

---
```

参考完整示例：`test-flow-complete/cleaned-requirements/issues-GOOD-EXAMPLE.md`
