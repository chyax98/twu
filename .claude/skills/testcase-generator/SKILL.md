---
name: testcase-generator
description: 测试用例生成器 - 基于等价类划分和边界值分析理论，按测试点（POINT）分批生成高质量测试用例，输出为 Markdown 格式。当用户执行 /twu:testcase-gen 命令或需要生成测试用例时使用。
allowed-tools: Read, Write, Bash, Glob
---

# 测试用例生成器（testcase-generator）

根据 `test-case/plan.md` 中的测试规划，按 POINT 生成基于测试理论的高质量用例，输出到 `test-case/{模块}/{测试点}.md`。

**核心特性**: 严格基于等价类划分和边界值分析理论，而非"场景化"的模糊概念。

## 理论基础

### 1. 等价类划分法（核心方法）

**定义**: 把所有可能的输入数据划分成若干等价类，从每类中选取代表性数据进行测试。

**应用在用例生成**：

```
POINT: 用户名密码登录

Step 1: 识别输入项
- 输入1: 用户名
- 输入2: 密码

Step 2: 为每个输入项划分等价类

用户名:
  有效等价类:
  - [6-20字符，字母数字下划线] → 用例1: "test_user123"（代表）

  无效等价类:
  - [长度<6] → 用例2: "ab"（太短）
  - [长度>20] → 用例3: "verylongusername12345"（太长）
  - [包含特殊字符] → 用例4: "user@name"（非法字符）
  - [空] → 用例5: ""（空值）

密码:
  有效等价类:
  - [8-20字符，含大小写+数字] → 用例1: "Test1234"（代表）

  无效等价类:
  - [长度<8] → 用例6: "Test12"（太短）
  - [缺少大写] → 用例7: "test1234"（弱密码）
  - [空] → 用例8: ""（空密码）

Step 3: 组合生成用例
- 原则: 一次测试一个等价类，其他保持有效
- 用例1: 有效用户名 + 有效密码 → 登录成功
- 用例2-5: 无效用户名 + 有效密码 → 登录失败（各种原因）
- 用例6-8: 有效用户名 + 无效密码 → 登录失败（密码问题）
```

### 2. 边界值分析法（必须方法）

**定义**: 边界是最容易出错的地方，必须重点测试边界值。

**边界三点法**：
- 上点（On Point）：边界值本身
- 内点（In Point）：边界内的有效值
- 离点（Off Point）：刚好越界的无效值

**应用在用例生成**：

```
输入: 用户名长度 6-20 字符

边界用例:
- 离点-下: 5字符 "abcde" → 失败
- 上点-下: 6字符 "abcdef" → 成功
- 内点: 13字符 "test_user_123" → 成功
- 上点-上: 20字符 "test_user_1234567890" → 成功
- 离点-上: 21字符 "test_user_12345678901" → 失败
```

**重要**: 根据实践经验，边界值分析发现错误的能力最强，是**必须**使用的方法。

### 3. 用例生成的理论依据

**用例数量指导原则**：

```
最小用例集（基于等价类理论）:
1. 至少1个有效等价类用例（正常流程）
2. 主要无效等价类用例（关键异常）
3. 关键边界值用例（边界条件）

根据场景复杂度灵活判断用例数量

这不是"凭感觉"，而是基于：
- 等价类理论: 每类至少一个代表
- 边界值理论: 必须测试边界
- 成本效益: 在覆盖率和维护性之间平衡
```

## 触发条件

- 用户执行 `/twu:testcase-gen` 命令
- `test-case/plan.md` 存在

## 执行流程

### Phase 1: 基于等价类和边界值生成

#### Step 1.1: 准备上下文

```bash
cat test-case/plan.md
cat clarified-requirements/index.md
cat CLAUDE.md
```

#### Step 1.2: 遍历每个 POINT

对每个 POINT：

**⚠️ 思维链引导**：

在生成测试用例时，必须进行深度思考和推理：

1. **理论驱动分析**：严格基于等价类划分和边界值分析理论，而非凭感觉
2. **输入项识别**：系统性识别所有输入项、边界条件、异常场景
3. **等价类推理**：为每个输入项划分有效/无效等价类，并说明划分依据
4. **用例数量判断**：基于等价类数量和场景复杂度计算合理的用例数量

**推理过程要求**：
- 明确列出所有输入项及其约束条件
- 说明每个等价类的划分依据
- 解释为什么选择某些边界值而不是其他值
- 验证用例覆盖的完整性（有效等价类、无效等价类、边界值）

**Step 1.2.1: 分析输入项**

```
POINT: {point_name}

1. 识别输入项（Input Items）
   - 从需求中提取该 POINT 涉及的所有输入
   - 示例: 登录 → 用户名、密码

2. 识别边界条件（Boundary Conditions）
   - 长度范围: min-max
   - 数值范围: min-max
   - 格式要求: 正则表达式

3. 识别异常场景（Exception Scenarios）
   - 网络异常
   - 数据不存在
   - 并发冲突
```

**Step 1.2.2: 等价类划分**

```
对每个输入项:
  有效等价类:
  - 正常值范围
  - 典型格式

  无效等价类:
  - 空值/null
  - 类型错误
  - 格式错误
  - 长度越界
  - 特殊字符
```

**Step 1.2.3: 边界值识别**

```
对每个有范围的输入:
  下边界: min-1, min, min+1
  上边界: max-1, max, max+1
```

**Step 1.2.4: 生成用例矩阵**

基于测试理论生成提示词：

```markdown
# 任务
为测试点 "{point}" 生成测试用例

# 需求背景
{相关需求段落}

# 测试理论要求

## 1. 等价类划分（必须）

分析输入项:
{列出所有输入项及其等价类}

每个等价类至少生成 1 个代表性用例。

## 2. 边界值分析（必须）

分析边界条件:
{列出所有范围型输入及其边界}

每个边界必须测试: min-1, min, max, max+1

## 3. 用例生成规则

**数量控制**:
- 有效等价类: 至少 1 个用例（正常流程）
- 无效等价类: 主要异常场景
- 边界值: 关键边界条件
- 根据场景复杂度灵活判断

**质量要求**:
- ✅ 一个步骤一个验证点
- ✅ 数据具体（"test123"，不要"正确用户名"）
- ✅ 预期结果可验证（"显示错误提示'用户名不能为空'"，不要"提示错误"）
- ✅ 命名规范（name 以"验证"开头）

**优先级映射（基于风险）**:
- P1: 有效等价类（核心功能正向）
- P2: 基本功能正向
- P3: 无效等价类（核心功能异常）
- P4: 边界值（边界条件）
- P5: 低频场景

# 输出格式 (Markdown 文本协议 v0.2)

使用 Markdown 文本协议格式，每个测试点生成一个独立的 `.md` 文件：

```markdown
## [P1] 用例标题
[测试类型] 功能
[前置条件] 前置条件描述
[测试步骤] 1. 步骤1。2. 步骤2
[预期结果] 1. 预期1。2. 预期2
```

**协议规范**: `docs/specs/测试用例文本协议.md`（v0.2版本）
**注意**: 反向用例仅在标题中使用 `[反向]` 标记，不需要单独的 `[反向用例]` 字段

# 示例（用户名密码登录）

## 等价类分析

用户名:
- 有效: [6-20字符，字母数字下划线]
- 无效: [<6], [>20], [特殊字符], [空]

密码:
- 有效: [8-20字符，含大小写+数字]
- 无效: [<8], [缺大写], [空]

## 生成用例

```markdown
## [P1] 验证有效用户名和密码登录成功
[测试类型] 功能
[前置条件] 已注册用户test_user，密码Test1234
[测试步骤] 1. 输入用户名test_user，输入密码Test1234，点击登录。2. 验证跳转到首页并显示用户名
[预期结果] 1. 登录请求成功。2. 跳转到/home页面，顶部显示'欢迎，test_user'

## [P3][反向] 验证用户名为空时登录失败
[测试类型] 功能
[前置条件] 进入登录页
[测试步骤] 1. 不输入用户名，输入密码Test1234，点击登录。2. 验证提示'用户名不能为空'
[预期结果] 1. 登录请求被拒绝。2. 停留在登录页，用户名输入框下方显示红色提示'用户名不能为空'

## [P3][反向] 验证密码错误时登录失败
[测试类型] 功能
[前置条件] 已注册用户test_user
[测试步骤] 1. 输入用户名test_user，输入错误密码WrongPass，点击登录
[预期结果] 1. 停留在登录页，显示提示'用户名或密码错误'

## [P4][反向] 验证用户名5字符时注册失败
[测试类型] 功能
[前置条件] 进入注册页
[测试步骤] 1. 输入5字符用户名abcde，输入其他有效信息，点击注册
[预期结果] 1. 停留在注册页，用户名输入框下提示'用户名长度6-20字符'
```

#### Step 1.3: 即时校验

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py \
  --single "test-case/{模块}/{测试点}.md"
```

**校验重点（基于理论）**:
- [ ] 是否覆盖了有效等价类？
- [ ] 是否覆盖了主要无效等价类？
- [ ] 是否测试了边界值？
- [ ] 数量是否合理？（基于等价类数量判断）

**自我修正机制**：

如果校验失败，执行以下修正流程（最多重试3次）：

1. **分析失败原因**：
   - 格式错误 → 修正 Markdown 表格格式
   - 缺少等价类 → 补充遗漏的等价类用例
   - 缺少边界值 → 补充边界值用例
   - 用例数量过多 → 检查是否有重复或可合并的用例

2. **重新生成**：
   - 保留正确的部分
   - 仅修正有问题的部分
   - 再次执行校验

3. **记录修正**：
   - 记录修正原因和修正内容
   - 如果3次重试仍失败，标记该 POINT 需要人工审核

---

### Phase 2: 治理阶段（必须执行）

**重要**：AI 生成用例后，必须执行以下兜底脚本确保质量和格式一致性。

#### Step 2.1: 全局校验

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py "test-case/"
```

**校验内容**:
- Schema 格式
- 必填字段
- 命名规范
- **等价类覆盖**
- **边界值覆盖**

#### Step 2.2: 去重检测

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py "test-case/"
```

#### Step 2.3: 合并导出（兜底）

**必须执行**：确保 all_cases.md 和 export.xlsx 与分文件保持同步。

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py "test-case/"
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py \
  "test-case/all_cases.md" -o "test-case/export.xlsx"
```

**说明**：
- merge.py：合并所有 `{模块}/{测试点}.md` 到 `all_cases.md`
- to_excel.py：导出 Excel 格式，自动添加 "AI生成: 是" 标记

---

## 停止点

✅ **用例生成完成**

**产物**：
- `test-case/{模块}/{测试点}.md`
- `test-case/all_cases.md`
- `test-case/export.xlsx`

**质量保证**：
- 基于等价类理论生成
- 边界值全覆盖
- 用例数量合理（基于理论，非凭感觉）

**下一步**：
- 在编辑器中查看生成的测试用例
- 根据业务理解调整用例（AI 会通过 Git diff 学习）
- 导出为 Excel/XMind 格式交付测试团队

**统计示例**：
```
📊 生成统计（基于测试理论）:
  - 测试项: 8 个
  - 测试点: 20 个
  - 测试用例: 75 个

  方法应用:
  - 等价类划分: 100% POINT 应用
  - 边界值分析: 85% POINT 应用（15个POINT有边界）
  - 正交实验: 5个 POINT 应用（组合输入）

  覆盖率:
  - 有效等价类: 100% (每 POINT 至少1个)
  - 无效等价类: 80% (主要异常全覆盖)
  - 边界值: 90% (所有范围型输入)

  用例分布:
  - P1 (有效): 20 个 (27%)
  - P2 (基本): 15 个 (20%)
  - P3 (异常): 25 个 (33%)
  - P4 (边界): 12 个 (16%)
  - P5 (低频): 3 个 (4%)
```

## 用例 Schema

**参考规范**：`docs/specs/测试用例导入规范.md`

```typescript
export type Priority = "P1" | "P2" | "P3" | "P4" | "P5";
export type YesNo = "是" | "否";
export type TestType = "功能" | "兼容性" | "易用性" | "性能" | "稳定性" | "安全性" | "可靠性" | "效果（AI类、资源类）" | "效果（硬件器件类）" | "可维护性" | "可移植性" | "埋点";

interface ImportRow {
  // 必填字段
  优先级: Priority;
  用例标题: string;     // 非空
  操作步骤: string;     // 非空，可以是一行字符串或分号分隔
  预期结果: string;     // 非空
  测试类型: TestType;   // 严格命中枚举（12种）

  // 可选字段
  前置条件?: string;
  是否反向用例?: YesNo;
  标签?: string;        // 多值逗号拼接
}
```

**格式说明**：
- **操作步骤/预期结果**：可以是一行字符串，也可以用分号分隔，不强制换行
- **测试类型**：必须从枚举中选择（12种），默认使用"功能"
- **是否反向用例**：异常/边界用例填"是"，正常用例填"否"

## 技巧：如何判断步骤合并

基于验证点原则（不是"凭感觉"）：

**问自己**: 这一系列操作中间需要停下来观察结果吗？
- **需要** → 拆分为独立步骤
- **不需要** → 合并为一个步骤

**示例**：
```
输入用户名 → (无验证) → 输入密码 → (无验证) → 点击登录 → (需验证跳转)

合并为 1 步:
"输入用户名test_user，输入密码Test1234，点击登录，验证跳转到首页"
```

## 脚本接口

### validate.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py [path]
```

**校验项**:
- `--check-equivalence`: 检查等价类覆盖
- `--check-boundary`: 检查边界值覆盖

### detect_duplicates.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py [path]
```

### merge.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py [path]
```

### to_excel.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py [input] -o [output]
```

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| 单文件校验失败 | 重试3次，仍失败则跳过并记录 |
| 用例数过多 (>5) | 提示检查是否有冗余等价类 |
| 缺少边界用例 | 警告并建议补充 |
| 缺少无效等价类 | 警告并建议补充异常场景 |
| 导出失败 | 检查 openpyxl 依赖 |

## 理论对比

| 维度 | 传统方式 | 理论驱动方式 |
|------|--------------|---------------|
| **方法论** | 凭感觉的"场景" | 等价类+边界值理论 |
| **用例数** | "3-5个"（凭感觉） | 基于等价类数量计算 |
| **覆盖率** | 无法量化 | 可量化（等价类覆盖率） |
| **质量** | 依赖经验 | 基于测试理论，可复现 |
| **可维护** | 场景模糊 | 等价类明确，易理解 |

## 参考文献

- [等价类划分法](https://www.cnblogs.com/ZhengYing0813/p/14612774.html) - 黑盒测试核心方法
- [边界值分析法](https://blog.csdn.net/2301_78888169/article/details/141831875) - 最有效的错误发现方法
- [软件测试用例设计方法](https://blog.nowcoder.net/n/0cacbe82c9cb4b08a1e799a8b33f779c) - 完整方法论
- ISTQB 测试理论 - 国际标准

## 执行流程

### Phase 1: 场景化生成

#### Step 1.1: 准备上下文

```bash
# 读取规划
cat test-case/plan.md

# 读取需求上下文
cat clarified-requirements/index.md

# 读取业务背景
cat CLAUDE.md
```

#### Step 1.2: 遍历生成

对每个 ITEM 的每个 POINT：

1. **检查已存在**
   ```bash
   ls "test-case/{模块}/{测试点}.md" 2>/dev/null
   ```
   - 存在 → 跳过（除非 `--force`）
   - 不存在 → 生成

2. **构建提示词 (Prompt)**

   ```markdown
   # 任务
   为测试点 "{point}" 生成 3-5 个测试用例

   # 需求背景
   {相关需求段落}

   # 核心规则
   1. **数量控制**：根据场景复杂度灵活判断用例数量。
      - 必须包含：P1 正常流程、P3 异常/边界。
   2. **步骤编写**：
      - **原则**：一个步骤一个验证点。
      - ❌ 错误：步骤1: 点击按钮。步骤2: 验证弹窗。
      - ✅ 正确：步骤1: 点击按钮，验证弹出确认窗口。
      - 前置条件：提取登录、数据准备等操作。
   3. **优先级映射**：
      - P1: 核心功能正向
      - P2: 基本功能正向
      - P3: 核心功能异常/边界
      - P4: 基本功能异常/边界
      - P5: 低频场景

   # 输出格式
   Markdown 文本协议格式（v0.2），协议规范 `docs/specs/测试用例文本协议.md`：

   ```markdown
   ## [P1] 用例标题
   [测试类型] 功能
   [前置条件] 前置条件描述
   [测试步骤] 1. 步骤1。2. 步骤2
   [预期结果] 1. 预期1。2. 预期2
   ```

   **注意**: 反向用例仅在标题中使用 `[反向]` 标记，不需要单独字段

3. **执行生成**

   LLM 根据提示词生成 Markdown 表格内容。

4. **即时校验**
   ```bash
   uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py \
     --single "test-case/{模块}/{测试点}.md"
   ```
   - 校验重点：
     - 步骤是否包含验证点？

5. **进度报告**
   ```
   ✅ [3/15] 登录功能/用户名密码登录 - 生成 4 个场景化用例
   ```

---

### Phase 2: 治理阶段

所有 POINT 生成完成后：

#### Step 2.1: 全局校验

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py "test-case/"
```

#### Step 2.2: 去重检测

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py "test-case/"
```

#### Step 2.3: 合并导出

```bash
# 合并
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py "test-case/"

# 导出 Excel
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py \
  "test-case/all_cases.md" -o "test-case/export.xlsx"
```

---

### Phase 3: 纠偏闭环（可选）

当用户编辑用例后输入「继续」触发：

#### Step 3.1: 检测变更

```bash
git diff test-case/
```

#### Step 3.2: 学习调整

根据用户修改模式调整：
- 发现用户合并了步骤？→ 下次生成更聚合的步骤。
- 发现用户删除了 P4/P5？→ 减少低优先级生成。

## 停止点

✅ **用例生成完成**

**产物**：
- `test-case/{模块}/{测试点}.md` (Markdown 文本协议)
- `test-case/all_cases.md` (汇总)
- `test-case/export.xlsx` (交付物)

**统计**：
```
📊 生成统计：
  - 测试项：8 个
  - 测试点：20 个
  - 测试用例：75 个 (平均 3.75 个/点)
  - 分布：P1(30%) P2(40%) P3(20%) P4(10%)
```

## 用例 Schema

**参考规范**：`docs/specs/测试用例导入规范.md`

```typescript
export type Priority = "P1" | "P2" | "P3" | "P4" | "P5";
export type YesNo = "是" | "否";
export type TestType = "功能" | "兼容性" | "易用性" | "性能" | "稳定性" | "安全性" | "可靠性" | "效果（AI类、资源类）" | "效果（硬件器件类）" | "可维护性" | "可移植性" | "埋点";

interface ImportRow {
  // 必填字段
  优先级: Priority;
  用例标题: string;     // 非空
  操作步骤: string;     // 非空，可以是一行字符串或分号分隔
  预期结果: string;     // 非空
  测试类型: TestType;   // 严格命中枚举（12种）

  // 可选字段
  前置条件?: string;
  是否反向用例?: YesNo;
  标签?: string;        // 多值逗号拼接
}
```

## 技巧：如何判断步骤合并

**问自己**：这一系列操作中间需要停下来观察结果吗？
- **需要** → 拆分为独立步骤。
- **不需要** → 合并为一个步骤。

**示例**：
- 输入用户名 → (无验证) → 输入密码 → (无验证) → 点击登录 → (需验证跳转)
- **结论**：合并为 1 步。
- `输入用户名admin、密码123，点击登录，验证跳转首页`

## 脚本接口

### validate.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py [path]
```

### detect_duplicates.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py [path]
```

### merge.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py [path]
```

### to_excel.py

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py [input] -o [output]
```

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| 单文件校验失败 | 重试3次，仍失败则跳过并记录 |
| 用例数过多 | 提示用户拆分测试点或手动精简 |
| 导出失败 | 检查 openpyxl 依赖 |
