"""
最终测试：使用 anthropic 库 + 环境变量代理
"""
import asyncio
import os
import sys

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 设置环境变量
os.environ["HTTP_PROXY"] = "http://127.0.0.1:7897"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7897"
os.environ["ALL_PROXY"] = "http://127.0.0.1:7897"

async def test():
    print("="*60)
    print("  Final Test with Anthropic Library")
    print("="*60)
    print()
    
    from anthropic import AsyncAnthropic
    
    # 不传入 http_client，让它自己创建并使用环境变量
    client = AsyncAnthropic(
        api_key="sk-c5183e264b545a282417b3cca620f7eb15a1e9e4c895cd8d873bc85827676d50",
        base_url="https://vibecd.cc/v1"
    )
    
    print("Testing model: claude-3-haiku-20240307")
    print("Using environment variables for proxy")
    print()
    
    try:
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[
                {"role": "user", "content": "Hi"}
            ]
        )
        
        print(f"[SUCCESS] Response: {response.content[0].text}")
        print()
        print("="*60)
        print("  IT WORKS!")
        print("="*60)
        print()
        print("The solution is to use environment variables")
        print("instead of passing http_client parameter.")
        
    except Exception as e:
        print(f"[FAIL] Error: {e}")
        print()
        print("Check Clash logs to see if request went through proxy")

if __name__ == "__main__":
    asyncio.run(test())
