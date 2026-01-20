# Implementation Plan: TWU Project Audit

## Overview

本实现计划定义了 TWU 项目审查的执行流程。审查以人工+AI 协作方式进行，按六个维度逐一检查项目的一致性和完整性，最终生成审查报告。每个审查任务产出检查清单和发现的问题列表。

## Tasks

- [x] 1. 结构一致性审查
  - [x] 1.1 检查命令与技能的一一对应关系
    - 列出 `.claude/commands/` 下的所有命令文件
    - 列出 `.claude/skills/` 下的所有技能目录
    - 验证 5 对映射关系是否完整：
      - `req-parse.md` ↔ `req-parser/SKILL.md`
      - `req-test.md` ↔ `req-tester/SKILL.md`
      - `req-merge.md` ↔ `req-merger/SKILL.md`
      - `testcase-plan.md` ↔ `testcase-planner/SKILL.md`
      - `testcase-gen.md` ↔ `testcase-generator/SKILL.md`
    - 记录缺失或多余的文件
    - _Requirements: 1.1, 1.2_
  
  - [x] 1.2 检查描述和触发条件一致性
    - 对比每对命令和技能的 `description` 字段
    - 对比触发条件描述
    - 记录不一致之处
    - _Requirements: 1.3, 1.4_
  
  - [x] 1.3 检查脚本路径引用正确性
    - 提取所有 `$CLAUDE_PROJECT_DIR` 路径引用
    - 验证每个引用的脚本文件是否存在
    - 记录无效引用
    - _Requirements: 1.6_

- [x] 2. 格式规范一致性审查
  - [x] 2.1 检查测试用例文本协议版本
    - 搜索所有引用 "文本协议" 或 "v0.2" 的文件
    - 验证版本号是否统一为 v0.2
    - 记录版本不一致的文件
    - _Requirements: 2.1_
  
  - [x] 2.2 检查测试类型枚举一致性
    - 从 `docs/specs/测试用例导入规范.md` 提取标准枚举
    - 从 `docs/specs/测试用例文本协议.md` 提取枚举
    - 从各 SKILL.md 文件提取枚举引用
    - 对比是否完全一致（12 种类型）
    - 记录差异
    - _Requirements: 2.2_
  
  - [x] 2.3 检查优先级和字段定义一致性
    - 验证 P1-P5 优先级定义在各文件中一致
    - 验证必填字段定义一致
    - 验证步骤格式规范一致
    - _Requirements: 2.3, 2.5, 2.6_

- [x] 3. 脚本可用性审查
  - [x] 3.1 检查必需脚本存在性
    - 验证以下脚本文件存在：
      - `.claude/skills/req-parser/scripts/parse_doc.py`
      - `.claude/skills/testcase-generator/scripts/validate.py`
      - `.claude/skills/testcase-generator/scripts/detect_duplicates.py`
      - `.claude/skills/testcase-generator/scripts/merge.py`
      - `.claude/skills/testcase-generator/scripts/to_excel.py`
      - `.claude/skills/testcase-generator/scripts/parse_text_protocol.py`
      - `.claude/hooks/session-end.py`
    - 记录缺失的脚本
    - _Requirements: 3.1_
  
  - [x] 3.2 检查脚本语法和依赖
    - 对每个 Python 脚本执行 `python -m py_compile` 验证语法
    - 检查 `pyproject.toml` 中是否声明了必要依赖
    - 记录语法错误和缺失依赖
    - _Requirements: 3.2, 3.3_
  
  - [x] 3.3 检查脚本引用一致性
    - 对比 SKILL.md 中引用的脚本路径与实际文件
    - 记录不匹配的引用
    - _Requirements: 3.4, 3.5_

- [x] 4. Checkpoint - 结构和脚本审查完成
  - 汇总前 3 个维度的审查结果
  - 确认是否有阻塞性问题需要先修复
  - 如有问题，询问用户

- [ ] 5. 文档内容审查
  - [ ] 5.1 检查规范文档完整性
    - 验证以下文档存在且非空：
      - `docs/specs/测试用例文本协议.md`
      - `docs/specs/测试用例导入规范.md`
      - `docs/specs/测试规划格式.md`
      - `docs/specs/产物格式规范.md`
      - `docs/specs/需求问题类型.md`
    - 记录缺失或空文档
    - _Requirements: 4.1_
  
  - [-] 5.2 检查文档交叉引用
    - 提取文档中的 Markdown 链接
    - 验证链接目标文件存在
    - 记录无效链接
    - _Requirements: 4.2_
  
  - [ ] 5.3 检查 README 与实际一致性
    - 对比 README 中列出的命令与实际命令文件
    - 对比 README 中描述的目录结构与实际结构
    - 记录不一致之处
    - _Requirements: 4.3, 4.4_
  
  - [ ] 5.4 检查 TypeScript Interface 一致性
    - 对比 `测试用例导入规范.md` 中的 Interface 定义
    - 与 `测试用例文本协议.md` 中的字段定义对比
    - 记录字段名或类型不一致
    - _Requirements: 4.7_

- [ ] 6. 示例文件审查
  - [ ] 6.1 检查示例文件格式
    - 使用 `validate.py` 脚本验证 `test-example/test-case/all_cases.md`
    - 记录格式错误
    - _Requirements: 5.1, 5.7_
  
  - [ ] 6.2 检查示例内容覆盖
    - 验证示例包含必填字段
    - 验证测试类型在枚举中
    - 验证优先级覆盖至少 3 个级别
    - 验证包含正向和反向用例
    - 验证步骤编号格式正确
    - _Requirements: 5.2, 5.3, 5.4, 5.5, 5.6_

- [ ] 7. 冗余检查
  - [ ] 7.1 检查未使用资源
    - 识别 scripts 目录下未被引用的脚本
    - 识别空目录（如 `req-merger/scripts/`）
    - 识别 docs 目录下未被引用的文档
    - _Requirements: 6.2, 6.4, 6.5_
  
  - [ ] 7.2 检查 hooks 配置匹配
    - 对比 `.claude/settings.json` 中的 hooks 配置
    - 与 `.claude/hooks/` 目录下的文件匹配
    - 记录不匹配项
    - _Requirements: 6.3_

- [ ] 8. 生成审查报告
  - [ ] 8.1 汇总所有审查结果
    - 统计通过/警告/错误数量
    - 按严重程度分类问题
    - _Requirements: 7.1, 7.2, 7.3_
  
  - [ ] 8.2 生成 Markdown 报告
    - 创建 `audit-report.md` 文件
    - 包含审查摘要
    - 包含各维度详细结果
    - 包含修复建议列表
    - _Requirements: 7.4, 7.5, 7.6_

- [ ] 9. Final Checkpoint - 审查完成
  - 确认报告已生成
  - 与用户确认是否需要立即修复发现的问题

## Notes

- 审查以人工+AI 协作方式进行
- 每个任务产出检查结果，记录在审查报告中
- Checkpoints 用于阶段性确认和问题处理
- 审查报告使用 Markdown 格式，便于阅读和版本控制
