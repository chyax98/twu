# 产物格式规范

> 定义 TWU 各阶段产物的文件格式和存储位置
> **核心原则**：所有过程产物统一使用 Markdown 格式

## 一、需求处理阶段

### 1.1 原始需求（用户上传）

**位置**：`original-requirements/`

**格式**：不限（PDF、Word、图片、Markdown 等）

**目录结构**：
```
original-requirements/
├── 需求文档.pdf
├── 原型图.png
├── 功能说明.docx
└── UI设计稿/
    ├── 登录页.png
    └── 首页.png
```

**说明**：
- 用户上传的原始需求文档
- 不做格式限制，支持多种文件类型
- 可包含子目录

### 1.2 清洗后需求

**位置**：`cleaned-requirements/`

**格式**：Markdown

**目录结构**：
```
cleaned-requirements/
├── index.md              # 主文档（Markdown）
├── issues.md             # 问题清单（Markdown）
└── assets/               # 图片资源
    ├── image001.png
    └── image002.png
```

**index.md 格式**：
- 标准 Markdown
- 图片使用相对路径引用 `![](assets/image001.png)`
- 章节结构：使用 `#` `##` `###` 标题

**issues.md 格式**：

```markdown
# 需求问题清单

## 问题 1：登录失败提示不明确

**类型**：缺失
**分类**：功能定义不完整
**位置**：2.1 用户登录
**描述**：登录失败后的错误提示未明确
**问题**：登录失败时应该显示什么错误提示？不同失败原因（密码错误、账号不存在、账号冻结）的提示是否需要区分？
**建议**：建议明确不同失败原因的提示文案

---

## 问题 2：库存扣减并发冲突

**类型**：风险
**分类**：并发冲突
**位置**：3.2 库存扣减逻辑
**描述**：两个用户同时购买最后一件商品时，可能导致库存为负
**问题**：如何保证库存扣减的原子性？
**建议**：建议使用数据库行锁或 Redis 分布式锁保证原子性
```

详见：`requirement-issue-types.md`（问题类型规范）

### 1.3 完备需求

**位置**：`clarified-requirements/`

**格式**：Markdown

**目录结构**：
```
clarified-requirements/
└── index.md              # 完备需求文档（Markdown）
```

**index.md 格式**：
- 标准 Markdown
- 已解答所有问题
- 补充完整的功能定义
- 可引用 `cleaned-requirements/assets/` 中的图片

## 二、测试用例阶段

### 2.1 测试规划

**位置**：`test-case/plan.md`

**格式**：Markdown（特定结构）

**格式规范**：
```markdown
# 测试规划

## 用户登录模块

### 手机号验证码登录
> 涉及需求：2.1 用户登录流程

### 第三方登录
> 涉及需求：2.2 第三方登录集成

---

## 订单管理

### 创建订单
> 涉及需求：3.1 订单创建
```

详见：`testcase-plan-format.md`（测试规划格式规范）

### 2.2 测试用例（中间格式）

**位置**：`test-case/{模块}/{测试点}.md`

**格式**：Markdown 文本协议

**目录结构**：
```
test-case/
├── plan.md
├── 用户登录模块/
│   ├── 手机号验证码登录.md
│   └── 第三方登录.md
└── 订单管理/
    ├── 创建订单.md
    └── 取消订单.md
```

**文件格式**（v0.2协议）：
```markdown
# 手机号验证码登录

## [P1] 验证首次登录成功

[测试类型] 功能
[反向用例] 否
[前置条件] 用户未注册；短信服务正常

[测试步骤] 1. 打开登录页面，输入未注册的11位手机号，点击"获取验证码"。2. 输入收到的验证码，点击"登录"按钮
[预期结果] 1. 收到6位数字验证码短信，按钮变为60秒倒计时。2. 自动创建新账号，登录成功并跳转至首页，首页展示用户手机号（脱敏显示如138****1234）
```

详见：`testcase-text-protocol-v0.1.md`（Markdown 文本协议 v0.2 完整规范）

### 2.3 测试用例（汇总）

**位置**：`test-case/all_cases.md`

**格式**：Markdown 文本协议（合并所有用例）

**生成方式**：
```bash
uv run skills/testcase-generator/scripts/merge.py "test-case/"
```

### 2.4 测试用例（交付格式）

**位置**：`test-case/export.xlsx`

**格式**：Excel（符合平台导入格式）

**生成方式**：
```bash
uv run skills/testcase-generator/scripts/to_excel.py \
  "test-case/all_cases.md" -o "test-case/export.xlsx"
```

**Excel 格式**：

| 优先级 | 用例标题 | 操作步骤 | 预期结果 | 测试类型 | 前置条件 | 是否反向用例 | 一级分组 | 二级分组 |
|--------|----------|----------|----------|----------|----------|--------------|----------|----------|
| P1 | 验证首次登录成功 | ... | ... | 功能 | ... | 否 | 用户登录模块 | 手机号验证码登录 |

详见：`testcase-import-schema.md`（平台导入格式完整规范）

## 三、配置文件

### 3.1 CLAUDE.md

**位置**：项目根目录（`CLAUDE.md`）

**格式**：Markdown

**作用**：
- 项目业务背景说明
- Claude Code 的上下文信息
- 用于所有 Skill 的公共上下文

**内容要点**：
```markdown
# 项目背景

## 业务领域
电商平台

## 核心功能
- 用户登录
- 商品浏览
- 订单管理
- 支付流程

## 技术栈
- 前端：Vue 3
- 后端：Spring Boot
- 数据库：MySQL
```

### 3.2 .claude/settings.json

**位置**：`.claude/settings.json`

**格式**：JSON

**作用**：Claude Code 配置

## 四、总结

### 文件格式总览

| 产物 | 位置 | 格式 | 用途 |
|------|------|------|------|
| 原始需求 | `original-requirements/` | 不限 | 用户上传 |
| 清洗后需求 | `cleaned-requirements/index.md` | **Markdown** | LLM 分析 |
| 问题清单 | `cleaned-requirements/issues.md` | **Markdown** | 问题追踪 |
| 完备需求 | `clarified-requirements/index.md` | **Markdown** | 用例生成依据 |
| 测试规划 | `test-case/plan.md` | **Markdown** | 测试结构 |
| 测试用例（中间） | `test-case/{模块}/{测试点}.md` | **Markdown 文本协议** | 生成和编辑 |
| 测试用例（汇总） | `test-case/all_cases.md` | **Markdown 文本协议** | 合并所有用例 |
| 测试用例（交付） | `test-case/export.xlsx` | Excel | 平台导入 |

### 格式设计原则

1. **Markdown 优先**：所有过程产物使用 Markdown，易读易改，Git 友好
2. **最终导出**：交付产物使用 Excel/XMind，符合团队习惯
3. **路径规范**：使用中文目录名，与测试项/测试点名称一致

### 相关文档

- `testcase-format.md` - 用例格式总览
- `testcase-text-protocol-v0.1.md` - Markdown 文本协议
- `testcase-import-schema.md` - 平台导入格式
- `testcase-plan-format.md` - 测试规划格式
- `requirement-issue-types.md` - 需求问题类型
