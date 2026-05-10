@echo off
chcp 65001 >nul
echo ========================================
echo   中转服务 + 代理 启动脚本
echo ========================================
echo.
echo 💡 适用场景：
echo    - 使用 API 中转服务（如 vibecd.cc）
echo    - 中转服务的 IP 在国内无法直接访问
echo    - 需要通过本地代理访问中转服务
echo.
echo ========================================

:input_port
set /p PROXY_PORT="请输入代理端口号 (默认 7890): "
if "%PROXY_PORT%"=="" set PROXY_PORT=7890

echo.
echo 正在设置环境变量...
echo   HTTP_PROXY=http://127.0.0.1:%PROXY_PORT%
echo   HTTPS_PROXY=http://127.0.0.1:%PROXY_PORT%
echo   FORCE_PROXY=1  (强制对中转服务也使用代理)
echo.

set HTTP_PROXY=http://127.0.0.1:%PROXY_PORT%
set HTTPS_PROXY=http://127.0.0.1:%PROXY_PORT%
set FORCE_PROXY=1

echo ✅ 环境变量已设置
echo.
echo ========================================
echo   启动程序
echo ========================================
echo.

python gui_main.py

echo.
echo 程序已退出
pause
