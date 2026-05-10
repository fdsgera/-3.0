"""
测试中转服务和 API Key 是否有效
"""
import asyncio
import httpx
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_api_key():
    print("="*60)
    print("  Test API Key and Relay Service")
    print("="*60)
    print()
    
    # 读取配置
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    api_key = config["api_key"]
    base_url = config["base_url"]
    
    print(f"API Key: {api_key[:20]}...")
    print(f"Base URL: {base_url}")
    print()
    
    # 测试 1：直接 HTTP 请求测试 API
    print("Test 1: Direct HTTP request to relay service")
    try:
        async with httpx.AsyncClient(
            proxy="http://127.0.0.1:7897",
            timeout=30.0,
            trust_env=False
        ) as client:
            response = await client.post(
                f"{base_url}/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "content-type": "application/json"
                },
                json={
                    "model": "claude-3-haiku-20240307",
                    "max_tokens": 10,
                    "messages": [
                        {"role": "user", "content": "Hi"}
                    ]
                }
            )
            
            print(f"  Status Code: {response.status_code}")
            print(f"  Response: {response.text[:200]}")
            
            if response.status_code == 200:
                print("  [OK] API Key and relay service are working!")
                return True
            else:
                print(f"  [FAIL] Request failed with status {response.status_code}")
                return False
                
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return False

async def main():
    success = await test_api_key()
    
    print()
    print("="*60)
    print("  Diagnosis")
    print("="*60)
    
    if success:
        print("API Key and relay service are OK!")
        print("The problem might be with anthropic library configuration.")
    else:
        print("Possible issues:")
        print("1. API Key is invalid or expired")
        print("2. Relay service is blocking requests")
        print("3. Model name is not supported by relay service")
        print("4. Request format is incorrect")
    
    print()
    print("Check Clash logs - did this request go through proxy?")

if __name__ == "__main__":
    asyncio.run(main())
