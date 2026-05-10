"""
PNG 图标转换为 ICO 格式
用于 Windows 应用程序图标
"""
from PIL import Image
import os

def convert_png_to_ico(png_path, ico_path=None, sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]):
    """
    将 PNG 图标转换为多尺寸 ICO 文件
    
    Args:
        png_path: PNG 文件路径
        ico_path: ICO 输出路径（默认为同名 .ico 文件）
        sizes: 要生成的图标尺寸列表
    """
    if not os.path.exists(png_path):
        print(f"❌ 错误：找不到图标文件 '{png_path}'")
        print(f"   请确保 '{png_path}' 文件在当前目录中")
        return False
    
    if ico_path is None:
        ico_path = os.path.splitext(png_path)[0] + '.ico'
    
    try:
        # 打开 PNG 图像
        img = Image.open(png_path)
        
        # 转换为 RGBA 模式（支持透明度）
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        
        # 生成多个尺寸的图标
        icon_images = []
        for size in sizes:
            resized = img.resize(size, Image.Resampling.LANCZOS)
            icon_images.append(resized)
        
        # 保存为 ICO 文件
        icon_images[0].save(
            ico_path,
            format='ICO',
            sizes=sizes,
            append_images=icon_images[1:]
        )
        
        print(f"✅ 成功：图标已转换")
        print(f"   输入：{png_path}")
        print(f"   输出：{ico_path}")
        print(f"   尺寸：{', '.join([f'{s[0]}x{s[1]}' for s in sizes])}")
        return True
        
    except Exception as e:
        print(f"❌ 转换失败：{e}")
        return False

if __name__ == '__main__':
    # 转换纳西妲图标
    png_file = '纳西妲60.png'
    ico_file = 'app_icon.ico'
    
    print("=" * 60)
    print("PNG 转 ICO 图标转换工具")
    print("=" * 60)
    
    if convert_png_to_ico(png_file, ico_file):
        print("\n✅ 图标转换完成！")
        print(f"   现在可以运行构建脚本来打包应用程序")
    else:
        print("\n⚠️  请先将 '纳西妲60.png' 文件放到当前目录")
        print(f"   当前目录：{os.getcwd()}")
