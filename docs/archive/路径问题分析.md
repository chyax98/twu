# TWU 路径问题和解决方案

## 问题

当前设计：从需求子目录执行命令

```bash
cd 需求1/
/twu:req-parse
```

命令中的路径：
```bash
uv run .claude/skills/req-parser/scripts/parse_doc.py
```

**问题**：`.claude/` 相对于 `需求1/` 目录，会找到 `需求1/.claude/` （不存在）❌

---

## 解决方案

### 方案 A：修改所有路径为 `../.claude/`

**优点**：简单直接
**缺点**：
- 从 TWU 根目录无法执行（路径变成 `../../.claude/`）
- 不支持嵌套结构

### 方案 B：使用环境变量 `$CLAUDE_PROJECT_ROOT`

根据 [Claude Code 文档](https://code.claude.com/docs/en/hooks)，Claude Code 提供环境变量：
- `CLAUDE_PROJECT_ROOT` - Claude Code 启动的项目根目录

**修改为**：
```bash
uv run $CLAUDE_PROJECT_ROOT/.claude/skills/req-parser/scripts/parse_doc.py
```

**优点**：
- 无论在哪个目录执行都正确
- 支持嵌套结构

### 方案 C：使用绝对路径脚本查找

在 Python 脚本中自动查找 `.claude/` 目录：

```python
from pathlib import Path

def find_project_root():
    """向上查找包含 .claude/ 的目录"""
    current = Path.cwd()
    while current != current.parent:
        if (current / ".claude").exists():
            return current
        current = current.parent
    raise FileNotFoundError("Cannot find .claude/ directory")

project_root = find_project_root()
```

**优点**：最灵活
**缺点**：需要修改所有 Python 脚本

---

## 推荐：方案 B（环境变量）

修改所有 commands 和 skills 中的路径：

`.claude/` → `$CLAUDE_PROJECT_ROOT/.claude/`

或者使用 Claude Code 提供的另一个变量（待确认）。

---

## 需要修改的文件

1. `.claude/commands/*.md` - 5 个文件
2. `.claude/skills/*/SKILL.md` - 5 个文件
3. `.claude/settings.json` - hooks 路径

总计：11 个文件需要更新路径

---

## 当前状态

❌ 不支持从子目录（需求目录）执行
✅ 仅支持从 TWU 根目录执行

---

## 测试用例

### 测试 1：从根目录执行
```bash
cd twu/
/twu:req-parse
```
✅ 应该工作（当前设计）

### 测试 2：从需求目录执行
```bash
cd twu/需求1/
/twu:req-parse
```
❌ 不工作（找不到 .claude/）

---

## 待确认

1. Claude Code 是否提供 `CLAUDE_PROJECT_ROOT` 环境变量？
2. 如果没有，是否提供其他路径定位机制？
3. 是否有更好的路径解析方案？
