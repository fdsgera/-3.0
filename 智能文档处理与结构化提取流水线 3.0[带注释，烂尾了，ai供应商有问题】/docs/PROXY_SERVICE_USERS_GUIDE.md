# 中转服务用户必读

## 问题现象

如果您使用的是 API 中转服务（如 `https://vibecd.cc/v1`），可能会遇到以下错误：

```
❌ 测试发票.txt 提取失败: LLM 提取失败: Your request was blocked.
```

或者看到网络日志：

```
[TCP] dial DIRECT --> 183.239.200.162:443 error: connect failed: i/o timeout
```

## 根本原因分析

### 情况 A：中转服务可直连（少数）

**中转服务通常不需要本地代理！**

- ❌ **错误做法**：程序通过本地代理访问中转服务
- ✅ **正确做法**：程序直连中转服务

### 情况 B：中转服务需要代理（多数，如 vibecd.cc）

**某些中转服务的 IP 在国内无法直接访问，必须通过代理！**

如果看到 `dial DIRECT --> xxx.xxx.xxx.xxx:443 error: i/o timeout`，说明：
1. 程序尝试直连中转服务
2. 但中转服务的 IP 被墙，连接超时
3. **需要通过本地代理访问中转服务**

## 解决方案

### 方案 1：使用快速启动脚本（推荐）⭐

双击运行 [`run_with_proxy_for_relay.bat`](../run_with_proxy_for_relay.bat)

脚本会自动：
1. 设置代理环境变量
2. 设置 `FORCE_PROXY=1`（强制对中转服务也使用代理）
3. 启动程序

### 方案 2：手动设置环境变量

```cmd
# Windows CMD（将 7890 替换为您的代理端口）
set HTTP_PROXY=http://127.0.0.1:7890
set HTTPS_PROXY=http://127.0.0.1:7890
set FORCE_PROXY=1

# 然后运行程序
python gui_main.py
```

### 方案 3：PowerShell

```powershell
$env:HTTP_PROXY="http://127.0.0.1:7890"
$env:HTTPS_PROXY="http://127.0.0.1:7890"
$env:FORCE_PROXY="1"

python gui_main.py
```

### v3.0.1 智能代理策略

程序现在支持 `FORCE_PROXY` 环境变量：

```python
# 在 src/implementations/extractors.py 中
force_proxy = os.getenv("FORCE_PROXY", "0") == "1"

if force_proxy:
    # 强制使用代理（即使是中转服务）
    http_client = httpx.AsyncClient(
        proxy=proxy_url,
        trust_env=True
    )
elif base_url:
    # 使用中转服务且未强制代理：直连
    http_client = httpx.AsyncClient(
        trust_env=False
    )
```

### 配置示例

#### 场景 1：使用中转服务（推荐）

```json
{
  "api_key": "sk-xxx",
  "base_url": "https://vibecd.cc/v1",
  "model_name": "claude-sonnet-4-6"
}
```

**行为**：程序自动直连中转服务，**不走本地代理**

#### 场景 2：使用官方 API

```json
{
  "api_key": "sk-ant-api03-xxx",
  "base_url": "",
  "model_name": "claude-3-haiku-20240307"
}
```

**行为**：程序自动使用系统代理（如果设置了 `HTTP_PROXY` 环境变量）

## 验证修复

### 判断您的中转服务类型

#### 测试 1：尝试直连

```bash
# 不设置任何环境变量，直接运行
python gui_main.py
```

- ✅ **如果成功**：您的中转服务可直连，无需代理
- ❌ **如果超时**：继续测试 2

#### 测试 2：使用代理

```bash
# 双击运行
run_with_proxy_for_relay.bat
```

- ✅ **如果成功**：您的中转服务需要代理（如 vibecd.cc）
- ❌ **如果仍失败**：检查代理软件和 API Key

### 方法 2：检查网络连接

```bash
# 测试中转服务是否可访问
curl https://vibecd.cc/v1

# 应该返回类似：
# {"error": "Not Found"} 或其他响应（说明服务可访问）
```

## 常见问题

### Q1: 我使用中转服务，还需要开启本地代理软件吗？

**A**: 取决于您的中转服务！

- **情况 A**：中转服务可直连（如国内服务器）
  - ✅ 不需要代理，直接运行程序
  
- **情况 B**：中转服务需要代理（如 vibecd.cc）
  - ✅ 需要开启代理软件
  - ✅ 设置 `FORCE_PROXY=1`
  - ✅ 使用 `run_with_proxy_for_relay.bat` 启动

### Q2: 如何判断我的中转服务是否需要代理？

**A**: 看错误日志：

- **直连超时**：`dial DIRECT --> xxx:443 error: i/o timeout`
  - 说明需要代理
  - 使用 `run_with_proxy_for_relay.bat`
  
- **请求被阻止**：`Your request was blocked`（无超时日志）
  - 可能是双重代理问题
  - 尝试直连（不设置代理）

### Q3: 如何判断我用的是中转服务还是官方 API？

**A**: 查看您的 `base_url` 配置：

- **中转服务**：`base_url` 不为空，如 `https://vibecd.cc/v1`
- **官方 API**：`base_url` 为空或 `https://api.anthropic.com`

### Q4: 程序如何判断是否使用代理？

**A**: 判断逻辑（v3.0.1）：

```
if FORCE_PROXY=1:
    强制使用代理（即使是中转服务）
elif base_url 不为空:
    直连中转服务（不使用代理）
else:
    使用系统代理（如果设置了 HTTP_PROXY）
```

### Q5: FORCE_PROXY 环境变量是什么？

**A**: 这是 v3.0.1 新增的控制开关：

- `FORCE_PROXY=1`：强制对所有请求使用代理（包括中转服务）
- `FORCE_PROXY=0` 或未设置：智能判断（中转服务直连，官方 API 用代理）

**使用场景**：当您的中转服务 IP 被墙，必须通过代理访问时。

## 技术细节

### 修改的文件

1. [`src/implementations/extractors.py`](../src/implementations/extractors.py) - 第 40-70 行
   - 添加智能代理判断逻辑
   - 中转服务时设置 `trust_env=False`

2. [`src/gui/extraction_thread.py`](../src/gui/extraction_thread.py) - 第 175-200 行
   - 简化 extractor 初始化
   - 移除手动代理参数（自动判断）

### 关键参数说明

| 参数 | 作用 | 中转服务 | 官方 API |
|------|------|---------|---------|
| `trust_env` | 是否信任系统环境变量中的代理设置 | `False` | `True` |
| `proxy` | 显式指定代理地址 | `None` | 从环境变量读取 |
| `timeout` | 请求超时时间 | 60s | 60s |

## 网络拓扑对比

### 使用中转服务（正确）

```
您的程序 ──直连──> 中转服务 ──> 官方 API
```

### 使用中转服务 + 本地代理（错误，已修复）

```
您的程序 ──> 本地代理 ──> 中转服务 ──> 官方 API
         ❌ 多余的一跳，容易被拦截
```

### 使用官方 API + 本地代理

```
您的程序 ──> 本地代理 ──> 官方 API
         ✅ 必要的代理
```

## 快速诊断流程

```
开始
  ↓
使用中转服务？
  ├─ 否 → 查看《代理配置指南》
  └─ 是 ↓
       尝试直连（python gui_main.py）
         ├─ 成功 ✅ → 完成
         └─ 失败 ↓
              看到 "i/o timeout" 日志？
                ├─ 是 → 使用 run_with_proxy_for_relay.bat ✅
                └─ 否 → 检查 API Key 和网络
```

## 立即测试

### 步骤 1：确认代理软件运行

确保 Clash/V2Ray 等代理软件正在运行

### 步骤 2：使用启动脚本

双击运行 [`run_with_proxy_for_relay.bat`](../run_with_proxy_for_relay.bat)

### 步骤 3：输入代理端口

按提示输入代理端口号（默认 7890）

### 步骤 4：验证结果

添加测试文档并提取，应该看到：

```
✅ 测试发票.txt 提取成功
🎉 任务完成！成功: 1, 失败: 0
```

## 如果仍然失败

请提供以下信息以便诊断：

1. **完整的错误日志**（包括网络警告）
2. **中转服务地址**（base_url）
3. **代理软件名称和端口**
4. **测试结果**：
   ```bash
   # 测试代理连接
   curl -x http://127.0.0.1:7890 https://vibecd.cc/v1
   ```

---

**更新日期**：2026-05-09  
**版本**：v3.0.1  
**适用场景**：使用 API 中转服务的用户
