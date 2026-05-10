# 代理配置指南

## 问题描述

如果您在使用本地代理软件（如 Clash、V2Ray 等）时遇到以下错误：

```
❌ 测试发票.txt 提取失败: LLM 提取失败: Your request was blocked.
```

这通常是因为 Python 程序没有正确使用系统代理设置。

---

## 解决方案

### 方案一：设置系统环境变量（推荐）

#### Windows 系统

1. **临时设置（仅当前命令行窗口有效）**

   打开 CMD 或 PowerShell，执行：

   ```cmd
   # CMD
   set HTTP_PROXY=http://127.0.0.1:7890
   set HTTPS_PROXY=http://127.0.0.1:7890
   
   # PowerShell
   $env:HTTP_PROXY="http://127.0.0.1:7890"
   $env:HTTPS_PROXY="http://127.0.0.1:7890"
   ```

   > ⚠️ **注意**：将 `7890` 替换为您的代理软件实际使用的端口号
   > - Clash 默认端口：7890
   > - V2Ray 默认端口：10809
   > - 查看方法：打开代理软件设置，查看 HTTP 代理端口

2. **永久设置（系统级环境变量）**

   - 右键"此电脑" → "属性" → "高级系统设置"
   - 点击"环境变量"
   - 在"用户变量"或"系统变量"中点击"新建"
   - 添加以下变量：
     - 变量名：`HTTP_PROXY`，变量值：`http://127.0.0.1:7890`
     - 变量名：`HTTPS_PROXY`，变量值：`http://127.0.0.1:7890`
   - 点击"确定"保存
   - **重启命令行窗口或 IDE** 使环境变量生效

#### macOS / Linux 系统

在 `~/.bashrc` 或 `~/.zshrc` 中添加：

```bash
export HTTP_PROXY="http://127.0.0.1:7890"
export HTTPS_PROXY="http://127.0.0.1:7890"
```

然后执行 `source ~/.bashrc` 或 `source ~/.zshrc` 使其生效。

---

### 方案二：检查代理软件设置

1. **确认代理软件正在运行**
   - 检查系统托盘中的代理软件图标
   - 确认代理模式为"全局模式"或"规则模式"

2. **确认代理端口号**
   - 打开代理软件设置
   - 查看 HTTP 代理端口（通常是 7890 或 10809）
   - 确保防火墙没有阻止该端口

3. **测试代理连接**

   在命令行中执行：

   ```cmd
   # Windows CMD
   curl -x http://127.0.0.1:7890 https://www.google.com
   
   # PowerShell
   curl -Proxy http://127.0.0.1:7890 https://www.google.com
   ```

   如果返回 HTML 内容，说明代理工作正常。

---

### 方案三：禁用代理（不推荐）

如果您的网络环境可以直接访问 API 服务器，可以禁用代理：

1. 关闭代理软件
2. 清除环境变量：

   ```cmd
   # CMD
   set HTTP_PROXY=
   set HTTPS_PROXY=
   
   # PowerShell
   Remove-Item Env:HTTP_PROXY
   Remove-Item Env:HTTPS_PROXY
   ```

---

## 验证配置

配置完成后，重新运行程序：

```bash
python gui_main.py
```

如果配置正确，您应该能看到：

```
🚀 开始处理 1 个文档
📄 正在处理: 测试发票.txt
✅ 测试发票.txt 提取成功
🎉 任务完成！成功: 1, 失败: 0
```

---

## 常见问题

### Q1: 设置了环境变量但仍然报错？

**A**: 确保在设置环境变量后重启了命令行窗口或 IDE。环境变量的修改需要重启才能生效。

### Q2: 如何查看当前的环境变量？

**A**: 在命令行中执行：

```cmd
# Windows CMD
echo %HTTP_PROXY%
echo %HTTPS_PROXY%

# PowerShell
$env:HTTP_PROXY
$env:HTTPS_PROXY

# macOS/Linux
echo $HTTP_PROXY
echo $HTTPS_PROXY
```

### Q3: 代理软件端口号不是 7890 怎么办？

**A**: 打开代理软件设置，查看实际的 HTTP 代理端口号，然后在环境变量中使用正确的端口号。

### Q4: 使用 Socks5 代理怎么办？

**A**: 如果您的代理软件只提供 Socks5 代理（如某些 V2Ray 配置），需要：

1. 在代理软件中启用 HTTP 代理转换功能
2. 或者使用 `privoxy` 等工具将 Socks5 转换为 HTTP 代理

### Q5: 公司网络环境需要认证代理？

**A**: 如果代理需要用户名和密码，格式为：

```
http://username:password@127.0.0.1:7890
```

---

## 技术说明

本程序使用 `httpx` 库进行 HTTP 请求，支持以下代理配置方式：

1. **环境变量**：`HTTP_PROXY` 和 `HTTPS_PROXY`
2. **程序参数**：在创建 `AnthropicHaikuExtractor` 时传入 `proxy` 参数
3. **系统代理**：通过 `trust_env=True` 自动读取系统代理设置

代码实现位于 [`src/implementations/extractors.py`](../src/implementations/extractors.py) 的第 40-60 行。

---

## 联系支持

如果以上方案都无法解决问题，请提供以下信息：

1. 操作系统版本
2. 代理软件名称和版本
3. 代理端口号
4. 完整的错误日志
5. 环境变量设置截图

---

**最后更新**: 2026-05-09
