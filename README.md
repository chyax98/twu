# TWU - 测试工作流工具

基于 Claude Code 的纯 CLI 测试用例生成工具链。

**核心原则**：CLI 优先、文件驱动、分批生成、Git 纠偏、所有产物用 Markdown

📖 **[文档中心](docs/README.md)** | 📋 **[产物格式规范](docs/specs/artifact-formats.md)**

## 快速开始

### 前置要求

**必需**：
- Python 3.11-3.13
- uv（Python 包管理器）

**安装 uv**：
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 或使用 pip
pip install uv
```

> 💡 **没有 uv？** 见 [不使用 uv 的完整指南](docs/NO_UV_GUIDE.md)

---

### 推荐：一个 TWU 管理多个需求

```bash
# 1. 克隆 TWU
git clone git@github.com:chyax98/twu.git my-project
cd my-project

# 2. 安装依赖（一次性）
uv sync

# 3. 创建需求目录
mkdir -p "需求1-用户登录"/{original-requirements,cleaned-requirements,clarified-requirements,test-case}
cp templates/CLAUDE.md "需求1-用户登录/CLAUDE.md"

# 4. 在需求目录中工作
cd "需求1-用户登录"
# 上传文档到 original-requirements/
# 在 Claude Code 中执行命令
```

**详细说明**：查看 [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md) 了解多需求管理的完整方案

---

### 或：单需求使用（简单场景）

### 或：单需求使用（简单场景）

```bash
# 1. 克隆仓库
git clone git@github.com:chyax98/twu.git
cd twu

# 2. 安装依赖
uv sync

# 3. 直接使用（将需求文档放入 original-requirements/）
cp templates/CLAUDE.md ./CLAUDE.md
# 在 Claude Code 中执行命令
```

---

## 核心命令

```bash
/twu:req-parse      # 解析需求文档
/twu:req-test       # 生成需求问题清单
/twu:req-merge      # 合并需求澄清，生成完备需求
/twu:testcase-plan  # 生成测试规划
/twu:testcase-gen   # 生成测试用例
```

## 跨平台支持

✅ **所有脚本均支持 Windows/macOS/Linux**

- 使用 Python + uv 确保跨平台一致性
- 自动处理路径分隔符差异
- 统一的依赖管理

## 目录结构

### 推荐：多需求结构

```
my-project/                        # 你的项目
├── .claude/                       # TWU 配置（共享）
│   ├── commands/                  # 5 个斜杠命令
│   ├── skills/                    # 5 个技能定义
│   ├── hooks/                     # Hooks
│   └── settings.json
├── 需求1-用户登录/                 # 需求 1 工作目录
│   ├── CLAUDE.md                  # 业务背景
│   ├── original-requirements/     # 原始文档
│   ├── cleaned-requirements/      # 清洗结果
│   ├── clarified-requirements/    # 完备需求
│   └── test-case/                 # 测试用例
├── 需求2-订单管理/                 # 需求 2 工作目录
│   └── ...
└── pyproject.toml                 # 依赖配置（共享）
```

**详细说明**：[PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)

### 或：单需求结构

```
twu/
├── .claude/
├── original-requirements/         # 原始需求文档
├── cleaned-requirements/          # 清洗后的需求
├── clarified-requirements/        # 完备需求
├── test-case/                     # 测试用例
└── CLAUDE.md                      # 业务背景
```

## 依赖说明

核心依赖（已在 `pyproject.toml` 中声明）：
- **docling**: 文档解析（优先）
- **PyPDF2**: PDF 降级方案
- **python-docx**: DOCX 降级方案
- **openpyxl**: Excel 导出

## 架构说明

**TWU 采用 Claude Code Standalone 模式**：
- `.claude/commands/` - 5 个斜杠命令（/twu:req-parse 等）
- `.claude/skills/` - 5 个技能定义（自动调用）
- `.claude/hooks/` - 会话结束 Hook
- `.claude/settings.json` - 配置文件

**路径设计**：使用 `$CLAUDE_PROJECT_DIR` 环境变量，支持从任意子目录执行命令

**不是 Plugin**：TWU 是完整的工作流工具链，直接在项目中使用。

---

## 常见问题

**Q: 没有 uv 怎么办？**
A: 查看 [不使用 uv 的完整指南](docs/NO_UV_GUIDE.md)，可以使用 pip + venv 替代。

简单示例：
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install docling PyPDF2 python-docx openpyxl pyyaml
python .claude/skills/req-parser/scripts/parse_doc.py --input-dir ... --output-dir ...
```

强烈建议安装 uv（更快、更方便）：`pip install uv`

**Q: Windows 上如何使用？**
A: 安装 uv 后，所有命令都可以直接在 PowerShell/CMD 中运行。

**Q: 如何管理多个需求？**
A: 推荐使用一个 TWU 工程管理多个需求，每个需求一个子目录。查看 [PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md)

**Q: 可以从需求子目录执行命令吗？**
A: 可以！TWU 使用 `$CLAUDE_PROJECT_DIR` 环境变量，支持从任意子目录执行。

**Q: 如何更新 TWU？**
A: `git pull origin main` 获取最新版本。

**Q: DOCX 解析失败怎么办？**
A: 系统会自动降级到 python-docx，确保已执行 `uv sync` 安装依赖。

## 更多文档

- 📖 [文档中心](docs/README.md) - 完整的规范和工作流文档
- 📋 [产物格式规范](docs/specs/artifact-formats.md) - 核心规范
- 🏗️ [项目结构设计](docs/PROJECT_STRUCTURE.md) - 多需求管理方案
- 📝 [CLAUDE.md 模板](templates/CLAUDE.md) - 业务背景模板
- 🔧 [不使用 uv 的指南](docs/NO_UV_GUIDE.md) - pip + venv 替代方案
- 🐛 [报告问题](https://github.com/chyax98/twu/issues) - GitHub Issues

---

**仓库地址**：`git@github.com:chyax98/twu.git`
