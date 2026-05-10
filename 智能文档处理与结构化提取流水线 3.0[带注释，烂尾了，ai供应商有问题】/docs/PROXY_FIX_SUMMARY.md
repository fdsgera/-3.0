# 代理问题修复说明

## 问题描述

用户在使用本地代理软件（Clash、V2Ray 等）时，程序报错：

```
❌ 测试发票.txt 提取失败: LLM 提取失败: Your request was blocked.
```

同时伴随大量网络超时日志。

## 根本原因

Python 的 `anthropic` 库在 Windows 环境下，默认不会自动使用系统代理设置，导致 API 请求无法通过代理转发，被服务器阻止。

## 解决方案

### 1. 代码层面修复

#### 修改文件：[`src/implementations/extractors.py`](../src/implementations/extractors.py)

**修改内容**：
- 添加 `httpx` 导入
- 在 `AnthropicHaikuExtractor.__init__()` 中添加 `proxy` 和 `use_system_proxy` 参数
- 创建支持代理的 `httpx.AsyncClient`
- 将自定义 HTTP 客户端传递给 `AsyncAnthropic`

**关键代码**：
```python
import httpx

# 配置代理设置
http_client = None
if proxy or use_system_proxy:
    proxy_url = proxy or os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY")
    
    if proxy_url or use_system_proxy:
        http_client = httpx.AsyncClient(
            proxy=proxy_url if proxy_url else None,
            timeout=60.0,
            verify=True,
            trust_env=use_system_proxy  # 信任系统环境变量
        )

self.client = AsyncAnthropic(
    api_key=self.api_key,
    base_url=base_url if base_url else None,
    http_client=http_client
)
```

#### 修改文件：[`src/gui/extraction_thread.py`](../src/gui/extraction_thread.py)

**修改内容**：
- 在 `_build_pipeline()` 方法中，创建 extractor 时传递代理参数

**关键代码**：
```python
extractor = AnthropicHaikuExtractor(
    api_key=self.api_key,
    base_url=self.base_url,
    model=self.model_name,
    use_system_proxy=True,  # 启用系统代理支持
    proxy=None  # 自动从环境变量读取
)
```

### 2. 用户配置指南

#### 创建文档：[`docs/PROXY_CONFIGURATION_GUIDE.md`](../docs/PROXY_CONFIGURATION_GUIDE.md)

详细说明了：
- Windows/macOS/Linux 下如何设置代理环境变量
- 临时设置 vs 永久设置
- 如何查看和验证代理配置
- 常见问题排查

#### 更新文档：[`README.md`](../README.md)

在使用指南中添加了代理配置提示，并在常见问题部分添加了快速修复方案。

### 3. 辅助工具

#### 测试脚本：[`test_proxy_connection.py`](../test_proxy_connection.py)

功能：
- 检查环境变量是否设置
- 测试代理连接是否正常
- 测试 Anthropic API 是否可访问
- 提供详细的错误诊断

使用方法：
```bash
python test_proxy_connection.py
```

#### 快速启动脚本：[`setup_proxy_and_run.bat`](../setup_proxy_and_run.bat)

功能：
- 交互式设置代理端口
- 自动设置环境变量
- 运行连接测试
- 启动主程序

使用方法：
```bash
# 双击运行或命令行执行
setup_proxy_and_run.bat
```

## 使用指南

### 方法一：使用快速启动脚本（推荐）

1. 双击运行 `setup_proxy_and_run.bat`
2. 输入代理端口号（默认 7890）
3. 等待测试完成
4. 选择是否启动程序

### 方法二：手动设置环境变量

#### Windows CMD
```cmd
set HTTP_PROXY=http://127.0.0.1:7890
set HTTPS_PROXY=http://127.0.0.1:7890
python gui_main.py
```

#### Windows PowerShell
```powershell
$env:HTTP_PROXY="http://127.0.0.1:7890"
$env:HTTPS_PROXY="http://127.0.0.1:7890"
python gui_main.py
```

### 方法三：永久设置系统环境变量

1. 右键"此电脑" → "属性" → "高级系统设置"
2. 点击"环境变量"
3. 添加用户变量：
   - `HTTP_PROXY` = `http://127.0.0.1:7890`
   - `HTTPS_PROXY` = `http://127.0.0.1:7890`
4. 重启命令行或 IDE

## 验证修复

运行测试脚本：
```bash
python test_proxy_connection.py
```

如果看到以下输出，说明配置成功：
```
✅ 所有测试通过！
✅ 您的配置正确，可以正常使用程序
```

## 技术细节

### 代理支持实现原理

1. **环境变量读取**：通过 `os.getenv()` 读取 `HTTP_PROXY` 和 `HTTPS_PROXY`
2. **httpx 客户端**：创建支持代理的 `httpx.AsyncClient`
3. **trust_env 参数**：启用后自动信任系统环境变量中的代理设置
4. **依赖注入**：将自定义 HTTP 客户端注入到 `AsyncAnthropic` 中

### 兼容性

- ✅ Windows 10/11
- ✅ macOS
- ✅ Linux
- ✅ 支持 HTTP/HTTPS 代理
- ✅ 支持环境变量和程序参数两种配置方式
- ✅ 向后兼容（不使用代理时行为不变）

## 文件清单

### 修改的文件
1. [`src/implementations/extractors.py`](../src/implementations/extractors.py) - 添加代理支持
2. [`src/gui/extraction_thread.py`](../src/gui/extraction_thread.py) - 启用代理参数
3. [`README.md`](../README.md) - 添加代理配置说明

### 新增的文件
1. [`docs/PROXY_CONFIGURATION_GUIDE.md`](../docs/PROXY_CONFIGURATION_GUIDE.md) - 详细配置指南
2. [`test_proxy_connection.py`](../test_proxy_connection.py) - 连接测试工具
3. [`setup_proxy_and_run.bat`](../setup_proxy_and_run.bat) - 快速启动脚本
4. [`docs/PROXY_FIX_SUMMARY.md`](../docs/PROXY_FIX_SUMMARY.md) - 本文档

## 常见代理端口

| 代理软件 | 默认端口 |
|---------|---------|
| Clash | 7890 |
| V2Ray | 10809 |
| Shadowsocks | 1080 |
| Proxifier | 8888 |

## 后续优化建议

1. **GUI 集成**：在系统配置页面添加"代理设置"选项
2. **自动检测**：程序启动时自动检测并提示代理配置
3. **连接诊断**：在 GUI 中集成连接测试功能
4. **配置模板**：提供常见代理软件的配置模板

---

**修复日期**：2026-05-09  
**修复版本**：v3.0.1  
**影响范围**：所有使用本地代理的用户
