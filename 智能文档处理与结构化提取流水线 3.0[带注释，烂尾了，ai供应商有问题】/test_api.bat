@echo off
chcp 65001 >nul 2>&1
cls
echo ========================================
echo   Test API Key and Relay Service
echo ========================================
echo.

echo Setting proxy...
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo Running test...
echo.
python test_api_key.py

echo.
pause
