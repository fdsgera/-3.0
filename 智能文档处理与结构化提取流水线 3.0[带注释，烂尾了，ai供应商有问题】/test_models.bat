@echo off
chcp 65001 >nul
echo ========================================
echo   Testing Different Model Names
echo ========================================
echo.

set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo Proxy: %HTTP_PROXY%
echo.

python test_models.py

echo.
echo ========================================
echo   Test Complete
echo ========================================
pause
