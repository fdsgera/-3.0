"""
企业级智能文档提取工作站 v2.0 - GUI 主入口
职责：启动 PyQt6 应用程序
"""
import sys
import os

# ✅ 添加 src 目录到 Python 路径（开发环境需要）
# 打包后不需要，但不影响
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if os.path.exists(src_dir):
    sys.path.insert(0, src_dir)

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt

# ✅ 修复后的导入：从 src.gui 导入
from src.gui import MainWindow


def main():
    """
    主函数
    职责：初始化并启动 Qt 应用程序
    """
    # 启用高 DPI 缩放（适配高分辨率屏幕）
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("企业级智能文档提取工作站")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("Your Company")
    
    # 设置应用程序样式（可选）
    app.setStyle("Fusion")  # 使用 Fusion 风格，跨平台一致
    
    # 创建并显示主窗口
    window = MainWindow()
    window.show()
    
    # 运行应用程序事件循环
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
