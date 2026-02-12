#!/usr/bin/env python3
"""
存储后端单元测试

运行测试:
    cd skills/skl-agents-memory
    pytest tests/test_backends.py -v
    
    # 带覆盖率
    pytest tests/test_backends.py -v --cov=scripts.backends
"""

import json
import os
import tempfile
import unittest
from pathlib import Path

# 添加项目路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.backends.file_backend import FileBackend
from scripts.backends.base import MemoryBackend


class TestFileBackend(unittest.TestCase):
    """文件存储后端测试"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        self.backend = FileBackend(data_dir=self.temp_dir)
        self.backend.connect()
        self.agent_id = "test-agent"
    
    def tearDown(self):
        """测试后清理"""
        self.backend.disconnect()
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_connect(self):
        """测试连接"""
        self.assertTrue(self.backend.connected)
        self.assertTrue(self.backend.health_check())
    
    def test_save_and_recall(self):
        """测试保存和读取"""
        # 保存记忆
        success = self.backend.save(
            agent_id=self.agent_id,
            key="test_key",
            value={"data": "test_value"},
            memory_type="semantic",
            importance=0.8,
            tags=["test", "demo"]
        )
        self.assertTrue(success)
        
        # 读取记忆
        value = self.backend.recall(self.agent_id, "test_key")
        self.assertEqual(value, {"data": "test_value"})
    
    def test_recall_nonexistent(self):
        """测试读取不存在的记忆"""
        value = self.backend.recall(self.agent_id, "nonexistent_key")
        self.assertIsNone(value)
    
    def test_update_existing(self):
        """测试更新现有记忆"""
        # 首次保存
        self.backend.save(
            agent_id=self.agent_id,
            key="update_key",
            value={"version": 1}
        )
        
        # 更新
        self.backend.save(
            agent_id=self.agent_id,
            key="update_key",
            value={"version": 2}
        )
        
        # 验证更新
        value = self.backend.recall(self.agent_id, "update_key")
        self.assertEqual(value, {"version": 2})
    
    def test_delete(self):
        """测试删除记忆"""
        # 先保存
        self.backend.save(
            agent_id=self.agent_id,
            key="delete_key",
            value={"data": "to_delete"}
        )
        
        # 删除
        success = self.backend.delete(self.agent_id, "delete_key")
        self.assertTrue(success)
        
        # 验证删除
        value = self.backend.recall(self.agent_id, "delete_key")
        self.assertIsNone(value)
    
    def test_delete_nonexistent(self):
        """测试删除不存在的记忆"""
        success = self.backend.delete(self.agent_id, "nonexistent_key")
        self.assertTrue(success)  # 应该返回 True
    
    def test_query_by_type(self):
        """测试按类型查询"""
        # 保存不同类型的记忆
        self.backend.save(
            agent_id=self.agent_id,
            key="proc1",
            value={"type": "procedural"},
            memory_type="procedural"
        )
        self.backend.save(
            agent_id=self.agent_id,
            key="sem1",
            value={"type": "semantic"},
            memory_type="semantic"
        )
        
        # 查询 procedural 类型
        results = self.backend.query(
            agent_id=self.agent_id,
            memory_type="procedural"
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["memory_key"], "proc1")
    
    def test_query_by_tags(self):
        """测试按标签查询"""
        # 保存带标签的记忆
        self.backend.save(
            agent_id=self.agent_id,
            key="tagged1",
            value={"data": 1},
            tags=["important", "project"]
        )
        self.backend.save(
            agent_id=self.agent_id,
            key="tagged2",
            value={"data": 2},
            tags=["project"]
        )
        
        # 查询标签
        results = self.backend.query(
            agent_id=self.agent_id,
            tags=["important"]
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["memory_key"], "tagged1")
    
    def test_query_by_importance(self):
        """测试按重要性查询"""
        # 保存不同重要性的记忆
        self.backend.save(
            agent_id=self.agent_id,
            key="high",
            value={"priority": "high"},
            importance=0.9
        )
        self.backend.save(
            agent_id=self.agent_id,
            key="low",
            value={"priority": "low"},
            importance=0.3
        )
        
        # 查询高重要性
        results = self.backend.query(
            agent_id=self.agent_id,
            min_importance=0.5
        )
        
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["memory_key"], "high")
    
    def test_query_order_by_importance(self):
        """测试查询结果按重要性排序"""
        self.backend.save(
            agent_id=self.agent_id,
            key="med",
            value={},
            importance=0.5
        )
        self.backend.save(
            agent_id=self.agent_id,
            key="high",
            value={},
            importance=0.9
        )
        self.backend.save(
            agent_id=self.agent_id,
            key="low",
            value={},
            importance=0.1
        )
        
        results = self.backend.query(agent_id=self.agent_id, limit=10)
        
        self.assertEqual(results[0]["memory_key"], "high")
        self.assertEqual(results[1]["memory_key"], "med")
        self.assertEqual(results[2]["memory_key"], "low")
    
    def test_query_limit(self):
        """测试查询数量限制"""
        for i in range(10):
            self.backend.save(
                agent_id=self.agent_id,
                key=f"key{i}",
                value={"index": i}
            )
        
        results = self.backend.query(agent_id=self.agent_id, limit=5)
        self.assertEqual(len(results), 5)
    
    def test_load_full_structure(self):
        """测试加载完整数据结构"""
        # 保存一些数据
        self.backend.save(
            agent_id=self.agent_id,
            key="test",
            value={"data": "value"},
            memory_type="semantic",
            tags=["tag1"]
        )
        
        # 加载完整结构
        data = self.backend.load(self.agent_id)
        
        self.assertIn("_meta", data)
        self.assertIn("_index", data)
        self.assertIn("memory", data)
        
        self.assertEqual(data["_meta"]["owner"], self.agent_id)
        self.assertEqual(data["_meta"]["entry_count"], 1)
        
        self.assertIn("by_type", data["_index"])
        self.assertIn("by_tag", data["_index"])
    
    def test_load_empty_agent(self):
        """测试加载空 Agent"""
        data = self.backend.load("empty-agent")
        
        self.assertEqual(data["_meta"]["entry_count"], 0)
        self.assertEqual(data["memory"], {})
    
    def test_access_count_increment(self):
        """测试访问计数递增"""
        self.backend.save(
            agent_id=self.agent_id,
            key="access_test",
            value={}
        )
        
        # 多次读取
        self.backend.recall(self.agent_id, "access_test")
        self.backend.recall(self.agent_id, "access_test")
        self.backend.recall(self.agent_id, "access_test")
        
        # 加载查看访问计数
        data = self.backend.load(self.agent_id)
        entry = data["memory"]["access_test"]
        
        self.assertEqual(entry["access_count"], 3)
    
    def test_search_similar_not_supported(self):
        """测试文件后端不支持向量搜索"""
        with self.assertRaises(NotImplementedError):
            self.backend.search_similar(
                agent_id=self.agent_id,
                query_embedding=[0.1] * 1536,
                top_k=5
            )


class TestMemoryBackendInterface(unittest.TestCase):
    """测试 MemoryBackend 接口定义"""
    
    def test_abstract_methods(self):
        """测试抽象方法"""
        # 不能直接实例化抽象基类
        with self.assertRaises(TypeError):
            MemoryBackend()
    
    def test_concrete_backend_implements_all(self):
        """测试具体后端实现了所有方法"""
        # FileBackend 应该实现了所有抽象方法
        self.assertTrue(issubclass(FileBackend, MemoryBackend))
        
        # 检查必需的方法
        required_methods = [
            'connect', 'disconnect', 'load', 'save', 
            'recall', 'query', 'search_similar', 'delete'
        ]
        
        for method in required_methods:
            self.assertTrue(
                hasattr(FileBackend, method),
                f"FileBackend 缺少方法: {method}"
            )


class TestBackendFactory(unittest.TestCase):
    """测试后端工厂模式"""
    
    def test_create_file_backend(self):
        """测试创建文件后端"""
        backend = FileBackend()
        self.assertIsInstance(backend, FileBackend)
        backend.disconnect()
    
    def test_file_backend_with_custom_dir(self):
        """测试自定义数据目录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            backend = FileBackend(data_dir=tmpdir)
            self.assertEqual(str(backend.data_dir), tmpdir)
            backend.disconnect()


if __name__ == "__main__":
    unittest.main()
