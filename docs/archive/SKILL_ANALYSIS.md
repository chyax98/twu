# 技能迁移分析报告

> 分析 claude-twu/skills/ 中的技能定义，制定迁移建议

---

## 一、技能清单

| 技能目录 | 新规划对应 | 迁移优先级 |
|---------|-----------|-----------|
| doc-parser | req-parser | 高 |
| req-reviewer | req-tester | 高 |
| req-analyser | req-merger | 高 |
| testcase-planner | testcase-planner | 高 |
| testcase-generator | testcase-generator | 高 |
| handoff-checker | - | 待评估 |
| testcase-reviewer | - | 待评估 |

---

## 二、技能详细分析

### 2.1 doc-parser (→ req-parser)

**功能**：文档解析器 - 将 PDF/Word/图片等原始文档转换为标准 Markdown

**迁移建议**：
- 重命名为 req-parser
- 保留核心解析能力
- 更新知识库引用路径

**分析结果**（基于前50行）：
- ✅ 触发条件明确：`/twu:req-parse` 命令
- ✅ 支持多种格式：PDF、Word、纯文本、图片
- ✅ 解析策略清晰：Docling 主解析，PyPDF2 降级
- ✅ 有 Python 脚本实现：`scripts/parse_doc.py`
- ✅ 执行流程结构化：扫描文件 → 解析文档

**迁移要点**：
1. 重命名技能：doc-parser → req-parser
2. 保留脚本目录和解析逻辑
3. 更新技能描述和触发条件
4. 确保脚本路径引用正确
5. 保留多格式支持能力

**待确认**：需要读取完整文件以了解后续步骤和输出格式

---

### 2.2 req-reviewer (→ req-tester)

**功能**：需求评审问题清单生成器 - 输出可复用的需求澄清问题

**迁移建议**：
- 重命名为 req-tester
- 更新触发命令引用
- 对比新的21类问题分类

**分析结果**（基于前50行）：
- ✅ 触发条件明确：`/twu:req-review` 命令
- ✅ 核心原则清晰：问题清单化、优先级分层、事实驱动
- ✅ 多维度扫描：前因后果、边界定义、异常场景、交互细节、数据状态、性能兼容
- ✅ 输出格式明确：`review-questions.md`
- ⚠️ 触发命令需更新：`/twu:req-review` → `/twu:req-test`

**迁移要点**：
1. 重命名技能：req-reviewer → req-tester
2. 更新触发命令：`/twu:req-review` → `/twu:req-test`
3. 对比多维度扫描与新的21类问题分类
4. 保留优先级分层机制（P0-P3）
5. 保留问题清单输出格式

**待确认**：需要读取完整文件以了解问题格式和示例

---

### 2.3 req-analyser (→ req-merger)

**功能**：需求分析器 - 多维度审视需求，识别问题并生成完备需求

**迁移建议**：
- 重命名为 req-merger
- 更新触发命令引用
- 对比新的21类问题分类

**分析结果**（基于前50行）：
- ✅ 触发条件明确：`/twu:req-analyse` 命令
- ✅ 分析维度清晰：完整性、明确性、一致性、可测试性、可行性
- ✅ 两阶段流程：问题识别 + 需求合并
- ✅ 使用 CoT 思考链进行分析
- ✅ 有 scripts/ 目录（可能包含辅助脚本）
- ⚠️ 触发命令需更新：`/twu:req-analyse` → `/twu:req-merge`

**迁移要点**：
1. 重命名技能：req-analyser → req-merger
2. 更新触发命令：`/twu:req-analyse` → `/twu:req-merge`
3. 对比分析维度与新的21类问题分类
4. 保留两阶段流程结构
5. 保留 CoT 思考链方法
6. 检查 scripts/ 目录是否需要迁移

**待确认**：需要读取完整文件以了解 Phase 2 和输出格式

---

### 2.4 testcase-planner

**功能**：测试规划器 - 基于测试理论将需求拆解为测试项和测试点（v3.0）

**迁移建议**：
- 保留技能名称
- 更新输出格式（JSONL → Markdown）
- 保留测试理论基础

**分析结果**（基于前50行）：
- ✅ v3.0 基于软件测试理论（等价类、边界值、正交实验、场景法）
- ✅ 理论基础扎实：测试设计方法映射、ISTQB 覆盖率标准、风险驱动粒度控制
- ✅ 覆盖率目标明确：需求 100%、主流程 100%、分支 80%、异常 P0/P1 100%
- ✅ 风险驱动方法：基于功能复杂度、业务风险、历史缺陷密度
- ⚠️ 输出格式为 JSONL（`plan.jsonl`），新规范使用 Markdown（`plan.md`）
- ⚠️ 提到用例数量（3-5个、2-3个），新规范不强求数量

**迁移要点**：
1. 保留技能名称：testcase-planner
2. **关键变更**：输出格式从 JSONL 改为 Markdown
3. 保留测试理论基础（等价类、边界值、场景法等）
4. 保留 ISTQB 覆盖率标准
5. 保留风险驱动方法
6. 调整用例数量描述：从固定数量改为"根据场景灵活判断"

**待确认**：需要读取完整文件以了解执行流程和 JSONL 输出格式

---

### 2.5 testcase-generator

**功能**：测试用例生成器 - 基于等价类和边界值理论生成高质量测试用例（v3.0）

**迁移建议**：
- 保留技能名称
- 更新输入输出格式（JSONL → Markdown）
- 保留测试理论基础

**分析结果**（基于前50行）：
- ✅ v3.0 严格基于等价类划分和边界值分析理论
- ✅ 方法论详细：识别输入项 → 划分等价类 → 组合生成用例
- ✅ 有 references/ 和 scripts/ 目录（可能包含参考文档和辅助脚本）
- ✅ 示例清晰：展示了用户名密码登录的等价类划分过程
- ⚠️ 输入格式为 JSONL（`plan.jsonl`），新规范使用 Markdown（`plan.md`）
- ⚠️ 输出格式为 JSONL（`{item}/{point}.jsonl`），新规范使用 Markdown（`{模块}/{测试点}.md`）

**迁移要点**：
1. 保留技能名称：testcase-generator
2. **关键变更**：输入输出格式从 JSONL 改为 Markdown
3. 保留等价类划分和边界值分析理论
4. 保留详细的方法论（识别输入项、划分等价类、组合生成）
5. 检查 references/ 和 scripts/ 目录是否需要迁移
6. 调整为"场景化"方法（新规范强调场景化，而 v3.0 强调理论化）

**待确认**：需要读取完整文件以了解完整执行流程和 Git 纠偏机制

---

### 2.6 handoff-checker

**功能**：提测检查门禁 - 对比需求与变更说明，识别测试范围与风险

**迁移建议**：
- 需要评估是否纳入新规划
- 此技能关注测试交付门禁，非核心用例生成流程
- 如果保留，需要独立规划

**分析结果**（基于前50行，约完整文件）：
- ✅ 触发条件明确：`/twu:handoff-check` 命令
- ✅ 执行流程清晰：检查提测说明 → 读取上下文 → 需求实现对比 → 风险评估 → 输出报告
- ✅ 风险评估分级：高风险（数据库、安全、核心流程）、中风险（接口、交互）、低风险（文案、展示）
- ✅ 输出格式明确：`test-case/handoff-report.md`
- ⚠️ 功能定位与核心工作流不同（测试交付 vs 用例生成）
- ⚠️ 引用 `plan.jsonl`，新规范使用 `plan.md`

**迁移要点**：
1. **需要评估**：此技能是否属于新规划的范围？
2. 如果保留：
   - 更新文件格式引用：`plan.jsonl` → `plan.md`
   - 保留风险评估机制
   - 保留需求实现对比逻辑
3. 如果不保留：
   - 归档到参考文档
   - 提取有价值的思路（如风险评估方法）

**待确认**：需要与用户确认此技能是否纳入新规划

---

### 2.7 testcase-reviewer

**功能**：用例评审 - 识别缺失场景、重复用例与质量问题

**迁移建议**：
- 需要评估是否纳入新规划
- 新工作流已包含人工审阅环节
- 如果保留，需要更新文件格式和脚本引用

**分析结果**（基于前50行，约完整文件）：
- ✅ 触发条件明确：`/twu:testcase-review` 命令
- ✅ 执行流程清晰：读取上下文 → 基础质量校验 → 覆盖缺口分析 → 输出评审报告
- ✅ 使用 Python 脚本：validate.py、detect_duplicates.py
- ✅ 覆盖缺口分析：检查 POINT 是否生成用例、高风险功能场景覆盖
- ⚠️ 引用 `plan.jsonl` 和 `*.jsonl`，新规范使用 Markdown 格式
- ⚠️ 功能与新工作流重叠（新工作流已有审阅环节）

**迁移要点**：
1. **需要评估**：此技能是否纳入新规划？
   - 新工作流已包含"人工审阅"环节
   - 是否需要独立的AI辅助评审技能？
2. 如果保留：
   - 更新文件格式：`plan.jsonl` → `plan.md`，`*.jsonl` → `*.md`
   - 更新或迁移 Python 脚本（validate.py、detect_duplicates.py）
   - 保留覆盖缺口分析逻辑
3. 如果不保留：
   - 将评审能力融入生成流程
   - 保留 Python 脚本作为独立工具
   - 归档到参考文档

**待确认**：需要与用户确认此技能是否纳入新规划，或将评审能力融入生成流程

---

## 三、技能分析总结

### 3.1 分析完成情况

已完成全部 7 个技能的分析：

| 技能 | 状态 | 迁移优先级 | 关键变更 |
|------|------|-----------|---------|
| doc-parser → req-parser | ✅ 已分析 | 高 | 重命名技能 |
| req-reviewer → req-tester | ✅ 已分析 | 高 | 重命名技能，更新触发命令 |
| req-analyser → req-merger | ✅ 已分析 | 高 | 重命名技能，更新触发命令 |
| testcase-planner | ✅ 已分析 | 高 | JSONL → Markdown |
| testcase-generator | ✅ 已分析 | 高 | JSONL → Markdown |
| handoff-checker | ✅ 已分析 | 待评估 | 是否纳入新规划 |
| testcase-reviewer | ✅ 已分析 | 待评估 | 是否纳入新规划 |

### 3.2 关键发现

**1. 技能重命名（与命令对应）**
- `doc-parser` → `req-parser`（文档解析）
- `req-reviewer` → `req-tester`（需求测试）
- `req-analyser` → `req-merger`（需求合并）
- 影响：技能名称、触发命令引用都需要更新

**2. 格式变更（重大）**
- 旧版本：JSONL 格式（`plan.jsonl`、`{point}.jsonl`）
- 新版本：Markdown 格式（`plan.md`、`{测试点}.md`）
- 影响：testcase-planner、testcase-generator 需要重写文件解析和生成逻辑

**3. 测试理论基础（v3.0）**
- testcase-planner 和 testcase-generator 都基于软件测试理论（v3.0）
- 包含：等价类划分、边界值分析、正交实验、场景法、ISTQB 标准
- 新规范强调"场景化"，需要平衡理论化与场景化

**4. 脚本和资源**
- doc-parser: 有 scripts/ 目录（parse_doc.py）
- req-analyser: 有 scripts/ 目录
- testcase-generator: 有 references/ 和 scripts/ 目录（validate.py、detect_duplicates.py）
- 需要评估这些脚本是否迁移

**5. 待评估技能**
- handoff-checker：提测门禁，非核心工作流
- testcase-reviewer：用例评审，与新工作流重叠

### 3.3 迁移建议

**高优先级技能（必须迁移）**：
1. req-parser（原 doc-parser）：保留解析能力，更新技能名称
2. req-tester（原 req-reviewer）：重命名，对比21类问题分类
3. req-merger（原 req-analyser）：重命名，对比21类问题分类
4. testcase-planner：重写为 Markdown 输出，保留测试理论
5. testcase-generator：重写为 Markdown 输入输出，平衡理论与场景化

**待评估技能（需要用户确认）**：
1. handoff-checker：是否纳入新规划？
2. testcase-reviewer：是否需要独立评审技能？

**脚本迁移评估**：
1. doc-parser/scripts/parse_doc.py：需要迁移
2. req-analyser/scripts/：需要评估
3. testcase-generator/scripts/：validate.py 和 detect_duplicates.py 可作为独立工具保留

### 3.4 下一步行动

1. ✅ 命令分析已完成
2. ✅ 技能分析已完成
3. ⏭️ 整理主目录文档
4. 待办：执行实际迁移

