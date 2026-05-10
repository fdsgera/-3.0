"""
代理连接测试脚本
用于验证代理配置是否正确，以及 API 连接是否正常
"""
import os
import sys
import asyncio
import httpx


def print_section(title):
    """打印分隔线"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def check_environment_variables():
    """检查环境变量"""
    print_section("1. 检查环境变量")
    
    http_proxy = os.getenv("HTTP_PROXY") or os.getenv("http_proxy")
    https_proxy = os.getenv("HTTPS_PROXY") or os.getenv("https_proxy")
    
    if http_proxy:
        print(f"✅ HTTP_PROXY: {http_proxy}")
    else:
        print("❌ HTTP_PROXY: 未设置")
    
    if https_proxy:
        print(f"✅ HTTPS_PROXY: {https_proxy}")
    else:
        print("❌ HTTPS_PROXY: 未设置")
    
    if not http_proxy and not https_proxy:
        print("\n⚠️  警告：未检测到代理环境变量")
        print("   如果您使用代理软件，请先设置环境变量：")
        print("   set HTTP_PROXY=http://127.0.0.1:7890")
        print("   set HTTPS_PROXY=http://127.0.0.1:7890")
        return False
    
    return True


async def test_proxy_connection(proxy_url):
    """测试代理连接"""
    print_section("2. 测试代理连接")
    
    test_urls = [
        "https://www.google.com",
        "https://api.anthropic.com",
    ]
    
    for url in test_urls:
        try:
            print(f"正在测试: {url}")
            async with httpx.AsyncClient(
                proxy=proxy_url,
                timeout=10.0,
                verify=True
            ) as client:
                response = await client.get(url)
                print(f"  ✅ 状态码: {response.status_code}")
                print(f"  ✅ 连接成功\n")
        except httpx.ProxyError as e:
            print(f"  ❌ 代理错误: {str(e)}\n")
            return False
        except httpx.TimeoutException:
            print(f"  ❌ 连接超时\n")
            return False
        except Exception as e:
            print(f"  ⚠️  其他错误: {str(e)}\n")
    
    return True


async def test_anthropic_api():
    """测试 Anthropic API 连接"""
    print_section("3. 测试 Anthropic API 连接")
    
    # 从环境变量或配置文件读取 API Key
    api_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not api_key:
        # 尝试从 config.json 读取
        try:
            import json
            with open("config.json", "r", encoding="utf-8") as f:
                config = json.load(f)
                api_key = config.get("api_key")
        except:
            pass
    
    if not api_key:
        print("❌ 未找到 API Key")
        print("   请设置环境变量 ANTHROPIC_API_KEY")
        print("   或在 config.json 中配置 api_key")
        return False
    
    print(f"✅ API Key: {api_key[:20]}...")
    
    try:
        # 获取代理设置
        proxy = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
        
        # 创建 httpx 客户端
        http_client = httpx.AsyncClient(
            proxy=proxy if proxy else None,
            timeout=30.0,
            verify=True,
            trust_env=True
        )
        
        # 导入 anthropic 库
        try:
            from anthropic import AsyncAnthropic
        except ImportError:
            print("❌ 未安装 anthropic 库")
            print("   请运行: pip install anthropic")
            return False
        
        # 创建客户端
        client = AsyncAnthropic(
            api_key=api_key,
            http_client=http_client
        )
        
        print("正在测试 API 连接...")
        
        # 发送测试请求
        response = await client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=10,
            messages=[
                {"role": "user", "content": "Hello"}
            ]
        )
        
        print(f"✅ API 连接成功")
        print(f"✅ 模型响应: {response.content[0].text}")
        return True
        
    except Exception as e:
        print(f"❌ API 连接失败: {str(e)}")
        
        # 提供详细的错误诊断
        error_msg = str(e).lower()
        if "blocked" in error_msg:
            print("\n💡 诊断：请求被阻止")
            print("   可能原因：")
            print("   1. 代理配置不正确")
            print("   2. API Key 无效")
            print("   3. 网络防火墙阻止")
        elif "timeout" in error_msg:
            print("\n💡 诊断：连接超时")
            print("   可能原因：")
            print("   1. 代理服务器未运行")
            print("   2. 代理端口号错误")
            print("   3. 网络连接问题")
        elif "proxy" in error_msg:
            print("\n💡 诊断：代理错误")
            print("   可能原因：")
            print("   1. 代理地址格式错误")
            print("   2. 代理服务器拒绝连接")
        
        return False


async def main():
    """主函数"""
    print("\n" + "="*60)
    print("  🔍 代理连接测试工具")
    print("  用于诊断网络和 API 连接问题")
    print("="*60)
    
    # 1. 检查环境变量
    has_proxy = check_environment_variables()
    
    # 2. 测试代理连接
    if has_proxy:
        proxy_url = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
        proxy_ok = await test_proxy_connection(proxy_url)
        
        if not proxy_ok:
            print("\n⚠️  代理连接测试失败")
            print("   请检查：")
            print("   1. 代理软件是否正在运行")
            print("   2. 代理端口号是否正确")
            print("   3. 防火墙是否阻止连接")
            return
    
    # 3. 测试 API 连接
    api_ok = await test_anthropic_api()
    
    # 4. 总结
    print_section("测试总结")
    
    if api_ok:
        print("✅ 所有测试通过！")
        print("✅ 您的配置正确，可以正常使用程序")
    else:
        print("❌ 测试失败")
        print("\n📖 解决方案：")
        print("   1. 查看详细的代理配置指南：")
        print("      docs/PROXY_CONFIGURATION_GUIDE.md")
        print("   2. 确保代理软件正在运行")
        print("   3. 验证 API Key 是否有效")
        print("   4. 检查网络连接")
    
    print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  测试已取消")
    except Exception as e:
        print(f"\n\n❌ 程序错误: {str(e)}")
        import traceback
        traceback.print_exc()
