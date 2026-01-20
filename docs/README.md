# TWU 文档中心

## 📋 核心规范

### 产物格式

所有阶段的产物格式规范：
- 需求阶段：index.md、issues.md（在 cleaned-requirements/）、clarified-requirements/index.md
- 测试阶段：plan.md、{模块}/{点}.md、all_cases.md、export.xlsx

详见：`docs/specs/产物格式规范.md`

### 测试用例

测试用例使用 Markdown 文本协议 v0.2：
- 用例文件格式：`## [P1] 标题`、`[测试类型]`、`[测试步骤]`、`[预期结果]`
- 支持 LLM 生成和人工编辑
- 测试类型：12种（功能、兼容性、易用性、性能、稳定性、安全性、可靠性、效果（AI类、资源类）、效果（硬件器件类）、可维护性、可移植性、埋点）

详见：`docs/specs/测试用例文本协议.md`、`docs/specs/测试用例导入规范.md`

### 需求处理

需求问题类型规范：
- issues.md 格式
- 21种问题分类和识别要点

详见：`docs/specs/需求问题类型.md`

## 📂 文档结构

```
docs/
├── README.md                         # 本文件
├── specs/                            # 规范文档（5个）
│   ├── 产物格式规范.md
│   ├── 测试用例导入规范.md
│   ├── 测试用例文本协议.md
│   ├── 测试规划格式.md
│   └── 需求问题类型.md
├── 不使用uv指南.md
├── 多需求管理方案.md
└── 测试类型指南.md
```

---

**核心原则**：
- 所有过程产物统一使用 Markdown
- Skill 和 Command 是独立的
- 分批生成、Git 纠偏、文件驱动
