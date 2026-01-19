#!/usr/bin/env python3
"""
TWU 项目初始化脚本（跨平台）
使用：uv run scripts/init.py
"""

from pathlib import Path
import sys


def create_directories():
    """创建所有必需的目录结构"""

    directories = [
        "original-requirements",
        "cleaned-requirements",
        "clarified-requirements",
        "test-case",
    ]

    print("🚀 初始化 TWU 项目目录结构...\n")

    created = []
    existed = []

    for dir_name in directories:
        dir_path = Path(dir_name)
        if dir_path.exists():
            existed.append(dir_name)
        else:
            dir_path.mkdir(parents=True, exist_ok=True)
            created.append(dir_name)

    # 输出结果
    if created:
        print("✅ 创建的目录：")
        for d in created:
            print(f"   - {d}/")

    if existed:
        print("\n📁 已存在的目录：")
        for d in existed:
            print(f"   - {d}/")

    print("\n✅ 目录结构初始化完成！")
    print("\n目录说明：")
    print("  original-requirements/    # 原始需求文档（用户上传）")
    print("  cleaned-requirements/     # 清洗后的需求")
    print("  clarified-requirements/   # 完备需求")
    print("  test-case/                # 测试用例")
    print("\n下一步：")
    print("  1. 将需求文档放入 original-requirements/ 目录")
    print("  2. 创建 CLAUDE.md 文件，填写业务背景（可选）")
    print("  3. 执行 /twu:req-parse 开始需求解析")


def main():
    try:
        create_directories()
        return 0
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
