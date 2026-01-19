# TWU 文档规范统一分析报告

> 生成时间：2026-01-19
> 目的：识别当前文档的不一致问题，制定统一规范

## 一、发现的主要问题

### 1. 用例格式规范冲突 ⚠️ **严重**

**问题描述**：存在两套不同的用例格式定义

**文档1**: `docs/测试用例处理/测试用例的规范.md`
- 定义：TypeScript Interface + JSON Schema
- 字段：优先级、用例标题、操作步骤、预期结果、测试类型
- 格式：JSON 对象，操作步骤/预期结果为字符串（可一行或分号分隔）
- 用途：**平台导入格式**

**文档2**: `knowledge/2-specs/testcase-text-protocol-v0.1.md`
- 定义：Markdown 文本协议
- 格式：`## [P1] 标题`、`[TYPE]`、`[S1]`、`[E1]` 等标签
- 用途：**LLM 生成和人工编辑格式**

**实际使用**：
- 测试示例 (`test-example/`) 使用 **Markdown 文本协议**
- 导出脚本 (`to_excel.py`) 解析 **Markdown 文本协议**，转换为 **平台导入格式**

**结论**：两套格式都是必需的，但文档中的关系说明不清晰。

**影响**：
- Skill 文档中混淆了两种格式
- 新贡献者不清楚应该使用哪种格式
- testcase-generator SKILL.md 中同时提到 Markdown 表格和文本协议，令人困惑

### 2. 流程文档重复 📁 **中等**

**重复内容**：
- `docs/需求处理/01-05.md` ↔ `knowledge/3-workflow/01-05.md`
- 内容几乎完全相同
- 维护时需要同步两处

**问题**：
- 增加维护成本
- 容易产生内容不一致
- 不清楚哪个是权威版本

### 3. 命令 vs Skill 关系不清 🔗 **中等**

**Command 文件** (`commands/*.md`):
- `/twu:testcase-gen`
- `/twu:testcase-plan`
- `/twu:req-parse` 等

**Skill 文件** (`skills/*/SKILL.md`):
- `testcase-generator`
- `testcase-planner`
- `req-parser` 等

**问题**：
- Command 和 Skill 是什么关系？
- 用户什么时候调用 Command，什么时候调用 Skill？
- Command 是 Skill 的入口吗？

**从代码推断**：
- Command 是用户界面（斜杠命令）
- Skill 是实现逻辑
- 但文档中没有明确说明

### 4. 文档散落多处 📂 **低等**

**当前位置**：
- `docs/` - 部分新文档
- `knowledge/` - 旧文档
- 根目录 - 临时分析文档（REVIEW_REPORT.md, SKILL_ANALYSIS.md 等）

**问题**：
- 找不到权威文档
- 不知道去哪里查找信息

### 5. 测试用例生成理论不统一 📊 **低等**

**testcase-generator SKILL.md** 中存在两套描述：

**版本1** (文档前半部分):
- 基于"等价类划分"和"边界值分析"理论
- 强调理论驱动，可量化
- 详细的输入项分析、等价类划分

**版本2** (文档后半部分):
- "场景化设计"方法
- 3-5 个用例的经验值
- 多角度思考（正向流程、边界值、异常输入）

**问题**：同一个文档中出现两套不同的方法论，令人困惑。

### 6. 产物格式不一致 📄 **低等**

**docs/统一过程产物规范.md**:
```
过程产物使用 md 格式
```

**问题**：
- 过于简单，没有说明细节
- 没有说明哪些产物使用 md，哪些使用其他格式
- 没有说明 md 的具体格式规范

## 二、统一规范建议

### 1. 用例格式的统一定义

**明确两套格式的关系**：

```
Markdown 文本协议（中间格式）
     ↓
  解析脚本
     ↓
平台导入格式（最终交付）
```

**文档结构建议**：
```
docs/
  specs/                          # 规范文档
    testcase-format.md            # 用例格式总览（NEW）
    testcase-markdown-protocol.md # Markdown 文本协议（迁移自 knowledge）
    testcase-import-schema.md     # 平台导入 Schema（迁移自 docs/测试用例处理）
    testcase-plan-format.md       # 测试规划格式（迁移自 knowledge）
```

### 2. 流程文档的统一位置

**建议结构**：
```
docs/
  workflows/                      # 流程文档
    requirement/                  # 需求处理流程
      01-overview.md
      02-parse.md
      03-test.md
      04-merge.md
      05-issue-types.md
    testcase/                     # 测试用例流程
      01-overview.md
      02-plan.md
      03-generate.md
      04-export.md
```

**删除重复**：
- 删除 `knowledge/3-workflow/`（内容迁移到 docs/workflows/requirement/）
- 删除 `docs/需求处理/`（合并到 docs/workflows/requirement/）

### 3. Command 和 Skill 的关系说明

**新增文档**：`docs/architecture/command-skill-relationship.md`

**内容要点**：
```markdown
# Command 和 Skill 的关系

## 定义

- **Command**：用户界面，斜杠命令（如 /twu:testcase-gen）
- **Skill**：执行逻辑，由 Command 调用

## 调用关系

/twu:testcase-gen (Command)
    ↓
testcase-generator (Skill)
    ↓
scripts/validate.py, merge.py 等

## 文件结构

commands/
  testcase-gen.md        # 用户文档，说明命令用法
skills/
  testcase-generator/
    SKILL.md             # Skill 定义，说明执行流程
    scripts/             # 脚本实现
```

### 4. 文档结构的统一组织

**建议的最终结构**：
```
docs/
  README.md                       # 文档导航
  architecture/                   # 架构文档
    overview.md                   # 系统架构总览
    command-skill-relationship.md # Command-Skill 关系
  specs/                          # 规范文档
    testcase-format.md            # 用例格式总览
    testcase-markdown-protocol.md # Markdown 文本协议
    testcase-import-schema.md     # 平台导入 Schema
    testcase-plan-format.md       # 测试规划格式
    requirement-issue-types.md    # 需求问题类型
  workflows/                      # 流程文档
    requirement/                  # 需求处理流程
      01-overview.md
      02-parse.md
      03-test.md
      04-merge.md
    testcase/                     # 测试用例流程
      01-overview.md
      02-plan.md
      03-generate.md
      04-export.md
  guides/                         # 使用指南
    quick-start.md                # 快速开始
    user-guide.md                 # 用户指南
    contributor-guide.md          # 贡献者指南
```

**删除/归档**：
```
knowledge/                        # 删除（内容迁移到 docs）
REVIEW_REPORT.md                  # 归档到 docs/archive/
SKILL_ANALYSIS.md                 # 归档到 docs/archive/
COMMAND_ANALYSIS.md               # 归档到 docs/archive/
DOCUMENT_ANALYSIS.md              # 归档到 docs/archive/
MIGRATION_PLAN.md                 # 归档到 docs/archive/
FIXES.md                          # 归档到 docs/archive/
```

### 5. 测试用例生成方法论的统一

**建议**：在 testcase-generator SKILL.md 中统一为一套方法论

**推荐方法**：保留"等价类划分 + 边界值分析"理论框架，但简化表述

**修改要点**：
- 删除重复的流程描述
- 保留理论基础部分
- 简化执行流程
- 统一输出格式说明（明确是 Markdown 文本协议）

### 6. 产物格式规范的完善

**新增文档**：`docs/specs/artifact-formats.md`

**内容要点**：
```markdown
# 产物格式规范

## 需求处理阶段

| 产物 | 格式 | 说明 |
|------|------|------|
| 原始需求 | PDF/Word/图片 | 用户上传 |
| 清洗后需求 | Markdown | index.md + assets/ |
| 问题清单 | JSON | issues.json |
| 完备需求 | Markdown | index.md |

## 测试用例阶段

| 产物 | 格式 | 说明 |
|------|------|------|
| 测试规划 | Markdown | plan.md |
| 测试用例（中间） | Markdown 文本协议 | {模块}/{测试点}.md |
| 测试用例（汇总） | Markdown 文本协议 | all_cases.md |
| 测试用例（交付） | Excel/XMind | export.xlsx |
```

## 三、执行计划

### Phase 1: 重组文档结构（优先）

1. 创建新的 docs 目录结构
2. 迁移内容到新位置
3. 删除重复文档
4. 归档临时分析文档

### Phase 2: 统一规范内容（重要）

1. 编写 `testcase-format.md`（用例格式总览）
2. 编写 `command-skill-relationship.md`（关系说明）
3. 编写 `artifact-formats.md`（产物格式规范）
4. 更新 README.md（添加文档导航）

### Phase 3: 修正 Skill 文档（必要）

1. 清理 testcase-generator SKILL.md 中的重复内容
2. 统一方法论描述
3. 明确输出格式（Markdown 文本协议）

### Phase 4: 验证和测试（验证）

1. 检查所有文档链接
2. 验证流程完整性
3. 确保没有遗漏的内容

## 四、风险和注意事项

### 风险

1. **文档迁移可能遗漏内容**
   - 缓解措施：逐个文件对比，确保所有内容都已迁移

2. **链接失效**
   - 缓解措施：迁移后全局搜索并更新所有文档链接

3. **用户习惯改变**
   - 缓解措施：保留旧路径的重定向说明

### 注意事项

1. **保留 knowledge 目录作为归档**（暂不删除，标记为 deprecated）
2. **在根目录添加 MIGRATION.md** 说明文档位置变更
3. **更新所有 Skill 和 Command 文档中的引用路径**

## 五、总结

当前主要问题：

1. ⚠️ **用例格式规范冲突** - 需要明确两套格式的关系
2. 📁 **流程文档重复** - 需要合并和统一位置
3. 🔗 **Command-Skill 关系不清** - 需要文档说明
4. 📂 **文档散落多处** - 需要统一组织
5. 📊 **测试理论不统一** - 需要统一方法论
6. 📄 **产物格式不完整** - 需要完善规范

统一后的文档结构清晰、职责明确、易于维护。
