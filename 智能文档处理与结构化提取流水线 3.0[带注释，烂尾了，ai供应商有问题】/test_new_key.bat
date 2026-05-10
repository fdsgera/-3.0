@echo off
chcp 65001 >nul
echo ========================================
echo   Test New API Key with www.vibecd.cc
echo ========================================
echo.

set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo Test 1: Query models list
curl -x http://127.0.0.1:7897 ^
  -H "Authorization: Bearer sk-5e87e5b2407e96f2f0f215a08b265f26a68401c3bd7934772f7e716bac9d3ca3" ^
  https://www.vibecd.cc/v1/models

echo.
echo.
echo Test 2: Try claude-3-haiku-20240307
curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-5e87e5b2407e96f2f0f215a08b265f26a68401c3bd7934772f7e716bac9d3ca3" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-3-haiku-20240307\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://www.vibecd.cc/v1/messages

echo.
echo.
echo Test 3: Try claude-opus-4-7
curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-5e87e5b2407e96f2f0f215a08b265f26a68401c3bd7934772f7e716bac9d3ca3" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-opus-4-7\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://www.vibecd.cc/v1/messages

echo.
echo.
pause
