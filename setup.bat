@echo off
chcp 65001 >nul
echo ========================================
echo   LeetCode CLI - 快速开始
echo ========================================
echo.

REM 检查依赖
python -c "import requests" 2>nul
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

echo.
echo 项目已准备就绪！
echo.
echo 使用步骤:
echo 1. leetcode login      - 登录 LeetCode
echo 2. leetcode list        - 查看题目列表
echo 3. leetcode pull 1      - 下载第 1 题
echo 4. leetcode submit ...  - 提交代码
echo.
echo 运行 leetcode.bat --help 查看更多帮助
echo.
