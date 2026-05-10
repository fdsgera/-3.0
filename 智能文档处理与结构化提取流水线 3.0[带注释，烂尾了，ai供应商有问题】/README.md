# 企业级智能文档提取工作站 v3.0

> **基于 LLM 的结构化数据提取系统 - 目录模式打包版本**  
> **技术栈**：Python + PyQt6 + Claude API + asyncio  
> **打包方式**：PyInstaller 目录模式（快速启动，便于调试）

---

## 📋 版本说明

### v3.0 新特性

1. **目录模式打包**：放弃单文件 `.exe`，改用文件夹模式
   - ✅ 启动速度快（无需解压到临时目录）
   - ✅ 配置文件保存在程序目录（持久化）
   - ✅ 便于查看和调试依赖库
   - ✅ 文件结构清晰

2. **模型名称自定义**：
   - ✅ 在 UI 中添加"模型名称"输入框
   - ✅ 支持任意模型 ID（不做校验）
   - ✅ 配置持久化保存

3. **完整的导入修复**：
   - ✅ 所有模块使用标准相对导入
   - ✅ 主入口使用绝对导入
   - ✅ 无 ImportError

---

## 🚀 快速开始

### 开发环境运行

```bash
cd "C:\ai\智能文档处理与结构化提取流水线 3.0"
pip install -r requirements.txt
python gui_main.py
```

### 打包为可分发程序

```bash
# 双击运行批处理文件
build_directory.bat

# 或命令行运行
pyinstaller 文档提取工作站_目录模式.spec --clean
```

### 打包后的目录结构

```
dist/文档提取工作站/
├── 文档提取工作站.exe        # 主程序（双击运行）
├── _internal/                  # 依赖库文件夹
│   ├── python310.dll
│   ├── PyQt6/
│   ├── anthropic/
│   ├── aiohttp/
│   └── ... (其他依赖)
├── config.json                 # 配置文件（首次运行后生成）
└── extraction_results.json    # 提取结果（运行后生成）
```

---

## 🎯 使用指南

### 1. 配置 API

打开应用后，切换到【系统配置】页面：

1. **Anthropic API Key**：填入你的 API 密钥
2. **API Base URL**（可选）：如使用中转服务，填入代理地址
3. **模型名称**：填入要使用的模型 ID
   - 官方模型：`claude-3-haiku-20240307`、`claude-3-5-sonnet-20241022`
   - 中转模型：任何中转平台支持的模型 ID
4. 点击【保存并验证连接】

> ⚠️ **重要提示**：
> - **使用中转服务**：无需配置代理，程序会自动直连中转服务。详见 [中转服务用户指南](docs/PROXY_SERVICE_USERS_GUIDE.md)
> - **使用官方 API**：如需代理，请配置环境变量。详见 [代理配置指南](docs/PROXY_CONFIGURATION_GUIDE.md)

### 2. 添加文档

切换到【任务处理】页面：

1. 点击【添加文件】或【添加文件夹】
2. 选择要处理的 PDF/Word/TXT 文档
3. 文件会显示在列表中

### 3. 开始提取

1. 点击【开始提取】按钮
2. 实时查看处理进度和日志
3. 提取完成后，结果保存在 `extraction_results.json`

---

## 📦 目录模式 vs 单文件模式

| 特性 | 目录模式 | 单文件模式 |
|------|---------|-----------|
| **启动速度** | ⚡ 快（直接运行） | 🐌 慢（需解压到临时目录） |
| **配置持久化** | ✅ 保存在程序目录 | ⚠️ 需特殊处理 |
| **文件大小** | 📁 100-150 MB（未压缩） | 📄 80-120 MB（压缩） |
| **调试难度** | ✅ 容易（可查看依赖） | ❌ 困难（打包在一起） |
| **分发方式** | 打包整个文件夹 | 单个 .exe 文件 |
| **适用场景** | 企业内部、频繁使用 | 快速分发、临时使用 |

**推荐**：v3.0 使用目录模式，更适合企业级应用。

---

## 🔧 技术架构

### 标准工程结构

```
智能文档处理与结构化提取流水线 3.0/
├── gui_main.py                    # GUI 主入口
├── requirements.txt               # 依赖清单
├── 文档提取工作站_目录模式.spec  # PyInstaller 配置
├── build_directory.bat            # 一键打包脚本
│
├── src/                           # 源代码包
│   ├── __init__.py
│   ├── interfaces.py             # 接口定义
│   ├── exceptions.py             # 自定义异常
│   ├── pipeline.py               # 核心业务编排
│   │
│   ├── implementations/          # 具体实现层
│   │   ├── __init__.py
│   │   ├── readers.py           # 文档读取器
│   │   ├── extractors.py        # LLM 提取器
│   │   └── notifiers.py         # 通知器
│   │
│   └── gui/                      # GUI 模块
│       ├── __init__.py
│       ├── main_window.py       # 主窗口
│       ├── config_manager.py    # 配置管理
│       ├── extraction_thread.py # 异步任务线程
│       └── path_utils.py        # 路径工具
│
└── docs/                         # 文档目录
```

### 导入关系

- **主入口**：`from src.gui import MainWindow`（绝对导入）
- **包内模块**：`from ..implementations import Class`（相对导入）
- **所有目录**：都包含 `__init__.py`

---

## 🎨 新功能：模型名称自定义

### UI 界面

在【系统配置】页面新增了"模型名称 (Model)"输入框：

```
┌─────────────────────────────────────┐
│ 🔑 API 配置                         │
├─────────────────────────────────────┤
│ Anthropic API Key:                  │
│ [sk-ant-xxx...] [👁️ 显示]          │
│                                      │
│ API Base URL (可选):                │
│ [https://your-proxy.com/v1]         │
│                                      │
│ 模型名称 (Model):                   │
│ [claude-3-haiku-20240307]           │
│ 💡 可以填入任何模型 ID，软件不做校验 │
│                                      │
│ [💾 保存并验证连接]                 │
└─────────────────────────────────────┘
```

### 配置示例

**使用官方 API**
```json
{
  "api_key": "sk-ant-api03-xxx",
  "base_url": "",
  "model_name": "claude-3-haiku-20240307"
}
```

**使用中转服务**
```json
{
  "api_key": "sk-xxx",
  "base_url": "https://api.your-proxy.com/v1",
  "model_name": "custom-model-id"
}
```

---

## 📝 打包说明

### 使用 .spec 文件打包

```bash
pyinstaller 文档提取工作站_目录模式.spec --clean
```

### 关键配置

1. **exclude_binaries=True**：启用目录模式
2. **COLLECT**：收集所有文件到目录
3. **hiddenimports**：显式声明所有本地模块

### 分发方式

1. 将整个 `dist/文档提取工作站/` 文件夹打包成 `.zip`
2. 发送给用户
3. 用户解压后，双击 `文档提取工作站.exe` 即可运行

---

## 🔒 配置文件位置

### 开发环境
- 配置文件：项目根目录的 `config.json`

### 打包后
- 配置文件：`dist/文档提取工作站/config.json`
- 提取结果：`dist/文档提取工作站/extraction_results.json`

**优势**：配置文件和程序在同一目录，便于管理和备份。

---

## 🎉 版本对比

| 版本 | 打包方式 | 启动速度 | 配置持久化 | 适用场景 |
|------|---------|---------|-----------|---------|
| v1.0 | 单文件 | 慢 | ⚠️ 需特殊处理 | 快速分发 |
| v2.0 | 单文件 | 慢 | ✅ 已修复 | 标准工程结构 |
| **v3.0** | **目录** | **快** | **✅ 完美** | **企业级应用** |

---

## ⚠️ 常见问题

### 问题：提取失败，提示 "Your request was blocked"

**根据您的配置类型，解决方案不同：**

#### 情况 1：使用中转服务（base_url 不为空）

**原因**：中转服务不需要本地代理，程序应该直连。

**解决方案**（v3.0.1 已自动修复）：
1. **关闭本地代理软件**（Clash/V2Ray）
2. **直接运行程序**：
   ```bash
   python gui_main.py
   ```
3. 详细说明：[**中转服务用户指南**](docs/PROXY_SERVICE_USERS_GUIDE.md)

#### 情况 2：使用官方 API（base_url 为空）

**原因**：访问官方 API 需要代理，但未正确配置。

**解决方案**：
1. **快速修复**（临时）：
   ```cmd
   # Windows CMD（将 7890 替换为您的代理端口）
   set HTTP_PROXY=http://127.0.0.1:7890
   set HTTPS_PROXY=http://127.0.0.1:7890
   python gui_main.py
   ```

2. **永久修复**：设置系统环境变量
   - 详细步骤：[**代理配置指南**](docs/PROXY_CONFIGURATION_GUIDE.md)

### 问题：如何查看我的代理端口号？

打开代理软件设置，查看 HTTP 代理端口：
- Clash 默认：7890
- V2Ray 默认：10809
- 其他软件：查看设置中的"端口"或"Port"配置

---

## 📞 技术支持

如有问题，请查看项目文档或联系开发团队。

**相关文档**：
- [中转服务用户指南](docs/PROXY_SERVICE_USERS_GUIDE.md) ⭐ 推荐先看
- [代理配置指南](docs/PROXY_CONFIGURATION_GUIDE.md)
- [可搜索下拉框使用指南](docs/SEARCHABLE_COMBOBOX_GUIDE.md)

**版本**：v3.0.1
**最后更新**：2026-05-09
**打包方式**：PyInstaller 目录模式
**重要更新**：智能代理策略 - 自动判断是否需要使用本地代理
