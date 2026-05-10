"""
环境变量测试脚本
用于验证环境变量是否正确设置
"""
import os

print("="*60)
print("  环境变量检查")
print("="*60)
print()

# 检查代理环境变量
http_proxy = os.getenv("HTTP_PROXY")
https_proxy = os.getenv("HTTPS_PROXY")
force_proxy = os.getenv("FORCE_PROXY")

print(f"HTTP_PROXY: {http_proxy}")
print(f"HTTPS_PROXY: {https_proxy}")
print(f"FORCE_PROXY: {force_proxy}")
print()

if http_proxy and https_proxy and force_proxy == "1":
    print("✅ 环境变量设置正确！")
else:
    print("❌ 环境变量未正确设置")
    print()
    print("请确保：")
    print("1. 使用 启动程序.bat 运行")
    print("2. 不要直接双击 gui_main.py")

print()
print("="*60)
input("按回车键退出...")
