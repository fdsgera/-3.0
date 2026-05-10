"""
测试 anthropic 库是否正确使用代理
"""
import asyncio
import httpx
import os
import sys

# 设置输出编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_anthropic_proxy():
    print("="*60)
    print("  Test Anthropic Library Proxy")
    print("="*60)
    print()
    
    # 从 config.json 读取配置
    import json
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    api_key = config["api_key"]
    base_url = config["base_url"]
    proxy_url = "http://127.0.0.1:7897"
    
    print(f"API Key: {api_key[:20]}...")
    print(f"Base URL: {base_url}")
    print(f"Proxy URL: {proxy_url}")
    print()
    
    try:
        from anthropic import AsyncAnthropic
        
        # 测试 1：使用自定义 http_client
        print("Test 1: Using custom http_client with proxy")
        http_client = httpx.AsyncClient(
            proxy=proxy_url,
            timeout=60.0,
            verify=True,
            trust_env=False
        )
        
        client = AsyncAnthropic(
            api_key=api_key,
            base_url=base_url,
            http_client=http_client
        )
        
        print("Sending test request...")
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[
                {"role": "user", "content": "Hello"}
            ]
        )
        
        print(f"  [OK] Response: {response.content[0].text}")
        print(f"  [OK] Request successful!")
        
        await http_client.aclose()
        
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("="*60)
    print()
    print("IMPORTANT: Check Clash logs!")
    print("Look for: [TCP] ... --> vibecd.cc:443 or --> api.anthropic.com:443")
    print("If you see 'dial DIRECT', the proxy is NOT working")

if __name__ == "__main__":
    asyncio.run(test_anthropic_proxy())
