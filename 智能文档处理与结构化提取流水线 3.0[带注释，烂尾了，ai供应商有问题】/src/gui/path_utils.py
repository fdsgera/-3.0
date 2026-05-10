"""
路径工具模块
职责：处理打包后的路径兼容性问题
"""
import sys
import os


def get_app_dir():
    """
    获取应用程序目录（可写）
    
    Returns:
        str: 应用程序所在目录
        
    说明：
    - 打包后：返回 .exe 所在目录（用户可写）
    - 开发环境：返回项目根目录
    """
    if getattr(sys, 'frozen', False):
        # 打包后：sys.executable 指向 .exe 文件
        return os.path.dirname(sys.executable)
    else:
        # 开发环境：返回项目根目录（src 的上一级）
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def get_resource_path(relative_path):
    """
    获取资源文件路径（只读）
    
    Args:
        relative_path: 相对路径
        
    Returns:
        str: 资源文件绝对路径
        
    说明：
    - 打包后：从临时目录 sys._MEIPASS 读取打包的资源
    - 开发环境：从项目目录读取
    """
    if getattr(sys, 'frozen', False):
        # 打包后：sys._MEIPASS 是 PyInstaller 解压资源的临时目录
        base_path = sys._MEIPASS
    else:
        # 开发环境：返回项目根目录
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    
    return os.path.join(base_path, relative_path)


def get_config_path(filename):
    """
    获取配置文件路径（可写）
    
    Args:
        filename: 配置文件名
        
    Returns:
        str: 配置文件绝对路径
        
    说明：
    配置文件应该保存在 .exe 所在目录，而不是临时目录
    这样配置才能持久化保存
    """
    return os.path.join(get_app_dir(), filename)


def get_output_path(filename):
    """
    获取输出文件路径（可写）
    
    Args:
        filename: 输出文件名
        
    Returns:
        str: 输出文件绝对路径
    """
    return os.path.join(get_app_dir(), filename)
