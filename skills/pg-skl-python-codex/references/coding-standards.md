# Python 编码规范

> 本规范源自 PANGGOU 体系，定义 Python 代码的编写标准。

## 1. 版本和编码要求

### 1.1 Python 版本
**强制**：Python >= 3.12

| 要求     | 标准                            |
| :----- | :---------------------------- |
| **语言** | Python >= 3.12                |
| **格式** | 仅 `.py` 文件                    |
| **头部** | 必须包含 `#!/usr/bin/env python3` |

### 1.2 文件编码（强制）
**必须使用 UTF-8 without BOM 编码**

| 编码类型 | 状态 | 说明 |
|---------|------|------|
| **UTF-8 without BOM** | ✅ 正确 | PANGGOU 强制要求 |
| UTF-8 with BOM | ❌ 禁止 | Windows 某些工具会产生 BOM |
| GBK | ❌ 禁止 | 中文 Windows 默认编码 |
| 其他编码 | ❌ 禁止 | 必须使用 UTF-8 |

**验证方法**：
```bash
# 使用 Python 检查
python -c "
with open('your_file.py', 'rb') as f:
    first_bytes = f.read(3)
    if first_bytes == b'\\xef\\xbb\\xbf':
        print('❌ UTF-8 with BOM')
    else:
        print('✅ UTF-8 without BOM or other')
"

# 使用 VS Code
# 点击右下角编码 → 选择 "通过编码保存" → 选择 "UTF-8"

# 使用 Notepad++
# 编码 → 转为 UTF-8（无 BOM 编码）
```

### 1.3 文件命名规范（强制）
**Python 脚本必须使用 snake_case 命名**

| 命名类型 | 正确示例 | 错误示例 |
|---------|---------|---------|
| **Python 脚本文件** | `memory_create.py` | `MemoryCreate.py` / `memoryCreate.py` / `memory-create.py` |
| 函数名 | `get_user()` | `GetUser()` / `getUser()` |
| 类名 | `UserManager` | `user_manager` / `userManager` |
| 变量名 | `user_name` | `userName` / `UserName` |
| 常量名 | `MAX_RETRIES` | `max_retries` / `maxRetries` |

**snake_case 规则**：
- 所有单词小写
- 单词之间用下划线 `_` 分隔
- 示例：`memory_create`、`user_query`、`data_backup`

**禁止**：
- ❌ PascalCase（如 `MemoryCreate.py`）
- ❌ camelCase（如 `memoryCreate.py`）
- ❌ kebab-case（如 `memory-create.py`）

## 2. 文件结构

每个 Python 文件必须包含：
1. Shebang 行：`#!/usr/bin/env python3`
2. 编码声明：`# -*- coding: utf-8 -*-`（可选，UTF-8 为默认）
3. 模块文档字符串
4. 导入语句
5. 常量和变量定义
6. 函数和类定义

```python
#!/usr/bin/env python3
"""
模块名称：功能描述
文件编码：UTF-8 without BOM
文件命名：snake_case（如 memory_create.py）
"""

import sys
from typing import Optional


def main() -> int:
    """主函数入口。"""
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## 3. 命名规则

| 类型           | 命名风格      | 示例                      |
| :----------- | :-------- | :---------------------- |
| 模块/文件名     | **snake_case** | **`memory_create.py`**      |
| 函数           | snake_case | `def get_user()`       |
| 类名           | PascalCase | `class UserManager`    |
| 常量           | UPPER_SNAKE_CASE | `MAX_RETRIES = 3` |
| 变量           | snake_case | `user_name = "test"`    |
| 类型别名        | PascalCase | `UserDict = dict[str, User]` |

## 4. 导入规范

```python
# 标准库优先
import os
import sys
from typing import Optional, List

# 第三方库
import requests
from pydantic import BaseModel

# 本地导入（相对导入）
from . import utils
from ..core import BaseService

# 分组导入
import asyncio
import logging
from pathlib import Path
```

**禁止**：
- `from module import *`
- 循环导入
- 同一模块多次导入

## 5. 类型注解

**强制**：所有函数必须有类型注解。

```python
# 正确示例
def get_user(user_id: int) -> Optional[dict]:
    """获取用户信息。"""
    pass

def process_items(items: List[str]) -> Dict[str, int]:
    """处理项目列表。"""
    pass

# 错误示例（缺少类型注解）
def get_user(user_id):
    pass
```

### 常用类型注解

| 类型         | 注解写法              |
| :--------- | :---------------- |
| 整数         | `int`             |
| 字符串        | `str`             |
| 布尔         | `bool`            |
| 浮点数        | `float`           |
| 列表         | `List[T]` 或 `list[T]` |
| 字典         | `Dict[K, V]` 或 `dict[K, V]` |
| 可选值        | `Optional[T]` 或 `T | None` |
| 无返回值       | `None`            |
| 无返回（过程）   | `-> None`         |

## 6. 文档字符串

使用 **Google Style** 文档字符串。

### 函数文档字符串

```python
def func(arg1: int, arg2: str) -> bool:
    """简短的函数描述。

    更详细的描述（可选）。

    Args:
        arg1: 参数1的描述。
        arg2: 参数2的描述。

    Returns:
        返回值的描述。

    Raises:
        ValueError: 何时抛出此异常。
        KeyError: 何时抛出此异常。

    Examples:
        >>> result = func(1, "test")
        >>> print(result)
        True
    """
    pass
```

### 类文档字符串

```python
class UserManager:
    """用户管理器类。

    负责用户的创建、查询、更新和删除操作。

    Attributes:
        max_users: 最大用户数。
        db: 数据库连接实例。
    """

    def __init__(self, max_users: int = 100) -> None:
        """初始化用户管理器。

        Args:
            max_users: 最大用户数限制。
        """
        self.max_users = max_users
        self._users: Dict[str, User] = {}
```

## 7. PEP 8 编码规范（完整支持）

### 7.1 概述
PEP 8 是 Python 官方的编码风格指南，本标准完整支持并强制执行 PEP 8。
- **ruff 工具基于 PEP 8 进行检查**
- **black 工具基于 PEP 8 进行格式化**
- **确保团队代码风格一致**

### 7.2 行长度
- **标准**：最大 120 字符
- **PEP 8 建议**：79 字符（我们放宽到 120）
- **优先换行而非行截断**
- **长字符串换行**：使用括号进行自然换行

```python
# 正确
long_string = (
    "这是一个非常长的字符串，需要换行。"
    "继续在第二行写，这样不会超过行长度限制。"
)

# 正确
def very_long_function_name(
    param1: int,
    param2: str,
    param3: bool = True,
) -> None:
    """函数名和参数列表过长时的换行方式。"""
    pass
```

### 7.3 缩进
- **标准**：使用 4 个空格
- **禁止**：使用 Tab
- **PEP 8 要求**：4个空格
- **Visual Studio Code 配置**：`"editor.tabSize": 4, "editor.insertSpaces": true`

```python
# 正确
def my_function():
    """函数使用 4 空格缩进。"""
    for i in range(10):
        print(i)

# 错误 - 使用 Tab 或 8 空格
def my_function():
        print("Too much indentation")
```

### 7.4 空格使用
#### 7.4.1 运算符周围的空格
```python
# 正确
x = 1
y = 2
a = x + y

# 正确 - 在优先级更高的运算符周围不加空格
z = x*x + y*y

# 错误
x = 1
y = 2
spam( ham[1], {eggs: 2} )
```

#### 7.4.2 逗号和冒号后
```python
# 正确
my_dict = {"key": "value", "other": "value"}
my_list = [1, 2, 3, 4]
x, y = 1, 2

# 错误
my_dict = {"key" :"value","other" :"value"}
```

#### 7.4.3 括号内
```python
# 正确
spam(ham[1], {eggs: 2})

# 错误
spam( ham[1], {eggs: 2} )
```

### 7.5 空行使用

#### 7.5.1 顶层函数和类之间
```python
# 正确 - 两个空行分隔
class FirstClass:
    pass


class SecondClass:
    pass


def top_level_function():
    pass


def another_function():
    pass
```

#### 7.5.2 类内部的方法之间
```python
# 正确 - 一个空行分隔方法
class MyClass:
    def method1(self) -> None:
        pass

    def method2(self) -> None:
        pass

    def method3(self) -> None:
        pass
```

#### 7.5.3 函数内部逻辑块之间
```python
def process_data(data: List[int]) -> List[int]:
    result = []

    # 逻辑块之间用空行分隔
    for item in data:
        if item > 0:
            result.append(item * 2)

    return result
```

### 7.6 运算符

#### 7.6.1 二元运算符换行
```python
# 正确 - 运算符在前面
income = (
    gross_wages
    + taxable_interest
    + (dividends - qualified_dividends)
    - ira_deduction
    - student_loan_interest
)
```

#### 7.6.2 比较运算符
```python
# 正确
x < y < z
x == y
x is not None
x is not None is True  # 错误 - 链式比较会有问题
x is not y

# 错误
x < y and y < z
x != None
```

### 7.7 注释和文档字符串

#### 7.7.1 代码注释
```python
# 正确 - 使用完整句子，首字母大写
# 这是一个注释，解释下面代码的功能
x = calculate_something()

# 正确 - 内联注释（谨慎使用）
x = x + 1  # 边界检查

# 错误 - 行尾注释离代码太近
x = x + 1 # Bad
```

#### 7.7.2 文档字符串位置
```python
def my_function():
    """文档字符串应该紧跟在函数定义之后。"""
    pass

class MyClass:
    """类的文档字符串在类定义之后。"""
    pass

# 模块文档字符串在文件开头
"""
模块文档字符串描述模块的功能。
"""
```

### 7.8 命名规范详解

#### 7.8.1 文件命名（snake_case）
```python
# 正确
memory_create.py
user_query.py
data_backup.py
http_client.py
database_connection.py

# 错误
MemoryCreate.py  # PascalCase
memoryCreate.py  # camelCase
memory-create.py  # kebab-case
```

#### 7.8.2 变量名
```python
# 正确
user_name = "john"
total_count = 100
is_active = True

# 错误
UserName = "john"  # 使用 PascalCase
totalCount = 100  # 使用 camelCase
user = "john"     # 不够明确
```

#### 7.8.3 函数名
```python
# 正确
def get_user():
    pass

def calculate_average():
    pass

def is_valid():
    pass

# 错误
def GetUser():  # 使用 PascalCase
def getUser():   # 使用 camelCase
```

#### 7.8.4 类名
```python
# 正确
class UserManager:
    pass

class DatabaseConnection:
    pass

# 错误
class userManager:  # 使用 camelCase
class USERMANAGER:  # 全大写
```

#### 7.8.5 常量
```python
# 正确
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 10
PI = 3.14159

# 错误
max_retires = 3
DefaultTimeout = 10
```

### 7.9 程序主要部分
```python
#!/usr/bin/env python3
"""模块文档字符串。"""

import sys


def main() -> int:
    """主函数入口点。"""
    print("Hello, World!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### 7.10 导入顺序
```python
# 第一组：标准库导入
import os
import sys
from typing import Optional, List

# 第二组：第三方库导入
import requests
from pydantic import BaseModel

# 第三组：本地导入
from . import utils
from ..core import BaseService
```

### 7.11 字符串引号
```python
# 正确 - 双引号和单引号都可以，但保持一致
greeting = "Hello, world!"
farewell = 'Goodbye, world!'

# 正确 - 使用三引号多行字符串
multiline = """
这是一个
多行字符串
"""
```

### 7.12 数字
```python
# 正确
integer = 100
float_number = 3.14
complex_number = 1 + 2j

# 正确 - 使用下划线增加可读性
large_number = 1_000_000
hex_number = 0xFF_FF_FF
```

### 7.13 异常处理
```python
# 正确 - 捕获具体异常
try:
    x = 1 / 0
except ZeroDivisionError:
    print("Cannot divide by zero")

# 正确 - 多个异常
try:
    process()
except (ValueError, TypeError) as e:
    print(f"Error: {e}")

# 错误 - 捕获过宽
try:
    x = 1 / 0
except Exception:
    print("Something went wrong")
```

## 8. 错误处理

```python
# 优先使用具体异常
try:
    result = risky_operation()
except ValueError as e:
    logger.error(f"值错误: {e}")
    raise
except (RuntimeError, IOError) as e:
    logger.error(f"操作失败: {e}")
    raise
finally:
    cleanup()
```

## 9. 依赖管理

### requirements.txt 格式

```
# 注释使用中文
requests>=2.28.0
pydantic>=2.0.0
```

### 依赖安装
```bash
pip install -r requirements.txt
```

## 10. 敏感信息处理

**强制**：
- API Key、密码、Token 使用环境变量
- 严禁提交 `.env` 文件
- 使用 `python-dotenv` 时确保 `.env` 在 `.gitignore` 中

```python
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///default.db")
```

## 11. 测试要求

```python
import pytest

class TestUserManager:
    """用户管理器测试类。"""

    def test_create_user(self) -> None:
        """测试创建用户功能。"""
        manager = UserManager()
        user = manager.create_user("test_user")
        assert user.name == "test_user"

    def test_create_user_duplicate(self) -> None:
        """测试重复用户名处理。"""
        manager = UserManager()
        manager.create_user("test_user")
        with pytest.raises(ValueError, match="用户名已存在"):
            manager.create_user("test_user")
```

## 12. 代码质量工具

### 12.1 ruff - 代码格式化和检查

#### 12.1.1 概述
ruff 是高性能的 Python 代码检查和格式化工具，集成了多个工具的功能。
- 基于 pycodestyle（PEP 8）
- 基于 pyflakes
- 基于 isort
- 基于 pep8-naming
- 高性能（Rust 编写）

#### 12.1.2 触发条件

**自动触发场景**：
- **文件保存时**：IDE 中保存 `.py` 文件后自动运行
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：在构建过程中自动运行
- **PR 审查时**：作为代码审核的一部分

**手动触发场景**：
- 编码完成后
- 代码审查前
- 提交前
- 项目重构后

#### 12.1.3 安装
```bash
pip install ruff
```

#### 12.1.4 常用命令

**基本检查**：
```bash
# 检查当前目录所有文件
ruff check .

# 检查特定文件
ruff check my_file.py

# 检查并显示详细信息
ruff check --verbose .
```

**自动修复**：
```bash
# 自动修复可修复的问题
ruff check --fix .

# 仅修复特定规则
ruff check --select I --fix .

# 修复并显示更改
ruff check --fix --show-fixes .
```

**格式化**：
```bash
# 格式化代码
ruff format .

# 仅检查不修改
ruff format --check .

# 格式化特定文件
ruff format my_file.py
```

**其他实用命令**：
```bash
# 仅检查未暂存的更改
ruff check --diff

# 生成报告（JSON）
ruff check --output-format json

# 统计问题数量
ruff check --statistics
```

#### 12.1.5 核心功能

| 功能 | 说明 | PEP 8 对应 |
|-----|------|------------|
| 代码风格检查 | 基于 pycodestyle | 完整支持 |
| 逻辑错误检查 | 基于 pyflakes | - |
| 导入排序 | 基于 isort | §7.10 |
| 命名规范检查 | 基于 pep8-naming | §7.8 |
| 性能优化检查 | 基于 perflint | - |
| 代码简化 | 基于 simplify | - |
| 可扩展性 | 支持自定义规则 | - |

#### 12.1.6 常用规则集

| 前缀 | 来源 | 说明 | PEP 8 相关 |
|-----|------|------|-----------|
| `E` | pycodestyle | 错误 | 完整覆盖 |
| `W` | pycodestyle | 警告 | 完整覆盖 |
| `F` | pyflakes | 逻辑错误 | - |
| `I` | isort | 导入排序 | §7.10 |
| `N` | pep8-naming | 命名规范 | §7.8 |
| `UP` | pyupgrade | 语法升级 | - |
| `B` | bugbear | 常见错误 | - |
| `C4` | comprehensions | 推导式优化 | - |
| `SIM` | simplify | 代码简化 | - |

#### 12.1.7 PEP 8 规则与 ruff 规则映射

| PEP 8 要求 | ruff 规则 | 说明 |
|-----------|----------|------|
| 行长度 79 | E501 | 我们放宽到 120 |
| 缩进 4 空格 | E111, E112, E113 | 强制检查 |
| 空格使用 | E201-E203, E211, E221-E228 | 完整检查 |
| 空行 | E301-E306 | 检查空行 |
| 导入顺序 | I001, I002, I003 | 导入排序 |
| 命名规范 | N801-N807 | 命名检查 |

#### 12.1.8 配置示例（ruff.toml）
```toml
line-length = 120
target-version = "py312"

[lint]
# 忽略的规则
ignore = [
    "E501",  # 行长度由 black 管理
]

# 启用的规则
select = [
    "E",     # pycodestyle errors (PEP 8)
    "W",     # pycodestyle warnings (PEP 8)
    "F",     # pyflakes
    "I",     # isort (PEP 8 导入顺序)
    "N",     # pep8-naming (PEP 8 命名)
    "UP",    # pyupgrade
    "B",     # bugbear
    "C4",    # comprehensions
    "SIM",   # simplify
]

# 特定文件的规则
per-file-ignores = {
    "__init__.py" = ["F401"],
    "tests/**" = ["S101"],
}

# 导入排序配置（符合 PEP 8）
[lint.isort]
known-first-party = ["myproject"]
known-third-party = ["requests", "pydantic"]
section-order = ["future", "stdlib", "third-party", "first-party", "local-folder"]
force-sort-within-sections = true
```

#### 12.1.9 常见问题和解决方法

| 问题 | 规则 | 解决方法 |
|-----|------|---------|
| 行太长 | E501 | 使用括号换行或忽略 |
| 未使用的导入 | F401 | 删除或添加 `# noqa: F401` |
| 类名不符合 | N801 | 确保使用 PascalCase |
| 导入顺序错误 | I001 | 使用 `--fix` 自动修复 |
| 缺少空格 | E225 | 使用 `--fix` 自动修复 |
| 文件名不符合 snake_case | - | 重命名为 snake_case（如 memory_create.py） |

---

### 12.2 mypy - 静态类型检查

#### 12.2.1 概述
mypy 是 Python 的可选静态类型检查器，帮助在运行前发现类型错误。
- 不运行代码，只分析类型
- 渐进式类型注解，支持逐步添加
- 与 IDE 集成良好

#### 12.2.2 触发条件

**自动触发场景**：
- **IDE 中实时检查**：VS Code 等 IDE 保存时
- **Git 提交前**：pre-commit 钩子运行
- **CI/CD 流水线**：作为质量门禁的一部分
- **代码审查时**：作为审核内容之一

**手动触发场景**：
- 重构前确保类型安全
- API 变更前验证兼容性
- 类型注解学习阶段
- 新项目建立类型检查机制

#### 12.2.3 安装
```bash
pip install mypy
```

#### 12.2.4 常用命令

**基本检查**：
```bash
# 检查项目
mypy .

# 检查特定文件
mypy mymodule.py

# 检查并显示详细类型
mypy --verbose mymodule.py
```

**严格模式**：
```bash
# 完整严格模式
mypy --strict .

# 部分严格选项
mypy --disallow-untyped-defs .
mypy --warn-return-any .
```

**报告生成**：
```bash
# 生成 HTML 报告
mypy --html-report mypy-report .

# 生成 JSON 报告
mypy --linecount-report mypy-report .
```

**增量检查**：
```bash
# 使用缓存（快很多）
mypy --incremental .

# 忽略缓存重新检查
mypy --no-incremental .
```

#### 12.2.5 核心功能

| 功能 | 说明 |
|-----|------|
| 静态类型检查 | 不运行代码，只分析类型 |
| 渐进式类型注解 | 支持逐步添加类型注解 |
| 类型推导 | 自动推导未注解的类型 |
| 泛型支持 | 支持 List、Dict 等泛型 |
| 协议支持 | 支持结构子类型化 |
| 存根文件支持 | 支持 .pyi 类型提示文件 |

#### 12.2.6 配置示例（mypy.ini）
```ini
[mypy]
python_version = 3.12

# 严格模式选项
strict = false
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
strict_equality = true

# 第三方库忽略
[mypy-requests.*]
ignore_missing_imports = true

[mypy-pytest.*]
ignore_missing_imports = true

# 忽略指定目录
[mypy-old_code.*]
ignore_errors = true
```

#### 12.2.7 类型注解进阶用法
```python
from typing import (
    Any,
    Callable,
    Generic,
    Iterator,
    List,
    Optional,
    Protocol,
    TypeVar,
    cast,
    overload,
)

# 泛型类型
T = TypeVar("T")
class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)

    def pop(self) -> T:
        return self.items.pop()

# Protocol（结构子类型）
class Readable(Protocol):
    def read(self) -> bytes: ...

def read_data(reader: Readable) -> bytes:
    return reader.read()

# Callable 类型
def process_func(func: Callable[[int, str], bool]) -> None:
    pass

# 类型别名
UserID = int
UserDict = dict[str, Any]

# 类型转换（运行时无操作，仅提示类型检查器）
x = cast(int, some_function_returning_any())

# 重载
@overload
def get_data(id: None) -> None: ...
@overload
def get_data(id: int) -> dict: ...
def get_data(id: Optional[int]) -> Optional[dict]:
    if id is None:
        return None
    return {"id": id}
```

#### 12.2.8 常见问题和解决方法

| 问题 | 错误信息 | 解决方法 |
|-----|---------|---------|
| 缺少类型注解 | error: Function is missing a type annotation | 添加类型注解 |
| 类型不匹配 | error: Incompatible types | 修正类型或使用 cast() |
| 导入无法解析 | error: Cannot find implementation or library stub | 检查路径或添加 stub |
| 无法推断类型 | note: Revealed type is "Any" | 显式添加类型注解 |

---

### 12.3 pytest - 测试框架

#### 12.3.1 概述
pytest 是强大的 Python 测试框架，支持简单和复杂的测试场景。
- 自动发现测试
- 强大的 fixture 机制
- 丰富的插件生态
- 支持参数化测试

#### 12.3.2 触发条件

**自动触发场景**：
- **CI/CD 流水线**：每次提交自动运行
- **PR 检查**：合并前必须通过测试
- **Git 提交前**：可选的预提交钩子
- **代码保存后**：IDE 中运行相关测试

**手动触发场景**：
- 开发过程中验证功能
- 重构后确保功能正常
- 发布前的完整测试
- 调试特定问题

#### 12.3.3 安装
```bash
pip install pytest
pip install pytest-cov  # 覆盖率插件
```

#### 12.3.4 常用命令

**基本运行**：
```bash
# 运行所有测试
pytest

# 运行特定文件
pytest tests/test_module.py

# 运行特定测试类
pytest tests/test_module.py::TestClass

# 运行特定测试方法
pytest tests/test_module.py::TestClass::test_method
```

**输出控制**：
```bash
# 显示详细输出
pytest -v

# 显示打印输出
pytest -s

# 更详细的信息
pytest -vvs

# 静默模式（仅显示错误）
pytest -q
```

**调试和错误控制**：
```bash
# 停止在第一个失败处
pytest -x

# 只运行失败的测试
pytest --lf

# 进入调试模式
pytest --pdb

# 在失败处进入调试
pytest --pdb --trace
```

**覆盖率**：
```bash
# 生成覆盖率报告
pytest --cov=myproject tests/

# 生成 HTML 报告
pytest --cov=myproject --cov-report=html tests/

# 显示缺失的行
pytest --cov=myproject --cov-report=term-missing tests/
```

**其他实用命令**：
```bash
# 显示所有可用的 fixtures
pytest --fixtures

# 显示测试收集信息
pytest --collect-only

# 并行运行（需要 pytest-xdist）
pytest -n auto
```

#### 12.3.5 基本测试结构

```python
import pytest

# 简单测试
def test_addition() -> None:
    result = 1 + 2
    assert result == 3

# 类测试
class TestUserManager:
    def setup_method(self) -> None:
        # 每个测试前运行
        self.manager = UserManager()

    def teardown_method(self) -> None:
        # 每个测试后运行
        pass

    def test_create_user(self) -> None:
        user = self.manager.create_user("test")
        assert user.name == "test"

    def test_delete_user(self) -> None:
        self.manager.create_user("test")
        result = self.manager.delete_user("test")
        assert result is True

# 使用 fixture
@pytest.fixture
def user_manager() -> UserManager:
    return UserManager()

@pytest.fixture
def sample_user(user_manager: UserManager) -> User:
    return user_manager.create_user("test_user")

def test_fixture(user_manager: UserManager) -> None:
    user = user_manager.create_user("test")
    assert user is not None

# 参数化测试
@pytest.mark.parametrize("a, b, expected", [
    (1, 2, 3),
    (0, 0, 0),
    (-1, 1, 0),
    (100, 200, 300),
])
def test_add_parametrized(a: int, b: int, expected: int) -> None:
    assert a + b == expected

# 异常测试
def test_division_by_zero() -> None:
    with pytest.raises(ZeroDivisionError):
        1 / 0

def test_value_error_message() -> None:
    with pytest.raises(ValueError, match="必须是正数"):
        validate_positive(-1)

# 标记测试
@pytest.mark.slow
def test_slow_operation() -> None:
    import time
    time.sleep(1)
    assert True

@pytest.mark.integration
def test_integration() -> None:
    pass
```

#### 12.3.6 pytest.ini 配置
```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    -v
    --strict-markers
    --tb=short
markers =
    slow: 慢测试（需要长时间运行）
    integration: 集成测试
    unit: 单元测试
    smoke: 冒烟测试
log_cli = true
log_cli_level = INFO
console_output_style = progress
```

#### 12.3.7 常见问题和解决方法

| 问题 | 症状 | 解决方法 |
|-----|------|---------|
| 测试未发现 | pytest 不运行测试 | 确保文件和函数名以 test_ 开头 |
| 断言失败 | AssertionError | 检查期望值和实际值 |
| fixture 未找到 | fixture not found | 确保 fixture 定义正确 |
| 测试依赖 | 测试相互影响 | 使用 fixture 隔离 |

---

### 12.4 工具集成使用

#### 12.4.1 使用 pyproject.toml 统一配置
```toml
[tool.poetry.dependencies]
python = "^3.12"
ruff = "^0.1.0"
mypy = "^1.8.0"
pytest = "^8.0.0"
pytest-cov = "^4.1.0"

[tool.ruff]
line-length = 120
target-version = "py312"
select = ["E", "W", "F", "I", "N"]

[tool.mypy]
python_version = "3.12"
warn_return_any = true
```

#### 12.4.2 pre-commit 钩子
```yaml
# .pre-commit-config.yaml
repos:
- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: v0.1.0
  hooks:
    - id: ruff
      args: [--fix]
    - id: ruff-format

- repo: https://github.com/python/mypy
  rev: v1.8.0
  hooks:
    - id: mypy

- repo: https://github.com/pycqa/pytest
  rev: v8.0.0
  hooks:
    - id: pytest
```

#### 12.4.3 Makefile 快捷命令
```makefile
.PHONY: lint format type-check test coverage all

lint:
	ruff check .

format:
	ruff check --fix .
	ruff format .

type-check:
	mypy .

test:
	pytest -v

coverage:
	pytest --cov=myproject --cov-report=html tests/

all: lint format type-check test
```

#### 12.4.4 VS Code 配置示例

```json
{
    "python.languageServer": "Pylance",
    "python.linting.enabled": true,
    "python.linting.ruffEnabled": true,
    "python.linting.mypyEnabled": true,
    "python.linting.pylintEnabled": false,
    "python.formatting.provider": "ruff",
    "python.linting.mypyArgs": [
        "--strict",
        "--ignore-missing-imports"
    ],
    "python.linting.ruffArgs": [
        "--config", ".ruff.toml"
    ],
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
        "source.organizeImports": "explicit",
        "source.fixAll": "explicit"
    },
    "files.encoding": "utf8",
    "files.eol": "\\n"
}
```

## Verification

### 必须通过的检查

- [ ] **Python 版本 >= 3.12**
- [ ] **文件编码为 UTF-8 without BOM**
- [ ] **文件命名符合 snake_case**（如 `memory_create.py`）
- [ ] **Shebang 正确**（`#!/usr/bin/env python3`）
- [ ] **ruff check 无警告和错误**（代码风格）
- [ ] **mypy 类型检查通过**（类型安全）
- [ ] **所有单元测试通过（pytest）**（功能正确）
- [ ] **文档字符串完整且符合 Google Style**
- [ ] **所有函数有类型注解**
- [ ] **符合命名规范**
- [ ] **符合 PEP 8 编码风格**
- [ ] **无敏感信息硬编码**

### 验证命令

```bash
# 快速验证（检查单个文件）
python scripts/check_python.py your_file.py

# 完整验证（检查整个项目）
python scripts/full_check.py

# 仅类型验证
python scripts/type_check.py

# 格式化验证
python scripts/format_code.py --check

# ruff 检查
ruff check .

# mypy 检查
mypy .

# pytest 测试
pytest -v
```

### 工具触发条件

#### ruff 触发条件

**自动触发**：
- 文件保存时：IDE 中保存 `.py` 文件后自动运行
- Git 提交前：pre-commit 钩子运行
- CI/CD 流水线：构建过程中自动运行
- PR 审查时：代码审核的一部分

**手动触发**：
- 编码完成后
- 代码审查前
- 提交前
- 项目重构后

#### mypy 触发条件

**自动触发**：
- IDE 中实时检查：VS Code 等 IDE 保存时
- Git 提交前：pre-commit 钩子运行
- CI/CD 流水线：质量门禁的一部分
- 代码审查时：审核内容之一

**手动触发**：
- 重构前确保类型安全
- API 变更前验证兼容性
- 类型注解学习
- 新项目建立类型检查机制

#### pytest 触发条件

**自动触发**：
- CI/CD 流水线：每次提交自动运行
- PR 检查：合并前必须通过测试
- Git 提交前：预提交钩子（可选）
- 代码保存后：IDE 中运行相关测试

**手动触发**：
- 开发过程中验证功能
- 重构后确保功能正常
- 发布前的完整测试
- 调试特定问题

### 常见错误和解决方法

#### ruff 常见问题
| 问题 | 规则 | 解决方法 |
|-----|------|---------|
| 行太长 | E501 | 使用括号换行或忽略 |
| 未使用的导入 | F401 | 删除或添加 `# noqa: F401` |
| 类名不符合 | N801 | 确保使用 PascalCase |
| 导入顺序错误 | I001 | 使用 `--fix` 自动修复 |
| 缺少空格 | E225 | 使用 `--fix` 自动修复 |
| 文件名不符合 snake_case | - | 重命名为 snake_case |

#### mypy 常见问题
| 问题 | 错误信息 | 解决方法 |
|-----|---------|---------|
| 缺少类型注解 | Function is missing a type annotation | 添加类型注解 |
| 类型不匹配 | Incompatible types | 修正类型或使用 cast() |
| 导入无法解析 | Cannot find implementation or library stub | 检查路径或添加 stub |
| 无法推断类型 | Revealed type is "Any" | 显式添加类型注解 |

#### pytest 常见问题
| 问题 | 症状 | 解决方法 |
|-----|------|---------|
| 测试未发现 | pytest 不运行测试 | 确保文件和函数名以 test_ 开头 |
| 断言失败 | AssertionError | 检查期望值和实际值 |
| fixture 未找到 | fixture not found | 确保 fixture 定义正确 |
| 测试依赖 | 测试相互影响 | 使用 fixture 隔离 |

#### 编码和命名常见问题
| 问题 | 解决方法 |
|-----|---------|
| 编码错误 | 确保保存为 UTF-8 without BOM |
| 文件名错误 | 确保使用 snake_case（如 `my_file.py`） |
| 检查编码 | 使用 `check_python.py` 脚本检查 |

## 附录：检查脚本

### 文件编码检查脚本
```python
#!/usr/bin/env python3
"""检查文件编码和命名规范。"""

import sys
from pathlib import Path


def check_encoding(file_path: Path) -> tuple[bool, str]:
    """检查文件编码是否为 UTF-8 without BOM。"""
    try:
        with open(file_path, 'rb') as f:
            first_bytes = f.read(3)
            if first_bytes == b'\xef\xbb\xbf':
                return False, "UTF-8 with BOM"
            return True, "UTF-8 without BOM"
    except Exception as e:
        return False, f"读取错误: {e}"


def check_naming(file_path: Path) -> tuple[bool, str]:
    """检查文件命名是否符合 snake_case。"""
    name = file_path.name
    if name.endswith('.py'):
        name_without_ext = name[:-3]
        if '_' in name_without_ext or name_without_ext.islower():
            return True, "snake_case"
        elif name_without_ext[0].isupper():
            return False, "PascalCase"
        else:
            return False, "其他命名"
    return True, "非 Python 文件"


def main() -> int:
    """主函数。"""
    if len(sys.argv) < 2:
        print("用法: python check_encoding_naming.py <文件或目录>")
        return 1

    target = Path(sys.argv[1])

    if target.is_file() and target.suffix == '.py':
        files = [target]
    elif target.is_dir():
        files = list(target.rglob('*.py'))
    else:
        print(f"错误: {target} 不是有效的文件或目录")
        return 1

    errors = []
    for file in files:
        encoding_ok, encoding_msg = check_encoding(file)
        if not encoding_ok:
            errors.append(f"{file}: 编码错误 - {encoding_msg}")

        naming_ok, naming_msg = check_naming(file)
        if not naming_ok:
            errors.append(f"{file}: 命名错误 - {naming_msg} (应为 snake_case)")

    if errors:
        print("❌ 发现错误:")
        for error in errors:
            print(f"  {error}")
        return 1
    else:
        print("✅ 所有检查通过（UTF-8 without BOM + snake_case）")
        return 0


if __name__ == "__main__":
    sys.exit(main())
```
