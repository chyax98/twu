---
name: req-merger
description: 需求分析器 - 多维度审视需求，识别问题并生成完备需求
allowed-tools: Read, Write, Bash
---

# 需求分析器（req-merger）

对 `cleaned-requirements/` 进行深度分析，识别缺失、歧义、矛盾等问题，生成问题清单供用户澄清，最终输出完备需求到 `clarified-requirements/`。

## 触发条件

- 用户执行 `/twu:req-merge` 命令
- `cleaned-requirements/index.md` 存在

## 分析维度

| 维度 | 检查要点 | 问题类型 |
|------|----------|----------|
| **完整性** | 边界条件、异常流程、数据范围 | 边界缺失 |
| **明确性** | 模糊词汇（快、多、好） | 歧义描述 |
| **一致性** | 前后矛盾、多处定义不同 | 逻辑矛盾 |
| **可测试性** | 能否量化验证 | 不可测试 |
| **可行性** | 技术实现可能性 | 技术风险 |

## 执行流程（两阶段）

### Phase 1: 问题识别

#### Step 1.1: 读取上下文

```bash
# 读取需求文档
cat cleaned-requirements/index.md

# 读取业务背景
cat CLAUDE.md
```

#### Step 1.2: 逐段分析

对需求文档的每个段落/功能点进行审视：

**思考链（CoT）**：
```
1. 阅读段落内容
2. 问自己：这个需求能直接写测试用例吗？
   - 能 → 跳过
   - 不能 → 识别原因
3. 原因分类：
   - 缺数值/范围？→ 边界缺失
   - 有模糊词汇？→ 歧义描述
   - 与其他地方矛盾？→ 逻辑矛盾
   - 无法验证？→ 不可测试
4. 生成问题和建议
```

#### Step 1.3: 生成问题清单

输出 `cleaned-requirements/issues.json`：

```json
[
  {
    "id": 1,
    "type": "边界缺失",
    "severity": "high",
    "quote": "用户可以上传图片",
    "question": "图片大小和格式有什么限制？",
    "hint": "建议明确：支持格式、大小上限、分辨率限制",
    "answer": ""
  }
]
```

**字段说明**：
- `id`: 问题编号，自增
- `type`: 问题类型（见分析维度）
- `severity`: 严重程度
  - `high`: 阻塞测试用例编写，必须回答
  - `medium`: 影响测试覆盖率
  - `low`: 建议优化
- `quote`: 原文引用（便于定位）
- `question`: 具体问题
- `hint`: 建议答案方向
- `answer`: 用户填写（初始为空）

#### Step 1.4: 校验格式

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/skills/req-merger/scripts/validate_issues.py cleaned-requirements/issues.json
```

- **验证通过**：继续
- **验证失败**：修正 JSON 格式后重试（注意检查中文引号转义）

#### Step 1.5: 生成可视化编辑器

```bash
uv run ${CLAUDE_PLUGIN_ROOT}/scripts/generate_editor.py \
    --type issues \
    --input cleaned-requirements/issues.json \
    --output cleaned-requirements/issues-editor.html
```

#### Step 1.6: 打开浏览器

```bash
# macOS
open cleaned-requirements/issues-editor.html

# Linux
xdg-open cleaned-requirements/issues-editor.html

# Windows
start cleaned-requirements/issues-editor.html
```

### 停止点 1

⏸️ **问题识别完成，等待用户澄清**

**产物**：
- `cleaned-requirements/issues.json`
- `cleaned-requirements/issues-editor.html` （可视化编辑器）

**下一步**：

🌐 **已在浏览器中打开问题清单编辑器**

请在浏览器中:
1. 查看所有识别出的问题（按严重程度分列）
2. 点击卡片展开填写答案
3. **必须回答所有 High 优先级问题**（Medium 和 Low 可选）
4. 完成后点击「导出 JSON」按钮
5. 将导出的文件保存到原位置覆盖 `cleaned-requirements/issues.json`

完成后，在终端输入「继续」

---

### Phase 2: 需求完善

当用户输入「继续」后触发。

#### Step 2.1: 检查答案

```python
# 伪代码
issues = load("issues.json")
unanswered_high = [i for i in issues if i.severity == "high" and not i.answer]
if unanswered_high:
    print(f"还有 {len(unanswered_high)} 个高优先级问题未回答，请先完成")
    return
```

#### Step 2.2: 整合答案

1. 复制 `cleaned-requirements/` → `clarified-requirements/`
2. 读取 `issues.json` 中的答案
3. 将答案整合到需求文档中

**整合策略**：

| 答案类型 | 整合方式 |
|----------|----------|
| 具体数值 | 直接更新原文（如"图片上传"→"图片上传（限5MB以内）"） |
| 新增规则 | 添加到"补充说明"章节 |
| 确认已有 | 不修改，仅记录 |

#### Step 2.3: 生成完备需求

输出 `clarified-requirements/index.md`：

```markdown
# 完备需求文档

（原始需求内容，已整合澄清答案）

---

## 补充说明（基于问题澄清）

### 1. 图片上传限制
- 支持格式：jpg, png, gif
- 大小上限：5MB
- 分辨率：不超过 4096x4096

### 2. 性能指标
- 接口响应：<200ms
- 页面加载：<2s
```

### 停止点 2

✅ **需求分析完成**

**产物**：
- `clarified-requirements/index.md`
- `clarified-requirements/assets/`（资源文件）

**下一步**：
- 在 UI 中确认完备需求
- 执行 `/twu:testcase-plan` 生成测试规划

## 问题类型详解

### 边界缺失

缺少数值限制、范围约束。

**关键词**：可以、支持、允许

**示例**：
- 原文：「用户名可以包含字母和数字」
- 问题：长度限制？是否必须包含？大小写敏感？

### 歧义描述

使用模糊词汇，无法量化。

**关键词**：快速、大量、良好、方便

**示例**：
- 原文：「系统应快速响应」
- 问题：具体多少毫秒算快速？

### 逻辑矛盾

前后描述不一致。

**示例**：
- 第3页：「最多上传5张图片」
- 第7页：「支持批量上传10张图片」

### 流程缺失

缺少异常处理、边界情况说明。

**示例**：
- 原文：「用户点击支付完成订单」
- 问题：支付失败怎么处理？超时怎么办？

### 权限不明

角色权限未说明清楚。

**示例**：
- 原文：「管理员可以管理用户」
- 问题：具体哪些操作？普通用户能做什么？

## 异常处理

| 错误 | 处理方式 |
|------|----------|
| 需求文档不存在 | 提示先执行 `/twu:req-parse` |
| 高优先级问题未回答 | 阻止进入 Phase 2 |
| 答案格式错误 | 提示修正后重试 |
| issues.json 不存在 | 从 Phase 1 开始 |
