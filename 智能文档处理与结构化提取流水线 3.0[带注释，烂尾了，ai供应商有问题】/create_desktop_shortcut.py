"""
创建桌面快捷方式
为打包后的应用程序创建 Windows 桌面快捷方式
"""
import os
import winshell
from win32com.client import Dispatch
from pathlib import Path

def create_desktop_shortcut():
    """
    在桌面创建应用程序快捷方式
    """
    try:
        # 获取桌面路径
        desktop = winshell.desktop()
        
        # 快捷方式名称
        shortcut_name = "智能文档提取工作站.lnk"
        shortcut_path = os.path.join(desktop, shortcut_name)
        
        # 应用程序路径（打包后的 exe）
        app_dir = Path(__file__).parent / "build" / "文档提取工作站_目录模式"
        exe_path = app_dir / "文档提取工作站.exe"
        icon_path = Path(__file__).parent / "app_icon.ico"
        
        # 检查 exe 是否存在
        if not exe_path.exists():
            print(f"❌ 错误：找不到应用程序")
            print(f"   路径：{exe_path}")
            print(f"   请先运行构建脚本打包应用程序")
            return False
        
        # 创建快捷方式
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(shortcut_path)
        shortcut.TargetPath = str(exe_path)
        shortcut.WorkingDirectory = str(app_dir)
        shortcut.Description = "企业级智能文档提取工作站 v3.0"
        
        # 设置图标
        if icon_path.exists():
            shortcut.IconLocation = str(icon_path)
        
        shortcut.save()
        
        print("=" * 60)
        print("✅ 桌面快捷方式创建成功！")
        print("=" * 60)
        print(f"快捷方式位置：{shortcut_path}")
        print(f"目标程序：{exe_path}")
        if icon_path.exists():
            print(f"图标文件：{icon_path}")
        print("\n现在可以从桌面双击图标启动程序了！")
        return True
        
    except Exception as e:
        print(f"❌ 创建快捷方式失败：{e}")
        print("\n可能的原因：")
        print("1. 缺少依赖库：pip install pywin32 winshell")
        print("2. 应用程序尚未打包")
        return False

if __name__ == '__main__':
    create_desktop_shortcut()
