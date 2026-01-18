# 测试用例阶段流程总览

## 流程图

```
完备需求 → [AI] 生成规划 → [人工] 调整 → [AI] 分批生成 → [人工] 审阅 → 导出交付
```

```mermaid
flowchart TD
    A[clarified-requirements/index.md<br/>完备需求] --> B["/twu:testcase-plan<br/>生成测试规划"]
    B --> C[test-case/plan.md]
    C --> D{人工审阅规划}
    D -->|调整| C
    D -->|确认| E["/twu:testcase-gen<br/>分批生成用例"]
    E --> F["test-case/{item}/{point}.md"]
    F --> G{人工审阅用例}
    G -->|有问题| H[Git diff 纠偏]
    H --> E
    G -->|通过| I[合并导出]
    I --> J[test-case/all_cases.jsonl<br/>test-case/export.xlsx]
```

---

## 两个阶段

| 阶段 | 命令 | 输入 | 输出 | 人工动作 |
|------|------|------|------|----------|
| **1. 测试规划** | `/twu:testcase-plan` | `clarified-requirements/index.md` | `test-case/plan.md` | 审阅调整规划 |
| **2. 用例生成** | `/twu:testcase-gen` | `plan.md` | `test-case/{item}/{point}.md` | 审阅用例、Git纠偏 |

---

## 层级定义

```
需求文档
 └── ITEM（测试项）：功能模块
      └── POINT（测试点）：具体测试内容
           └── CASE（用例）
```

**示例**：
```
需求：电商系统
 └── ITEM: 用户登录模块
      ├── POINT: 手机号验证码登录
      │    ├── CASE: 验证首次登录成功
      │    ├── CASE: 验证老用户登录成功
      │    ├── CASE: 验证输入错误验证码提示
      │    └── CASE: 验证3次错误账号冻结
      └── POINT: 第三方登录
           ├── CASE: 验证微信登录成功
           └── CASE: 验证支付宝登录成功
```

---

## 目录结构

```
test-case/
├── plan.md                          # 测试规划（ITEM + POINT 列表，Markdown）
├── 用户登录模块/                     # ITEM: 用户登录模块
│   ├── 手机号验证码登录.md            # POINT: 手机号验证码登录（Markdown）
│   └── 第三方登录.md                 # POINT: 第三方登录
├── 订单管理/                        # ITEM: 订单管理
│   ├── 创建订单.md
│   └── 取消订单.md
├── all_cases.jsonl                  # 所有用例合并（JSON Lines，供导出用）
└── export.xlsx                      # Excel 导出
```

---

## 核心策略

### 1. 分批生成（避免上下文溢出）

- **按 POINT 分批**：每次生成 1 个 POINT 的用例（5-15 条）
- **独立文件存储**：每个 POINT 一个 `.md` 文件
- **可并行操作**：不同 POINT 可由不同 AI 会话处理

### 2. 场景化设计（避免用例冗余）

- **每个测试点仅 5-15 个高价值用例**
- **不追求全覆盖**：聚焦核心路径和高风险场景
- **避免重复**：相似场景合并，不同参数不重复编写

### 3. Markdown 格式（可读性 + Git 友好）

- **规划文件**：`plan.md`（清晰的层级结构）
- **用例文件**：`{item}/{point}.md`（按场景组织）
- **易于审阅**：直接在编辑器中查看和修改
- **Git diff 友好**：文本格式，变更清晰可见

### 4. Git 纠偏（人机协作）

```
用户修改 MD → Git diff 感知变更 → AI 学习修改模式 → 后续批次自适应
```

**示例**：
```
用户修改："预期结果应该包含具体的错误码"
AI 识别：后续所有异常用例的预期结果都补充错误码
```

### 5. 用例质量原则

- **可执行**：步骤清晰、可操作
- **可判定**：预期结果明确、可验证
- **独立性**：用例之间不依赖（除非明确标注前置）
- **场景化**：用例名称以"验证"开头，描述具体场景

---

## 用例文本协议格式

### 示例（单个用例）

```markdown
## [P1][NEG] 验证连续3次输入错误后账号冻结

[TYPE] 安全性
[PRE] 用户已获取验证码

[S1] 输入错误验证码并点击登录，重复此操作共3次
[E1] 第3次失败后提示"验证码输入错误次数过多，请30分钟后重试"，"获取验证码"按钮禁用

[S2] 尝试重新获取验证码
[E2] 无法获取，提示"请30分钟后重试"

[NOTE] 冻结期间后台记录异常日志
```

### 完整格式规范

详见：`../../2-specs/testcase-text-protocol-v0.1.md`

---

## 关键原则

1. **规划先行**：先确定 ITEM/POINT 结构，再生成用例
2. **分批迭代**：按 POINT 分批，每批审阅通过后继续
3. **Git 版本控制**：所有产物纳入 Git，可回溯
4. **Markdown 格式**：易读易改，Git diff 友好
5. **人机协作**：AI 生成初稿，人工审阅修正，AI 学习优化
6. **场景化思维**：从业务场景出发，不是从字段枚举

---

## 下一步

- **阶段 1 详细流程**：`02-testcase-plan.md`
- **阶段 2 详细流程**：`03-testcase-generate.md`
- **测试规划格式规范**：`../../2-specs/testcase-plan-format.md`
- **用例文本协议规范**：`../../2-specs/testcase-text-protocol-v0.1.md`
- **TestType 选择指南**：`../../2-specs/testcase-testtype-guide.md`
- **字段规范（导出用）**：`../../2-specs/testcase-schema.md`
- **导出格式说明**：`04-testcase-export.md`
