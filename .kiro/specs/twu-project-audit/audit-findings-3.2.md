# 审查发现 3.2: 脚本语法和依赖检查

**审查日期**: 2025-01-13  
**审查范围**: Python 脚本语法验证和依赖声明检查  
**关联需求**: Requirements 3.2, 3.3

---

## 审查摘要

| 指标 | 数量 |
|------|------|
| 检查脚本数 | 8 |
| 语法通过 | 8 |
| 语法错误 | 0 |
| 依赖问题 | 1 |

**总体状态**: ⚠️ 有警告

---

## 1. 语法检查结果

使用 `python -m py_compile` 对每个脚本进行语法验证：

| 脚本路径 | 语法状态 |
|----------|----------|
| `.claude/skills/req-parser/scripts/parse_doc.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/validate.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/detect_duplicates.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/merge.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/to_excel.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/parse_text_protocol.py` | ✅ 通过 |
| `.claude/hooks/session-end.py` | ✅ 通过 |
| `.claude/skills/testcase-generator/scripts/to_xmind.py` | ✅ 通过 |

**结论**: 所有 8 个脚本语法正确，无语法错误。

---

## 2. 依赖声明检查

### 2.1 pyproject.toml 已声明依赖

```toml
dependencies = [
    # 文档解析
    "docling>=2.0.0",
    "PyPDF2>=3.0.0",
    "python-docx>=1.1.0",

    # Excel 导出
    "openpyxl>=3.1.0",

    # 其他工具
    "pyyaml>=6.0",
]
```

### 2.2 各脚本导入分析

| 脚本 | 第三方依赖 | 声明状态 |
|------|-----------|----------|
| `parse_doc.py` | `docling`, `PyPDF2`, `python-docx` | ✅ 已声明 |
| `validate.py` | 无（仅标准库和本地模块） | ✅ 无需声明 |
| `detect_duplicates.py` | 无（仅标准库） | ✅ 无需声明 |
| `merge.py` | 无（仅标准库和本地模块） | ✅ 无需声明 |
| `to_excel.py` | `openpyxl` | ✅ 已声明 |
| `parse_text_protocol.py` | 无（仅标准库） | ✅ 无需声明 |
| `session-end.py` | 无（仅标准库） | ✅ 无需声明 |
| `to_xmind.py` | `xmind` | ⚠️ **未声明** |

### 2.3 详细导入清单

#### parse_doc.py
```python
# 标准库
import argparse, sys
from pathlib import Path

# 第三方（可选导入，有降级处理）
from docling.document_converter import DocumentConverter  # docling
import PyPDF2                                              # PyPDF2
from docx import Document                                  # python-docx
```

#### validate.py
```python
# 标准库
import sys, argparse
from pathlib import Path
from typing import List, Tuple

# 本地模块
from parse_text_protocol import TextProtocolParser, ParseError, TestCase
```

#### detect_duplicates.py
```python
# 标准库
import re, sys, argparse
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
```

#### merge.py
```python
# 标准库
import sys
from pathlib import Path
from typing import List, Dict

# 本地模块
from parse_text_protocol import parse_test_cases, TestCase
```

#### to_excel.py
```python
# 标准库
import sys, argparse
from pathlib import Path
from typing import List, Dict, Optional

# 第三方
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

# 本地模块
from parse_text_protocol import parse_test_cases, TestCase
```

#### parse_text_protocol.py
```python
# 标准库
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
```

#### session-end.py
```python
# 标准库
import subprocess, sys
from datetime import datetime
```

#### to_xmind.py
```python
# 标准库
import re, sys, argparse
from pathlib import Path
from typing import List, Dict
from collections import defaultdict

# 第三方（未声明！）
import xmind  # ⚠️ 未在 pyproject.toml 中声明
```

---

## 3. 发现的问题

### 问题 3.2.1: xmind 依赖未声明

| 属性 | 值 |
|------|-----|
| **严重程度** | ⚠️ WARNING |
| **类别** | 依赖声明 |
| **文件** | `.claude/skills/testcase-generator/scripts/to_xmind.py` |
| **描述** | 脚本导入了 `xmind` 库，但该依赖未在 `pyproject.toml` 中声明 |
| **影响** | 用户执行 `uv sync` 后无法直接使用 `to_xmind.py` 脚本，需要手动安装 `xmind` |

**脚本中的提示**:
```python
try:
    import xmind
except ImportError:
    print("错误：需要安装 xmind 库")
    print("执行：pip install xmind")
    sys.exit(1)
```

**修复建议**:
在 `pyproject.toml` 的 `dependencies` 或 `optional-dependencies` 中添加 `xmind` 依赖：

```toml
# 方案 A: 添加到主依赖
dependencies = [
    # ... 现有依赖 ...
    "xmind>=1.0.0",
]

# 方案 B: 添加到可选依赖（推荐，因为 XMind 导出是可选功能）
[project.optional-dependencies]
xmind = [
    "xmind>=1.0.0",
]
```

---

## 4. 审查结论

### 4.1 语法检查
✅ **全部通过** - 所有 8 个 Python 脚本语法正确

### 4.2 依赖声明
⚠️ **有警告** - 发现 1 个未声明的依赖

### 4.3 建议优先级

| 问题 | 优先级 | 建议 |
|------|--------|------|
| xmind 依赖未声明 | 中 | 添加到 optional-dependencies |

---

## 5. 附录：脚本功能说明

| 脚本 | 功能 | 核心依赖 |
|------|------|----------|
| `parse_doc.py` | 文档解析（PDF/DOCX→MD） | docling, PyPDF2, python-docx |
| `validate.py` | 测试用例格式验证 | parse_text_protocol (本地) |
| `detect_duplicates.py` | 重复用例检测 | 无 |
| `merge.py` | 合并测试用例文件 | parse_text_protocol (本地) |
| `to_excel.py` | 导出为 Excel | openpyxl |
| `parse_text_protocol.py` | 文本协议解析器 | 无 |
| `session-end.py` | Git 自动提交 Hook | 无 |
| `to_xmind.py` | 导出为 XMind 思维导图 | xmind ⚠️ |
