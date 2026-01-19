# TWU 项目结构设计方案

## 推荐结构：一个 TWU 工程管理多个需求

```
twu/                              # TWU 工程（一次 clone）
├── .claude/                       # 共享配置
│   ├── commands/                  # 5 个斜杠命令（共享）
│   ├── skills/                    # 5 个技能定义（共享）
│   ├── hooks/                     # Hooks（共享）
│   └── settings.json              # 配置（共享）
├── scripts/                       # 工具脚本（共享）
├── templates/                     # 模板（共享）
├── pyproject.toml                 # 依赖配置（共享）
├── uv.lock                        # 依赖锁定（共享）
│
├── 需求1-用户登录/                 # 需求 1 工作目录
│   ├── CLAUDE.md                  # 需求 1 的业务背景
│   ├── original-requirements/     # 需求 1 的原始文档
│   ├── cleaned-requirements/      # 需求 1 的清洗结果
│   ├── clarified-requirements/    # 需求 1 的完备需求
│   └── test-case/                 # 需求 1 的测试用例
│
├── 需求2-订单管理/                 # 需求 2 工作目录
│   ├── CLAUDE.md                  # 需求 2 的业务背景
│   ├── original-requirements/
│   ├── cleaned-requirements/
│   ├── clarified-requirements/
│   └── test-case/
│
└── 需求3-支付流程/                 # 需求 3 工作目录
    ├── CLAUDE.md
    ├── original-requirements/
    ├── cleaned-requirements/
    ├── clarified-requirements/
    └── test-case/
```

---

## 优势

### ✅ 共享配置和工具
- `.claude/` 配置对所有需求生效
- `scripts/` 工具脚本共享
- 依赖只需安装一次（`uv sync`）

### ✅ 独立的需求工作区
- 每个需求有独立的 `CLAUDE.md`（业务背景不同）
- 每个需求有独立的文档和用例
- Git 可以清晰追踪每个需求的变更

### ✅ 灵活切换
- 在 Claude Code 中，`cd 需求1-用户登录/` 即可切换
- 所有命令自动在当前需求目录下工作

---

## 使用方式

### 1. 初始化 TWU 工程

```bash
# 克隆 TWU
git clone git@github.com:chyax98/twu.git my-project
cd my-project

# 安装依赖（一次性）
uv sync
```

### 2. 创建需求工作目录

**方式一：手动创建**
```bash
mkdir -p "需求1-用户登录"/{original-requirements,cleaned-requirements,clarified-requirements,test-case}
cp templates/CLAUDE.md "需求1-用户登录/CLAUDE.md"
```

**方式二：使用脚本**（待实现）
```bash
uv run scripts/create_requirement.py "需求1-用户登录"
```

### 3. 在需求目录中工作

```bash
# 进入需求目录
cd "需求1-用户登录"

# 1. 编辑 CLAUDE.md，填写业务背景
# 2. 上传原始需求到 original-requirements/
# 3. 在 Claude Code 中执行命令
```

### 4. Claude Code 中的命令

**重要**：所有命令在当前目录（需求目录）下执行

```bash
# 在 "需求1-用户登录/" 目录下
/twu:req-parse      # 解析 ./original-requirements/
/twu:req-test       # 分析 ./cleaned-requirements/
/twu:req-merge      # 生成 ./clarified-requirements/
/twu:testcase-plan  # 生成 ./test-case/plan.md
/twu:testcase-gen   # 生成 ./test-case/{模块}/{点}.md
```

---

## 路径解析规则

### 当前设计
所有 commands 和 skills 使用**相对路径**，从当前工作目录开始：

```markdown
# .claude/commands/req-parse.md
uv run .claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir "original-requirements" \      # 相对于当前目录
  --output-dir "cleaned-requirements/chunks"  # 相对于当前目录
```

### 工作原理
- Claude Code 从 `需求1-用户登录/` 目录启动
- `original-requirements` → `需求1-用户登录/original-requirements/` ✅
- `.claude/skills/` → `需求1-用户登录/../.claude/skills/` ✅

---

## Git 管理

### 建议的 .gitignore

```gitignore
# 虚拟环境
.venv/
__pycache__/
*.pyc

# 工作产物（可选，根据需要调整）
*/original-requirements/
*/cleaned-requirements/
*/clarified-requirements/
*/test-case/

# 保留 CLAUDE.md 和最终交付物
!*/CLAUDE.md
!*/test-case/export.xlsx
```

### Git 工作流

```bash
# 提交新需求的配置
git add "需求1-用户登录/CLAUDE.md"
git commit -m "feat: add requirement 需求1-用户登录"

# 提交最终测试用例
git add "需求1-用户登录/test-case/export.xlsx"
git commit -m "feat: complete test cases for 需求1-用户登录"
```

---

## 常见问题

**Q: 如何处理多个需求的并行开发？**
A: 每个需求独立目录，互不影响。可以在不同终端窗口同时处理多个需求。

**Q: CLAUDE.md 必须在每个需求目录吗？**
A: 建议是的。每个需求的业务背景、功能范围不同，独立的 CLAUDE.md 更清晰。

**Q: 可以给需求目录改名吗？**
A: 可以。目录名只是组织方式，不影响功能。

**Q: 如何删除已完成的需求？**
A: 直接删除需求目录即可：`rm -rf "需求1-用户登录"`

---

## 对比：其他方案

### ❌ 方案 A：每个需求 clone 一个 TWU

```
project/
├── 需求1/
│   └── twu/  (完整的 TWU clone)
└── 需求2/
    └── twu/  (完整的 TWU clone)
```

**缺点**：
- 占用空间大（每个需求 ~100MB）
- 依赖安装多次
- 配置修改需要同步多份
- Git 管理复杂

### ✅ 方案 B：一个 TWU 管理多个需求（推荐）

```
twu/
├── .claude/       (共享)
├── 需求1/         (独立工作区)
└── 需求2/         (独立工作区)
```

**优点**：
- 配置统一，一次安装
- 占用空间小
- Git 管理清晰
- 灵活切换需求

---

## 实施步骤

### 当前 TWU 需要的调整

1. ✅ hooks 移到 `.claude/hooks/`
2. ✅ settings.json 更新路径
3. ⚠️ 需要调整：支持在子目录中工作
   - 路径相对化处理
   - CLAUDE.md 查找逻辑
4. ⚠️ 需要添加：`scripts/create_requirement.py` 辅助脚本

---

**推荐使用方案 B** ✅
