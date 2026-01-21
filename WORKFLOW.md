# TWU 工作流程全局梳理

## 流程总览

```
原始需求 → 解析 → 评审 → 澄清合并 → 测试规划 → 用例生成 → 交付
   ↓         ↓      ↓         ↓           ↓          ↓
 上传文档  Markdown 问题清单 完备需求   测试点    测试用例
```

---

## 完整流程步骤

### Step 0: 项目初始化

**准备工作**：
```bash
# 1. 克隆项目
git clone <twu-repo>
cd twu

# 2. 安装依赖
uv sync

# 3. 填写业务背景
# 编辑 CLAUDE.md，填写项目信息、技术栈、业务规则等

# 4. 上传原始需求
# 将 PDF/Word/图片等文档放入 original-requirements/
```

**产物检查**：
- ✅ `CLAUDE.md` 已填写项目背景
- ✅ `original-requirements/` 包含需求文档

---

### Step 1: 需求解析 (`/req-parse`)

**作用**：将各类格式的原始文档统一转换为标准 Markdown

**输入**：
- `original-requirements/` - 原始文档（PDF/Word/图片/纯文本）
- `CLAUDE.md` - 业务背景

**执行**：
```bash
/req-parse
```

**解析机制**：
1. **PDF/Word**: Docling 高质量解析（启用图片、表格提取）
2. **降级方案**: python-docx/PyPDF2
3. **图片**: 多模态识别 + 描述生成
4. **纯文本**: 直接复制

**输出**：
- `cleaned-requirements/index.md` - 合并后的完整需求
- `cleaned-requirements/chunks/` - 按原文件名分片
- `cleaned-requirements/assets/` - 图片资源

**下一步**：查看解析结果，确认无误后执行 `/req-test`

---

### Step 2: 需求评审 (`/req-test`)

**作用**：从测试视角识别需求中的模糊点、缺失点、矛盾点

**输入**：
- `cleaned-requirements/index.md` - 解析后的需求
- `CLAUDE.md` - 业务背景

**执行**：
```bash
/req-test
```

**扫描维度**（6 个）：
| 维度 | 关注点 |
|------|--------|
| 前因后果 | 业务目标、成功标准、现状痛点 |
| 边界定义 | 角色权限、生效条件、范围排除 |
| 异常场景 | 失败处理、重试、回退、冲突处理 |
| 交互细节 | 文案、提示、加载、空态 |
| 数据状态 | 字段定义、状态流转、数据约束 |
| 性能兼容 | 响应时间、并发、兼容范围 |

**过滤规则**（核心原则）：
- ✅ 必须生成：阻断测试设计、影响核心场景、涉及业务规则/数据约束/异常处理
- ❌ 必须过滤：装饰性问题（颜色/字体）、技术实现、常识判断

**输出**：
- `cleaned-requirements/issues.md` - 结构化问题清单

**问题格式**（6 个必填字段）：
```markdown
## 问题 N [分类 · 优先级]

**[位置]** 第X页 - 章节名称

**[来源]**
原文引用：
- 疑问点1
- 疑问点2

**[测试视角]**
作为测试人员，需要理解XX，才能：
1. 目的1
2. 目的2

**[需澄清]**
1. 分类标签：具体问题1？
2. 分类标签：具体问题2？

**[回答建议]**
- 角度1：具体建议
- 角度2：具体建议

**[产品回答]**
<!-- 在此填写 -->

---
```

**字段数量要求**（动态）：
| 优先级 | [来源] | [测试视角] | [需澄清] | [回答建议] |
|--------|--------|----------|---------|----------|
| Critical | ≥1个 | ≥1个 | ≥1个 | ≥1个 |
| Warning | ≥2个 | ≥2个 | ≥2个 | ≥2个 |
| Info | ≥2个 | ≥2个 | ≥2个 | ≥2个 |

**下一步**：产品填写 `[产品回答]` 后执行 `/req-merge`

---

### Step 3: 需求合并 (`/req-merge`)

**作用**：将问题清单的澄清答案合并到原需求，生成完备需求

**输入**：
- `cleaned-requirements/index.md` - 原需求
- `cleaned-requirements/issues.md` - 问题清单（已填写答案）
- `CLAUDE.md` - 业务背景

**执行**：
```bash
/req-merge
```

**处理逻辑**：
1. 读取原需求和问题清单
2. 按问题分类整合答案
3. 将澄清内容合并到对应章节
4. 补充缺失的业务规则、数据定义、异常处理

**输出**：
- `clarified-requirements/index.md` - 完备需求
- `clarified-requirements/assets/` - 资源文件

**下一步**：确认完备需求后执行 `/testcase-plan`

---

### Step 4: 测试规划 (`/testcase-plan`)

**作用**：基于软件测试理论拆解需求为测试项(ITEM)和测试点(POINT)

**输入**：
- `clarified-requirements/index.md` - 完备需求
- `CLAUDE.md` - 业务背景

**执行**：
```bash
/testcase-plan
```

**理论基础**：
| 测试方法 | 应用层级 | 说明 |
|---------|---------|------|
| 场景法 | ITEM层级 | 识别业务场景（登录功能、订单流程） |
| 等价类划分 | POINT层级 | 区分有效/无效输入（有效手机号、无效手机号） |
| 边界值分析 | CASE层级 | 在用例生成时覆盖（用户名长度0/1/20/21） |
| 正交实验 | POINT组合 | 避免组合爆炸 |

**层级结构**：
```
需求
 └── ITEM(测试项) - 功能模块
      └── POINT(测试点) - 等价类
           └── CASE(测试用例) - 边界值
```

**风险驱动的粒度控制**：
| 风险等级 | 拆分策略 | 示例 |
|---------|---------|------|
| Critical | 细粒度，覆盖所有等价类和边界值 | 支付成功、支付失败、网络异常、余额不足 |
| High | 细粒度，覆盖主要等价类 | 创建订单、取消订单、订单状态异常 |
| Medium | 适中粒度，重点关注核心场景 | 关键词搜索、空搜索 |
| Low | 粗粒度，冒烟测试 | 页面加载、基本展示 |

**输出**：
- `test-case/plan.md` - 测试规划（ITEM + POINT）

**输出格式**：
```markdown
## ITEM: 用户登录

风险等级: Critical

### POINT: 用户名密码登录

**等价类识别**:
- 有效等价类: 正确用户名+正确密码
- 无效等价类: 错误用户名、错误密码、空输入

**边界值**:
- 用户名长度: 最小值-1, 最小值, 最大值, 最大值+1
- 密码长度: 同上
```

**下一步**：调整测试规划后执行 `/testcase-gen`

---

### Step 5: 用例生成 (`/testcase-gen`)

**作用**：按测试点(POINT)分批生成高质量测试用例

**输入**：
- `test-case/plan.md` - 测试规划
- `clarified-requirements/index.md` - 完备需求
- `CLAUDE.md` - 业务背景

**执行**：
```bash
/testcase-gen
```

**生成策略**：
1. 按 POINT 分批生成（避免上下文溢出）
2. 每个 POINT 生成 3-5 个高价值用例
3. 严格基于等价类划分和边界值分析

**用例结构**：
```markdown
## 测试场景：正常登录

### 用例1：验证正确用户名和密码登录成功

**优先级**: P1
**用例类型**: 正向用例
**前置条件**: 用户已注册且账号状态正常
**测试步骤**:
1. 打开登录页面
2. 输入正确的用户名"testuser"
3. 输入正确的密码"Test@123"
4. 点击登录按钮

**预期结果**:
- 登录成功，跳转到首页
- 显示用户名"testuser"
- Session/Token 正确生成

**备注**: 覆盖有效等价类
```

**输出**：
- `test-case/{ITEM}/{POINT}.md` - 按测试点分片的用例
- `test-case/all_cases.md` - 合并后的所有用例

**下一步**：审阅用例，导出为 Excel 或其他格式

---

## 目录结构总览

```
twu/                           # 项目根目录（Claude Code 运行目录）
├── .claude/                   # 配置目录（所有需求共享）
│   ├── commands/              # 斜杠命令定义
│   ├── skills/                # 技能实现
│   │   ├── req-parser/        # 需求解析
│   │   ├── req-tester/        # 需求评审
│   │   ├── req-merger/        # 需求合并
│   │   ├── testcase-planner/  # 测试规划
│   │   └── testcase-generator/# 用例生成
│   ├── hooks/                 # 会话钩子
│   └── settings.json          # 配置
├── CLAUDE.md                  # 业务背景（必填）
├── scripts/                   # 辅助脚本
│   └── init.py                # 项目初始化
├── original-requirements/     # 原始需求（用户上传）
├── cleaned-requirements/      # 解析后需求
│   ├── index.md
│   ├── chunks/
│   ├── assets/
│   └── issues.md
├── clarified-requirements/    # 完备需求
│   ├── index.md
│   └── assets/
└── test-case/                 # 测试用例
    ├── plan.md
    ├── {ITEM}/{POINT}.md
    └── all_cases.md
```

---

## 关键文件说明

### CLAUDE.md（必填）
所有需求共享的业务背景文档，定义：
- 项目概述（名称、类型、目标）
- 技术架构（技术栈、系统架构）
- 通用业务规则（角色、数据格式）
- 技术约束（性能、安全、兼容性）
- 外部系统依赖
- 测试策略

### original-requirements/
用户上传的原始需求文档，支持：
- PDF
- Word（.docx, .doc）
- 纯文本（.txt, .md）
- 图片（.png, .jpg, .jpeg）
- PPT（.pptx）

### cleaned-requirements/index.md
解析后的标准 Markdown 需求文档，包含：
- 完整的需求内容
- 图片引用（指向 assets/）
- 表格结构（Markdown 表格）

### cleaned-requirements/issues.md
结构化的问题清单，每个问题包含：
- 6 个必填字段（位置、来源、测试视角、需澄清、回答建议、产品回答）
- 分类（6 个维度）
- 优先级（Critical/Warning/Info）

### clarified-requirements/index.md
完备需求文档，整合了：
- 原需求内容
- 问题清单的澄清答案
- 补充的业务规则、数据定义、异常处理

### test-case/plan.md
测试规划文档，包含：
- ITEM（测试项）- 功能模块
- POINT（测试点）- 等价类划分
- 风险等级
- 边界值说明

### test-case/{ITEM}/{POINT}.md
按测试点分片的用例，包含：
- 测试场景
- 用例名称（以"验证"开头）
- 优先级（P1-P5）
- 前置条件
- 测试步骤
- 预期结果

---

## 命令速查表

| 命令 | 触发条件 | 输入 | 输出 |
|------|---------|------|------|
| `/req-parse` | original-requirements/ 有文档 | original-requirements/ | cleaned-requirements/ |
| `/req-test` | cleaned-requirements/index.md 存在 | cleaned-requirements/index.md | cleaned-requirements/issues.md |
| `/req-merge` | issues.md 已填写答案 | cleaned-requirements/ | clarified-requirements/ |
| `/testcase-plan` | clarified-requirements/index.md 存在 | clarified-requirements/index.md | test-case/plan.md |
| `/testcase-gen` | test-case/plan.md 存在 | test-case/plan.md | test-case/{ITEM}/{POINT}.md |

---

## 典型使用场景

### 场景 1: 标准流程（所有步骤）
```bash
# 1. 准备
# 编辑 CLAUDE.md，上传文档到 original-requirements/

# 2. 执行完整流程
/req-parse       # 解析需求
/req-test        # 生成问题清单
# 填写 issues.md 的 [产品回答]
/req-merge       # 生成完备需求
/testcase-plan   # 生成测试规划
# 调整 plan.md
/testcase-gen    # 生成测试用例
```

### 场景 2: 需求清晰，跳过评审
```bash
/req-parse       # 解析需求
# 直接使用解析结果作为完备需求
/testcase-plan   # 生成测试规划
/testcase-gen    # 生成测试用例
```

### 场景 3: 仅解析需求
```bash
/req-parse       # 解析需求
# 人工审阅 cleaned-requirements/index.md
```

---

## 质量保证机制

### 1. 需求解析质量
- Docling 优先（高质量）
- python-docx/PyPDF2 降级
- 多模态图片识别

### 2. 问题清单质量
- 6 个维度系统性扫描
- 强制结构化（6 个必填字段）
- 优先级动态要求
- 过滤装饰性和技术实现问题

### 3. 测试规划质量
- 基于软件测试理论（场景法、等价类划分、边界值分析）
- 风险驱动的粒度控制
- 需求覆盖率 100%

### 4. 测试用例质量
- 严格基于等价类和边界值
- 每个 POINT 3-5 个高价值用例
- 场景化 + 结构化

---

## 异常处理

| 场景 | 处理方式 |
|------|----------|
| 原始文档解析失败 | 尝试降级方案，若仍失败则跳过该文档 |
| 问题清单未填写 | 阻止执行 /req-merge |
| 需求覆盖率 < 100% | 列出未覆盖需求点，补充 POINT |
| POINT 数量过多 | 检查组合爆炸，应用正交实验 |

---

## 注意事项

1. **CLAUDE.md 必须填写**：所有 skills 都依赖业务背景信息
2. **命令顺序不可颠倒**：每个命令依赖前一个命令的输出
3. **中间产物可编辑**：issues.md、plan.md 可人工调整后继续
4. **分批生成**：用例生成按 POINT 分批，避免上下文溢出
5. **Git 管理**：所有产物纳入 Git，可追溯修改历史
