# 导入关系修复完全指南

## 🎯 核心问题

PyInstaller 打包后出现 `ImportError: cannot import name 'MainWindow' from 'gui' (unknown location)` 的根本原因：

1. **本地模块未被 PyInstaller 识别**
2. **导入路径不规范**
3. **包结构不清晰**

## ✅ 完整解决方案

### 1. 标准工程结构

```
项目根目录/
├── gui_main.py          # 主入口（绝对导入）
├── src/                 # 源代码包
│   ├── __init__.py     # 包初始化
│   ├── interfaces.py
│   ├── exceptions.py
│   ├── pipeline.py
│   ├── implementations/
│   │   ├── __init__.py
│   │   ├── readers.py
│   │   ├── extractors.py
│   │   └── notifiers.py
│   └── gui/
│       ├── __init__.py
│       ├── main_window.py
│       ├── config_manager.py
│       ├── extraction_thread.py
│       └── path_utils.py
```

### 2. 导入规则

#### 主入口文件 (gui_main.py)
```python
# ✅ 使用绝对导入
from src.gui import MainWindow
```

#### 包内模块 (src/gui/extraction_thread.py)
```python
# ✅ 使用相对导入从父包导入
from ..implementations import LocalDocumentReader, AnthropicHaikuExtractor
from ..pipeline import PipelineBuilder

# ✅ 使用相对导入从同级模块导入
from .config_manager import ConfigManager
```

#### 实现层模块 (src/implementations/readers.py)
```python
# ✅ 使用相对导入
from ..interfaces import IDocumentReader
from ..exceptions import DocumentReadError
```

### 3. __init__.py 标准写法

#### src/__init__.py
```python
from .interfaces import IDocumentReader, ILLMExtractor, INotifier
from .exceptions import DocumentReadError, ExtractionError
from .pipeline import ExtractionPipeline, PipelineBuilder

__all__ = [
    "IDocumentReader",
    "ILLMExtractor",
    "INotifier",
    "DocumentReadError",
    "ExtractionError",
    "ExtractionPipeline",
    "PipelineBuilder",
]
```

#### src/gui/__init__.py
```python
from .main_window import MainWindow
from .config_manager import ConfigManager
from .extraction_thread import ExtractionThread

__all__ = ["MainWindow", "ConfigManager", "ExtractionThread"]
```

#### src/implementations/__init__.py
```python
from .readers import LocalDocumentReader
from .extractors import AnthropicHaikuExtractor
from .notifiers import ConsoleNotifier

__all__ = ["LocalDocumentReader", "AnthropicHaikuExtractor", "ConsoleNotifier"]
```

### 4. PyInstaller 配置

在 `.spec` 文件中显式声明所有本地模块：

```python
hiddenimports=[
    # ============ 本地模块（关键！）============
    'src',
    'src.interfaces',
    'src.exceptions',
    'src.pipeline',
    'src.implementations',
    'src.implementations.readers',
    'src.implementations.extractors',
    'src.implementations.notifiers',
    'src.gui',
    'src.gui.main_window',
    'src.gui.config_manager',
    'src.gui.extraction_thread',
    'src.gui.path_utils',
    
    # ============ 第三方库 ============
    'anthropic',
    'PyQt6',
    # ...
]
```

## 🚫 常见错误

### 错误 1：混用绝对导入和相对导入
```python
# ❌ 错误
from gui import MainWindow  # 在包内使用绝对导入
from .gui import MainWindow  # 在主入口使用相对导入
```

### 错误 2：缺少 __init__.py
```python
# ❌ 目录结构缺少 __init__.py
src/
├── gui/
│   ├── main_window.py  # 缺少 __init__.py
```

### 错误 3：循环导入
```python
# ❌ module_a.py
from .module_b import ClassB

# ❌ module_b.py
from .module_a import ClassA  # 循环导入
```

## ✅ 验证方法

### 1. 开发环境测试
```bash
python gui_main.py
```

### 2. 打包测试
```bash
pyinstaller --onefile gui_main.py
dist\gui_main.exe
```

### 3. 导入测试
```python
# 在 Python 交互式环境中测试
from src.gui import MainWindow  # 应该成功
from src.implementations import LocalDocumentReader  # 应该成功
```

## 📝 总结

1. **使用标准包结构**：所有代码放在 `src/` 目录下
2. **主入口用绝对导入**：`from src.gui import MainWindow`
3. **包内用相对导入**：`from ..module import Class`
4. **所有目录都有 __init__.py**
5. **PyInstaller 显式声明本地模块**

遵循这些规则，可以完全避免 ImportError 问题！
