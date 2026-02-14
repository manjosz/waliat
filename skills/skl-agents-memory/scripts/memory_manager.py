#!/usr/bin/env python3
"""
记忆管理主模块
支持多后端存储（文件/PostgreSQL/Redis）

使用示例:
    >>> from skills.skl_agents_memory.scripts.memory_manager import MemoryManager
    >>>
    >>> # 使用环境变量自动选择后端
    >>> memory = MemoryManager(agent_id="agt-wai-lns-gaga")
    >>>
    >>> # 显式指定后端
    >>> memory = MemoryManager(
    ...     agent_id="agt-wai-lns-gaga",
    ...     backend_type="postgresql"
    ... )
    >>>
    >>> # 基本操作
    >>> memory.remember("key", {"data": "value"}, tags=["test"])
    >>> value = memory.recall("key")
    >>> results = memory.query(tags=["test"])
    >>> similar = memory.search("相似内容", top_k=5)
"""

import sys

def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)

check_python_version()

import os
import json
from typing import Any, Dict, List, Optional

from .backends.base import MemoryBackend
from .backends.file_backend import FileBackend

try:
    from .backends.postgresql_backend import PostgreSQLBackend
except ImportError:
    PostgreSQLBackend = None

from .utils.embedding import LocalEmbedding


class MemoryManager:
    """
    Agent 记忆管理器 V2
    
    门面模式（Facade Pattern）：提供统一的记忆操作接口，
    屏蔽底层存储细节（文件/PostgreSQL/Redis）。
    
    特性:
        - 自动后端选择（通过环境变量）
        - 向后兼容（现有代码无需修改）
        - 支持向量搜索（PostgreSQL 后端）
        - 连接池管理
        - 健康检查
        - 三级缓存（L1内存/L2进程/L3数据库）
    
    环境变量:
        - AGENT_MEMORY_BACKEND: 后端类型 (file/postgresql/redis)
        - PG_HOST: PostgreSQL 主机
        - PG_PORT: PostgreSQL 端口
        - PG_DATABASE: PostgreSQL 数据库名
        - PG_USER: PostgreSQL 用户名
        - PG_PASSWORD: 数据库密码
    """
    
    MAX_DEPTH = 3
    
    # 有效触发类型
    VALID_TRIGGER_TYPES = {"USER_EXPLICIT", "USER_IMPLICIT", "AUTO_INFER", "POLICY_TRIGGER"}
    
    # 有效记忆类型
    VALID_MEMORY_TYPES = {"semantic", "procedural", "episodic", "working"}
    
    def __init__(
        self, 
        agent_id: str,
        backend_type: Optional[str] = None,
        enable_cache: bool = True
    ):
        """
        初始化记忆管理器
        """
        self.agent_id = agent_id
        self.backend_type = backend_type or os.getenv("AGENT_MEMORY_BACKEND", "file")
        self._depth = 0
        self._is_degraded = False
        self._enable_cache = enable_cache
        
        # 初始化三级缓存
        self._cache = None
        if enable_cache:
            try:
                from .infrastructure import LRUCache
                self._cache = LRUCache(max_size=1000)
            except ImportError:
                pass
        
        self.backend: MemoryBackend = self._create_backend()
        
        try:
            if not self.backend.connect():
                self._handle_backend_failure()
        except Exception:
            self._handle_backend_failure()
    
    def _get_cache_key(self, key: str) -> str:
        """生成缓存键"""
        return f"{self.agent_id}:{key}"
    
    def _get_from_cache(self, key: str) -> Optional[Any]:
        """从缓存获取"""
        if self._cache is None:
            return None
        cache_key = self._get_cache_key(key)
        cached = self._cache.get(cache_key)
        if cached:
            try:
                return json.loads(cached)
            except:
                return None
        return None
    
    def _set_cache(self, key: str, value: Any) -> None:
        """设置缓存"""
        if self._cache is None:
            return
        cache_key = self._get_cache_key(key)
        try:
            self._cache.set(cache_key, json.dumps(value), ttl=3600)
        except:
            pass
    
    def _invalidate_cache(self, key: str) -> None:
        """使缓存失效"""
        if self._cache is None:
            return
        cache_key = self._get_cache_key(key)
        self._cache.delete(cache_key)

    def _handle_backend_failure(self):
        """后端连接失败的处理逻辑（熔断与降级）"""
        print(f"⚠️ 后端 {self.backend_type} 连接失败，准备降级...")
        if self.backend_type == "postgresql":
            self.backend_type = "file"
            # 降级时确保 FileBackend 能够正确找到默认路径
            self.backend = FileBackend()
            self.backend.connect()
            self._is_degraded = True
            print(f"📉 已降级到文件存储后端: {getattr(self.backend, 'base_path', 'default')}")
        else:
            raise ConnectionError(f"所有后端均不可用")
    
    def _create_backend(self) -> MemoryBackend:
        """
        创建存储后端实例
        
        Returns:
            MemoryBackend: 后端实例
            
        Raises:
            ValueError: 后端类型无效或未安装依赖
        """
        if self.backend_type == "file":
            return FileBackend()
        
        elif self.backend_type == "postgresql":
            if PostgreSQLBackend is None:
                raise ValueError(
                    "PostgreSQL 后端不可用。"
                    "请安装依赖: pip install psycopg2-binary"
                )
            return PostgreSQLBackend()
        
        elif self.backend_type == "redis":
            raise NotImplementedError("Redis 后端尚未实现")
        
        else:
            raise ValueError(f"未知的后端类型: {self.backend_type}")
    
    def remember(
        self,
        key: str,
        value: Any,
        entry_type: str = "semantic",
        lifetime: str = "long_term",
        tags: Optional[List[str]] = None,
        importance: float = 0.5,
        quality_confidence: float = 1.0,
        quality_source: str = "system",
        generate_embedding: bool = False,
        trigger_type: Optional[str] = None,
        trigger_reason: Optional[str] = None
    ) -> bool:
        """
        写入记忆
        """
        # 深度保护
        if self._depth >= self.MAX_DEPTH:
            print(f"🛑 达到最大记忆操作深度 ({self.MAX_DEPTH})，跳过键: {key}")
            return False
        
        # 校验触发类型
        if trigger_type is not None and trigger_type not in self.VALID_TRIGGER_TYPES:
            print(f"⚠️ 无效触发类型 '{trigger_type}'，自动修正为 AUTO_INFER")
            trigger_type = "AUTO_INFER"
        
        # 校验记忆类型
        if entry_type not in self.VALID_MEMORY_TYPES:
            print(f"⚠️ 无效记忆类型 '{entry_type}'，自动修正为 semantic")
            entry_type = "semantic"
        
        self._depth += 1
        try:
            if trigger_type is None:
                trigger_type = "AUTO_INFER"
            if trigger_reason is None:
                trigger_reason = f"Agent Memory System 自动推断: {key}"
            
            embedding = None
            if generate_embedding and hasattr(self.backend, 'generate_embedding'):
                embedding = self.backend.generate_embedding(str(value))
            
            return self.backend.save(
                agent_id=self.agent_id,
                key=key,
                value=value,
                memory_type=entry_type,
                importance=importance,
                tags=tags or [],
                embedding=embedding,
                trigger_type=trigger_type,
                trigger_reason=trigger_reason
            )
        finally:
            self._depth -= 1
    
    def _remember_with_cache(self, key: str, value: Any, **kwargs) -> bool:
        """带缓存的记忆写入"""
        result = self.remember(key, value, **kwargs)
        if result:
            self._set_cache(key, value)
        return result
    
    def recall(self, key: str) -> Optional[Any]:
        """
        读取记忆
        
        Args:
            key: 记忆键名
            
        Returns:
            Optional[Any]: 记忆值，不存在返回 None
        """
        # 优先从缓存获取
        cached = self._get_from_cache(key)
        if cached is not None:
            return cached
        
        # 从后端获取
        result = self.backend.recall(self.agent_id, key)
        
        # 存入缓存
        if result is not None:
            self._set_cache(key, result)
        
        return result
    
    def query(
        self,
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        条件查询记忆
        
        Args:
            tags: 标签列表（匹配任意一个）
            memory_type: 记忆类型过滤
            min_importance: 最小重要性过滤
            limit: 返回结果数量限制
            
        Returns:
            List[Dict[str, Any]]: 记忆列表，按重要性降序
        """
        return self.backend.query(
            agent_id=self.agent_id,
            tags=tags,
            memory_type=memory_type,
            min_importance=min_importance,
            limit=limit
        )
    
    def search(
        self,
        query_text: str,
        top_k: int = 5,
        min_similarity: float = 0.7,
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None,
        rerank: bool = False
    ) -> List[Dict[str, Any]]:
        """
        语义相似度搜索 (支持高级过滤与精排)
        """
        # 1. 生成查询向量
        if not hasattr(self.backend, 'generate_embedding'):
            raise NotImplementedError("当前后端不支持向量搜索")
        
        query_embedding = self.backend.generate_embedding(query_text)
        if query_embedding is None:
            return []
        
        # 2. 初筛 (Recall)
        results = self.backend.search_similar(
            agent_id=self.agent_id,
            query_embedding=query_embedding,
            top_k=top_k * 2 if rerank else top_k,  # 如果需要精排，初筛多取一些数据
            min_similarity=min_similarity,
            tags=tags,
            memory_type=memory_type,
            min_importance=min_importance
        )
        
        # 3. 精排 (Rerank)
        if rerank and results:
            results = self._rerank(query_text, results)[:top_k]
            
        return results

    def _rerank(self, query: str, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        精排钩子 (Rerank Hook)
        
        生产建议：此处可集成 Cross-Encoder 模型 (如 BGE-Reranker) 
        或调用 LLM 进行相关性判定。当前默认按相似度重排。
        """
        # 默认实现：已由后端按相似度排序，此处仅作为扩展示例
        return sorted(results, key=lambda x: x.get("similarity", 0), reverse=True)
    
    def forget(self, key: str, trigger_type: Optional[str] = None, trigger_reason: Optional[str] = None) -> bool:
        """删除记忆"""
        return self.backend.delete(self.agent_id, key, trigger_type, trigger_reason)

    def associate(
        self, 
        source_key: str, 
        target_key: str, 
        relation_type: str = "related",
        weight: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """关联两条记忆 (图关联)"""
        return self.backend.associate(
            self.agent_id, 
            source_key, 
            target_key, 
            relation_type, 
            weight, 
            metadata
        )

    def get_associations(self, key: str) -> List[Dict[str, Any]]:
        """获取指定记忆的所有关联项"""
        return self.backend.get_associations(self.agent_id, key)
    
    def has_key(self, key: str) -> bool:
        """
        检查记忆键是否存在
        
        Args:
            key: 记忆键名
            
        Returns:
            bool: 是否存在
        """
        return self.recall(key) is not None
    
    def recall_many(self, keys: List[str]) -> Dict[str, Any]:
        """
        批量读取记忆
        
        Args:
            keys: 记忆键名列表
            
        Returns:
            Dict[str, Any]: 键值对字典
        """
        results = {}
        for key in keys:
            value = self.recall(key)
            if value is not None:
                results[key] = value
        return results
    
    def update(
        self,
        key: str,
        value: Any = None,
        merge: bool = False,
        **kwargs
    ) -> bool:
        """
        更新记忆
        
        Args:
            key: 记忆键名
            value: 新值（None 表示不更新值）
            merge: 是否合并字典（仅当值为 dict 时有效）
            **kwargs: 其他字段更新（importance/tags/lifetime/type）
            
        Returns:
            bool: 是否成功
        """
        # 读取现有记忆
        existing = self.recall(key)
        if existing is None:
            return False
        
        # 更新值
        if value is not None:
            if merge and isinstance(existing, dict) and isinstance(value, dict):
                existing.update(value)
            else:
                existing = value
        
        # 重新保存
        return self.remember(
            key=key,
            value=existing,
            entry_type=kwargs.get('type', 'semantic'),
            importance=kwargs.get('importance', 0.5),
            tags=kwargs.get('tags', []),
            trigger_type=kwargs.get('trigger_type', 'AUTO_INFER'),
            trigger_reason=kwargs.get('trigger_reason', f"更新记忆: {key}")
        )
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取记忆统计信息 (类型安全强化版)
        """
        all_memories = self.backend.load(self.agent_id)
        memories = all_memories.get("memory", {})
        
        stats: Dict[str, Any] = {
            "agent_id": self.agent_id,
            "backend_type": self.backend_type,
            "total_memories": len(memories),
            "by_type": {},
            "by_tag": {},
            "avg_importance": 0.0,
            "total_access_count": 0
        }
        
        if not memories:
            return stats
        
        total_importance = 0.0
        # 按类型统计
        for key, entry in memories.items():
            if not isinstance(entry, dict): continue
            
            mtype = str(entry.get("type", "unknown"))
            stats["by_type"][mtype] = stats["by_type"].get(mtype, 0) + 1
            
            # 按标签统计
            for tag in entry.get("tags", []):
                t_str = str(tag)
                stats["by_tag"][t_str] = stats["by_tag"].get(t_str, 0) + 1
            
            # 重要性累加
            total_importance += float(entry.get("importance", 0.0))
            stats["total_access_count"] += int(entry.get("access_count", 0))
        
        # 计算平均重要性
        stats["avg_importance"] = total_importance / len(memories)
        
        return stats
    
    def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            bool: 健康状态
        """
        return self.backend.health_check()
    
    def close(self):
        """关闭连接"""
        self.backend.disconnect()

    def maintain(self, **kwargs) -> Dict[str, Any]:
        """执行记忆维护 (清理过期数据)"""
        return self.backend.maintain(self.agent_id, **kwargs)

    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()


# 保持向后兼容：导出 MemoryManager 作为默认
__all__ = ["MemoryManager"]
