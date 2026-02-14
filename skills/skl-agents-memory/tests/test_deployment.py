#!/usr/bin/env python3
"""
test_deployment.py - Agent Memory System 部署测试脚本

遵循 wali-lns STANDARDS 规范
验证所有 P0/P1/P2 合规项
"""

import sys
import unittest
from typing import Dict, List
from datetime import datetime

SKILL_DIR = __file__.rsplit('/', 2)[0]
sys.path.insert(0, SKILL_DIR)
sys.path.insert(0, f"{SKILL_DIR}/scripts")


class TestPythonVersion(unittest.TestCase):
    """测试 Python 版本要求"""

    def test_python_version(self):
        self.assertGreaterEqual(
            sys.version_info,
            (3, 14, 0),
            f"Python 3.14.0+ required, found {sys.version_info}"
        )

    def test_shebang_present(self):
        with open(__file__, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            self.assertIn('python3', first_line, "Shebang must contain python3")


class TestInfrastructure(unittest.TestCase):
    """测试基础设施模块"""

    def test_infrastructure_import(self):
        from infrastructure import ConnectionPoolManager, ThreeTierCache, LRUCache
        self.assertIsNotNone(ConnectionPoolManager)
        self.assertIsNotNone(ThreeTierCache)
        self.assertIsNotNone(LRUCache)

    def test_lru_cache(self):
        from infrastructure import LRUCache
        
        cache = LRUCache(max_size=100)
        cache.set("test_key", "test_value")
        self.assertEqual(cache.get("test_key"), "test_value")
        
        cache.delete("test_key")
        self.assertIsNone(cache.get("test_key"))

    def test_connection_pool_manager(self):
        from infrastructure import get_pool_manager
        
        pool = get_pool_manager()
        stats = pool.get_stats()
        self.assertIsInstance(stats, dict)
        self.assertIn('pool_status', stats)


class TestExceptions(unittest.TestCase):
    """测试异常模块"""

    def test_exceptions_import(self):
        from exceptions import (
            MemoryError,
            MemoryNotFoundError,
            MemorySizeExceeded,
            MemoryQuotaExceeded,
            MemoryCorruptedError,
            MemoryInitError
        )
        self.assertIsNotNone(MemoryError)
        self.assertIsNotNone(MemoryNotFoundError)

    def test_exception_hierarchy(self):
        from exceptions import MemoryError, MemoryNotFoundError
        
        self.assertTrue(issubclass(MemoryNotFoundError, MemoryError))


class TestBackends(unittest.TestCase):
    """测试后端模块"""

    def test_base_backend_import(self):
        from backends.base import MemoryBackend
        self.assertIsNotNone(MemoryBackend)

    def test_file_backend_import(self):
        from backends.file_backend import FileBackend
        self.assertIsNotNone(FileBackend)

    def test_postgresql_backend_import(self):
        from backends.postgresql_backend import PostgreSQLBackend
        self.assertIsNotNone(PostgreSQLBackend)


class TestCoreModules(unittest.TestCase):
    """测试核心模块"""

    def test_memory_manager_import(self):
        from memory_manager import MemoryManager
        self.assertIsNotNone(MemoryManager)

    def test_rag_manager_import(self):
        from rag_manager import RAGManager
        self.assertIsNotNone(RAGManager)

    def test_token_optimizer_import(self):
        from token_optimizer import TokenOptimizer
        self.assertIsNotNone(TokenOptimizer)

    def test_evolution_engine_import(self):
        from evolution_engine import EvolutionEngine
        self.assertIsNotNone(EvolutionEngine)

    def test_reinforcement_engine_import(self):
        from reinforcement_engine import MemoryReinforcementEngine, get_reinforcement_engine
        self.assertIsNotNone(MemoryReinforcementEngine)
        self.assertIsNotNone(get_reinforcement_engine)


class TestSDK(unittest.TestCase):
    """测试 SDK 导出"""

    def test_sdk_imports(self):
        from scripts import (
            MemoryManager,
            RAGManager,
            TokenOptimizer,
            EvolutionEngine,
            MemoryReinforcementEngine,
            get_reinforcement_engine,
            ConnectionPoolManager,
            ThreeTierCache,
            get_pool_manager,
            get_cache,
            MemoryError,
            MemoryNotFoundError
        )
        
        self.assertIsNotNone(MemoryManager)
        self.assertIsNotNone(RAGManager)
        self.assertIsNotNone(TokenOptimizer)
        self.assertIsNotNone(EvolutionEngine)


if __name__ == '__main__':
    unittest.main(verbosity=2)
