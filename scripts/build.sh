#!/bin/bash

# DockerCraft Build Script
# 构建脚本

set -e

echo "🐳 DockerCraft Build Script"
echo "============================"

# 检查Python版本
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "📦 Python version: $PYTHON_VERSION"

# 清理旧构建
echo "🧹 Cleaning old builds..."
rm -rf build/ dist/ *.egg-info/

# 安装构建依赖
echo "📥 Installing build dependencies..."
pip3 install --user build twine setuptools wheel -q 2>/dev/null || true

# 构建
echo "🔨 Building package..."
python3 -m build

# 检查构建结果
echo "📋 Build artifacts:"
ls -lh dist/

echo ""
echo "✅ Build complete!"
echo "📦 Package location: dist/"
