"""
使用更新后的模型名称测试 API
"""
import asyncio
import httpx
import json
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_with_correct_model():
    print("="*60)
    print("  Test with Updated Model Name")
    print("="*60)
    print()
    
    with open("config.json", "r", encoding="utf-8") as f:
        config = json.load(f)
    
    api_key = config["api_key"]
    base_url = config["base_url"]
    model_name = config["model_name"]
    
    print(f"API Key: {api_key[:20]}...")
    print(f"Base URL: {base_url}")
    print(f"Model: {model_name}")
    print()
    
    # 测试不同的模型名称
    models_to_test = [
        model_name,  # 当前配置的模型
        "claude-3-5-sonnet-20241022",
        "claude-3-haiku-20240307",
        "claude-3-opus-20240229"
    ]
    
    for model in models_to_test:
        print(f"Testing model: {model}")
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
                        "model": model,
                        "max_tokens": 10,
                        "messages": [
                            {"role": "user", "content": "Hi"}
                        ]
                    }
                )
                
                print(f"  Status: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"  [SUCCESS] Response: {data.get('content', [{}])[0].get('text', 'N/A')}")
                    print(f"  *** This model works! Use: {model}")
                    return model
                else:
                    print(f"  [FAIL] {response.text[:100]}")
                    
        except Exception as e:
            print(f"  [ERROR] {e}")
        
        print()
    
    print("="*60)
    print("None of the models worked. Possible issues:")
    print("1. API Key is invalid")
    print("2. Relay service doesn't support these models")
    print("3. Account has no credits")
    print("4. Relay service has other restrictions")

if __name__ == "__main__":
    asyncio.run(test_with_correct_model())
