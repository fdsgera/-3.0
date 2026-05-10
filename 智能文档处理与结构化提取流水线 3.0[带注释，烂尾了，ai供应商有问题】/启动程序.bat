@echo off
chcp 65001 >nul 2>&1
cls
echo ========================================
echo   Wen Dang Ti Qu Gong Zuo Zhan
echo   (Clash Proxy Port: 7897)
echo ========================================
echo.

echo 正在设置代理环境变量...
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set FORCE_PROXY=1

echo ✅ 代理配置完成
echo    HTTP_PROXY=%HTTP_PROXY%
echo    HTTPS_PROXY=%HTTPS_PROXY%
echo    FORCE_PROXY=%FORCE_PROXY%
echo.

echo 验证环境变量...
python test_env.py

echo.
echo ========================================
echo   启动程序
echo ========================================
echo.

python gui_main.py

echo.
echo 程序已退出
pause
