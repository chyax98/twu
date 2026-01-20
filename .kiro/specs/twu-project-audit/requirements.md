# Requirements Document

## Introduction

本规范定义了 TWU（Test Writing Utility）项目的系统化审查流程，用于从结构、格式、脚本、文档、示例和冗余六个维度全面审核项目的一致性和完整性。TWU 是一个基于 Claude Code 的测试用例生成工具链，包含 5 个命令、5 个技能、多个规范文档和辅助脚本。

## Glossary

- **Audit_System**: TWU 项目审查系统，执行本规范定义的所有审查任务
- **Command**: 位于 `.claude/commands/` 目录下的斜杠命令文件（.md 格式）
- **Skill**: 位于 `.claude/skills/{skill-name}/SKILL.md` 的技能定义文件
- **Spec_Document**: 位于 `docs/specs/` 目录下的规范文档
- **Script**: 位于 `.claude/skills/*/scripts/` 目录下的 Python 脚本
- **Text_Protocol**: 测试用例文本协议 v0.2，定义测试用例的 Markdown 格式
- **Test_Type_Enum**: 12 种测试类型枚举值（功能、兼容性、易用性等）
- **Example_File**: 位于 `test-example/` 目录下的示例文件
- **Audit_Report**: 审查结果报告，记录发现的问题和建议

## Requirements

### Requirement 1: 结构一致性审查

**User Story:** As a 项目维护者, I want to 验证命令与技能的一一对应关系, so that 确保项目结构完整且无孤立组件。

#### Acceptance Criteria

1. WHEN Audit_System 执行结构审查 THEN THE Audit_System SHALL 验证每个 Command 都有对应的 Skill 目录存在
2. WHEN Audit_System 检查命令-技能映射 THEN THE Audit_System SHALL 验证以下对应关系：
   - `req-parse.md` ↔ `req-parser/SKILL.md`
   - `req-test.md` ↔ `req-tester/SKILL.md`
   - `req-merge.md` ↔ `req-merger/SKILL.md`
   - `testcase-plan.md` ↔ `testcase-planner/SKILL.md`
   - `testcase-gen.md` ↔ `testcase-generator/SKILL.md`
3. WHEN Audit_System 比较 Command 和 Skill 的描述 THEN THE Audit_System SHALL 验证两者的 description 字段语义一致
4. WHEN Audit_System 检查触发条件 THEN THE Audit_System SHALL 验证 Command 中定义的触发条件与 Skill 中的触发条件一致
5. WHEN Audit_System 检查执行流程 THEN THE Audit_System SHALL 验证 Command 和 Skill 中描述的执行步骤顺序和内容一致
6. WHEN Audit_System 检查脚本路径引用 THEN THE Audit_System SHALL 验证所有 `$CLAUDE_PROJECT_DIR` 路径引用格式正确且指向存在的文件

### Requirement 2: 格式规范一致性审查

**User Story:** As a 项目维护者, I want to 验证所有文件遵循统一的格式规范, so that 确保生成的测试用例可被正确解析和导入。

#### Acceptance Criteria

1. WHEN Audit_System 检查 Text_Protocol 版本 THEN THE Audit_System SHALL 验证所有引用测试用例文本协议的文件都使用 v0.2 版本
2. WHEN Audit_System 检查 Test_Type_Enum THEN THE Audit_System SHALL 验证以下 12 种类型在所有文件中定义一致：
   - 功能、兼容性、易用性、性能、稳定性、安全性
   - 可靠性、效果（AI类、资源类）、效果（硬件器件类）
   - 可维护性、可移植性、埋点
3. WHEN Audit_System 检查优先级定义 THEN THE Audit_System SHALL 验证 P1-P5 优先级在所有文件中定义一致
4. WHEN Audit_System 检查示例代码格式 THEN THE Audit_System SHALL 验证所有 Markdown 代码块使用正确的语言标识符
5. WHEN Audit_System 检查字段格式 THEN THE Audit_System SHALL 验证测试用例必填字段定义一致：优先级、测试类型、测试步骤、预期结果
6. WHEN Audit_System 检查步骤编号格式 THEN THE Audit_System SHALL 验证步骤格式规范一致：`1. xxx。2. xxx`

### Requirement 3: 脚本可用性审查

**User Story:** As a 项目维护者, I want to 验证所有脚本可正常执行, so that 确保工具链功能完整可用。

#### Acceptance Criteria

1. WHEN Audit_System 检查脚本存在性 THEN THE Audit_System SHALL 验证以下脚本文件存在：
   - `.claude/skills/req-parser/scripts/parse_doc.py`
   - `.claude/skills/testcase-generator/scripts/validate.py`
   - `.claude/skills/testcase-generator/scripts/detect_duplicates.py`
   - `.claude/skills/testcase-generator/scripts/merge.py`
   - `.claude/skills/testcase-generator/scripts/to_excel.py`
   - `.claude/skills/testcase-generator/scripts/parse_text_protocol.py`
   - `.claude/hooks/session-end.py`
2. WHEN Audit_System 检查脚本语法 THEN THE Audit_System SHALL 验证所有 Python 脚本无语法错误
3. WHEN Audit_System 检查依赖声明 THEN THE Audit_System SHALL 验证 `pyproject.toml` 中声明了所有脚本所需的依赖包
4. WHEN Audit_System 检查脚本引用一致性 THEN THE Audit_System SHALL 验证 Skill 文件中引用的脚本路径与实际文件路径一致
5. IF 脚本文件不存在 THEN THE Audit_System SHALL 在 Audit_Report 中标记为严重错误并列出缺失文件
6. WHEN Audit_System 检查脚本执行权限 THEN THE Audit_System SHALL 验证 hooks 脚本具有可执行权限（Unix 系统）

### Requirement 4: 文档内容审查

**User Story:** As a 项目维护者, I want to 验证所有文档内容完整且相互一致, so that 确保文档可作为可靠的参考资料。

#### Acceptance Criteria

1. WHEN Audit_System 检查规范文档完整性 THEN THE Audit_System SHALL 验证以下文档存在且内容非空：
   - `docs/specs/测试用例文本协议.md`
   - `docs/specs/测试用例导入规范.md`
   - `docs/specs/测试规划格式.md`
   - `docs/specs/产物格式规范.md`
   - `docs/specs/需求问题类型.md`
2. WHEN Audit_System 检查文档交叉引用 THEN THE Audit_System SHALL 验证文档间的引用路径正确且目标文件存在
3. WHEN Audit_System 检查 README.md THEN THE Audit_System SHALL 验证 README 中描述的命令列表与实际命令文件一致
4. WHEN Audit_System 检查 README.md THEN THE Audit_System SHALL 验证 README 中描述的目录结构与实际目录结构一致
5. WHEN Audit_System 检查文档与实现一致性 THEN THE Audit_System SHALL 验证规范文档中定义的格式与 Skill 文件中描述的格式一致
6. WHEN Audit_System 检查版本号一致性 THEN THE Audit_System SHALL 验证所有文档中引用的协议版本号一致（当前为 v0.2）
7. WHEN Audit_System 检查 TypeScript Interface THEN THE Audit_System SHALL 验证 `测试用例导入规范.md` 中的 Interface 定义与 `测试用例文本协议.md` 中的字段定义一致

### Requirement 5: 示例文件审查

**User Story:** As a 项目维护者, I want to 验证示例文件符合规范且覆盖主要场景, so that 示例可作为正确的参考模板。

#### Acceptance Criteria

1. WHEN Audit_System 检查示例文件格式 THEN THE Audit_System SHALL 验证 `test-example/test-case/all_cases.md` 符合 Text_Protocol v0.2 格式
2. WHEN Audit_System 检查示例必填字段 THEN THE Audit_System SHALL 验证示例中每个用例都包含：优先级标签、测试类型、测试步骤、预期结果
3. WHEN Audit_System 检查示例测试类型 THEN THE Audit_System SHALL 验证示例中使用的测试类型都在 Test_Type_Enum 中
4. WHEN Audit_System 检查示例优先级分布 THEN THE Audit_System SHALL 验证示例覆盖了 P1-P5 中至少 3 个优先级
5. WHEN Audit_System 检查示例场景覆盖 THEN THE Audit_System SHALL 验证示例包含正向用例和反向用例
6. WHEN Audit_System 检查示例步骤格式 THEN THE Audit_System SHALL 验证示例中的步骤编号从 1 开始连续递增
7. IF 示例文件格式错误 THEN THE Audit_System SHALL 使用 validate.py 脚本输出具体错误信息

### Requirement 6: 冗余检查

**User Story:** As a 项目维护者, I want to 识别项目中的冗余和未使用资源, so that 保持项目整洁高效。

#### Acceptance Criteria

1. WHEN Audit_System 检查重复功能 THEN THE Audit_System SHALL 验证不存在功能重复的命令或技能文件
2. WHEN Audit_System 检查未使用脚本 THEN THE Audit_System SHALL 识别 scripts 目录下未被任何 Skill 或 Command 引用的脚本
3. WHEN Audit_System 检查 hooks 配置 THEN THE Audit_System SHALL 验证 `.claude/settings.json` 中配置的 hooks 与 `.claude/hooks/` 目录下的文件匹配
4. WHEN Audit_System 检查空目录 THEN THE Audit_System SHALL 识别 `.claude/skills/*/scripts/` 下的空目录（如 `req-merger/scripts/`）
5. WHEN Audit_System 检查孤立文件 THEN THE Audit_System SHALL 识别 `docs/` 目录下未被引用的文档文件
6. WHEN Audit_System 检查重复定义 THEN THE Audit_System SHALL 验证 Test_Type_Enum 和优先级定义没有在多处重复定义且不一致

### Requirement 7: 审查报告生成

**User Story:** As a 项目维护者, I want to 获得结构化的审查报告, so that 可以系统地修复发现的问题。

#### Acceptance Criteria

1. WHEN Audit_System 完成所有审查 THEN THE Audit_System SHALL 生成 Audit_Report 文件
2. THE Audit_Report SHALL 包含以下章节：
   - 审查摘要（通过/警告/错误数量统计）
   - 结构一致性审查结果
   - 格式规范一致性审查结果
   - 脚本可用性审查结果
   - 文档内容审查结果
   - 示例文件审查结果
   - 冗余检查结果
   - 修复建议列表
3. WHEN Audit_System 发现问题 THEN THE Audit_System SHALL 为每个问题标记严重程度：
   - `critical`: 阻塞使用，必须修复
   - `warning`: 影响一致性，建议修复
   - `info`: 优化建议，可选修复
4. WHEN Audit_System 生成报告 THEN THE Audit_System SHALL 为每个问题提供具体的文件位置和行号（如适用）
5. WHEN Audit_System 生成报告 THEN THE Audit_System SHALL 为每个问题提供修复建议
6. THE Audit_Report SHALL 使用 Markdown 格式输出到 `audit-report.md`
