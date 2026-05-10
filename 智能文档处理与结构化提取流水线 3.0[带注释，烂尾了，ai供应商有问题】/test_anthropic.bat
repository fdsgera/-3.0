@echo off
chcp 65001 >nul 2>&1
cls
echo ========================================
echo   Test Anthropic Library Proxy
echo ========================================
echo.

echo Setting proxy environment variables...
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set FORCE_PROXY=1

echo   HTTP_PROXY=%HTTP_PROXY%
echo   HTTPS_PROXY=%HTTPS_PROXY%
echo   FORCE_PROXY=%FORCE_PROXY%
echo.

echo Running anthropic proxy test...
echo.
python test_anthropic_proxy.py

echo.
echo ========================================
echo   CHECK CLASH LOGS NOW!
echo ========================================
echo.
echo During the test, did you see:
echo   [OK] Match using proxy: [TCP] ... --^> vibecd.cc:443 match ...
echo   [FAIL] Direct connection: dial DIRECT --^> xxx.xxx.xxx.xxx:443
echo.
pause
