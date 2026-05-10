@echo off
chcp 65001 >nul
echo ========================================
echo   Test API with curl
echo ========================================
echo.

set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo Testing with curl...
echo.

curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-3-haiku-20240307\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://vibecd.cc/v1/messages

echo.
echo.
echo ========================================
echo   Check the response above
echo ========================================
echo.
echo If you see "Your request was blocked":
echo   - API Key might be invalid
echo   - Account might have no credits
echo   - Service might have restrictions
echo.
echo If you see actual response with "content":
echo   - API Key is valid
echo   - The problem is with Python/anthropic library
echo.
pause
