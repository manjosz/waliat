#!/usr/bin/env python3
"""
存储后端抽象基类

定义所有存储后端必须实现的接口。
使用策略模式支持多种存储后端（文件、PostgreSQL、Redis等）。
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class MemoryBackend(ABC):
    """
    记忆体存储后端抽象基类
    
    所有存储后端（文件、PostgreSQL、Redis等）必须继承此类
    并实现所有抽象方法。
    
    使用示例:
        >>> class MyBackend(MemoryBackend):
        ...     def connect(self) -> bool:
        ...         # 实现连接逻辑
        ...         pass
        ...     # 实现其他方法...
    """
    
    def __init__(self):
        self.connected = False
    
    @abstractmethod
    def connect(self) -> bool:
        """
        连接存储后端
        
        Returns:
            bool: 连接是否成功
            
        Raises:
            ConnectionError: 连接失败时抛出
        """
        pass
    
    @abstractmethod
    def disconnect(self) -> bool:
        """
        断开存储后端连接
        
        Returns:
            bool: 断开是否成功
        """
        pass
    
    @abstractmethod
    def load(self, agent_id: str) -> Dict[str, Any]:
        """
        加载 Agent 的所有记忆
        
        返回兼容现有 memory.json 格式的数据结构。
        
        Args:
            agent_id: Agent 唯一标识
            
        Returns:
            Dict[str, Any]: 包含 _meta, _index, memory 的字典
            
        Example:
            {
                "_meta": {
                    "schema_version": "1.2",
                    "owner": "agt-wai-lns-gaga",
                    "entry_count": 5
                },
                "_index": {
                    "by_type": {...},
                    "by_tag": {...}
                },
                "memory": {
                    "key1": {...},
                    "key2": {...}
                }
            }
        """
        pass
    
    @abstractmethod
    def save(
        self, 
        agent_id: str, 
        key: str, 
        value: Any,
        memory_type: str = "semantic",
        tags: Optional[List[str]] = None,
        embedding: Optional[List[float]] = None,
        trigger_type: Optional[str] = None,
        trigger_reason: Optional[str] = None
    ) -> bool:
        """
        保存单条记忆
        
        如果 key 已存在，则更新；否则创建新记录。
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            value: 记忆值（任意可 JSON 序列化的类型）
            memory_type: 记忆类型（procedural/semantic/episodic/working）
            importance: 重要性评分（0.0 - 1.0）
            tags: 标签列表
            embedding: 向量嵌入（可选，用于语义搜索）
            
        Returns:
            bool: 保存是否成功
        """
        pass
    
    @abstractmethod
    def recall(self, agent_id: str, key: str) -> Optional[Any]:
        """
        读取单条记忆
        
        读取成功后应自动更新访问统计（last_accessed, access_count）。
        
        Args:
            agent_id: Agent 唯一标识
            key: 记忆键名
            
        Returns:
            Optional[Any]: 记忆值，不存在则返回 None
        """
        pass
    
    @abstractmethod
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
        
        Args:
            agent_id: Agent 唯一标识
            tags: 标签列表（匹配任意一个）
            memory_type: 记忆类型过滤
            min_importance: 最小重要性过滤
            limit: 返回结果数量限制
            
        Returns:
            List[Dict[str, Any]]: 记忆列表，按重要性降序排列
        """
        pass
    
    @abstractmethod
    def search_similar(
        self,
        agent_id: str,
        query_embedding: List[float],
        top_k: int = 5,
        min_similarity: float = 0.7,
        tags: Optional[List[str]] = None,
        memory_type: Optional[str] = None,
        min_importance: Optional[float] = None
    ) -> List[Dict[str, Any]]:
        """
        向量相似度搜索 (支持混合过滤)
        """
        pass
    
    @abstractmethod
    def delete(self, agent_id: str, key: str, trigger_type: Optional[str] = None, trigger_reason: Optional[str] = None) -> bool:
        """删除记忆"""
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    def get_associations(self, agent_id: str, key: str) -> List[Dict[str, Any]]:
        """获取指定记忆的所有关联项"""
        pass

    @abstractmethod
    def maintain(self, agent_id: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """维护操作 (清理过期数据、碎片整理等)"""
        pass
    
    def health_check(self) -> bool:
        """
        健康检查
        
        检查后端连接是否正常。
        
        Returns:
            bool: 健康状态
        """
        return self.connected
