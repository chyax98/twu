#!/usr/bin/env python3
"""
Claude Code SessionEnd Hook - 自动提交工作区更改（跨平台）
使用：uv run .claude/hooks/session-end.py
"""

import subprocess
import sys
from datetime import datetime


def run_git_command(args, capture_output=True):
    """运行 git 命令"""
    try:
        result = subprocess.run(
            ["git"] + args,
            capture_output=capture_output,
            text=True,
            check=False
        )
        return result
    except FileNotFoundError:
        print("❌ 错误: 未找到 git 命令", file=sys.stderr)
        sys.exit(1)


def has_changes():
    """检查是否有更改"""
    # 检查已跟踪文件的更改
    result = run_git_command(["diff", "--quiet"])
    if result.returncode != 0:
        return True

    # 检查暂存区的更改
    result = run_git_command(["diff", "--cached", "--quiet"])
    if result.returncode != 0:
        return True

    # 检查未跟踪的文件
    result = run_git_command(["ls-files", "--others", "--exclude-standard"])
    if result.stdout.strip():
        return True

    return False


def main():
    """主函数"""
    if not has_changes():
        print("✨ 工作区无更改，跳过提交")
        return 0

    print("📝 检测到工作区有更改，准备自动提交...\n")

    # 显示待提交的内容
    print("待提交的文件：")
    run_git_command(["status", "--short"], capture_output=False)
    print()

    # 添加所有更改
    run_git_command(["add", "-A"], capture_output=False)

    # 生成提交信息
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    commit_msg = f"""chore: auto-commit at {timestamp}

Auto-committed by Claude Code SessionEnd hook.
"""

    # 提交
    result = run_git_command(["commit", "-m", commit_msg], capture_output=False)

    if result.returncode == 0:
        print("\n✅ 自动提交完成")
        return 0
    else:
        print("\n⚠️ 提交失败", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
