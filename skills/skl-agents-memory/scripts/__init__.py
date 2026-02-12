#!/usr/bin/env python3
"""
skl-agents-memory SDK

提供记忆体操作的标准接口

基本使用:
    >>> from skills.skl_agents_memory.scripts import MemoryManager
    >>> memory = MemoryManager(agent_id="my_agent")
    >>> memory.remember("key", {"data": "value"})
    >>> value = memory.recall("key")
"""

from .memory_manager import MemoryManager
from .exceptions import (
    MemoryError,
    MemoryNotFoundError,
    MemorySizeExceeded,
    MemoryQuotaExceeded,
    MemoryCorruptedError,
    MemoryInitError
)

__version__ = "1.0.0"
__all__ = [
    "MemoryManager",
    "MemoryError",
    "MemoryNotFoundError",
    "MemorySizeExceeded",
    "MemoryQuotaExceeded",
    "MemoryCorruptedError",
    "MemoryInitError"
]
