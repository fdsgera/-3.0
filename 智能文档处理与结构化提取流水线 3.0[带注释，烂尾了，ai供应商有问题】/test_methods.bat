@echo off
chcp 65001 >nul 2>&1
cls
echo ========================================
echo   Test Different Proxy Methods
echo ========================================
echo.

echo Setting proxy environment variables...
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set ALL_PROXY=http://127.0.0.1:7897
set FORCE_PROXY=1

echo   HTTP_PROXY=%HTTP_PROXY%
echo   HTTPS_PROXY=%HTTPS_PROXY%
echo   ALL_PROXY=%ALL_PROXY%
echo.

echo Testing 3 different methods...
echo This will take about 30 seconds...
echo.
python test_proxy_methods.py

echo.
echo ========================================
echo   IMPORTANT!
echo ========================================
echo.
echo Check Clash logs to see which method worked!
echo Look for successful proxy connections (match ...)
echo.
pause
