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

| 阶段 | 命令 | 输入 | 输出 | 人工动作 |
|------|------|------|------|----------|
| **1. 需求解析** | `/twu:req-parse` | `original-requirements/` | `cleaned-requirements/index.md` | 审阅修正 |
| **2. 需求测试** | `/twu:req-test` | `cleaned-requirements/index.md` | `clarified-requirements/issues.md` | 填写答案 |
| **3. 需求合并** | `/twu:req-merge` | `issues.md` (已回答) | `clarified-requirements/index.md` | 最终确认 |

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
2. **Git 版本控制**：所有产物纳入 Git，可回溯 【claude code hook 实现每次对话结束提交一次，提示词引导agent 查看工作区待提交的内容，就是用例处理的内容】
3. **人机协作**：AI 根据人工反馈迭代优化
4. **问题可追溯**：`issues.md` 作为证据链保留
5. **业务背景贯穿**：`CLAUDE.md` 在所有阶段自动加载

---

## 下一步

- **阶段 1 详细流程**：`02-requirement-parse.md`
- **阶段 2 详细流程**：`03-requirement-test.md`
- **阶段 3 详细流程**：`04-requirement-merge.md`
- **问题类型规范**：`05-issue-types-reference.md`
