# 不使用 uv 的完整指南

如果你不想或无法安装 uv，可以使用标准的 Python 工具链（pip + venv）。

## 前置要求

- Python 3.11-3.13
- pip（Python 自带）

## 安装依赖

### 1. 创建虚拟环境

```bash
# 在 TWU 项目根目录下
python3 -m venv .venv

# 激活虚拟环境
# macOS/Linux:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate
```

### 2. 安装依赖包

```bash
pip install "docling>=2.0.0" \
            "PyPDF2>=3.0.0" \
            "python-docx>=1.1.0" \
            "openpyxl>=3.1.0" \
            "pyyaml>=6.0"
```

或者直接从 `pyproject.toml` 安装：

```bash
pip install -e .
```

## 使用 TWU

所有使用 `uv run` 的地方，替换为 `python`：

### 示例：需求解析

**使用 uv**：
```bash
uv run .claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir original-requirements \
  --output-dir cleaned-requirements/chunks
```

**使用 python**：
```bash
python .claude/skills/req-parser/scripts/parse_doc.py \
  --input-dir original-requirements \
  --output-dir cleaned-requirements/chunks
```

### 示例：初始化目录

**使用 uv**：
```bash
uv run scripts/init.py
```

**使用 python**：
```bash
python scripts/init.py
```

### 示例：用例校验

**使用 uv**：
```bash
uv run .claude/skills/testcase-generator/scripts/validate.py "test-case/"
```

**使用 python**：
```bash
python .claude/skills/testcase-generator/scripts/validate.py "test-case/"
```

## 注意事项

### 1. 激活虚拟环境

每次打开新的终端窗口，都需要重新激活虚拟环境：

```bash
# macOS/Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 2. Claude Code 中使用

在 Claude Code 中，commands 文件会自动调用脚本。如果不使用 uv：

**方式一**：修改 `.claude/commands/*.md` 文件中的 `uv run` → `python`

**方式二**：安装 uv（推荐）

### 3. 依赖更新

如果项目依赖有更新，重新运行：

```bash
pip install --upgrade docling PyPDF2 python-docx openpyxl pyyaml
```

## 为什么推荐 uv？

虽然 pip 可以工作，但 uv 有明显优势：

| 特性 | uv | pip + venv |
|------|-----|-----------|
| 速度 | 10-100x 更快 | 慢 |
| 虚拟环境 | 自动管理 | 手动创建和激活 |
| 依赖锁定 | uv.lock 自动 | 需要手动 requirements.txt |
| 跨平台 | 统一体验 | 不同命令 |
| Claude Code 集成 | 无缝 | 需要修改 commands |

**安装 uv 很简单**：

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# 或使用 pip
pip install uv
```

安装后，所有 TWU 命令都可以直接使用，无需手动管理虚拟环境。

---

**总结**：可以不用 uv，但强烈建议安装 uv 以获得最佳体验。
