@echo off
chcp 65001 >nul
echo ============================================================
echo 智能文档提取工作站 - 完整构建脚本（带图标）
echo ============================================================
echo.

REM 步骤 1：转换图标
echo [1/4] 转换 PNG 图标为 ICO 格式...
python convert_icon.py
if errorlevel 1 (
    echo.
    echo ❌ 图标转换失败！
    echo    请确保：
    echo    1. 已安装 Pillow 库：pip install Pillow
    echo    2. 纳西妲60.png 文件在当前目录
    pause
    exit /b 1
)
echo.

REM 步骤 2：清理旧的构建文件
echo [2/4] 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
echo    ✅ 清理完成
echo.

REM 步骤 3：使用 PyInstaller 打包（目录模式）
echo [3/4] 开始打包应用程序（目录模式）...
echo    这可能需要几分钟时间，请耐心等待...
pyinstaller --clean 文档提取工作站_目录模式.spec
if errorlevel 1 (
    echo.
    echo ❌ 打包失败！
    echo    请检查错误信息并修复问题
    pause
    exit /b 1
)
echo    ✅ 打包完成
echo.

REM 步骤 4：创建桌面快捷方式
echo [4/4] 创建桌面快捷方式...
python create_desktop_shortcut.py
if errorlevel 1 (
    echo.
    echo ⚠️  快捷方式创建失败（可选步骤）
    echo    你可以手动创建快捷方式
)
echo.

echo ============================================================
echo ✅ 构建完成！
echo ============================================================
echo.
echo 📁 输出位置：
echo    build\文档提取工作站_目录模式\文档提取工作站.exe
echo.
echo 🚀 启动方式：
echo    1. 双击桌面快捷方式（如果创建成功）
echo    2. 或运行：build\文档提取工作站_目录模式\文档提取工作站.exe
echo.
echo 📦 分发说明：
echo    将整个 "文档提取工作站_目录模式" 文件夹打包分发
echo    用户解压后直接运行 文档提取工作站.exe 即可
echo.
pause
