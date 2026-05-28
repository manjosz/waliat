---
tags: ['python']
---

# 通用 Python 功能和类库设计文档

---

## 1. 设计目标与原则

### 1.1 设计目标

创建一套与业务无关的通用 Python 工具库，覆盖以下领域：
- **人工智能**：向量检索、文本处理、模型集成
- **操作系统**：跨平台文件系统操作、进程管理
- **文件系统**：文件操作、目录管理、路径处理
- **通用算法**：排序、搜索、数据结构
- **通用常规操作**：配置管理、日志记录、异常处理

### 1.2 设计原则

| 原则 | 说明 |
|------|------|
| **通用性** | 与业务解耦，可在任何项目中复用 |
| **跨平台** | 支持 Windows、Linux、macOS |
| **类型安全** | 使用 Type Hints 提供类型检查 |
| **可测试** | 设计易于单元测试的接口 |
| **可扩展** | 支持继承和组合扩展 |
| **文档完善** | 每个类/方法都有完整文档 |

---

## 2. 模块架构

```
common_utils/
├── __init__.py
├── ai/                    # 人工智能相关
│   ├── __init__.py
│   ├── vector_store.py    # 向量存储与检索
│   ├── text_processing.py # 文本处理工具
│   ├── llm_integration.py # LLM 集成
│   └── embeddings.py      # 嵌入模型
├── os/                    # 操作系统相关
│   ├── __init__.py
│   ├── file_system.py     # 文件系统操作
│   ├── process.py         # 进程管理
│   ├── network.py         # 网络工具
│   └── platform.py        # 平台检测
├── algorithms/            # 通用算法
│   ├── __init__.py
│   ├── sorting.py         # 排序算法
│   ├── searching.py       # 搜索算法
│   ├── graph.py           # 图算法
│   └── datastructures.py  # 数据结构
├── utils/                 # 通用工具
│   ├── __init__.py
│   ├── config.py          # 配置管理
│   ├── logger.py          # 日志记录
│   ├── exceptions.py      # 异常处理
│   ├── decorators.py      # 装饰器
│   └── validators.py      # 数据验证
└── io/                    # 输入输出
    ├── __init__.py
    ├── json_utils.py      # JSON 处理
    ├── yaml_utils.py      # YAML 处理
    └── csv_utils.py       # CSV 处理
```

---

## 3. 人工智能模块 (ai/)

### 3.1 VectorStore - 向量存储与检索

```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import numpy as np

class VectorStore(ABC):
    """向量存储抽象基类"""
    
    @abstractmethod
    def store(self, embedding: np.ndarray, metadata: Dict[str, Any]) -> str:
        """
        存储向量
        
        Args:
            embedding: 向量嵌入
            metadata: 元数据
        
        Returns:
            存储的 ID
        """
        pass
    
    @abstractmethod
    def retrieve(self, query: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        检索相似向量
        
        Args:
            query: 查询向量
            top_k: 返回数量
        
        Returns:
            相似向量列表
        """
        pass
    
    @abstractmethod
    def delete(self, id: str) -> bool:
        """
        删除向量
        
        Args:
            id: 向量 ID
        
        Returns:
            是否删除成功
        """
        pass

class InMemoryVectorStore(VectorStore):
    """内存向量存储（适用于小规模数据）"""
    
    def __init__(self):
        self.vectors = {}
        self.embeddings = []
        self.ids = []
    
    def store(self, embedding: np.ndarray, metadata: Dict[str, Any]) -> str:
        vec_id = str(uuid.uuid4())
        self.vectors[vec_id] = {'embedding': embedding, 'metadata': metadata}
        self.embeddings.append(embedding)
        self.ids.append(vec_id)
        return vec_id
    
    def retrieve(self, query: np.ndarray, top_k: int = 5) -> List[Dict[str, Any]]:
        # 计算余弦相似度
        similarities = [
            self._cosine_similarity(query, emb) 
            for emb in self.embeddings
        ]
        
        # 排序并取 top_k
        sorted_indices = np.argsort(similarities)[::-1][:top_k]
        
        results = []
        for idx in sorted_indices:
            vec_id = self.ids[idx]
            results.append({
                'id': vec_id,
                'similarity': similarities[idx],
                **self.vectors[vec_id]['metadata']
            })
        
        return results
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """计算余弦相似度"""
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
```

### 3.2 TextProcessor - 文本处理工具

```python
import re
from typing import List, Optional
from abc import ABC, abstractmethod

class TextProcessor:
    """文本处理工具类"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """
        清理文本
        
        Args:
            text: 原始文本
        
        Returns:
            清理后的文本
        """
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text).strip()
        # 移除特殊字符
        text = re.sub(r'[^\w\s\u4e00-\u9fa5]', '', text)
        return text
    
    @staticmethod
    def tokenize(text: str, method: str = 'word') -> List[str]:
        """
        分词
        
        Args:
            text: 文本
            method: 分词方法 ('word', 'char', 'sentence')
        
        Returns:
            分词结果
        """
        if method == 'word':
            return text.split()
        elif method == 'char':
            return list(text)
        elif method == 'sentence':
            return re.split(r'[。！？\.!?]+', text)
        else:
            raise ValueError(f"未知的分词方法: {method}")
    
    @staticmethod
    def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
        """
        提取关键词（简化版）
        
        Args:
            text: 文本
            max_keywords: 最大关键词数量
        
        Returns:
            关键词列表
        """
        # 简单的词频统计
        words = TextProcessor.tokenize(text)
        word_counts = {}
        
        for word in words:
            if len(word) >= 2:  # 至少2个字符
                word_counts[word] = word_counts.get(word, 0) + 1
        
        # 按词频排序
        sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
        return [word for word, count in sorted_words[:max_keywords]]
```

### 3.3 LLMClient - LLM 集成客户端

```python
import requests
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod

class LLMClient(ABC):
    """LLM 客户端抽象基类"""
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """
        生成文本
        
        Args:
            prompt: 提示词
            **kwargs: 额外参数
        
        Returns:
            生成的文本
        """
        pass
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        对话模式
        
        Args:
            messages: 消息列表
            **kwargs: 额外参数
        
        Returns:
            响应文本
        """
        pass

class OpenAIClient(LLMClient):
    """OpenAI API 客户端"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.openai.com/v1"
    
    def generate(self, prompt: str, **kwargs) -> str:
        messages = [{"role": "user", "content": prompt}]
        return self.chat(messages, **kwargs)
    
    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            **kwargs
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=data
        )
        
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
```

---

## 4. 操作系统模块 (os/)

### 4.1 FileSystem - 文件系统操作

```python
import os
import shutil
from pathlib import Path
from typing import List, Optional
import platform

class FileSystem:
    """跨平台文件系统操作工具"""
    
    @staticmethod
    def get_platform() -> str:
        """获取当前平台"""
        return platform.system()
    
    @staticmethod
    def is_windows() -> bool:
        """是否为 Windows"""
        return FileSystem.get_platform() == "Windows"
    
    @staticmethod
    def is_linux() -> bool:
        """是否为 Linux"""
        return FileSystem.get_platform() == "Linux"
    
    @staticmethod
    def is_macos() -> bool:
        """是否为 macOS"""
        return FileSystem.get_platform() == "Darwin"
    
    @staticmethod
    def create_directory(path: str or Path, parents: bool = True) -> bool:
        """
        创建目录
        
        Args:
            path: 目录路径
            parents: 是否创建父目录
        
        Returns:
            是否创建成功
        """
        try:
            Path(path).mkdir(parents=parents, exist_ok=True)
            return True
        except Exception:
            return False
    
    @staticmethod
    def delete_directory(path: str or Path) -> bool:
        """
        删除目录
        
        Args:
            path: 目录路径
        
        Returns:
            是否删除成功
        """
        try:
            shutil.rmtree(path)
            return True
        except Exception:
            return False
    
    @staticmethod
    def list_files(path: str or Path, pattern: str = "*") -> List[Path]:
        """
        列出目录中的文件
        
        Args:
            path: 目录路径
            pattern: 文件匹配模式
        
        Returns:
            文件路径列表
        """
        return list(Path(path).glob(pattern))
    
    @staticmethod
    def read_file(path: str or Path, encoding: str = "utf-8") -> Optional[str]:
        """
        读取文件内容
        
        Args:
            path: 文件路径
            encoding: 编码格式
        
        Returns:
            文件内容
        """
        try:
            with open(path, 'r', encoding=encoding) as f:
                return f.read()
        except Exception:
            return None
    
    @staticmethod
    def write_file(path: str or Path, content: str, encoding: str = "utf-8") -> bool:
        """
        写入文件内容
        
        Args:
            path: 文件路径
            content: 内容
            encoding: 编码格式
        
        Returns:
            是否写入成功
        """
        try:
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            return True
        except Exception:
            return False
    
    @staticmethod
    def copy_file(source: str or Path, destination: str or Path) -> bool:
        """
        复制文件
        
        Args:
            source: 源文件路径
            destination: 目标文件路径
        
        Returns:
            是否复制成功
        """
        try:
            shutil.copy2(source, destination)
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_file_size(path: str or Path) -> int:
        """
        获取文件大小（字节）
        
        Args:
            path: 文件路径
        
        Returns:
            文件大小
        """
        try:
            return Path(path).stat().st_size
        except Exception:
            return 0
```

### 4.2 ProcessManager - 进程管理

```python
import subprocess
import os
from typing import Dict, Optional, Tuple
import platform

class ProcessManager:
    """进程管理工具"""
    
    @staticmethod
    def run_command(
        command: str or List[str],
        cwd: Optional[str] = None,
        timeout: Optional[int] = None,
        capture_output: bool = True
    ) -> Tuple[int, str, str]:
        """
        执行命令
        
        Args:
            command: 命令（字符串或列表）
            cwd: 工作目录
            timeout: 超时时间（秒）
            capture_output: 是否捕获输出
        
        Returns:
            (返回码, 标准输出, 标准错误)
        """
        try:
            result = subprocess.run(
                command,
                cwd=cwd,
                timeout=timeout,
                capture_output=capture_output,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return -1, "", "Command timed out"
        except Exception as e:
            return -1, "", str(e)
    
    @staticmethod
    def is_process_running(pid: int) -> bool:
        """
        检查进程是否运行
        
        Args:
            pid: 进程 ID
        
        Returns:
            是否运行
        """
        try:
            if platform.system() == "Windows":
                result = subprocess.run(
                    ["tasklist", "/FI", f"PID eq {pid}"],
                    capture_output=True,
                    text=True
                )
                return str(pid) in result.stdout
            else:
                os.kill(pid, 0)
                return True
        except Exception:
            return False
```

---

## 5. 算法模块 (algorithms/)

### 5.1 Sorting - 排序算法

```python
from typing import List, Callable

class Sorting:
    """排序算法集合"""
    
    @staticmethod
    def quick_sort(arr: List) -> List:
        """快速排序"""
        if len(arr) <= 1:
            return arr
        
        pivot = arr[len(arr) // 2]
        left = [x for x in arr if x < pivot]
        middle = [x for x in arr if x == pivot]
        right = [x for x in arr if x > pivot]
        
        return Sorting.quick_sort(left) + middle + Sorting.quick_sort(right)
    
    @staticmethod
    def merge_sort(arr: List) -> List:
        """归并排序"""
        if len(arr) <= 1:
            return arr
        
        mid = len(arr) // 2
        left = Sorting.merge_sort(arr[:mid])
        right = Sorting.merge_sort(arr[mid:])
        
        return Sorting._merge(left, right)
    
    @staticmethod
    def _merge(left: List, right: List) -> List:
        """合并两个有序列表"""
        result = []
        i = j = 0
        
        while i < len(left) and j < len(right):
            if left[i] < right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    @staticmethod
    def bubble_sort(arr: List) -> List:
        """冒泡排序"""
        arr = arr.copy()
        n = len(arr)
        
        for i in range(n):
            swapped = False
            for j in range(0, n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    swapped = True
            
            if not swapped:
                break
        
        return arr
```

### 5.2 Searching - 搜索算法

```python
from typing import List, Optional

class Searching:
    """搜索算法集合"""
    
    @staticmethod
    def binary_search(arr: List, target) -> Optional[int]:
        """
        二分查找（要求有序数组）
        
        Args:
            arr: 有序数组
            target: 目标值
        
        Returns:
            目标值索引，未找到返回 None
        """
        left, right = 0, len(arr) - 1
        
        while left <= right:
            mid = (left + right) // 2
            
            if arr[mid] == target:
                return mid
            elif arr[mid] < target:
                left = mid + 1
            else:
                right = mid - 1
        
        return None
    
    @staticmethod
    def linear_search(arr: List, target) -> Optional[int]:
        """
        线性查找
        
        Args:
            arr: 数组
            target: 目标值
        
        Returns:
            目标值索引，未找到返回 None
        """
        for i, item in enumerate(arr):
            if item == target:
                return i
        return None
    
    @staticmethod
    def interpolation_search(arr: List, target) -> Optional[int]:
        """
        插值查找（要求均匀分布的有序数组）
        
        Args:
            arr: 有序数组
            target: 目标值
        
        Returns:
            目标值索引，未找到返回 None
        """
        left, right = 0, len(arr) - 1
        
        while left <= right and arr[left] <= target <= arr[right]:
            if left == right:
                if arr[left] == target:
                    return left
                return None
            
            # 计算插值位置
            pos = left + int(((target - arr[left]) * (right - left)) / (arr[right] - arr[left]))
            
            if pos < left or pos > right:
                return None
            
            if arr[pos] == target:
                return pos
            elif arr[pos] < target:
                left = pos + 1
            else:
                right = pos - 1
        
        return None
```

---

## 6. 通用工具模块 (utils/)

### 6.1 ConfigManager - 配置管理

```python
import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

class ConfigManager:
    """配置管理工具"""
    
    def __init__(self, config_path: str or Path):
        self.config_path = Path(config_path)
        self.config = {}
        self.load()
    
    def load(self) -> bool:
        """加载配置文件"""
        try:
            if self.config_path.suffix == '.json':
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            elif self.config_path.suffix in ['.yaml', '.yml']:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = yaml.safe_load(f)
            else:
                # 默认按 JSON 处理
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            return True
        except Exception:
            return False
    
    def save(self) -> bool:
        """保存配置文件"""
        try:
            if self.config_path.suffix == '.json':
                with open(self.config_path, 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
            elif self.config_path.suffix in ['.yaml', '.yml']:
                with open(self.config_path, 'w', encoding='utf-8') as f:
                    yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
            else:
                with open(self.config_path, 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception:
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值（支持点路径，如 'database.host'）
        
        Args:
            key: 配置键
            default: 默认值
        
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值（支持点路径）
        
        Args:
            key: 配置键
            value: 配置值
        
        Returns:
            是否设置成功
        """
        keys = key.split('.')
        config = self.config
        
        for i, k in enumerate(keys[:-1]):
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        return True
```

### 6.2 Logger - 日志记录

```python
import logging
import sys
from pathlib import Path
from typing import Optional

class Logger:
    """日志记录工具"""
    
    def __init__(
        self,
        name: str = "app",
        level: str = "INFO",
        log_file: Optional[str] = None,
        console_output: bool = True
    ):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # 清除已有处理器
        self.logger.handlers.clear()
        
        # 格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 控制台输出
        if console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # 文件输出
        if log_file:
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def debug(self, message: str):
        """调试日志"""
        self.logger.debug(message)
    
    def info(self, message: str):
        """信息日志"""
        self.logger.info(message)
    
    def warning(self, message: str):
        """警告日志"""
        self.logger.warning(message)
    
    def error(self, message: str):
        """错误日志"""
        self.logger.error(message)
    
    def critical(self, message: str):
        """严重错误日志"""
        self.logger.critical(message)
```

### 6.3 Decorators - 装饰器

```python
import time
import functools
from typing import Callable, Any
import logging

class Decorators:
    """常用装饰器集合"""
    
    @staticmethod
    def timer(func: Callable) -> Callable:
        """
        计时器装饰器
        
        Args:
            func: 被装饰的函数
        
        Returns:
            装饰后的函数
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            logger = logging.getLogger(func.__module__)
            logger.info(f"{func.__name__} 执行时间: {end_time - start_time:.4f} 秒")
            
            return result
        return wrapper
    
    @staticmethod
    def retry(max_retries: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)) -> Callable:
        """
        重试装饰器
        
        Args:
            max_retries: 最大重试次数
            delay: 重试间隔（秒）
            exceptions: 需要重试的异常类型
        
        Returns:
            装饰器函数
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries):
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        time.sleep(delay * (2 ** attempt))  # 指数退避
                
                raise last_exception
            
            return wrapper
        return decorator
    
    @staticmethod
    def singleton(cls: type) -> type:
        """
        单例装饰器
        
        Args:
            cls: 类
        
        Returns:
            单例类
        """
        instances = {}
        
        @functools.wraps(cls)
        def get_instance(*args, **kwargs):
            if cls not in instances:
                instances[cls] = cls(*args, **kwargs)
            return instances[cls]
        
        return get_instance
    
    @staticmethod
    def validate_input(**validators):
        """
        输入验证装饰器
        
        Args:
            validators: 验证器字典，key 为参数名，value 为验证函数
        
        Returns:
            装饰器函数
        """
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                # 获取函数参数信息
                import inspect
                sig = inspect.signature(func)
                bound_args = sig.bind(*args, **kwargs)
                bound_args.apply_defaults()
                
                # 验证参数
                for param_name, validator in validators.items():
                    if param_name in bound_args.arguments:
                        value = bound_args.arguments[param_name]
                        if not validator(value):
                            raise ValueError(f"参数 {param_name} 验证失败: {value}")
                
                return func(*args, **kwargs)
            
            return wrapper
        return decorator
```

---

## 7. 输入输出模块 (io/)

### 7.1 JSONUtils - JSON 处理

```python
import json
from typing import Dict, List, Any, Optional
from pathlib import Path

class JSONUtils:
    """JSON 处理工具"""
    
    @staticmethod
    def read_json(path: str or Path) -> Optional[Dict or List]:
        """
        读取 JSON 文件
        
        Args:
            path: 文件路径
        
        Returns:
            JSON 数据
        """
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None
    
    @staticmethod
    def write_json(
        path: str or Path,
        data: Dict or List,
        indent: int = 2,
        ensure_ascii: bool = False
    ) -> bool:
        """
        写入 JSON 文件
        
        Args:
            path: 文件路径
            data: 数据
            indent: 缩进
            ensure_ascii: 是否确保 ASCII 编码
        
        Returns:
            是否写入成功
        """
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=ensure_ascii)
            return True
        except Exception:
            return False
    
    @staticmethod
    def to_json_string(data: Dict or List, indent: int = 2) -> str:
        """
        转换为 JSON 字符串
        
        Args:
            data: 数据
            indent: 缩进
        
        Returns:
            JSON 字符串
        """
        return json.dumps(data, indent=indent, ensure_ascii=False)
    
    @staticmethod
    def from_json_string(json_str: str) -> Optional[Dict or List]:
        """
        从 JSON 字符串解析数据
        
        Args:
            json_str: JSON 字符串
        
        Returns:
            解析后的数据
        """
        try:
            return json.loads(json_str)
        except Exception:
            return None
```

### 7.2 CSVUtils - CSV 处理

```python
import csv
from pathlib import Path
from typing import List, Dict, Optional

class CSVUtils:
    """CSV 处理工具"""
    
    @staticmethod
    def read_csv(path: str or Path, delimiter: str = ',') -> List[Dict]:
        """
        读取 CSV 文件
        
        Args:
            path: 文件路径
            delimiter: 分隔符
        
        Returns:
            数据列表（每行一个字典）
        """
        try:
            with open(path, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f, delimiter=delimiter)
                return list(reader)
        except Exception:
            return []
    
    @staticmethod
    def write_csv(
        path: str or Path,
        data: List[Dict],
        fieldnames: Optional[List[str]] = None,
        delimiter: str = ','
    ) -> bool:
        """
        写入 CSV 文件
        
        Args:
            path: 文件路径
            data: 数据列表
            fieldnames: 字段名列表
            delimiter: 分隔符
        
        Returns:
            是否写入成功
        """
        try:
            if not data:
                return True
            
            if fieldnames is None:
                fieldnames = data[0].keys()
            
            with open(path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter=delimiter)
                writer.writeheader()
                writer.writerows(data)
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def read_csv_rows(path: str or Path, delimiter: str = ',') -> List[List[str]]:
        """
        读取 CSV 文件（行模式）
        
        Args:
            path: 文件路径
            delimiter: 分隔符
        
        Returns:
            行列表
        """
        try:
            with open(path, 'r', encoding='utf-8', newline='') as f:
                reader = csv.reader(f, delimiter=delimiter)
                return list(reader)
        except Exception:
            return []
```

---

## 8. 异常处理模块

```python
class AppError(Exception):
    """应用基础异常"""
    pass

class ConfigurationError(AppError):
    """配置错误"""
    pass

class ValidationError(AppError):
    """验证错误"""
    pass

class FileError(AppError):
    """文件操作错误"""
    pass

class NetworkError(AppError):
    """网络错误"""
    pass

class NotFoundError(AppError):
    """未找到错误"""
    pass

class PermissionError(AppError):
    """权限错误"""
    pass

class RateLimitError(AppError):
    """限流错误"""
    pass

def handle_exception(func):
    """异常处理装饰器"""
    import functools
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ConfigurationError as e:
            logging.error(f"配置错误: {e}")
            raise
        except ValidationError as e:
            logging.error(f"验证错误: {e}")
            raise
        except FileError as e:
            logging.error(f"文件错误: {e}")
            raise
        except NetworkError as e:
            logging.error(f"网络错误: {e}")
            raise
        except Exception as e:
            logging.error(f"未知错误: {e}", exc_info=True)
            raise
    
    return wrapper
```

---

## 9. 使用示例

```python
# 示例：使用多个模块
from common_utils.os.file_system import FileSystem
from common_utils.utils.logger import Logger
from common_utils.utils.config import ConfigManager
from common_utils.ai.text_processing import TextProcessor

# 初始化日志
logger = Logger("example", level="DEBUG")

# 读取配置
config = ConfigManager("config.json")
api_key = config.get("api.key")

# 文件操作
fs = FileSystem()
content = fs.read_file("data.txt")

# 文本处理
processor = TextProcessor()
cleaned_text = processor.clean_text(content)
keywords = processor.extract_keywords(cleaned_text)

logger.info(f"提取关键词: {keywords}")
```

---

**文档版本**: v1.0  
**创建时间**: 2026-04-26  
**适用范围**: 通用 Python 工具库设计规范
