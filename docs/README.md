# TWU 文档中心

## 📋 核心规范

### 产物格式

- [artifact-formats.md](specs/artifact-formats.md) - **所有产物格式规范**（⭐ 核心）
  - 需求阶段：index.md、issues.md、clarified-requirements/index.md
  - 测试阶段：plan.md、{模块}/{点}.md、all_cases.md、export.xlsx
  - **核心原则**：所有过程产物统一使用 Markdown

### 测试用例

- [testcase-text-protocol-v0.1.md](specs/testcase-text-protocol-v0.1.md) - Markdown 文本协议
  - 用例文件格式：`## [P1] 标题`、`[TYPE]`、`[S1]`、`[E1]`
  - LLM 生成和人工编辑用

- [testcase-import-schema.md](specs/testcase-import-schema.md) - 平台导入 Schema
  - Excel 导出格式
  - TypeScript Interface 定义

- [testcase-plan-format.md](specs/testcase-plan-format.md) - 测试规划格式
  - plan.md 文件格式
  - ITEM（模块）和 POINT（测试点）层级

- [testcase-testtype-guide.md](specs/testcase-testtype-guide.md) - 测试类型选择指南

### 需求处理

- [requirement-issue-types.md](specs/requirement-issue-types.md) - 需求问题类型规范
  - issues.md 格式
  - 问题分类和识别要点

## 📂 文档结构

```
docs/
├── README.md                         # 本文件
├── specs/                            # 规范文档（6个）
│   ├── artifact-formats.md          # ⭐ 产物格式规范
│   ├── testcase-text-protocol-v0.1.md
│   ├── testcase-import-schema.md
│   ├── testcase-plan-format.md
│   ├── testcase-testtype-guide.md
│   └── requirement-issue-types.md
└── archive/                          # 归档文档
```

## 🎯 查找文档

**查看产物格式**：[artifact-formats.md](specs/artifact-formats.md)

**编写测试用例**：[testcase-text-protocol-v0.1.md](specs/testcase-text-protocol-v0.1.md)

**识别需求问题**：[requirement-issue-types.md](specs/requirement-issue-types.md)

**不使用 uv？**：[NO_UV_GUIDE.md](NO_UV_GUIDE.md) - pip + venv 替代方案

---

**核心原则**：
- 所有过程产物统一使用 Markdown
- Skill 和 Command 是独立的
- 分批生成、Git 纠偏、文件驱动
