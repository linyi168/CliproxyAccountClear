#!/bin/bash

# CLIProxy 账号管理系统 - 快速启动脚本

echo "🚀 CLIProxy 账号管理系统启动中..."
echo ""

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    echo "请先安装 Python 3.11 或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "✓ Python 版本: $PYTHON_VERSION"

# 检查配置文件
if [ ! -f "config.json" ]; then
    echo "⚠️  未找到配置文件，从示例创建..."
    cp config.json.example config.json
    echo "✓ 已创建 config.json，请编辑此文件填入你的配置"
    echo ""
    echo "📝 需要配置的项目:"
    echo "   - base_url: CLIProxy 管理端地址"
    echo "   - token: 管理令牌"
    echo ""
    read -p "按回车键继续..."
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    echo "✓ 虚拟环境创建完成"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖包..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✓ 依赖安装完成"

echo ""
echo "✅ 启动成功！"
echo ""
echo "🌐 访问地址: http://localhost:8080"
echo "📖 使用文档: README.md"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 启动应用
python app.py
