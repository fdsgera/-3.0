@echo off
chcp 65001 >nul
echo ========================================
echo   Test Different API Versions
echo ========================================
echo.

set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897

echo Test 1: anthropic-version 2023-06-01
curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-3-haiku-20240307\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://vibecd.cc/v1/messages

echo.
echo.
echo Test 2: anthropic-version 2024-01-01
curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50" ^
  -H "anthropic-version: 2024-01-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-3-haiku-20240307\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://vibecd.cc/v1/messages

echo.
echo.
echo Test 3: Using Authorization header instead
curl -x http://127.0.0.1:7897 ^
  -H "Authorization: Bearer sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-3-haiku-20240307\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://vibecd.cc/v1/messages

echo.
echo.
echo Test 4: Try claude-2.0 (older model)
curl -x http://127.0.0.1:7897 ^
  -H "x-api-key: sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50" ^
  -H "anthropic-version: 2023-06-01" ^
  -H "content-type: application/json" ^
  -d "{\"model\":\"claude-2.0\",\"max_tokens\":10,\"messages\":[{\"role\":\"user\",\"content\":\"Hi\"}]}" ^
  https://vibecd.cc/v1/messages

echo.
echo.
pause
