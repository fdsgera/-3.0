@echo off
chcp 65001 >nul
title 企业级智能文档提取工作站 v3.0 - 目录模式打包

echo.
echo ============================================================
echo   企业级智能文档提取工作站 v3.0 - 目录模式打包
echo ============================================================
echo.
echo 此脚本将打包为【文件夹模式】，优势：
echo   ✅ 启动速度快（无需解压）
echo   ✅ 便于调试和查看依赖
echo   ✅ 配置文件保存在程序目录
echo   ✅ 文件结构清晰
echo.
echo 请确保已安装：
echo   - Python 3.8+
echo   - PyInstaller (pip install pyinstaller)
echo.
pause

echo.
echo [步骤 1/3] 清理旧的构建文件...
echo.

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo ✓ 清理完成
echo.
echo [步骤 2/3] 使用 PyInstaller 打包（目录模式）...
echo.

pyinstaller 文档提取工作站_目录模式.spec --clean

if %errorlevel% equ 0 (
    echo.
    echo ✓ PyInstaller 打包成功
    echo.
    echo [步骤 3/3] 验证输出...
    echo.
    
    if exist "dist\文档提取工作站\文档提取工作站.exe" (
        echo ✓ 找到主程序：dist\文档提取工作站\文档提取工作站.exe
        
        echo.
        echo ============================================================
        echo   打包成功！
        echo ============================================================
        echo.
        echo 输出目录：dist\文档提取工作站\
        echo.
        echo 目录结构：
        echo   dist\文档提取工作站\
        echo   ├── 文档提取工作站.exe    # 主程序
        echo   ├── _internal\              # 依赖库文件夹
        echo   │   ├── python310.dll
        echo   │   ├── PyQt6\
        echo   │   ├── anthropic\
        echo   │   └── ... (其他依赖)
        echo   ├── config.json             # 配置文件（首次运行后生成）
        echo   └── extraction_results.json # 提取结果（运行后生成）
        echo.
        echo 💡 提示：
        echo   1. 可以直接运行 dist\文档提取工作站\文档提取工作站.exe
        echo   2. 配置文件会保存在程序所在目录
        echo   3. 整个文件夹可以复制到其他电脑使用
        echo   4. 如需分发，可以将整个文件夹打包成 .zip
        echo.
    ) else (
        echo ✗ 未找到主程序文件
        echo 请检查打包过程中的错误信息
    )
) else (
    echo.
    echo ============================================================
    echo   打包失败！
    echo ============================================================
    echo.
    echo 请检查错误信息并修复问题后重试。
    echo.
    echo 常见问题：
    echo   1. 确保已安装所有依赖：pip install -r requirements.txt
    echo   2. 确保 .spec 文件中的 hiddenimports 包含所有本地模块
    echo   3. 尝试删除 build 和 dist 文件夹后重新打包
    echo.
)

pause
