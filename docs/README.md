# TWU 文档中心

## 📋 核心规范

### 产物格式

- [产物格式规范.md](specs/产物格式规范.md) - **所有产物格式规范**（⭐ 核心）
  - 需求阶段：index.md、issues.md、clarified-requirements/index.md
  - 测试阶段：plan.md、{模块}/{点}.md、all_cases.md、export.xlsx
  - **核心原则**：所有过程产物统一使用 Markdown

### 测试用例

- [测试用例文本协议.md](specs/测试用例文本协议.md) - Markdown 文本协议
  - 用例文件格式：`## [P1] 标题`、`[测试类型]`、`[测试步骤]`、`[预期结果]`
  - LLM 生成和人工编辑用

- [测试用例导入规范.md](specs/测试用例导入规范.md) - 平台导入 Schema
  - Excel 导出格式
  - TypeScript Interface 定义

- [测试规划格式.md](specs/测试规划格式.md) - 测试规划格式
  - plan.md 文件格式
  - ITEM（模块）和 POINT（测试点）层级

- [测试类型指南.md](specs/测试类型指南.md) - 测试类型选择指南

### 需求处理

- [需求问题类型.md](specs/需求问题类型.md) - 需求问题类型规范
  - issues.md 格式
  - 问题分类和识别要点

## 📂 文档结构

```
docs/
├── README.md                         # 本文件
├── specs/                            # 规范文档（6个）
│   ├── 产物格式规范.md               # ⭐ 产物格式规范
│   ├── 测试用例文本协议.md
│   ├── 测试用例导入规范.md
│   ├── 测试规划格式.md
│   ├── 测试类型指南.md
│   └── 需求问题类型.md
├── 不使用uv指南.md
├── 多需求管理方案.md
└── archive/                          # 归档文档
    └── 路径问题分析.md
```

## 🎯 查找文档

**查看产物格式**：[产物格式规范.md](specs/产物格式规范.md)

**编写测试用例**：[测试用例文本协议.md](specs/测试用例文本协议.md)

**识别需求问题**：[需求问题类型.md](specs/需求问题类型.md)

**不使用 uv？**：[不使用uv指南.md](不使用uv指南.md) - pip + venv 替代方案

---

**核心原则**：
- 所有过程产物统一使用 Markdown
- Skill 和 Command 是独立的
- 分批生成、Git 纠偏、文件驱动
