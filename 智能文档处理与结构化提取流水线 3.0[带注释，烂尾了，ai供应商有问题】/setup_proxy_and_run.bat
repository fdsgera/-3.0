@echo off
chcp 65001 >nul
echo ========================================
echo   代理环境变量设置工具
echo ========================================
echo.

:input_port
set /p PROXY_PORT="请输入代理端口号 (默认 7890): "
if "%PROXY_PORT%"=="" set PROXY_PORT=7890

echo.
echo 正在设置代理环境变量...
echo   HTTP_PROXY=http://127.0.0.1:%PROXY_PORT%
echo   HTTPS_PROXY=http://127.0.0.1:%PROXY_PORT%
echo.

set HTTP_PROXY=http://127.0.0.1:%PROXY_PORT%
set HTTPS_PROXY=http://127.0.0.1:%PROXY_PORT%

echo ✅ 代理环境变量已设置（仅当前窗口有效）
echo.
echo ========================================
echo   测试代理连接
echo ========================================
echo.

echo 正在测试代理连接...
python test_proxy_connection.py

echo.
echo ========================================
echo   启动程序
echo ========================================
echo.

set /p START_APP="是否启动文档提取工作站？(Y/N): "
if /i "%START_APP%"=="Y" (
    echo 正在启动...
    python gui_main.py
) else (
    echo.
    echo 💡 提示：
    echo   - 代理设置仅在当前命令行窗口有效
    echo   - 如需永久设置，请配置系统环境变量
    echo   - 详见: docs\PROXY_CONFIGURATION_GUIDE.md
    echo.
    pause
)
