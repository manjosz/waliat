#!/usr/bin/env python3
"""
sk-agents-memory 存储后端包

提供多种存储后端实现：
- FileBackend: JSON 文件存储（默认）
- PostgreSQLBackend: PostgreSQL + pgvector 存储
- RedisBackend: Redis 缓存存储（可选）

使用示例:
    >>> from skills.skl_agents_memory.scripts.backends import PostgreSQLBackend
    >>> backend = PostgreSQLBackend()
    >>> backend.connect()
"""

from .base import MemoryBackend
from .file_backend import FileBackend

try:
    from .postgresql_backend import PostgreSQLBackend
except ImportError:
    PostgreSQLBackend = None

__all__ = [
    "MemoryBackend",
    "FileBackend",
    "PostgreSQLBackend",
]
