# Design Document: TWU Project Audit

## Overview

TWU 项目审查系统是一个自动化审查工具，用于验证 TWU（Test Writing Utility）项目的一致性和完整性。系统通过六个维度的审查（结构、格式、脚本、文档、示例、冗余）全面检查项目状态，并生成结构化的审查报告。

审查系统采用模块化设计，每个审查维度作为独立的审查器（Auditor），由审查协调器（Audit Coordinator）统一调度执行，最终由报告生成器（Report Generator）汇总输出。

## Architecture

```mermaid
graph TB
    subgraph "Audit System"
        AC[Audit Coordinator<br/>审查协调器]
        
        subgraph "Auditors 审查器"
            SA[Structure Auditor<br/>结构审查器]
            FA[Format Auditor<br/>格式审查器]
            SCA[Script Auditor<br/>脚本审查器]
            DA[Document Auditor<br/>文档审查器]
            EA[Example Auditor<br/>示例审查器]
            RA[Redundancy Auditor<br/>冗余审查器]
        end
        
        RG[Report Generator<br/>报告生成器]
    end
    
    subgraph "Project Files 项目文件"
        CMD[.claude/commands/*.md]
        SKL[.claude/skills/*/SKILL.md]
        SCR[.claude/skills/*/scripts/*.py]
        DOC[docs/specs/*.md]
        EXM[test-example/]
        CFG[.claude/settings.json]
    end
    
    AC --> SA
    AC --> FA
    AC --> SCA
    AC --> DA
    AC --> EA
    AC --> RA
    
    SA --> CMD
    SA --> SKL
    FA --> DOC
    FA --> SKL
    SCA --> SCR
    SCA --> CFG
    DA --> DOC
    EA --> EXM
    RA --> CMD
    RA --> SKL
    RA --> SCR
    
    SA --> RG
    FA --> RG
    SCA --> RG
    DA --> RG
    EA --> RG
    RA --> RG
    
    RG --> RPT[audit-report.md]
```

## Components and Interfaces

### 1. Audit Coordinator（审查协调器）

负责协调所有审查器的执行顺序和结果收集。

```python
class AuditCoordinator:
    """审查协调器 - 统一调度所有审查任务"""
    
    def __init__(self, project_root: str):
        """
        初始化审查协调器
        
        Args:
            project_root: TWU 项目根目录路径
        """
        pass
    
    def register_auditor(self, auditor: BaseAuditor) -> None:
        """注册审查器"""
        pass
    
    def run_all_audits(self) -> AuditResult:
        """
        执行所有注册的审查器
        
        Returns:
            AuditResult: 包含所有审查结果的汇总对象
        """
        pass
    
    def run_audit(self, auditor_name: str) -> AuditResult:
        """执行指定的审查器"""
        pass
```

### 2. Base Auditor（审查器基类）

所有审查器的抽象基类，定义统一接口。

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional

class Severity(Enum):
    """问题严重程度"""
    CRITICAL = "critical"  # 阻塞使用，必须修复
    WARNING = "warning"    # 影响一致性，建议修复
    INFO = "info"          # 优化建议，可选修复

@dataclass
class AuditIssue:
    """审查发现的问题"""
    severity: Severity
    category: str           # 问题类别（结构/格式/脚本等）
    title: str              # 问题标题
    description: str        # 问题描述
    file_path: Optional[str] = None  # 相关文件路径
    line_number: Optional[int] = None  # 行号
    suggestion: Optional[str] = None   # 修复建议

@dataclass
class AuditResult:
    """单个审查器的结果"""
    auditor_name: str
    passed: bool
    issues: List[AuditIssue]
    summary: str

class BaseAuditor(ABC):
    """审查器基类"""
    
    def __init__(self, project_root: str):
        self.project_root = project_root
        self.issues: List[AuditIssue] = []
    
    @abstractmethod
    def audit(self) -> AuditResult:
        """执行审查，返回结果"""
        pass
    
    def add_issue(self, issue: AuditIssue) -> None:
        """添加发现的问题"""
        self.issues.append(issue)
```

### 3. Structure Auditor（结构审查器）

检查命令与技能的对应关系和一致性。

```python
class StructureAuditor(BaseAuditor):
    """结构一致性审查器"""
    
    # 命令-技能映射关系
    COMMAND_SKILL_MAP = {
        "req-parse.md": "req-parser",
        "req-test.md": "req-tester",
        "req-merge.md": "req-merger",
        "testcase-plan.md": "testcase-planner",
        "testcase-gen.md": "testcase-generator",
    }
    
    def audit(self) -> AuditResult:
        """
        执行结构审查
        
        检查项：
        1. 命令文件存在性
        2. 技能目录存在性
        3. SKILL.md 文件存在性
        4. 描述一致性
        5. 触发条件一致性
        6. 脚本路径引用正确性
        """
        pass
    
    def _check_command_skill_mapping(self) -> None:
        """检查命令-技能映射"""
        pass
    
    def _check_description_consistency(self, cmd_path: str, skill_path: str) -> None:
        """检查描述一致性"""
        pass
    
    def _check_script_path_references(self, skill_path: str) -> None:
        """检查脚本路径引用"""
        pass
```

### 4. Format Auditor（格式审查器）

检查格式规范的一致性。

```python
class FormatAuditor(BaseAuditor):
    """格式规范一致性审查器"""
    
    # 标准测试类型枚举
    STANDARD_TEST_TYPES = [
        "功能", "兼容性", "易用性", "性能", "稳定性", "安全性",
        "可靠性", "效果（AI类、资源类）", "效果（硬件器件类）",
        "可维护性", "可移植性", "埋点"
    ]
    
    # 标准优先级
    STANDARD_PRIORITIES = ["P1", "P2", "P3", "P4", "P5"]
    
    def audit(self) -> AuditResult:
        """
        执行格式审查
        
        检查项：
        1. 文本协议版本一致性
        2. 测试类型枚举一致性
        3. 优先级定义一致性
        4. 必填字段定义一致性
        5. 步骤格式规范一致性
        """
        pass
    
    def _extract_test_types_from_file(self, file_path: str) -> List[str]:
        """从文件中提取测试类型定义"""
        pass
    
    def _check_protocol_version(self, file_path: str) -> None:
        """检查协议版本"""
        pass
```

### 5. Script Auditor（脚本审查器）

检查脚本的可用性。

```python
class ScriptAuditor(BaseAuditor):
    """脚本可用性审查器"""
    
    # 必需的脚本列表
    REQUIRED_SCRIPTS = [
        ".claude/skills/req-parser/scripts/parse_doc.py",
        ".claude/skills/testcase-generator/scripts/validate.py",
        ".claude/skills/testcase-generator/scripts/detect_duplicates.py",
        ".claude/skills/testcase-generator/scripts/merge.py",
        ".claude/skills/testcase-generator/scripts/to_excel.py",
        ".claude/skills/testcase-generator/scripts/parse_text_protocol.py",
        ".claude/hooks/session-end.py",
    ]
    
    def audit(self) -> AuditResult:
        """
        执行脚本审查
        
        检查项：
        1. 脚本文件存在性
        2. Python 语法正确性
        3. 依赖声明完整性
        4. 脚本引用一致性
        """
        pass
    
    def _check_script_exists(self, script_path: str) -> bool:
        """检查脚本是否存在"""
        pass
    
    def _check_python_syntax(self, script_path: str) -> Optional[str]:
        """检查 Python 语法，返回错误信息或 None"""
        pass
    
    def _extract_imports(self, script_path: str) -> List[str]:
        """提取脚本的 import 依赖"""
        pass
    
    def _check_dependencies_declared(self, imports: List[str]) -> List[str]:
        """检查依赖是否在 pyproject.toml 中声明"""
        pass
```

### 6. Document Auditor（文档审查器）

检查文档内容的完整性和一致性。

```python
class DocumentAuditor(BaseAuditor):
    """文档内容审查器"""
    
    # 必需的规范文档
    REQUIRED_SPEC_DOCS = [
        "docs/specs/测试用例文本协议.md",
        "docs/specs/测试用例导入规范.md",
        "docs/specs/测试规划格式.md",
        "docs/specs/产物格式规范.md",
        "docs/specs/需求问题类型.md",
    ]
    
    def audit(self) -> AuditResult:
        """
        执行文档审查
        
        检查项：
        1. 规范文档存在性和非空
        2. 文档交叉引用正确性
        3. README 与实际一致性
        4. 版本号一致性
        5. Interface 定义一致性
        """
        pass
    
    def _check_document_exists_and_nonempty(self, doc_path: str) -> bool:
        """检查文档存在且非空"""
        pass
    
    def _extract_cross_references(self, doc_path: str) -> List[str]:
        """提取文档中的交叉引用"""
        pass
    
    def _check_readme_commands(self) -> None:
        """检查 README 中的命令列表"""
        pass
```

### 7. Example Auditor（示例审查器）

检查示例文件的规范性。

```python
class ExampleAuditor(BaseAuditor):
    """示例文件审查器"""
    
    def audit(self) -> AuditResult:
        """
        执行示例审查
        
        检查项：
        1. 示例文件格式符合 Text_Protocol v0.2
        2. 必填字段完整
        3. 测试类型在枚举中
        4. 优先级分布覆盖
        5. 正向/反向用例覆盖
        6. 步骤编号格式正确
        """
        pass
    
    def _parse_example_cases(self, file_path: str) -> List[dict]:
        """解析示例用例"""
        pass
    
    def _validate_case_format(self, case: dict) -> List[AuditIssue]:
        """验证单个用例格式"""
        pass
```

### 8. Redundancy Auditor（冗余审查器）

检查项目中的冗余资源。

```python
class RedundancyAuditor(BaseAuditor):
    """冗余检查审查器"""
    
    def audit(self) -> AuditResult:
        """
        执行冗余检查
        
        检查项：
        1. 重复功能检测
        2. 未使用脚本检测
        3. hooks 配置匹配
        4. 空目录检测
        5. 孤立文件检测
        """
        pass
    
    def _find_unused_scripts(self) -> List[str]:
        """查找未被引用的脚本"""
        pass
    
    def _check_hooks_config_match(self) -> None:
        """检查 hooks 配置与文件匹配"""
        pass
    
    def _find_empty_directories(self) -> List[str]:
        """查找空目录"""
        pass
```

### 9. Report Generator（报告生成器）

生成结构化的审查报告。

```python
class ReportGenerator:
    """审查报告生成器"""
    
    def __init__(self, results: List[AuditResult]):
        self.results = results
    
    def generate_markdown_report(self) -> str:
        """
        生成 Markdown 格式的审查报告
        
        报告结构：
        1. 审查摘要
        2. 各维度审查结果
        3. 问题汇总（按严重程度分组）
        4. 修复建议列表
        """
        pass
    
    def _generate_summary(self) -> str:
        """生成审查摘要"""
        pass
    
    def _generate_section(self, result: AuditResult) -> str:
        """生成单个审查维度的报告章节"""
        pass
    
    def _generate_suggestions(self) -> str:
        """生成修复建议列表"""
        pass
    
    def save_report(self, output_path: str) -> None:
        """保存报告到文件"""
        pass
```

## Data Models

### 项目结构模型

```python
@dataclass
class CommandFile:
    """命令文件模型"""
    name: str                    # 文件名（如 req-parse.md）
    path: str                    # 完整路径
    description: str             # description 字段内容
    trigger_conditions: List[str]  # 触发条件
    execution_steps: List[str]   # 执行步骤
    script_references: List[str] # 引用的脚本路径

@dataclass
class SkillFile:
    """技能文件模型"""
    name: str                    # 技能名称（如 req-parser）
    path: str                    # SKILL.md 路径
    description: str             # description 字段内容
    trigger_conditions: List[str]  # 触发条件
    execution_steps: List[str]   # 执行步骤
    script_references: List[str] # 引用的脚本路径
    allowed_tools: List[str]     # allowed-tools 字段

@dataclass
class ScriptFile:
    """脚本文件模型"""
    name: str                    # 文件名
    path: str                    # 完整路径
    imports: List[str]           # import 的模块
    has_syntax_error: bool       # 是否有语法错误
    syntax_error_msg: Optional[str]  # 语法错误信息

@dataclass
class TestCase:
    """测试用例模型（用于示例验证）"""
    title: str                   # 用例标题
    priority: str                # 优先级 P1-P5
    is_reverse: bool             # 是否反向用例
    test_type: str               # 测试类型
    precondition: Optional[str]  # 前置条件
    steps: List[str]             # 测试步骤
    expected_results: List[str]  # 预期结果
    notes: Optional[str]         # 备注
```

### 审查结果模型

```python
@dataclass
class AuditSummary:
    """审查摘要"""
    total_checks: int            # 总检查项数
    passed_checks: int           # 通过数
    critical_issues: int         # 严重问题数
    warning_issues: int          # 警告数
    info_issues: int             # 信息数
    
    @property
    def pass_rate(self) -> float:
        """通过率"""
        return self.passed_checks / self.total_checks if self.total_checks > 0 else 0.0

@dataclass
class FullAuditResult:
    """完整审查结果"""
    timestamp: str               # 审查时间
    project_root: str            # 项目根目录
    summary: AuditSummary        # 审查摘要
    structure_result: AuditResult
    format_result: AuditResult
    script_result: AuditResult
    document_result: AuditResult
    example_result: AuditResult
    redundancy_result: AuditResult
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis, the following correctness properties have been identified:

### Property 1: Command-Skill Mapping Completeness

*For any* command file in `.claude/commands/`, there SHALL exist a corresponding skill directory in `.claude/skills/` with a valid `SKILL.md` file, and the trigger conditions defined in both files SHALL be semantically equivalent.

**Validates: Requirements 1.1, 1.4**

### Property 2: Script Path Reference Validity

*For any* script path reference using `$CLAUDE_PROJECT_DIR` pattern in any Skill or Command file, the referenced file SHALL exist at the specified path relative to the project root.

**Validates: Requirements 1.6**

### Property 3: Protocol Version Consistency

*For any* file that references the test case text protocol, the version number SHALL be consistently "v0.2" across all references in all files.

**Validates: Requirements 2.1, 4.6**

### Property 4: Enumeration Definition Consistency

*For any* definition of Test_Type_Enum or Priority in any file, the enumeration values SHALL be identical to the canonical definition (12 test types, 5 priority levels P1-P5).

**Validates: Requirements 2.2, 2.3, 2.5, 2.6**

### Property 5: Markdown Code Block Validity

*For any* Markdown code block in documentation files, the language identifier (if present) SHALL be a valid language name recognized by common Markdown renderers.

**Validates: Requirements 2.4**

### Property 6: Script Integrity

*For any* Python script in the project, the script SHALL:
1. Have valid Python syntax (parseable by `ast.parse`)
2. Have all imported third-party modules declared in `pyproject.toml`
3. Be referenced by at least one Skill or Command file if located in a skills directory

**Validates: Requirements 3.2, 3.3, 3.4, 3.5**

### Property 7: Document Cross-Reference Validity

*For any* cross-reference link in documentation files (Markdown links to other files), the target file SHALL exist at the referenced path.

**Validates: Requirements 4.2**

### Property 8: README Command List Accuracy

*For any* command listed in README.md, there SHALL exist a corresponding command file in `.claude/commands/`, and vice versa.

**Validates: Requirements 4.3**

### Property 9: Test Case Format Correctness

*For any* test case in example files or generated output, the case SHALL:
1. Contain all required fields (priority, test type, steps, expected results)
2. Use a test type from the valid Test_Type_Enum
3. Have step numbers starting from 1 and incrementing consecutively

**Validates: Requirements 5.2, 5.3, 5.6**

### Property 10: Redundancy Detection Completeness

*For any* script file in `.claude/skills/*/scripts/`, if the script is not referenced by any Skill or Command file, it SHALL be reported as potentially unused. Similarly, *for any* hook configured in `settings.json`, the corresponding hook file SHALL exist.

**Validates: Requirements 6.2, 6.3, 6.4, 6.5**

### Property 11: Audit Report Completeness

*For any* issue discovered during audit, the generated report SHALL include:
1. A severity classification (critical/warning/info)
2. The file path where the issue was found (if applicable)
3. A suggested fix or remediation action

**Validates: Requirements 7.2, 7.3, 7.4, 7.5**

## Error Handling

### File System Errors

| Error | Handling |
|-------|----------|
| File not found | Log as CRITICAL issue, continue with other checks |
| Permission denied | Log as WARNING, skip file and continue |
| Encoding error | Try UTF-8, then GBK, then skip with WARNING |
| Directory not accessible | Log as CRITICAL, skip directory |

### Parse Errors

| Error | Handling |
|-------|----------|
| Invalid YAML frontmatter | Log as WARNING, extract what's possible |
| Invalid JSON (settings.json) | Log as CRITICAL, cannot check hooks |
| Invalid Python syntax | Log as CRITICAL for that script |
| Invalid Markdown structure | Log as WARNING, continue parsing |

### Validation Errors

| Error | Handling |
|-------|----------|
| Missing required field | Log as CRITICAL |
| Invalid enum value | Log as WARNING with suggestion |
| Inconsistent definition | Log as WARNING with both values |
| Broken cross-reference | Log as WARNING |

## Testing Strategy

### Unit Tests

Unit tests should cover specific examples and edge cases:

1. **Parser Tests**
   - Parse valid command file with all fields
   - Parse skill file with minimal fields
   - Handle malformed YAML frontmatter
   - Handle missing files gracefully

2. **Validator Tests**
   - Validate correct test case format
   - Detect missing required fields
   - Detect invalid test type
   - Detect non-consecutive step numbers

3. **Report Generator Tests**
   - Generate report with no issues
   - Generate report with mixed severity issues
   - Format issues correctly in Markdown

### Property-Based Tests

Property tests should verify universal properties using a property-based testing library (e.g., Hypothesis for Python):

1. **Property 1 Test**: Command-Skill Mapping
   - Generate random command-skill pairs
   - Verify mapping detection works correctly
   - Tag: **Feature: twu-project-audit, Property 1: Command-Skill Mapping Completeness**

2. **Property 4 Test**: Enumeration Consistency
   - Generate files with various enum definitions
   - Verify inconsistency detection
   - Tag: **Feature: twu-project-audit, Property 4: Enumeration Definition Consistency**

3. **Property 6 Test**: Script Integrity
   - Generate Python scripts with various syntax states
   - Verify syntax checking works
   - Tag: **Feature: twu-project-audit, Property 6: Script Integrity**

4. **Property 9 Test**: Test Case Format
   - Generate test cases with various field combinations
   - Verify format validation
   - Tag: **Feature: twu-project-audit, Property 9: Test Case Format Correctness**

5. **Property 11 Test**: Report Completeness
   - Generate audit issues with various attributes
   - Verify report contains all required information
   - Tag: **Feature: twu-project-audit, Property 11: Audit Report Completeness**

### Test Configuration

- Minimum 100 iterations per property test
- Use pytest with hypothesis plugin
- Tag format: `@pytest.mark.property("Feature: twu-project-audit, Property N: description")`
