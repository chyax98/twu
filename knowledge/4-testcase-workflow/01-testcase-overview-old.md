# 测试用例阶段流程总览

## 流程图

```
完备需求 → [AI] 生成规划 → [人工] 调整 → [AI] 分批生成 → [人工] 审阅 → 导出交付
```

```mermaid
flowchart TD
    A[clarified-requirements/index.md<br/>完备需求] --> B["/twu:testcase-plan<br/>生成测试规划"]
    B --> C[test-case/plan.jsonl]
    C --> D{人工审阅规划}
    D -->|调整| C
    D -->|确认| E["/twu:testcase-gen<br/>分批生成用例"]
    E --> F["test-case/{item}/{point}.jsonl"]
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
| **1. 测试规划** | `/twu:testcase-plan` | `clarified-requirements/index.md` | `test-case/plan.jsonl` | 审阅调整规划 |
| **2. 用例生成** | `/twu:testcase-gen` | `plan.jsonl` | `test-case/{item}/{point}.jsonl` | 审阅用例、Git纠偏 |

---

## 层级定义

```
需求文档
 └── ITEM（测试项）：功能模块
      └── POINT（测试点）：具体测试内容
           └── SCENE（场景）+ CASE（用例）
```

**示例**：
```
需求：电商系统
 └── ITEM: 用户登录模块
      ├── POINT: 手机号验证码登录
      │    ├── SCENE: 正常登录
      │    │    ├── CASE: 验证首次登录成功
      │    │    └── CASE: 验证老用户登录成功
      │    └── SCENE: 验证码错误
      │         ├── CASE: 验证单次输入错误提示
      │         └── CASE: 验证3次错误账号冻结
      └── POINT: 第三方登录
           └── ...
```

---

## 目录结构

```
test-case/
├── plan.jsonl                    # 测试规划（ITEM + POINT 列表）
├── user-login/                   # ITEM: 用户登录
│   ├── phone-verification.jsonl  # POINT: 手机号验证码登录
│   └── third-party.jsonl         # POINT: 第三方登录
├── order-management/             # ITEM: 订单管理
│   ├── create-order.jsonl
│   └── cancel-order.jsonl
├── all_cases.jsonl               # 所有用例合并
└── export.xlsx                   # Excel 导出
```

---

## 核心策略

### 1. 分批生成（避免上下文溢出）

- **按 POINT 分批**：每次生成 1 个 POINT 的用例（5-15 条）
- **独立文件存储**：每个 POINT 一个 `.jsonl` 文件
- **可并行操作**：不同 POINT 可由不同 AI 会话处理

### 2. 场景化设计（避免用例冗余）

- **每个 SCENE 仅 3-5 个高价值用例**
- **不追求全覆盖**：聚焦核心路径和高风险场景
- **避免重复**：相似场景合并，不同参数不重复编写

### 3. Git 纠偏（人机协作）

```
用户修改 JSONL → Git diff 感知变更 → AI 学习修改模式 → 后续批次自适应
```

**示例**：
```
用户修改："预期结果应该包含具体的错误码"
AI 识别：后续所有异常用例的预期结果都补充错误码
```

### 4. 用例质量原则

- **可执行**：步骤清晰、可操作
- **可判定**：预期结果明确、可验证
- **独立性**：用例之间不依赖（除非明确标注前置）
- **场景化**：用例名称以"验证"开头，描述具体场景

---

## 用例 Schema

```typescript
interface TestCase {
  scene: string;      // 测试场景（3-8字）
  name: string;       // 用例名称（以"验证"开头）
  priority: "P1" | "P2" | "P3" | "P4" | "P5";
  neg: boolean;       // 是否反向用例（异常场景）
  pre: string;        // 前置条件
  steps: string;      // 测试步骤（分号分隔）
  expected: string;   // 预期结果
  notes?: string;     // 备注
}
```

**示例**：
```json
{
  "scene": "验证码错误",
  "name": "验证连续3次输入错误验证码后账号被冻结",
  "priority": "P1",
  "neg": true,
  "pre": "用户已获取验证码",
  "steps": "1. 输入手机号；2. 输入错误验证码；3. 点击登录；4. 重复步骤2-3共3次",
  "expected": "第3次失败后提示'验证码输入错误次数过多，请30分钟后重试'，账号冻结30分钟",
  "notes": "冻结期间无法获取新验证码"
}
```

---

## 数量控制

| 维度 | 建议数量 | 说明 |
|------|----------|------|
| **每个 POINT** | 5-15 个用例 | 超过 15 个考虑拆分 POINT |
| **每个 SCENE** | 3-5 个用例 | 聚焦核心场景，不追求穷举 |
| **正向 vs 反向** | 3:7 或 4:6 | 异常场景占比更高 |
| **优先级分布** | P1:P2:P3 = 3:5:2 | P1 核心流程，P2 常规场景，P3 边界情况 |

---

## 关键原则

1. **规划先行**：先确定 ITEM/POINT 结构，再生成用例
2. **分批迭代**：按 POINT 分批，每批审阅通过后继续
3. **Git 版本控制**：所有产物纳入 Git，可回溯
4. **人机协作**：AI 生成初稿，人工审阅修正，AI 学习优化
5. **场景化思维**：从业务场景出发，不是从字段枚举

---

## 下一步

- **阶段 1 详细流程**：`02-testcase-plan.md`
- **阶段 2 详细流程**：`03-testcase-generate.md`
- **用例 Schema 规范**：`../../2-specs/testcase-schema.md`
- **导出格式说明**：`04-testcase-export.md`
