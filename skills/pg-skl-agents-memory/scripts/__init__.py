#!/usr/bin/env python3
"""
pg-skl-agents-memory SDK

提供记忆体操作的标准接口

基本使用:
    >>> from skills.skl_agents_memory.scripts import MemoryManager
    >>> memory = MemoryManager(agent_id="my_agent")
    >>> memory.remember("key", {"data": "value"})
    >>> value = memory.recall("key")
"""

from .memory_manager import MemoryManager
from .rag_manager import RAGManager
from .token_optimizer import TokenOptimizer
from .evolution_engine import EvolutionEngine
from .reinforcement_engine import MemoryReinforcementEngine, get_reinforcement_engine
from .infrastructure import ConnectionPoolManager, ThreeTierCache, get_pool_manager, get_cache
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
    "RAGManager",
    "TokenOptimizer",
    "EvolutionEngine",
    "MemoryReinforcementEngine",
    "get_reinforcement_engine",
    "ConnectionPoolManager",
    "ThreeTierCache",
    "get_pool_manager",
    "get_cache",
    "MemoryError",
    "MemoryNotFoundError",
    "MemorySizeExceeded",
    "MemoryQuotaExceeded",
    "MemoryCorruptedError",
    "MemoryInitError"
]
