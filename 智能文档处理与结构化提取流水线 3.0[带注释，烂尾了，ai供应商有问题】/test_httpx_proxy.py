"""
直接测试 httpx 代理配置
"""
import asyncio
import httpx
import os
import sys

# 设置输出编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_httpx_proxy():
    print("="*60)
    print("  Test httpx proxy configuration")
    print("="*60)
    print()
    
    proxy_url = "http://127.0.0.1:7897"
    test_url = "https://vibecd.cc/v1"
    
    print(f"Proxy URL: {proxy_url}")
    print(f"Test URL: {test_url}")
    print()
    
    # 测试 1：使用显式代理
    print("Test 1: proxy + trust_env=False")
    try:
        async with httpx.AsyncClient(
            proxy=proxy_url,
            timeout=10.0,
            trust_env=False
        ) as client:
            response = await client.get(test_url)
            print(f"  [OK] Status code: {response.status_code}")
            print(f"  [OK] Connection successful")
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
    
    print()
    
    # 测试 2：使用环境变量
    print("Test 2: trust_env=True (use environment variables)")
    os.environ["HTTP_PROXY"] = proxy_url
    os.environ["HTTPS_PROXY"] = proxy_url
    try:
        async with httpx.AsyncClient(
            timeout=10.0,
            trust_env=True
        ) as client:
            response = await client.get(test_url)
            print(f"  [OK] Status code: {response.status_code}")
            print(f"  [OK] Connection successful")
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
    
    print()
    print("="*60)
    print()
    print("Please check Clash logs to see if requests go through proxy")
    print("Look for: [TCP] ... --> vibecd.cc:443 match ...")
    print("NOT: dial DIRECT")

if __name__ == "__main__":
    asyncio.run(test_httpx_proxy())
