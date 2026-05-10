"""
查询中转服务支持的模型列表
"""
import asyncio
import httpx
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def get_models():
    print("="*60)
    print("  Query Relay Service for Available Models")
    print("="*60)
    print()
    
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    api_key = config["api_key"]
    base_url = config["base_url"]
    
    print(f"API Key: {api_key[:20]}...")
    print(f"Base URL: {base_url}")
    print()
    
    # 尝试获取模型列表
    endpoints_to_try = [
        "/models",
        "/v1/models",
        "/api/models"
    ]
    
    for endpoint in endpoints_to_try:
        url = base_url.replace("/v1", "") + endpoint
        print(f"Trying: {url}")
        
        try:
            async with httpx.AsyncClient(
                proxy="http://127.0.0.1:7897",
                timeout=30.0,
                trust_env=False
            ) as client:
                response = await client.get(
                    url,
                    headers={
                        "x-api-key": api_key,
                        "authorization": f"Bearer {api_key}"
                    }
                )
                
                print(f"  Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  [SUCCESS] Found models endpoint!")
                    print()
                    print("Available models:")
                    print(json.dumps(data, indent=2, ensure_ascii=False))
                    return
                else:
                    print(f"  Response: {response.text[:100]}")
                    
        except Exception as e:
            print(f"  Error: {e}")
        
        print()
    
    print("="*60)
    print("Could not find models endpoint.")
    print()
    print("RECOMMENDATION:")
    print("1. Contact your relay service provider (vibecd.cc)")
    print("2. Ask for the list of supported model names")
    print("3. Or check their documentation/website")
    print()
    print("Common relay service model names might be:")
    print("  - gpt-4")
    print("  - gpt-3.5-turbo")
    print("  - claude-2")
    print("  - claude-instant")
    print("  - Or custom names like 'claude-sonnet-4-6'")

if __name__ == "__main__":
    asyncio.run(get_models())
