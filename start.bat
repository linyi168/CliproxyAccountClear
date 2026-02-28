@echo off
chcp 65001 >nul
title CLIProxy 账号管理系统

echo.
echo ========================================
echo   CLIProxy 账号管理系统
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python
    echo 请先安装 Python 3.11 或更高版本
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [✓] Python 已安装

REM 检查配置文件
if not exist "config.json" (
    echo [!] 未找到配置文件，从示例创建...
    copy config.json.example config.json >nul
    echo [✓] 已创建 config.json
    echo.
    echo 请编辑 config.json 文件，填入以下配置:
    echo   - base_url: CLIProxy 管理端地址
    echo   - token: 管理令牌
    echo.
    pause
)

REM 检查虚拟环境
if not exist "venv" (
    echo [*] 创建虚拟环境...
    python -m venv venv
    echo [✓] 虚拟环境创建完成
)

REM 激活虚拟环境
echo [*] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
echo [*] 安装依赖包...
python -m pip install --upgrade pip -q
pip install -r requirements.txt -q
echo [✓] 依赖安装完成

echo.
echo ========================================
echo   启动成功！
echo ========================================
echo.
echo 访问地址: http://localhost:8080
echo 使用文档: README.md
echo.
echo 按 Ctrl+C 停止服务
echo.

REM 启动应用
python app.py

pause
