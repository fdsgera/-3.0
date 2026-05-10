# 可搜索下拉组件使用指南

## 概述

本文档说明了如何使用新实现的可搜索下拉组件（Searchable ComboBox），该组件已成功替换了原有的模型名称文本输入框。

## 功能特性

### 1. 模糊搜索
- 用户可以在下拉框中输入关键词进行实时过滤
- 支持大小写不敏感的模糊匹配
- 例如：输入 "sonnet" 可以过滤出所有包含该词的模型

### 2. 预设模型列表
组件预设了常用的 AI 模型列表，按推荐优先级排序：

#### Claude Haiku 系列（快速经济）
- `claude-3-haiku-20240307` ⭐ 默认推荐
- `claude-3-5-haiku-20241022`

#### Claude Sonnet 系列（平衡性能）
- `claude-3-5-sonnet-20241022`
- `claude-3-5-sonnet-20240620`
- `claude-3-sonnet-20240229`
- `claude-3-7-sonnet-20250219`
- `claude-sonnet-4-6`

#### Claude Opus 系列（最强性能）
- `claude-3-opus-20240229`

#### 其他模型
- Claude 旧版本（claude-2.1, claude-2.0 等）
- OpenAI GPT 系列
- Google Gemini 系列

### 3. 动态 API 获取（可选）
- 点击"🔄 刷新"按钮可从中转平台动态获取可用模型列表
- 需要先配置 API Key 和 Base URL
- 自动调用 `/v1/models` 接口获取模型列表
- 兼容 OpenAI API 格式

### 4. 暗色主题适配
- 组件样式完全适配应用的暗色主题
- 悬停和选中状态有明显的视觉反馈
- 下拉列表项有合适的内边距和高度

## 技术实现

### 核心文件

#### 1. `src/gui/searchable_combobox.py`
自定义的可搜索下拉组件类：
```python
class SearchableComboBox(QComboBox):
    """
    可搜索的下拉框组件
    支持：
    1. 输入时实时过滤
    2. 模糊匹配
    3. 保留原始选项列表
    """
```

**主要方法：**
- `add_items(items: List[str])` - 批量添加选项
- `add_item(item: str)` - 添加单个选项
- `get_current_text()` - 获取当前文本
- `set_current_text(text: str)` - 设置当前文本
- `clear_items()` - 清空所有选项
- `on_text_edited(text: str)` - 文本编辑时的过滤回调

#### 2. `src/gui/model_presets.py`
模型预设列表配置：
```python
# 获取所有预设模型
models = get_all_models()

# 获取默认推荐模型
default_model = get_default_model()

# 搜索模型
results = search_models("sonnet")
```

#### 3. `src/gui/main_window.py`
主窗口集成：
- 导入新组件和模型预设
- 在设置标签页中创建可搜索下拉组件
- 实现 `refresh_model_list()` 方法用于动态获取模型

### 关键代码片段

#### 创建组件
```python
# 创建可搜索下拉组件
self.model_name_input = SearchableComboBox()
self.model_name_input.setMinimumHeight(35)

# 加载预设模型列表
self.model_name_input.add_items(get_all_models())
```

#### 获取和设置值
```python
# 获取当前选中的模型
model_name = self.model_name_input.get_current_text()

# 设置模型（自动匹配或直接输入）
self.model_name_input.set_current_text("claude-3-haiku-20240307")
```

#### 动态刷新模型列表
```python
def refresh_model_list(self):
    """从 API 服务端动态获取可用模型列表"""
    # 1. 验证配置
    # 2. 构建 API 请求
    # 3. 解析响应
    # 4. 更新下拉列表
```

## 使用方法

### 基本使用

1. **选择预设模型**
   - 点击下拉框，从列表中选择一个预设模型
   - 推荐使用 `claude-3-haiku-20240307`（快速且经济）

2. **搜索模型**
   - 在下拉框中输入关键词（如 "sonnet"）
   - 列表会自动过滤显示匹配的模型
   - 选择需要的模型

3. **手动输入**
   - 可以直接输入任何模型 ID
   - 软件不做校验，由 API 服务端决定是否支持

### 高级功能

#### 从 API 动态获取模型列表

1. 确保已配置 API Key 和 Base URL
2. 点击模型名称输入框右侧的"🔄 刷新"按钮
3. 系统会自动请求 `{base_url}/models` 接口
4. 成功后下拉列表会更新为 API 返回的模型列表

**注意事项：**
- 需要中转平台支持 `/v1/models` 接口
- 需要安装 `requests` 库（通常已包含在 requirements.txt 中）
- 刷新失败不会影响预设列表的使用

## 样式定制

组件使用了完整的 QSS 样式表，可以根据需要调整：

```python
self.model_name_input.setStyleSheet("""
    QComboBox {
        background-color: #2d2d2d;  /* 背景色 */
        color: #ffffff;              /* 文字颜色 */
        border: 1px solid #3c3c3c;  /* 边框 */
        border-radius: 4px;          /* 圆角 */
        padding: 5px 10px;           /* 内边距 */
    }
    QComboBox:hover {
        border: 1px solid #0078d4;  /* 悬停时边框颜色 */
    }
    /* ... 更多样式 ... */
""")
```

## 扩展开发

### 添加新的模型分类

在 `src/gui/model_presets.py` 中添加：

```python
# 添加新的模型列表
NEW_MODELS: List[str] = [
    "new-model-1",
    "new-model-2",
]

# 更新分类信息
MODEL_CATEGORIES["新分类名称"] = NEW_MODELS
```

### 自定义过滤逻辑

修改 `SearchableComboBox.on_text_edited()` 方法：

```python
def on_text_edited(self, text: str):
    # 自定义过滤逻辑
    # 例如：支持正则表达式、权重排序等
    self.proxy_model.setFilterFixedString(text)
    if text:
        self.showPopup()
```

### 添加模型描述提示

可以扩展组件显示每个模型的描述信息：

```python
from .model_presets import get_model_description

# 在添加项时设置工具提示
for model in models:
    item = QStandardItem(model)
    item.setToolTip(get_model_description(model))
    self.source_model.appendRow(item)
```

## 常见问题

### Q1: 下拉列表为空？
**A:** 检查是否正确导入了 `model_presets` 模块，确保 `get_all_models()` 返回了模型列表。

### Q2: 搜索不工作？
**A:** 确保 `QSortFilterProxyModel` 正确设置了过滤模式和大小写敏感性。

### Q3: 刷新按钮无响应？
**A:** 检查：
1. 是否配置了 API Key 和 Base URL
2. 网络连接是否正常
3. 中转平台是否支持 `/v1/models` 接口
4. 是否安装了 `requests` 库

### Q4: 样式显示异常？
**A:** 确保 QSS 样式表语法正确，特别注意选择器和属性名称。

## 性能优化建议

1. **大量模型时的性能**
   - 当模型列表超过 100 个时，考虑使用虚拟列表
   - 可以实现分页加载或懒加载

2. **API 请求优化**
   - 添加缓存机制，避免频繁请求
   - 实现后台线程请求，避免阻塞 UI

3. **搜索优化**
   - 对于复杂搜索，可以添加防抖（debounce）机制
   - 实现搜索历史记录功能

## 版本历史

### v1.0 (2026-05-08)
- ✅ 实现基础的可搜索下拉组件
- ✅ 预设常用 Claude 模型列表
- ✅ 集成到主窗口设置页面
- ✅ 添加动态 API 获取模型功能
- ✅ 适配暗色主题样式

## 相关文档

- [PyQt6 官方文档](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [QComboBox 文档](https://doc.qt.io/qt-6/qcombobox.html)
- [QSortFilterProxyModel 文档](https://doc.qt.io/qt-6/qsortfilterproxymodel.html)

## 贡献

如有改进建议或发现问题，欢迎提交 Issue 或 Pull Request。
