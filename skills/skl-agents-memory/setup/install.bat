@echo off
chcp 65001 >nul
echo ======================================================================
echo   Agent Memory 一键安装脚本
echo   skl-agents-memory v4.0.0
echo ======================================================================
echo.
echo 此脚本将执行以下操作:
echo   1. 检查系统环境
echo   2. 安装 PostgreSQL 18.x (如未安装)
echo   3. 安装 pgvector 扩展
echo   4. 初始化数据库
echo   5. 验证安装结果
echo.
echo 按任意键开始安装...
pause >nul

cd /d "%~dp0"

echo.
echo ======================================================================
echo 开始安装...
echo ======================================================================

python setup.py --non-interactive

if %errorlevel% neq 0 (
    echo.
    echo 安装失败! 请查看上方错误信息
    pause
    exit /b 1
)

echo.
echo ======================================================================
echo 安装完成!
echo ======================================================================
echo.
echo 您现在可以:
echo   - 验证安装: python setup.py --verify-only
echo   - 卸载: python scripts/uninstall.py
echo.
pause
