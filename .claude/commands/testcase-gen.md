---
description: 根据测试规划分批生成测试用例
---

# /twu:testcase-gen - 用例生成

根据 `test-case/plan.md` 中的测试规划，分批生成测试用例，输出到 `test-case/{模块}/{测试点}.md`。

## 前置检查

1. **检查规划文件**
   ```bash
   ls test-case/plan.md
   ```
   - 如果不存在，提示先执行 `/twu:testcase-plan`

2. **检查需求文件**
   - 确保 `clarified-requirements/index.md` 存在（作为生成上下文）

## 核心设计：分批生成

**为什么按 POINT 分批？**

| 粒度 | 特点 | 问题 |
|------|------|------|
| 整个需求 | 100+ 用例 | ❌ 上下文溢出，质量下降 |
| ITEM | 多个测试点 | ⚠️ 大 ITEM 仍可能超量 |
| **POINT** ✅ | 单个测试点 | ✅ 可控，质量稳定 |

## 执行流程

### Phase 1: 批量生成

#### Step 1.1: 读取规划

```bash
cat test-case/plan.md
```

解析所有 ITEM 和 POINT，生成任务队列。

#### Step 1.2: 遍历生成

对每个 POINT：

1. **检查是否已存在**
   ```bash
   ls "test-case/{模块}/{测试点}.md"
   ```
   - 存在 → 跳过（除非指定 `--force`）
   - 不存在 → 生成

2. **构建上下文**
   ```
   业务背景：{从 CLAUDE.md 读取}
   需求摘要：{从 clarified-requirements/index.md 提取相关段落}
   当前测试项：{item}
   当前测试点：{point}
   ```

3. **生成用例**

   使用多角度思考生成用例：

   | 角度 | 说明 | 示例 |
   |------|------|------|
   | 正向流程 | Happy Path | 验证正常登录成功 |
   | 边界值 | 极限条件 | 验证用户名恰好50字符时注册成功 |
   | 异常输入 | 错误数据 | 验证密码为空时提示错误 |
   | 状态变化 | 前后状态 | 验证登录后状态变为已登录 |
   | 并发/性能 | 极端场景 | 验证同时10人登录不冲突 |

4. **写入文件**

   创建目录并写入 Markdown 格式：
   ```bash
   mkdir -p "test-case/{模块}"
   # 写入 {测试点}.md（使用文本协议格式）
   ```

5. **即时校验**
   ```bash
   uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py \
     --single "test-case/{模块}/{测试点}.md"
   ```
   - 校验通过 → 继续下一个
   - 校验失败 → 修正后重试（最多3次）

#### Step 1.3: 进度报告

每完成一个 POINT，输出进度：
```
✅ [3/15] 登录功能/用户名密码登录 - 生成用例完成
```

### Phase 2: 治理阶段（必须执行）

**重要**：AI 生成用例后，必须执行以下兜底脚本确保质量和格式一致性。

#### Step 2.1: 全局校验

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py "test-case/"
```

检查：
- 文本协议格式
- 必填字段
- 命名规范（name 以"验证"开头）

#### Step 2.2: 去重检测

```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py "test-case/"
```

检测：
- 完全重复（相同 name）
- 高度相似（>90% 相似度）
- 可合并用例

处理：
- 自动删除完全重复
- 高度相似的提示用户确认

#### Step 2.3: 合并导出（兜底）

**必须执行**：确保 all_cases.md 和 export.xlsx 与分文件保持同步。

```bash
# 合并所有用例
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py "test-case/"

# 导出 Excel（自动添加 "AI生成: 是" 标记）
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py \
  "test-case/all_cases.md" -o "test-case/export.xlsx"
```

## 停止点

✅ **用例生成完成**

**产物**：
- `test-case/{模块}/{测试点}.md`（分文件）
- `test-case/all_cases.md`（合并）
- `test-case/export.xlsx`（Excel 导出）

**统计**：
```
📊 生成统计：
  - 测试项：X 个
  - 测试点：Y 个
  - 测试用例：Z 个
  - P1/P2/P3/P4/P5 分布：a/b/c/d/e
  - 重复用例：N 个（已处理）
```

**下一步**：
- 在 UI 中审阅用例表格
- 可编辑、批量操作
- 修改后输入「继续」触发纠偏

---

## Phase 3: 纠偏闭环（可选）

当用户在 UI 编辑用例后，输入「继续」触发：

### Step 3.1: 检测变更

```bash
git diff test-case/
```

识别：
- 新增的用例
- 删除的用例
- 修改的用例

### Step 3.2: 学习调整

根据用户修改模式调整后续生成：
- 若用户频繁删除某类用例 → 减少该类生成
- 若用户增加边界用例 → 增强边界覆盖
- 若用户修改命名风格 → 适应新风格

### Step 3.3: 补充生成

如果检测到覆盖不足，自动补充：
```
🔄 检测到以下覆盖缺口：
  - 登录功能缺少"网络异常"场景
  - 注册功能缺少"重复注册"场景

是否自动补充？[Y/n]
```

## 用例格式说明

测试用例使用 Markdown 文本协议格式 v0.2（详见 `docs/specs/测试用例文本协议.md`）：

```markdown
## [P1] 验证首次登录成功
[测试类型] 功能
[前置条件] 用户未注册；短信服务正常
[测试步骤] 1. 打开登录页面，输入未注册的11位手机号，点击"获取验证码"。2. 输入收到的验证码，点击"登录"按钮
[预期结果] 1. 收到6位数字验证码短信，按钮变为60秒倒计时。2. 自动创建新账号，登录成功并跳转至首页，首页展示用户手机号（脱敏显示如138****1234）

## [P2][反向] 验证输入错误验证码提示
[测试类型] 功能
[前置条件] 用户已获取验证码
[测试步骤] 1. 输入错误的6位数字，点击"登录"按钮
[预期结果] 1. 登录失败，停留在登录页，提示"验证码错误，请重新输入"，验证码输入框清空
```

**格式规则**：
- **标题**：`## [P1..P5][反向可选] 用例标题`（必须以"验证"开头）
- **必填字段**：`[测试类型]` `[测试步骤]` `[预期结果]`
- **可选字段**：`[前置条件]` `[备注]`
- **反向标记**：仅在标题中使用 `[反向]`，不需要单独字段
- **字段格式**：`[字段名] 内容`（顶格，字段之间不要空行）
- **步骤格式**：`1. xxx。2. xxx。3. xxx`（编号从1开始连续递增）

## 优先级定义

| 优先级 | 定义 | 类型 |
|--------|------|------|
| P1 | 核心功能正向（冒烟测试） | 正向 |
| P2 | 基本功能正向 | 正向 |
| P3 | 核心功能反向/边界 | 反向 |
| P4 | 基本功能反向/边界 | 反向 |
| P5 | 低频/边缘场景 | 反向 |

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| 单文件校验失败 | 重试3次，仍失败则标记跳过 |
| 去重冲突 | 提示用户选择保留哪个 |
| 导出失败 | 检查依赖，提示安装 |

## 用法

```bash
/twu:testcase-gen                    # 生成所有未生成的 POINT
/twu:testcase-gen --force            # 强制重新生成所有
/twu:testcase-gen --item "登录功能"   # 只生成指定 ITEM
/twu:testcase-gen --skip-export      # 跳过合并导出阶段
```
