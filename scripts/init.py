#!/usr/bin/env python3
"""
TWU 需求项目初始化脚本

使用方式:
  # 在当前目录初始化
  uv run scripts/init.py

  # 创建新需求项目
  uv run scripts/init.py --name "需求1-用户登录"

  # 在指定路径创建
  uv run scripts/init.py --name "需求1-用户登录" --path /path/to/workspace
"""

import argparse
import shutil
import sys
from pathlib import Path


def get_project_root() -> Path:
    """获取TWU项目根目录"""
    # 从脚本位置向上查找包含.claude的目录
    script_dir = Path(__file__).resolve().parent
    current = script_dir.parent

    # 检查是否在TWU项目中
    if (current / ".claude").exists():
        return current

    # 如果当前不在TWU项目中,返回脚本所在目录的父目录
    return current


def create_directory_structure(target_dir: Path) -> list[str]:
    """创建目录结构"""
    directories = [
        "original-requirements",
        "cleaned-requirements",
        "clarified-requirements",
        "test-case",
    ]

    created = []
    existed = []

    for dir_name in directories:
        dir_path = target_dir / dir_name
        if dir_path.exists():
            existed.append(dir_name)
        else:
            dir_path.mkdir(parents=True, exist_ok=True)
            created.append(dir_name)

    return created, existed


def copy_claude_template(target_dir: Path, project_root: Path) -> bool:
    """复制CLAUDE.md模板"""
    template_path = project_root / "templates" / "CLAUDE.md"
    target_path = target_dir / "CLAUDE.md"

    if not template_path.exists():
        print(f"⚠️  警告: 模板文件不存在 {template_path}")
        return False

    if target_path.exists():
        print(f"📁 CLAUDE.md 已存在,跳过复制")
        return False

    shutil.copy2(template_path, target_path)
    return True


def create_gitignore(target_dir: Path) -> bool:
    """创建.gitignore文件"""
    gitignore_path = target_dir / ".gitignore"

    if gitignore_path.exists():
        print(f"📁 .gitignore 已存在,跳过创建")
        return False

    gitignore_content = """# TWU 工作产物（根据需要调整）

# Python
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/

# 临时文件
*.tmp
*.bak
*~
.DS_Store

# 可选: 解析片段（如果不需要追溯可以忽略）
# cleaned-requirements/chunks/

# IDE
.idea/
.vscode/
*.swp
*.swo

# 日志
*.log
"""

    gitignore_path.write_text(gitignore_content, encoding='utf-8')
    return True


def create_readme(target_dir: Path, project_name: str) -> bool:
    """创建README.md"""
    readme_path = target_dir / "README.md"

    if readme_path.exists():
        return False

    readme_content = f"""# {project_name}

## 需求处理流程

```bash
# 1. 将需求文档放入 original-requirements/ 目录
cp your-requirements.pdf original-requirements/

# 2. 在 Claude Code 中执行以下命令
/twu:req-parse       # 解析需求文档
/twu:req-test        # 生成问题清单
# (人工填写 cleaned-requirements/issues.md)
/twu:req-merge       # 生成完备需求
/twu:testcase-plan   # 生成测试规划
/twu:testcase-gen    # 生成测试用例
```

## 目录说明

```
{project_name}/
├── CLAUDE.md                      # 业务背景（请填写）
├── original-requirements/         # 原始需求文档（上传）
├── cleaned-requirements/          # 清洗后需求
│   ├── index.md                  # 清洗后的需求文档
│   └── issues.md                 # 问题清单（需人工填写）
├── clarified-requirements/        # 完备需求
│   └── index.md                  # 完备需求文档
└── test-case/                     # 测试用例
    ├── plan.md                   # 测试规划
    ├── {{模块}}/{{测试点}}.md      # 测试用例
    └── export.xlsx               # Excel交付文件
```

## 快速开始

1. **填写业务背景**: 编辑 `CLAUDE.md` 文件
2. **上传需求文档**: 将PDF/Word/图片放入 `original-requirements/`
3. **开始处理**: 在 Claude Code 中执行 `/twu:req-parse`
"""

    readme_path.write_text(readme_content, encoding='utf-8')
    return True


def print_summary(
    target_dir: Path,
    project_name: str,
    created_dirs: list,
    existed_dirs: list,
    copied_claude: bool,
    created_gitignore: bool,
    created_readme: bool,
):
    """打印初始化摘要"""
    print("\n" + "="*60)
    print(f"✅ TWU 需求项目初始化完成: {project_name}")
    print("="*60)

    print(f"\n📁 项目路径: {target_dir.absolute()}")

    if created_dirs:
        print(f"\n✅ 创建的目录:")
        for d in created_dirs:
            print(f"   - {d}/")

    if existed_dirs:
        print(f"\n📁 已存在的目录:")
        for d in existed_dirs:
            print(f"   - {d}/")

    print(f"\n📄 文件:")
    if copied_claude:
        print(f"   ✅ CLAUDE.md (从模板复制)")
    else:
        print(f"   📁 CLAUDE.md (已存在)")

    if created_gitignore:
        print(f"   ✅ .gitignore (新建)")

    if created_readme:
        print(f"   ✅ README.md (新建)")

    print("\n" + "="*60)
    print("下一步操作:")
    print("="*60)

    print(f"\n1. 【必需】填写业务背景:")
    print(f"   编辑 {target_dir}/CLAUDE.md")

    print(f"\n2. 【必需】上传需求文档:")
    print(f"   将PDF/Word/图片文件放入 {target_dir}/original-requirements/")

    print(f"\n3. 【必需】在 Claude Code 中执行:")
    if target_dir.absolute() != Path.cwd():
        print(f"   cd {target_dir}")
    print(f"   /twu:req-parse")

    print("\n4. 后续命令:")
    print("   /twu:req-test        # 生成问题清单")
    print("   (人工填写 cleaned-requirements/issues.md)")
    print("   /twu:req-merge       # 生成完备需求")
    print("   /twu:testcase-plan   # 生成测试规划")
    print("   /twu:testcase-gen    # 生成测试用例")

    print("\n" + "="*60 + "\n")


def init_project(project_name: str = None, target_path: Path = None) -> int:
    """初始化TWU需求项目"""

    # 获取TWU项目根目录
    project_root = get_project_root()

    # 确定目标目录
    if target_path:
        target_dir = target_path
    elif project_name:
        target_dir = Path.cwd() / project_name
    else:
        target_dir = Path.cwd()

    # 创建目标目录
    if not target_dir.exists():
        target_dir.mkdir(parents=True, exist_ok=True)

    # 获取项目名称
    if not project_name:
        project_name = target_dir.name

    print(f"\n🚀 初始化 TWU 需求项目: {project_name}\n")

    # 创建目录结构
    created_dirs, existed_dirs = create_directory_structure(target_dir)

    # 复制CLAUDE.md模板
    copied_claude = copy_claude_template(target_dir, project_root)

    # 创建.gitignore
    created_gitignore = create_gitignore(target_dir)

    # 创建README.md
    created_readme = create_readme(target_dir, project_name)

    # 打印摘要
    print_summary(
        target_dir,
        project_name,
        created_dirs,
        existed_dirs,
        copied_claude,
        created_gitignore,
        created_readme,
    )

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="TWU 需求项目初始化工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 在当前目录初始化
  uv run scripts/init.py

  # 创建新需求项目
  uv run scripts/init.py --name "需求1-用户登录"

  # 在指定路径创建
  uv run scripts/init.py --name "需求2-订单管理" --path ~/workspace
        """
    )

    parser.add_argument(
        "-n", "--name",
        help="需求项目名称（如不指定，在当前目录初始化）"
    )

    parser.add_argument(
        "-p", "--path",
        type=Path,
        help="目标路径（默认为当前目录）"
    )

    args = parser.parse_args()

    try:
        return init_project(args.name, args.path)
    except Exception as e:
        print(f"\n❌ 初始化失败: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
