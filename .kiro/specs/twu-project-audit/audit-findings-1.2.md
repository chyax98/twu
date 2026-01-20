# 审查发现 1.2 - 描述和触发条件一致性检查

> **审查时间**: 2025-01-13
> **审查范围**: 5 对命令-技能文件的 description 字段和触发条件
> **关联需求**: Requirements 1.3, 1.4

---

## 审查摘要

| 统计项 | 数量 |
|--------|------|
| 检查对数 | 5 |
| 一致 | 1 |
| 不一致 | 4 |
| 严重问题 (critical) | 1 |
| 警告 (warning) | 4 |
| 信息 (info) | 2 |

---

## 详细审查结果

### 1. req-parse.md ↔ req-parser/SKILL.md

#### Description 对比

| 来源 | Description |
|------|-------------|
| **Command** | `解析原始需求文档，转换为标准 Markdown 格式` |
| **Skill** | `文档解析器 - 将 PDF/Word/图片等原始文档转换为标准 Markdown。当用户执行 /twu:req-parse 命令或需要解析需求文档时使用。支持 PDF、Word、纯文本、图片等多种格式。` |

#### 触发条件对比

| 来源 | 触发条件 |
|------|----------|
| **Command** | 无明确触发条件定义（通过用法 `/twu:req-parse` 隐式触发） |
| **Skill** | `用户执行 /twu:req-parse 命令` 或 `目录中存在需要解析的文档（PDF、Word、图片等）` |

#### 发现

- **[warning] 描述详细程度不一致**: Command 描述简洁，Skill 描述更详细，包含支持格式列表。语义一致但详细程度不同。
- **[info] 触发条件补充**: Skill 额外定义了"目录中存在需要解析的文档"作为触发条件，Command 未提及。

---

### 2. req-test.md ↔ req-tester/SKILL.md

#### Description 对比

| 来源 | Description |
|------|-------------|
| **Command** | `生成需求评审问题清单 - 帮助测试人员发现需求中的模糊点、缺失点和矛盾点` |
| **Skill** | `需求评审问题清单生成器 - 基于需求文档生成结构化的问题清单，帮助测试人员识别需求中的模糊点、缺失点和矛盾点。当用户执行 /twu:req-test 命令或需要进行需求评审时使用。` |

#### 触发条件对比

| 来源 | 触发条件 |
|------|----------|
| **Command** | `需求已经过 /twu:req-parse 清洗`、`准备进入需求评审阶段`、`需要向产品确认需求细节` |
| **Skill** | `用户执行 /twu:req-test 命令`、`cleaned-requirements/index.md 存在` |

#### 发现

- **[warning] 描述语义一致但表述不同**: 两者核心功能描述一致（生成需求评审问题清单），但 Skill 使用"结构化的问题清单"，Command 使用"问题清单"。
- **[warning] 触发条件表述差异**: 
  - Command 使用业务语言描述触发时机（"准备进入需求评审阶段"）
  - Skill 使用技术语言描述前置条件（"cleaned-requirements/index.md 存在"）
  - 两者语义等价但表述风格不一致

---

### 3. req-merge.md ↔ req-merger/SKILL.md

#### Description 对比

| 来源 | Description |
|------|-------------|
| **Command** | `分析需求文档，识别问题并生成完备需求` |
| **Skill** | `需求分析器 - 对需求文档进行深度分析，从完整性、明确性、一致性等维度识别问题，生成问题清单供用户澄清，最终输出完备需求。当用户执行 /twu:req-merge 命令或需要合并需求澄清结果时使用。` |

#### 触发条件对比

| 来源 | 触发条件 |
|------|----------|
| **Command** | 无明确触发条件定义（前置检查要求 `cleaned-requirements/index.md` 存在） |
| **Skill** | `用户执行 /twu:req-merge 命令`、`cleaned-requirements/index.md 存在` |

#### 发现

- **[critical] 描述功能侧重点不一致**: 
  - Command 描述侧重"分析需求文档，识别问题并生成完备需求"
  - Skill 描述侧重"深度分析...生成问题清单供用户澄清"
  - Command 未提及"问题清单"这一中间产物，可能导致用户对命令功能理解偏差
- **[warning] 触发条件一致**: 两者都要求 `cleaned-requirements/index.md` 存在，但 Command 将其放在"前置检查"而非"触发条件"中。

---

### 4. testcase-plan.md ↔ testcase-planner/SKILL.md

#### Description 对比

| 来源 | Description |
|------|-------------|
| **Command** | `根据完备需求生成测试规划（测试项 + 测试点）` |
| **Skill** | `测试规划器 - 基于软件测试理论（等价类划分、边界值分析、场景法）将完备需求拆解为结构化的测试规划，输出测试项（ITEM）和测试点（POINT）。当用户执行 /twu:testcase-plan 命令或需要生成测试规划时使用。` |

#### 触发条件对比

| 来源 | 触发条件 |
|------|----------|
| **Command** | 前置检查要求 `clarified-requirements/index.md` 存在 |
| **Skill** | `用户执行 /twu:testcase-plan 命令`、`clarified-requirements/index.md 存在` |

#### 发现

- **[warning] 描述详细程度差异显著**: 
  - Command 描述简洁，仅说明输出内容
  - Skill 描述详细，强调"基于软件测试理论"的方法论
  - 建议 Command 也提及理论基础，保持一致性
- **[info] 术语不一致**: Command 使用"测试项 + 测试点"，Skill 使用"ITEM 和 POINT"。虽然语义相同，但术语表述不统一。

---

### 5. testcase-gen.md ↔ testcase-generator/SKILL.md

#### Description 对比

| 来源 | Description |
|------|-------------|
| **Command** | `根据测试规划分批生成测试用例` |
| **Skill** | `测试用例生成器 - 基于等价类划分和边界值分析理论，按测试点（POINT）分批生成高质量测试用例，输出为 Markdown 格式。当用户执行 /twu:testcase-gen 命令或需要生成测试用例时使用。` |

#### 触发条件对比

| 来源 | 触发条件 |
|------|----------|
| **Command** | 前置检查要求 `test-case/plan.md` 存在 |
| **Skill** | `用户执行 /twu:testcase-gen 命令`、`test-case/plan.md 存在` |

#### 发现

- **[warning] 描述详细程度差异**: 
  - Command 描述简洁
  - Skill 描述强调"基于等价类划分和边界值分析理论"和"高质量"
  - 建议保持一致的详细程度
- **[warning] 触发条件一致**: 两者前置条件相同，但表述位置不同（Command 在"前置检查"，Skill 在"触发条件"）

---

## 问题汇总

### Critical (1)

| # | 文件对 | 问题 | 建议修复 |
|---|--------|------|----------|
| 1 | req-merge.md ↔ req-merger/SKILL.md | Command 描述未提及"问题清单"中间产物，与 Skill 功能描述不一致 | 更新 Command description 为：`分析需求文档，生成问题清单供用户澄清，最终输出完备需求` |

### Warning (4)

| # | 文件对 | 问题 | 建议修复 |
|---|--------|------|----------|
| 1 | 所有文件对 | Command 描述普遍比 Skill 简洁，缺少方法论说明 | 统一描述风格，建议 Command 也简要提及核心方法 |
| 2 | req-test.md ↔ req-tester/SKILL.md | 触发条件表述风格不一致（业务语言 vs 技术语言） | 统一使用技术语言描述触发条件 |
| 3 | testcase-plan.md ↔ testcase-planner/SKILL.md | 术语不一致（"测试项 + 测试点" vs "ITEM 和 POINT"） | 统一使用一种术语，建议使用中文"测试项/测试点"并在括号中注明英文 |
| 4 | 所有文件对 | 触发条件位置不一致（Command 在"前置检查"，Skill 在"触发条件"） | 建议 Command 也增加明确的"触发条件"章节 |

### Info (2)

| # | 文件对 | 问题 | 建议 |
|---|--------|------|------|
| 1 | req-parse.md ↔ req-parser/SKILL.md | Skill 额外定义了目录存在文档作为触发条件 | 可保持现状，Skill 提供更详细的触发逻辑是合理的 |
| 2 | testcase-plan.md ↔ testcase-planner/SKILL.md | 术语表述不统一但语义相同 | 低优先级，可在后续版本统一 |

---

## 修复建议

### 高优先级

1. **更新 req-merge.md 的 description**
   ```yaml
   ---
   description: 分析需求文档，生成问题清单供用户澄清，最终输出完备需求
   ---
   ```

### 中优先级

2. **统一触发条件章节结构**
   - 建议所有 Command 文件增加明确的"触发条件"或"触发时机"章节
   - 与 Skill 文件的"触发条件"章节保持对应

3. **统一术语使用**
   - 建议统一使用"测试项（ITEM）"和"测试点（POINT）"格式
   - 在首次出现时给出中英文对照，后续可简写

### 低优先级

4. **统一描述详细程度**
   - Command 描述可适当增加方法论说明
   - 或 Skill 描述简化为与 Command 一致的简洁风格

---

## 审查结论

本次审查发现 **1 个严重问题** 和 **4 个警告**：

- **严重问题**: `req-merge.md` 的 description 与 `req-merger/SKILL.md` 功能描述不一致，缺少"问题清单"这一关键中间产物的说明
- **警告**: 各文件对的描述详细程度、触发条件表述风格、术语使用存在不一致

建议优先修复严重问题，警告级别问题可在后续迭代中逐步统一。
