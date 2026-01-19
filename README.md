# TWU - 测试工作流工具

基于 Claude Code 的纯 CLI 测试用例生成工具链。

**核心原则**：CLI 优先、文件驱动、分批生成、Git 纠偏、所有产物用 Markdown

📖 **[文档中心](docs/README.md)** | 📋 **[产物格式规范](docs/specs/artifact-formats.md)**

## 快速开始

### 1. 安装依赖

```bash
# 安装所有依赖（跨平台）
uv sync
```

### 2. 初始化项目

```bash
# 创建目录结构（跨平台）
uv run scripts/init.py
```

### 3. 开始使用

1. 将需求文档放入 `original-requirements/` 目录
2. 创建 `CLAUDE.md` 填写业务背景（可选，参考 `templates/CLAUDE.md`）
3. 执行命令开始工作流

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

```
your-project/
├── original-requirements/    # 原始需求文档
├── cleaned-requirements/     # 清洗后的需求
├── clarified-requirements/   # 完备需求
├── test-case/                # 测试用例
│   ├── plan.md              # 测试规划
│   ├── {模块}/              # 按模块组织
│   │   └── {测试点}.md     # 测试用例
│   └── all_cases.md         # 合并后的所有用例
└── CLAUDE.md                 # 业务背景（可选）
```

## 依赖说明

核心依赖（已在 pyproject.toml 中声明）：
- **docling**: 文档解析（优先）
- **PyPDF2**: PDF 降级方案
- **python-docx**: DOCX 降级方案
- **openpyxl**: Excel 导出

## 常见问题

**Q: Windows 上如何使用？**
A: 安装 uv 后，所有命令都可以直接在 PowerShell/CMD 中运行。

**Q: 如何更新依赖？**
A: 执行 `uv sync` 即可。

**Q: DOCX 解析失败怎么办？**
A: 系统会自动降级到 python-docx，确保已执行 `uv sync` 安装依赖。

## 更多文档

- `knowledge/` - 完整的规范和工作流文档
- `templates/` - 配置模板
