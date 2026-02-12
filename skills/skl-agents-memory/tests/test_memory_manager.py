#!/usr/bin/env python3
"""
MemoryManager V2 单元测试

运行测试:
    cd skills/skl-agents-memory
    pytest tests/test_memory_manager.py -v
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.memory_manager import MemoryManager


class TestMemoryManager(unittest.TestCase):
    """MemoryManager 测试"""
    
    def setUp(self):
        """测试前准备"""
        self.temp_dir = tempfile.mkdtemp()
        os.environ["AGENT_MEMORY_BACKEND"] = "file"
        
        # 创建测试 Agent 的记忆目录
        agent_dir = Path(self.temp_dir) / "test-agent"
        agent_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建空的 memory.json
        memory_file = agent_dir / "memory.json"
        memory_file.write_text('{"_meta": {"schema_version": "1.2", "owner": "test-agent", "entry_count": 0}, "_index": {"by_type": {}, "by_tag": {}, "by_lifetime": {}}, "memory": {}}')
        
        self.manager = MemoryManager(
            agent_id="test-agent",
            backend_type="file"
        )
        self.manager.backend.data_dir = Path(self.temp_dir)
    
    def tearDown(self):
        """测试后清理"""
        self.manager.close()
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_init_with_backend_type(self):
        """测试显式指定后端类型"""
        manager = MemoryManager(
            agent_id="test-agent",
            backend_type="file"
        )
        self.assertEqual(manager.backend_type, "file")
        manager.close()
    
    def test_init_with_env_var(self):
        """测试通过环境变量选择后端"""
        os.environ["AGENT_MEMORY_BACKEND"] = "file"
        manager = MemoryManager(agent_id="test-agent")
        self.assertEqual(manager.backend_type, "file")
        manager.close()
    
    def test_remember_and_recall(self):
        """测试写入和读取记忆"""
        # 写入
        success = self.manager.remember(
            key="test_key",
            value={"data": "test_value"},
            entry_type="semantic",
            tags=["test"]
        )
        self.assertTrue(success)
        
        # 读取
        value = self.manager.recall("test_key")
        self.assertEqual(value, {"data": "test_value"})
    
    def test_recall_nonexistent(self):
        """测试读取不存在的记忆"""
        value = self.manager.recall("nonexistent")
        self.assertIsNone(value)
    
    def test_has_key(self):
        """测试检查键是否存在"""
        self.manager.remember("exists", "value")
        
        self.assertTrue(self.manager.has_key("exists"))
        self.assertFalse(self.manager.has_key("not_exists"))
    
    def test_forget(self):
        """测试删除记忆"""
        self.manager.remember("to_delete", "value")
        
        success = self.manager.forget("to_delete")
        self.assertTrue(success)
        
        self.assertIsNone(self.manager.recall("to_delete"))
    
    def test_query(self):
        """测试条件查询"""
        # 写入多条记忆
        self.manager.remember("key1", {"n": 1}, entry_type="procedural")
        self.manager.remember("key2", {"n": 2}, entry_type="semantic", tags=["important"])
        self.manager.remember("key3", {"n": 3}, entry_type="semantic", tags=["important"])
        
        # 按类型查询
        results = self.manager.query(memory_type="procedural")
        self.assertEqual(len(results), 1)
        
        # 按标签查询
        results = self.manager.query(tags=["important"])
        self.assertEqual(len(results), 2)
    
    def test_recall_many(self):
        """测试批量读取"""
        self.manager.remember("k1", "v1")
        self.manager.remember("k2", "v2")
        self.manager.remember("k3", "v3")
        
        results = self.manager.recall_many(["k1", "k2", "nonexistent"])
        
        self.assertEqual(results["k1"], "v1")
        self.assertEqual(results["k2"], "v2")
        self.assertNotIn("nonexistent", results)
    
    def test_update(self):
        """测试更新记忆"""
        self.manager.remember("update_key", {"a": 1, "b": 2})
        
        # 完全替换
        self.manager.update("update_key", {"c": 3})
        value = self.manager.recall("update_key")
        self.assertEqual(value, {"c": 3})
    
    def test_update_merge(self):
        """测试合并更新"""
        self.manager.remember("merge_key", {"a": 1, "b": 2})
        
        # 合并
        self.manager.update("merge_key", {"b": 20, "c": 3}, merge=True)
        value = self.manager.recall("merge_key")
        
        self.assertEqual(value, {"a": 1, "b": 20, "c": 3})
    
    def test_get_stats(self):
        """测试获取统计信息"""
        self.manager.remember("s1", {}, entry_type="procedural")
        self.manager.remember("s2", {}, entry_type="semantic", tags=["tag1"])
        self.manager.remember("s3", {}, entry_type="semantic", tags=["tag1", "tag2"])
        
        stats = self.manager.get_stats()
        
        self.assertEqual(stats["agent_id"], "test-agent")
        self.assertEqual(stats["total_memories"], 3)
        self.assertEqual(stats["by_type"]["procedural"], 1)
        self.assertEqual(stats["by_type"]["semantic"], 2)
        self.assertEqual(stats["by_tag"]["tag1"], 2)
        self.assertEqual(stats["by_tag"]["tag2"], 1)
    
    def test_health_check(self):
        """测试健康检查"""
        self.assertTrue(self.manager.health_check())
    
    def test_context_manager(self):
        """测试上下文管理器"""
        with MemoryManager(agent_id="test-agent", backend_type="file") as manager:
            manager.remember("ctx_key", "ctx_value")
            self.assertEqual(manager.recall("ctx_key"), "ctx_value")
        
        # 上下文退出后连接应已关闭
        # 注意：文件后端没有真正的连接，所以这里只是验证不报错
    
    def test_invalid_backend_type(self):
        """测试无效的后端类型"""
        with self.assertRaises(ValueError):
            MemoryManager(agent_id="test", backend_type="invalid")
    
    def test_search_not_supported(self):
        """测试文件后端不支持搜索"""
        with self.assertRaises(NotImplementedError):
            self.manager.search("query text")


class TestMemoryManagerIntegration(unittest.TestCase):
    """集成测试"""
    
    def test_full_workflow(self):
        """测试完整工作流程"""
        with tempfile.TemporaryDirectory() as tmpdir:
            os.environ["AGENT_MEMORY_BACKEND"] = "file"
            
            # 创建 Agent 目录
            agent_dir = Path(tmpdir) / "workflow-agent"
            agent_dir.mkdir(parents=True)
            (agent_dir / "memory.json").write_text(
                '{"_meta": {"schema_version": "1.2", "owner": "workflow-agent", "entry_count": 0}, "_index": {"by_type": {}, "by_tag": {}, "by_lifetime": {}}, "memory": {}}'
            )
            
            with MemoryManager(agent_id="workflow-agent", backend_type="file") as manager:
                manager.backend.data_dir = Path(tmpdir)
                
                # 1. 写入多条记忆
                manager.remember("user_pref", {"theme": "dark"}, tags=["preference"])
                manager.remember("api_key", "secret123", entry_type="procedural", importance=0.9)
                manager.remember("conversation_1", {"msg": "Hello"}, entry_type="episodic")
                
                # 2. 查询
                prefs = manager.query(tags=["preference"])
                self.assertEqual(len(prefs), 1)
                
                # 3. 读取
                theme = manager.recall("user_pref")
                self.assertEqual(theme["theme"], "dark")
                
                # 4. 更新
                manager.update("user_pref", {"theme": "light"}, merge=True)
                theme = manager.recall("user_pref")
                self.assertEqual(theme["theme"], "light")
                
                # 5. 删除
                manager.forget("api_key")
                self.assertIsNone(manager.recall("api_key"))
                
                # 6. 统计
                stats = manager.get_stats()
                self.assertEqual(stats["total_memories"], 2)  # 删除了 api_key


if __name__ == "__main__":
    unittest.main()
