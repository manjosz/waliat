#!/usr/bin/env python3
"""
sk-agents-memory 存储后端包

提供 PostgreSQL + pgvector 存储：
- PostgreSQLBackend: PostgreSQL + pgvector 存储（强制）

禁止使用 JSON 文件存储！

使用示例:
    >>> from skills.skl_agents_memory.scripts.backends import PostgreSQLBackend
    >>> backend = PostgreSQLBackend()
    >>> backend.connect()
"""

from .base import MemoryBackend

try:
    from .postgresql_backend import PostgreSQLBackend
except ImportError:
    PostgreSQLBackend = None

__all__ = [
    "MemoryBackend",
    "PostgreSQLBackend",
]
