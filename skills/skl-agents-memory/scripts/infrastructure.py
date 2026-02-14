#!/usr/bin/env python3
"""
infrastructure.py - 基础设施模块
整合三级缓存和连接池管理

遵循 wali-lns STANDARDS 规范
"""

import os
import json
import time
import threading
from datetime import datetime
from typing import Optional, Any, Callable
from enum import Enum


class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class LRUCache:
    """L1 本地 LRU 缓存"""
    
    def __init__(self, max_size: int = 10000) -> None:
        self.max_size = max_size
        self.cache = {}
        self.order = []
    
    def get(self, key: str) -> Optional[str]:
        if key not in self.cache:
            return None
        self.order.remove(key)
        self.order.append(key)
        return self.cache[key]
    
    def set(self, key: str, value: str, ttl: int = 3600) -> None:
        if key in self.cache:
            self.order.remove(key)
        elif len(self.cache) >= self.max_size:
            oldest = self.order.pop(0)
            del self.cache[oldest]
        self.cache[key] = value
        self.order.append(key)
        self.order = self.order[-self.max_size:]
    
    def delete(self, key: str) -> None:
        if key in self.cache:
            del self.cache[key]
            if key in self.order:
                self.order.remove(key)
    
    def clear(self) -> None:
        self.cache.clear()
        self.order.clear()
    
    def get_stats(self) -> dict:
        return {
            'size': len(self.cache),
            'max_size': self.max_size,
        }


class CircuitBreaker:
    """熔断器"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 30):
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time: Optional[datetime] = None
        self._lock = threading.Lock()
    
    def call(self, func: Callable, *args, **kwargs):
        with self._lock:
            if self.state == CircuitState.OPEN:
                if self._should_attempt_reset():
                    self.state = CircuitState.HALF_OPEN
                else:
                    raise ConnectionError("熔断器已开启，拒绝请求")
            
            try:
                result = func(*args, **kwargs)
                self._on_success()
                return result
            except Exception as e:
                self._on_failure()
                raise e
    
    def _should_attempt_reset(self) -> bool:
        if not self.last_failure_time:
            return True
        elapsed = (datetime.now() - self.last_failure_time).total_seconds()
        return elapsed > self.timeout
    
    def _on_success(self):
        self.failure_count = 0
        self.state = CircuitState.CLOSED
    
    def _on_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
    
    def get_status(self) -> dict:
        return {
            'state': self.state.value,
            'failure_count': self.failure_count,
        }


class ConnectionPoolManager:
    """连接池管理器"""
    
    _instance: Optional['ConnectionPoolManager'] = None
    _pool = None
    _stats = {
        'connections_acquired': 0,
        'connections_released': 0,
        'connection_errors': 0,
        'active_connections': 0,
    }
    _health_status = "unknown"
    
    def __new__(cls) -> 'ConnectionPoolManager':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(
        self,
        min_conn: int = 5,
        max_conn: int = 20,
        host: str = None,
        port: int = None,
        database: str = None,
        user: str = None,
        password: str = None
    ) -> None:
        if self._pool is None:
            self._min_conn = min_conn
            self._max_conn = max_conn
            self._host = host or os.getenv('PG_HOST', 'localhost')
            self._port = port or int(os.getenv('PG_PORT', '5432'))
            self._database = database or os.getenv('PG_DATABASE', 'wali-agents-memory')
            self._user = user or os.getenv('PG_USER', 'postgres')
            self._password = password or os.getenv('PG_PASSWORD', '')
            self._circuit_breaker = CircuitBreaker()
            self._pool = self._create_pool()
    
    def _create_pool(self):
        try:
            import psycopg2.pool
            return psycopg2.pool.ThreadedConnectionPool(
                minconn=self._min_conn,
                maxconn=self._max_conn,
                host=self._host,
                port=self._port,
                database=self._database,
                user=self._user,
                password=self._password,
                connect_timeout=30,
            )
        except ImportError:
            return None
    
    def get_connection(self):
        if self._pool:
            try:
                conn = self._pool.getconn()
                self._stats['connections_acquired'] += 1
                self._stats['active_connections'] += 1
                return conn
            except Exception:
                self._stats['connection_errors'] += 1
                return None
        return None
    
    def return_connection(self, conn):
        if self._pool and conn:
            self._pool.putconn(conn)
            self._stats['connections_released'] += 1
            self._stats['active_connections'] = max(0, self._stats['active_connections'] - 1)
    
    def close_all(self):
        if self._pool:
            self._pool.closeall()
            self._pool = None
            self._instance = None
    
    def get_stats(self) -> dict:
        return {
            'pool_status': 'initialized' if self._pool else 'not_initialized',
            'health_status': self._health_status,
            'circuit_breaker': self._circuit_breaker.get_status(),
            'active_connections': self._stats['active_connections'],
            'connections_acquired': self._stats['connections_acquired'],
            'connections_released': self._stats['connections_released'],
            'connection_errors': self._stats['connection_errors'],
        }


class ThreeTierCache:
    """三级缓存系统: L1本地 -> L2Redis -> L3数据库"""
    
    L1_CACHE_SIZE = 10000
    L2_TTL = 86400
    L1_TTL = 3600
    
    def __init__(
        self,
        redis_host: str = 'localhost',
        redis_port: int = 6379,
        db_pool: ConnectionPoolManager = None
    ) -> None:
        self.l1_cache = LRUCache(self.L1_CACHE_SIZE)
        self._init_l2_cache(redis_host, redis_port)
        self.db_pool = db_pool
    
    def _init_l2_cache(self, host: str, port: int) -> None:
        try:
            import redis
            self.l2_cache = redis.Redis(
                host=host,
                port=port,
                db=0,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5,
            )
            self.l2_available = True
        except ImportError:
            self.l2_available = False
    
    def get(self, agent_id: str, key: str) -> Optional[Any]:
        cache_key = f"{agent_id}:{key}"
        
        value = self.l1_cache.get(cache_key)
        if value is not None:
            return json.loads(value)
        
        if self.l2_available:
            try:
                value = self.l2_cache.get(cache_key)
                if value is not None:
                    self.l1_cache.set(cache_key, value, self.L1_TTL)
                    return json.loads(value)
            except Exception:
                pass
        
        value = self._query_database(agent_id, key)
        if value is not None:
            serialized = json.dumps(value)
            if self.l2_available:
                try:
                    self.l2_cache.setex(cache_key, self.L2_TTL, serialized)
                except Exception:
                    pass
            self.l1_cache.set(cache_key, serialized, self.L1_TTL)
        
        return value
    
    def set(self, agent_id: str, key: str, value: Any, ttl: int = None) -> None:
        cache_key = f"{agent_id}:{key}"
        serialized = json.dumps(value)
        self.l1_cache.set(cache_key, serialized, ttl or self.L1_TTL)
        if self.l2_available:
            try:
                self.l2_cache.setex(cache_key, ttl or self.L2_TTL, serialized)
            except Exception:
                pass
    
    def invalidate(self, agent_id: str, key: str) -> None:
        cache_key = f"{agent_id}:{key}"
        self.l1_cache.delete(cache_key)
        if self.l2_available:
            try:
                self.l2_cache.delete(cache_key)
            except Exception:
                pass
    
    def _query_database(self, agent_id: str, key: str) -> Optional[Any]:
        if not self.db_pool:
            return None
        conn = self.db_pool.get_connection()
        if not conn:
            return None
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT memory_value, memory_type, importance, tags
                    FROM agent_memories
                    WHERE agent_id = %s AND memory_key = %s
                """, (agent_id, key))
                row = cur.fetchone()
                if row:
                    return {
                        'value': row[0],
                        'type': row[1],
                        'importance': row[2],
                        'tags': row[3],
                    }
        finally:
            self.db_pool.return_connection(conn)
        return None
    
    def get_stats(self) -> dict:
        return {
            'l1_size': len(self.l1_cache.cache),
            'l1_max': self.L1_CACHE_SIZE,
            'l2_available': self.l2_available,
        }


_pool_manager: Optional[ConnectionPoolManager] = None
_cache: Optional[ThreeTierCache] = None


def get_pool_manager(**kwargs) -> ConnectionPoolManager:
    """获取连接池管理器单例"""
    global _pool_manager
    if _pool_manager is None:
        _pool_manager = ConnectionPoolManager(**kwargs)
    return _pool_manager


def get_cache(**kwargs) -> ThreeTierCache:
    """获取缓存实例"""
    global _cache
    if _cache is None:
        pool = get_pool_manager()
        _cache = ThreeTierCache(db_pool=pool, **kwargs)
    return _cache


if __name__ == '__main__':
    pool = get_pool_manager()
    print(f"Connection pool: {pool.get_stats()}")
    
    cache = get_cache()
    print(f"Cache: {cache.get_stats()}")
