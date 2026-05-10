"""
测试 anthropic 库的不同代理配置方法
"""
import asyncio
import httpx
import os
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

async def test_method_1():
    """方法1：使用 proxies 参数（如果支持）"""
    print("Method 1: Using proxies parameter")
    try:
        from anthropic import AsyncAnthropic
        import json
        
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        client = AsyncAnthropic(
            api_key=config["api_key"],
            base_url=config["base_url"],
            proxies="http://127.0.0.1:7897"  # 尝试 proxies 参数
        )
        
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print(f"  [OK] Response: {response.content[0].text}")
        return True
    except TypeError as e:
        print(f"  [INFO] proxies parameter not supported: {e}")
        return False
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return False

async def test_method_2():
    """方法2：使用 default_headers 设置代理"""
    print("\nMethod 2: Using environment variables only")
    try:
        from anthropic import AsyncAnthropic
        import json
        
        # 设置环境变量
        os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"
        os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
        os.environ["ALL_PROXY"] = "http://127.0.0.1:7897"
        
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        # 不传入 http_client，让它自己创建
        client = AsyncAnthropic(
            api_key=config["api_key"],
            base_url=config["base_url"]
        )
        
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print(f"  [OK] Response: {response.content[0].text}")
        return True
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        return False

async def test_method_3():
    """方法3：Monkeypatch httpx"""
    print("\nMethod 3: Monkeypatch httpx.AsyncClient")
    try:
        import json
        
        # 保存原始的 AsyncClient
        original_async_client = httpx.AsyncClient
        
        # 创建包装类
        class ProxiedAsyncClient(original_async_client):
            def __init__(self, *args, **kwargs):
                # 强制添加代理
                if 'proxy' not in kwargs:
                    kwargs['proxy'] = "http://127.0.0.1:7897"
                if 'trust_env' not in kwargs:
                    kwargs['trust_env'] = False
                super().__init__(*args, **kwargs)
        
        # 替换 httpx.AsyncClient
        httpx.AsyncClient = ProxiedAsyncClient
        
        # 现在导入 anthropic
        from anthropic import AsyncAnthropic
        
        with open("config.json", "r", encoding="utf-8") as f:
            config = json.load(f)
        
        client = AsyncAnthropic(
            api_key=config["api_key"],
            base_url=config["base_url"]
        )
        
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hi"}]
        )
        print(f"  [OK] Response: {response.content[0].text}")
        
        # 恢复原始类
        httpx.AsyncClient = original_async_client
        return True
    except Exception as e:
        print(f"  [FAIL] Error: {e}")
        # 恢复原始类
        httpx.AsyncClient = original_async_client
        return False

async def main():
    print("="*60)
    print("  Testing Different Proxy Methods for Anthropic")
    print("="*60)
    print()
    
    # 测试三种方法
    success1 = await test_method_1()
    success2 = await test_method_2()
    success3 = await test_method_3()
    
    print()
    print("="*60)
    print("  Results Summary")
    print("="*60)
    print(f"Method 1 (proxies parameter): {'SUCCESS' if success1 else 'FAILED'}")
    print(f"Method 2 (env vars only): {'SUCCESS' if success2 else 'FAILED'}")
    print(f"Method 3 (monkeypatch): {'SUCCESS' if success3 else 'FAILED'}")
    print()
    print("Check Clash logs to see which method used proxy!")

if __name__ == "__main__":
    asyncio.run(main())
