@echo off
chcp 65001 >nul 2>&1
cls
echo ========================================
echo   Test httpx Proxy Configuration
echo ========================================
echo.

echo Setting proxy environment variables...
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo   HTTP_PROXY=%HTTP_PROXY%
echo   HTTPS_PROXY=%HTTPS_PROXY%
echo.

echo Running test...
echo.
python test_httpx_proxy.py

echo.
echo ========================================
echo   IMPORTANT: Check Clash logs!
echo ========================================
echo.
echo Look for one of these patterns:
echo   [OK] Match using proxy: [TCP] ... --^> vibecd.cc:443 match ...
echo   [FAIL] Direct connection: dial DIRECT --^> xxx.xxx.xxx.xxx:443
echo.
pause
