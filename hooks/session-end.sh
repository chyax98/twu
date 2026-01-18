#!/bin/bash
# Claude Code SessionEnd Hook - 自动提交工作区更改
# 每次对话结束时自动提交测试用例处理的内容

set -e

# 检查是否有更改
if ! git diff --quiet || ! git diff --cached --quiet || [ -n "$(git ls-files --others --exclude-standard)" ]; then
    echo "📝 检测到工作区有更改，准备自动提交..."

    # 显示待提交的内容
    echo ""
    echo "待提交的文件："
    git status --short
    echo ""

    # 添加所有更改
    git add -A

    # 生成提交信息
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    COMMIT_MSG="chore: auto-commit at ${TIMESTAMP}

Auto-committed by Claude Code SessionEnd hook.
"

    # 提交
    git commit -m "$COMMIT_MSG"

    echo "✅ 自动提交完成"
else
    echo "✨ 工作区无更改，跳过提交"
fi
