#!/bin/bash

# DockerCraft Installation Script
# 安装脚本

set -e

echo "🐳 DockerCraft Installation Script"
echo "==================================="

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

echo "✅ Docker found: $(docker --version)"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8+ first."
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python found: $PYTHON_VERSION"

# 安装方式选择
if [ "$1" == "dev" ]; then
    echo "📦 Installing in development mode..."
    pip3 install -e .
else
    echo "📦 Installing from source..."
    pip3 install .
fi

# 验证安装
if command -v dockercraft &> /dev/null; then
    echo ""
    echo "✅ DockerCraft installed successfully!"
    echo ""
    echo "🚀 Quick Start:"
    echo "   dockercraft              # Launch TUI"
    echo "   dockercraft ps           # List containers"
    echo "   dockercraft --help       # Show help"
else
    echo "⚠️  Installation may have failed. Please check your PATH."
fi
