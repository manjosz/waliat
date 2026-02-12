#!/usr/bin/env python3
"""
文件存储后端

使用 JSON 文件存储记忆体，适用于单机部署和测试环境。
这是默认的存储后端，无需外部依赖。
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import contextlib
import time

try:
    import fcntl
except ImportError:
    fcntl = None

try:
    import msvcrt
except ImportError:
    msvcrt = None

from .base import MemoryBackend


class FileBackend(MemoryBackend):
    """
    文件存储后端
    
    将记忆体存储为 JSON 文件，每个 Agent 一个文件。
    存储路径: data/agents/{agent_id}/memory.json
    
    优点:
        - 零配置，开箱即用
        - 无需外部依赖
        - 易于备份和迁移
        
    缺点:
        - 不支持并发写入
        - 不支持向量搜索
        - 大数据量时性能下降
    """
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        初始化文件存储后端
        
        Args:
            data_dir: 数据目录路径，默认使用项目内路径
        """
        super().__init__()
        
        if data_dir:
            self.data_dir = Path(data_dir)
        else:
            # 默认路径: skills/skl-agents-memory/data/agents/
            script_dir = Path(__file__).parent.parent.parent
            self.data_dir = script_dir / "data" / "agents"
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_memory_path(self, agent_id: str) -> Path:
        """获取 Agent 记忆文件路径"""
        agent_dir = self.data_dir / agent_id
        agent_dir.mkdir(parents=True, exist_ok=True)
        return agent_dir / "memory.json"

    def _get_lock_path(self, agent_id: str) -> Path:
        """获取锁文件路径"""
        return self._get_memory_path(agent_id).with_suffix(".lock")

    @contextlib.contextmanager
    def _lock_file(self, agent_id: str, exclusive: bool = True):
        """跨平台文件锁上下文管理器"""
        lock_path = self._get_lock_path(agent_id)
        f = open(lock_path, "w")
        try:
            if fcntl:
                # POSIX 锁定
                flag = fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH
                fcntl.flock(f, flag)
            elif msvcrt:
                # Windows 锁定 (简单轮询模拟阻塞)
                start_time = time.time()
                while True:
                    try:
                        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                        break
                    except (IOError, OSError):
                        if time.time() - start_time > 5.0:  # 5秒超时
                            raise TimeoutError("获取文件锁超时")
                        time.sleep(0.01)
            yield
        finally:
            if msvcrt:
                try:
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
                except:
                    pass
            f.close()
            try:
                # 尝试删除锁文件，但由于竞争可能失败，不影响逻辑
                if lock_path.exists():
                    os.remove(lock_path)
            except:
                pass
    
    def connect(self) -> bool:
        """
        连接文件存储
        
        检查数据目录是否可读写。
        
        Returns:
            bool: 始终返回 True（文件存储无需显式连接）
        """
        try:
            # 检查目录权限
            test_file = self.data_dir / ".write_test"
            test_file.write_text("test")
            test_file.unlink()
            
            self.connected = True
            return True
            
        except Exception as e:
            print(f"❌ 文件存储连接失败: {e}")
            return False
    
    def disconnect(self) -> bool:
        """
        断开文件存储
        
        文件存储无需显式断开，此方法仅标记状态。
        
        Returns:
            bool: 始终返回 True
        """
        self.connected = False
        return True
    
    def load(self, agent_id: str) -> Dict[str, Any]:
        """
        加载 Agent 的所有记忆 (带并发锁)
        """
        memory_path = self._get_memory_path(agent_id)
        
        with self._lock_file(agent_id, exclusive=False):
            if not memory_path.exists():
                return self._create_empty_memory(agent_id)
            
            try:
                with open(memory_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"❌ 加载记忆文件失败: {e}")
                return self._create_empty_memory(agent_id)

    def _create_empty_memory(self, agent_id: str) -> Dict[str, Any]:
        """创建空记忆结构"""
        return {
            "_meta": {
                "schema_version": "1.2",
                "owner": agent_id,
                "created_at": datetime.utcnow().isoformat() + "Z",
                "last_modified": datetime.utcnow().isoformat() + "Z",
                "last_accessed": datetime.utcnow().isoformat() + "Z",
                "access_count": 0,
                "entry_count": 0
            },
            "_index": {
                "by_type": {},
                "by_tag": {},
                "by_lifetime": {}
            },
            "memory": {}
        }
    
    def _save_to_file(self, agent_id: str, data: Dict[str, Any]) -> bool:
        """保存数据到文件 (带并发锁)"""
        memory_path = self._get_memory_path(agent_id)
        
        try:
            # 更新元数据
            data["_meta"]["last_modified"] = datetime.utcnow().isoformat() + "Z"
            data["_meta"]["entry_count"] = len(data.get("memory", {}))
            
            with self._lock_file(agent_id, exclusive=True):
                with open(memory_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
                # 设置权限 (仅 POSIX)
                if os.name != 'nt':
                    os.chmod(memory_path, 0o600)
            
            return True
            
        except Exception as e:
            print(f"❌ 保存记忆失败: {e}")
            return False
    
    def save(
        self, 
        agent_id: str, 
        key: str, 
        value: Any,
        memory_type: str = "semantic",
        importance: float = 0.5,
        tags: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None,
        trigger_type: Optional[str] = None,
        trigger_reason: Optional[str] = None
    ) -> bool:
        """
        保存单条记忆
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            value: 记忆值
            memory_type: 记忆类型
            importance: 重要性评分
            tags: 标签列表
            embedding: 向量嵌入（文件存储忽略此字段）
            
        Returns:
            bool: 保存是否成功
        """
        data = self.load(agent_id)
        
        now = datetime.utcnow().isoformat() + "Z"
        
        # 检查是否已存在
        is_new = key not in data.get("memory", {})
        
        # 构建记忆条目
        entry = {
            "value": value,
            "type": memory_type,
            "lifetime": "long_term",  # 文件存储默认长期
            "tags": tags or [],
            "created_at": data.get("memory", {}).get(key, {}).get("created_at", now) if not is_new else now,
            "last_modified": now,
            "last_accessed": now,
            "access_count": data.get("memory", {}).get(key, {}).get("access_count", 0) if not is_new else 0,
            "importance": importance,
            "trigger_type": trigger_type or "AUTO_INFER",
            "trigger_reason": trigger_reason or f"自动推断创建记忆: {key}",
            "quality": {
                "confidence": 1.0,
                "source": "user_explicit",
                "verified": True
            }
        }
        
        # 保存记忆
        if "memory" not in data:
            data["memory"] = {}
        data["memory"][key] = entry
        
        # 更新索引
        self._update_index(data, key, entry, is_new)
        
        return self._save_to_file(agent_id, data)
    
    def _update_index(self, data: Dict, key: str, entry: Dict, is_new: bool):
        """更新索引"""
        if "_index" not in data:
            data["_index"] = {"by_type": {}, "by_tag": {}, "by_lifetime": {}}
        
        index = data["_index"]
        
        # 按类型索引
        mtype = entry.get("type", "semantic")
        if mtype not in index["by_type"]:
            index["by_type"][mtype] = []
        if is_new and key not in index["by_type"][mtype]:
            index["by_type"][mtype].append(key)
        
        # 按标签索引
        for tag in entry.get("tags", []):
            if tag not in index["by_tag"]:
                index["by_tag"][tag] = []
            if is_new and key not in index["by_tag"][tag]:
                index["by_tag"][tag].append(key)
        
        # 按生命周期索引
        lifetime = entry.get("lifetime", "long_term")
        if lifetime not in index["by_lifetime"]:
            index["by_lifetime"][lifetime] = []
        if is_new and key not in index["by_lifetime"][lifetime]:
            index["by_lifetime"][lifetime].append(key)
    
    def recall(self, agent_id: str, key: str) -> Optional[Any]:
        """
        读取单条记忆
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            
        Returns:
            Optional[Any]: 记忆值，不存在返回 None
        """
        data = self.load(agent_id)
        
        if key not in data.get("memory", {}):
            return None
        
        entry = data["memory"][key]
        
        # 更新访问统计
        entry["last_accessed"] = datetime.utcnow().isoformat() + "Z"
        entry["access_count"] = entry.get("access_count", 0) + 1
        data["_meta"]["last_accessed"] = entry["last_accessed"]
        data["_meta"]["access_count"] = data["_meta"].get("access_count", 0) + 1
        
        # 保存更新
        self._save_to_file(agent_id, data)
        
        return entry.get("value")
    
    def query(
        self, 
        agent_id: str, 
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        按条件查询记忆
        
        文件存储的查询是内存中过滤，性能有限。
        
        Args:
            agent_id: Agent 唯一标识
            tags: 标签列表
            memory_type: 记忆类型
            min_importance: 最小重要性
            limit: 结果数量限制
            
        Returns:
            List[Dict[str, Any]]: 记忆列表
        """
        data = self.load(agent_id)
        memories = data.get("memory", {})
        
        results = []
        for key, entry in memories.items():
            # 过滤类型
            if memory_type and entry.get("type") != memory_type:
                continue
            
            # 过滤标签
            if tags:
                entry_tags = set(entry.get("tags", []))
                if not entry_tags.intersection(set(tags)):
                    continue
            
            # 过滤重要性
            if min_importance is not None and entry.get("importance", 0) < min_importance:
                continue
            
            # 添加键名到结果
            result = dict(entry)
            result["memory_key"] = key
            results.append(result)
        
        # 按重要性降序排序
        results.sort(key=lambda x: x.get("importance", 0), reverse=True)
        
        # 返回结果切片以满足 limit 要求，并确保类型安全
        limit_val = int(limit)
        if limit_val <= 0:
            return []
            
        # 使用手动限制数量的方式避免 slice 语法导致的类型推断失败
        final_results: List[Dict[str, Any]] = []
        for r in results:
            if len(final_results) >= limit_val:
                break
            final_results.append(r)
        return final_results
    
    def search_similar(
        self,
        agent_id: str,
        query_embedding: List[float],
        top_k: int = 5,
        min_similarity: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        向量相似度搜索
        
        文件存储不支持向量搜索，抛出 NotImplementedError。
        
        Raises:
            NotImplementedError: 文件存储不支持此功能
        """
        raise NotImplementedError("文件存储不支持向量相似度搜索，请使用 PostgreSQLBackend")
    
    def delete(self, agent_id: str, key: str, trigger_type: Optional[str] = None, trigger_reason: Optional[str] = None) -> bool:
        """
        删除记忆
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            trigger_type: 触发类型
            trigger_reason: 触发原因
            
        Returns:
            bool: 删除是否成功
        """
        data = self.load(agent_id)
        
        if key not in data.get("memory", {}):
            return True  # 不存在视为成功
        
        # 记录删除审计（在元数据中保留最后一次删除记录）
        data["_meta"]["last_deleted_key"] = key
        data["_meta"]["last_delete_trigger"] = trigger_type or "USER_EXPLICIT"
        data["_meta"]["last_delete_reason"] = trigger_reason or f"删除记忆: {key}"
        
        # 删除记忆
        del data["memory"][key]
        
        # 从索引中移除
        self._remove_from_index(data, key)
        
        return self._save_to_file(agent_id, data)
    
    def _remove_from_index(self, data: Dict, key: str):
        """从索引中移除键"""
        index = data.get("_index", {})
        
        for idx_type in ["by_type", "by_tag", "by_lifetime"]:
            if idx_type in index:
                for category, keys in index[idx_type].items():
                    if key in keys:
                        keys.remove(key)

    def associate(
        self, 
        agent_id: str, 
        source_key: str, 
        target_key: str, 
        relation_type: str = "related",
        weight: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """关联两条记忆 (图关联)"""
        data = self.load(agent_id)
        if "links" not in data:
            data["links"] = []
        
        # 检查是否已存在
        for link in data["links"]:
            if link["source"] == source_key and link["target"] == target_key:
                link["relation"] = relation_type
                link["weight"] = weight
                link["metadata"] = metadata or {}
                break
        else:
            data["links"].append({
                "source": source_key,
                "target": target_key,
                "relation": relation_type,
                "weight": weight,
                "metadata": metadata or {},
                "created_at": datetime.utcnow().isoformat() + "Z"
            })
            
        return self._save_to_file(agent_id, data)

    def get_associations(self, agent_id: str, key: str) -> List[Dict[str, Any]]:
        """获取指定记忆的所有关联项"""
        data = self.load(agent_id)
        links = data.get("links", [])
        
        results = []
        for link in links:
            if link["source"] == key:
                results.append({
                    "memory_key": link["target"],
                    "relation_type": link["relation"],
                    "weight": link["weight"],
                    "metadata": link["metadata"],
                    "created_at": link["created_at"]
                })
            elif link["target"] == key:
                results.append({
                    "memory_key": link["source"],
                    "relation_type": link["relation"],
                    "weight": link["weight"],
                    "metadata": link["metadata"],
                    "created_at": link["created_at"]
                })
        
        results.sort(key=lambda x: x["weight"], reverse=True)
        return results

    def maintain(self, agent_id: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """维护操作 (清理过期数据)"""
        if not agent_id:
            return {"status": "skipped", "reason": "agent_id is required"}
            
        data = self.load(agent_id)
        if "memory" not in data:
            return {"status": "success", "deleted_count": 0}
            
        days = kwargs.get("days", 30)
        threshold = kwargs.get("importance_threshold", 0.3)
        now = datetime.utcnow()
        
        deleted_keys = []
        for key, entry in data["memory"].items():
            last_acc = datetime.fromisoformat(entry["last_accessed"].replace("Z", ""))
            if (now - last_acc).days > days and entry.get("importance", 0) < threshold:
                deleted_keys.append(key)
        
        for key in deleted_keys:
            del data["memory"][key]
            self._remove_from_index(data, key)
            
        if deleted_keys:
            self._save_to_file(agent_id, data)
            
        return {"status": "success", "deleted_count": len(deleted_keys)}
