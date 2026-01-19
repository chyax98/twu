#!/bin/bash
# TWU 项目初始化脚本
# 创建所有必需的目录结构

set -e

echo "🚀 初始化 TWU 项目目录结构..."
echo ""

# 创建需求相关目录
echo "📁 创建需求目录..."
mkdir -p original-requirements
mkdir -p cleaned-requirements
mkdir -p clarified-requirements

# 创建测试用例目录
echo "📁 创建测试用例目录..."
mkdir -p test-case

echo ""
echo "✅ 目录结构创建完成！"
echo ""
echo "目录结构："
echo "  original-requirements/    # 原始需求文档（用户上传）"
echo "  cleaned-requirements/     # 清洗后的需求"
echo "  clarified-requirements/   # 完备需求"
echo "  test-case/                # 测试用例"
echo ""
echo "下一步："
echo "  1. 将需求文档放入 original-requirements/ 目录"
echo "  2. 创建 CLAUDE.md 文件，填写业务背景（可选）"
echo "  3. 执行 /twu:req-parse 开始需求解析"
