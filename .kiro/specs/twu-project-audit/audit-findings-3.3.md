# 审查发现 3.3: 脚本引用一致性检查

## 审查范围

对比 SKILL.md 中引用的脚本路径与实际文件，验证引用一致性。

**检查文件：**
- `.claude/skills/req-parser/SKILL.md`
- `.claude/skills/testcase-generator/SKILL.md`
- `.claude/skills/req-tester/SKILL.md`
- `.claude/skills/req-merger/SKILL.md`
- `.claude/skills/testcase-planner/SKILL.md`

**相关需求：** 3.4, 3.5

---

## 审查结果摘要

| 技能 | 引用脚本数 | 实际脚本数 | 一致性 | 状态 |
|------|-----------|-----------|--------|------|
| req-parser | 1 | 1 | ✅ 完全一致 | PASS |
| testcase-generator | 4 | 6 | ⚠️ 有未引用脚本 | WARNING |
| req-tester | 0 | 0 (目录不存在) | ✅ 一致 | PASS |
| req-merger | 0 | 0 (目录为空) | ✅ 一致 | PASS |
| testcase-planner | 0 | 0 (目录不存在) | ✅ 一致 | PASS |

---

## 详细分析

### 1. req-parser/SKILL.md

**SKILL.md 中引用的脚本：**
```bash
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/req-parser/scripts/parse_doc.py
```

**实际存在的脚本：**
- `.claude/skills/req-parser/scripts/parse_doc.py` ✅

**结论：** ✅ **完全一致** - 引用的脚本与实际文件匹配

---

### 2. testcase-generator/SKILL.md

**SKILL.md 中引用的脚本：**
```bash
# Phase 1 - 即时校验
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py

# Phase 2 - 治理阶段
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/validate.py
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/detect_duplicates.py
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/merge.py
uv run "$CLAUDE_PROJECT_DIR"/.claude/skills/testcase-generator/scripts/to_excel.py
```

**实际存在的脚本：**
| 脚本文件 | 是否被引用 |
|---------|-----------|
| `validate.py` | ✅ 是 |
| `detect_duplicates.py` | ✅ 是 |
| `merge.py` | ✅ 是 |
| `to_excel.py` | ✅ 是 |
| `parse_text_protocol.py` | ❌ 否 |
| `to_xmind.py` | ❌ 否 |

**结论：** ⚠️ **部分一致**
- 所有引用的脚本都存在 ✅
- 存在 2 个未被 SKILL.md 引用的脚本：
  - `parse_text_protocol.py` - 可能是内部工具函数
  - `to_xmind.py` - 可能是可选的导出功能

---

### 3. req-tester/SKILL.md

**SKILL.md 中引用的脚本：** 无

**实际脚本目录：** `.claude/skills/req-tester/scripts/` 目录不存在

**结论：** ✅ **一致** - SKILL.md 未引用任何脚本，脚本目录也不存在

---

### 4. req-merger/SKILL.md

**SKILL.md 中引用的脚本：** 无

**实际脚本目录：** `.claude/skills/req-merger/scripts/` 目录存在但为空

**结论：** ✅ **一致** - SKILL.md 未引用任何脚本，脚本目录为空

---

### 5. testcase-planner/SKILL.md

**SKILL.md 中引用的脚本：** 无

**实际脚本目录：** `.claude/skills/testcase-planner/scripts/` 目录不存在

**结论：** ✅ **一致** - SKILL.md 未引用任何脚本，脚本目录也不存在

---

## 发现的问题

### 问题 1 [冗余资源 · info]

**位置：** `.claude/skills/testcase-generator/scripts/`

**问题描述：**
存在 2 个脚本文件未在 SKILL.md 中被引用：
1. `parse_text_protocol.py`
2. `to_xmind.py`

**影响：**
- 这些脚本可能是内部工具函数或可选功能
- 用户可能不知道这些功能的存在
- 如果是废弃脚本，会增加维护负担

**建议：**
1. 如果 `to_xmind.py` 是有效功能，建议在 SKILL.md 的"脚本接口"章节添加说明
2. 如果 `parse_text_protocol.py` 是内部工具，可以保持现状
3. 如果是废弃脚本，建议删除以保持项目整洁

---

## 总结

### 通过项 (4/5)
- ✅ req-parser: 脚本引用与实际文件完全一致
- ✅ req-tester: 无脚本引用，无脚本目录
- ✅ req-merger: 无脚本引用，脚本目录为空
- ✅ testcase-planner: 无脚本引用，无脚本目录

### 警告项 (1/5)
- ⚠️ testcase-generator: 存在未引用的脚本文件

### 严重问题
无

---

## 修复建议

| 优先级 | 建议 | 文件 |
|--------|------|------|
| info | 在 SKILL.md 中添加 `to_xmind.py` 的使用说明 | `testcase-generator/SKILL.md` |
| info | 确认 `parse_text_protocol.py` 的用途并决定是否需要文档化 | `testcase-generator/SKILL.md` |

---

**审查时间：** 2025-01-13
**审查状态：** ✅ 完成
**总体评估：** 脚本引用一致性良好，所有引用的脚本都存在，仅有少量未文档化的脚本
