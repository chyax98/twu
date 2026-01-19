# TWU 文档中心

## 📋 核心规范

### 产物格式

所有阶段的产物格式规范：
- 需求阶段：index.md、issues.md（在 cleaned-requirements/）、clarified-requirements/index.md
- 测试阶段：plan.md、{模块}/{点}.md、all_cases.md、export.xlsx

### 测试用例

测试用例使用 Markdown 文本协议：
- 用例文件格式：`## [P1] 标题`、`[测试类型]`、`[测试步骤]`、`[预期结果]`
- 支持 LLM 生成和人工编辑
- Excel 导出格式和 TypeScript Interface 定义

### 需求处理

需求问题类型规范：
- issues.md 格式
- 问题分类和识别要点

## 📂 文档结构

```
docs/
├── README.md                         # 本文件
├── specs/                            # 规范文档（6个）
├── 不使用uv指南.md
├── 多需求管理方案.md
└── archive/                          # 归档文档
```

---

**核心原则**：
- 所有过程产物统一使用 Markdown
- Skill 和 Command 是独立的
- 分批生成、Git 纠偏、文件驱动
