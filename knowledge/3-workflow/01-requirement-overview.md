# 需求阶段流程总览

## 流程图

```
原始需求 → [AI] 解析 → [人工] 修正 → [AI] 问题分析 → [人工] 回答 → [AI] 合并 → 完备需求
```

```mermaid
flowchart TD
    A[原始需求<br/>PDF/Word/图片] --> B["/twu:req-parse<br/>需求解析"]
    B --> C[cleaned-requirements/index.md]
    C --> D{人工审阅}
    D -->|修正| B
    D -->|通过| E["/twu:req-test<br/>需求测试"]
    E --> F[clarified-requirements/issues.md]
    F --> G{人工填写答案}
    G -->|有新问题| E
    G -->|完成| H["/twu:req-merge<br/>需求合并"]
    H --> I[clarified-requirements/index.md]
    I --> J{人工确认}
    J -->|修正| H
    J -->|完成| K[进入测试用例阶段]
```

---

## 三个阶段

| 阶段 | 命令 | Skill | 输入 | 输出 | 人工动作 |
|------|------|-------|------|------|----------|
| **1. 需求解析** | `/twu:req-parse` | `req-parser` | `original-requirements/` | `cleaned-requirements/index.md` | 审阅修正 |
| **2. 需求测试** | `/twu:req-test` | `req-tester` | `cleaned-requirements/index.md` | `clarified-requirements/issues.md` | 填写答案 |
| **3. 需求合并** | `/twu:req-merge` | `req-merger` | `issues.md` (已回答) | `clarified-requirements/index.md` | 最终确认 |

---

## Skill 能力要求

### 1. req-parser（需求解析 Skill）

**核心能力**：
- 多格式文档解析（PDF、Word、图片、Markdown、TXT）
- 多模态内容理解（文字 OCR + 图片视觉理解）
- 文档结构识别（标题层级、列表、表格）
- 上下文关联（为图片生成场景化描述）

**输入**：
- `original-requirements/` 目录下的原始文档

**输出**：
- `cleaned-requirements/index.md`（统一格式的 Markdown）
- `cleaned-requirements/assets/`（提取的图片资源）

**质量要求**：
- 保留原始章节编号和层级结构
- 图片描述需结合上下文，不能仅罗列视觉元素
- 表格转换为 Markdown 表格格式
- 专业术语识别准确率 > 95%

---

### 2. req-tester（需求测试 Skill）

**核心能力**：
- 多维度需求分析（基于 21 类问题类型）
- 业务背景理解（结合 CLAUDE.md）
- 问题优先级判定（critical/warning/info/question）
- 结构化问题输出（Markdown 格式）

**输入**：
- `cleaned-requirements/index.md`
- `CLAUDE.md`（业务背景）

**输出**：
- `clarified-requirements/issues.md`（问题清单）

**分析维度**（详见 `05-issue-types-reference.md`）：
- **P0 必检**（5类）：需求完整性、需求一致性、异常容错、边界条件、需求可测性
- **P1 高风险**（5类）：并发冲突、数据一致性、安全合规、角色权限、状态流转
- **P2 体验**（4类）：界面元素、易用性、性能要求、兼容性
- **P3 优化**（4类）：需求建议、必要性、降级容错、可追溯性
- **P4 技术**（3类）：技术可行性、依赖关系、时序约束

**质量要求**：
- P0 问题检出率 > 90%
- 问题描述具体，可直接回答（不能太抽象）
- 每个问题需关联具体章节位置
- 优先级判定准确（阻塞上线的必须标为 critical）

---

### 3. req-merger（需求合并 Skill）

**核心能力**：
- 问题回答解析和分类
- 智能合并（新增/修正/冲突处理）
- 结构化输出（按功能模块组织）
- 完整性校验（确保问题回答全部整合）

**输入**：
- `cleaned-requirements/index.md`（原始需求）
- `clarified-requirements/issues.md`（已填写回答）
- `CLAUDE.md`（业务背景）

**输出**：
- `clarified-requirements/index.md`（完备需求）

**合并策略**：
- **新增信息**：补充到对应章节的"补充说明"或"异常处理"小节
- **修正信息**：更新原有描述，保留合理部分
- **冲突信息**：优先采用问题回答的内容，标注信息来源
- **缺失细节**：基于行业经验补充默认值和常规处理

**输出格式要求**：
- 每个功能点包含：功能描述、正常流程、异常处理、界面元素、数据定义
- 异常处理建议使用表格格式（场景 | 处理逻辑 | 提示文案）
- 标注信息来源（原始需求 / 问题回答 #X）
- 无歧义、可直接作为测试用例生成的输入

---

## Skill 开发规范

参见：`twu/knowledge/2-specs/skill-definition.md`

---

## 目录结构

```
my-requirement/
├── CLAUDE.md                      # 业务背景（人工填写，全流程可见）
├── original-requirements/         # 原始需求
│   └── *.pdf / *.docx / *.png
├── cleaned-requirements/          # 清洗后需求
│   ├── index.md                   # [AI生成，人工修正]
│   └── assets/                    # [图片存储]
└── clarified-requirements/        # 完备需求
    ├── issues.md                  # [AI生成问题，人工回答]
    └── index.md                   # [AI合并，人工确认]
```

---

## 关键原则

1. **每个阶段有停止点**：AI 生成后等待人工确认
2. **Git 版本控制**：所有产物纳入 Git，可回溯
3. **人机协作**：AI 根据人工反馈迭代优化
4. **问题可追溯**：`issues.md` 作为证据链保留
5. **业务背景贯穿**：`CLAUDE.md` 在所有阶段自动加载

---

## 下一步

- **阶段 1 详细流程**：`02-requirement-parse.md`
- **阶段 2 详细流程**：`03-requirement-test.md`
- **阶段 3 详细流程**：`04-requirement-merge.md`
- **问题类型规范**：`05-issue-types-reference.md`
